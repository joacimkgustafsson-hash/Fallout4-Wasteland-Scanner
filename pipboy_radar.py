# -*- coding: utf-8 -*-
"""
Pip-Boy 3000 Collectible Radar for Fallout 4
Watches Fallout 4 Saves folder in real time, reads player Commonwealth coordinates,
calculates distance & compass direction to all locations, tracks Bobbleheads, Magazines,
Unique Gear, AND Advanced/Expert/Master Locks & Terminals directly from .fos save files!
"""

import json
import math
import os
import socket
import struct
import threading
import time
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

import requests

from collectibles_db import COLLECTIBLES_LOCATIONS, ITEM_FORMIDS, match_location

BASE_DIR = Path(__file__).resolve().parent
STATE_FILE = BASE_DIR / "collected_state.json"
META_FILE = BASE_DIR / "locations_meta.json"
MARKERS_FILE = BASE_DIR / "all_map_markers.json"
PA_SETTLEMENTS_FILE = BASE_DIR / "power_armors_and_settlements.json"
POI_LORE_FILE = BASE_DIR / "all_poi_lore.json"
WORLDMAP_PNG = BASE_DIR / "worldmap.png"
SAVES_DIR = Path(os.path.expanduser("~")) / "Documents" / "My Games" / "Fallout4" / "Saves"
PORT = 8080

# Load coordinates and locks/terminals metadata extracted from Fallout4.esm
LOCATIONS_META: dict = {}
if META_FILE.exists():
    try:
        LOCATIONS_META = json.loads(META_FILE.read_text(encoding="utf-8"))
    except Exception:
        LOCATIONS_META = {}

ALL_MAP_MARKERS: list = []
if MARKERS_FILE.exists():
    try:
        ALL_MAP_MARKERS = json.loads(MARKERS_FILE.read_text(encoding="utf-8"))
    except Exception:
        ALL_MAP_MARKERS = []

ALL_POI_LORE: dict = {}
if POI_LORE_FILE.exists():
    try:
        ALL_POI_LORE = json.loads(POI_LORE_FILE.read_text(encoding="utf-8"))
    except Exception:
        ALL_POI_LORE = {}

PA_AND_SETTLEMENTS: dict = {"power_armors": [], "settlements": []}
if PA_SETTLEMENTS_FILE.exists():
    try:
        PA_AND_SETTLEMENTS = json.loads(PA_SETTLEMENTS_FILE.read_text(encoding="utf-8"))
    except Exception:
        pass


def get_lan_ip() -> str:
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "127.0.0.1"


def compass_direction(dx: float, dy: float) -> str:
    """Return Swedish 8-point compass direction from (dx, dy)."""
    angle = (math.degrees(math.atan2(dx, dy)) + 360.0) % 360.0
    dirs = ["N", "NO", "Ö", "SO", "S", "SV", "V", "NV"]
    idx = int((angle + 22.5) // 45.0) % 8
    return dirs[idx]


def parse_fos_header(fos_path: Path) -> dict | None:
    """
    Parse the binary header AND GlobalDataTable1[1] (PlayerLocation) of a Fallout 4 .fos save file.
    Extracts player_name, level, location_name, playtime, cell_id, and exact Commonwealth (x, y) coordinates.
    """
    try:
        with open(fos_path, "rb") as f:
            # Read enough to include header + screenshot + GlobalDataTable1 (~1.05 MB)
            buf = f.read(1100000)
        if len(buf) < 64 or not buf.startswith(b"FO4_SAVEGAME"):
            return None

        hsize = struct.unpack_from("<I", buf, 12)[0]
        pos = 24
        name_len = struct.unpack_from("<H", buf, pos)[0]
        pos += 2
        player_name = buf[pos : pos + name_len].decode("utf-8", errors="replace")
        pos += name_len

        level = struct.unpack_from("<I", buf, pos)[0]
        pos += 4

        loc_len = struct.unpack_from("<H", buf, pos)[0]
        pos += 2
        location_name = buf[pos : pos + loc_len].decode("utf-8", errors="replace")
        pos += loc_len

        play_len = struct.unpack_from("<H", buf, pos)[0]
        pos += 2
        playtime = buf[pos : pos + play_len].decode("utf-8", errors="replace")

        stem = fos_path.stem
        parts = stem.split("_")
        cell_id = parts[3] if len(parts) >= 5 else ""

        # Extract player world coordinates from GlobalDataTable1 type 1 (PlayerLocation)
        player_x = None
        player_y = None
        is_exterior = False
        try:
            wh_pos = 16 + hsize - 8
            w, h = struct.unpack_from("<II", buf, wh_pos)
            off = wh_pos + 8 + (w * h * 4) + 1
            gv_len = struct.unpack_from("<H", buf, off)[0]
            off += 2 + gv_len
            p_size = struct.unpack_from("<I", buf, off)[0]
            off += 4 + p_size
            flt = struct.unpack_from("<25I", buf, off)
            gpos = flt[2]
            gcount = flt[6]
            for _ in range(gcount):
                gtype, glen = struct.unpack_from("<II", buf, gpos)
                gpl = buf[gpos + 8 : gpos + 8 + glen]
                gpos += 8 + glen
                if gtype == 1 and len(gpl) >= 30:
                    # Bytes 15..18 is current worldspace/cell RefID (0x40003C = Commonwealth exterior)
                    ws2 = gpl[15:18]
                    px, py, _ = struct.unpack_from("<fff", gpl, 18)
                    if ws2 == b"\x40\x00\x3c":
                        player_x = round(px, 1)
                        player_y = round(py, 1)
                        is_exterior = True
                    break
        except Exception:
            pass

        mtime = fos_path.stat().st_mtime
        return {
            "filename": fos_path.name,
            "player_name": player_name,
            "level": level,
            "location_name": location_name,
            "cell_id": cell_id,
            "playtime": playtime,
            "player_x": player_x,
            "player_y": player_y,
            "is_exterior": is_exterior,
            "mtime": mtime,
            "time_str": datetime.fromtimestamp(mtime).strftime("%Y-%m-%d %H:%M:%S"),
        }
    except Exception:
        return None


def _read_av_float(pl: bytes, av_fid: int, default: float = 0.0) -> float:
    b3 = bytes([0x40 | ((av_fid >> 16) & 0x3F), (av_fid >> 8) & 0xFF, av_fid & 0xFF])
    idx = pl.find(b3)
    if idx != -1 and idx + 7 <= len(pl):
        val = struct.unpack_from("<f", pl, idx + 3)[0]
        if -1000.0 <= val <= 10000.0:
            return round(val, 1)
    return default


def scan_save_binary_state(fos_path: Path) -> tuple[set[str], set[int], set[int], dict[int, dict]]:
    """
    Reads the binary ChangeForms and Player Inventory inside a Fallout 4 .fos save file.
    Returns:
      - detected_items: set of collectible item_ids that have been picked up/read
      - unlocked_refrs: set of lock/terminal REFR FormIDs that have been unlocked/opened
      - claimed_pa_refrs: set of Power Armor REFR FormIDs that have been claimed/moved
      - settlements_live: dict of Workshop REFR FormID -> live Settlement stats
    """
    detected_items: set[str] = set()
    unlocked_refrs: set[int] = set()
    claimed_pa_refrs: set[int] = set()
    settlements_live: dict[int, dict] = {}
    try:
        data = fos_path.read_bytes()
        if len(data) < 256 or not data.startswith(b"FO4_SAVEGAME"):
            return detected_items, unlocked_refrs, claimed_pa_refrs, settlements_live

        hsize = struct.unpack_from("<I", data, 12)[0]
        wh_pos = 16 + hsize - 8
        w, h = struct.unpack_from("<II", data, wh_pos)
        off = wh_pos + 8 + (w * h * 4) + 1

        gv_len = struct.unpack_from("<H", data, off)[0]
        off += 2 + gv_len
        p_size = struct.unpack_from("<I", data, off)[0]
        off += 4 + p_size

        flt = struct.unpack_from("<25I", data, off)
        cf_off, cf_count = flt[4], flt[9]

        pos = cf_off
        cf_map: dict[int, tuple[int, int, bytes]] = {}
        picked_dynamic_blobs: list[bytes] = []
        pending_dyn: list[tuple[int, bytes]] = []
        n_data = len(data)

        for _ in range(cf_count):
            if pos + 9 > n_data:
                break
            b0, b1, b2 = data[pos], data[pos + 1], data[pos + 2]
            ref_val = (b0 << 16) | (b1 << 8) | b2
            cf_flags = struct.unpack_from("<I", data, pos + 3)[0]
            cf_type = data[pos + 7]
            len_type = cf_type >> 6
            rec_type = cf_type & 0x3F
            pos += 9
            if len_type == 0:
                len1 = data[pos]
                pos += 2
            elif len_type == 1:
                len1 = struct.unpack_from("<H", data, pos)[0]
                pos += 4
            else:
                len1 = struct.unpack_from("<I", data, pos)[0]
                pos += 8
            payload = data[pos : pos + len1]
            pos += len1
            if (b0 >> 6) == 1:
                fid_low = ref_val & 0x3FFFFF
                cf_map[fid_low] = (rec_type, cf_flags, payload)
                # Container/Workshop/Vendor chest (rec_type==0) or Player inventory (fid==0x14)
                if (cf_flags & 0x08000000) != 0 and len1 > 32 and (rec_type == 0 or fid_low == 0x14):
                    picked_dynamic_blobs.append(payload)
            elif (b0 >> 6) == 2 and rec_type == 0:
                marker = b"\x1c" + bytes([b0, b1, b2])
                m_idx = payload.find(marker)
                if m_idx != -1 and m_idx + 7 <= len(payload):
                    owner_b0 = payload[m_idx + 4]
                    owner_fid = ((owner_b0 & 0x3F) << 16) | (payload[m_idx + 5] << 8) | payload[m_idx + 6]
                    pending_dyn.append((owner_fid, payload))

        for owner_fid, payload in pending_dyn:
            if owner_fid == 0x14 or (owner_fid in cf_map and cf_map[owner_fid][0] == 0):
                picked_dynamic_blobs.append(payload)

        player_pl = cf_map.get(0x14, (0, 0, b""))[2]

        # 1. Check collectibles
        for item_id, fids in ITEM_FORMIDS.items():
            book_fid = fids.get("book_fid")
            refr_fid = fids.get("refr_fid")
            misc_fid = fids.get("misc_fid")
            custom_name = fids.get("custom_name")

            if book_fid and book_fid in cf_map:
                if (cf_map[book_fid][1] & 0x40) != 0:
                    detected_items.add(item_id)
                    continue

            if refr_fid and refr_fid in cf_map:
                r_flags, r_pl = cf_map[refr_fid][1], cf_map[refr_fid][2]
                if (r_flags & 0x400) != 0:
                    detected_items.add(item_id)
                    continue
                if fids.get("any_cf") and r_flags == 1 and len(r_pl) == 6 and r_pl[3] == 0:
                    detected_items.add(item_id)
                    continue

            if misc_fid and player_pl:
                ref_val = 0x400000 | misc_fid
                ref_be = bytes([(ref_val >> 16) & 0xFF, (ref_val >> 8) & 0xFF, ref_val & 0xFF])
                if ref_be in player_pl:
                    detected_items.add(item_id)
                    continue

            if custom_name:
                if any(custom_name in blob for blob in picked_dynamic_blobs):
                    detected_items.add(item_id)
                    continue

        # 2. Check locks and terminals across all locations
        for loc_meta in LOCATIONS_META.values():
            for lk in loc_meta.get("locks", []):
                rfid = lk.get("refr_fid")
                if rfid and rfid in cf_map:
                    flg = cf_map[rfid][1]
                    if (flg & 0x10001000) != 0:
                        unlocked_refrs.add(rfid)

        # 3. Check Power Armor spawn frames
        for pa in PA_AND_SETTLEMENTS.get("power_armors", []):
            rfid = pa.get("refr_fid")
            if rfid and rfid in cf_map:
                flg = cf_map[rfid][1]
                # 0x502 = moved / inventory / ownership changed on Power Armor frame
                if (flg & 0x502) != 0:
                    claimed_pa_refrs.add(rfid)

        # 4. Check Settlement Workshops live status & ActorValues
        for ws in PA_AND_SETTLEMENTS.get("settlements", []):
            rfid = ws.get("refr_fid")
            if not rfid or rfid not in cf_map:
                continue
            flg, pl = cf_map[rfid][1], cf_map[rfid][2]
            owned = (flg & 0x200) != 0
            pop = int(_read_av_float(pl, 0x12723E, 0.0))
            unassigned = int(_read_av_float(pl, 0x127240, 0.0))
            happy = int(round(_read_av_float(pl, 0x129157, 50.0)))
            happy_target = int(round(_read_av_float(pl, 0x127238, happy)))
            food = _read_av_float(pl, 0x000331, _read_av_float(pl, 0x127236, 0.0))
            water = _read_av_float(pl, 0x000332, 0.0)
            power = _read_av_float(pl, 0x00032E, 0.0)
            safety = _read_av_float(pl, 0x000333, 0.0)
            beds = int(_read_av_float(pl, 0x000334, 0.0))
            radio = int(_read_av_float(pl, 0x127241, 0.0)) > 0

            warnings = []
            if owned and pop > 0:
                if beds < pop:
                    warnings.append(f"Saknar sängar ({beds}/{pop})")
                if food < pop:
                    warnings.append(f"Saknar mat ({food:.0f}/{pop})")
                if water < pop:
                    warnings.append(f"Saknar vatten ({water:.0f}/{pop})")
                if safety < (pop + food + water) * 0.5 or safety == 0:
                    warnings.append(f"Lågt försvar ({safety:.0f})")
                if unassigned > 0:
                    warnings.append(f"{unassigned} arbetslösa")

            settlements_live[rfid] = {
                "owned": owned,
                "population": pop,
                "unassigned": unassigned,
                "happiness": happy,
                "happiness_target": happy_target,
                "food": food,
                "water": water,
                "power": power,
                "safety": safety,
                "beds": beds,
                "radio": radio,
                "warnings": warnings,
            }

    except Exception:
        pass
    return detected_items, unlocked_refrs, claimed_pa_refrs, settlements_live


class RadarState:
    def __init__(self):
        self.lock = threading.Lock()
        self.collected_by_char: dict[str, list[str]] = {}
        self.unlocked_by_char: dict[str, list[int]] = {}
        self.claimed_pa_by_char: dict[str, list[int]] = {}
        self.settlements_by_char: dict[str, dict] = {}
        self.settings = {
            "ntfy_enabled": False,
            "ntfy_topic": "jocke-fo4-pipboy-77",
            "pc_beep_enabled": False,
        }
        self.load_state()

        self.latest_save: dict | None = None
        self.last_player_coords: tuple[float, float] | None = None
        self.latest_dungeon_save: dict | None = None
        self.latest_matched_location: dict | None = None
        self.recent_locations: list[dict] = []
        self.event_counter: int = 0
        self.last_alert: dict | None = None
        self._seen_save_key: tuple | None = None

        self.initial_scan()

    def load_state(self):
        if STATE_FILE.exists():
            try:
                data = json.loads(STATE_FILE.read_text(encoding="utf-8"))
                self.collected_by_char = data.get("collected_by_char", {})
                self.unlocked_by_char = data.get("unlocked_by_char", {})
                self.claimed_pa_by_char = data.get("claimed_pa_by_char", {})
                self.settings.update(data.get("settings", {}))
            except Exception:
                pass

    def save_state(self):
        try:
            data = {
                "collected_by_char": self.collected_by_char,
                "unlocked_by_char": self.unlocked_by_char,
                "claimed_pa_by_char": self.claimed_pa_by_char,
                "settings": self.settings,
            }
            STATE_FILE.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
        except Exception:
            pass

    def is_collected(self, char_name: str, item_id: str) -> bool:
        char_key = (char_name or "Default").strip()
        return item_id in self.collected_by_char.get(char_key, [])

    def toggle_collected(self, char_name: str, item_id: str) -> bool:
        with self.lock:
            char_key = (char_name or "Default").strip()
            lst = self.collected_by_char.setdefault(char_key, [])
            if item_id in lst:
                lst.remove(item_id)
                now_collected = False
            else:
                lst.append(item_id)
                now_collected = True
            self.save_state()
            return now_collected

    def _sync_from_save(self, fos_path: Path, info: dict):
        char_key = (info.get("player_name") or "Default").strip()
        auto_items, auto_locks, auto_pa, live_settlements = scan_save_binary_state(fos_path)

        lst = self.collected_by_char.setdefault(char_key, [])
        ulst = self.unlocked_by_char.setdefault(char_key, [])
        palst = self.claimed_pa_by_char.setdefault(char_key, [])
        self.settlements_by_char[char_key] = live_settlements
        changed = False

        for item_id in auto_items:
            if item_id not in lst:
                lst.append(item_id)
                changed = True

        for rfid in auto_locks:
            if rfid not in ulst:
                ulst.append(rfid)
                changed = True

        for pfid in auto_pa:
            if pfid not in palst:
                palst.append(pfid)
                changed = True

        if changed:
            self.save_state()

    def initial_scan(self):
        if not SAVES_DIR.exists():
            return
        fos_files = sorted(SAVES_DIR.glob("*.fos"), key=lambda p: p.stat().st_mtime, reverse=True)
        seen_locs = set()
        for f in fos_files[:40]:
            info = parse_fos_header(f)
            if not info:
                continue
            if self.latest_save is None:
                self.latest_save = info
                self._seen_save_key = (info["filename"], info["mtime"])
                self._sync_from_save(f, info)

            if self.last_player_coords is None and info["player_x"] is not None:
                self.last_player_coords = (info["player_x"], info["player_y"])

            matched = match_location(info["location_name"], info["cell_id"])
            if matched and self.latest_matched_location is None:
                self.latest_dungeon_save = info
                self.latest_matched_location = matched
                if self.last_player_coords is None:
                    c = LOCATIONS_META.get(matched["id"], {}).get("coords")
                    if c:
                        self.last_player_coords = (c["x"], c["y"])

            loc_key = (info["player_name"], info["location_name"], info["cell_id"])
            if loc_key not in seen_locs and len(self.recent_locations) < 12:
                seen_locs.add(loc_key)
                self.recent_locations.append(
                    {
                        **info,
                        "matched_id": matched["id"] if matched else None,
                        "matched_name": matched["name"] if matched else None,
                    }
                )

    def check_for_new_saves(self):
        if not SAVES_DIR.exists():
            return
        try:
            fos_files = list(SAVES_DIR.glob("*.fos"))
            if not fos_files:
                return
            newest = max(fos_files, key=lambda p: p.stat().st_mtime)
            mtime = newest.stat().st_mtime
            key = (newest.name, mtime)
            if key == self._seen_save_key:
                return

            time.sleep(0.15)
            info = parse_fos_header(newest)
            if not info:
                return

            with self.lock:
                self._seen_save_key = key
                self.latest_save = info
                self._sync_from_save(newest, info)

                if info["player_x"] is not None:
                    self.last_player_coords = (info["player_x"], info["player_y"])

                matched = match_location(info["location_name"], info["cell_id"])
                if matched:
                    c = LOCATIONS_META.get(matched["id"], {}).get("coords")
                    if c:
                        self.last_player_coords = (c["x"], c["y"])
                    self.latest_dungeon_save = info
                    self.latest_matched_location = matched
                    self._trigger_alert_locked(info, matched, simulated=False)
        except Exception:
            pass

    def trigger_simulated_alert(self, loc_id: str | None = None):
        with self.lock:
            target = None
            if loc_id:
                for entry in COLLECTIBLES_LOCATIONS:
                    if entry["id"] == loc_id:
                        target = entry
                        break
            if not target:
                target = self.latest_matched_location or COLLECTIBLES_LOCATIONS[3]

            char_name = self.latest_save["player_name"] if self.latest_save else "Daisy"
            level = self.latest_save["level"] if self.latest_save else 14
            fake_save = {
                "filename": "Simulated_Autosave.fos",
                "player_name": char_name,
                "level": level,
                "location_name": target["name"],
                "cell_id": target["aliases"][0],
                "playtime": "Test",
                "mtime": time.time(),
                "time_str": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            }
            self.latest_dungeon_save = fake_save
            self.latest_matched_location = target
            self._trigger_alert_locked(fake_save, target, simulated=True)

    def _get_location_locks(self, loc_id: str, char_name: str) -> list[dict]:
        raw_locks = LOCATIONS_META.get(loc_id, {}).get("locks", [])
        unlocked_set = set(self.unlocked_by_char.get((char_name or "Default").strip(), []))
        out = []
        for lk in raw_locks:
            out.append(
                {
                    **lk,
                    "unlocked": lk["refr_fid"] in unlocked_set,
                }
            )
        return out

    def _trigger_alert_locked(self, save_info: dict, matched_loc: dict, simulated: bool = False):
        char_name = save_info.get("player_name", "Vault Dweller")
        uncollected = [
            item
            for item in matched_loc["items"]
            if not self.is_collected(char_name, item["id"])
        ]
        locks = self._get_location_locks(matched_loc["id"], char_name)
        locked_locks = [lk for lk in locks if not lk["unlocked"]]

        if not uncollected and not locked_locks and not simulated:
            return

        parts = [f"Lystring {char_name}! Du är i {matched_loc['name']}."]
        if uncollected:
            titles = ", ".join(i["title"] for i in uncollected)
            parts.append(
                f"Här finns {len(uncollected)} {'collectible' if len(uncollected) == 1 else 'collectibles'} kvar: {titles}."
            )
        elif simulated:
            titles = ", ".join(i["title"] for i in matched_loc["items"])
            parts.append(f"Collectibles på denna plats: {titles}.")

        if locked_locks:
            lk_summary = ", ".join(f"{lk['level']} {lk['name']}" for lk in locked_locks[:3])
            parts.append(f"Här finns även svåra lås eller terminaler: {lk_summary}.")

        speech_text = " ".join(parts)

        self.event_counter += 1
        alert_payload = {
            "event_id": self.event_counter,
            "timestamp": datetime.now().strftime("%H:%M:%S"),
            "simulated": simulated,
            "character": char_name,
            "location_id": matched_loc["id"],
            "location_name": matched_loc["name"],
            "region": matched_loc.get("region", ""),
            "uncollected_count": len(uncollected),
            "items": [
                {
                    **item,
                    "collected": self.is_collected(char_name, item["id"]),
                }
                for item in matched_loc["items"]
            ],
            "locks": locks,
            "speech_text": speech_text,
        }
        self.last_alert = alert_payload

        if self.settings.get("pc_beep_enabled"):
            threading.Thread(target=self._play_pc_beep, daemon=True).start()

        if self.settings.get("ntfy_enabled") and self.settings.get("ntfy_topic"):
            threading.Thread(
                target=self._send_ntfy_push,
                args=(alert_payload,),
                daemon=True,
            ).start()

    @staticmethod
    def _play_pc_beep():
        try:
            import winsound

            winsound.Beep(880, 140)
            winsound.Beep(1320, 220)
        except Exception:
            pass

    def _send_ntfy_push(self, alert_payload: dict):
        topic = self.settings.get("ntfy_topic", "").strip()
        if not topic:
            return
        try:
            lines = []
            for item in alert_payload["items"]:
                if not item["collected"] or alert_payload.get("simulated"):
                    lines.append(f"• {item['title']} ({item['effect']})\n  📍 {item['where']}")
            for lk in alert_payload.get("locks", []):
                if not lk["unlocked"]:
                    icon = "💻" if lk["kind"] == "Terminal" else "🔒"
                    lines.append(f"{icon} {lk['level']} {lk['kind']}: {lk['name']}")
            body = "\n".join(lines) if lines else "Allt här är redan taget/upplåst!"
            requests.post(
                f"https://ntfy.sh/{topic}",
                data=body.encode("utf-8"),
                headers={
                    "Title": f"Pip-Boy Radar: {alert_payload['location_name']}",
                    "Priority": "high",
                    "Tags": "radioactive,video_game",
                },
                timeout=4,
            )
        except Exception:
            pass

    def get_status_snapshot(self) -> dict:
        with self.lock:
            char_name = self.latest_save["player_name"] if self.latest_save else "Daisy"
            collected_ids = set(self.collected_by_char.get(char_name, []))
            px, py = self.last_player_coords if self.last_player_coords else (None, None)

            enriched_locations = []
            total_items = 0
            total_collected = 0

            for loc in COLLECTIBLES_LOCATIONS:
                items_out = []
                for item in loc["items"]:
                    is_col = item["id"] in collected_ids
                    total_items += 1
                    if is_col:
                        total_collected += 1
                    items_out.append({**item, "collected": is_col})

                locks_out = self._get_location_locks(loc["id"], char_name)
                locked_count = sum(1 for lk in locks_out if not lk["unlocked"])

                coords = LOCATIONS_META.get(loc["id"], {}).get("coords")
                dist_m = None
                direction = None
                if px is not None and py is not None and coords:
                    dx = coords["x"] - px
                    dy = coords["y"] - py
                    # 1 meter in Creation Engine is ~70 units
                    dist_m = int(round(math.hypot(dx, dy) / 70.0))
                    direction = compass_direction(dx, dy)

                enriched_locations.append(
                    {
                        "id": loc["id"],
                        "name": loc["name"],
                        "region": loc.get("region", ""),
                        "aliases": loc["aliases"],
                        "items": items_out,
                        "locks": locks_out,
                        "locked_count": locked_count,
                        "remaining_count": sum(1 for x in items_out if not x["collected"]),
                        "coords": coords,
                        "dist_m": dist_m,
                        "direction": direction,
                    }
                )

            # Build all_pois list (all 314 map markers with lore, coordinates, and live distance)
            loc_by_name = {}
            for el in enriched_locations:
                loc_by_name[el["name"].strip().lower()] = el
                for a in el.get("aliases", []):
                    loc_by_name[a.strip().lower()] = el

            all_pois_out = []
            for m in ALL_MAP_MARKERS:
                refr_fid = m["refr_fid"]
                m_name = m["name"].strip()
                lore_info = ALL_POI_LORE.get(str(refr_fid), {})
                matched_el = loc_by_name.get(m_name.lower())

                dist_m = None
                direction = None
                if px is not None and py is not None:
                    dx = m["x"] - px
                    dy = m["y"] - py
                    dist_m = int(round(math.hypot(dx, dy) / 70.0))
                    direction = compass_direction(dx, dy)

                poi_id = matched_el["id"] if matched_el else f"poi_{refr_fid}"
                items = matched_el["items"] if matched_el else []
                locks = matched_el["locks"] if matched_el else []
                rem_count = matched_el["remaining_count"] if matched_el else 0
                lock_count = matched_el["locked_count"] if matched_el else 0

                cat = lore_info.get("category", "Intressepunkt")
                thr = lore_info.get("threat", "Måttlig")
                ene = lore_info.get("enemies", "Okända")
                lor = lore_info.get("lore", "")

                all_pois_out.append(
                    {
                        "id": poi_id,
                        "refr_fid": refr_fid,
                        "name": m_name,
                        "category": cat,
                        "threat": thr,
                        "enemies": ene,
                        "lore": lor,
                        "coords": {"x": m["x"], "y": m["y"]},
                        "dist_m": dist_m,
                        "direction": direction,
                        "type": m.get("type", 0),
                        "has_collectibles": bool(items),
                        "items": items,
                        "locks": locks,
                        "remaining_count": rem_count,
                        "locked_count": lock_count,
                    }
                )

                if matched_el:
                    matched_el["category"] = cat
                    matched_el["threat"] = thr
                    matched_el["enemies"] = ene
                    matched_el["lore"] = lor

            all_pois_out.sort(
                key=lambda x: (x["dist_m"] is None, x["dist_m"] if x["dist_m"] is not None else 999999)
            )

            # Sort by distance ascending (locations with known distance first!)
            enriched_locations.sort(
                key=lambda x: (x["dist_m"] is None, x["dist_m"] if x["dist_m"] is not None else 999999)
            )

            active_loc = None
            if self.latest_matched_location:
                for el in enriched_locations:
                    if el["id"] == self.latest_matched_location["id"]:
                        active_loc = el
                        break

            # Build Power Armors list (sorted by distance from player)
            claimed_pa_set = set(self.claimed_pa_by_char.get(char_name, []))
            power_armors_out = []
            for pa in PA_AND_SETTLEMENTS.get("power_armors", []):
                dist_m = None
                direction = None
                if px is not None and py is not None:
                    dx = pa["x"] - px
                    dy = pa["y"] - py
                    dist_m = int(round(math.hypot(dx, dy) / 70.0))
                    direction = compass_direction(dx, dy)
                power_armors_out.append(
                    {
                        **pa,
                        "name": f"Nära {pa['near_name']}",
                        "refr_hex": f"0x{pa['refr_fid']:06X}",
                        "claimed": pa["refr_fid"] in claimed_pa_set,
                        "dist_m": dist_m,
                        "direction": direction,
                    }
                )
            power_armors_out.sort(
                key=lambda x: (x["dist_m"] is None, x["dist_m"] if x["dist_m"] is not None else 999999)
            )

            # Build Settlements list (owned settlements first, then sorted by distance)
            live_setts = self.settlements_by_char.get(char_name, {})
            settlements_out = []
            for st in PA_AND_SETTLEMENTS.get("settlements", []):
                dist_m = None
                direction = None
                if px is not None and py is not None:
                    dx = st["x"] - px
                    dy = st["y"] - py
                    dist_m = int(round(math.hypot(dx, dy) / 70.0))
                    direction = compass_direction(dx, dy)
                live = live_setts.get(st["refr_fid"], {})
                settlements_out.append(
                    {
                        **st,
                        "owned": live.get("owned", False),
                        "population": live.get("population", 0),
                        "unassigned": live.get("unassigned", 0),
                        "happiness": live.get("happiness", 50),
                        "happiness_target": live.get("happiness_target", 50),
                        "food": live.get("food", 0),
                        "water": live.get("water", 0),
                        "power": live.get("power", 0),
                        "safety": live.get("safety", 0),
                        "beds": live.get("beds", 0),
                        "radio": live.get("radio", 0),
                        "warnings": live.get("warnings", []),
                        "dist_m": dist_m,
                        "direction": direction,
                    }
                )
            settlements_out.sort(
                key=lambda x: (
                    not x["owned"],
                    -len(x["warnings"]),
                    x["dist_m"] if x["dist_m"] is not None else 999999,
                )
            )

            return {
                "lan_ip": get_lan_ip(),
                "port": PORT,
                "latest_save": self.latest_save,
                "player_coords": {"x": px, "y": py} if px is not None else None,
                "latest_dungeon_save": self.latest_dungeon_save,
                "active_location": active_loc,
                "event_counter": self.event_counter,
                "last_alert": self.last_alert,
                "settings": self.settings,
                "stats": {
                    "character": char_name,
                    "total_items": total_items,
                    "total_collected": total_collected,
                },
                "locations": enriched_locations,
                "all_pois": all_pois_out,
                "power_armors": power_armors_out,
                "settlements": settlements_out,
            }


HTML_PAGE = r"""<!DOCTYPE html>
<html lang="sv">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, maximum-scale=1, user-scalable=no">
<meta name="theme-color" content="#071607">
<meta name="apple-mobile-web-app-capable" content="yes">
<title>Pip-Boy 3000 Collectible Radar</title>
<style>
  :root {
    --pip-green: #22ff55;
    --pip-green-dim: #149933;
    --pip-green-dark: #0a2910;
    --pip-bg: #050e06;
    --pip-amber: #ffb82b;
    --pip-blue: #48d1ff;
    --pip-red: #ff5c5c;
  }
  * { box-sizing: border-box; }
  body {
    margin: 0;
    padding: 0;
    background-color: var(--pip-bg);
    color: var(--pip-green);
    font-family: "Consolas", "Courier New", monospace;
    background-image:
      radial-gradient(circle at 50% 30%, rgba(34, 255, 85, 0.08), transparent 70%),
      repeating-linear-gradient(0deg, rgba(0, 0, 0, 0.22) 0px, rgba(0, 0, 0, 0.22) 1px, transparent 1px, transparent 3px);
    min-height: 100vh;
  }
  header {
    border-bottom: 2px solid var(--pip-green);
    padding: 12px 16px;
    display: flex;
    flex-wrap: wrap;
    justify-content: space-between;
    align-items: center;
    gap: 10px;
    background: rgba(8, 28, 12, 0.94);
    position: sticky;
    top: 0;
    z-index: 50;
    box-shadow: 0 2px 16px rgba(34, 255, 85, 0.18);
  }
  .brand {
    display: flex;
    align-items: center;
    gap: 10px;
  }
  .brand h1 {
    font-size: 1.15rem;
    margin: 0;
    letter-spacing: 1.5px;
    text-transform: uppercase;
    text-shadow: 0 0 8px rgba(34, 255, 85, 0.55);
  }
  .status-pill {
    font-size: 0.82rem;
    padding: 4px 9px;
    border: 1px solid var(--pip-green);
    border-radius: 4px;
    background: var(--pip-green-dark);
    white-space: nowrap;
  }
  .dist-pill {
    font-size: 0.85rem;
    padding: 4px 9px;
    border: 1px solid var(--pip-amber);
    color: var(--pip-amber);
    border-radius: 4px;
    background: rgba(255, 184, 43, 0.12);
    font-weight: bold;
    white-space: nowrap;
  }
  .container {
    max-width: 980px;
    margin: 0 auto;
    padding: 14px;
  }
  .radar-controls {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
    gap: 10px;
    margin-bottom: 16px;
  }
  button {
    background: var(--pip-green-dark);
    color: var(--pip-green);
    border: 1.5px solid var(--pip-green);
    padding: 11px 14px;
    font-family: inherit;
    font-size: 0.92rem;
    font-weight: bold;
    border-radius: 6px;
    cursor: pointer;
    text-align: center;
    transition: all 0.15s ease;
    text-transform: uppercase;
    letter-spacing: 0.5px;
  }
  button:hover, button:active {
    background: var(--pip-green);
    color: #031004;
    box-shadow: 0 0 14px rgba(34, 255, 85, 0.65);
  }
  button.armed {
    background: var(--pip-green);
    color: #031004;
    box-shadow: 0 0 15px rgba(34, 255, 85, 0.7);
  }
  button.amber {
    border-color: var(--pip-amber);
    color: var(--pip-amber);
    background: rgba(255, 184, 43, 0.1);
  }
  button.amber:hover {
    background: var(--pip-amber);
    color: #111;
  }
  .panel {
    border: 1.5px solid var(--pip-green);
    border-radius: 8px;
    padding: 14px;
    margin-bottom: 16px;
    background: rgba(7, 22, 9, 0.84);
    box-shadow: inset 0 0 18px rgba(34, 255, 85, 0.06);
  }
  .panel-Alert {
    border-width: 2px;
    border-color: var(--pip-amber);
    background: rgba(40, 26, 4, 0.35);
    animation: pulseBorder 2.2s infinite;
  }
  @keyframes pulseBorder {
    0%, 100% { box-shadow: 0 0 8px rgba(255, 184, 43, 0.25); }
    50% { box-shadow: 0 0 22px rgba(255, 184, 43, 0.65); }
  }
  .panel-title {
    margin: 0 0 10px 0;
    font-size: 1.05rem;
    text-transform: uppercase;
    letter-spacing: 1px;
    display: flex;
    flex-wrap: wrap;
    justify-content: space-between;
    align-items: center;
    gap: 6px;
    border-bottom: 1px dashed var(--pip-green-dim);
    padding-bottom: 8px;
  }
  .item-card {
    border: 1px solid var(--pip-green-dim);
    border-radius: 6px;
    padding: 11px;
    margin-bottom: 8px;
    background: rgba(10, 35, 14, 0.55);
    display: flex;
    gap: 12px;
    align-items: flex-start;
    cursor: pointer;
  }
  .item-card.collected {
    opacity: 0.45;
    border-style: dashed;
    background: rgba(5, 15, 7, 0.4);
  }
  .check-box {
    width: 26px;
    height: 26px;
    min-width: 26px;
    border: 2px solid var(--pip-green);
    border-radius: 4px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 1.05rem;
    margin-top: 2px;
  }
  .item-card.collected .check-box {
    background: var(--pip-green);
    color: #021003;
  }
  .badge {
    display: inline-block;
    padding: 2px 7px;
    font-size: 0.72rem;
    border-radius: 3px;
    text-transform: uppercase;
    font-weight: bold;
    margin-right: 6px;
  }
  .badge-bobblehead { background: var(--pip-amber); color: #111; }
  .badge-magazine { background: var(--pip-green); color: #041406; }
  .badge-unique { background: var(--pip-blue); color: #03151d; }
  .badge-power_armor, .badge-special { background: #ff6b4a; color: #1a0400; }
  .item-title {
    font-size: 1.0rem;
    font-weight: bold;
    margin-bottom: 3px;
  }
  .item-effect {
    color: var(--pip-amber);
    font-size: 0.88rem;
    margin-bottom: 4px;
  }
  .item-where {
    color: #b8ffcc;
    font-size: 0.9rem;
    line-height: 1.38;
  }
  .locks-bar {
    display: flex;
    flex-wrap: wrap;
    gap: 6px;
    margin-top: 8px;
    padding-top: 8px;
    border-top: 1px dotted rgba(34, 255, 85, 0.25);
  }
  .lock-chip {
    font-size: 0.78rem;
    padding: 4px 8px;
    border-radius: 4px;
    border: 1px solid var(--pip-amber);
    background: rgba(255, 184, 43, 0.12);
    color: var(--pip-amber);
  }
  .lock-chip.master {
    border-color: var(--pip-red);
    color: #ff8080;
    background: rgba(255, 74, 74, 0.14);
  }
  .lock-chip.unlocked {
    border-color: var(--pip-green-dim);
    color: var(--pip-green-dim);
    background: transparent;
    text-decoration: line-through;
    opacity: 0.55;
  }
  .search-input {
    width: 100%;
    padding: 12px 14px;
    background: #041106;
    border: 1.5px solid var(--pip-green);
    color: var(--pip-green);
    font-family: inherit;
    font-size: 1rem;
    border-radius: 6px;
    margin-bottom: 12px;
  }
  .loc-grid {
    display: grid;
    grid-template-columns: 1fr;
    gap: 10px;
  }
  .loc-header {
    display: flex;
    flex-wrap: wrap;
    justify-content: space-between;
    align-items: center;
    gap: 8px;
    padding: 4px 2px;
  }
  .loc-name {
    font-size: 1.05rem;
    font-weight: bold;
  }
  .loc-region {
    font-size: 0.8rem;
    color: var(--pip-green-dim);
  }
  .filter-tabs {
    display: flex;
    gap: 8px;
    flex-wrap: wrap;
    margin-bottom: 12px;
  }
  .filter-tabs button {
    padding: 7px 11px;
    font-size: 0.8rem;
  }
  .ntfy-box {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    align-items: center;
    margin-top: 8px;
  }
  .ntfy-input {
    padding: 8px 10px;
    background: #041106;
    border: 1px solid var(--pip-green);
    color: var(--pip-green);
    font-family: inherit;
    border-radius: 4px;
    flex: 1;
    min-width: 180px;
  }
</style>
</head>
<body>

<header>
  <div class="brand">
    <span style="font-size:1.5rem;">☢️</span>
    <div>
      <h1>Pip-Boy Collectible Radar</h1>
      <div id="charStatus" style="font-size:0.8rem; color:#9effb5;">Ansluter till Commonwealth...</div>
    </div>
  </div>
  <div class="status-pill" id="saveStatus">Väntar på sparfil...</div>
</header>

<div class="container">

  <div class="radar-controls">
    <button id="btnArmAudio" onclick="enableTabletAudio()">
      🔇 Tryck här för att aktivera Platt-Ljud & Röst
    </button>
    <button class="amber" onclick="simulateAlert()">
      ⚡ Testa Pling & Röst nu (Demo)
    </button>
  </div>

  <!-- Current / Last Entered Dungeon Alert Panel -->
  <div class="panel panel-Alert" id="activeDungeonPanel">
    <div class="panel-title">
      <span id="activeTitle">📍 SENASTE DUNGEON / VALD PLATS PÅ KARTAN</span>
      <span id="activeRegion" style="font-size:0.82rem; color:var(--pip-amber);"></span>
    </div>
    <div id="activeItemsContainer">Laddar aktuell plats...</div>
  </div>

  <!-- Interactive Pip-Boy Commonwealth Map & Radar -->
  <div class="panel">
    <div class="panel-title">
      <span>🗺️ COMMONWEALTH PIP-BOY KARTA & LIVE-RADAR</span>
      <div style="display:flex; gap:6px; flex-wrap:wrap;">
        <button style="padding:5px 10px; font-size:0.78rem;" onclick="centerOnPlayer(3.2)">🎯 Centrera på dig</button>
        <button style="padding:5px 10px; font-size:0.78rem;" onclick="zoomMap(1.35)">➕ Zooma in</button>
        <button style="padding:5px 10px; font-size:0.78rem;" onclick="zoomMap(0.74)">➖ Zooma ut</button>
        <button style="padding:5px 10px; font-size:0.78rem;" onclick="resetMapView()">🗺️ Hela kartan</button>
        <button id="btnPAMarkers" class="armed" style="padding:5px 10px; font-size:0.78rem;" onclick="togglePAMapMarkers()">🛡️ Power Armors: PÅ</button>
        <button id="btnAllMarkers" class="armed" style="padding:5px 10px; font-size:0.78rem;" onclick="toggleAllMapMarkers()">⚪ Alla 314 platser: PÅ</button>
      </div>
    </div>
    <div style="font-size:0.8rem; color:#9effb5; margin-bottom:8px; display:flex; flex-wrap:wrap; gap:12px;">
      <span>🔵 <b>DU (med 100m / 300m radar)</b></span>
      <span>🟡 <b>Bobblehead kvar</b></span>
      <span>🟢 <b>Tidning/Vapen kvar</b></span>
      <span>🟣 <b>Power Armor (ohämtad)</b></span>
      <span>🏠 <b>Dina Settlements</b></span>
      <span>🔴 <b>Olåst Kassaskåp/Terminal</b></span>
      <span><i>(Dra för att panorera • <b>Nyp med två fingrar för att zooma</b> • Tryck på en prick för fälthandbok!)</i></span>
    </div>
    <div style="position:relative; width:100%; height:480px; border:1.5px solid var(--pip-green); border-radius:6px; overflow:hidden; background:#030b04; touch-action:none;">
      <canvas id="pipboyMapCanvas" style="width:100%; height:100%; display:block; cursor:grab;"></canvas>
    </div>
  </div>

  <!-- Live Settlement Status Panel -->
  <div class="panel">
    <div class="panel-title">
      <span>🏠 SETTLEMENT-STATUS (Live från sparfilen)</span>
      <div style="display:flex; gap:8px; align-items:center;">
        <span id="settlementSummary" style="font-size:0.84rem; color:#9effb5;"></span>
        <button id="btnShowAllSettlements" style="padding:4px 9px; font-size:0.76rem;" onclick="toggleShowAllSettlements()">Visa alla 28: AV</button>
      </div>
    </div>
    <div id="settlementsList" style="display:grid; grid-template-columns:repeat(auto-fit, minmax(280px, 1fr)); gap:10px;"></div>
  </div>

  <!-- Search & Nearest Locations Radar -->
  <div class="panel">
    <div class="panel-title">
      <span>🧭 NÄRMASTE PLATSERNA I RADARN (Sorterade efter avstånd från dig!)</span>
      <span id="totalProgress" style="font-size:0.85rem;"></span>
    </div>

    <input type="text" id="searchInput" class="search-input" placeholder="Skriv platsnamn, Bobblehead, Power Armor, tidning eller låsnivå (t.ex. Master, Expert, Corvega...)" oninput="renderLocationsList()">

    <div class="filter-tabs">
      <button id="tabUncollected" class="armed" onclick="setFilter('uncollected')">🧭 Närmast (Kvar att hämta)</button>
      <button id="tabPowerArmor" onclick="setFilter('power_armor')">🛡️ Power Armors (27)</button>
      <button id="tabPoiLore" onclick="setFilter('poi_lore')">📜 Fälthandbok (314 POIs)</button>
      <button id="tabLocks" onclick="setFilter('locks')">🔐 Har Olåsta Lås / Terminaler</button>
      <button id="tabBobble" onclick="setFilter('bobblehead')">🎯 Bobbleheads (20)</button>
      <button id="tabAll" onclick="setFilter('all')">🗺️ Alla med loot</button>
    </div>

    <div id="locationsList" class="loc-grid"></div>
  </div>

  <!-- Android Background Push (ntfy) & PC Sound Settings -->
  <div class="panel">
    <div class="panel-title">
      <span>📱 Inställningar för Notiser & Ljud</span>
    </div>
    <div class="ntfy-box">
      <label style="display:flex; align-items:center; gap:6px; cursor:pointer;">
        <input type="checkbox" id="chkNtfy" onchange="saveSettings()"> Push-notis via ntfy.sh:
      </label>
      <input type="text" id="txtNtfyTopic" class="ntfy-input" placeholder="t.ex. jocke-fo4-pipboy-77" onchange="saveSettings()">
      <label style="display:flex; align-items:center; gap:6px; cursor:pointer; margin-left:8px;">
        <input type="checkbox" id="chkPcBeep" onchange="saveSettings()"> Pip-ljud även i PC-högtalarna
      </label>
    </div>
  </div>

</div>

<script>
let audioArmed = false;
let audioCtx = null;
let lastSeenEventId = null;
let appData = null;
let currentFilter = 'uncollected';
let wakeLock = null;
let selectedMapLocId = null;

// Map Canvas state
const mapImg = new Image();
mapImg.src = '/worldmap.png';
let mapLoaded = false;
mapImg.onload = () => { mapLoaded = true; drawPipboyMap(); };

let allMarkersData = [];
let showAll314Markers = true;
let showPAMarkers = true;
let showAllSettlements = false;
fetch('/api/markers').then(r => r.json()).then(d => { allMarkersData = d.markers || []; drawPipboyMap(); }).catch(() => {});

// Creation Engine WRLD Commonwealth MNAM bounds (-33..28 cells X, -36..25 cells Y -> 62x62 cells = 253952 units)
const WORLD_MIN_X = -135168.0;
const WORLD_MAX_Y = 106496.0;
const WORLD_SPAN = 253952.0;

let mapZoom = 2.6;
let mapCenterU = 0.35;
let mapCenterV = 0.08;
let hasCenteredInitially = false;
let isDraggingMap = false;
let dragStartX = 0, dragStartY = 0;
let dragMoved = false;

function worldToUV(wx, wy) {
  return {
    u: (wx - WORLD_MIN_X) / WORLD_SPAN,
    v: (WORLD_MAX_Y - wy) / WORLD_SPAN
  };
}

function centerOnPlayer(z) {
  if (z) mapZoom = z;
  if (appData?.player_coords && appData.player_coords.x !== null) {
    const uv = worldToUV(appData.player_coords.x, appData.player_coords.y);
    mapCenterU = uv.u;
    mapCenterV = uv.v;
  }
  drawPipboyMap();
}

function centerOnCoords(wx, wy, z) {
  if (z) mapZoom = z;
  const uv = worldToUV(wx, wy);
  mapCenterU = uv.u;
  mapCenterV = uv.v;
  drawPipboyMap();
  document.getElementById('pipboyMapCanvas').scrollIntoView({behavior: 'smooth', block: 'center'});
}

function zoomMap(factor) {
  mapZoom = Math.max(1.0, Math.min(12.0, mapZoom * factor));
  drawPipboyMap();
}

function resetMapView() {
  mapZoom = 1.05;
  mapCenterU = 0.5;
  mapCenterV = 0.5;
  drawPipboyMap();
}

function togglePAMapMarkers() {
  showPAMarkers = !showPAMarkers;
  const btn = document.getElementById('btnPAMarkers');
  btn.className = showPAMarkers ? 'armed' : '';
  btn.innerText = showPAMarkers ? '🛡️ Power Armors: PÅ' : '🛡️ Power Armors: AV';
  drawPipboyMap();
}

function toggleAllMapMarkers() {
  showAll314Markers = !showAll314Markers;
  const btn = document.getElementById('btnAllMarkers');
  btn.className = showAll314Markers ? 'armed' : '';
  btn.innerText = showAll314Markers ? '⚪ Alla 314 platser: PÅ' : '⚪ Alla 314 platser: AV';
  drawPipboyMap();
}

function toggleShowAllSettlements() {
  showAllSettlements = !showAllSettlements;
  const btn = document.getElementById('btnShowAllSettlements');
  btn.className = showAllSettlements ? 'armed' : '';
  btn.innerText = showAllSettlements ? 'Visa alla 28: PÅ' : 'Visa alla 28: AV';
  renderSettlementsList();
}

function drawPipboyMap() {
  const canvas = document.getElementById('pipboyMapCanvas');
  if (!canvas) return;
  const rect = canvas.getBoundingClientRect();
  if (canvas.width !== Math.floor(rect.width) || canvas.height !== Math.floor(rect.height)) {
    canvas.width = Math.floor(rect.width);
    canvas.height = Math.floor(rect.height);
  }
  const ctx = canvas.getContext('2d');
  const W = canvas.width, H = canvas.height;
  ctx.fillStyle = '#030b04';
  ctx.fillRect(0, 0, W, H);

  const side = Math.min(W, H) * mapZoom;
  const originX = W / 2 - mapCenterU * side;
  const originY = H / 2 - mapCenterV * side;

  if (mapLoaded) {
    ctx.drawImage(mapImg, originX, originY, side, side);
  }

  // Draw all 314 vanilla map markers
  if (showAll314Markers && allMarkersData.length > 0) {
    ctx.font = '10px Consolas, monospace';
    for (const m of allMarkersData) {
      const uv = worldToUV(m.x, m.y);
      const sx = originX + uv.u * side;
      const sy = originY + uv.v * side;
      if (sx < -20 || sx > W + 20 || sy < -20 || sy > H + 20) continue;

      const isSelected = (selectedMapLocId === `poi_${m.refr_fid}` || selectedMapLocId === m.name);

      if (isSelected) {
        ctx.strokeStyle = '#ffffff';
        ctx.lineWidth = 2.5;
        ctx.beginPath();
        ctx.arc(sx, sy, 7.5, 0, Math.PI * 2);
        ctx.stroke();

        ctx.fillStyle = '#22ff55';
        ctx.beginPath();
        ctx.arc(sx, sy, 4.5, 0, Math.PI * 2);
        ctx.fill();

        ctx.font = 'bold 12px Consolas, monospace';
        ctx.fillStyle = '#020c03';
        ctx.fillText(m.name, sx + 9, sy + 4);
        ctx.fillStyle = '#ffffff';
        ctx.fillText(m.name, sx + 8, sy + 3);
        ctx.font = '10px Consolas, monospace';
      } else {
        ctx.fillStyle = 'rgba(34, 255, 85, 0.45)';
        ctx.beginPath();
        ctx.arc(sx, sy, 2.8, 0, Math.PI * 2);
        ctx.fill();
        if (mapZoom >= 2.8) {
          ctx.fillStyle = 'rgba(180, 255, 200, 0.65)';
          ctx.fillText(m.name, sx + 5, sy + 3);
        }
      }
    }
  }

  // Draw owned Settlements as distinct house squares
  if (appData && appData.settlements) {
    for (const st of appData.settlements) {
      if (!st.owned && !showAllSettlements) continue;
      const uv = worldToUV(st.x, st.y);
      const sx = originX + uv.u * side;
      const sy = originY + uv.v * side;
      if (sx < -40 || sx > W + 40 || sy < -40 || sy > H + 40) continue;

      const hasWarn = st.warnings && st.warnings.length > 0;
      ctx.fillStyle = st.owned ? (hasWarn ? '#ff8833' : '#22ff55') : 'rgba(120, 180, 130, 0.35)';
      ctx.strokeStyle = '#021004';
      ctx.lineWidth = 1.5;
      ctx.fillRect(sx - 5, sy - 5, 10, 10);
      ctx.strokeRect(sx - 5, sy - 5, 10, 10);

      if (st.owned && (mapZoom >= 1.6 || hasWarn)) {
        ctx.font = 'bold 11px Consolas, monospace';
        ctx.fillStyle = '#020c03';
        ctx.fillText(`🏠 ${st.name} (${st.happiness}%)`, sx + 8, sy + 4);
        ctx.fillStyle = hasWarn ? '#ffaa44' : '#a8ffbe';
        ctx.fillText(`🏠 ${st.name} (${st.happiness}%)`, sx + 7, sy + 3);
      }
    }
  }

  // Draw Power Armor spawns as purple diamonds
  if (showPAMarkers && appData && appData.power_armors) {
    for (const pa of appData.power_armors) {
      const uv = worldToUV(pa.x, pa.y);
      const sx = originX + uv.u * side;
      const sy = originY + uv.v * side;
      if (sx < -30 || sx > W + 30 || sy < -30 || sy > H + 30) continue;

      const r = pa.claimed ? 4.0 : 6.0;
      ctx.fillStyle = pa.claimed ? 'rgba(140, 90, 200, 0.38)' : '#c466ff';
      ctx.beginPath();
      ctx.moveTo(sx, sy - r);
      ctx.lineTo(sx + r, sy);
      ctx.lineTo(sx, sy + r);
      ctx.lineTo(sx - r, sy);
      ctx.closePath();
      ctx.fill();
      ctx.strokeStyle = '#05020a';
      ctx.lineWidth = 1.3;
      ctx.stroke();

      if (!pa.claimed && mapZoom >= 2.1) {
        ctx.font = '10px Consolas, monospace';
        ctx.fillStyle = '#e0b3ff';
        ctx.fillText(`🛡️ PA`, sx + r + 3, sy + 3);
      }
    }
  }

  // Draw collectible & lock locations
  if (appData && appData.locations) {
    for (const loc of appData.locations) {
      if (!loc.coords) continue;
      const uv = worldToUV(loc.coords.x, loc.coords.y);
      const sx = originX + uv.u * side;
      const sy = originY + uv.v * side;
      if (sx < -40 || sx > W + 40 || sy < -40 || sy > H + 40) continue;

      const hasUncolBobble = loc.items.some(i => i.type === 'bobblehead' && !i.collected);
      const hasUncolOther = loc.remaining_count > 0;
      const hasLocked = loc.locked_count > 0;
      const isSelected = (selectedMapLocId === loc.id) || (appData.active_location && appData.active_location.id === loc.id);

      let color = '#14882e';
      let radius = 4.5;
      if (hasUncolBobble) {
        color = '#ffb82b'; // Gold/Amber for Bobblehead
        radius = 7.0;
      } else if (hasUncolOther) {
        color = '#22ff55'; // Bright Pip-Boy green for Magazine/Unique
        radius = 6.0;
      } else if (hasLocked) {
        color = '#ff5c5c'; // Red for locked Safe/Terminal remaining
        radius = 5.5;
      }

      if (isSelected) {
        ctx.strokeStyle = '#ffffff';
        ctx.lineWidth = 2.2;
        ctx.beginPath();
        ctx.arc(sx, sy, radius + 4, 0, Math.PI * 2);
        ctx.stroke();
      }

      ctx.fillStyle = color;
      ctx.beginPath();
      ctx.arc(sx, sy, radius, 0, Math.PI * 2);
      ctx.fill();
      ctx.strokeStyle = '#021004';
      ctx.lineWidth = 1.5;
      ctx.stroke();

      if (mapZoom >= 1.8 || hasUncolBobble || isSelected) {
        ctx.font = isSelected ? 'bold 12px Consolas, monospace' : '11px Consolas, monospace';
        ctx.fillStyle = '#020c03';
        ctx.fillText(loc.name, sx + radius + 4, sy + 4);
        ctx.fillStyle = isSelected ? '#ffffff' : color;
        ctx.fillText(loc.name, sx + radius + 3, sy + 3);
      }
    }
  }

  // Draw Player position + Radar distance rings (100m, 300m)
  if (appData?.player_coords && appData.player_coords.x !== null) {
    const puv = worldToUV(appData.player_coords.x, appData.player_coords.y);
    const px = originX + puv.u * side;
    const py = originY + puv.v * side;

    // 100m = 7000 units, 300m = 21000 units
    const r100 = (7000.0 / WORLD_SPAN) * side;
    const r300 = (21000.0 / WORLD_SPAN) * side;

    ctx.strokeStyle = 'rgba(72, 209, 255, 0.35)';
    ctx.lineWidth = 1;
    ctx.setLineDash([4, 4]);
    ctx.beginPath(); ctx.arc(px, py, r100, 0, Math.PI * 2); ctx.stroke();
    ctx.beginPath(); ctx.arc(px, py, r300, 0, Math.PI * 2); ctx.stroke();
    ctx.setLineDash([]);

    if (r100 > 18) {
      ctx.font = '10px Consolas, monospace';
      ctx.fillStyle = 'rgba(72, 209, 255, 0.75)';
      ctx.fillText('100m', px + 4, py - r100 + 11);
      ctx.fillText('300m', px + 4, py - r300 + 11);
    }

    // Player marker
    ctx.fillStyle = '#48d1ff';
    ctx.beginPath();
    ctx.arc(px, py, 7, 0, Math.PI * 2);
    ctx.fill();
    ctx.strokeStyle = '#ffffff';
    ctx.lineWidth = 2;
    ctx.stroke();

    const pname = appData?.latest_save?.player_name || 'DU';
    ctx.font = 'bold 12px Consolas, monospace';
    ctx.fillStyle = '#48d1ff';
    ctx.fillText(`🎯 ${pname}`, px + 10, py + 4);
  }
}

function initMapInteractions() {
  const canvas = document.getElementById('pipboyMapCanvas');
  if (!canvas) return;

  let isPinching = false;
  let startPinchDist = 0;
  let startPinchZoom = 1.0;

  function onPointerDown(x, y) {
    if (isPinching) return;
    isDraggingMap = true;
    dragMoved = false;
    dragStartX = x;
    dragStartY = y;
  }
  function onPointerMove(x, y) {
    if (isPinching || !isDraggingMap) return;
    const dx = x - dragStartX;
    const dy = y - dragStartY;
    if (Math.hypot(dx, dy) > 5) dragMoved = true;
    const side = Math.min(canvas.width, canvas.height) * mapZoom;
    mapCenterU = Math.max(0.0, Math.min(1.0, mapCenterU - dx / side));
    mapCenterV = Math.max(0.0, Math.min(1.0, mapCenterV - dy / side));
    dragStartX = x;
    dragStartY = y;
    drawPipboyMap();
  }
  function onPointerUp(x, y) {
    if (isPinching) return;
    if (!isDraggingMap) return;
    isDraggingMap = false;
    if (!dragMoved && appData) {
      const rect = canvas.getBoundingClientRect();
      const cx = x - rect.left;
      const cy = y - rect.top;
      const W = canvas.width, H = canvas.height;
      const side = Math.min(W, H) * mapZoom;
      const originX = W / 2 - mapCenterU * side;
      const originY = H / 2 - mapCenterV * side;

      let bestLoc = null;
      let bestDist = 26;

      // 1. Check collectible locations first
      if (appData.locations) {
        for (const loc of appData.locations) {
          if (!loc.coords) continue;
          const uv = worldToUV(loc.coords.x, loc.coords.y);
          const sx = originX + uv.u * side;
          const sy = originY + uv.v * side;
          const d = Math.hypot(cx - sx, cy - sy);
          if (d < bestDist) {
            bestDist = d;
            bestLoc = loc;
          }
        }
      }

      // 2. Check all 314 POIs
      if (!bestLoc && appData.all_pois) {
        for (const poi of appData.all_pois) {
          if (!poi.coords) continue;
          const uv = worldToUV(poi.coords.x, poi.coords.y);
          const sx = originX + uv.u * side;
          const sy = originY + uv.v * side;
          const d = Math.hypot(cx - sx, cy - sy);
          if (d < bestDist) {
            bestDist = d;
            bestLoc = poi;
          }
        }
      }

      if (bestLoc) {
        selectedMapLocId = bestLoc.id;
        renderActiveDungeon();
        drawPipboyMap();
      }
    }
  }

  canvas.addEventListener('mousedown', e => onPointerDown(e.clientX, e.clientY));
  window.addEventListener('mousemove', e => onPointerMove(e.clientX, e.clientY));
  window.addEventListener('mouseup', e => onPointerUp(e.clientX, e.clientY));

  // Touch support: 1-finger drag/pan & 2-finger pinch-to-zoom for tablet/mobile
  canvas.addEventListener('touchstart', e => {
    if (e.touches.length === 2) {
      e.preventDefault();
      isPinching = true;
      isDraggingMap = false;
      const t0 = e.touches[0];
      const t1 = e.touches[1];
      startPinchDist = Math.hypot(t0.clientX - t1.clientX, t0.clientY - t1.clientY);
      startPinchZoom = mapZoom;
    } else if (e.touches.length === 1 && !isPinching) {
      onPointerDown(e.touches[0].clientX, e.touches[0].clientY);
    }
  }, {passive: false});

  canvas.addEventListener('touchmove', e => {
    if (e.touches.length === 2 && isPinching) {
      e.preventDefault();
      const t0 = e.touches[0];
      const t1 = e.touches[1];
      const currentDist = Math.hypot(t0.clientX - t1.clientX, t0.clientY - t1.clientY);
      if (startPinchDist > 5) {
        dragMoved = true;
        const scale = currentDist / startPinchDist;
        const newZoom = Math.max(1.0, Math.min(12.0, startPinchZoom * scale));

        const rect = canvas.getBoundingClientRect();
        const midX = (t0.clientX + t1.clientX) / 2 - rect.left;
        const midY = (t0.clientY + t1.clientY) / 2 - rect.top;
        const W = canvas.width, H = canvas.height;
        const oldSide = Math.min(W, H) * mapZoom;
        const newSide = Math.min(W, H) * newZoom;

        const uAtMid = mapCenterU + (midX - W / 2) / oldSide;
        const vAtMid = mapCenterV + (midY - H / 2) / oldSide;

        mapZoom = newZoom;
        mapCenterU = Math.max(0.0, Math.min(1.0, uAtMid - (midX - W / 2) / newSide));
        mapCenterV = Math.max(0.0, Math.min(1.0, vAtMid - (midY - H / 2) / newSide));

        drawPipboyMap();
      }
    } else if (e.touches.length === 1 && !isPinching) {
      e.preventDefault();
      onPointerMove(e.touches[0].clientX, e.touches[0].clientY);
    }
  }, {passive: false});

  canvas.addEventListener('touchend', e => {
    if (isPinching) {
      if (e.touches.length < 2) {
        isPinching = false;
        dragMoved = true; // prevents firing click/select on release
      }
      return;
    }
    const t = e.changedTouches[0];
    if (t) onPointerUp(t.clientX, t.clientY);
  });

  canvas.addEventListener('wheel', e => {
    e.preventDefault();
    zoomMap(e.deltaY < 0 ? 1.2 : 0.83);
  }, {passive: false});
}
window.addEventListener('DOMContentLoaded', initMapInteractions);
window.addEventListener('resize', drawPipboyMap);

function enableTabletAudio() {
  try {
    const AudioContext = window.AudioContext || window.webkitAudioContext;
    if (!audioCtx) {
      audioCtx = new AudioContext();
    }
    if (audioCtx.state === 'suspended') {
      audioCtx.resume();
    }
    const osc = audioCtx.createOscillator();
    const gain = audioCtx.createGain();
    gain.gain.value = 0.0001;
    osc.connect(gain);
    gain.connect(audioCtx.destination);
    osc.start();

    if ('wakeLock' in navigator) {
      navigator.wakeLock.request('screen').then(wl => { wakeLock = wl; }).catch(() => {});
    }
    if ('Notification' in window && Notification.permission === 'default') {
      Notification.requestPermission();
    }

    audioArmed = true;
    const btn = document.getElementById('btnArmAudio');
    btn.className = 'armed';
    btn.innerText = '🔊 Platt-Ljud & Röst AKTIV (Redo!)';

    playPipBoyChime();
    speakSwedish('Pip-Boy radar aktiverad. Närmaste platserna visas nu överst.');
  } catch (e) {
    alert('Kunde inte starta ljud: ' + e);
  }
}

function playPipBoyChime() {
  if (!audioCtx) return;
  try {
    const now = audioCtx.currentTime;
    const notes = [587.33, 880.0, 1174.66];
    notes.forEach((freq, idx) => {
      const osc = audioCtx.createOscillator();
      const gain = audioCtx.createGain();
      osc.type = 'triangle';
      osc.frequency.setValueAtTime(freq, now + idx * 0.11);
      gain.gain.setValueAtTime(0.22, now + idx * 0.11);
      gain.gain.exponentialRampToValueAtTime(0.001, now + idx * 0.11 + 0.35);
      osc.connect(gain);
      gain.connect(audioCtx.destination);
      osc.start(now + idx * 0.11);
      osc.stop(now + idx * 0.11 + 0.36);
    });
  } catch (e) {}
}

function speakSwedish(text) {
  if (!('speechSynthesis' in window)) return;
  try {
    window.speechSynthesis.cancel();
    const utter = new SpeechSynthesisUtterance(text);
    utter.lang = 'sv-SE';
    utter.rate = 1.02;
    window.speechSynthesis.speak(utter);
  } catch (e) {}
}

function badgeForType(t) {
  if (t === 'bobblehead') return '<span class="badge badge-bobblehead">Bobblehead</span>';
  if (t === 'magazine') return '<span class="badge badge-magazine">Tidning</span>';
  if (t === 'unique') return '<span class="badge badge-unique">Unikt Vapen/Utrustning</span>';
  if (t === 'power_armor') return '<span class="badge badge-power_armor">Power Armor</span>';
  return '<span class="badge badge-special">Bonus</span>';
}

function renderItemCard(item) {
  const colClass = item.collected ? 'item-card collected' : 'item-card';
  const checkMark = item.collected ? '✓' : '';
  return `
    <div class="${colClass}" onclick="toggleCollectible('${item.id}')">
      <div class="check-box">${checkMark}</div>
      <div style="flex:1;">
        <div class="item-title">${badgeForType(item.type)} ${item.title}</div>
        <div class="item-effect">⚡ ${item.effect}</div>
        <div class="item-where">📍 <b>Var:</b> ${item.where}</div>
      </div>
    </div>
  `;
}

function renderLocksBar(locks) {
  if (!locks || locks.length === 0) return '';
  const chips = locks.map(lk => {
    const icon = lk.kind === 'Terminal' ? '💻' : (lk.kind === 'Door' ? '🚪' : '🔒');
    const cls = 'lock-chip' + (lk.level === 'Master' ? ' master' : '') + (lk.unlocked ? ' unlocked' : '');
    const status = lk.unlocked ? ' (Upplåst ✓)' : '';
    return `<span class="${cls}">${icon} <b>${lk.level}</b>: ${lk.name}${status}</span>`;
  }).join('');
  return `<div class="locks-bar"><span style="font-size:0.78rem; color:#9effb5; align-self:center;">Svåra lås/terminaler:</span> ${chips}</div>`;
}

async function toggleCollectible(itemId) {
  const charName = appData?.latest_save?.player_name || 'Daisy';
  await fetch('/api/toggle', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({character: charName, item_id: itemId})
  });
  await fetchStatus();
}

async function simulateAlert(locId) {
  if (!audioArmed) {
    enableTabletAudio();
  }
  await fetch('/api/simulate', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({loc_id: locId || null})
  });
  await fetchStatus();
}

async function saveSettings() {
  const ntfy_enabled = document.getElementById('chkNtfy').checked;
  const ntfy_topic = document.getElementById('txtNtfyTopic').value.trim();
  const pc_beep_enabled = document.getElementById('chkPcBeep').checked;
  await fetch('/api/settings', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({ntfy_enabled, ntfy_topic, pc_beep_enabled})
  });
}

function setFilter(f) {
  currentFilter = f;
  const tabs = {
    'uncollected': 'tabUncollected',
    'power_armor': 'tabPowerArmor',
    'poi_lore': 'tabPoiLore',
    'locks': 'tabLocks',
    'bobblehead': 'tabBobble',
    'all': 'tabAll'
  };
  Object.keys(tabs).forEach(k => {
    const el = document.getElementById(tabs[k]);
    if (el) el.className = (k === f) ? 'armed' : '';
  });
  renderLocationsList();
}

function renderSettlementsList() {
  if (!appData || !appData.settlements) return;
  const listEl = document.getElementById('settlementsList');
  const sumEl = document.getElementById('settlementSummary');

  const owned = appData.settlements.filter(s => s.owned);
  const totalPop = owned.reduce((acc, s) => acc + (s.population || 0), 0);
  const totalUnassigned = owned.reduce((acc, s) => acc + (s.unassigned || 0), 0);
  if (sumEl) {
    sumEl.innerText = `Ägda: ${owned.length} / ${appData.settlements.length} • Invånare: ${totalPop} (${totalUnassigned} arbetslösa)`;
  }

  const visible = showAllSettlements ? appData.settlements : owned;
  if (visible.length === 0) {
    listEl.innerHTML = '<div style="padding:10px; color:#9effb5;">Inga ägda settlements hittades i sparfilen ännu.</div>';
    return;
  }

  listEl.innerHTML = visible.map(st => {
    const distBadge = (st.dist_m !== null && st.dist_m !== undefined)
      ? `<span class="dist-pill" style="font-size:0.75rem; padding:2px 6px;">🧭 ${st.dist_m} m ${st.direction || ''}</span>`
      : '';
    if (!st.owned) {
      return `
        <div style="border:1px dashed var(--pip-green-dim); border-radius:6px; padding:10px; background:rgba(4,14,6,0.4); opacity:0.65;">
          <div style="display:flex; justify-content:space-between; align-items:center;">
            <b>🏠 ${st.name}</b>
            <div style="display:flex; gap:6px; align-items:center;">
              ${distBadge}
              <button style="padding:3px 7px; font-size:0.72rem;" onclick="centerOnCoords(${st.x}, ${st.y}, 3.6)">🗺️ Karta</button>
            </div>
          </div>
          <div style="font-size:0.8rem; color:#88cc99; margin-top:4px;">Ej upplåst / ägd ännu</div>
        </div>
      `;
    }

    const hasWarn = st.warnings && st.warnings.length > 0;
    const borderCol = hasWarn ? 'var(--pip-amber)' : 'var(--pip-green)';
    const trendArrow = st.happiness_target > st.happiness ? `📈 → ${st.happiness_target}%` : (st.happiness_target < st.happiness ? `📉 → ${st.happiness_target}%` : `• Mål ${st.happiness_target}%`);
    const warnHtml = hasWarn
      ? `<div style="margin-top:7px; display:flex; flex-wrap:wrap; gap:5px;">` +
        st.warnings.map(w => `<span style="background:rgba(255,92,92,0.2); border:1px solid var(--pip-red); color:#ff9e9e; font-size:0.75rem; padding:2px 6px; border-radius:4px; font-weight:bold;">⚠️ ${w}</span>`).join('') +
        `</div>`
      : `<div style="margin-top:6px; font-size:0.76rem; color:#77ff99;">✓ Alla basbehov uppfyllda</div>`;

    return `
      <div style="border:1.5px solid ${borderCol}; border-radius:6px; padding:10px; background:rgba(8,26,11,0.78);">
        <div style="display:flex; justify-content:space-between; align-items:center; gap:6px; border-bottom:1px dotted rgba(34,255,85,0.25); padding-bottom:6px;">
          <div style="font-weight:bold; font-size:0.98rem;">🏠 ${st.name}</div>
          <div style="display:flex; gap:5px; align-items:center;">
            ${distBadge}
            <button style="padding:3px 7px; font-size:0.72rem;" onclick="centerOnCoords(${st.x}, ${st.y}, 3.6)">🗺️ Karta</button>
          </div>
        </div>
        <div style="display:grid; grid-template-columns:repeat(3, 1fr); gap:6px; margin-top:8px; font-size:0.83rem;">
          <div>👥 <b>Pop:</b> ${st.population} ${st.unassigned > 0 ? `<span style="color:var(--pip-amber);">(${st.unassigned} fria)</span>` : ''}</div>
          <div>😊 <b>Lycka:</b> ${st.happiness}% <span style="font-size:0.74rem; color:#9effb5;">(${trendArrow})</span></div>
          <div>🛏️ <b>Sängar:</b> <span style="color:${st.beds < st.population ? 'var(--pip-red)' : 'var(--pip-green)'};">${st.beds}</span></div>
          <div>🌽 <b>Mat:</b> <span style="color:${st.food < st.population ? 'var(--pip-red)' : 'var(--pip-green)'};">${st.food}</span></div>
          <div>💧 <b>Vatten:</b> <span style="color:${st.water < st.population ? 'var(--pip-red)' : 'var(--pip-green)'};">${st.water}</span></div>
          <div>🛡️ <b>Försvar:</b> <span style="color:${st.safety < st.population ? 'var(--pip-red)' : 'var(--pip-green)'};">${st.safety}</span></div>
        </div>
        <div style="display:flex; justify-content:space-between; align-items:center; margin-top:5px; font-size:0.78rem; color:#9effb5;">
          <span>⚡ Ström: ${st.power}</span>
          <span>📻 Rekryteringsradio: ${st.radio > 0 ? 'PÅ 📡' : 'AV'}</span>
        </div>
        ${warnHtml}
      </div>
    `;
  }).join('');
}

function readPoiLore(locId) {
  if (!audioArmed) enableTabletAudio();
  let loc = (appData?.locations || []).find(l => l.id === locId);
  if (!loc && appData?.all_pois) {
    loc = appData.all_pois.find(p => p.id === locId || `poi_${p.refr_fid}` === locId);
  }
  if (!loc) return;
  const parts = [loc.name];
  if (loc.category) parts.push(`Kategori: ${loc.category}`);
  if (loc.threat) parts.push(`Hotnivå: ${loc.threat}`);
  if (loc.enemies) parts.push(`Fiender: ${loc.enemies}`);
  if (loc.lore) parts.push(loc.lore);
  if (loc.items && loc.items.length > 0) {
    const uncol = loc.items.filter(i => !i.collected);
    if (uncol.length > 0) {
      parts.push(`Här finns ${uncol.length} värdefulla föremål att samla.`);
    }
  }
  speakSwedish(parts.join('. '));
}

function renderActiveDungeon() {
  const container = document.getElementById('activeItemsContainer');
  const titleEl = document.getElementById('activeTitle');
  const regionEl = document.getElementById('activeRegion');

  let loc = null;
  if (selectedMapLocId) {
    if (appData?.locations) {
      loc = appData.locations.find(l => l.id === selectedMapLocId) || null;
    }
    if (!loc && appData?.all_pois) {
      loc = appData.all_pois.find(p => p.id === selectedMapLocId || `poi_${p.refr_fid}` === selectedMapLocId) || null;
    }
  }
  if (!loc) {
    loc = appData?.active_location;
  }

  if (!loc) {
    titleEl.innerText = '📍 INGEN KARTPLATS VALD ÄNNU';
    regionEl.innerText = '';
    container.innerHTML = '<div style="color:#9effb5;">Gå in genom en dörr i spelet eller <b>tryck på valfri prick på kartan nedan</b> så visas platsens fälthandbok, historia, fiender, svåra lås och collectibles direkt!</div>';
    return;
  }

  const distTxt = (loc.dist_m !== null && loc.dist_m !== undefined) ? ` • 🧭 ${loc.dist_m} m ${loc.direction || ''}` : '';
  const remCount = (loc.remaining_count !== undefined) ? loc.remaining_count : 0;
  titleEl.innerText = `📍 ${loc.name} ${remCount > 0 ? `(${remCount} kvar)` : ''}${distTxt}`;

  const catBadge = loc.category ? `<span class="badge" style="background:rgba(34,255,85,0.14); border:1px solid var(--pip-green-dim); color:var(--pip-green);">🏷️ ${loc.category}</span>` : '';
  const threatBadge = loc.threat ? `<span class="badge" style="background:rgba(255,170,0,0.14); border:1px solid rgba(255,170,0,0.4); color:var(--pip-amber);">⚠️ Hot: ${loc.threat}</span>` : '';
  const enemyBadge = loc.enemies ? `<span class="badge" style="background:rgba(255,80,80,0.14); border:1px solid rgba(255,80,80,0.35); color:#ff9999;">💀 Fiender: ${loc.enemies}</span>` : '';

  regionEl.innerHTML = `
    <div style="display:flex; gap:6px; flex-wrap:wrap; align-items:center;">
      ${catBadge} ${threatBadge} ${enemyBadge}
      <button style="padding:4px 9px; font-size:0.75rem; margin-left:4px;" onclick="readPoiLore('${loc.id}')">🔊 Läs upp fälthandbok</button>
    </div>
  `;

  let loreHtml = '';
  if (loc.lore) {
    loreHtml = `
      <div style="margin-bottom:12px; padding:10px 12px; background:rgba(6,25,12,0.65); border-left:3px solid var(--pip-green); font-size:0.88rem; line-height:1.48; color:#d8ffd9; border-radius:3px;">
        📜 <b>Historik & Fälthandbok:</b> ${loc.lore}
      </div>
    `;
  }

  let itemsHtml = '';
  if (loc.items && loc.items.length > 0) {
    itemsHtml = loc.items.map(renderItemCard).join('');
  } else {
    itemsHtml = `<div style="padding:8px; color:#8cd89e; font-size:0.83rem;">ℹ️ Inga unika perk-tidningar eller bobbleheads är katalogiserade här. Platsen är fri att utforska för ammunition, skrot och förkrigsfynd!</div>`;
  }

  const locksHtml = renderLocksBar(loc.locks);

  container.innerHTML = loreHtml + itemsHtml + locksHtml;
}

function renderLocationsList() {
  if (!appData) return;
  const q = (document.getElementById('searchInput').value || '').trim().toLowerCase();
  const listEl = document.getElementById('locationsList');

  // Special mode: Power Armors tab
  if (currentFilter === 'power_armor') {
    const pas = (appData.power_armors || []).filter(pa => {
      if (!q) return true;
      return (pa.name + ' ' + pa.suit_label + ' ' + pa.near_name).toLowerCase().includes(q);
    });
    if (pas.length === 0) {
      listEl.innerHTML = '<div style="padding:12px; color:#9effb5;">Inga Power Armors matchade din sökning.</div>';
      return;
    }
    listEl.innerHTML = pas.map(pa => {
      const distBadge = (pa.dist_m !== null && pa.dist_m !== undefined)
        ? `<span class="dist-pill">🧭 ${pa.dist_m} m ${pa.direction || ''}</span>`
        : '';
      const statusBadge = pa.claimed
        ? `<span class="status-pill" style="opacity:0.6;">✓ Redan hämtad / flyttad</span>`
        : `<span class="status-pill" style="border-color:#c466ff; color:#e5b8ff; background:rgba(196,102,255,0.16); font-weight:bold;">🛡️ KVAR I VÄRLDEN</span>`;
      return `
        <div style="border:1px solid ${pa.claimed ? 'var(--pip-green-dim)' : '#c466ff'}; border-radius:6px; padding:10px; background:rgba(12,18,22,0.7); ${pa.claimed ? 'opacity:0.55;' : ''}">
          <div class="loc-header">
            <div>
              <div class="loc-name" style="color:${pa.claimed ? 'var(--pip-green)' : '#e5b8ff'};">🛡️ ${pa.name}</div>
              <div class="loc-region" style="color:var(--pip-amber);">⚡ Modell: ${pa.suit_label}</div>
              <div style="font-size:0.84rem; color:#b8ffcc; margin-top:3px;">📍 Utomhus-spawn i Commonwealth (${pa.near_dist_m} m från <b>${pa.near_name}</b>) • RefID: ${pa.refr_hex}</div>
            </div>
            <div style="display:flex; gap:6px; align-items:center; flex-wrap:wrap;">
              ${distBadge}
              ${statusBadge}
              <button style="padding:5px 9px; font-size:0.76rem;" onclick="centerOnCoords(${pa.x}, ${pa.y}, 4.2)">🗺️ Visa på kartan</button>
            </div>
          </div>
        </div>
      `;
    }).join('');
    return;
  }

  // Special mode: All 314 POIs Field Guide / Lore tab
  if (currentFilter === 'poi_lore') {
    const pois = (appData.all_pois || []).filter(p => {
      if (!q) return true;
      return (p.name + ' ' + (p.category || '') + ' ' + (p.threat || '') + ' ' + (p.enemies || '') + ' ' + (p.lore || '')).toLowerCase().includes(q);
    });
    if (pois.length === 0) {
      listEl.innerHTML = '<div style="padding:12px; color:#9effb5;">Inga platser i fälthandboken matchade din sökning.</div>';
      return;
    }
    listEl.innerHTML = pois.map(p => {
      const distBadge = (p.dist_m !== null && p.dist_m !== undefined)
        ? `<span class="dist-pill">🧭 ${p.dist_m} m ${p.direction || ''}</span>`
        : '';
      const colBadge = (p.remaining_count > 0)
        ? `<span class="badge badge-magazine" style="font-size:0.75rem;">⭐ ${p.remaining_count} värdesak kvar</span>`
        : (p.has_collectibles ? `<span class="status-pill">✓ Rensad</span>` : `<span class="status-pill" style="opacity:0.6;">⚪ Utforskning</span>`);
      return `
        <div style="border:1px solid var(--pip-green-dim); border-radius:6px; padding:10px; background:rgba(12,18,22,0.7);">
          <div class="loc-header">
            <div>
              <div class="loc-name" style="color:var(--pip-green);">📍 ${p.name}</div>
              <div style="font-size:0.78rem; color:var(--pip-amber); margin-top:2px;">🏷️ ${p.category} • ⚠️ Hot: ${p.threat} • 💀 ${p.enemies}</div>
            </div>
            <div style="display:flex; gap:6px; align-items:center; flex-wrap:wrap;">
              ${distBadge}
              ${colBadge}
              <button style="padding:5px 9px; font-size:0.76rem;" onclick="centerOnCoords(${p.coords.x}, ${p.coords.y}, 3.8); selectedMapLocId='${p.id}'; renderActiveDungeon();">🗺️ Visa på kartan</button>
              <button style="padding:5px 9px; font-size:0.76rem;" onclick="readPoiLore('${p.id}')">🔊 Läs upp</button>
            </div>
          </div>
          <div style="font-size:0.83rem; line-height:1.42; color:#c6ffd0; margin-top:8px; padding-left:8px; border-left:2px solid var(--pip-green-dim);">
            ${p.lore}
          </div>
        </div>
      `;
    }).join('');
    return;
  }

  const filtered = appData.locations.filter(loc => {
    if (q) {
      const lockText = (loc.locks || []).map(l => l.level + ' ' + l.name + ' ' + l.kind).join(' ');
      const hay = (loc.name + ' ' + loc.region + ' ' + loc.aliases.join(' ') + ' ' + lockText + ' ' + loc.items.map(i => i.title + ' ' + i.effect + ' ' + i.where).join(' ')).toLowerCase();
      return hay.includes(q);
    }
    if (currentFilter === 'uncollected') {
      return loc.remaining_count > 0;
    }
    if (currentFilter === 'locks') {
      return loc.locked_count > 0;
    }
    if (currentFilter === 'bobblehead') {
      return loc.items.some(i => i.type === 'bobblehead');
    }
    return true;
  });

  if (filtered.length === 0) {
    listEl.innerHTML = '<div style="padding:12px; color:#9effb5;">Inga platser matchade ditt filter.</div>';
    return;
  }

  listEl.innerHTML = filtered.map(loc => {
    const distBadge = (loc.dist_m !== null && loc.dist_m !== undefined)
      ? `<span class="dist-pill">🧭 ${loc.dist_m} m ${loc.direction || ''}</span>`
      : '';
    return `
      <div style="border:1px solid var(--pip-green-dim); border-radius:6px; padding:10px; background:rgba(6,20,8,0.65);">
        <div class="loc-header">
          <div>
            <div class="loc-name">📍 ${loc.name}</div>
            <div class="loc-region">${loc.region}</div>
          </div>
          <div style="display:flex; gap:6px; align-items:center; flex-wrap:wrap;">
            ${distBadge}
            <span class="status-pill">${loc.remaining_count} kvar</span>
            <button style="padding:5px 9px; font-size:0.76rem;" onclick="simulateAlert('${loc.id}')">🔊 Läs upp</button>
          </div>
        </div>
        <div style="margin-top:8px;">
          ${loc.items.map(renderItemCard).join('')}
          ${renderLocksBar(loc.locks)}
        </div>
      </div>
    `;
  }).join('');
}

async function fetchStatus() {
  try {
    const res = await fetch('/api/status');
    const data = await res.json();
    appData = data;

    if (data.latest_save) {
      const s = data.latest_save;
      document.getElementById('charStatus').innerText =
        `Karaktär: ${s.player_name} (Level ${s.level}) • Nuvarande zon: ${s.location_name}`;
      document.getElementById('saveStatus').innerText =
        `Senaste save: ${s.time_str.split(' ')[1]}`;
    }

    document.getElementById('totalProgress').innerText =
      `Hittade (${data.stats.character}): ${data.stats.total_collected} / ${data.stats.total_items}`;

    if (!hasCenteredInitially && data.player_coords && data.player_coords.x !== null) {
      hasCenteredInitially = true;
      centerOnPlayer(2.8);
    }

    if (lastSeenEventId === null) {
      document.getElementById('chkNtfy').checked = !!data.settings.ntfy_enabled;
      document.getElementById('txtNtfyTopic').value = data.settings.ntfy_topic || '';
      document.getElementById('chkPcBeep').checked = !!data.settings.pc_beep_enabled;
      lastSeenEventId = data.event_counter;
    } else if (data.event_counter > lastSeenEventId && data.last_alert) {
      lastSeenEventId = data.event_counter;
      selectedMapLocId = null;
      const alertObj = data.last_alert;
      playPipBoyChime();
      speakSwedish(alertObj.speech_text);
      if ('Notification' in window && Notification.permission === 'granted') {
        new Notification(`☢️ ${alertObj.location_name}`, { body: alertObj.speech_text });
      }
    }

    renderActiveDungeon();
    renderSettlementsList();
    renderLocationsList();
    drawPipboyMap();
  } catch (e) {}
}

setInterval(fetchStatus, 1200);
fetchStatus();
</script>
</body>
</html>
"""


STATE = RadarState()


class RadarHTTPHandler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        pass

    def _send_json(self, payload: dict, status: int = 200):
        raw = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self):
        parsed = urlparse(self.path)
        if parsed.path == "/api/status":
            self._send_json(STATE.get_status_snapshot())
            return

        if parsed.path == "/api/markers":
            self._send_json({"markers": ALL_MAP_MARKERS})
            return

        if parsed.path == "/worldmap.png" and WORLDMAP_PNG.exists():
            raw = WORLDMAP_PNG.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "image/png")
            self.send_header("Content-Length", str(len(raw)))
            self.send_header("Cache-Control", "public, max-age=3600")
            self.end_headers()
            self.wfile.write(raw)
            return

        raw = HTML_PAGE.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_POST(self):
        parsed = urlparse(self.path)
        length = int(self.headers.get("Content-Length", "0"))
        body = self.rfile.read(length).decode("utf-8") if length > 0 else "{}"
        try:
            data = json.loads(body)
        except Exception:
            data = {}

        if parsed.path == "/api/toggle":
            char_name = data.get("character", "Daisy")
            item_id = data.get("item_id", "")
            now_col = STATE.toggle_collected(char_name, item_id)
            self._send_json({"ok": True, "collected": now_col})
            return

        if parsed.path == "/api/simulate":
            loc_id = data.get("loc_id")
            STATE.trigger_simulated_alert(loc_id)
            self._send_json({"ok": True})
            return

        if parsed.path == "/api/settings":
            with STATE.lock:
                if "ntfy_enabled" in data:
                    STATE.settings["ntfy_enabled"] = bool(data["ntfy_enabled"])
                if "ntfy_topic" in data:
                    STATE.settings["ntfy_topic"] = str(data["ntfy_topic"]).strip()
                if "pc_beep_enabled" in data:
                    STATE.settings["pc_beep_enabled"] = bool(data["pc_beep_enabled"])
                STATE.save_state()
            self._send_json({"ok": True, "settings": STATE.settings})
            return

        self._send_json({"error": "Not found"}, status=404)


def watcher_loop():
    while True:
        STATE.check_for_new_saves()
        time.sleep(1.0)


def main():
    lan_ip = get_lan_ip()
    t = threading.Thread(target=watcher_loop, daemon=True)
    t.start()

    server = ThreadingHTTPServer(("0.0.0.0", PORT), RadarHTTPHandler)
    print("=" * 64)
    print("  PIP-BOY 3000 COLLECTIBLE RADAR AR IGANG!")
    print("=" * 64)
    print(f"  Oppna pa din Samsung Tab (Wi-Fi):  http://{lan_ip}:{PORT}")
    print(f"  Oppna pa PC:n:                     http://localhost:{PORT}")
    print(f"  Bevakar Saves-mapp:                {SAVES_DIR}")
    if STATE.latest_save:
        s = STATE.latest_save
        print(f"  Aktiv karaktar:                    {s['player_name']} (Level {s['level']}) @ {s['location_name']}")
    print("=" * 64)
    server.serve_forever()


if __name__ == "__main__":
    main()
