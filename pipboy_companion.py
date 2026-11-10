"""
Fallout 4 Pip-Boy Companion App Protocol Client
Connects to Fallout 4's built-in Pip-Boy Companion server (TCP port 27000 / UDP 28000),
receives live data updates, and captures real-time Local Map (Channel 4) rendering passes!
"""

import socket
import struct
import json
import time
import threading
import zlib
import base64
import math
import logging
from pathlib import Path
import sys

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("PipBoyCompanion")

if getattr(sys, 'frozen', False):
    MAPS_DB_DIR = Path(sys.executable).resolve().parent / "local_maps_db"
else:
    MAPS_DB_DIR = Path(__file__).resolve().parent / "local_maps_db"
MAPS_DB_DIR.mkdir(parents=True, exist_ok=True)

FALLOUT_TCP_PORT = 27000
FALLOUT_UDP_PORT = 28000

CH_HEARTBEAT = 0
CH_HANDSHAKE = 1
CH_BUSY = 2
CH_DATABASE_UPDATE = 3
CH_LOCAL_MAP_UPDATE = 4
CH_COMMAND_REQUEST = 5
CH_COMMAND_RESPONSE = 6

CMD_REQUEST_LOCAL_MAP = 13


def encode_png_rgba(width: int, height: int, rgba_bytes: bytes) -> bytes:
    """
    Pure Python zero-dependency PNG encoder using standard library zlib & struct.
    """
    signature = b'\x89PNG\r\n\x1a\n'
    ihdr_data = struct.pack('>IIBBBBB', width, height, 8, 6, 0, 0, 0)
    ihdr = struct.pack('>I', len(ihdr_data)) + b'IHDR' + ihdr_data + struct.pack('>I', zlib.crc32(b'IHDR' + ihdr_data))
    
    stride = width * 4
    raw_lines = [b'\x00' + rgba_bytes[y * stride : (y + 1) * stride] for y in range(height)]
    compressed = zlib.compress(b''.join(raw_lines), 6)
    
    idat = struct.pack('>I', len(compressed)) + b'IDAT' + compressed + struct.pack('>I', zlib.crc32(b'IDAT' + compressed))
    iend = struct.pack('>I', 0) + b'IEND' + struct.pack('>I', zlib.crc32(b'IEND'))
    return signature + ihdr + idat + iend


def decode_png_rgba(png_bytes: bytes) -> tuple[int, int, bytes]:
    """Pure Python zero-dependency PNG RGBA decoder using zlib and struct."""
    if len(png_bytes) < 8 or png_bytes[:8] != b'\x89PNG\r\n\x1a\n':
        return 0, 0, b''
    offset = 8
    idat = b''
    width, height = 0, 0
    while offset < len(png_bytes):
        if offset + 8 > len(png_bytes):
            break
        length, ctype = struct.unpack('>II', png_bytes[offset:offset+8])
        chunk_data = png_bytes[offset+8 : offset+8+length]
        if ctype == 0x49484452:  # IHDR
            width, height = struct.unpack('>II', chunk_data[:8])
        elif ctype == 0x49444154:  # IDAT
            idat += chunk_data
        offset += 8 + length + 4
    if not idat or width == 0 or height == 0:
        return 0, 0, b''
    try:
        raw = zlib.decompress(idat)
        stride = width * 4 + 1
        lines = [raw[y * stride + 1 : (y + 1) * stride] for y in range(height)]
        return width, height, b''.join(lines)
    except Exception:
        return 0, 0, b''


def compute_tile_bounds(nw: dict, ne: dict, sw: dict) -> dict:
    """Computes mathematically correct bounding box and spans regardless of camera rotation or flipped axes."""
    c4_x = sw["x"] + (ne["x"] - nw["x"])
    c4_y = sw["y"] + (ne["y"] - nw["y"])
    min_x = min(nw["x"], ne["x"], sw["x"], c4_x)
    max_x = max(nw["x"], ne["x"], sw["x"], c4_x)
    min_y = min(nw["y"], ne["y"], sw["y"], c4_y)
    max_y = max(nw["y"], ne["y"], sw["y"], c4_y)
    return {
        "min_x": min_x,
        "max_x": max_x,
        "min_y": min_y,
        "max_y": max_y,
        "span_x": max_x - min_x,
        "span_y": max_y - min_y,
    }


class PipBoyCompanionClient:
    def __init__(self, host='127.0.0.1', port=FALLOUT_TCP_PORT):
        self.host = host
        self.port = port
        self.sock = None
        self.is_connected = False
        self.running = False
        self.thread = None
        self.cmd_id = 1
        
        self.latest_handshake = None
        self.latest_local_map = None
        self.active_cell_id = "FederalRationStockpile01"
        self.active_cell_name = "Federal Ration Stockpile"
        self.local_map_tiles = []
        self.tile_counter = 0
        self.tile_version = 0
        self.latest_tile_id = None
        self.last_known_coords = None
        self.player_marker = None
        self.current_player_z = None
        self.base_z = None
        self.last_map_request_time = 0
        self.last_heartbeat_time = 0
        self.last_cell_switch_time = 0
        self.lock = threading.Lock()
        
        # Load any existing persistent tiles from disk
        self._load_cell_from_disk(self.active_cell_id)

    def set_player_z(self, z: float):
        """Set current player Z (elevation) to map vertical dungeon floors."""
        with self.lock:
            self.current_player_z = z
            if self.base_z is None:
                self.base_z = z
            if self.player_marker:
                self.player_marker["z"] = round(z, 1)
                self.player_marker["floor"] = int(round((z - self.base_z) / 350.0))

    def _estimate_floor_from_overlap(self, cx: float, cy: float) -> int:
        """If a new tile center heavily overlaps (<700 units) with an existing tile in this cell,
        assign it to a distinct floor level (e.g. Floor -1 or -2) so it doesn't cause ghosting."""
        floors_used = set()
        for t in self.local_map_tiles:
            tcx = (t["nw"]["x"] + t["ne"]["x"]) / 2.0
            tcy = (t["nw"]["y"] + t["sw"]["y"]) / 2.0
            if math.hypot(cx - tcx, cy - tcy) < 700.0:
                floors_used.add(t.get("floor", 0))
        if not floors_used:
            return 0
        cand = 0
        while cand in floors_used:
            cand -= 1
        return cand

    def set_host(self, host: str, port: int = FALLOUT_TCP_PORT) -> bool:
        """Change target Fallout 4 host (PC, PlayStation, or Xbox LAN IP) and reconnect."""
        host = (host or '').strip()
        if not host:
            return False
        with self.lock:
            if self.host == host and self.port == port and self.is_connected:
                return True
            logger.info(f"🔄 Switching target Fallout 4 host from {self.host} to {host}:{port}...")
            self.host = host
            self.port = port
            self.is_connected = False
            self.latest_handshake = None
            if self.sock:
                try:
                    self.sock.close()
                except Exception:
                    pass
                self.sock = None
        return True

    @staticmethod
    def discover_consoles(timeout: float = 2.0) -> list[dict]:
        """Broadcast UDP autodiscovery to find active Fallout 4 games on the LAN (PlayStation, Xbox, PC)."""
        discovered = []
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
            s.settimeout(timeout)
            # Bethesda autodiscover JSON probe
            msg = json.dumps({"cmd": "autodiscover"}).encode('utf-8')
            for bcast_ip in ('<broadcast>', '255.255.255.255'):
                try:
                    s.sendto(msg, (bcast_ip, FALLOUT_UDP_PORT))
                except Exception:
                    pass
            start = time.time()
            while time.time() - start < timeout:
                try:
                    data, addr = s.recvfrom(2048)
                    info = {}
                    try:
                        info = json.loads(data.decode('utf-8', errors='ignore'))
                    except Exception:
                        info = {"raw": data.hex()}
                    info["ip"] = addr[0]
                    if not any(d.get("ip") == addr[0] for d in discovered):
                        discovered.append(info)
                except socket.timeout:
                    break
                except Exception:
                    break
            s.close()
        except Exception as e:
            logger.warning(f"UDP console discovery error: {e}")
        return discovered

    def start(self):
        if self.running:
            return
        self.running = True
        self.thread = threading.Thread(target=self._run_loop, daemon=True)
        self.thread.start()
        logger.info(f"Pip-Boy Companion client started (probing {self.host}:{self.port})...")

    def stop(self):
        self.running = False
        if self.sock:
            try:
                self.sock.close()
            except Exception:
                pass

    def request_local_map(self):
        """Send command 13 (RequestLocalMapSnapshot) to Fallout 4."""
        if not self.is_connected or not self.sock:
            return False
        try:
            with self.lock:
                cid = self.cmd_id
                self.cmd_id += 1
            payload = json.dumps({"type": CMD_REQUEST_LOCAL_MAP, "args": [], "id": cid}).encode('utf-8')
            header = struct.pack('<IB', len(payload), CH_COMMAND_REQUEST)
            self.sock.sendall(header + payload)
            self.last_map_request_time = time.time()
            return True
        except Exception as e:
            logger.warning(f"Failed to send RequestLocalMapSnapshot: {e}")
            return False

    def _send_heartbeat(self):
        if not self.is_connected or not self.sock:
            return
        try:
            # 5 bytes: 4 bytes length 0, 1 byte channel 0
            self.sock.sendall(b'\x00\x00\x00\x00\x00')
            self.last_heartbeat_time = time.time()
        except Exception:
            pass

    def _recv_exact(self, num_bytes):
        buf = bytearray()
        while len(buf) < num_bytes and self.running:
            chunk = self.sock.recv(num_bytes - len(buf))
            if not chunk:
                return None
            buf.extend(chunk)
        return bytes(buf)

    def _parse_local_map_payload(self, payload):
        if len(payload) < 32:
            return None
        
        width = struct.unpack('<I', payload[0:4])[0]
        height = struct.unpack('<I', payload[4:8])[0]
        nw_x, nw_y = struct.unpack('<ff', payload[8:16])
        ne_x, ne_y = struct.unpack('<ff', payload[16:24])
        sw_x, sw_y = struct.unpack('<ff', payload[24:32])

        # Bethesda engine map stride adjustment fix
        if width * height < len(payload) - 32:
            width = (len(payload) - 32) // height

        raw_pixels = payload[32 : 32 + width * height]
        if len(raw_pixels) < width * height:
            return None

        # Convert 8-bit phosphor luminance into Pip-Boy Green RGBA
        rgba = bytearray(width * height * 4)
        non_zero_count = 0
        for i, val in enumerate(raw_pixels):
            idx = i * 4
            if val == 0:
                rgba[idx] = 0
                rgba[idx + 1] = 0
                rgba[idx + 2] = 0
                rgba[idx + 3] = 0
            else:
                non_zero_count += 1
                # Pip-Boy green (#22ff55 glow)
                rgba[idx] = int(val * 0.13)                     # Red
                rgba[idx + 1] = int(val * 1.0)                  # Green
                rgba[idx + 2] = int(val * 0.33)                 # Blue
                rgba[idx + 3] = int(min(255, 30 + val * 0.88)) # Alpha

        # Discard blank placeholder frames (sent by Fallout 4 when map is closed/idle)
        if non_zero_count < 100:
            return None

        png_bytes = encode_png_rgba(width, height, bytes(rgba))
        b64 = base64.b64encode(png_bytes).decode('ascii')

        return {
            "width": width,
            "height": height,
            "nw": {"x": nw_x, "y": nw_y},
            "ne": {"x": ne_x, "y": ne_y},
            "sw": {"x": sw_x, "y": sw_y},
            "png_bytes": png_bytes,
            "png_base64": f"data:image/png;base64,{b64}",
            "non_zero_count": non_zero_count,
            "timestamp": time.time()
        }

    def _sanitize_cell_id(self, cell_id: str) -> str:
        if not cell_id:
            return "general_facility"
        safe = "".join(c for c in cell_id if c.isalnum() or c in ("_", "-")).strip()
        return safe or "general_facility"

    def _get_cell_dir(self, cell_id: str) -> Path:
        safe_id = self._sanitize_cell_id(cell_id)
        d = MAPS_DB_DIR / safe_id
        d.mkdir(parents=True, exist_ok=True)
        return d

    def _load_cell_from_disk(self, cell_id: str):
        safe_id = self._sanitize_cell_id(cell_id)
        cell_dir = self._get_cell_dir(safe_id)
        manifest_file = cell_dir / "manifest.json"
        if not manifest_file.exists():
            return
        try:
            with open(manifest_file, "r", encoding="utf-8") as f:
                data = json.load(f)
            raw_tiles = data.get("tiles", [])
            loaded_tiles = []
            for t in raw_tiles:
                tid = t["id"]
                png_path = cell_dir / f"{tid}.png"
                if not png_path.exists():
                    continue
                png_bytes = png_path.read_bytes()
                b64_str = f"data:image/png;base64,{base64.b64encode(png_bytes).decode('ascii')}"
                if "nw" in t and "ne" in t and "sw" in t:
                    t.update(compute_tile_bounds(t["nw"], t["ne"], t["sw"]))
                loaded_tiles.append({
                    **t,
                    "png_bytes": png_bytes,
                    "png_base64": b64_str,
                })
            self.local_map_tiles = loaded_tiles
            self.tile_counter = len(loaded_tiles)
            self.tile_version += 1
            if loaded_tiles:
                self.latest_tile_id = loaded_tiles[-1]["id"]
                last_t = loaded_tiles[-1]
                if "nw" in last_t and "ne" in last_t and "sw" in last_t:
                    b = compute_tile_bounds(last_t["nw"], last_t["ne"], last_t["sw"])
                    cx = (b["min_x"] + b["max_x"]) / 2.0
                    cy = (b["min_y"] + b["max_y"]) / 2.0
                    self.player_marker = {
                        "x": round(cx, 1),
                        "y": round(cy, 1),
                        "heading": 0.0,
                        "updated_at": last_t.get("timestamp", time.time()),
                        "cell_id": safe_id,
                        "is_exterior": (safe_id == "Commonwealth")
                    }
            logger.info(f"💾 Loaded {len(loaded_tiles)} persistent map tiles for '{safe_id}' from disk.")
        except Exception as e:
            logger.warning(f"Error loading map tiles from disk for '{safe_id}': {e}")

    def _save_tile_to_disk(self, tile: dict, cell_id: str):
        try:
            cell_dir = self._get_cell_dir(cell_id)
            png_path = cell_dir / f"{tile['id']}.png"
            png_path.write_bytes(tile["png_bytes"])

            manifest_file = cell_dir / "manifest.json"
            manifest_data = {
                "cell_id": cell_id,
                "location_name": self.active_cell_name,
                "updated_at": time.time(),
                "tiles": [
                    {
                        "id": t["id"],
                        "width": t["width"],
                        "height": t["height"],
                        "nw": t["nw"],
                        "ne": t["ne"],
                        "sw": t["sw"],
                        "min_x": t["min_x"],
                        "max_x": t["max_x"],
                        "min_y": t["min_y"],
                        "max_y": t["max_y"],
                        "span_x": t["span_x"],
                        "span_y": t["span_y"],
                        "floor": t.get("floor", 0),
                        "z": t.get("z", 0.0),
                        "timestamp": t["timestamp"],
                    }
                    for t in self.local_map_tiles
                ]
            }
            with open(manifest_file, "w", encoding="utf-8") as f:
                json.dump(manifest_data, f, indent=2)

            self._update_disk_index(cell_id)
        except Exception as e:
            logger.warning(f"Error saving map tile to disk: {e}")

    def _update_disk_index(self, cell_id: str):
        try:
            idx_file = MAPS_DB_DIR / "index.json"
            idx_data = {}
            if idx_file.exists():
                with open(idx_file, "r", encoding="utf-8") as f:
                    idx_data = json.load(f)

            idx_data[cell_id] = {
                "cell_id": cell_id,
                "location_name": self.active_cell_name,
                "tile_count": len(self.local_map_tiles),
                "updated_at": time.time(),
            }
            with open(idx_file, "w", encoding="utf-8") as f:
                json.dump(idx_data, f, indent=2)
        except Exception:
            pass

    def get_all_mapped_cells(self) -> list[dict]:
        idx_file = MAPS_DB_DIR / "index.json"
        if not idx_file.exists():
            return []
        try:
            with open(idx_file, "r", encoding="utf-8") as f:
                idx_data = json.load(f)
            return list(idx_data.values())
        except Exception:
            return []

    def get_cell_tiles_manifest(self, cell_id: str) -> list[dict]:
        safe_id = self._sanitize_cell_id(cell_id)
        if safe_id == self.active_cell_id:
            with self.lock:
                return [
                    {
                        "id": t["id"],
                        "width": t["width"],
                        "height": t["height"],
                        "nw": t["nw"],
                        "ne": t["ne"],
                        "sw": t["sw"],
                        "min_x": t["min_x"],
                        "max_x": t["max_x"],
                        "min_y": t["min_y"],
                        "max_y": t["max_y"],
                        "span_x": t["span_x"],
                        "span_y": t["span_y"],
                        "floor": t.get("floor", 0),
                        "z": t.get("z", 0.0),
                        "timestamp": t["timestamp"],
                    }
                    for t in self.local_map_tiles
                ]
        cell_dir = self._get_cell_dir(safe_id)
        manifest_file = cell_dir / "manifest.json"
        if manifest_file.exists():
            try:
                with open(manifest_file, "r", encoding="utf-8") as f:
                    data = json.load(f)
                return data.get("tiles", [])
            except Exception:
                pass
        return []

    def consolidate_cell(self, cell_id: str) -> dict:
        """
        Consolidates all individual tiles in a cell into a single master composite.png,
        removes individual tile_*.png files from disk, and updates manifest.json.
        Uses Voronoi center-distance weighting to eliminate perspective parallax while
        preserving 100% of wireframe walls, catwalks, stairs, and doors.
        """
        safe_id = self._sanitize_cell_id(cell_id)
        cell_dir = self._get_cell_dir(safe_id)
        manifest_file = cell_dir / "manifest.json"
        if not manifest_file.exists():
            return {"ok": False, "reason": "No manifest file"}

        try:
            with open(manifest_file, "r", encoding="utf-8") as f:
                manifest_data = json.load(f)
        except Exception as e:
            return {"ok": False, "reason": str(e)}

        tiles = manifest_data.get("tiles", [])
        loose_files = list(cell_dir.glob("tile_*.png"))
        if len(tiles) <= 1 and not loose_files:
            return {"ok": True, "already_consolidated": True, "tile_count": len(tiles)}

        if not tiles:
            return {"ok": False, "reason": "No tiles in manifest"}

        logger.info(f"📦 Starting map consolidation for '{safe_id}' ({len(tiles)} sections)...")

        # Spatial keyframe filtering: keep tiles spaced at least 600 units apart (~10m)
        selected_tiles = []
        for t in tiles:
            tcx = (t["min_x"] + t["max_x"]) / 2.0
            tcy = (t["min_y"] + t["max_y"]) / 2.0
            too_close = False
            for s in selected_tiles:
                scx = (s["min_x"] + s["max_x"]) / 2.0
                scy = (s["min_y"] + s["max_y"]) / 2.0
                if math.hypot(tcx - scx, tcy - scy) < 600.0:
                    too_close = True
                    break
            if not too_close:
                selected_tiles.append(t)
        if not selected_tiles:
            selected_tiles = tiles

        total_min_x = min(t["min_x"] for t in tiles)
        total_max_x = max(t["max_x"] for t in tiles)
        total_min_y = min(t["min_y"] for t in tiles)
        total_max_y = max(t["max_y"] for t in tiles)

        span_x = total_max_x - total_min_x
        span_y = total_max_y - total_min_y
        if span_x <= 0 or span_y <= 0:
            return {"ok": False, "reason": "Invalid bounds"}

        # Native tile resolution scale (calculate independent X and Y scales to preserve exact 1:1 pixels)
        t0_span_x = tiles[0].get("span_x", 3870)
        t0_w = tiles[0].get("width", 1024)
        t0_span_y = tiles[0].get("span_y", 2177)
        t0_h = tiles[0].get("height", 540)
        scale_x = (t0_w / t0_span_x) if t0_span_x > 0 else 0.2645
        scale_y = (t0_h / t0_span_y) if t0_span_y > 0 else 0.2480

        out_w = int(round(span_x * scale_x))
        out_h = int(round(span_y * scale_y))

        # Cap max dimensions to 4096 px for huge exterior spans
        MAX_DIM = 4096
        if out_w > MAX_DIM or out_h > MAX_DIM:
            downscale = MAX_DIM / max(out_w, out_h)
            scale_x *= downscale
            scale_y *= downscale
            out_w = int(round(span_x * scale_x))
            out_h = int(round(span_y * scale_y))

        out_w = max(100, out_w)
        out_h = max(100, out_h)

        canvas = bytearray(out_w * out_h * 4)
        dist_buffer = [1e12] * (out_w * out_h)

        processed_count = 0
        for t in selected_tiles:
            tile_p = cell_dir / f"{t['id']}.png"
            if not tile_p.exists():
                continue
            tw, th, trgba = decode_png_rgba(tile_p.read_bytes())
            if tw == 0 or th == 0:
                continue

            dx_start = int(round((t["min_x"] - total_min_x) * scale_x))
            dy_start = int(round((total_max_y - t["max_y"]) * scale_y))
            t_span_x = t["max_x"] - t["min_x"]
            t_span_y = t["max_y"] - t["min_y"]
            dw = int(round(t_span_x * scale_x))
            dh = int(round(t_span_y * scale_y))

            half_tw = tw / 2.0
            half_th = th / 2.0

            for y in range(th):
                cy = dy_start + (y if dh == th else int(y * dh / th))
                if cy < 0 or cy >= out_h:
                    continue
                src_row = y * tw * 4
                row_slice = trgba[src_row : src_row + tw * 4]
                if not any(row_slice):
                    continue
                dst_row = cy * out_w * 4
                row_idx_offset = cy * out_w
                dy_sq = (y - half_th) ** 2

                if dw == tw:
                    for x in range(tw):
                        cx = dx_start + x
                        if 0 <= cx < out_w:
                            s_idx = src_row + x * 4
                            sa = trgba[s_idx + 3]
                            if sa >= 60 and trgba[s_idx + 1] >= 30:
                                p_dist = (x - half_tw) ** 2 + dy_sq
                                pix_idx = row_idx_offset + cx
                                if p_dist < dist_buffer[pix_idx]:
                                    dist_buffer[pix_idx] = p_dist
                                    d_idx = dst_row + cx * 4
                                    canvas[d_idx : d_idx + 4] = trgba[s_idx : s_idx + 4]
                else:
                    for x in range(dw):
                        cx = dx_start + x
                        if 0 <= cx < out_w:
                            sx = int(x * tw / dw)
                            s_idx = src_row + sx * 4
                            sa = trgba[s_idx + 3]
                            if sa >= 60 and trgba[s_idx + 1] >= 30:
                                p_dist = (sx - half_tw) ** 2 + dy_sq
                                pix_idx = row_idx_offset + cx
                                if p_dist < dist_buffer[pix_idx]:
                                    dist_buffer[pix_idx] = p_dist
                                    d_idx = dst_row + cx * 4
                                    canvas[d_idx : d_idx + 4] = trgba[s_idx : s_idx + 4]
            processed_count += 1

        composite_bytes = encode_png_rgba(out_w, out_h, bytes(canvas))
        composite_file = cell_dir / "composite.png"
        composite_file.write_bytes(composite_bytes)

        deleted_count = 0
        for f_loose in cell_dir.glob("tile_*.png"):
            try:
                f_loose.unlink()
                deleted_count += 1
            except Exception:
                pass

        consolidated_tile = {
            "id": "composite",
            "width": out_w,
            "height": out_h,
            "min_x": total_min_x,
            "max_x": total_max_x,
            "min_y": total_min_y,
            "max_y": total_max_y,
            "span_x": span_x,
            "span_y": span_y,
            "nw": {"x": total_min_x, "y": total_max_y},
            "ne": {"x": total_max_x, "y": total_max_y},
            "sw": {"x": total_min_x, "y": total_min_y},
            "timestamp": time.time(),
            "original_sections": processed_count,
        }

        manifest_data["tiles"] = [consolidated_tile]
        manifest_data["is_consolidated"] = True
        manifest_data["updated_at"] = time.time()
        try:
            with open(manifest_file, "w", encoding="utf-8") as f:
                json.dump(manifest_data, f, indent=2)
        except Exception:
            pass

        idx_file = MAPS_DB_DIR / "index.json"
        if idx_file.exists():
            try:
                with open(idx_file, "r", encoding="utf-8") as f:
                    idx_data = json.load(f)
                if safe_id in idx_data:
                    idx_data[safe_id]["tile_count"] = 1
                    idx_data[safe_id]["is_consolidated"] = True
                    idx_data[safe_id]["original_sections"] = processed_count
                    idx_data[safe_id]["updated_at"] = time.time()
                    with open(idx_file, "w", encoding="utf-8") as f:
                        json.dump(idx_data, f, indent=2)
            except Exception:
                pass

        with self.lock:
            if safe_id == self.active_cell_id:
                b64_str = f"data:image/png;base64,{base64.b64encode(composite_bytes).decode('ascii')}"
                self.local_map_tiles = [{
                    **consolidated_tile,
                    "png_bytes": composite_bytes,
                    "png_base64": b64_str,
                }]
                self.tile_version += 1

        logger.info(f"✨ Consolidated '{safe_id}': {processed_count} tiles merged into composite.png ({len(composite_bytes)/1024:.1f} KB), {deleted_count} files cleaned up.")
        return {
            "ok": True,
            "cell_id": safe_id,
            "processed_tiles": processed_count,
            "deleted_files": deleted_count,
            "composite_size_kb": round(len(composite_bytes) / 1024, 1),
            "width": out_w,
            "height": out_h,
        }

    def consolidate_all_cells(self) -> list[dict]:
        results = []
        for d in MAPS_DB_DIR.iterdir():
            if d.is_dir() and (d / "manifest.json").exists():
                r = self.consolidate_cell(d.name)
                results.append(r)
        return results

    def set_active_cell(self, cell_id: str, location_name: str = ""):
        safe_id = self._sanitize_cell_id(cell_id)
        prev_cell_id = None
        self.last_cell_switch_time = time.time()
        with self.lock:
            if safe_id != self.active_cell_id:
                prev_cell_id = self.active_cell_id
                logger.info(f"📍 Automap active cell switching from '{self.active_cell_id}' to '{safe_id}' ({location_name}).")
                self.active_cell_id = safe_id
                if location_name:
                    self.active_cell_name = location_name
                self.local_map_tiles = []
                self.tile_counter = 0
                self.latest_tile_id = None
                self._load_cell_from_disk(safe_id)
        # Automatically consolidate previous cell when leaving it!
        if prev_cell_id and prev_cell_id != safe_id:
            threading.Thread(target=self.consolidate_cell, args=(prev_cell_id,), daemon=True).start()

    def _add_local_map_tile(self, parsed_map):
        nw = parsed_map["nw"]
        ne = parsed_map["ne"]
        sw = parsed_map["sw"]
        width = parsed_map["width"]
        height = parsed_map["height"]
        png_bytes = parsed_map["png_bytes"]
        png_base64 = parsed_map["png_base64"]

        bounds = compute_tile_bounds(nw, ne, sw)
        min_x = bounds["min_x"]
        max_x = bounds["max_x"]
        min_y = bounds["min_y"]
        max_y = bounds["max_y"]
        span_x = bounds["span_x"]
        span_y = bounds["span_y"]

        # Auto-switch between exterior Commonwealth and interior dungeons based on worldspace coordinates
        is_exterior_coords = (abs(min_x) > 15000 or abs(min_y) > 15000 or abs(max_x) > 15000 or abs(max_y) > 15000)
        if is_exterior_coords and self.active_cell_id != "Commonwealth":
            logger.info(f"🌍 Detected exterior coordinates (X:{int(min_x)}, Y:{int(min_y)}) - auto-switching active cell to 'Commonwealth'.")
            self.set_active_cell("Commonwealth", "Commonwealth Exterior")

        center_x = (min_x + max_x) / 2.0
        center_y = (min_y + max_y) / 2.0
        self.last_known_coords = {"x": center_x, "y": center_y, "is_exterior": is_exterior_coords}

        saved_tile = None
        with self.lock:
            # Update live player marker with heading tracking
            heading = 0.0
            if self.player_marker:
                dx = center_x - self.player_marker["x"]
                dy = center_y - self.player_marker["y"]
                if math.hypot(dx, dy) >= 8.0:
                    heading = (math.degrees(math.atan2(dx, dy)) + 360.0) % 360.0
                else:
                    heading = self.player_marker.get("heading", 0.0)

            cur_z = self.current_player_z
            floor_level = 0
            if cur_z is not None:
                if self.base_z is None:
                    self.base_z = cur_z
                floor_level = int(round((cur_z - self.base_z) / 350.0))
            else:
                floor_level = self._estimate_floor_from_overlap(center_x, center_y)

            self.player_marker = {
                "x": round(center_x, 1),
                "y": round(center_y, 1),
                "z": round(cur_z, 1) if cur_z is not None else 0.0,
                "floor": floor_level,
                "heading": round(heading, 1),
                "updated_at": time.time(),
                "cell_id": self.active_cell_id,
                "is_exterior": is_exterior_coords,
            }

            # SMART KEYFRAME DECISION ENGINE
            # Each snapshot spans ~3800x2200 units (~60x34 meters).
            # 15 meters (960 units) prevents perspective wall overlap inside the same hall/chamber
            # while cleanly capturing progress between sectors!
            KEYFRAME_MIN_DIST = 960.0  # units (~15 meters)
            closest_tile = None
            closest_dist = float('inf')
            for t in self.local_map_tiles:
                tcx = (t["min_x"] + t["max_x"]) / 2.0
                tcy = (t["min_y"] + t["max_y"]) / 2.0
                d = math.hypot(center_x - tcx, center_y - tcy)
                if d < closest_dist:
                    closest_dist = d
                    closest_tile = t

            if closest_tile is not None and closest_dist < KEYFRAME_MIN_DIST:
                # Update existing keyframe with freshest exploration from this area
                closest_tile["png_bytes"] = png_bytes
                closest_tile["png_base64"] = png_base64
                closest_tile["non_zero_count"] = parsed_map.get("non_zero_count", 0)
                closest_tile["timestamp"] = time.time()
                closest_tile["nw"] = nw
                closest_tile["ne"] = ne
                closest_tile["sw"] = sw
                closest_tile["min_x"] = min_x
                closest_tile["max_x"] = max_x
                closest_tile["min_y"] = min_y
                closest_tile["max_y"] = max_y
                closest_tile["span_x"] = abs(max_x - min_x)
                closest_tile["span_y"] = abs(max_y - min_y)
                closest_tile["floor"] = floor_level
                closest_tile["z"] = cur_z or 0.0
                self.latest_tile_id = closest_tile["id"]
                self.tile_version += 1
                saved_tile = closest_tile
            else:
                self.tile_counter += 1
                tile_id = f"tile_{self.tile_counter}_{int(nw['x'])}_{int(nw['y'])}"
                new_tile = {
                    "id": tile_id,
                    "width": width,
                    "height": height,
                    "nw": nw,
                    "ne": ne,
                    "sw": sw,
                    "min_x": min_x,
                    "max_x": max_x,
                    "min_y": min_y,
                    "max_y": max_y,
                    "span_x": abs(max_x - min_x),
                    "span_y": abs(max_y - min_y),
                    "png_bytes": png_bytes,
                    "png_base64": png_base64,
                    "non_zero_count": parsed_map.get("non_zero_count", 0),
                    "timestamp": time.time(),
                    "floor": floor_level,
                    "z": cur_z or 0.0,
                }
                self.local_map_tiles.append(new_tile)
                if len(self.local_map_tiles) > 150:
                    self.local_map_tiles.pop(0)
                self.latest_tile_id = tile_id
                self.tile_version += 1
                saved_tile = new_tile
                logger.info(f"📸 Captured new local map keyframe #{self.tile_counter} at ({int(center_x)}, {int(center_y)}) [total in {self.active_cell_id}: {len(self.local_map_tiles)}]")

        # Persist tile immediately to disk
        if saved_tile:
            self._save_tile_to_disk(saved_tile, self.active_cell_id)

    def clear_tiles(self, target_cell_id: str | None = None):
        cell_to_clear = self._sanitize_cell_id(target_cell_id) if target_cell_id else self.active_cell_id
        with self.lock:
            if cell_to_clear == self.active_cell_id:
                self.local_map_tiles.clear()
                self.tile_version += 1
                self.tile_counter = 0
                self.latest_local_map = None
                self.latest_tile_id = None
        # Clear files on disk for specified cell
        try:
            cell_dir = self._get_cell_dir(cell_to_clear)
            for f in cell_dir.glob("*.png"):
                f.unlink(missing_ok=True)
            manifest = cell_dir / "manifest.json"
            if manifest.exists():
                manifest.unlink(missing_ok=True)
            self._update_disk_index(cell_to_clear)
        except Exception:
            pass
        logger.info(f"🧹 Local map composite tiles cleared for '{cell_to_clear}'.")

    def get_tile_bytes(self, tile_id: str, cell_id: str = None) -> bytes | None:
        if cell_id:
            safe_cid = self._sanitize_cell_id(cell_id)
            p = self._get_cell_dir(safe_cid) / f"{tile_id}.png"
            if p.exists():
                return p.read_bytes()
        with self.lock:
            for t in self.local_map_tiles:
                if t["id"] == tile_id:
                    return t["png_bytes"]
        # Fallback search on disk
        for p in MAPS_DB_DIR.rglob(f"{tile_id}.png"):
            if p.exists():
                return p.read_bytes()
        return None

    def _run_loop(self):
        while self.running:
            if not self.is_connected:
                try:
                    self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                    self.sock.settimeout(3.0)
                    self.sock.connect((self.host, self.port))
                    self.sock.settimeout(5.0)
                    self.is_connected = True
                    logger.info(f"✨ CONNECTED to Fallout 4 Pip-Boy Companion Server on {self.host}:{self.port}! Waiting for server handshake...")
                except Exception:
                    self.is_connected = False
                    if self.sock:
                        try:
                            self.sock.close()
                        except Exception:
                            pass
                    time.sleep(2.0)
                    continue

            # Connected loop
            try:
                now = time.time()
                # Fast 3.0s heartbeat keeps Bethesda socket connection alive without dropping
                if self.latest_handshake and (now - self.last_heartbeat_time >= 3.0):
                    self._send_heartbeat()

                # Safe gentle auto-poll every 8 seconds, pausing 6s after loading screens/cell transitions
                if self.latest_handshake and (now - self.last_map_request_time >= 8.0) and (now - self.last_cell_switch_time >= 6.0):
                    self.request_local_map()

                # Read 5-byte message header: <I length, <B channel
                hdr = self._recv_exact(5)
                if not hdr:
                    self.is_connected = False
                    if self.sock:
                        try:
                            self.sock.close()
                        except Exception:
                            pass
                    time.sleep(4.0)
                    continue

                length, channel = struct.unpack('<IB', hdr)
                payload = self._recv_exact(length) if length > 0 else b''
                if length > 0 and payload is None:
                    self.is_connected = False
                    continue

                if channel == CH_HEARTBEAT:
                    pass
                elif channel == CH_HANDSHAKE:
                    try:
                        self.latest_handshake = json.loads(payload.decode('utf-8'))
                        logger.info(f"Handshake received: {self.latest_handshake}")
                        self.request_local_map()
                    except Exception:
                        pass
                elif channel == CH_LOCAL_MAP_UPDATE:
                    parsed_map = self._parse_local_map_payload(payload)
                    if parsed_map:
                        with self.lock:
                            self.latest_local_map = parsed_map
                        self._add_local_map_tile(parsed_map)
                        logger.info(f"🗺️ Received LocalMapUpdate ({parsed_map['width']}x{parsed_map['height']} px, total tiles: {len(self.local_map_tiles)})!")
                elif channel == CH_DATABASE_UPDATE:
                    # Database state sync (inventory, player stats, coords)
                    pass

            except socket.timeout:
                # Timeout is normal when no packets arrive; continue loop
                continue
            except Exception as e:
                logger.warning(f"Pip-Boy companion connection error: {e}")
                self.is_connected = False
                if self.sock:
                    try:
                        self.sock.close()
                    except Exception:
                        pass
                time.sleep(1.0)

    def get_status(self):
        with self.lock:
            tiles_manifest = [
                {
                    "id": t["id"],
                    "width": t["width"],
                    "height": t["height"],
                    "nw": t["nw"],
                    "ne": t["ne"],
                    "sw": t["sw"],
                    "min_x": t["min_x"],
                    "max_x": t["max_x"],
                    "min_y": t["min_y"],
                    "max_y": t["max_y"],
                    "span_x": t["span_x"],
                    "span_y": t["span_y"],
                    "floor": t.get("floor", 0),
                    "z": t.get("z", 0.0),
                    "timestamp": t["timestamp"],
                }
                for t in self.local_map_tiles
            ]
            lm_json = None
            if self.latest_local_map:
                lm_json = {
                    "width": self.latest_local_map["width"],
                    "height": self.latest_local_map["height"],
                    "nw": self.latest_local_map["nw"],
                    "ne": self.latest_local_map["ne"],
                    "sw": self.latest_local_map["sw"],
                    "png_base64": self.latest_local_map["png_base64"],
                    "timestamp": self.latest_local_map["timestamp"],
                }
            return {
                "connected": self.is_connected,
                "host": self.host,
                "port": self.port,
                "handshake": self.latest_handshake,
                "has_local_map": (len(self.local_map_tiles) > 0 or self.latest_local_map is not None),
                "local_map": lm_json,
                "tile_count": len(self.local_map_tiles),
                "tile_version": self.tile_version,
                "latest_tile_id": self.latest_tile_id,
                "tiles_manifest": tiles_manifest,
                "active_cell_id": self.active_cell_id,
                "active_cell_name": self.active_cell_name,
                "last_known_coords": self.last_known_coords,
                "player_marker": self.player_marker,
                "all_facilities": self.get_all_mapped_cells(),
                "is_persistent": True,
            }


# Global singleton instance
companion_client = PipBoyCompanionClient()

