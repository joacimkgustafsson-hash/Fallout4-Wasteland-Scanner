"""
Wasteland Scanner — Companion App Network Protocol Client
=========================================================
Interoperable Companion Protocol client for Fallout 4 (PC, PlayStation 4/5, and Xbox):
  - Broadcasts UDP autodiscovery probes on port 28000 to locate active Fallout 4 instances on LAN/Wi-Fi.
  - Connects via TCP port 27000 and maintains a background heartbeat (Channel 0).
  - Decodes live JSON handshakes (Channel 1), full/delta binary database trees (Channel 3: player stats,
    live GPS coordinates & compass heading, cell transitions, inventory items, quests, and settlements),
    and 8-bit phosphor Local Map frames (Channel 4).
  - Persists captured map keyframes per interior cell or Commonwealth worldspace under ``local_maps_db/``,
    and incrementally stitches multi-floor interiors into crisp single-layer composites using seam-carved
    Voronoi blending.
"""

import socket
import struct
import json
import time
import threading
import zlib
import base64
import math
import array
import logging
from pathlib import Path
import sys

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("PipBoyCompanion")

# When running from a PyInstaller executable, store discovered map tiles beside the .exe
# so exploration progress persists across restarts; in source mode, store beside this script.
if getattr(sys, 'frozen', False):
    MAPS_DB_DIR = Path(sys.executable).resolve().parent / "local_maps_db"
else:
    MAPS_DB_DIR = Path(__file__).resolve().parent / "local_maps_db"
MAPS_DB_DIR.mkdir(parents=True, exist_ok=True)

# Bethesda Pip-Boy Companion network ports
FALLOUT_TCP_PORT = 27000
FALLOUT_UDP_PORT = 28000

# Binary framing channel IDs (<uint32 length><uint8 channel><payload>)
CH_HEARTBEAT = 0
CH_HANDSHAKE = 1
CH_BUSY = 2
CH_DATABASE_UPDATE = 3
CH_LOCAL_MAP_UPDATE = 4
CH_COMMAND_REQUEST = 5
CH_COMMAND_RESPONSE = 6

# RPC command ID sent on Channel 5 to trigger an on-demand LocalMapUpdate packet
CMD_REQUEST_LOCAL_MAP = 13


def encode_png_rgba(width: int, height: int, rgba_bytes: bytes) -> bytes:
    """
    Encode an RGBA byte buffer into a standard 32-bit PNG using only stdlib ``zlib`` and ``struct``.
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


def _paeth_predictor(a: int, b: int, c: int) -> int:
    p = a + b - c
    pa = abs(p - a)
    pb = abs(p - b)
    pc = abs(p - c)
    if pa <= pb and pa <= pc:
        return a
    if pb <= pc:
        return b
    return c


def decode_png_rgba(png_bytes: bytes) -> tuple[int, int, bytes]:
    """Pure Python zero-dependency PNG RGBA decoder using zlib and struct."""
    if len(png_bytes) < 8 or png_bytes[:8] != b'\x89PNG\r\n\x1a\n':
        return 0, 0, b''
    offset = 8
    idat = bytearray()
    width, height = 0, 0
    while offset < len(png_bytes):
        if offset + 8 > len(png_bytes):
            break
        length, ctype = struct.unpack('>II', png_bytes[offset:offset+8])
        chunk_data = png_bytes[offset+8 : offset+8+length]
        if ctype == 0x49484452:  # IHDR
            width, height = struct.unpack('>II', chunk_data[:8])
        elif ctype == 0x49444154:  # IDAT
            idat.extend(chunk_data)
        offset += 8 + length + 4
    if not idat or width == 0 or height == 0:
        return 0, 0, b''
    try:
        raw = zlib.decompress(bytes(idat))
        bpp = 4
        row_bytes = width * bpp
        stride = row_bytes + 1
        # Fast path when all scanlines use PNG filter 0 (None)
        if all(raw[y * stride] == 0 for y in range(height)):
            lines = [raw[y * stride + 1 : (y + 1) * stride] for y in range(height)]
            return width, height, b''.join(lines)

        out = bytearray(height * row_bytes)
        prev = bytearray(row_bytes)
        for y in range(height):
            row_off = y * stride
            ftype = raw[row_off]
            scan = raw[row_off + 1 : row_off + stride]
            cur = bytearray(row_bytes)
            if ftype == 0:
                cur[:] = scan
            elif ftype == 1:
                for i in range(row_bytes):
                    a = cur[i - bpp] if i >= bpp else 0
                    cur[i] = (scan[i] + a) & 0xFF
            elif ftype == 2:
                for i in range(row_bytes):
                    cur[i] = (scan[i] + prev[i]) & 0xFF
            elif ftype == 3:
                for i in range(row_bytes):
                    a = cur[i - bpp] if i >= bpp else 0
                    cur[i] = (scan[i] + ((a + prev[i]) >> 1)) & 0xFF
            elif ftype == 4:
                for i in range(row_bytes):
                    a = cur[i - bpp] if i >= bpp else 0
                    b = prev[i]
                    c = prev[i - bpp] if i >= bpp else 0
                    cur[i] = (scan[i] + _paeth_predictor(a, b, c)) & 0xFF
            else:
                cur[:] = scan
            out[y * row_bytes : (y + 1) * row_bytes] = cur
            prev = cur
        return width, height, bytes(out)
    except Exception:
        return 0, 0, b''


# Precomputed 8-bit phosphor luminance -> Pip-Boy Green RGBA LUT.
# Keeps Green channel == raw val so composite stitching retains exact signal strength,
# smoothly tapers faint Fog-of-War fringes to zero alpha, and gives crisp opaque walls.
def _build_phosphor_lut() -> tuple[bytes, ...]:
    lut = []
    for val in range(256):
        if val == 0:
            lut.append(b'\x00\x00\x00\x00')
        else:
            r = int(val * 0.13)
            g = val
            b = int(val * 0.33)
            if val < 28:
                a = int(val * 2.15)
            elif val >= 140:
                a = int(min(255, 165 + (val - 140) * 0.82))
            else:
                a = int(min(255, 32 + val * 0.88))
            lut.append(bytes((r, g, b, a)))
    return tuple(lut)


_PHOSPHOR_RGBA_LUT = _build_phosphor_lut()
# Pure radial Voronoi distance for all visible map pixels (>=24), while penalizing only
# ultra-faint (<24) Fog-of-War edge fade so outer border haze yields to explored captures
# without ever letting off-center bright walls dilate across tile boundaries.
_CONSOLIDATE_GBIAS_LUT = tuple(
    0.0 if (g == 0 or g >= 24) else (20.0 - g * 0.5)
    for g in range(256)
)


def _crop_rgba_stride_and_border(tw: int, th: int, rgba: bytes, active_w: int, clear_border: bool = True) -> bytes:
    """Slice active_w pixels per row from stride-padded RGBA buffer and optionally zero 1px UV-clamp perimeter."""
    src_stride = tw * 4
    dst_stride = active_w * 4
    out = bytearray(active_w * th * 4)
    for ry in range(th):
        s_off = ry * src_stride
        d_off = ry * dst_stride
        out[d_off : d_off + dst_stride] = rgba[s_off : s_off + dst_stride]
    if clear_border and active_w >= 4 and th >= 4:
        out[0:dst_stride] = b'\x00' * dst_stride
        out[(th - 1) * dst_stride : th * dst_stride] = b'\x00' * dst_stride
        for ry in range(1, th - 1):
            r_off = ry * dst_stride
            out[r_off : r_off + 4] = b'\x00\x00\x00\x00'
            out[r_off + dst_stride - 4 : r_off + dst_stride] = b'\x00\x00\x00\x00'
    return bytes(out)


def _detect_padded_active_width(tw: int, th: int, rgba: bytes, span_x: float, span_y: float) -> int:
    """Detect zero-padded DirectX stride trailing columns (e.g., 960x540 stored inside 1024x540)."""
    if tw <= 0 or th <= 0 or span_y <= 0:
        return tw
    aspect = span_x / span_y
    if abs(aspect - (16.0 / 9.0)) > 0.05:
        return tw
    expected_w = int(round(th * aspect))
    if not (0 < expected_w < tw):
        return tw
    row_stride = tw * 4
    for ry in range(th):
        r_off = ry * row_stride
        for sx in range(expected_w, tw):
            if rgba[r_off + sx * 4 + 3] != 0:
                return tw
    return expected_w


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
    """Background TCP/UDP client for live Fallout 4 Pip-Boy protocol telemetry and local automapping."""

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
        # Default cleanly to Commonwealth exterior so fresh PS5/console sessions never pollute a dungeon folder
        self.active_cell_id = "Commonwealth"
        self.active_cell_name = "Commonwealth Exterior"
        self.local_map_tiles = []
        self.tile_counter = 0
        self.tile_version = 0
        self.latest_tile_id = None
        self.last_known_coords = None
        self.player_marker = None
        self.current_player_z = None
        self.base_z = None
        self.floor_z_centers = {}
        self.last_map_request_time = 0
        self.last_map_request_pos = None
        self.last_heartbeat_time = 0
        self.last_cell_switch_time = 0
        self.lock = threading.Lock()
        self.consolidate_lock = threading.Lock()

        # Live Channel 3 (DatabaseUpdate) node store and extracted telemetry snapshot
        self.db_nodes = {}
        self.db_state = {}
        self.last_db_extract_time = 0.0
        self.cell_resolver = None

        # Load any existing persistent tiles from disk without creating empty folders upfront
        self._load_cell_from_disk(self.active_cell_id)

    def set_cell_resolver(self, resolver):
        """Register a callback(curr_cell, curr_worldspace) -> (canonical_cell_id, display_name)."""
        self.cell_resolver = resolver

    @staticmethod
    def _serialize_tile_meta(t: dict) -> dict:
        meta = {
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
            "is_composite": bool(t.get("is_composite") or str(t.get("id", "")).startswith("composite")),
            "timestamp": t["timestamp"],
        }
        if "original_sections" in t:
            meta["original_sections"] = t["original_sections"]
        if "anchor_x" in t and "anchor_y" in t:
            meta["anchor_x"] = t["anchor_x"]
            meta["anchor_y"] = t["anchor_y"]
        return meta

    @staticmethod
    def _is_exterior_worldspace(cell_id: str | None) -> bool:
        return (cell_id or "") in ("Commonwealth", "DLC03FarHarbor", "TheIsland", "NukaWorld")

    def _classify_z_floor(self, z: float | None, is_exterior: bool = False) -> int | None:
        """
        Map player Z elevation to an integer floor level using cell-local clusters.
        Exteriors (Commonwealth / Far Harbor) always stay on Floor 0 so terrain hills do not fragment the map.
        Must be called with self.lock held.
        """
        if is_exterior or self._is_exterior_worldspace(self.active_cell_id):
            return 0
        if z is None:
            return None
        if self.base_z is None:
            self.base_z = z
            self.floor_z_centers[0] = z
            return 0

        centers = self.floor_z_centers if self.floor_z_centers else {0: self.base_z}
        nearest_fl, nearest_z = min(centers.items(), key=lambda kv: abs(z - kv[1]))
        dz = z - nearest_z
        if abs(dz) <= 105.0:
            return int(nearest_fl)

        # Typical FO4 interior story height is 256 (Vault/Industrial) to 384 (Towers/Hospitals).
        if abs(dz) < 410.0:
            cand = int(nearest_fl) + (1 if dz > 0 else -1)
        else:
            cand = int(round((z - self.base_z) / 256.0))
        while cand in self.floor_z_centers and abs(z - self.floor_z_centers[cand]) > 140.0:
            cand += 1 if dz > 0 else -1
        self.floor_z_centers[cand] = z
        return cand

    def set_player_z(self, z: float, cell_id: str | None = None):
        """Set current player Z (elevation) to map vertical dungeon floors."""
        with self.lock:
            if cell_id and self._sanitize_cell_id(cell_id) != self.active_cell_id:
                return
            self.current_player_z = z
            is_ext = self._is_exterior_worldspace(self.active_cell_id)
            fl = self._classify_z_floor(z, is_exterior=is_ext)
            if fl is None:
                fl = 0
            if self.player_marker:
                self.player_marker["z"] = round(z, 1)
                self.player_marker["floor"] = fl

    def _estimate_floor_from_overlap(self, cx: float, cy: float) -> int:
        """Fallback when no Z telemetry is available: keep tiles on Floor 0 instead of
        creating runaway phantom negative floors (-1 .. -99) on every snapshot."""
        return 0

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
            self.db_nodes = {}
            self.db_state = {}
            self.last_db_extract_time = 0.0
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
            pm = self.player_marker
            if pm is not None:
                self.last_map_request_pos = (pm["x"], pm["y"], pm.get("cell_id"))
            return True
        except Exception as e:
            logger.warning(f"Failed to send RequestLocalMapSnapshot: {e}")
            return False

    def _send_heartbeat(self):
        """Send a 5-byte Channel 0 keep-alive heartbeat packet to Fallout 4."""
        if not self.is_connected or not self.sock:
            return
        try:
            # 5 bytes: 4 bytes length 0, 1 byte channel 0
            self.sock.sendall(b'\x00\x00\x00\x00\x00')
            self.last_heartbeat_time = time.time()
        except Exception:
            pass

    def _recv_exact(self, num_bytes):
        """Block until ``num_bytes`` are read from the TCP socket, or return None on EOF/stop."""
        buf = bytearray()
        while len(buf) < num_bytes and self.running:
            chunk = self.sock.recv(num_bytes - len(buf))
            if not chunk:
                return None
            buf.extend(chunk)
        return bytes(buf)

    def _parse_local_map_payload(self, payload):
        """
        Parse a Channel 4 LocalMapUpdate binary frame:
          - 32-byte header: width, height (uint32), NW/NE/SW world-space corner coords (float32).
          - Remainder: 8-bit grayscale phosphor pixels (cropped from DirectX stride if padded).
        Returns encoded PNG bytes, base64 data URI, and corner bounds, or None for blank frames.
        """
        if len(payload) < 32:
            return None
        
        width = struct.unpack('<I', payload[0:4])[0]
        height = struct.unpack('<I', payload[4:8])[0]
        nw_x, nw_y = struct.unpack('<ff', payload[8:16])
        ne_x, ne_y = struct.unpack('<ff', payload[16:24])
        sw_x, sw_y = struct.unpack('<ff', payload[24:32])

        orig_width = width
        payload_bytes = len(payload) - 32
        if height <= 0 or orig_width <= 0 or payload_bytes < orig_width * height:
            return None
        stride = payload_bytes // height if payload_bytes >= orig_width * height else orig_width
        if stride < orig_width:
            stride = orig_width

        # Slice only the active image width per row from DirectX stride-padded scanlines (e.g. 960 inside 1024).
        span_x_raw = math.hypot(ne_x - nw_x, ne_y - nw_y)
        span_y_raw = math.hypot(sw_x - nw_x, sw_y - nw_y)
        active_w = orig_width
        if active_w == stride and span_y_raw > 0 and abs((span_x_raw / span_y_raw) - (16.0 / 9.0)) < 0.05:
            expected_w = int(round(height * (span_x_raw / span_y_raw)))
            if 0 < expected_w < stride:
                has_tail = False
                for ry in range(height):
                    r_off = 32 + ry * stride
                    if any(payload[r_off + expected_w : r_off + stride]):
                        has_tail = True
                        break
                if not has_tail:
                    active_w = expected_w

        if stride == active_w:
            raw_buf = bytearray(payload[32 : 32 + active_w * height])
        else:
            raw_buf = bytearray(active_w * height)
            for ry in range(height):
                src_off = 32 + ry * stride
                dst_off = ry * active_w
                raw_buf[dst_off : dst_off + active_w] = payload[src_off : src_off + active_w]
        width = active_w

        # Zero the outermost 1px DirectX UV-clamp viewport border so seams never leak streaks across adjacent rooms.
        if width >= 4 and height >= 4:
            raw_buf[0:width] = b'\x00' * width
            raw_buf[(height - 1) * width : height * width] = b'\x00' * width
            for ry in range(1, height - 1):
                r_off = ry * width
                raw_buf[r_off] = 0
                raw_buf[r_off + width - 1] = 0

        raw_pixels = bytes(raw_buf)
        if not getattr(self, "_logged_map_stride", False):
            self._logged_map_stride = True
            logger.info(
                f"📐 LocalMap frame geometry: header={orig_width}x{height}, stride={stride}, "
                f"active={width}x{height}, span=({span_x_raw:.1f}x{span_y_raw:.1f})"
            )

        # Convert 8-bit phosphor luminance into Pip-Boy Green RGBA via precomputed LUT
        lut = _PHOSPHOR_RGBA_LUT
        rgba = b''.join(lut[val] for val in raw_pixels)
        non_zero_count = len(raw_pixels) - raw_pixels.count(0)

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
        cell_dir = MAPS_DB_DIR / safe_id
        manifest_file = cell_dir / "manifest.json"
        if not manifest_file.exists():
            return
        try:
            with open(manifest_file, "r", encoding="utf-8") as f:
                data = json.load(f)
            if isinstance(data.get("base_z"), (int, float)):
                self.base_z = float(data["base_z"])
            saved_centers = data.get("floor_z_centers")
            if isinstance(saved_centers, dict):
                self.floor_z_centers = {int(k): float(v) for k, v in saved_centers.items()}

            raw_tiles = data.get("tiles", [])
            loaded_tiles = []
            max_tile_num = 0
            floor_z_accum = {}
            for t in raw_tiles:
                tid = t["id"]
                png_path = cell_dir / f"{tid}.png"
                if not png_path.exists():
                    continue
                if self._is_exterior_worldspace(safe_id):
                    t["floor"] = 0
                if tid.startswith("tile_"):
                    parts = tid.split("_")
                    if len(parts) >= 2 and parts[1].isdigit():
                        max_tile_num = max(max_tile_num, int(parts[1]))
                is_comp = bool(t.get("is_composite") or str(tid).startswith("composite"))
                if "nw" in t and "ne" in t and "sw" in t:
                    t.update(compute_tile_bounds(t["nw"], t["ne"], t["sw"]))
                png_bytes = png_path.read_bytes()
                # Repair legacy stride-padded raw tiles (e.g. 1024x540 with empty 960..1023 padding) in-place on load
                if not is_comp and len(png_bytes) >= 24 and "span_x" in t and "span_y" in t:
                    try:
                        pw, ph = struct.unpack('>II', png_bytes[16:24])
                        aspect = t["span_x"] / t["span_y"] if t["span_y"] > 0 else 0.0
                        if ph > 0 and abs(aspect - (16.0 / 9.0)) <= 0.05:
                            exp_w = int(round(ph * aspect))
                            if 0 < exp_w < pw:
                                rw, rh, r_rgba = decode_png_rgba(png_bytes)
                                aw = _detect_padded_active_width(rw, rh, r_rgba, t["span_x"], t["span_y"])
                                if aw < rw:
                                    cropped = _crop_rgba_stride_and_border(rw, rh, r_rgba, aw, clear_border=True)
                                    png_bytes = encode_png_rgba(aw, rh, cropped)
                                    png_path.write_bytes(png_bytes)
                                    t["width"] = aw
                                    t["height"] = rh
                                    logger.info(f"✂️ Repaired stride-padded tile '{tid}': {rw}x{rh} -> {aw}x{rh}")
                    except Exception:
                        pass
                b64_str = f"data:image/png;base64,{base64.b64encode(png_bytes).decode('ascii')}"
                fl = int(t.get("floor", 0))
                tz = float(t.get("z", 0.0) or 0.0)
                if tz != 0.0 and not self._is_exterior_worldspace(safe_id):
                    floor_z_accum.setdefault(fl, []).append(tz)
                loaded_tiles.append({
                    **t,
                    "floor": fl,
                    "is_composite": is_comp,
                    "png_bytes": png_bytes,
                    "png_base64": b64_str,
                })
            if not self.floor_z_centers and floor_z_accum:
                self.floor_z_centers = {fl: sum(zs) / len(zs) for fl, zs in floor_z_accum.items()}
                if self.base_z is None and 0 in self.floor_z_centers:
                    self.base_z = self.floor_z_centers[0]
            self.local_map_tiles = loaded_tiles
            self.tile_counter = max(len(loaded_tiles), max_tile_num)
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
                        "z": round(float(last_t.get("z", 0.0) or 0.0), 1),
                        "floor": int(last_t.get("floor", 0)),
                        "heading": 0.0,
                        "updated_at": last_t.get("timestamp", time.time()),
                        "cell_id": safe_id,
                        "is_exterior": self._is_exterior_worldspace(safe_id)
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
            with self.lock:
                if self.active_cell_id != cell_id:
                    return
                manifest_data = {
                    "cell_id": cell_id,
                    "location_name": self.active_cell_name,
                    "updated_at": time.time(),
                    "tiles": [self._serialize_tile_meta(t) for t in self.local_map_tiles],
                }
                if self.base_z is not None:
                    manifest_data["base_z"] = round(self.base_z, 2)
                if self.floor_z_centers:
                    manifest_data["floor_z_centers"] = {
                        str(k): round(v, 2) for k, v in sorted(self.floor_z_centers.items())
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

            with self.lock:
                floors = sorted({int(t.get("floor", 0)) for t in self.local_map_tiles})
                tile_count = len(self.local_map_tiles)
            idx_data[cell_id] = {
                "cell_id": cell_id,
                "location_name": self.active_cell_name,
                "tile_count": tile_count,
                "floors": floors,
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
                return [self._serialize_tile_meta(t) for t in self.local_map_tiles]
        cell_dir = self._get_cell_dir(safe_id)
        manifest_file = cell_dir / "manifest.json"
        if manifest_file.exists():
            try:
                with open(manifest_file, "r", encoding="utf-8") as f:
                    data = json.load(f)
                return [self._serialize_tile_meta(t) for t in data.get("tiles", [])]
            except Exception:
                pass
        return []

    def _render_floor_composite(self, cell_dir: Path, floor: int, floor_tiles: list[dict], comp_id: str | None = None) -> tuple[dict, bytes] | None:
        """
        Stitch all tiles belonging to a single floor (or spatial sector) into an isotropic, pixel-grid-aligned
        composite PNG using pure radial Voronoi + persisted score maps (zero wall dilation).
        """
        target_comp_id = comp_id or f"composite_f{floor}"
        composites = [t for t in floor_tiles if t.get("is_composite") or str(t.get("id", "")).startswith("composite")]
        raw_tiles = [t for t in floor_tiles if t not in composites]

        # Keep composites always; deduplicate nearly identical raw captures (<110 units) keeping richer coverage
        kept_raw = []
        for t in sorted(raw_tiles, key=lambda x: (x.get("non_zero_count", 0), x.get("timestamp", 0.0)), reverse=True):
            tcx = (t["min_x"] + t["max_x"]) / 2.0
            tcy = (t["min_y"] + t["max_y"]) / 2.0
            if any(math.hypot(tcx - (s["min_x"] + s["max_x"]) / 2.0, tcy - (s["min_y"] + s["max_y"]) / 2.0) < 110.0 for s in kept_raw):
                continue
            kept_raw.append(t)

        ordered_tiles = composites + sorted(kept_raw, key=lambda x: x.get("timestamp", 0.0))
        if not ordered_tiles:
            return None

        total_min_x = min(t["min_x"] for t in ordered_tiles)
        total_max_x = max(t["max_x"] for t in ordered_tiles)
        total_min_y = min(t["min_y"] for t in ordered_tiles)
        total_max_y = max(t["max_y"] for t in ordered_tiles)

        span_x = total_max_x - total_min_x
        span_y = total_max_y - total_min_y
        if span_x <= 0 or span_y <= 0:
            return None

        # Determine native isotropic scale from active raw tile geometry (prefer height/span_y if width was 1024-padded)
        ref_src = kept_raw if kept_raw else ordered_tiles
        scale_candidates = []
        for rt in ref_src:
            sx = rt.get("span_x", rt["max_x"] - rt["min_x"])
            sy = rt.get("span_y", rt["max_y"] - rt["min_y"])
            rw = rt.get("width", 0)
            rh = rt.get("height", 0)
            is_c = bool(rt.get("is_composite") or str(rt.get("id", "")).startswith("composite"))
            if not is_c and sx > 0 and sy > 0 and rw > 0 and rh > 0 and abs((sx / sy) - (16.0 / 9.0)) <= 0.05:
                active_rw = min(rw, int(round(rh * (sx / sy))))
                scale_candidates.append(active_rw / sx)
                scale_candidates.append(rh / sy)
            else:
                if sx > 0 and rw > 0:
                    scale_candidates.append(rw / sx)
                if sy > 0 and rh > 0:
                    scale_candidates.append(rh / sy)
        scale = min(scale_candidates) if scale_candidates else 0.24801587

        MAX_DIM = 4096
        base_comp = composites[0] if len(composites) == 1 else None
        snapped_to_comp = False
        if base_comp and base_comp.get("width", 0) > 0 and base_comp.get("height", 0) > 0:
            c_sx = base_comp["max_x"] - base_comp["min_x"]
            c_sy = base_comp["max_y"] - base_comp["min_y"]
            if c_sx > 0 and c_sy > 0:
                comp_scale = base_comp["width"] / c_sx
                if abs(comp_scale - scale) <= 5e-4:
                    k_left = max(0, int(math.ceil((base_comp["min_x"] - total_min_x) * comp_scale)))
                    k_top = max(0, int(math.ceil((total_max_y - base_comp["max_y"]) * comp_scale)))
                    cand_min_x = base_comp["min_x"] - (k_left / comp_scale)
                    cand_max_y = base_comp["max_y"] + (k_top / comp_scale)
                    cand_w = max(k_left + base_comp["width"], int(math.ceil((total_max_x - cand_min_x) * comp_scale)))
                    cand_h = max(k_top + base_comp["height"], int(math.ceil((cand_max_y - total_min_y) * comp_scale)))
                    if cand_w <= MAX_DIM and cand_h <= MAX_DIM:
                        scale = comp_scale
                        total_min_x = cand_min_x
                        total_max_y = cand_max_y
                        out_w = max(100, cand_w)
                        out_h = max(100, cand_h)
                        total_max_x = total_min_x + (out_w / scale)
                        total_min_y = total_max_y - (out_h / scale)
                        span_x = total_max_x - total_min_x
                        span_y = total_max_y - total_min_y
                        snapped_to_comp = True

        if not snapped_to_comp:
            out_w = int(round(span_x * scale))
            out_h = int(round(span_y * scale))
            if out_w > MAX_DIM or out_h > MAX_DIM:
                downscale = MAX_DIM / max(out_w, out_h)
                scale *= downscale
                out_w = int(round(span_x * scale))
                out_h = int(round(span_y * scale))
            out_w = max(100, out_w)
            out_h = max(100, out_h)
            total_max_x = total_min_x + (out_w / scale)
            total_min_y = total_max_y - (out_h / scale)
            span_x = total_max_x - total_min_x
            span_y = total_max_y - total_min_y

        canvas = bytearray(out_w * out_h * 4)
        cost_buf = array.array('f', [1e9]) * (out_w * out_h)
        gb = _CONSOLIDATE_GBIAS_LUT

        processed_sections = 0
        total_original_sections = 0
        z_samples = []

        for t in ordered_tiles:
            tile_p = cell_dir / f"{t['id']}.png"
            if not tile_p.exists():
                continue
            tw, th, trgba = decode_png_rgba(tile_p.read_bytes())
            if tw <= 0 or th <= 0:
                continue

            is_comp = bool(t.get("is_composite") or str(t.get("id", "")).startswith("composite"))
            t_span_x = t["max_x"] - t["min_x"]
            t_span_y = t["max_y"] - t["min_y"]
            if t_span_x <= 0 or t_span_y <= 0:
                continue

            active_tw = tw if is_comp else _detect_padded_active_width(tw, th, trgba, t_span_x, t_span_y)

            comp_scores = None
            if is_comp:
                score_p = cell_dir / f"{t['id']}.scores"
                if score_p.exists():
                    try:
                        s_raw = zlib.decompress(score_p.read_bytes())
                        arr_s = array.array('H')
                        arr_s.frombytes(s_raw)
                        if len(arr_s) == tw * th:
                            comp_scores = arr_s
                    except Exception:
                        comp_scores = None

            dx_start = int(round((t["min_x"] - total_min_x) * scale))
            dy_start = int(round((total_max_y - t["max_y"]) * scale))
            dw = max(1, int(round(t_span_x * scale)))
            dh = max(1, int(round(t_span_y * scale)))

            nw = t.get("nw")
            ne = t.get("ne")
            sw = t.get("sw")
            is_rotated = (
                nw is not None and ne is not None and sw is not None
                and (abs(ne["y"] - nw["y"]) > 2.0 or abs(sw["x"] - nw["x"]) > 2.0)
            )

            # Exact 1:1 non-resampled blit when incremental composite grid aligns with out_w/out_h
            if (
                is_comp
                and not is_rotated
                and processed_sections == 0
                and dw == tw
                and dh == th
                and dx_start >= 0
                and dy_start >= 0
                and dx_start + tw <= out_w
                and dy_start + th <= out_h
            ):
                row_bytes = tw * 4
                for sy in range(th):
                    s_row = sy * row_bytes
                    if not any(trgba[s_row : s_row + row_bytes]):
                        continue
                    d_row = ((dy_start + sy) * out_w + dx_start) * 4
                    canvas[d_row : d_row + row_bytes] = trgba[s_row : s_row + row_bytes]
                    dst_pix = (dy_start + sy) * out_w + dx_start
                    if comp_scores is not None:
                        src_pix = sy * tw
                        for sx in range(tw):
                            if trgba[s_row + sx * 4 + 3] == 0:
                                continue
                            q = comp_scores[src_pix + sx]
                            cost_buf[dst_pix + sx] = (q * 0.0001) if q < 65535 else 0.35
                    else:
                        for sx in range(tw):
                            if trgba[s_row + sx * 4 + 3] == 0:
                                continue
                            sg = trgba[s_row + sx * 4 + 1]
                            cost_buf[dst_pix + sx] = 0.38 + gb[sg]
                processed_sections += 1
                total_original_sections += int(t.get("original_sections", 1))
                tz = float(t.get("z", 0.0) or 0.0)
                if tz != 0.0:
                    z_samples.append(tz)
                continue

            half_tw = active_tw / 2.0
            half_th = th / 2.0
            aspect_y = (t_span_y / t_span_x) if t_span_x > 0 else (th / active_tw)
            nx_lut = [
                (((sx + 0.5 - half_tw) / half_tw) ** 2)
                for sx in range(active_tw)
            ]
            ny_lut = [
                ((((sy + 0.5 - half_th) / half_th) * aspect_y) ** 2)
                for sy in range(th)
            ]

            if not is_rotated:
                sx_map = [min(active_tw - 1, int((dx + 0.5) * active_tw / dw)) for dx in range(dw)]
                cx_min = max(0, dx_start)
                cx_max = min(out_w, dx_start + dw)
                dx_lo = cx_min - dx_start
                dx_hi = cx_max - dx_start
                sx_pairs = [
                    (dx_start + dx, sx_map[dx])
                    for dx in range(dx_lo, dx_hi)
                    if is_comp or (0 < sx_map[dx] < active_tw - 1)
                ]
                if sx_pairs:
                    for dy in range(dh):
                        cy = dy_start + dy
                        if cy < 0 or cy >= out_h:
                            continue
                        sy = min(th - 1, int((dy + 0.5) * th / dh))
                        if not is_comp and (sy <= 0 or sy >= th - 1):
                            continue
                        src_row = sy * tw * 4
                        if not any(trgba[src_row : src_row + active_tw * 4]):
                            continue
                        ny_val = 0.38 if is_comp else ny_lut[sy]
                        row_off = cy * out_w
                        src_pix_row = sy * tw
                        for cx, sx in sx_pairs:
                            s_idx = src_row + sx * 4
                            sa = trgba[s_idx + 3]
                            if sa == 0:
                                continue
                            sg = trgba[s_idx + 1]
                            if sg == 0:
                                continue
                            if is_comp:
                                if comp_scores is not None:
                                    q = comp_scores[src_pix_row + sx]
                                    score = (q * 0.0001) if q < 65535 else 1e9
                                else:
                                    score = 0.38 + gb[sg]
                            else:
                                score = nx_lut[sx] + ny_val + gb[sg]
                            pix_idx = row_off + cx
                            if score < cost_buf[pix_idx]:
                                cost_buf[pix_idx] = score
                                d_idx = pix_idx * 4
                                canvas[d_idx : d_idx + 4] = trgba[s_idx : s_idx + 4]
            else:
                # General affine inverse projection fallback for rotated captures
                ux = ne["x"] - nw["x"]
                uy = ne["y"] - nw["y"]
                vx = sw["x"] - nw["x"]
                vy = sw["y"] - nw["y"]
                det = ux * vy - uy * vx
                if abs(det) > 1e-6:
                    cx_min = max(0, dx_start)
                    cx_max = min(out_w, dx_start + dw)
                    cy_min = max(0, dy_start)
                    cy_max = min(out_h, dy_start + dh)
                    for cy in range(cy_min, cy_max):
                        wy = total_max_y - (cy + 0.5) / scale
                        row_off = cy * out_w
                        for cx in range(cx_min, cx_max):
                            wx = total_min_x + (cx + 0.5) / scale
                            dxw = wx - nw["x"]
                            dyw = wy - nw["y"]
                            u = (dxw * vy - dyw * vx) / det
                            v = (ux * dyw - uy * dxw) / det
                            if 0.0 <= u < 1.0 and 0.0 <= v < 1.0:
                                sx = min(active_tw - 1, int(u * active_tw))
                                sy = min(th - 1, int(v * th))
                                if not is_comp and (sx <= 0 or sx >= active_tw - 1 or sy <= 0 or sy >= th - 1):
                                    continue
                                s_idx = (sy * tw + sx) * 4
                                sa = trgba[s_idx + 3]
                                sg = trgba[s_idx + 1]
                                if sa == 0 or sg == 0:
                                    continue
                                if is_comp:
                                    if comp_scores is not None:
                                        q = comp_scores[sy * tw + sx]
                                        score = (q * 0.0001) if q < 65535 else 1e9
                                    else:
                                        score = 0.38 + gb[sg]
                                else:
                                    score = nx_lut[sx] + ny_lut[sy] + gb[sg]
                                pix_idx = row_off + cx
                                if score < cost_buf[pix_idx]:
                                    cost_buf[pix_idx] = score
                                    d_idx = pix_idx * 4
                                    canvas[d_idx : d_idx + 4] = trgba[s_idx : s_idx + 4]

            processed_sections += 1
            total_original_sections += int(t.get("original_sections", 1))
            tz = float(t.get("z", 0.0) or 0.0)
            if tz != 0.0:
                z_samples.append(tz)

        if processed_sections == 0:
            return None

        composite_bytes = encode_png_rgba(out_w, out_h, bytes(canvas))
        comp_id = target_comp_id
        comp_file = cell_dir / f"{comp_id}.png"
        comp_file.write_bytes(composite_bytes)

        # Persist quantized Voronoi scores alongside the composite for lossless incremental merges
        try:
            q_scores = array.array(
                'H',
                (65535 if c >= 1e8 else min(65534, max(0, int(round(c * 10000.0)))) for c in cost_buf)
            )
            (cell_dir / f"{comp_id}.scores").write_bytes(zlib.compress(q_scores.tobytes(), 3))
        except Exception:
            pass

        avg_z = round(sum(z_samples) / len(z_samples), 1) if z_samples else 0.0
        comp_meta = {
            "id": comp_id,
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
            "floor": floor,
            "z": avg_z,
            "is_composite": True,
            "timestamp": time.time(),
            "original_sections": total_original_sections,
        }
        return comp_meta, composite_bytes

    def consolidate_cell(self, cell_id: str, force: bool = False, target_floors: list[int] | None = None) -> dict:
        """
        Consolidate tiles per floor into one composite_f<floor>.png per level,
        preserving multi-floor elevation separation while eliminating seams and white holes.
        """
        safe_id = self._sanitize_cell_id(cell_id)
        cell_dir = self._get_cell_dir(safe_id)
        manifest_file = cell_dir / "manifest.json"

        with self.consolidate_lock:
            manifest_data = {}
            if manifest_file.exists():
                try:
                    with open(manifest_file, "r", encoding="utf-8") as f:
                        manifest_data = json.load(f)
                except Exception as e:
                    return {"ok": False, "reason": str(e)}

            if safe_id == self.active_cell_id:
                with self.lock:
                    tiles = [self._serialize_tile_meta(t) for t in self.local_map_tiles]
                    loc_name = self.active_cell_name
            else:
                tiles = manifest_data.get("tiles", [])
                loc_name = manifest_data.get("location_name", safe_id)

            if not tiles:
                return {"ok": False, "reason": "No tiles in manifest"}

            # Normalize outdoor tiles cleanly onto Floor 0
            floor_groups: dict[int, list[dict]] = {}
            for t in tiles:
                fl = 0 if self._is_exterior_worldspace(safe_id) else int(t.get("floor", 0))
                t["floor"] = fl
                floor_groups.setdefault(fl, []).append(t)

            target_set = set(target_floors) if target_floors is not None else set(floor_groups.keys())
            EXTERIOR_SECTOR_SIZE = 10000.0
            is_spatial_exterior = self._is_exterior_worldspace(safe_id)
            loose_files = list(cell_dir.glob("tile_*.png"))
            needs_work = force
            if is_spatial_exterior:
                if loose_files:
                    needs_work = True
                for t in tiles:
                    tid = str(t.get("id", ""))
                    if not (t.get("is_composite") or tid.startswith("composite")):
                        needs_work = True
                        break
            else:
                for fl in target_set:
                    ftiles = floor_groups.get(fl, [])
                    if len(ftiles) > 1:
                        needs_work = True
                    elif len(ftiles) == 1 and ftiles[0].get("id") != f"composite_f{fl}":
                        needs_work = True
            if not needs_work and not loose_files:
                return {"ok": True, "already_consolidated": True, "tile_count": len(tiles), "floors": sorted(floor_groups.keys())}

            logger.info(f"📦 Starting {'spatial sector ' if is_spatial_exterior else 'per-floor '}consolidation for '{safe_id}' across floors {sorted(floor_groups.keys())}...")

            new_tiles = []
            rendered_bytes: dict[str, bytes] = {}
            merged_source_ids: set[str] = set()
            total_size_kb = 0.0
            total_raw_sections = 0
            last_w, last_h = 0, 0
            floors_done = []

            for fl in sorted(floor_groups.keys(), reverse=True):
                ftiles = floor_groups[fl]
                if is_spatial_exterior:
                    # Keep any previously downscaled giant composite_f0 strictly as a low-res backdrop
                    # so new/revisited regions stitch at native 1:1 resolution into 10,000u spatial sectors!
                    legacy_backdrops = []
                    sector_buckets: dict[str, list[dict]] = {}
                    for t in ftiles:
                        tid = str(t.get("id", ""))
                        is_c = bool(t.get("is_composite") or tid.startswith("composite"))
                        tspan_x = max(1.0, float(t.get("span_x") or (t["max_x"] - t["min_x"])))
                        px_per_u = float(t.get("width", 0)) / tspan_x
                        if is_c and not tid.startswith("composite_sec_") and px_per_u < 0.16:
                            legacy_backdrops.append(t)
                            continue
                        if tid.startswith("composite_sec_"):
                            sec_id = tid
                        else:
                            tcx = (t["min_x"] + t["max_x"]) / 2.0
                            tcy = (t["min_y"] + t["max_y"]) / 2.0
                            gx = int(math.floor(tcx / EXTERIOR_SECTOR_SIZE))
                            gy = int(math.floor(tcy / EXTERIOR_SECTOR_SIZE))
                            sec_id = f"composite_sec_{gx}_{gy}"
                        sector_buckets.setdefault(sec_id, []).append(t)

                    for lt in legacy_backdrops:
                        kt_meta = self._serialize_tile_meta(lt)
                        new_tiles.append(kt_meta)
                        p_exist = cell_dir / f"{kt_meta['id']}.png"
                        if p_exist.exists():
                            total_size_kb += p_exist.stat().st_size / 1024.0
                            last_w, last_h = kt_meta["width"], kt_meta["height"]

                    for sec_id in sorted(sector_buckets.keys()):
                        stiles = sector_buckets[sec_id]
                        has_raw = any(not (st.get("is_composite") or str(st.get("id", "")).startswith("composite")) for st in stiles)
                        already_sec = (
                            not force
                            and not has_raw
                            and len(stiles) == 1
                            and stiles[0].get("id") == sec_id
                            and (cell_dir / f"{sec_id}.png").exists()
                        )
                        if already_sec:
                            kt_meta = self._serialize_tile_meta(stiles[0])
                            new_tiles.append(kt_meta)
                            p_exist = cell_dir / f"{kt_meta['id']}.png"
                            if p_exist.exists():
                                rendered_bytes[kt_meta["id"]] = p_exist.read_bytes()
                                total_size_kb += len(rendered_bytes[kt_meta["id"]]) / 1024.0
                                last_w, last_h = kt_meta["width"], kt_meta["height"]
                            continue

                        res = self._render_floor_composite(cell_dir, fl, stiles, comp_id=sec_id)
                        if res:
                            comp_meta, comp_bytes = res
                            new_tiles.append(comp_meta)
                            rendered_bytes[comp_meta["id"]] = comp_bytes
                            total_size_kb += len(comp_bytes) / 1024.0
                            last_w, last_h = comp_meta["width"], comp_meta["height"]
                            total_raw_sections += int(comp_meta.get("original_sections", len(stiles)))
                            if fl not in floors_done:
                                floors_done.append(fl)
                            for src_t in stiles:
                                if src_t["id"] != comp_meta["id"]:
                                    merged_source_ids.add(src_t["id"])
                        else:
                            for kt in stiles:
                                new_tiles.append(self._serialize_tile_meta(kt))
                    continue

                already_single = (
                    not force
                    and len(ftiles) == 1
                    and ftiles[0].get("id") == f"composite_f{fl}"
                    and (cell_dir / f"composite_f{fl}.png").exists()
                )
                if fl not in target_set or already_single:
                    for kt in ftiles:
                        kt_meta = self._serialize_tile_meta(kt)
                        new_tiles.append(kt_meta)
                        p_exist = cell_dir / f"{kt_meta['id']}.png"
                        if p_exist.exists():
                            rendered_bytes[kt_meta["id"]] = p_exist.read_bytes()
                            total_size_kb += len(rendered_bytes[kt_meta["id"]]) / 1024.0
                            last_w, last_h = kt_meta["width"], kt_meta["height"]
                    continue

                res = self._render_floor_composite(cell_dir, fl, ftiles)
                if res:
                    comp_meta, comp_bytes = res
                    new_tiles.append(comp_meta)
                    rendered_bytes[comp_meta["id"]] = comp_bytes
                    total_size_kb += len(comp_bytes) / 1024.0
                    last_w, last_h = comp_meta["width"], comp_meta["height"]
                    total_raw_sections += int(comp_meta.get("original_sections", len(ftiles)))
                    floors_done.append(fl)
                    for src_t in ftiles:
                        if src_t["id"] != comp_meta["id"]:
                            merged_source_ids.add(src_t["id"])
                else:
                    for kt in ftiles:
                        new_tiles.append(self._serialize_tile_meta(kt))

            if not new_tiles:
                return {"ok": False, "reason": "No valid floor tiles rendered"}

            kept_ids = {t["id"] for t in new_tiles}
            # Merge any new live tiles that arrived on the active cell while rendering ran
            extra_live_tiles = []
            if safe_id == self.active_cell_id:
                with self.lock:
                    for live_t in self.local_map_tiles:
                        lid = live_t["id"]
                        if lid not in kept_ids and lid not in merged_source_ids:
                            extra_live_tiles.append(live_t)

            deleted_count = 0
            for src_id in merged_source_ids:
                if src_id not in kept_ids:
                    old_p = cell_dir / f"{src_id}.png"
                    if old_p.exists():
                        try:
                            old_p.unlink()
                            deleted_count += 1
                        except Exception:
                            pass
            # Also prune orphan unreferenced loose/legacy PNGs when consolidating the whole cell
            if target_floors is None:
                extra_ids = {t["id"] for t in extra_live_tiles}
                valid_pngs = {f"{tid}.png" for tid in (kept_ids | extra_ids)}
                for f_png in cell_dir.glob("*.png"):
                    if f_png.name.endswith(".git_orig") or f_png.name == "orig.png":
                        continue
                    if f_png.name not in valid_pngs and (f_png.name.startswith("tile_") or f_png.name.startswith("composite")):
                        try:
                            f_png.unlink()
                            deleted_count += 1
                        except Exception:
                            pass

            manifest_tiles = new_tiles + [self._serialize_tile_meta(et) for et in extra_live_tiles]
            manifest_data["cell_id"] = safe_id
            manifest_data["location_name"] = loc_name
            manifest_data["tiles"] = manifest_tiles
            manifest_data["is_consolidated"] = True
            manifest_data["updated_at"] = time.time()
            try:
                with open(manifest_file, "w", encoding="utf-8") as f:
                    json.dump(manifest_data, f, indent=2)
            except Exception:
                pass

            floors_present = sorted({int(t.get("floor", 0)) for t in manifest_tiles})
            idx_file = MAPS_DB_DIR / "index.json"
            if idx_file.exists():
                try:
                    with open(idx_file, "r", encoding="utf-8") as f:
                        idx_data = json.load(f)
                    if safe_id in idx_data:
                        idx_data[safe_id]["tile_count"] = len(manifest_tiles)
                        idx_data[safe_id]["floors"] = floors_present
                        idx_data[safe_id]["is_consolidated"] = True
                        idx_data[safe_id]["original_sections"] = sum(int(t.get("original_sections", 1)) for t in manifest_tiles)
                        idx_data[safe_id]["updated_at"] = time.time()
                        with open(idx_file, "w", encoding="utf-8") as f:
                            json.dump(idx_data, f, indent=2)
                except Exception:
                    pass

            if safe_id == self.active_cell_id:
                mem_tiles = []
                for tm in new_tiles:
                    b = rendered_bytes.get(tm["id"])
                    if b is None:
                        p_f = cell_dir / f"{tm['id']}.png"
                        b = p_f.read_bytes() if p_f.exists() else b''
                    b64_str = f"data:image/png;base64,{base64.b64encode(b).decode('ascii')}" if b else ""
                    mem_tiles.append({**tm, "png_bytes": b, "png_base64": b64_str})
                with self.lock:
                    for live_t in self.local_map_tiles:
                        lid = live_t["id"]
                        if lid not in kept_ids and lid not in merged_source_ids:
                            mem_tiles.append(live_t)
                    self.local_map_tiles = mem_tiles
                    self.tile_version += 1

            logger.info(
                f"✨ Consolidated '{safe_id}' across {len(floors_present)} floor(s) {floors_present}: "
                f"{total_raw_sections} sections -> {len(floors_done)} updated composite(s) ({total_size_kb:.1f} KB), "
                f"{deleted_count} files cleaned up."
            )
            return {
                "ok": True,
                "cell_id": safe_id,
                "processed_tiles": total_raw_sections,
                "floor_count": len(floors_present),
                "floors": floors_present,
                "floors_consolidated": floors_done,
                "deleted_files": deleted_count,
                "composite_size_kb": round(total_size_kb, 1),
                "width": last_w,
                "height": last_h,
            }

    def consolidate_all_cells(self, force: bool = False) -> list[dict]:
        results = []
        for d in MAPS_DB_DIR.iterdir():
            if d.is_dir() and (d / "manifest.json").exists():
                r = self.consolidate_cell(d.name, force=force)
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
                self.base_z = None
                self.floor_z_centers = {}
                self.current_player_z = None
                self._load_cell_from_disk(safe_id)
        # Automatically consolidate previous cell into per-floor composites when leaving it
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

        # Auto-switch between exterior worldspaces and interior dungeons based on worldspace coordinates
        # Never override when Channel 3 explicitly reports an interior cell (large dungeons like Nuka-Galaxy exceed 15000)
        db_is_interior = bool(self.db_state.get("is_interior")) if self.db_state else False
        is_exterior_coords = (not db_is_interior) and (abs(min_x) > 15000 or abs(min_y) > 15000 or abs(max_x) > 15000 or abs(max_y) > 15000)
        if is_exterior_coords and not self._is_exterior_worldspace(self.active_cell_id):
            logger.info(f"🌍 Detected exterior coordinates (X:{int(min_x)}, Y:{int(min_y)}) - auto-switching active cell to 'Commonwealth'.")
            self.set_active_cell("Commonwealth", "Commonwealth Exterior")

        center_x = (min_x + max_x) / 2.0
        center_y = (min_y + max_y) / 2.0
        self.last_known_coords = {"x": center_x, "y": center_y, "is_exterior": is_exterior_coords}

        saved_tile = None
        floor_raw_count = 0
        floor_level = 0
        target_cell_id = self.active_cell_id

        with self.lock:
            target_cell_id = self.active_cell_id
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
            if is_exterior_coords or self._is_exterior_worldspace(target_cell_id):
                floor_level = 0
            elif cur_z is not None:
                floor_level = self._classify_z_floor(cur_z, is_exterior=False) or 0
            else:
                floor_level = self._estimate_floor_from_overlap(center_x, center_y)

            self.player_marker = {
                "x": round(center_x, 1),
                "y": round(center_y, 1),
                "z": round(cur_z, 1) if cur_z is not None else 0.0,
                "floor": floor_level,
                "heading": round(heading, 1),
                "updated_at": time.time(),
                "cell_id": target_cell_id,
                "is_exterior": (is_exterior_coords or self._is_exterior_worldspace(target_cell_id)),
            }

            # NON-CRAWLING PER-FLOOR KEYFRAME ENGINE
            # Never match or overwrite consolidated composites or tiles on other floors!
            # Only refresh an existing raw tile if standing near its original fixed anchor (<180 units)
            # with >=90% coverage; drop a new keyframe using elliptical 16:9 viewport spacing (~560x380u)
            # and consolidate incrementally at >=5 loose tiles per floor so live rendering stays single-layer sharp.
            REFRESH_RADIUS = 180.0
            KEYFRAME_SPAN_X = 560.0
            KEYFRAME_SPAN_Y = 380.0
            closest_tile = None
            closest_dist = float('inf')
            closest_norm_dist = float('inf')
            same_floor_raw = []
            for t in self.local_map_tiles:
                if t.get("is_composite") or str(t.get("id", "")).startswith("composite"):
                    continue
                if int(t.get("floor", 0)) != floor_level:
                    continue
                same_floor_raw.append(t)
                tcx = t.get("anchor_x", (t["min_x"] + t["max_x"]) / 2.0)
                tcy = t.get("anchor_y", (t["min_y"] + t["max_y"]) / 2.0)
                d = math.hypot(center_x - tcx, center_y - tcy)
                nd = math.hypot((center_x - tcx) / KEYFRAME_SPAN_X, (center_y - tcy) / KEYFRAME_SPAN_Y)
                if d < closest_dist:
                    closest_dist = d
                    closest_tile = t
                if nd < closest_norm_dist:
                    closest_norm_dist = nd

            new_nz = parsed_map.get("non_zero_count", 0)
            if closest_tile is not None and closest_dist < REFRESH_RADIUS:
                old_nz = closest_tile.get("non_zero_count", 0)
                if new_nz >= old_nz * 0.90:
                    closest_tile["png_bytes"] = png_bytes
                    closest_tile["png_base64"] = png_base64
                    closest_tile["non_zero_count"] = new_nz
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
                    # Keep original anchor pinned so the tile never crawls across the dungeon!
                    closest_tile.setdefault("anchor_x", (closest_tile["min_x"] + closest_tile["max_x"]) / 2.0)
                    closest_tile.setdefault("anchor_y", (closest_tile["min_y"] + closest_tile["max_y"]) / 2.0)
                    self.latest_tile_id = closest_tile["id"]
                    self.tile_version += 1
                    saved_tile = closest_tile
            elif closest_tile is None or closest_norm_dist >= 1.0:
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
                    "anchor_x": center_x,
                    "anchor_y": center_y,
                    "png_bytes": png_bytes,
                    "png_base64": png_base64,
                    "non_zero_count": new_nz,
                    "timestamp": time.time(),
                    "floor": floor_level,
                    "z": cur_z or 0.0,
                    "is_composite": False,
                }
                self.local_map_tiles.append(new_tile)
                self.latest_tile_id = tile_id
                self.tile_version += 1
                saved_tile = new_tile
                floor_raw_count = len(same_floor_raw) + 1
                logger.info(
                    f"📸 Captured new keyframe #{self.tile_counter} on Floor {floor_level} at ({int(center_x)}, {int(center_y)}) "
                    f"[total in {target_cell_id}: {len(self.local_map_tiles)}]"
                )

        # Persist tile immediately to disk
        if saved_tile:
            self._save_tile_to_disk(saved_tile, target_cell_id)
            if floor_raw_count >= 5:
                threading.Thread(
                    target=self.consolidate_cell,
                    args=(target_cell_id,),
                    kwargs={"target_floors": [floor_level]},
                    daemon=True,
                ).start()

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
            for f in cell_dir.glob("*.scores"):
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

                # Adaptive motion-aware auto-poll:
                # - Idle / slow sneak: gentle 8.0s refresh
                # - Running / sprinting: trigger as soon as player moves >= ~480u X / ~320u Y (min 1.5s cooldown)
                if self.latest_handshake and (now - self.last_cell_switch_time >= 4.0):
                    need_map_poll = (now - self.last_map_request_time >= 8.0) and (now - self.last_cell_switch_time >= 6.0)
                    if not need_map_poll and (now - self.last_map_request_time >= 1.5):
                        pm = self.player_marker
                        lpos = self.last_map_request_pos
                        if pm is not None and lpos is not None and pm.get("cell_id") == lpos[2]:
                            moved_norm = math.hypot((pm["x"] - lpos[0]) / 480.0, (pm["y"] - lpos[1]) / 320.0)
                            if moved_norm >= 1.0:
                                need_map_poll = True
                    if need_map_poll:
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
                    self._handle_database_update(payload)

            except socket.timeout:
                # Timeout is normal when no packets arrive; continue loop
                continue
            except Exception as e:
                logger.warning(f"Pip-Boy companion connection error: {e}")
                self.is_connected = False
                self.latest_handshake = None
                self.db_nodes = {}
                self.db_state = {}
                if self.sock:
                    try:
                        self.sock.close()
                    except Exception:
                        pass
                time.sleep(1.0)

    def _resolve_db_node(self, nid: int, max_depth: int = 8, _seen: set | None = None):
        """Recursively resolve a Channel 3 node subtree with cycle and depth protection."""
        if max_depth <= 0:
            return None
        if _seen is None:
            _seen = set()
        if nid in _seen:
            return None
        v = self.db_nodes.get(nid)
        if not isinstance(v, tuple):
            return v
        tag = v[0]
        next_seen = _seen | {nid}
        if tag == "__arr__":
            return [self._resolve_db_node(cid, max_depth - 1, next_seen) for cid in v[1]]
        if tag == "__obj__":
            return {k: self._resolve_db_node(cid, max_depth - 1, next_seen) for k, cid in v[1].items()}
        return None

    def _get_db_child_id(self, parent_nid: int, key: str):
        """Return child node ID for an Object node key, or None."""
        node = self.db_nodes.get(parent_nid)
        if isinstance(node, tuple) and node[0] == "__obj__":
            return node[1].get(key)
        return None

    def _handle_database_update(self, payload: bytes):
        """
        Decode Bethesda Channel 3 binary DatabaseUpdate stream (full initial tree + deltas).
        Extracts live character info, GPS coordinates/heading, current interior/exterior cell,
        quests, inventory collectibles, and workshop settlement telemetry (crucial for PS5 over Wi-Fi).
        """
        if not payload:
            return
        pos = 0
        n = len(payload)
        try:
            while pos < n:
                t = payload[pos]
                pos += 1
                if pos + 4 > n:
                    break
                nid = struct.unpack_from("<I", payload, pos)[0]
                pos += 4
                if t == 0:  # Bool
                    val = bool(payload[pos])
                    pos += 1
                elif t == 1:  # Int8
                    val = struct.unpack_from("<b", payload, pos)[0]
                    pos += 1
                elif t == 2:  # UInt8
                    val = payload[pos]
                    pos += 1
                elif t == 3:  # Int32
                    val = struct.unpack_from("<i", payload, pos)[0]
                    pos += 4
                elif t == 4:  # UInt32
                    val = struct.unpack_from("<I", payload, pos)[0]
                    pos += 4
                elif t == 5:  # Float
                    val = struct.unpack_from("<f", payload, pos)[0]
                    pos += 4
                elif t == 6:  # Null-terminated UTF-8 String
                    end = payload.index(b"\x00", pos)
                    val = payload[pos:end].decode("utf-8", errors="replace")
                    pos = end + 1
                elif t == 7:  # Array of child node IDs
                    cnt = struct.unpack_from("<H", payload, pos)[0]
                    pos += 2
                    arr = list(struct.unpack_from(f"<{cnt}I", payload, pos))
                    pos += cnt * 4
                    val = ("__arr__", arr)
                elif t == 8:  # Object dict: incremental adds + child ID removals
                    add_cnt = struct.unpack_from("<H", payload, pos)[0]
                    pos += 2
                    adds = {}
                    for _ in range(add_cnt):
                        cid = struct.unpack_from("<I", payload, pos)[0]
                        pos += 4
                        end = payload.index(b"\x00", pos)
                        key = payload[pos:end].decode("utf-8", errors="replace")
                        pos = end + 1
                        adds[key] = cid
                    rem_cnt = struct.unpack_from("<H", payload, pos)[0]
                    pos += 2
                    rems = set(struct.unpack_from(f"<{rem_cnt}I", payload, pos))
                    pos += rem_cnt * 4

                    existing = self.db_nodes.get(nid)
                    if isinstance(existing, tuple) and existing[0] == "__obj__":
                        obj_dict = dict(existing[1])
                        if rems:
                            obj_dict = {k: v for k, v in obj_dict.items() if v not in rems}
                        obj_dict.update(adds)
                        val = ("__obj__", obj_dict)
                    else:
                        val = ("__obj__", adds)
                else:
                    break
                self.db_nodes[nid] = val
        except Exception as e:
            logger.warning(f"Channel 3 decode truncated/skipped at byte {pos}/{n}: {e}")
            return

        # Extract lightweight live telemetry immediately; throttle heavy lists (Inventory/Quests/Workshop)
        now = time.time()
        full_extract = (not self.db_state) or (not self.db_state.get("quests")) or (len(payload) >= 2048) or (now - self.last_db_extract_time >= 1.5)
        if full_extract:
            self.last_db_extract_time = now

        pinfo_id = self._get_db_child_id(0, "PlayerInfo")
        map_id = self._get_db_child_id(0, "Map")

        p_name = self.db_state.get("player_name")
        p_level = self.db_state.get("player_level")
        if pinfo_id is not None:
            pinfo = self._resolve_db_node(pinfo_id, max_depth=3) or {}
            if isinstance(pinfo, dict):
                if pinfo.get("PlayerName"):
                    p_name = str(pinfo["PlayerName"]).strip()
                if isinstance(pinfo.get("XPLevel"), (int, float)):
                    p_level = int(pinfo["XPLevel"])

        curr_world = self.db_state.get("curr_worldspace", "")
        curr_cell = self.db_state.get("curr_cell", "")
        world_player = self.db_state.get("world_player")
        local_player = self.db_state.get("local_player")
        if map_id is not None:
            cw_id = self._get_db_child_id(map_id, "CurrWorldspace")
            cc_id = self._get_db_child_id(map_id, "CurrCell")
            if cw_id is not None:
                cw_val = self._resolve_db_node(cw_id, max_depth=2)
                if isinstance(cw_val, str):
                    curr_world = cw_val.strip()
            if cc_id is not None:
                cc_val = self._resolve_db_node(cc_id, max_depth=2)
                if isinstance(cc_val, str):
                    curr_cell = cc_val.strip()

            w_id = self._get_db_child_id(map_id, "World")
            if w_id is not None:
                wp_id = self._get_db_child_id(w_id, "Player")
                if wp_id is not None:
                    wp = self._resolve_db_node(wp_id, max_depth=3)
                    if isinstance(wp, dict) and "X" in wp and "Y" in wp:
                        world_player = {
                            "x": round(float(wp["X"]), 1),
                            "y": round(float(wp["Y"]), 1),
                            "rotation": round(float(wp.get("Rotation", 0.0)), 1),
                        }

            l_id = self._get_db_child_id(map_id, "Local")
            if l_id is not None:
                lp_id = self._get_db_child_id(l_id, "Player")
                if lp_id is not None:
                    lp = self._resolve_db_node(lp_id, max_depth=3)
                    if isinstance(lp, dict) and "X" in lp and "Y" in lp:
                        local_player = {
                            "x": round(float(lp["X"]), 1),
                            "y": round(float(lp["Y"]), 1),
                            "rotation": round(float(lp.get("Rotation", 0.0)), 1),
                        }

        # Automatically synchronize active_cell_id and live GPS/heading from Channel 3
        is_interior = bool(curr_cell)
        if curr_world or curr_cell:
            if is_interior:
                if self.cell_resolver:
                    tgt_id, tgt_name = self.cell_resolver(curr_cell, curr_world)
                else:
                    tgt_id, tgt_name = self._sanitize_cell_id(curr_cell), curr_cell
            else:
                cw_clean = self._sanitize_cell_id(curr_world) if curr_world else "Commonwealth"
                if not cw_clean or cw_clean.lower() == "commonwealth":
                    tgt_id, tgt_name = "Commonwealth", (curr_world or "Commonwealth Exterior")
                elif cw_clean.lower() in ("theisland", "dlc03farharbor"):
                    tgt_id, tgt_name = "DLC03FarHarbor", "The Island"
                elif cw_clean.lower() in ("nukaworld", "dlc04nukaworld", "nuka-world"):
                    tgt_id, tgt_name = "NukaWorld", "Nuka-World"
                else:
                    tgt_id, tgt_name = cw_clean, curr_world

            if tgt_id and tgt_id != self.active_cell_id:
                self.set_active_cell(tgt_id, tgt_name)

        # Keep live player coordinates & exact Pip-Boy compass heading updated between map snapshots
        world_or_local = local_player if is_interior else world_player
        local_pos = local_player or world_player
        if world_or_local or local_pos:
            with self.lock:
                if world_or_local:
                    self.last_known_coords = {
                        "x": world_or_local["x"],
                        "y": world_or_local["y"],
                        "is_exterior": not is_interior,
                    }
                if local_pos:
                    cur_z = self.current_player_z
                    fl = 0 if not is_interior else (self._classify_z_floor(cur_z, is_exterior=False) or 0)
                    self.player_marker = {
                        "x": local_pos["x"],
                        "y": local_pos["y"],
                        "z": round(cur_z, 1) if cur_z is not None else 0.0,
                        "floor": fl,
                        "heading": local_pos["rotation"] % 360.0,
                        "updated_at": now,
                        "cell_id": self.active_cell_id,
                        "is_exterior": not is_interior,
                    }

        quests_out = self.db_state.get("quests", [])
        inv_out = self.db_state.get("inventory_items", [])
        workshop_out = self.db_state.get("workshops", [])
        perks_out = self.db_state.get("perks", [])

        if full_extract:
            q_id = self._get_db_child_id(0, "Quests")
            if q_id is not None:
                q_raw = self._resolve_db_node(q_id, max_depth=6)
                if isinstance(q_raw, list):
                    prev_q_cnt = len(self.db_state.get("quests") or [])
                    quests_out = []
                    for q in q_raw:
                        if not isinstance(q, dict) or (not q.get("formID") and not q.get("text")):
                            continue
                        objs = q.get("objectives") or []
                        obj_list = []
                        for o in objs:
                            if isinstance(o, dict) and o.get("text"):
                                obj_list.append({
                                    "text": str(o["text"]),
                                    "completed": bool(o.get("completed")),
                                    "enabled": bool(o.get("enabled", True)),
                                    "failed": bool(o.get("failed")),
                                })
                        all_done = bool(objs) and all(bool(o.get("completed")) for o in objs if isinstance(o, dict))
                        any_failed = any(bool(o.get("failed")) for o in objs if isinstance(o, dict))
                        quests_out.append({
                            "fid": int(q.get("formID") or 0),
                            "text": str(q.get("text") or ""),
                            "enabled": bool(q.get("enabled", False)),
                            "active": bool(q.get("active", False)),
                            "all_obj_done": all_done,
                            "any_obj_failed": any_failed,
                            "objectives": obj_list,
                        })
                    if quests_out and prev_q_cnt == 0:
                        logger.info(f"📜 Extracted {len(quests_out)} live Pip-Boy quests from Channel 3.")

            inv_id = self._get_db_child_id(0, "Inventory")
            if inv_id is not None:
                inv_out = []
                # Categories: 30=Books/Notes/Magazines, 35=Misc (Bobbleheads/Overdue Books), 47=Keys, 50=Holotapes
                for cat_key in ("30", "35", "47", "50"):
                    cat_nid = self._get_db_child_id(inv_id, cat_key)
                    if cat_nid is None:
                        continue
                    cat_list = self._resolve_db_node(cat_nid, max_depth=3)
                    if isinstance(cat_list, list):
                        for it in cat_list:
                            if not isinstance(it, dict):
                                continue
                            inv_out.append({
                                "fid": int(it.get("formID") or 0),
                                "text": str(it.get("text") or ""),
                                "count": int(it.get("count") or 1),
                                "category": cat_key,
                            })

            ws_id = self._get_db_child_id(0, "Workshop")
            if ws_id is not None:
                ws_raw = self._resolve_db_node(ws_id, max_depth=6)
                if isinstance(ws_raw, list):
                    workshop_out = []
                    for w in ws_raw:
                        if not isinstance(w, dict):
                            continue
                        stats_map = {}
                        for d_ent in (w.get("workshopData") or []):
                            if isinstance(d_ent, dict) and d_ent.get("text"):
                                stats_map[d_ent["text"]] = d_ent.get("Value", 0)
                        workshop_out.append({
                            "name": str(w.get("text") or ""),
                            "owned": bool(w.get("owned", False)),
                            "map_marker_id": int(w.get("mapMarkerID") or 0),
                            "population": int(round(float(stats_map.get("WorkshopRatingPopulation", 0)))),
                            "food": float(stats_map.get("Food", 0)),
                            "water": float(stats_map.get("Water", 0)),
                            "power": float(stats_map.get("PowerGenerated", 0)),
                            "safety": float(stats_map.get("Defense", 0)),
                            "beds": int(round(float(stats_map.get("Bed", 0)))),
                            "happiness": int(round(float(stats_map.get("Happiness", 50)))),
                        })

            perks_id = self._get_db_child_id(0, "Perks")
            if perks_id is None:
                stats_id = self._get_db_child_id(0, "Stats")
                if stats_id is not None:
                    perks_id = self._get_db_child_id(stats_id, "Perks")
            if perks_id is not None:
                pk_raw = self._resolve_db_node(perks_id, max_depth=4)
                if isinstance(pk_raw, list):
                    perks_out = []
                    for pk in pk_raw:
                        if isinstance(pk, dict) and pk.get("text"):
                            perks_out.append({
                                "fid": int(pk.get("formID") or 0),
                                "text": str(pk.get("text") or ""),
                                "rank": int(pk.get("rank") or 1),
                            })

        with self.lock:
            self.db_state = {
                "player_name": p_name,
                "player_level": p_level,
                "curr_worldspace": curr_world,
                "curr_cell": curr_cell,
                "is_interior": is_interior,
                "world_player": world_player,
                "local_player": local_player,
                "quests": quests_out,
                "inventory_items": inv_out,
                "workshops": workshop_out,
                "perks": perks_out,
                "updated_at": now,
            }

    def get_status(self):
        with self.lock:
            tiles_manifest = [self._serialize_tile_meta(t) for t in self.local_map_tiles]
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
                "db_player": {
                    "player_name": self.db_state.get("player_name"),
                    "player_level": self.db_state.get("player_level"),
                    "curr_worldspace": self.db_state.get("curr_worldspace"),
                    "curr_cell": self.db_state.get("curr_cell"),
                    "is_interior": self.db_state.get("is_interior"),
                } if self.db_state else None,
            }

    def get_db_state(self) -> dict:
        """Return a thread-safe shallow copy of the decoded Channel 3 DatabaseUpdate snapshot."""
        with self.lock:
            return dict(self.db_state) if self.db_state else {}


# Global singleton instance
companion_client = PipBoyCompanionClient()

