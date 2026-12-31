# -*- coding: utf-8 -*-
"""
Wasteland Scanner — Tactical Collectible Radar & Live Automap Server
=====================================================================
Starts a local HTTP + REST dashboard (port 8080) accessible on this PC or any phone/tablet over Wi-Fi.
Supports two live telemetry backends seamlessly:
  1. Console / Network Mode (PS4 / PS5 / Xbox / PC): Connects over Wi-Fi/LAN via the Fallout 4
     Companion Protocol (UDP 28000 / TCP 27000) to stream live local automap frames,
     live GPS coordinates & compass heading, active/completed quests, inventory collectibles,
     and workshop settlement stats — no local save files required.
  2. PC Local Save Mode: Watches ``Documents\\My Games\\Fallout4\\Saves`` for new ``.fos`` files
     for instant ChangeForm detection (unlocked safes/terminals, Power Armor frames, Overdue Books,
     and exact companion affinity percentages).
"""

import json
import math
import os
import re
import socket
import struct
import threading
import time
import zlib
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

import requests
import sys
import webbrowser

from db.collectibles_db import COLLECTIBLES_LOCATIONS, ITEM_FORMIDS, match_location
from db.faction_quests_db import (
    FACTION_QUESTS,
    PEACE_ENDING_GUIDE,
    NUKA_WORLD_FACTION_QUESTS,
    NUKA_WORLD_LOCKOUT_GUIDE,
    FAR_HARBOR_FACTION_QUESTS,
    FAR_HARBOR_LOCKOUT_GUIDE,
    AUTOMATRON_FACTION_QUESTS,
    AUTOMATRON_GUIDE,
)
from db.quests_db import ALL_QUESTS, QUEST_CATEGORIES
from db.dungeon_advisor_db import evaluate_dungeon_decision
from db.dungeon_floorplans_db import DUNGEON_FLOORPLANS
from db.overdue_books_db import (
    OVERDUE_BOOK_GROUPS,
    BOOK_RETURN_MACHINES,
    BOOK_RETURN_PRIZE_POOL,
    TOKENS_PER_BOOK,
    XP_PER_RETURN,
)
from db.perks_db import PERK_GUIDE_DATA
from pipboy_companion import companion_client
from db.interior_markers_db import INTERIOR_MARKERS_BY_CELL, CELL_DISPLAY_TO_EDID
from db.door_markers_db import DOOR_MARKERS_BY_CELL
from ba2_map_extractor import extract_local_worldmap_png, extract_farharbor_worldmap_png, extract_nukaworld_worldmap_png

for _dlc_int_name in ("farharbor_interiors.json", "nukaworld_interiors.json"):
    _dlc_int_file = Path(__file__).resolve().parent / "data" / _dlc_int_name
    if _dlc_int_file.exists():
        try:
            _dlc_int = json.loads(_dlc_int_file.read_text(encoding="utf-8"))
            for _cid, _items in _dlc_int.get("interior_markers_by_cell", {}).items():
                INTERIOR_MARKERS_BY_CELL.setdefault(_cid, []).extend(_items)
            for _cid, _doors in _dlc_int.get("door_markers_by_cell", {}).items():
                DOOR_MARKERS_BY_CELL.setdefault(_cid, []).extend(_doors)
            for _dk, _ed in _dlc_int.get("cell_display_to_edid", {}).items():
                CELL_DISPLAY_TO_EDID.setdefault(_dk, _ed)
        except Exception:
            pass

INTERIOR_CELL_LOOKUP = {k.lower(): k for k in INTERIOR_MARKERS_BY_CELL}
for _dk in DOOR_MARKERS_BY_CELL:
    INTERIOR_CELL_LOOKUP.setdefault(_dk.lower(), _dk)
for _disp_k, _canon_edid in CELL_DISPLAY_TO_EDID.items():
    INTERIOR_CELL_LOOKUP.setdefault(_disp_k.lower(), _canon_edid)

if getattr(sys, 'frozen', False):
    BUNDLE_DIR = Path(sys._MEIPASS)
    DATA_DIR = Path(sys.executable).resolve().parent
else:
    BUNDLE_DIR = Path(__file__).resolve().parent
    DATA_DIR = BUNDLE_DIR

BASE_DIR = BUNDLE_DIR
STATIC_DATA_DIR = BUNDLE_DIR / "data"
STATE_FILE = DATA_DIR / "collected_state.json"
META_FILE = STATIC_DATA_DIR / "locations_meta.json"
MARKERS_FILE = STATIC_DATA_DIR / "all_map_markers.json"
FARHARBOR_MARKERS_FILE = STATIC_DATA_DIR / "farharbor_map_markers.json"
NUKAWORLD_MARKERS_FILE = STATIC_DATA_DIR / "nukaworld_map_markers.json"
FARHARBOR_EXTRAS_FILE = STATIC_DATA_DIR / "farharbor_extras.json"
NUKAWORLD_EXTRAS_FILE = STATIC_DATA_DIR / "nukaworld_extras.json"
PA_SETTLEMENTS_FILE = STATIC_DATA_DIR / "power_armors_and_settlements.json"
POI_LORE_FILE = STATIC_DATA_DIR / "all_poi_lore.json"
UNMARKED_SECRETS_FILE = STATIC_DATA_DIR / "unmarked_secrets.json"
FREEDOM_TRAIL_FILE = STATIC_DATA_DIR / "freedom_trail.json"
CAPS_STASHES_FILE = STATIC_DATA_DIR / "caps_stashes.json"
EXTERIOR_LOCKS_FILE = STATIC_DATA_DIR / "exterior_locks.json"
EXTERIOR_COLLECTIBLES_FILE = STATIC_DATA_DIR / "exterior_collectibles.json"
RESPAWN_META_FILE = STATIC_DATA_DIR / "location_respawn_meta.json"
WORLDMAP_PNG = BUNDLE_DIR / "maps" / "worldmap.png"
FARHARBOR_WORLDMAP_PNG = BUNDLE_DIR / "maps" / "worldmap_farharbor.png"
NUKAWORLD_WORLDMAP_PNG = BUNDLE_DIR / "maps" / "worldmap_nukaworld.png"
_BA2_MAP_CHECKED = False
_BA2_FH_MAP_CHECKED = False
_BA2_NW_MAP_CHECKED = False


def resolve_worldmap_path() -> Path:
    """
    Resolve the Commonwealth world map background cleanly:
      1. User-supplied `worldmap.png` alongside the executable (manual override).
      2. Auto-extracted `worldmap_extracted.png` decoded read-only from the player's
         own locally installed PC copy of Fallout 4 (`Data/Fallout4 - Textures*.ba2`).
      3. Bundled public-domain U.S. Census TIGER/GIS phosphor map (for PS5/console users).
    """
    global _BA2_MAP_CHECKED
    custom_map = DATA_DIR / "worldmap.png"
    # When running directly from source (`DATA_DIR == BUNDLE_DIR`), avoid treating the
    # bundled public-domain worldmap.png as a manual user override.
    if custom_map.exists() and custom_map != WORLDMAP_PNG:
        return custom_map

    extracted_map = DATA_DIR / "worldmap_extracted.png"
    if os.environ.get("WASTELAND_NO_BA2") != "1":
        if extracted_map.exists() and extracted_map.stat().st_size > 100_000:
            return extracted_map
        if not _BA2_MAP_CHECKED:
            _BA2_MAP_CHECKED = True
            try:
                if extract_local_worldmap_png(extracted_map):
                    return extracted_map
            except Exception:
                pass
    return WORLDMAP_PNG


def resolve_farharbor_worldmap_path() -> Path:
    """Resolve the Far Harbor (DLC03FarHarbor) world map PNG."""
    global _BA2_FH_MAP_CHECKED
    custom_map = DATA_DIR / "worldmap_farharbor.png"
    if custom_map.exists() and custom_map != FARHARBOR_WORLDMAP_PNG:
        return custom_map

    extracted_map = DATA_DIR / "worldmap_farharbor_extracted.png"
    if os.environ.get("WASTELAND_NO_BA2") != "1":
        if extracted_map.exists() and extracted_map.stat().st_size > 100_000:
            return extracted_map
        if not _BA2_FH_MAP_CHECKED:
            _BA2_FH_MAP_CHECKED = True
            try:
                if extract_farharbor_worldmap_png(extracted_map):
                    return extracted_map
            except Exception:
                pass
    return FARHARBOR_WORLDMAP_PNG


def resolve_nukaworld_worldmap_path() -> Path:
    """Resolve the Nuka-World (NukaWorld) world map PNG."""
    global _BA2_NW_MAP_CHECKED
    custom_map = DATA_DIR / "worldmap_nukaworld.png"
    if custom_map.exists() and custom_map != NUKAWORLD_WORLDMAP_PNG:
        return custom_map

    extracted_map = DATA_DIR / "worldmap_nukaworld_extracted.png"
    if os.environ.get("WASTELAND_NO_BA2") != "1":
        if extracted_map.exists() and extracted_map.stat().st_size > 100_000:
            return extracted_map
        if not _BA2_NW_MAP_CHECKED:
            _BA2_NW_MAP_CHECKED = True
            try:
                if extract_nukaworld_worldmap_png(extracted_map):
                    return extracted_map
            except Exception:
                pass
    return NUKAWORLD_WORLDMAP_PNG
SAVES_DIR = Path(os.path.expanduser("~")) / "Documents" / "My Games" / "Fallout4" / "Saves"
SERVER_START_TIME = time.time()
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

FARHARBOR_MAP_MARKERS: list = []
if FARHARBOR_MARKERS_FILE.exists():
    try:
        FARHARBOR_MAP_MARKERS = json.loads(FARHARBOR_MARKERS_FILE.read_text(encoding="utf-8"))
        for _fm in FARHARBOR_MAP_MARKERS:
            if "refr_fid" not in _fm and "form_id" in _fm:
                try:
                    _fm["refr_fid"] = int(str(_fm["form_id"]), 16)
                except ValueError:
                    pass
    except Exception:
        FARHARBOR_MAP_MARKERS = []

NUKAWORLD_MAP_MARKERS: list = []
if NUKAWORLD_MARKERS_FILE.exists():
    try:
        NUKAWORLD_MAP_MARKERS = json.loads(NUKAWORLD_MARKERS_FILE.read_text(encoding="utf-8"))
    except Exception:
        NUKAWORLD_MAP_MARKERS = []

FARHARBOR_EXTRAS: dict = {"power_armors": [], "almanacs": [], "locks": []}
if FARHARBOR_EXTRAS_FILE.exists():
    try:
        FARHARBOR_EXTRAS = json.loads(FARHARBOR_EXTRAS_FILE.read_text(encoding="utf-8"))
    except Exception:
        FARHARBOR_EXTRAS = {"power_armors": [], "almanacs": [], "locks": []}

NUKAWORLD_EXTRAS: dict = {"power_armors": [], "scav_magazines": [], "locks": [], "caps_stashes": []}
if NUKAWORLD_EXTRAS_FILE.exists():
    try:
        NUKAWORLD_EXTRAS = json.loads(NUKAWORLD_EXTRAS_FILE.read_text(encoding="utf-8"))
    except Exception:
        NUKAWORLD_EXTRAS = {"power_armors": [], "scav_magazines": [], "locks": [], "caps_stashes": []}

DLC_SETTLEMENTS: list[dict] = [
    {"refr_fid": 0x0302064C, "low24": 0x02064C, "edid": "DLC03LongfellowsCabinWorkshopRef", "name": "Longfellow's Cabin", "x": 55640.2, "y": 42610.6, "worldspace": "farharbor"},
    {"refr_fid": 0x03038EA8, "low24": 0x038EA8, "edid": "DLC03DaltonFarmWorkshopRef", "name": "Dalton Farm", "x": 4067.4, "y": 61930.9, "worldspace": "farharbor"},
    {"refr_fid": 0x0300AB20, "low24": 0x00AB20, "edid": "DLC03NationalParkVisitorsCenterWorkshopRef", "name": "National Park Visitor's Center", "x": 24161.5, "y": 44910.0, "worldspace": "farharbor"},
    {"refr_fid": 0x0301C6AA, "low24": 0x01C6AA, "edid": "DLC03EchoLakeLumberWorkshopRef", "name": "Echo Lake Lumber", "x": -21793.1, "y": 4657.2, "worldspace": "farharbor"},
    {
        "refr_fid": 0x0600BCE7,
        "low24": 0x00BCE7,
        "edid": "DLC04RedRocketWorkshopREF",
        "name": "Nuka-World Red Rocket",
        "x": 21882.1,
        "y": 31540.0,
        "worldspace": "nukaworld",
        "vanilla_stations": [
            {"kind": "power_armor", "label": "Power Armor Station", "x": 22036.4, "y": 31779.8},
            {"kind": "armor", "label": "Armor Workbench", "x": 21855.0, "y": 32049.0},
        ],
    },
]

UNMARKED_SECRETS: list = []
if UNMARKED_SECRETS_FILE.exists():
    try:
        UNMARKED_SECRETS = json.loads(UNMARKED_SECRETS_FILE.read_text(encoding="utf-8"))
    except Exception:
        UNMARKED_SECRETS = []

FREEDOM_TRAIL_DATA: dict = {"path": [], "markers": []}
if FREEDOM_TRAIL_FILE.exists():
    try:
        FREEDOM_TRAIL_DATA = json.loads(FREEDOM_TRAIL_FILE.read_text(encoding="utf-8"))
    except Exception:
        FREEDOM_TRAIL_DATA = {"path": [], "markers": []}

CAPS_STASHES_EXTERIOR: list = []
if CAPS_STASHES_FILE.exists():
    try:
        CAPS_STASHES_EXTERIOR = json.loads(CAPS_STASHES_FILE.read_text(encoding="utf-8"))
    except Exception:
        CAPS_STASHES_EXTERIOR = []

EXTERIOR_LOCKS: list = []
if EXTERIOR_LOCKS_FILE.exists():
    try:
        EXTERIOR_LOCKS = json.loads(EXTERIOR_LOCKS_FILE.read_text(encoding="utf-8"))
    except Exception:
        EXTERIOR_LOCKS = []

EXTERIOR_COLLECTIBLES: list = []
if EXTERIOR_COLLECTIBLES_FILE.exists():
    try:
        EXTERIOR_COLLECTIBLES = json.loads(EXTERIOR_COLLECTIBLES_FILE.read_text(encoding="utf-8"))
    except Exception:
        EXTERIOR_COLLECTIBLES = []

LOCATION_RESPAWN_META: dict = {}
if RESPAWN_META_FILE.exists():
    try:
        LOCATION_RESPAWN_META = json.loads(RESPAWN_META_FILE.read_text(encoding="utf-8"))
    except Exception:
        LOCATION_RESPAWN_META = {}

TRACKED_RESPAWN_CELL_FIDS: set[int] = {
    cfid for v in LOCATION_RESPAWN_META.values() for cfid in v.get("cell_fids", [])
}
TRACKED_RESPAWN_LCTN_FIDS: set[int] = {
    v["lctn_fid"] for v in LOCATION_RESPAWN_META.values() if v.get("lctn_fid")
}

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

# Catalog of Settlement Crafting Workstations, Vendor Stores, and Utility Stations.
# Used both to detect player-built objects inside .fos saves and for manual PS5/Xbox UI toggles.
WORKSHOP_FACILITY_CATALOG = [
    # --- Vendor Stores (base Fallout4.esm Lv1 / Lv2 / Lv3 + Vault-Tec Workshop counters) ---
    {
        "kind": "store_misc",
        "short_label": "General Trader",
        "icon": "🏪",
        "category": "store",
        "fids": {
            ("Fallout4.esm", 0x020594): "Trading Stand (Lv1)",
            ("Fallout4.esm", 0x1102F3): "Trading Shop (Lv2)",
            ("Fallout4.esm", 0x1102F4): "Trading Emporium (Lv3)",
            ("Fallout4.esm", 0x24A07E): "Vault General Counter (Lv1)",
            ("Fallout4.esm", 0x24A07D): "Vault General Counter (Lv2)",
            ("Fallout4.esm", 0x24A07F): "Vault General Emporium (Lv3)",
        },
    },
    {
        "kind": "store_weapons",
        "short_label": "Weapons Store",
        "icon": "⚔️",
        "category": "store",
        "fids": {
            ("Fallout4.esm", 0x10C048): "Weapons Stand (Lv1)",
            ("Fallout4.esm", 0x10C049): "Weapons Shop (Lv2)",
            ("Fallout4.esm", 0x10C04A): "Weapons Emporium (Lv3)",
            ("Fallout4.esm", 0x24A083): "Vault Weapons Counter (Lv1)",
            ("Fallout4.esm", 0x24A084): "Vault Weapons Counter (Lv2)",
            ("Fallout4.esm", 0x24A085): "Vault Weapons Emporium (Lv3)",
        },
    },
    {
        "kind": "store_armor",
        "short_label": "Armor Store",
        "icon": "🛡️",
        "category": "store",
        "fids": {
            ("Fallout4.esm", 0x10FCB2): "Armor Stand (Lv1)",
            ("Fallout4.esm", 0x10FCB3): "Armor Shop (Lv2)",
            ("Fallout4.esm", 0x10FCB4): "Armor Emporium (Lv3)",
            ("Fallout4.esm", 0x24A086): "Vault Armor Counter (Lv1)",
            ("Fallout4.esm", 0x24A087): "Vault Armor Counter (Lv2)",
            ("Fallout4.esm", 0x24A088): "Vault Armor Emporium (Lv3)",
        },
    },
    {
        "kind": "store_clinic",
        "short_label": "Clinic / Doctor",
        "icon": "🏥",
        "category": "store",
        "fids": {
            ("Fallout4.esm", 0x18AF95): "First Aid Station (Lv1)",
            ("Fallout4.esm", 0x18AF96): "Clinic (Lv2)",
            ("Fallout4.esm", 0x18AF97): "Surgery Center (Lv3)",
            ("Fallout4.esm", 0x24A089): "Vault Clinic Counter (Lv1)",
            ("Fallout4.esm", 0x24A08A): "Vault Clinic Counter (Lv2)",
            ("Fallout4.esm", 0x24A08B): "Vault Surgery Counter (Lv3)",
        },
    },
    {
        "kind": "store_bar",
        "short_label": "Bar / Restaurant",
        "icon": "🍺",
        "category": "store",
        "fids": {
            ("Fallout4.esm", 0x05C2A1): "Drink Stand (Lv1)",
            ("Fallout4.esm", 0x1102F1): "Bar (Lv2)",
            ("Fallout4.esm", 0x1102F2): "Restaurant (Lv3)",
            ("Fallout4.esm", 0x24A08C): "Vault Soda Bar (Lv1)",
            ("Fallout4.esm", 0x24A08D): "Vault Bar Counter (Lv2)",
            ("Fallout4.esm", 0x24A08E): "Vault Restaurant (Lv3)",
            ("Fallout4.esm", 0x0C45EE): "Beer Keg / Drink Counter",
            ("Fallout4.esm", 0x1254E7): "Specialty Bar",
        },
    },
    {
        "kind": "store_clothing",
        "short_label": "Clothing Store",
        "icon": "👕",
        "category": "store",
        "fids": {
            ("Fallout4.esm", 0x06462B): "Clothing Stand (Lv1)",
            ("Fallout4.esm", 0x064643): "Clothing Shop (Lv2)",
            ("Fallout4.esm", 0x064667): "Clothing Emporium (Lv3)",
            ("Fallout4.esm", 0x24A080): "Vault Clothing Counter (Lv1)",
            ("Fallout4.esm", 0x24A081): "Vault Clothing Counter (Lv2)",
            ("Fallout4.esm", 0x24A082): "Vault Clothing Emporium (Lv3)",
        },
    },
    # --- Crafting Workstations ---
    {
        "kind": "weapons",
        "short_label": "Weapons Workbench",
        "icon": "🔫",
        "category": "workstation",
        "fids": {
            ("Fallout4.esm", 0x17B3A4): "Weapons Workbench",
            ("Fallout4.esm", 0x17E787): "Weapons Workbench",
        },
    },
    {
        "kind": "armor",
        "short_label": "Armor Workbench",
        "icon": "🦺",
        "category": "workstation",
        "fids": {
            ("Fallout4.esm", 0x12EA9B): "Armor Workbench",
        },
    },
    {
        "kind": "chem",
        "short_label": "Chemistry Station",
        "icon": "⚗️",
        "category": "workstation",
        "fids": {
            ("Fallout4.esm", 0x12F2F5): "Chemistry Station",
            ("Fallout4.esm", 0x1487C1): "Chemistry Station",
        },
    },
    {
        "kind": "cooking",
        "short_label": "Cooking Station",
        "icon": "🍳",
        "category": "workstation",
        "fids": {
            ("Fallout4.esm", 0x10C3B6): "Cooking Station",
            ("Fallout4.esm", 0x14FBCD): "Cooking Station",
            ("Fallout4.esm", 0x1865B9): "Cooking Station",
            ("Fallout4.esm", 0x0C79B4): "Cooking Stove",
            ("Fallout4.esm", 0x2476B7): "Cooking Spit",
        },
    },
    {
        "kind": "power_armor",
        "short_label": "Power Armor Station",
        "icon": "🦾",
        "category": "workstation",
        "fids": {
            ("Fallout4.esm", 0x157FEB): "Power Armor Station",
            ("Fallout4.esm", 0x13BD08): "Power Armor Station (Overhead)",
        },
    },
    {
        "kind": "robot",
        "short_label": "Robot Workbench",
        "icon": "🤖",
        "category": "workstation",
        "fids": {
            ("DLCRobot.esm", 0x001F16): "Robot Workbench",
        },
    },
    # --- Settlement Utility & Specialty Stations ---
    {
        "kind": "scavenging",
        "short_label": "Scavenging Station",
        "icon": "♻️",
        "category": "utility",
        "fids": {
            ("Fallout4.esm", 0x08674C): "Scavenging Station",
        },
    },
    {
        "kind": "caravan",
        "short_label": "Caravan Post",
        "icon": "🐪",
        "category": "utility",
        "fids": {
            ("Fallout4.esm", 0x0A46FC): "Bunker Hill Caravan Post",
        },
    },
    {
        "kind": "artillery",
        "short_label": "Artillery Piece",
        "icon": "💣",
        "category": "utility",
        "fids": {
            ("Fallout4.esm", 0x18863A): "Minutemen Artillery",
        },
    },
    {
        "kind": "barber",
        "short_label": "Barber Chair",
        "icon": "💈",
        "category": "utility",
        "fids": {
            ("DLCworkshop03.esm", 0x0052B5): "Barber Chair",
        },
    },
    {
        "kind": "surgery",
        "short_label": "Facial Surgery Chair",
        "icon": "🩺",
        "category": "utility",
        "fids": {
            ("DLCworkshop03.esm", 0x0052B6): "Facial Reconstruction Surgery Chair",
        },
    },
    {
        "kind": "soda",
        "short_label": "Soda Fountain",
        "icon": "🥤",
        "category": "utility",
        "fids": {
            ("DLCworkshop03.esm", 0x004F5F): "Vault-Tec Soda Fountain",
            ("DLCworkshop03.esm", 0x004F60): "Vault-Tec Soda Fountain",
            ("DLCworkshop03.esm", 0x004F61): "Vault-Tec Soda Fountain",
            ("DLCworkshop03.esm", 0x0010FC): "Vault-Tec Soda Fountain",
        },
    },
]

WORKSHOP_FACILITY_BY_KIND: dict[str, dict] = {
    entry["kind"]: {
        "kind": entry["kind"],
        "short_label": entry["short_label"],
        "icon": entry["icon"],
        "category": entry["category"],
    }
    for entry in WORKSHOP_FACILITY_CATALOG
}

WORKSHOP_FACILITY_BY_BASE_FID: dict[tuple[str, int], dict] = {}
for _entry in WORKSHOP_FACILITY_CATALOG:
    for _fkey, _flabel in _entry["fids"].items():
        WORKSHOP_FACILITY_BY_BASE_FID[_fkey] = {
            "kind": _entry["kind"],
            "label": _flabel,
            "short_label": _entry["short_label"],
            "icon": _entry["icon"],
            "category": _entry["category"],
        }

SETTLEMENT_NAME_ALIASES: dict[str, str] = {
    "sanctuary hills": "sanctuary",
    "starlight drive-in": "starlight drive in",
    "sunshine tidings co-op": "sunshine tidings co op",
    "covenant": "covenant",
    "boston airport": "boston airport",
}


def _norm_settlement_name(name: str) -> str:
    """Normalize settlement names across Channel 3 live feed and static save data."""
    s = re.sub(r"[-_']+", " ", (name or "").strip().lower())
    s = re.sub(r"\s+", " ", s).strip()
    return SETTLEMENT_NAME_ALIASES.get(s, s)

EDDIE_WINTER_TAPES = [
    {
        "id": "holotape_eddie_0",
        "number": 0,
        "title": "Eddie Winter Holotape 0",
        "fid": 0x000EBE77,
        "loc_id": "badtfel_regional_office",
        "loc_name": "BADTFL Regional Office",
        "where": "Down in the basement holding cells, on top of a filing cabinet in the corner near the cell block.",
        "x": 10518.0,
        "y": 19758.8,
    },
    {
        "id": "holotape_eddie_1",
        "number": 1,
        "title": "Eddie Winter Holotape 1",
        "fid": 0x000EBE78,
        "loc_id": "diamond_city",
        "loc_name": "Nick Valentine (Long Time Coming) / Diamond City",
        "where": "Given to you directly by Nick Valentine when you reach high affinity (750+ / Admired) and he starts his personal quest 'Long Time Coming' (originally filed at Valentine Detective Agency).",
        "x": -13312.0,
        "y": -21504.0,
    },
    {
        "id": "holotape_eddie_2",
        "number": 2,
        "title": "Eddie Winter Holotape 2",
        "fid": 0x000EBE79,
        "loc_id": "malden_center",
        "loc_name": "Malden Center (Police Department)",
        "where": "On the 2nd floor of the police department section, on a desk right beside a computer terminal.",
        "x": 14824.6,
        "y": 58814.3,
    },
    {
        "id": "holotape_eddie_3",
        "number": 3,
        "title": "Eddie Winter Holotape 3",
        "fid": 0x000EBE7A,
        "loc_id": "quincy_ruins",
        "loc_name": "Quincy Police Station (Quincy Ruins)",
        "where": "Downstairs in the basement holding cells, inside a metal locker at the far end of the cell row.",
        "x": 29625.2,
        "y": -89561.8,
    },
    {
        "id": "holotape_eddie_4",
        "number": 4,
        "title": "Eddie Winter Holotape 4",
        "fid": 0x000EBE7B,
        "loc_id": "natick_police_department",
        "loc_name": "Natick Police Department",
        "where": "On the ground floor inside the damaged sunken section, inside a metal wall locker.",
        "x": -84458.1,
        "y": -48120.3,
    },
    {
        "id": "holotape_eddie_5",
        "number": 5,
        "title": "Eddie Winter Holotape 5",
        "fid": 0x000EBE7C,
        "loc_id": "nahant_sheriff_department",
        "loc_name": "Nahant Sheriff's Department",
        "where": "On the 2nd floor, sitting on top of a filing cabinet near the front room.",
        "x": 83133.6,
        "y": 28209.3,
    },
    {
        "id": "holotape_eddie_6",
        "number": 6,
        "title": "Eddie Winter Holotape 6",
        "fid": 0x000EBE7D,
        "loc_id": "east_boston_police_station",
        "loc_name": "East Boston Police Station",
        "where": "On the 2nd floor, on the desk in the southeast corner office room.",
        "x": 39165.0,
        "y": 9458.0,
    },
    {
        "id": "holotape_eddie_7",
        "number": 7,
        "title": "Eddie Winter Holotape 7",
        "fid": 0x000EBE7E,
        "loc_id": "south_boston_police_department",
        "loc_name": "South Boston Police Department",
        "where": "On the 2nd floor, resting on top of a desk in the corner.",
        "x": 26155.5,
        "y": -42843.3,
    },
    {
        "id": "holotape_eddie_8",
        "number": 8,
        "title": "Eddie Winter Holotape 8",
        "fid": 0x000EBE7F,
        "loc_id": "police_precinct_8",
        "loc_name": "Police Precinct 8",
        "where": "Inside the ground floor holding cells, in the jail cell on the far right.",
        "x": -7144.6,
        "y": -23396.2,
    },
    {
        "id": "holotape_eddie_9",
        "number": 9,
        "title": "Eddie Winter Holotape 9",
        "fid": 0x000D4D93,
        "loc_id": "coast_guard_pier",
        "loc_name": "Coast Guard Pier",
        "where": "On the 2nd floor, resting right on top of the Expert-locked safe.",
        "x": -33693.2,
        "y": -51814.7,
    },
]

EDDIE_WINTER_BUNKER = {
    "name": "Eddie Winter's Bunker (Andrew Station)",
    "loc_id": "andrew_station",
    "x": 21952.0,
    "y": -42976.0,
    "where": "Sub-level of Andrew Station subway tunnels, behind the hidden doorway keypad.",
    "reward_weapon": "Eddie's Peace (.44 Magnum Revolver, V.A.T.S. Enhanced: +25% hit chance, -25% AP cost)",
    "reward_perk": "Close to Metal (Nick Valentine Companion Perk: +50% faster terminal lockout recovery, +1 guess)",
}

COMPANION_PERKS = [
    {
        "id": "comp_preston",
        "companion": "Preston Garvey",
        "perk_name": "United We Stand",
        "effect": "+20% damage and +20 Damage Resistance when facing 3 or more enemies.",
        "likes": "Helping settlements, modifying weapons, kind & helpful dialogue, Minutemen.",
        "dislikes": "Stealing, murdering innocents, greedy cap demands, Brotherhood/Raiders.",
        "location": "Museum of Freedom (Concord) / Sanctuary Hills",
        "quest_note": None,
        "dlc": None,
        "achr_fids": [0x0001A4D7],
        "perk_fid": 0x00084298,
    },
    {
        "id": "comp_piper",
        "companion": "Piper Wright",
        "perk_name": "Gift of Gab",
        "effect": "Double XP (+100%) for passing Speech Checks and discovering new locations.",
        "likes": "Picking unowned locks, being honest, helping people, donating items.",
        "dislikes": "Stealing, Cannibalism, helping Brotherhood/Institute, cruel choices.",
        "location": "Publick Occurrences (Diamond City Gate)",
        "quest_note": None,
        "dlc": None,
        "achr_fids": [0x00002F1F],
        "perk_fid": 0x00178D54,
    },
    {
        "id": "comp_nick",
        "companion": "Nick Valentine",
        "perk_name": "Close to Metal",
        "effect": "+1 extra guess when hacking terminals and 50% faster lockout cooldown.",
        "likes": "Hacking terminals, helping synths/innocents, kindness to ghouls, solving mysteries.",
        "dislikes": "Stealing, killing innocents, Brotherhood extremism, mocking victims.",
        "location": "Vault 114 -> Valentine Detective Agency (Diamond City)",
        "quest_note": "Requires the quest 'Long Time Coming' (all 10 Eddie Winter tapes) at 750+ affinity.",
        "dlc": None,
        "achr_fids": [0x00002F25],
        "perk_fid": 0x001E67BD,
    },
    {
        "id": "comp_codsworth",
        "companion": "Codsworth",
        "perk_name": "Robot Sympathy",
        "effect": "+10 Damage Resistance against robot energy attacks.",
        "likes": "Modifying weapons and Power Armor, polite dialogue, helping settlements.",
        "dislikes": "Chems, stealing, picking owned locks, murder.",
        "location": "Sanctuary Hills",
        "quest_note": None,
        "dlc": None,
        "achr_fids": [0x0001CA7D],
        "perk_fid": 0x001EB99B,
    },
    {
        "id": "comp_cait",
        "companion": "Cait",
        "perk_name": "Trigger Rush",
        "effect": "Action Points (AP) regenerate 25% faster when below 25% HP.",
        "likes": "Lockpicking, drinking alcohol, fast-traveling naked, demanding more caps.",
        "dislikes": "Using chems (after her quest), giving items away for free, selfless Minutemen choices.",
        "location": "Combat Zone (Central Boston)",
        "quest_note": "Requires the quest 'Benign Intervention' (Vault 95) before 1000 affinity can be reached.",
        "dlc": None,
        "achr_fids": [0x00079305],
        "perk_fid": 0x001F4187,
    },
    {
        "id": "comp_maccready",
        "companion": "Robert MacCready",
        "perk_name": "Killshot",
        "effect": "+20% headshot accuracy in V.A.T.S.",
        "likes": "Picking owned (red) locks, stealing, haggling for more caps, mercenary attitude.",
        "dislikes": "Chems, murdering innocents, helping people for free, giving items away.",
        "location": "The Third Rail (Goodneighbor)",
        "quest_note": "Requires the quest 'Long Road Ahead' (Med-Tek Research) at 750+ affinity.",
        "dlc": None,
        "achr_fids": [0x0002A8A7],
        "perk_fid": 0x00178D50,
    },
    {
        "id": "comp_hancock",
        "companion": "John Hancock",
        "perk_name": "Isodoped",
        "effect": "Critical meter fills 20% faster when you have 250+ Rads.",
        "likes": "Taking chems, helping underdogs, sarcastic/rebellious dialogue, freedom.",
        "dislikes": "Stealing from the poor, murdering innocents, Brotherhood authoritarianism, nudity.",
        "location": "Goodneighbor (Old State House)",
        "quest_note": None,
        "dlc": None,
        "achr_fids": [0x00022615],
        "perk_fid": 0x00178D57,
    },
    {
        "id": "comp_danse",
        "companion": "Paladin Danse",
        "perk_name": "Know Your Enemy",
        "effect": "+20% damage against Feral Ghouls, Super Mutants, and Synths.",
        "likes": "Entering Power Armor, modifying weapons/armor, supporting the Brotherhood of Steel.",
        "dislikes": "Chems, stealing, murder, helping Synths/Ghouls/Railroad.",
        "location": "Cambridge Police Station / The Prydwen",
        "quest_note": "Requires completing the Brotherhood quest 'Blind Betrayal' before 1000 affinity can be reached.",
        "dlc": None,
        "achr_fids": [0x0005DE4D],
        "perk_fid": 0x0008428D,
    },
    {
        "id": "comp_curie",
        "companion": "Curie",
        "perk_name": "Combat Medic",
        "effect": "Automatically heals 100 HP once per day when your health drops below 10%.",
        "likes": "Peaceful solutions, helping the sick/needy, science & medicine, kindness.",
        "dislikes": "Chems, stealing, murder, selfishness and unnecessary violence.",
        "location": "Vault 81 (Secret Vault 81)",
        "quest_note": "Requires the quest 'Emergent Behavior' before 1000 affinity can be reached.",
        "dlc": None,
        "achr_fids": [0x00102249, 0x001647C6],
        "perk_fid": 0x001E67BC,
    },
    {
        "id": "comp_strong",
        "companion": "Strong",
        "perk_name": "Berserk",
        "effect": "+20% melee damage when your HP drops below 25%.",
        "likes": "Melee combat, Cannibalism, fighting, sharing loot/helping allies.",
        "dislikes": "Lockpicking, hacking terminals, entering Power Armor, Vertibirds.",
        "location": "Trinity Tower",
        "quest_note": None,
        "dlc": None,
        "achr_fids": [0x0003F2BB],
        "perk_fid": 0x00084290,
    },
    {
        "id": "comp_deacon",
        "companion": "Deacon",
        "perk_name": "Cloak & Dagger",
        "effect": "+20% Sneak Attack damage and Stealth Boys last 40% longer.",
        "likes": "Lockpicking, hacking terminals, helping synths & the Railroad, kind choices.",
        "dislikes": "Chems, Cannibalism, murdering innocents, Brotherhood/Institute.",
        "location": "Old North Church (Railroad HQ)",
        "quest_note": None,
        "dlc": None,
        "achr_fids": [0x00050976],
        "perk_fid": 0x0008530E,
    },
    {
        "id": "comp_x6_88",
        "companion": "X6-88",
        "perk_name": "Shield Harmonics",
        "effect": "+20 Energy Resistance permanently.",
        "likes": "Modifying weapons/Power Armor, entering Power Armor, supporting the Institute.",
        "dislikes": "Chems, exiting Power Armor, helping Railroad/Minutemen, giving away items.",
        "location": "The Institute (SRB)",
        "quest_note": None,
        "dlc": None,
        "achr_fids": [0x000E210A],
        "perk_fid": 0x000842A0,
    },
    {
        "id": "comp_longfellow",
        "companion": "Old Longfellow",
        "perk_name": "Hunter's Wisdom",
        "effect": "All animals and sea creatures have their Damage Resistance and Energy Resistance reduced by 25% against your attacks.",
        "likes": "Drinking alcohol, hunting/killing creatures, helping Far Harbor, practical dialogue.",
        "dislikes": "Chems, stealing, murder, helping Children of Atom.",
        "location": "The Last Plank (Far Harbor)",
        "quest_note": "Far Harbor DLC – Auto-tracked from save file (complete 'Walk in the Park' to unlock affinity).",
        "dlc": "Far Harbor",
        "dlc_esm": "DLCCoast.esm",
        "achr_fids": [],
        "dlc_achr_low24": [0x005C9A, 0x014602],
        "perk_fid": None,
        "dlc_perk_low24": 0x018621,
    },
    {
        "id": "comp_gage",
        "companion": "Porter Gage",
        "perk_name": "Lessons in Blood",
        "effect": "+5% XP per kill and +10 Damage Resistance permanently.",
        "likes": "Lockpicking, modifying weapons, stealing, demanding more caps, raider decisions.",
        "dislikes": "Chems & alcohol (dislikes addiction!), selfless/altruistic choices.",
        "location": "Fizztop Grille (Nuka-World)",
        "quest_note": "Nuka-World DLC – Auto-tracked from save file.",
        "dlc": "Nuka-World",
        "dlc_esm": "DLCNukaWorld.esm",
        "achr_fids": [],
        "dlc_achr_low24": [0x00A5B1],
        "perk_fid": None,
        "dlc_perk_low24": 0x0479EF,
    },
]


def _build_cell_name_index() -> dict[str, str]:
    """Build normalized name/alias -> canonical INTERIOR_MARKERS_BY_CELL EditorID lookup."""
    idx: dict[str, str] = {}
    for cid in INTERIOR_MARKERS_BY_CELL:
        clean = "".join(ch for ch in cid.lower() if ch.isalnum())
        if clean:
            idx.setdefault(clean, cid)
    for loc in COLLECTIBLES_LOCATIONS:
        canon = None
        for alias in loc.get("aliases", []):
            if alias.lower() in INTERIOR_CELL_LOOKUP:
                canon = INTERIOR_CELL_LOOKUP[alias.lower()]
                break
        if canon:
            for key in [loc.get("name", ""), *loc.get("aliases", [])]:
                clean_k = "".join(ch for ch in key.lower() if ch.isalnum())
                if clean_k:
                    idx.setdefault(clean_k, canon)
    for grp in OVERDUE_BOOK_GROUPS:
        cid = grp.get("cell_id", "")
        if cid in INTERIOR_MARKERS_BY_CELL:
            clean_k = "".join(ch for ch in (grp.get("name") or "").lower() if ch.isalnum())
            if clean_k:
                idx.setdefault(clean_k, cid)
    # Explicit in-game FULL cell display names whose EditorID differs
    idx.setdefault("apartmentbuilding", "FensParkviewApartments01")
    return idx


_COMPANION_CELL_INDEX = _build_cell_name_index()


def resolve_companion_cell(curr_cell: str, curr_worldspace: str = "") -> tuple[str, str]:
    """
    Resolve a Bethesda Channel 3 Map.CurrCell / Map.CurrWorldspace string to a canonical
    automap cell_id (matching ``INTERIOR_MARKERS_BY_CELL``) and human-readable location name.
    Used so PlayStation 5 / console players automatically switch interior dungeon maps!
    """
    c_str = (curr_cell or "").strip()
    w_str = (curr_worldspace or "").strip()
    if not c_str:
        return ("Commonwealth", w_str or "Commonwealth Exterior")

    # 1. Exact EditorID match
    if c_str.lower() in INTERIOR_CELL_LOOKUP:
        return (INTERIOR_CELL_LOOKUP[c_str.lower()], c_str)

    # 2. Match against COLLECTIBLES_LOCATIONS aliases
    matched = match_location(c_str, "")
    if matched:
        for alias in matched.get("aliases", []):
            if alias.lower() in INTERIOR_CELL_LOOKUP:
                return (INTERIOR_CELL_LOOKUP[alias.lower()], matched["name"])

    # 3. Alphanumeric normalized match (e.g. "Federal Ration Stockpile" -> "FederalRationStockpile01")
    norm_c = "".join(ch for ch in c_str.lower() if ch.isalnum())
    if norm_c in _COMPANION_CELL_INDEX:
        return (_COMPANION_CELL_INDEX[norm_c], c_str)
    for k, cid in _COMPANION_CELL_INDEX.items():
        if norm_c and (cid.lower().startswith(norm_c) or norm_c in k):
            return (cid, c_str)

    # 4. Safe fallback identifier based on interior display name
    safe = "".join(ch for ch in c_str if ch.isalnum() or ch in ("_", "-")).strip() or "Interior"
    return (safe, c_str)


companion_client.set_cell_resolver(resolve_companion_cell)


def get_lan_ip() -> str:
    """Detect this PC's LAN IPv4 address so phones/tablets on the same Wi-Fi can connect."""
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        try:
            ip = socket.gethostbyname(socket.gethostname())
            if ip and not ip.startswith("127."):
                return ip
        except Exception:
            pass
        return "127.0.0.1"


def compass_direction(dx: float, dy: float) -> str:
    """Return English 8-point compass direction from (dx, dy)."""
    angle = (math.degrees(math.atan2(dx, dy)) + 360.0) % 360.0
    dirs = ["N", "NE", "E", "SE", "S", "SW", "W", "NW"]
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
                    px, py, pz = struct.unpack_from("<fff", gpl, 18)
                    player_x = round(px, 1)
                    player_y = round(py, 1)
                    player_z = round(pz, 1)
                    is_exterior = (ws2 == b"\x40\x00\x3c")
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
            "player_z": player_z,
            "cell_coords": {"x": player_x, "y": player_y, "z": player_z} if player_x is not None else None,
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


def _read_player_inv_count(player_pl: bytes, base_fid_low: int) -> int:
    """Read total carried item count for a base-game Misc/Book FormID from Player (0x14) ChangeForm payload."""
    if not player_pl:
        return 0
    ref3 = bytes([0x40 | ((base_fid_low >> 16) & 0x3F), (base_fid_low >> 8) & 0xFF, base_fid_low & 0xFF])
    start = 0
    n_pl = len(player_pl)
    while True:
        idx = player_pl.find(ref3, start)
        if idx < 0 or idx + 7 > n_pl:
            return 0
        nstacks = struct.unpack_from("<I", player_pl, idx + 3)[0]
        if 1 <= nstacks <= 32:
            p = idx + 7
            tot = 0
            parsed_any = False
            for _ in range(nstacks):
                if p >= n_pl:
                    break
                extra = player_pl[p]
                p += 1
                if extra == 0:
                    if p + 6 > n_pl:
                        break
                    qty = struct.unpack_from("<I", player_pl, p)[0]
                    if not (1 <= qty <= 5000):
                        break
                    tot += qty
                    p += 6
                    parsed_any = True
                elif extra == 8:
                    if p + 19 > n_pl:
                        break
                    p += 13
                    qty = struct.unpack_from("<I", player_pl, p)[0]
                    if not (1 <= qty <= 5000):
                        break
                    tot += qty
                    p += 6
                    parsed_any = True
                else:
                    break
            if parsed_any and tot > 0:
                return tot
        start = idx + 1


def scan_save_binary_state(fos_path: Path) -> tuple[set[str], set[int], set[int], dict[int, dict], set[int], dict[str, dict], dict]:
    """
    Reads the binary ChangeForms and Player Inventory inside a Fallout 4 .fos save file.
    Returns:
      - detected_items: set of collectible item_ids that have been picked up/read
      - unlocked_refrs: set of lock/terminal REFR FormIDs that have been unlocked/opened
      - claimed_pa_refrs: set of Power Armor REFR FormIDs that have been claimed/moved
      - settlements_live: dict of Workshop REFR FormID -> live Settlement stats
      - active_quests: set of active quest FormIDs
      - companions_live: dict of companion_id -> affinity/perk status
      - overdue_live: dict with held_books, held_tokens, terminal_token_count, total_returned
    """
    detected_items: set[str] = set()
    unlocked_refrs: set[int] = set()
    claimed_pa_refrs: set[int] = set()
    settlements_live: dict[int, dict] = {}
    active_quests: set[int] = set()
    companions_live: dict[str, dict] = {}
    overdue_live: dict = {
        "held_books": 0,
        "held_tokens": None,
        "terminal_token_count": None,
        "total_returned": None,
        "quest_states": {},
    }
    quest_states_live: dict[tuple[str, int], str] = {}
    try:
        data = fos_path.read_bytes()
        if len(data) < 256 or not data.startswith(b"FO4_SAVEGAME"):
            return detected_items, unlocked_refrs, claimed_pa_refrs, settlements_live, active_quests, companions_live, overdue_live

        hsize = struct.unpack_from("<I", data, 12)[0]
        wh_pos = 16 + hsize - 8
        w, h = struct.unpack_from("<II", data, wh_pos)
        off = wh_pos + 8 + (w * h * 4) + 1

        gv_len = struct.unpack_from("<H", data, off)[0]
        off += 2 + gv_len
        p_size = struct.unpack_from("<I", data, off)[0]
        p_off = off + 4
        plugins: list[str] = []
        light_plugins: list[str] = []
        n_data = len(data)
        if p_size > 0 and p_off < n_data:
            p_cnt = data[p_off]
            pp = p_off + 1
            p_end = min(n_data, p_off + p_size)
            for _ in range(p_cnt):
                if pp + 2 > p_end:
                    break
                slen = struct.unpack_from("<H", data, pp)[0]
                pp += 2
                if pp + slen > p_end:
                    break
                plugins.append(data[pp : pp + slen].decode("utf-8", errors="replace"))
                pp += slen
            if pp + 2 <= p_end:
                lp_cnt = struct.unpack_from("<H", data, pp)[0]
                pp += 2
                for _ in range(lp_cnt):
                    if pp + 2 > p_end:
                        break
                    slen = struct.unpack_from("<H", data, pp)[0]
                    pp += 2
                    if pp + slen > p_end:
                        break
                    light_plugins.append(data[pp : pp + slen].decode("utf-8", errors="replace"))
                    pp += slen
        off += 4 + p_size

        flt = struct.unpack_from("<25I", data, off)
        fid_off = flt[0]
        fids: tuple[int, ...] = ()
        fid_cnt = 0
        if fid_off + 4 <= n_data:
            fid_cnt = struct.unpack_from("<I", data, fid_off)[0]
            if fid_off + 4 + fid_cnt * 4 <= n_data:
                fids = struct.unpack_from(f"<{fid_cnt}I", data, fid_off + 4)
            else:
                fid_cnt = 0

        # GlobalDataTable1: read gtype == 3 (GlobalVariables) for Book Return Terminal counters & Nuka-World park flags
        nuka_idx = plugins.index("DLCNukaWorld.esm") if "DLCNukaWorld.esm" in plugins else -1
        nuka_park_fids = {
            0x03E41C: "safari",
            0x03E41B: "bottling",
            0x03E41A: "kiddie",
            0x03E419: "dryrock",
            0x03E418: "galactic",
        }
        nuka_parks_live: dict[str, int] = {}
        gd_pos, gd_cnt = flt[2], flt[6]
        for _ in range(gd_cnt):
            if gd_pos + 8 > n_data:
                break
            gtype, glen = struct.unpack_from("<II", data, gd_pos)
            gd_pos += 8
            if gtype == 3 and gd_pos + glen <= n_data and glen >= 1:
                vb0 = data[gd_pos]
                if (vb0 & 3) == 0:
                    vcnt, gp = vb0 >> 2, gd_pos + 1
                elif (vb0 & 3) == 1 and glen >= 2:
                    vcnt, gp = struct.unpack_from("<H", data, gd_pos)[0] >> 2, gd_pos + 2
                elif glen >= 3:
                    vcnt, gp = (vb0 | (data[gd_pos + 1] << 8) | (data[gd_pos + 2] << 16)) >> 2, gd_pos + 3
                else:
                    vcnt, gp = 0, gd_pos + glen
                gd_end = gd_pos + glen
                for _ in range(vcnt):
                    if gp + 7 > gd_end:
                        break
                    b3 = data[gp : gp + 3]
                    if b3 == b"\x50\xe9\x92":
                        overdue_live["terminal_token_count"] = int(round(struct.unpack_from("<f", data, gp + 3)[0]))
                    elif b3 == b"\x4f\xe2\x58":
                        overdue_live["total_returned"] = int(round(struct.unpack_from("<f", data, gp + 3)[0]))
                    elif b3 == b"\x40\x00\x39":
                        overdue_live["game_days_passed"] = float(struct.unpack_from("<f", data, gp + 3)[0])
                    if nuka_idx >= 0 and (data[gp] >> 6) == 0:
                        rval = ((data[gp] & 0x3F) << 16) | (data[gp + 1] << 8) | data[gp + 2]
                        if 1 <= rval <= fid_cnt:
                            full_fid = fids[rval - 1]
                            if (full_fid >> 24) == nuka_idx:
                                pk = nuka_park_fids.get(full_fid & 0xFFFFFF)
                                if pk:
                                    nuka_parks_live[pk] = int(round(struct.unpack_from("<f", data, gp + 3)[0]))
                    gp += 7
            gd_pos += glen
        overdue_live["nuka_parks"] = nuka_parks_live

        cf_off, cf_count = flt[4], flt[9]

        pos = cf_off
        cf_map: dict[int, tuple[int, int, bytes]] = {}
        dlc_plugins = {
            "DLCCoast.esm",
            "DLCNukaWorld.esm",
            "DLCRobot.esm",
            "DLCworkshop03.esm",
            "ccBGSFO4115-X02.esl",
            "ccOTMFO4001-Remnants.esl",
            "ccBGSFO4044-HellfirePowerArmor.esl",
            "ccBGSFO4046-TesCan.esl",
            "ccBGSFO4116-HeavyFlamer.esl",
            "ccSBJFO4003-Grenade.esl",
            "ccFSVFO4007-Halloween.esl",
        }
        dlc_cf_map: dict[tuple[str, int], tuple[int, int, bytes]] = {}
        picked_dynamic_blobs: list[bytes] = []
        pending_dyn: list[tuple[int, bytes]] = []
        built_facilities_raw: list[tuple[float, float, dict]] = []
        cell_detach_hrs: dict[int, int] = {}
        lctn_states: dict[int, tuple[bool, bool]] = {}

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
                len2 = data[pos + 1]
                pos += 2
            elif len_type == 1:
                len1, len2 = struct.unpack_from("<HH", data, pos)
                pos += 4
            else:
                len1, len2 = struct.unpack_from("<II", data, pos)
                pos += 8
            payload = data[pos : pos + len1]
            pos += len1
            # Many settlement Workshop and Actor ChangeForms are zlib-compressed when len2 > 0
            if len2 > 0 and payload:
                try:
                    payload = zlib.decompress(payload)
                except Exception:
                    pass
            rt = b0 >> 6
            if rt == 1:
                fid_low = ref_val & 0x3FFFFF
                cf_map[fid_low] = (rec_type, cf_flags, payload)
                if rec_type == 8 and (cf_flags & 0x2) != 0 and len(payload) >= 1:
                    qb0 = payload[0]
                    if (qb0 & 0x02) != 0:
                        quest_states_live[("Fallout4.esm", fid_low)] = "failed" if (qb0 & 0x40) != 0 else "completed"
                    elif (qb0 & 0x21) == 0x21 and (cf_flags & 0x20000000) != 0:
                        quest_states_live[("Fallout4.esm", fid_low)] = "active"
                        active_quests.add(fid_low)
                    elif (qb0 & 0x11) == 0x11 and (qb0 & 0x20) == 0:
                        quest_states_live[("Fallout4.esm", fid_low)] = "completed"
                # Container/Workshop/Vendor chest (rec_type==0) or Actor inventory (rec_type==1: Player, Companions, Mannequins)
                if len(payload) > 32 and (
                    (rec_type == 0 and (cf_flags & 0x08000000) != 0)
                    or (rec_type == 1 and (cf_flags & 0x08000020) != 0)
                ):
                    picked_dynamic_blobs.append(payload)
                # CELL (rec_type==6) DetachTime in in-game hours (bit 0x80000000 = CHANGE_CELL_DETACHTIME)
                if rec_type == 6 and fid_low in TRACKED_RESPAWN_CELL_FIDS and (cf_flags & 0x80000000) != 0 and len(payload) >= 4:
                    cell_detach_hrs[fid_low] = struct.unpack_from("<I", payload, 0)[0]
                # LCTN (rec_type==37) Cleared / EverCleared state
                if rec_type == 37 and fid_low in TRACKED_RESPAWN_LCTN_FIDS and len(payload) >= 1:
                    b_clr = (payload[0] == 1)
                    b_ever = (len(payload) >= 2 and payload[1] == 1)
                    lctn_states[fid_low] = (b_clr, b_ever)
            elif rt == 0:
                fid_idx = ref_val & 0x3FFFFF
                if fid_idx < fid_cnt:
                    full_fid = fids[fid_idx]
                    midx = full_fid >> 24
                    esm_name = None
                    dlc_fid = None
                    if midx == 0xFE:
                        lidx = (full_fid >> 12) & 0xFFF
                        if lidx < len(light_plugins) and light_plugins[lidx] in dlc_plugins:
                            esm_name = light_plugins[lidx]
                            dlc_fid = full_fid & 0xFFF
                    elif midx < len(plugins) and plugins[midx] in dlc_plugins:
                        esm_name = plugins[midx]
                        dlc_fid = full_fid & 0xFFFFFF
                    if esm_name is not None and dlc_fid is not None:
                        dlc_cf_map[(esm_name, dlc_fid)] = (rec_type, cf_flags, payload)
                        if rec_type == 8 and (cf_flags & 0x2) != 0 and len(payload) >= 1:
                            qb0 = payload[0]
                            if (qb0 & 0x02) != 0:
                                quest_states_live[(esm_name, dlc_fid)] = "failed" if (qb0 & 0x40) != 0 else "completed"
                            elif (qb0 & 0x21) == 0x21 and (cf_flags & 0x20000000) != 0:
                                quest_states_live[(esm_name, dlc_fid)] = "active"
                            elif (qb0 & 0x11) == 0x11 and (qb0 & 0x20) == 0 and not (esm_name == "DLCCoast.esm" and dlc_fid == 0x4F2C):
                                quest_states_live[(esm_name, dlc_fid)] = "completed"
                if len(payload) > 32 and (
                    (rec_type == 0 and (cf_flags & 0x08000000) != 0)
                    or (rec_type == 1 and (cf_flags & 0x08000020) != 0)
                ):
                    picked_dynamic_blobs.append(payload)
            elif rt == 2 and rec_type == 0:
                marker = b"\x1c" + bytes([b0, b1, b2])
                m_idx = payload.find(marker)
                if m_idx != -1 and m_idx + 7 <= len(payload):
                    owner_b0 = payload[m_idx + 4]
                    owner_fid = ((owner_b0 & 0x3F) << 16) | (payload[m_idx + 5] << 8) | payload[m_idx + 6]
                    pending_dyn.append((owner_fid, payload))
                # Crafted settlement Workstations, Stores & Utility objects placed in Commonwealth, Nuka-World, or Far Harbor exterior:
                if len(payload) >= 31:
                    is_ext_ws = (payload[0:3] == b"\x40\x00\x3c")
                    if not is_ext_ws and (payload[0] >> 6) == 0:
                        ws_rval = ((payload[0] & 0x3F) << 16) | (payload[1] << 8) | payload[2]
                        if 1 <= ws_rval <= fid_cnt:
                            ws_full = fids[ws_rval - 1]
                            ws_midx = ws_full >> 24
                            if ws_midx < len(plugins):
                                ws_esm = plugins[ws_midx]
                                ws_low = ws_full & 0xFFFFFF
                                if (ws_esm == "DLCNukaWorld.esm" and ws_low == 0x00290F) or (ws_esm == "DLCCoast.esm" and ws_low == 0x000B0F):
                                    is_ext_ws = True
                    if is_ext_ws:
                        fx, fy = struct.unpack_from("<ff", payload, 3)
                        rb0, rb1, rb2 = payload[28], payload[29], payload[30]
                        rrt = rb0 >> 6
                        rval = ((rb0 & 0x3F) << 16) | (rb1 << 8) | rb2
                        f_esm = None
                        f_low24 = None
                        if rrt == 1:
                            f_esm = "Fallout4.esm"
                            f_low24 = rval
                        elif rrt == 0 and 1 <= rval <= fid_cnt:
                            ffull = fids[rval - 1]
                            midx = ffull >> 24
                            if midx < len(plugins):
                                f_esm = plugins[midx]
                                f_low24 = ffull & 0xFFFFFF
                        if f_esm is not None:
                            fdef = WORKSHOP_FACILITY_BY_BASE_FID.get((f_esm, f_low24))
                            if fdef:
                                built_facilities_raw.append((fx, fy, fdef))
            elif rt == 2 and rec_type == 1 and (cf_flags & 0x08000020) != 0 and len(payload) > 32:
                # Workshop-built Armor Mannequins (ACHR with rt==2)
                picked_dynamic_blobs.append(payload)

        for owner_fid, payload in pending_dyn:
            if owner_fid == 0x14 or (owner_fid in cf_map and cf_map[owner_fid][0] == 0):
                picked_dynamic_blobs.append(payload)

        player_pl = cf_map.get(0x14, (0, 0, b""))[2]
        dlc_fid_to_ref_be: dict[tuple[str, int], bytes] = {}
        for f_idx, full_fid in enumerate(fids):
            midx = full_fid >> 24
            if midx < len(plugins) and plugins[midx] in dlc_plugins:
                dlc_fid_to_ref_be[(plugins[midx], full_fid & 0xFFFFFF)] = bytes(
                    [(f_idx >> 16) & 0x3F, (f_idx >> 8) & 0xFF, f_idx & 0xFF]
                )

        # 1. Check collectibles
        for item_id, fids in ITEM_FORMIDS.items():
            esm_name = fids.get("esm")
            book_fid = fids.get("book_fid")
            refr_fid = fids.get("refr_fid")
            misc_fid = fids.get("misc_fid")
            custom_name = fids.get("custom_name")

            if esm_name:
                if book_fid and (esm_name, book_fid) in dlc_cf_map:
                    if (dlc_cf_map[(esm_name, book_fid)][1] & 0x40) != 0:
                        detected_items.add(item_id)
                        continue
                if refr_fid and (esm_name, refr_fid) in dlc_cf_map:
                    r_fl = dlc_cf_map[(esm_name, refr_fid)][1]
                    if (r_fl & 0x400) != 0 or (r_fl & 0x08000020) == 0x08000020:
                        detected_items.add(item_id)
                        continue
                if book_fid:
                    d_be = dlc_fid_to_ref_be.get((esm_name, book_fid))
                    if d_be and ((player_pl and d_be in player_pl) or any(d_be in blob for blob in picked_dynamic_blobs)):
                        detected_items.add(item_id)
                        continue
                if custom_name:
                    names_to_check = custom_name if isinstance(custom_name, (tuple, list)) else (custom_name,)
                    if any(cn in blob for cn in names_to_check for blob in picked_dynamic_blobs):
                        detected_items.add(item_id)
                        continue
                continue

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

            if misc_fid:
                ref_val = 0x400000 | misc_fid
                ref_be = bytes([(ref_val >> 16) & 0xFF, (ref_val >> 8) & 0xFF, ref_val & 0xFF])
                ref_direct = bytes([(misc_fid >> 16) & 0xFF, (misc_fid >> 8) & 0xFF, misc_fid & 0xFF])
                if player_pl and (ref_be in player_pl or ref_direct in player_pl):
                    detected_items.add(item_id)
                    continue

            if custom_name:
                names_to_check = custom_name if isinstance(custom_name, (tuple, list)) else (custom_name,)
                if any(cn in blob for cn in names_to_check for blob in picked_dynamic_blobs):
                    detected_items.add(item_id)
                    continue

        # 2. Check locks and terminals across all locations AND all interior cell markers
        checked_lock_fids: set[int] = set()
        for loc_meta in LOCATIONS_META.values():
            for lk in loc_meta.get("locks", []):
                rfid = lk.get("refr_fid")
                if rfid:
                    checked_lock_fids.add(rfid)
        for _cell_items in INTERIOR_MARKERS_BY_CELL.values():
            for _it in _cell_items:
                if _it.get("kind") == "lock" and _it.get("refr_fid"):
                    checked_lock_fids.add(_it["refr_fid"])
        for _elk in EXTERIOR_LOCKS:
            if _elk.get("refr_fid"):
                checked_lock_fids.add(_elk["refr_fid"])
        cf_by_low24 = {k & 0xFFFFFF: v for k, v in cf_map.items() if (k >> 24) != 0}
        for rfid in checked_lock_fids:
            cf_entry = cf_map.get(rfid)
            if cf_entry is None and rfid >= 0x01000000:
                cf_entry = cf_by_low24.get(rfid & 0xFFFFFF)
            if cf_entry is not None:
                flg, r_pl = cf_entry[1], cf_entry[2]
                # 0x10000000 (CHANGE_REFR_ANIMATION) is set automatically on cell load when
                # doors/terminals initialize their "Close" / BShkbAnimationGraph state — NOT
                # when picked/hacked. Require CHANGE_REFR_EXTRA_LOCK (0x00001000), OR if the
                # object was scrapped/deleted in a settlement (0x400 or CHANGE_FORM_FLAGS 0x01
                # with Deleted bit 0x20 in byte 0).
                if (flg & 0x00001400) != 0 or ((flg & 0x1) != 0 and len(r_pl) >= 4 and (r_pl[0] & 0x20) != 0):
                    unlocked_refrs.add(rfid)

        # 3. Check Power Armor spawn frames
        for pa in PA_AND_SETTLEMENTS.get("power_armors", []):
            rfid = pa.get("refr_fid")
            if rfid and rfid in cf_map:
                flg = cf_map[rfid][1]
                # 0x502 = moved / inventory / ownership changed on Power Armor frame
                if (flg & 0x502) != 0:
                    claimed_pa_refrs.add(rfid)

        # 4. Check Settlement Workshops live status & ActorValues (Commonwealth + Far Harbor + Nuka-World)
        for _flk in FARHARBOR_EXTRAS.get("locks", []) + NUKAWORLD_EXTRAS.get("locks", []):
            _cf = cf_by_low24.get(_flk.get("low24"))
            if _cf is not None:
                _flg, _rpl = _cf[1], _cf[2]
                if (_flg & 0x00001400) != 0 or ((_flg & 0x1) != 0 and len(_rpl) >= 4 and (_rpl[0] & 0x20) != 0):
                    unlocked_refrs.add(_flk["refr_fid"])
        for _fpa in FARHARBOR_EXTRAS.get("power_armors", []) + NUKAWORLD_EXTRAS.get("power_armors", []):
            _cf = cf_by_low24.get(_fpa.get("low24"))
            if _cf is not None and (_cf[1] & 0x502) != 0:
                claimed_pa_refrs.add(_fpa["refr_fid"])
        for _nw_sc in NUKAWORLD_EXTRAS.get("star_cores", []):
            _l24 = _nw_sc.get("low24")
            _cf = dlc_cf_map.get(("DLCNukaWorld.esm", _l24)) if _l24 else None
            if _cf is not None:
                _flg, _rpl = _cf[1], _cf[2]
                if (_flg & 0x00800400) != 0 or (_flg & 0x08000020) == 0x08000020 or ((_flg & 0x10000001) == 0x00000001 and b"\x40\x00\x10\x00" in _rpl):
                    unlocked_refrs.add(_l24)
                    if _nw_sc.get("item_id"):
                        detected_items.add(_nw_sc["item_id"])
        for _nw_cp in NUKAWORLD_EXTRAS.get("hidden_cappys", []):
            _l24 = _nw_cp.get("low24")
            _cf = dlc_cf_map.get(("DLCNukaWorld.esm", _l24)) if _l24 else None
            if _cf is not None:
                _flg, _rpl = _cf[1], _cf[2]
                if (_flg & 0x400) != 0 or ((_flg & 0x1) != 0 and len(_rpl) >= 4 and (_rpl[0] & 0x20) != 0):
                    unlocked_refrs.add(_l24)
                    if _nw_cp.get("item_id"):
                        detected_items.add(_nw_cp["item_id"])
        for _nw_rc in NUKAWORLD_EXTRAS.get("recipes", []):
            _l24 = _nw_rc.get("low24")
            _ml24 = _nw_rc.get("misc_low24")
            _cf = dlc_cf_map.get(("DLCNukaWorld.esm", _l24)) if _l24 else None
            _taken = False
            if _cf is not None:
                _flg, _rpl = _cf[1], _cf[2]
                if (_flg & 0x00800400) != 0 or (_flg & 0x08000020) == 0x08000020 or ((_flg & 0x1) != 0 and len(_rpl) >= 4 and (_rpl[0] & 0x20) != 0) or b"\x00\x00\xff\xff" in _rpl:
                    _taken = True
            if not _taken and _ml24:
                _mcf = dlc_cf_map.get(("DLCNukaWorld.esm", _ml24))
                if _mcf is not None and (_mcf[1] & 0x1) != 0 and b"\x40\x00\x40\x00" in _mcf[2]:
                    _taken = True
            if not _taken and _ml24:
                _mbe = dlc_fid_to_ref_be.get(("DLCNukaWorld.esm", _ml24))
                if _mbe and ((player_pl and _mbe in player_pl) or any(_mbe in blob for blob in picked_dynamic_blobs)):
                    _taken = True
            if _taken and _l24:
                unlocked_refrs.add(_l24)
        for ws in PA_AND_SETTLEMENTS.get("settlements", []) + DLC_SETTLEMENTS:
            rfid = ws.get("refr_fid")
            cf_entry = cf_map.get(rfid) if rfid else None
            if cf_entry is None and ws.get("low24"):
                cf_entry = cf_by_low24.get(ws["low24"])
            if cf_entry is None:
                continue
            flg, pl = cf_entry[1], cf_entry[2]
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
                    warnings.append(f"Bed shortage ({beds}/{pop})")
                if food < pop:
                    warnings.append(f"Food shortage ({food:.0f}/{pop})")
                if water < pop:
                    warnings.append(f"Water shortage ({water:.0f}/{pop})")
                if safety < (pop + food + water) * 0.5 or safety == 0:
                    warnings.append(f"Low defense ({safety:.0f} vs {pop} pop)")
                if unassigned > 0:
                    warnings.append(f"{unassigned} unassigned")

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
                "built_facilities": [],
            }

        # Map player-built Workstations, Stores & Utilities to their nearest settlement (<= 12,000 units)
        all_ws_list = PA_AND_SETTLEMENTS.get("settlements", []) + DLC_SETTLEMENTS
        for fx, fy, fdef in built_facilities_raw:
            best_ws = None
            best_d = 12000.0
            for ws in all_ws_list:
                d = math.hypot(fx - ws["x"], fy - ws["y"])
                if d < best_d:
                    best_d = d
                    best_ws = ws
            if best_ws and best_ws["refr_fid"] in settlements_live:
                settlements_live[best_ws["refr_fid"]]["built_facilities"].append(
                    {
                        **fdef,
                        "source": "built",
                        "x": round(fx, 1),
                        "y": round(fy, 1),
                    }
                )

        # 5. Check Companion Affinity (CA_Affinity 0x000A1B80) & Perk unlocks in player_pl (Base + DLC)
        plugin_idx_map = {name: i for i, name in enumerate(plugins)}
        fid_to_idx = {fid: i for i, fid in enumerate(fids)} if fids else {}
        for comp in COMPANION_PERKS:
            cid = comp["id"]
            unlocked = False
            pfid = comp.get("perk_fid")
            if pfid and player_pl:
                b3 = bytes([0x40 | ((pfid >> 16) & 0x3F), (pfid >> 8) & 0xFF, pfid & 0xFF])
                if b3 in player_pl:
                    unlocked = True
            dlc_esm = comp.get("dlc_esm")
            dlc_p_low = comp.get("dlc_perk_low24")
            if not unlocked and dlc_esm and dlc_p_low and player_pl and dlc_esm in plugin_idx_map:
                full_dp = (plugin_idx_map[dlc_esm] << 24) | dlc_p_low
                if full_dp in fid_to_idx:
                    didx = fid_to_idx[full_dp]
                    db3 = bytes([(didx >> 16) & 0x3F, (didx >> 8) & 0xFF, didx & 0xFF])
                    if db3 in player_pl:
                        unlocked = True
            aff = None
            comp_pos = None
            for afid in comp.get("achr_fids", []):
                if afid in cf_map:
                    c_flg = cf_map[afid][1]
                    c_pl = cf_map[afid][2]
                    val = _read_av_float(c_pl, 0x000A1B80, None)
                    if val is not None:
                        aff = val if aff is None else max(aff, val)
                    if (c_flg & 0x02) != 0 and len(c_pl) >= 15:
                        cb0, cb1, cb2 = c_pl[0], c_pl[1], c_pl[2]
                        if (cb0 >> 6) == 1:
                            cfid = ((cb0 & 0x3F) << 16) | (cb1 << 8) | cb2
                            cx, cy, cz = struct.unpack_from("<fff", c_pl, 3)
                            comp_pos = {"cell_fid": cfid, "x": round(cx, 1), "y": round(cy, 1), "z": round(cz, 1)}
            if dlc_esm:
                for alow in comp.get("dlc_achr_low24", []):
                    ent = dlc_cf_map.get((dlc_esm, alow))
                    if ent is not None:
                        c_flg, c_pl = ent[1], ent[2]
                        val = _read_av_float(c_pl, 0x000A1B80, None)
                        if val is not None:
                            aff = val if aff is None else max(aff, val)
                        if (c_flg & 0x02) != 0 and len(c_pl) >= 15:
                            cb0, cb1, cb2 = c_pl[0], c_pl[1], c_pl[2]
                            if (cb0 >> 6) == 1:
                                cfid = ((cb0 & 0x3F) << 16) | (cb1 << 8) | cb2
                                cx, cy, cz = struct.unpack_from("<fff", c_pl, 3)
                                comp_pos = {"cell_fid": cfid, "x": round(cx, 1), "y": round(cy, 1), "z": round(cz, 1)}
            if aff is None:
                aff = 1000.0 if unlocked else 0.0
            companions_live[cid] = {
                "affinity": max(0.0, min(1000.0, aff)),
                "unlocked": unlocked,
                "pos": comp_pos,
            }

        # 6. Check Overdue Books (placed Base/DLC books + held books/tokens)
        for grp in OVERDUE_BOOK_GROUPS:
            esm = grp["esm"]
            for bk in grp["books"]:
                rfid = bk["refr_fid"]
                ent = cf_map.get(rfid) if esm == "Fallout4.esm" else dlc_cf_map.get((esm, rfid))
                if not ent:
                    continue
                _, r_flags, r_pl = ent
                if (r_flags & 0x400) != 0 or ((r_flags & 0x1) != 0 and len(r_pl) in (6, 7) and (r_pl[0] & 0x20) != 0):
                    detected_items.add(bk["id"])

        if player_pl:
            overdue_live["held_books"] = _read_player_inv_count(player_pl, 0x0FE257)
            overdue_live["held_tokens"] = _read_player_inv_count(player_pl, 0x10DEE5)
            # 7. Detect live player Perk ranks & Base S.P.E.C.I.A.L. from player_pl ChangeForm bytes
            player_perks_live: dict[str, int] = {}
            for pk in PERK_GUIDE_DATA:
                highest_rank = 0
                for fid_list in (pk.get("rank_fids", []), pk.get("alt_rank_fids", [])):
                    for idx, pfid in enumerate(fid_list, start=1):
                        b3 = bytes([0x40 | ((pfid >> 16) & 0x3F), (pfid >> 8) & 0xFF, pfid & 0xFF])
                        if b3 in player_pl:
                            highest_rank = max(highest_rank, idx)
                if highest_rank > 0:
                    player_perks_live[pk["id"]] = highest_rank
            overdue_live["player_perks"] = player_perks_live

            player_special_live: dict[str, int] = {}
            for sp_key, av_fid in (
                ("STR", 0x000002C2),
                ("PER", 0x000002C3),
                ("END", 0x000002C4),
                ("CHA", 0x000002C5),
                ("INT", 0x000002C6),
                ("AGI", 0x000002C7),
                ("LCK", 0x000002C8),
            ):
                sp_val = _read_av_float(player_pl, av_fid, 1.0)
                player_special_live[sp_key] = max(1, int(round(sp_val)))
            overdue_live["player_special"] = player_special_live

        # 8. Detect looted Caps Stashes (both exterior Commonwealth & interior cells)
        # CapsStash Papyrus script calls Disable() on loot -> sets CHANGE_FORM_FLAGS (0x01) or 0x400.
        all_caps_fids: set[int] = {cs["refr_fid"] for cs in CAPS_STASHES_EXTERIOR if cs.get("refr_fid")}
        for _cell_items in INTERIOR_MARKERS_BY_CELL.values():
            for _it in _cell_items:
                if _it.get("kind") == "caps_stash" and _it.get("refr_fid"):
                    all_caps_fids.add(_it["refr_fid"])
        looted_caps_stashes: list[int] = []
        for cfid in all_caps_fids:
            ent = cf_map.get(cfid)
            if not ent:
                continue
            cflg = ent[1]
            if (cflg & 0x401) != 0:
                looted_caps_stashes.append(cfid)
        overdue_live["looted_caps_stashes"] = sorted(looted_caps_stashes)
        overdue_live["respawn"] = {
            "game_hours": float(overdue_live.get("game_days_passed") or 0.0) * 24.0,
            "cell_detach_hrs": cell_detach_hrs,
            "lctn_states": lctn_states,
        }
        overdue_live["quest_states"] = quest_states_live
        overdue_live["loaded_plugins"] = [p.lower() for p in (*plugins, *light_plugins)]

    except Exception:
        pass
    return detected_items, unlocked_refrs, claimed_pa_refrs, settlements_live, active_quests, companions_live, overdue_live


class RadarState:
    """Thread-safe central state store combining local save telemetry, Companion Channel 3 live sync, and manual UI progress."""

    def __init__(self):
        self.lock = threading.Lock()
        self.collected_by_char: dict[str, list[str]] = {}
        self.unlocked_by_char: dict[str, list[int]] = {}
        self.claimed_pa_by_char: dict[str, list[int]] = {}
        self.settlements_by_char: dict[str, dict] = {}
        self.manual_facilities_by_char: dict[str, dict[str, list[str]]] = {}
        self.live_ch3_workshops_by_char: dict[str, dict[str, dict]] = {}
        self.quests_by_char: dict[str, set[int]] = {}
        self.companions_by_char: dict[str, dict] = {}
        self.overdue_by_char: dict[str, dict] = {}
        self.settings = {
            "ntfy_enabled": False,
            "ntfy_topic": "",
            "pc_beep_enabled": False,
            "target_host": "127.0.0.1",
        }
        self.load_state()

        self.latest_save: dict | None = None
        self.live_player_info: dict | None = None
        self.last_player_coords: tuple[float, float] | None = None
        self.last_interior_coords: dict | None = None
        self.latest_dungeon_save: dict | None = None
        self.latest_matched_location: dict | None = None
        self.recent_locations: list[dict] = []
        self.event_counter: int = 0
        self.last_alert: dict | None = None
        self._seen_save_key: tuple | None = None
        self._seen_companion_loc_key: str | None = None

        self.initial_scan()

    def _active_char_name_locked(self) -> str:
        """Return active character name from PC save, Console Channel 3, or generic fallback."""
        if self.latest_save and self.latest_save.get("player_name"):
            return str(self.latest_save["player_name"]).strip()
        if self.live_player_info and self.live_player_info.get("player_name"):
            return str(self.live_player_info["player_name"]).strip()
        return "Vault Dweller"

    def _sync_from_companion_db_locked(self, db_state: dict):
        """
        Sync live character info, quests, collectibles, Overdue Books, and settlements
        from Bethesda Channel 3 (DatabaseUpdate). Runs primarily for PS5/Xbox Wi-Fi sessions
        where no PC .fos save files exist. Caller must hold self.lock.
        """
        if not db_state:
            return

        is_int = bool(db_state.get("is_interior", False))
        # Always keep live indoor coordinates fresh when inside a building
        if is_int and db_state.get("local_player"):
            lp = db_state["local_player"]
            self.last_interior_coords = {
                "x": lp["x"],
                "y": lp["y"],
                "z": float((companion_client.player_marker or {}).get("z", 0.0)),
                "cell_id": companion_client.active_cell_id,
            }

        # Cache live Channel 3 settlement workshops even in PC mode for real-time updates between saves
        ch3_ws_always = db_state.get("workshops") or []
        if ch3_ws_always:
            cname_ws = (db_state.get("player_name") or "").strip() or self._active_char_name_locked()
            ws_norm_map = {
                _norm_settlement_name(w.get("name", "")): w
                for w in ch3_ws_always
                if isinstance(w, dict) and w.get("name")
            }
            if ws_norm_map:
                self.live_ch3_workshops_by_char[cname_ws] = ws_norm_map

        char_name = (db_state.get("player_name") or "").strip() or self._active_char_name_locked()

        # When local PC .fos saves exist, they already provide full binary ChangeForm scans for player/settlements.
        # Live Quests and Inventory Collectibles (below) still run on PC to catch DLC items/quests immediately.
        if self.latest_save is None:
            level = int(db_state.get("player_level") or 1)
            loc_name = (db_state.get("curr_cell") or "").strip() or (db_state.get("curr_worldspace") or "").strip() or "Commonwealth"
            active_cid = companion_client.active_cell_id or ("Commonwealth" if not is_int else "Interior")

            self.live_player_info = {
                "player_name": char_name,
                "level": level,
                "location_name": loc_name,
                "cell_id": active_cid,
                "is_exterior": not is_int,
                "source": "companion_wifi",
            }

        # 1. Sync inventory collectibles (Bobbleheads, Magazines, Eddie Winter Tapes, Unique items, Overdue Books)
        inv_items = db_state.get("inventory_items") or []
        if inv_items:
            fid_to_item_ids: dict[int, list[str]] = {}
            custom_name_to_item_ids: list[tuple[str, str]] = []
            for iid, meta in ITEM_FORMIDS.items():
                for k in ("fid", "misc_fid", "book_fid"):
                    fv = meta.get(k)
                    if fv:
                        fid_to_item_ids.setdefault(fv & 0x00FFFFFF, []).append(iid)
                cn = meta.get("custom_name")
                if cn:
                    cn_items = cn if isinstance(cn, (tuple, list)) else (cn,)
                    for cn_part in cn_items:
                        cn_str = (cn_part.rstrip(b"\x00").decode("utf-8", errors="ignore") if isinstance(cn_part, (bytes, bytearray)) else str(cn_part)).strip().lower()
                        if len(cn_str) >= 5:
                            custom_name_to_item_ids.append((cn_str, iid))

            title_to_item_id: dict[str, str] = {}
            for loc in COLLECTIBLES_LOCATIONS:
                for it in loc.get("items", []):
                    t_norm = (it.get("title") or "").strip().lower()
                    if t_norm and it.get("type") in ("bobblehead", "magazine", "unique", "holotape"):
                        title_to_item_id[t_norm] = it["id"]
            for tape in EDDIE_WINTER_TAPES:
                title_to_item_id[tape["title"].strip().lower()] = tape["id"]

            held_books = 0
            held_tokens = 0
            lst = self.collected_by_char.setdefault(char_name, [])
            changed = False
            for inv in inv_items:
                fid = int(inv.get("fid") or 0)
                low24 = fid & 0x00FFFFFF
                txt = (inv.get("text") or "").strip()
                txt_l = txt.lower()
                cnt = int(inv.get("count") or 1)

                if low24 == 0x0FE257 or txt_l == "overdue book":
                    held_books += cnt
                elif low24 == 0x10DEE5 or txt_l == "book return token":
                    held_tokens += cnt

                matched_iids = list(fid_to_item_ids.get(low24, []))
                if txt_l in title_to_item_id:
                    matched_iids.append(title_to_item_id[txt_l])
                if txt_l:
                    for cn_str, iid in custom_name_to_item_ids:
                        if cn_str in txt_l:
                            matched_iids.append(iid)
                for iid in matched_iids:
                    if iid not in lst:
                        lst.append(iid)
                        changed = True

            if changed:
                self.save_state()

            if self.latest_save is None:
                ob_entry = self.overdue_by_char.setdefault(char_name, {})
                ob_entry["held_books"] = held_books
                ob_entry["held_tokens"] = held_tokens

        # 1b. Sync Perk-granted magazines from live Channel 3 Perks list (e.g. Islander's Almanac 01..05)
        ch3_perks = db_state.get("perks") or []
        if ch3_perks:
            perk_fid_to_item: dict[int, str] = {}
            for iid, meta in ITEM_FORMIDS.items():
                pf = meta.get("perk_fid")
                if pf:
                    perk_fid_to_item[pf & 0x00FFFFFF] = iid
            almanac_perk_names = {
                "islander's almanac 01": "mag_islander_5",
                "islander's almanac 02": "mag_islander_4",
                "islander's almanac 03": "mag_islander_1",
                "islander's almanac 04": "mag_islander_acadia",
                "islander's almanac 05": "mag_islander_3",
            }
            lst_pk = self.collected_by_char.setdefault(char_name, [])
            pk_changed = False
            for pk in ch3_perks:
                pfid_low = int(pk.get("fid") or 0) & 0x00FFFFFF
                ptxt = (pk.get("text") or "").strip().lower()
                matched_iid = perk_fid_to_item.get(pfid_low) or almanac_perk_names.get(ptxt)
                if matched_iid and matched_iid not in lst_pk:
                    lst_pk.append(matched_iid)
                    pk_changed = True
            if pk_changed:
                self.save_state()

        # 2. Sync live Quests for Quest Tracker, Faction Guide, and Dungeon Advisor
        ch3_quests = db_state.get("quests") or []
        if ch3_quests:
            active_fids = set()
            quest_states_live: dict[tuple[str, int], str] = {}
            # Build (fid_low24, quest_name_lower) and exact name index for ALL_QUESTS + FACTION_QUESTS
            known_quest_fids: dict[int, list[tuple[str, str]]] = {}
            known_quest_by_name: dict[str, list[tuple[str, int]]] = {}
            for qd in ALL_QUESTS:
                esm_q = qd.get("esm", "Fallout4.esm")
                qn_low = qd["name"].strip().lower()
                qn_base = qn_low.split("(")[0].strip()
                known_quest_by_name.setdefault(qn_low, []).append((esm_q, qd["fid"] & 0x00FFFFFF))
                if qn_base:
                    known_quest_by_name.setdefault(qn_base, []).append((esm_q, qd["fid"] & 0x00FFFFFF))
                for fv in [qd["fid"], *qd.get("alt_fids", [])]:
                    known_quest_fids.setdefault(fv & 0x00FFFFFF, []).append((esm_q, qn_low))
            for fac_dict in (FACTION_QUESTS, NUKA_WORLD_FACTION_QUESTS, FAR_HARBOR_FACTION_QUESTS, AUTOMATRON_FACTION_QUESTS):
                for fac in fac_dict.values():
                    for qd in fac.get("quests", []):
                        esm_q = qd.get("esm", "Fallout4.esm")
                        qn_low = qd["name"].strip().lower()
                        qn_base = qn_low.split("(")[0].strip()
                        known_quest_by_name.setdefault(qn_low, []).append((esm_q, qd["fid"] & 0x00FFFFFF))
                        if qn_base:
                            known_quest_by_name.setdefault(qn_base, []).append((esm_q, qd["fid"] & 0x00FFFFFF))
                        for fv in [qd["fid"], *qd.get("alt_fids", [])]:
                            known_quest_fids.setdefault(fv & 0x00FFFFFF, []).append((esm_q, qn_low))

            live_misc_list: list[dict] = []
            live_radiant_list: list[dict] = []
            for cq in ch3_quests:
                fid = int(cq.get("fid") or 0)
                low24 = fid & 0x00FFFFFF
                raw_text = (cq.get("text") or "").strip()
                cname = raw_text.lower()
                if cq.get("enabled"):
                    st_val = "active"
                    active_fids.add(low24)
                    active_fids.add(fid)
                elif cq.get("any_obj_failed"):
                    st_val = "failed"
                else:
                    st_val = "completed"

                # Extract Miscellaneous objectives & unlisted Radiant quests
                objs = cq.get("objectives") or []
                if cname == "miscellaneous" or low24 == 0x0003A457:
                    for obj in objs:
                        ot = (obj.get("text") or "").strip()
                        if not ot:
                            continue
                        if obj.get("failed"):
                            ost = "failed"
                        elif obj.get("completed"):
                            ost = "completed"
                        else:
                            ost = "active"
                        live_misc_list.append({"text": ot, "status": ost})
                else:
                    matched_known = False
                    for esm_cand, qname_cand in known_quest_fids.get(low24, []):
                        if fid <= 0x00FFFFFF and esm_cand == "Fallout4.esm":
                            matched_known = True
                        elif cname and (cname == qname_cand or cname in qname_cand or qname_cand in cname):
                            matched_known = True
                    if not matched_known and raw_text and (cq.get("enabled") or objs):
                        active_objs = [o.get("text", "").strip() for o in objs if o.get("text") and not o.get("completed") and not o.get("failed")]
                        live_radiant_list.append({
                            "fid": fid,
                            "text": raw_text,
                            "status": st_val,
                            "objective": active_objs[0] if active_objs else "",
                        })

                # Direct Fallout4.esm mapping when in base range, plus DLC-safe matching
                if fid > 0 and fid <= 0x00FFFFFF:
                    quest_states_live[("Fallout4.esm", fid)] = st_val
                if low24:
                    for esm_cand, qname_cand in known_quest_fids.get(low24, []):
                        if fid <= 0x00FFFFFF and esm_cand == "Fallout4.esm":
                            quest_states_live[(esm_cand, low24)] = st_val
                        elif fid > 0x00FFFFFF and esm_cand != "Fallout4.esm":
                            quest_states_live[(esm_cand, low24)] = st_val
                        elif cname and (cname == qname_cand or cname in qname_cand or qname_cand in cname):
                            quest_states_live[(esm_cand, low24)] = st_val
                if cname:
                    for esm_cand, fid_low_cand in known_quest_by_name.get(cname, []):
                        quest_states_live[(esm_cand, fid_low_cand)] = st_val

            self.quests_by_char[char_name] = active_fids
            ob_char = self.overdue_by_char.setdefault(char_name, {})
            existing_qs = ob_char.get("quest_states") or {}
            merged_qs = dict(existing_qs)
            merged_qs.update(quest_states_live)
            ob_char["quest_states"] = merged_qs
            ob_char["live_misc_quests"] = {"misc": live_misc_list, "radiant": live_radiant_list}

        if self.latest_save is not None:
            return

        # 3. Sync live Settlements from Workshop list
        ch3_workshops = db_state.get("workshops") or []
        if ch3_workshops:
            ws_by_name = {
                _norm_settlement_name(w.get("name") or ""): w
                for w in ch3_workshops
                if isinstance(w, dict) and w.get("name")
            }
            live_setts: dict[int, dict] = {}
            for st in PA_AND_SETTLEMENTS.get("settlements", []) + DLC_SETTLEMENTS:
                w = ws_by_name.get(_norm_settlement_name(st["name"]))
                if not w:
                    continue
                owned = bool(w.get("owned", False))
                pop = int(w.get("population", 0))
                food = float(w.get("food", 0.0))
                water = float(w.get("water", 0.0))
                power = float(w.get("power", 0.0))
                safety = float(w.get("safety", 0.0))
                beds = int(w.get("beds", 0))
                happy = int(w.get("happiness", 50))
                warnings = []
                if owned and pop > 0:
                    if beds < pop:
                        warnings.append(f"Bed shortage ({beds}/{pop})")
                    if food < pop:
                        warnings.append(f"Food shortage ({food:.0f}/{pop})")
                    if water < pop:
                        warnings.append(f"Water shortage ({water:.0f}/{pop})")
                    if safety < (pop + food + water) * 0.5 or safety == 0:
                        warnings.append(f"Low defense ({safety:.0f} vs {pop} pop)")
                live_setts[st["refr_fid"]] = {
                    "owned": owned,
                    "population": pop,
                    "unassigned": 0,
                    "happiness": happy,
                    "happiness_target": happy,
                    "food": food,
                    "water": water,
                    "power": power,
                    "safety": safety,
                    "beds": beds,
                    "radio": False,
                    "warnings": warnings,
                    "built_facilities": [],
                }
            self.settlements_by_char[char_name] = live_setts

        # 4. Trigger dungeon alert cleanly when entering a new interior location on PS5
        loc_key = f"{loc_name}|{active_cid}"
        if is_int and loc_name and loc_key != self._seen_companion_loc_key:
            self._seen_companion_loc_key = loc_key
            matched = match_location(loc_name, active_cid)
            if matched:
                c = LOCATIONS_META.get(matched["id"], {}).get("coords")
                if c:
                    self.last_player_coords = (c["x"], c["y"])
                fake_info = {
                    "player_name": char_name,
                    "level": level,
                    "location_name": loc_name,
                    "cell_id": active_cid,
                    "is_exterior": False,
                    "time_str": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                }
                self.latest_dungeon_save = fake_info
                self.latest_matched_location = matched
                self._trigger_alert_locked(fake_info, matched, simulated=False)
            else:
                self._last_announced_loc_key = None

    def load_state(self):
        if STATE_FILE.exists():
            try:
                data = json.loads(STATE_FILE.read_text(encoding="utf-8"))
                self.collected_by_char = data.get("collected_by_char", {})
                self.unlocked_by_char = data.get("unlocked_by_char", {})
                self.claimed_pa_by_char = data.get("claimed_pa_by_char", {})
                self.manual_facilities_by_char = data.get("manual_facilities_by_char", {})
                self.settings.update(data.get("settings", {}))
                if companion_client and self.settings.get("target_host"):
                    companion_client.set_host(self.settings["target_host"])
            except Exception:
                pass

    def save_state(self):
        try:
            data = {
                "collected_by_char": self.collected_by_char,
                "unlocked_by_char": self.unlocked_by_char,
                "claimed_pa_by_char": self.claimed_pa_by_char,
                "manual_facilities_by_char": self.manual_facilities_by_char,
                "settings": self.settings,
            }
            STATE_FILE.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
        except Exception:
            pass

    def toggle_settlement_facility(self, char_name: str, refr_fid: int, kind: str) -> list[str]:
        """Manually mark/unmark a Store or Workstation on an owned settlement (for PS5/Console or custom builds)."""
        with self.lock:
            char_key = (char_name or "Default").strip()
            ws_key = str(int(refr_fid))
            char_map = self.manual_facilities_by_char.setdefault(char_key, {})
            lst = char_map.setdefault(ws_key, [])
            if kind in lst:
                lst.remove(kind)
            elif kind in WORKSHOP_FACILITY_BY_KIND:
                lst.append(kind)
            self.save_state()
            return list(lst)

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

    def toggle_batch(self, char_name: str, item_ids: list[str], collected: bool) -> list[str]:
        with self.lock:
            lst = self.collected_by_char.setdefault(char_name, [])
            changed = False
            for item_id in item_ids:
                if collected and item_id not in lst:
                    lst.append(item_id)
                    changed = True
                elif not collected and item_id in lst:
                    lst.remove(item_id)
                    changed = True
            if changed:
                self.save_state()
            return list(lst)

    def _sync_from_save(self, fos_path: Path, info: dict):
        char_key = (info.get("player_name") or "Default").strip()
        auto_items, auto_locks, auto_pa, live_settlements, live_quests, live_companions, live_overdue = scan_save_binary_state(fos_path)
        self.quests_by_char[char_key] = live_quests
        self.companions_by_char[char_key] = live_companions
        prev_ob = self.overdue_by_char.get(char_key) or {}
        prev_qs = prev_ob.get("quest_states") or {}
        merged_qs = dict(live_overdue.get("quest_states") or {})
        _qrank = {"not_started": 0, "failed": 1, "active": 2, "completed": 3}
        for _qk, _qst in prev_qs.items():
            if _qrank.get(_qst, 0) > _qrank.get(merged_qs.get(_qk, "not_started"), 0):
                merged_qs[_qk] = _qst
        live_overdue["quest_states"] = merged_qs
        if prev_ob.get("live_misc_quests") and not live_overdue.get("live_misc_quests"):
            live_overdue["live_misc_quests"] = prev_ob["live_misc_quests"]
        self.overdue_by_char[char_key] = live_overdue

        lst = self.collected_by_char.setdefault(char_key, [])
        ulst = self.unlocked_by_char.setdefault(char_key, [])
        palst = self.claimed_pa_by_char.setdefault(char_key, [])
        self.settlements_by_char[char_key] = live_settlements
        changed = False

        for item_id in auto_items:
            if item_id not in lst:
                lst.append(item_id)
                changed = True

        # Locks/terminals are 100% auto-detected from the live .fos save ChangeForms;
        # replace rather than append so reloaded saves and detector fixes immediately self-heal.
        new_unlocked = sorted(auto_locks)
        if sorted(ulst) != new_unlocked:
            self.unlocked_by_char[char_key] = new_unlocked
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
                if companion_client:
                    if info.get("is_exterior"):
                        companion_client.set_active_cell("Commonwealth", "Commonwealth Exterior")
                    elif info.get("cell_id"):
                        loc_name = info.get("location_name") or info["cell_id"]
                        companion_client.set_active_cell(info["cell_id"], loc_name)

            if info["player_x"] is not None:
                if info.get("is_exterior"):
                    if self.last_player_coords is None:
                        self.last_player_coords = (info["player_x"], info["player_y"])
                else:
                    if self.last_interior_coords is None:
                        self.last_interior_coords = {"x": info["player_x"], "y": info["player_y"], "z": info.get("player_z", 0.0), "cell_id": info.get("cell_id")}
                        if companion_client and info.get("player_z") is not None and self.latest_save and info.get("cell_id") == self.latest_save.get("cell_id"):
                            companion_client.set_player_z(info["player_z"], cell_id=info.get("cell_id"))

            matched = match_location(info["location_name"], info["cell_id"])
            if not matched and info.get("is_exterior") and info.get("player_x") is not None:
                for loc in COLLECTIBLES_LOCATIONS:
                    c = LOCATIONS_META.get(loc["id"], {}).get("coords") or loc.get("coords")
                    if c:
                        dist = math.hypot(c["x"] - info["player_x"], c["y"] - info["player_y"]) / 70.0
                        if dist <= 160.0:
                            matched = loc
                            break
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

                if companion_client:
                    if info.get("is_exterior"):
                        companion_client.set_active_cell("Commonwealth", "Commonwealth Exterior")
                    elif info.get("cell_id"):
                        loc_name = info.get("location_name") or info["cell_id"]
                        companion_client.set_active_cell(info["cell_id"], loc_name)

                if info["player_x"] is not None:
                    if info.get("is_exterior"):
                        self.last_player_coords = (info["player_x"], info["player_y"])
                    else:
                        self.last_interior_coords = {"x": info["player_x"], "y": info["player_y"], "z": info.get("player_z", 0.0), "cell_id": info.get("cell_id")}
                        if companion_client and info.get("player_z") is not None:
                            companion_client.set_player_z(info["player_z"], cell_id=info.get("cell_id"))

                matched = match_location(info["location_name"], info["cell_id"])
                if not matched and info.get("is_exterior") and info.get("player_x") is not None:
                    for loc in COLLECTIBLES_LOCATIONS:
                        c = LOCATIONS_META.get(loc["id"], {}).get("coords")
                        if c:
                            dist = math.hypot(c["x"] - info["player_x"], c["y"] - info["player_y"]) / 70.0
                            if dist <= 160.0:
                                matched = loc
                                break
                if matched:
                    c = LOCATIONS_META.get(matched["id"], {}).get("coords")
                    if c:
                        self.last_player_coords = (c["x"], c["y"])
                    self.latest_dungeon_save = info
                    self.latest_matched_location = matched
                    self._trigger_alert_locked(info, matched, simulated=False)
                else:
                    self._last_announced_loc_key = None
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

            char_name = self._active_char_name_locked()
            level = (
                self.latest_save["level"]
                if self.latest_save
                else ((self.live_player_info or {}).get("level") or 14)
            )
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

    def _get_enriched_interior_markers_locked(self, cell_id: str, char_name: str | None = None) -> list[dict]:
        """Return interior markers for a given CELL EDID with live collected/unlocked status (caller holds self.lock)."""
        if not cell_id:
            return []
        cid_low = str(cell_id).strip().lower()
        canonical = INTERIOR_CELL_LOOKUP.get(cid_low) or INTERIOR_CELL_LOOKUP.get(re.sub(r"[^a-z0-9]", "", cid_low))
        if not canonical and cid_low != "commonwealth":
            # Fallback to latest interior .fos save cell_id if live Pip-Boy display name wasn't mapped
            ls = self.latest_save or {}
            if not ls.get("is_exterior") and ls.get("cell_id"):
                ls_cid = str(ls["cell_id"]).strip().lower()
                canonical = INTERIOR_CELL_LOOKUP.get(ls_cid)
        if not canonical and cid_low != "commonwealth":
            return []
        cname = (char_name or self._active_char_name_locked() or "Default").strip()
        collected_set = set(self.collected_by_char.get(cname, []))
        unlocked_set = set(self.unlocked_by_char.get(cname, []))
        claimed_pa_set = set(self.claimed_pa_by_char.get(cname, []))
        looted_caps_set = set((self.overdue_by_char.get(cname) or {}).get("looted_caps_stashes") or [])
        out = []
        if cid_low == "commonwealth":
            raw_markers = [
                m for m in (*DOOR_MARKERS_BY_CELL.get("DiamondCity", []), *DOOR_MARKERS_BY_CELL.get("Goodneighbor", []))
                if m.get("title") != "Quick Test Cell"
            ]
            out_cell = "Commonwealth"
        else:
            raw_markers = [
                m for m in (*INTERIOR_MARKERS_BY_CELL.get(canonical, []), *DOOR_MARKERS_BY_CELL.get(canonical, []))
                if m.get("title") != "Quick Test Cell"
            ]
            out_cell = canonical
        for m in raw_markers:
            kind = m.get("kind")
            rfid = m.get("refr_fid")
            iid = m.get("id")
            if kind == "lock":
                done = bool(rfid in unlocked_set) if rfid is not None else False
            elif kind == "power_armor":
                done = bool(rfid in claimed_pa_set) if rfid is not None else False
            elif kind == "caps_stash":
                done = bool(rfid in looted_caps_set) if rfid is not None else False
            elif kind in ("book_machine", "door"):
                done = False
            else:
                done = (bool(iid in collected_set) if iid else False) or (bool(rfid in unlocked_set) if rfid is not None else False)
            out.append({**m, "cell_id": out_cell, "done": done})
        return out

    def get_enriched_interior_markers(self, cell_id: str, char_name: str | None = None) -> list[dict]:
        with self.lock:
            return self._get_enriched_interior_markers_locked(cell_id, char_name)

    def get_interior_marker_counts(self, char_name: str | None = None) -> dict[str, dict]:
        """Return compact per-cell total & remaining collectible counts for facility selector badges."""
        cname = (char_name or self._active_char_name_locked() or "Default").strip()
        collected_set = set(self.collected_by_char.get(cname, []))
        unlocked_set = set(self.unlocked_by_char.get(cname, []))
        claimed_pa_set = set(self.claimed_pa_by_char.get(cname, []))
        counts = {}
        for cid, ms in INTERIOR_MARKERS_BY_CELL.items():
            rem_col = 0
            tot_all = len(ms)
            for m in ms:
                kind = m.get("kind")
                if kind == "lock":
                    done = bool(m.get("refr_fid") in unlocked_set)
                elif kind == "power_armor":
                    done = bool(m.get("refr_fid") in claimed_pa_set)
                elif kind == "book_machine":
                    done = False
                else:
                    done = bool(m.get("id") in collected_set) or (m.get("refr_fid") in unlocked_set)
                if not done and kind in ("bobblehead", "magazine", "unique", "special", "eddie_tape", "star_core", "overdue_book", "power_armor"):
                    rem_col += 1
            counts[cid] = {"total": tot_all, "remaining": rem_col}
        return counts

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

        loc_key = (char_name, matched_loc["id"])
        if not simulated and getattr(self, "_last_announced_loc_key", None) == loc_key:
            return
        if not simulated:
            self._last_announced_loc_key = loc_key

        parts = [f"Attention {char_name}! You are at {matched_loc['name']}."]
        if uncollected:
            titles = ", ".join(i["title"] for i in uncollected)
            parts.append(
                f"There are {len(uncollected)} {'collectible' if len(uncollected) == 1 else 'collectibles'} remaining here: {titles}."
            )
        elif simulated:
            titles = ", ".join(i["title"] for i in matched_loc["items"])
            parts.append(f"Collectibles at this location: {titles}.")

        if locked_locks:
            lk_summary = ", ".join(f"{lk['level']} {lk['name']}" for lk in locked_locks[:3])
            parts.append(f"Advanced locks or terminals in this area: {lk_summary}.")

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
            body = "\n".join(lines) if lines else "All items here have already been retrieved/unlocked!"
            requests.post(
                f"https://ntfy.sh/{topic}",
                data=body.encode("utf-8"),
                headers={
                    "Title": f"Wasteland Scanner: {alert_payload['location_name']}",
                    "Priority": "high",
                    "Tags": "radioactive,video_game",
                },
                timeout=4,
            )
        except Exception:
            pass

    def get_status_snapshot(self) -> dict:
        """Assemble the complete JSON snapshot consumed by the web UI (/api/status)."""
        with self.lock:
            if companion_client:
                db_snap = companion_client.get_db_state()
                if db_snap:
                    self._sync_from_companion_db_locked(db_snap)
            char_name = self._active_char_name_locked()
            collected_ids = set(self.collected_by_char.get(char_name, []))
            user_quests = self.quests_by_char.get(char_name, set())
            px, py = None, None
            if companion_client and companion_client.player_marker:
                pm = companion_client.player_marker
                if pm.get("is_exterior", True) or pm.get("cell_id") == "Commonwealth":
                    px, py = pm.get("x"), pm.get("y")
                    self.last_player_coords = (px, py)
            if px is None and py is None and companion_client and companion_client.last_known_coords:
                c = companion_client.last_known_coords
                if c.get("is_exterior", True):
                    px, py = c.get("x"), c.get("y")
                    self.last_player_coords = (px, py)
            if px is None and py is None and self.last_player_coords:
                px, py = self.last_player_coords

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

                coords = LOCATIONS_META.get(loc["id"], {}).get("coords") or loc.get("coords")
                dist_m = None
                direction = None
                if px is not None and py is not None and coords:
                    dx = coords["x"] - px
                    dy = coords["y"] - py
                    # 1 meter in Creation Engine is ~70 units
                    dist_m = int(round(math.hypot(dx, dy) / 70.0))
                    direction = compass_direction(dx, dy)

                advisor = evaluate_dungeon_decision(loc["id"], loc["name"], user_quests)
                # Compute live Dungeon Respawn & Cleared status from .fos save
                respawn_obj = None
                rmeta = LOCATION_RESPAWN_META.get(loc["id"])
                resp_data = (self.overdue_by_char.get(char_name) or {}).get("respawn") or {}
                game_hrs = float(resp_data.get("game_hours") or 0.0)
                if rmeta and game_hrs > 0.0:
                    c_det = resp_data.get("cell_detach_hrs") or {}
                    l_st = resp_data.get("lctn_states") or {}
                    lfid = rmeta.get("lctn_fid")
                    cleared_now, ever_cleared = l_st.get(lfid, (False, False)) if lfid else (False, False)
                    never_resets = bool(rmeta.get("never_resets", False))
                    dhrs = [c_det[cfid] for cfid in rmeta.get("cell_fids", []) if cfid in c_det]
                    valid_dhrs = [d for d in dhrs if d != 0xFFFFFFFF and d <= game_hrs + 24.0]
                    has_reset_marker = any(d == 0xFFFFFFFF for d in dhrs)
                    respawn_days = 20 if cleared_now else 7
                    respawn_hrs = respawn_days * 24.0
                    if never_resets:
                        respawn_obj = {
                            "status": "never_resets",
                            "badge_text": "🛡️ Never Respawns",
                            "color": "#7dff9b",
                            "cleared": cleared_now,
                            "never_resets": True,
                        }
                    elif valid_dhrs:
                        last_dhr = max(valid_dhrs)
                        hrs_ago = max(0.0, game_hrs - last_dhr)
                        days_ago = round(hrs_ago / 24.0, 1)
                        hrs_rem = respawn_hrs - hrs_ago
                        if hrs_rem <= 0.0:
                            respawn_obj = {
                                "status": "respawn_ready",
                                "badge_text": f"🔄 Respawns on Next Visit ({days_ago}d ago)",
                                "color": "#ff9e64",
                                "cleared": cleared_now,
                                "days_since_visit": days_ago,
                                "days_remaining": 0.0,
                                "respawn_days": respawn_days,
                            }
                        else:
                            days_rem = round(hrs_rem / 24.0, 1)
                            prefix = "Cleared • " if cleared_now else "Visited • "
                            respawn_obj = {
                                "status": "timer_active",
                                "badge_text": f"⏳ {prefix}Respawns in {days_rem}d ({days_ago}/{respawn_days}d)",
                                "color": "#22ff55" if cleared_now else "#5ce1e6",
                                "cleared": cleared_now,
                                "days_since_visit": days_ago,
                                "days_remaining": days_rem,
                                "respawn_days": respawn_days,
                            }
                    elif has_reset_marker or (ever_cleared and not cleared_now):
                        respawn_obj = {
                            "status": "respawned",
                            "badge_text": "⚔️ Enemies Respawned",
                            "color": "#ff7b7b",
                            "cleared": False,
                            "respawn_days": respawn_days,
                        }
                    else:
                        respawn_obj = {
                            "status": "unvisited",
                            "badge_text": "🆕 Unvisited",
                            "color": "#a8c7b0",
                            "cleared": False,
                        }
                enriched_locations.append(
                    {
                        "id": loc["id"],
                        "quest_advisor": advisor,
                        "respawn": respawn_obj,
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

            # Build all_pois list (active worldspace map markers with lore, coordinates, and live distance)
            comp_cid = companion_client.active_cell_id if companion_client else ""
            save_cid = (self.latest_save or {}).get("cell_id", "")
            in_farharbor = comp_cid in ("DLC03FarHarbor", "TheIsland") or (not comp_cid and save_cid == "DLC03FarHarbor")
            in_nukaworld = comp_cid == "NukaWorld" or (not comp_cid and save_cid == "NukaWorld")
            if in_farharbor or in_nukaworld:
                for el in enriched_locations:
                    el["dist_m"] = None
                    el["direction"] = None

            loc_by_name = {}
            for el in enriched_locations:
                loc_by_name[el["name"].strip().lower()] = el
                for a in el.get("aliases", []):
                    loc_by_name[a.strip().lower()] = el

            if in_farharbor and FARHARBOR_MAP_MARKERS:
                active_poi_source = FARHARBOR_MAP_MARKERS
            elif in_nukaworld and NUKAWORLD_MAP_MARKERS:
                active_poi_source = NUKAWORLD_MAP_MARKERS
            else:
                active_poi_source = ALL_MAP_MARKERS
            in_dlc_ext = in_farharbor or in_nukaworld
            all_pois_out = []
            for m in active_poi_source:
                refr_fid = m.get("refr_fid", 0)
                m_name = m["name"].strip()
                lore_info = ALL_POI_LORE.get(str(refr_fid), {}) if (not in_dlc_ext or refr_fid >= 0x01000000) else {}
                matched_el = loc_by_name.get(m_name.lower())
                if in_dlc_ext:
                    if matched_el:
                        reg_l = (matched_el.get("region") or "").lower()
                        if (in_farharbor and "far harbor" not in reg_l) or (in_nukaworld and "nuka-world" not in reg_l):
                            matched_el = None
                    if matched_el is None:
                        _ml = match_location(m_name, "")
                        if _ml:
                            reg_l = (_ml.get("region") or "").lower()
                            if (in_farharbor and "far harbor" in reg_l) or (in_nukaworld and "nuka-world" in reg_l):
                                matched_el = loc_by_name.get(_ml["name"].lower())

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

                cat = "The Island (Far Harbor)" if in_farharbor else ("Nuka-World" if in_nukaworld else lore_info.get("category", "Point of Interest"))
                thr = lore_info.get("threat", "Moderate")
                ene = lore_info.get("enemies", "Unknown")
                lor = lore_info.get("lore", "")

                poi_advisor = evaluate_dungeon_decision(poi_id, m_name, user_quests)
                all_pois_out.append(
                    {
                        "id": poi_id,
                        "quest_advisor": poi_advisor,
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
            if companion_client and companion_client.is_connected and comp_cid:
                is_exterior = comp_cid in ("Commonwealth", "DLC03FarHarbor", "TheIsland", "NukaWorld")
            elif self.latest_save is not None:
                is_exterior = bool(self.latest_save.get("is_exterior")) or save_cid in ("DLC03FarHarbor", "NukaWorld")
            elif self.live_player_info is not None:
                is_exterior = bool(self.live_player_info.get("is_exterior"))
            else:
                is_exterior = (comp_cid in ("Commonwealth", "DLC03FarHarbor", "TheIsland", "NukaWorld"))

            # 1. If outdoors, check if player is within 160m of any known location/POI in the active worldspace
            if (in_farharbor or in_nukaworld) and is_exterior and all_pois_out and all_pois_out[0].get("dist_m") is not None:
                closest_dlc = all_pois_out[0]
                if closest_dlc["dist_m"] <= 160:
                    active_loc = {
                        **closest_dlc,
                        "region": "The Island (Far Harbor)" if in_farharbor else "Nuka-World",
                        "aliases": [],
                    }
            elif is_exterior and enriched_locations and enriched_locations[0].get("dist_m") is not None:
                closest_el = enriched_locations[0]
                if closest_el["dist_m"] <= 160:
                    active_loc = closest_el

            # 2. If interior or no close exterior location, use latest matched interior location
            if not active_loc and self.latest_matched_location:
                for el in enriched_locations:
                    if el["id"] == self.latest_matched_location["id"]:
                        active_loc = el
                        break
                if not active_loc and self.latest_matched_location:
                    advisor = evaluate_dungeon_decision(self.latest_matched_location["id"], self.latest_matched_location["name"], user_quests)
                    c = LOCATIONS_META.get(self.latest_matched_location["id"], {}).get("coords") or {"x": px or 0, "y": py or 0}
                    active_loc = {
                        **self.latest_matched_location,
                        "items": self.latest_matched_location.get("items", []),
                        "locks": [],
                        "locked_count": 0,
                        "remaining_count": 0,
                        "coords": c,
                        "dist_m": 0,
                        "direction": "Here",
                        "quest_advisor": advisor,
                        "lore": "Interior location or settlement structure. Safe to explore and scavenge for scrap, components, and ammunition."
                    }

            # Build Unmarked Secrets list (sorted by distance from player)
            unmarked_secrets_out = []
            for sec in UNMARKED_SECRETS:
                dist_m = None
                direction = None
                if px is not None and py is not None:
                    dx = sec["x"] - px
                    dy = sec["y"] - py
                    dist_m = int(round(math.hypot(dx, dy) / 70.0))
                    direction = compass_direction(dx, dy)
                sec_adv = evaluate_dungeon_decision(sec["id"], sec["name"], user_quests)
                unmarked_secrets_out.append({
                    **sec,
                    "coords": {"x": sec["x"], "y": sec["y"]},
                    "dist_m": dist_m,
                    "direction": direction,
                    "quest_advisor": sec_adv,
                    "is_unmarked": True
                })
            unmarked_secrets_out.sort(
                key=lambda x: (x["dist_m"] is None, x["dist_m"] if x["dist_m"] is not None else 999999)
            )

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
                        "name": f"Near {pa['near_name']}",
                        "refr_hex": f"0x{pa['refr_fid']:06X}",
                        "claimed": pa["refr_fid"] in claimed_pa_set,
                        "dist_m": dist_m,
                        "direction": direction,
                    }
                )
            power_armors_out.sort(
                key=lambda x: (x["dist_m"] is None, x["dist_m"] if x["dist_m"] is not None else 999999)
            )

            # Build Settlements list (merging PC .fos scan, live Channel 3 Workshop feed, vanilla stations, and manual toggles)
            live_setts = self.settlements_by_char.get(char_name, {})
            live_ch3_ws = self.live_ch3_workshops_by_char.get(char_name, {})
            manual_ws_map = self.manual_facilities_by_char.get(char_name, {})
            active_ws_theater = "farharbor" if in_farharbor else ("nukaworld" if comp_cid == "NukaWorld" or save_cid == "NukaWorld" else "commonwealth")
            settlements_out = []
            for st in PA_AND_SETTLEMENTS.get("settlements", []) + DLC_SETTLEMENTS:
                st_ws = st.get("worldspace", "commonwealth")
                dist_m = None
                direction = None
                if px is not None and py is not None and st_ws == active_ws_theater:
                    dx = st["x"] - px
                    dy = st["y"] - py
                    dist_m = int(round(math.hypot(dx, dy) / 70.0))
                    direction = compass_direction(dx, dy)
                live = live_setts.get(st["refr_fid"], {})
                ch3_w = live_ch3_ws.get(_norm_settlement_name(st["name"]), {})

                # Prefer .fos save stats (persistent ActorValues), falling back to live Channel 3 on PS5 or before first save
                owned = bool(live.get("owned", False) or ch3_w.get("owned", False))
                use_ch3 = bool(ch3_w) and (not live or (not live.get("owned") and ch3_w.get("owned")))
                pop = int(ch3_w["population"]) if use_ch3 and "population" in ch3_w else int(live.get("population", 0))
                food = float(ch3_w["food"]) if use_ch3 and "food" in ch3_w else float(live.get("food", 0))
                water = float(ch3_w["water"]) if use_ch3 and "water" in ch3_w else float(live.get("water", 0))
                power = float(ch3_w["power"]) if use_ch3 and "power" in ch3_w else float(live.get("power", 0))
                safety = float(ch3_w["safety"]) if use_ch3 and "safety" in ch3_w else float(live.get("safety", 0))
                beds = int(ch3_w["beds"]) if use_ch3 and "beds" in ch3_w else int(live.get("beds", 0))
                happy = int(ch3_w["happiness"]) if use_ch3 and "happiness" in ch3_w else int(live.get("happiness", 50))
                happy_target = int(live.get("happiness_target", happy))
                unassigned = int(live.get("unassigned", 0))
                radio = bool(live.get("radio", False))

                warnings = list(live.get("warnings", []))
                if use_ch3 and owned:
                    warnings = []
                    if pop > 0:
                        if beds < pop:
                            warnings.append(f"Bed shortage ({beds}/{pop})")
                        if food < pop:
                            warnings.append(f"Food shortage ({food:.0f}/{pop})")
                        if water < pop:
                            warnings.append(f"Water shortage ({water:.0f}/{pop})")
                        if safety < (pop + food + water) * 0.5 or safety == 0:
                            warnings.append(f"Low defense ({safety:.0f} vs {pop} pop)")
                        if unassigned > 0:
                            warnings.append(f"{unassigned} unassigned")

                # Assemble Stations & Stores built or present at this settlement
                facilities: list[dict] = []
                detected_kinds: set[str] = set()
                for bf in live.get("built_facilities", []):
                    facilities.append({**bf})
                    detected_kinds.add(bf["kind"])

                if owned:
                    for vs in st.get("vanilla_stations", []):
                        meta = WORKSHOP_FACILITY_BY_KIND.get(vs["kind"], {})
                        facilities.append(
                            {
                                "kind": vs["kind"],
                                "label": vs["label"],
                                "short_label": meta.get("short_label", vs["label"]),
                                "icon": meta.get("icon", "🛠️"),
                                "category": meta.get("category", "workstation"),
                                "source": "vanilla",
                                "x": vs["x"],
                                "y": vs["y"],
                            }
                        )
                        detected_kinds.add(vs["kind"])

                manual_kinds = list(manual_ws_map.get(str(st["refr_fid"]), []))
                for mk in manual_kinds:
                    if mk not in detected_kinds and mk in WORKSHOP_FACILITY_BY_KIND:
                        meta = WORKSHOP_FACILITY_BY_KIND[mk]
                        facilities.append(
                            {
                                **meta,
                                "label": meta["short_label"],
                                "source": "manual",
                                "x": st["x"],
                                "y": st["y"],
                            }
                        )

                settlements_out.append(
                    {
                        **st,
                        "worldspace": st_ws,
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
                        "facilities": facilities,
                        "manual_facilities": manual_kinds,
                        "dist_m": dist_m,
                        "direction": direction,
                    }
                )

            # Build Faction Progression and Point of No Return data
            collected_tape_set = set(self.collected_by_char.get(char_name, []))
            ob_live = self.overdue_by_char.get(char_name, {})
            quest_states = ob_live.get("quest_states", {})

            def _resolve_quest_status(esm_name: str, fid_list: list[int], q_id: str) -> str:
                if f"quest_{q_id}" in collected_tape_set:
                    return "completed"
                best = "not_started"
                rank = {"not_started": 0, "failed": 1, "active": 2, "completed": 3}
                for fval in fid_list:
                    st_cand = quest_states.get((esm_name, fval), "not_started")
                    if rank.get(st_cand, 0) > rank.get(best, 0):
                        best = st_cand
                # MinRecruit00 ('The First Step') resets its quest flags on completion in FO4,
                # so infer completion if downstream Minutemen quests (Taking Independence / Old Guns) are active or done.
                if q_id == "MinRecruit00" and best == "not_started":
                    for downstream_fid in (0x03A457, 0x0AA778):
                        if quest_states.get(("Fallout4.esm", downstream_fid)) in ("active", "completed"):
                            return "completed"
                return best

            def _build_factions_payload(factions_def: dict) -> dict:
                out_map = {}
                for fac_key, fac in factions_def.items():
                    q_list = fac["quests"]
                    processed_quests = []
                    active_q_name = None
                    for q in q_list:
                        fids_to_check = [q["fid"], *q.get("alt_fids", [])]
                        st = _resolve_quest_status(q.get("esm", "Fallout4.esm"), fids_to_check, q["id"])
                        if st == "active":
                            active_q_name = q["name"]
                        q_dist = None
                        q_dir = None
                        if q.get("x") is not None and q.get("y") is not None and px is not None and py is not None:
                            q_dx = q["x"] - px
                            q_dy = q["y"] - py
                            q_dist = int(round(math.hypot(q_dx, q_dy) / 70.0))
                            q_dir = compass_direction(q_dx, q_dy)
                        processed_quests.append({
                            **q,
                            "status": st,
                            "toggle_id": f"quest_{q['id']}",
                            "manual_completed": f"quest_{q['id']}" in collected_tape_set,
                            "dist_m": q_dist,
                            "direction": q_dir,
                        })
                    out_map[fac_key] = {
                        "id": fac["id"],
                        "name": fac["name"],
                        "icon": fac["icon"],
                        "color": fac["color"],
                        "summary": fac["summary"],
                        "max_safe_quest": fac["max_safe_quest"],
                        "key_rewards": fac["key_rewards"],
                        "quests": processed_quests,
                        "active_quest": active_q_name,
                        "completed_count": sum(1 for q in processed_quests if q["status"] == "completed"),
                        "active_count": sum(1 for q in processed_quests if q["status"] == "active"),
                        "total_count": len(processed_quests)
                    }
                return out_map

            factions_out = _build_factions_payload(FACTION_QUESTS)
            nuka_factions_out = _build_factions_payload(NUKA_WORLD_FACTION_QUESTS)
            farharbor_factions_out = _build_factions_payload(FAR_HARBOR_FACTION_QUESTS)
            automatron_factions_out = _build_factions_payload(AUTOMATRON_FACTION_QUESTS)

            settlements_out.sort(
                key=lambda x: (
                    not x["owned"],
                    -len(x["warnings"]),
                    x["dist_m"] if x["dist_m"] is not None else 999999,
                )
            )

            # Build Eddie Winter Holotapes data
            eddie_tapes_out = []
            eddie_collected_count = 0
            for tape in EDDIE_WINTER_TAPES:
                dist_m = None
                direction = None
                if px is not None and py is not None:
                    dx = tape["x"] - px
                    dy = tape["y"] - py
                    dist_m = int(round(math.hypot(dx, dy) / 70.0))
                    direction = compass_direction(dx, dy)
                is_col = (tape["id"] in collected_tape_set)
                if is_col:
                    eddie_collected_count += 1
                eddie_tapes_out.append({
                    **tape,
                    "collected": is_col,
                    "dist_m": dist_m,
                    "direction": direction,
                })

            bunker_dist = None
            bunker_dir = None
            if px is not None and py is not None:
                dx = EDDIE_WINTER_BUNKER["x"] - px
                dy = EDDIE_WINTER_BUNKER["y"] - py
                bunker_dist = int(round(math.hypot(dx, dy) / 70.0))
                bunker_dir = compass_direction(dx, dy)

            eddie_q_state = (ob_live.get("quest_states") or {}).get(("Fallout4.esm", 0x0229FE))
            nick_perk_unlocked = bool((self.companions_by_char.get(char_name) or {}).get("comp_nick", {}).get("unlocked"))
            eddie_case_closed = (eddie_q_state == "completed") or nick_perk_unlocked or ("uniq_eddie_peace" in collected_tape_set)

            eddie_winter_out = {
                "tapes": eddie_tapes_out,
                "bunker": {
                    **EDDIE_WINTER_BUNKER,
                    "dist_m": bunker_dist,
                    "direction": bunker_dir,
                    "ready": (eddie_collected_count == len(EDDIE_WINTER_TAPES)),
                    "case_closed": eddie_case_closed,
                },
                "collected_count": eddie_collected_count,
                "total_count": len(EDDIE_WINTER_TAPES),
                "is_complete": (eddie_collected_count == len(EDDIE_WINTER_TAPES)),
                "case_closed": eddie_case_closed,
            }

            live_comps = self.companions_by_char.get(char_name, {})
            COMPANION_CELL_NAMES = {
                0x00003C: "Commonwealth",
                0x000F94: "Diamond City",
                0x054BD5: "Goodneighbor",
                0x001E65: "Publick Occurrences (Diamond City)",
                0x001E47: "Valentine Detective Agency (Diamond City)",
                0x07BEF3: "Vault 114",
                0x02263E: "The Third Rail (Goodneighbor)",
                0x0225EF: "Old State House (Goodneighbor)",
                0x01FA25: "Cambridge Police Station",
                0x05C92E: "The Prydwen",
                0x02A728: "Vault 81",
                0x0A9B62: "Vault 81 (Entry)",
                0x05226E: "Secret Vault 81",
                0x01FBA6: "Combat Zone",
                0x017E4D: "Trinity Tower",
                0x092B21: "Railroad HQ (Old North Church)",
                0x02A199: "The Institute",
            }
            companions_items = []
            comp_unlocked_count = 0
            for comp in COMPANION_PERKS:
                cid = comp["id"]
                c_live = live_comps.get(cid, {})
                manual_unlocked = (cid in collected_ids)
                unlocked = bool(c_live.get("unlocked", False)) or manual_unlocked
                aff = float(c_live.get("affinity", 0.0))
                if unlocked and aff < 1000.0:
                    aff = 1000.0
                if unlocked:
                    comp_unlocked_count += 1
                if unlocked or aff >= 1000.0:
                    tier = "Maxed (Perk Unlocked)" if unlocked else "Maxed (Talk to companion!)"
                elif aff >= 750.0:
                    tier = "Idolized"
                elif aff >= 500.0:
                    tier = "Admired"
                elif aff >= 250.0:
                    tier = "Liked"
                else:
                    tier = "Neutral"

                # Resolve Current Location from live .fos ACHR coordinates
                c_pos = c_live.get("pos")
                curr_loc = "At Pickup Location" if comp.get("perk_fid") is not None else "Manual / DLC (not auto-tracked)"
                curr_coords = None
                if c_pos:
                    cfid = c_pos.get("cell_fid")
                    cx, cy = c_pos.get("x"), c_pos.get("y")
                    if cfid == 0x00003C and cx is not None and cy is not None:
                        curr_coords = {"x": cx, "y": cy}
                        if px is not None and py is not None and math.hypot(cx - px, cy - py) < 1500.0:
                            curr_loc = "Following you (Commonwealth)"
                        else:
                            best_s, best_sd = None, 6500.0
                            for s in PA_AND_SETTLEMENTS.get("settlements", []):
                                d_s = math.hypot(cx - s["x"], cy - s["y"])
                                if d_s < best_sd:
                                    best_sd = d_s
                                    best_s = s["name"]
                            if best_s:
                                curr_loc = f"{best_s} (Settlement)"
                            else:
                                best_m, best_md = None, 999999.0
                                for m in ALL_MAP_MARKERS:
                                    d_m = math.hypot(cx - m["x"], cy - m["y"])
                                    if d_m < best_md:
                                        best_md = d_m
                                        best_m = m["name"]
                                curr_loc = f"Near {best_m}" if best_m else "Commonwealth Exterior"
                    elif cfid in COMPANION_CELL_NAMES:
                        curr_loc = COMPANION_CELL_NAMES[cfid]
                    else:
                        curr_loc = "Inside an interior (with you or last visited)"

                companions_items.append({
                    "id": cid,
                    "companion": comp["companion"],
                    "perk_name": comp["perk_name"],
                    "effect": comp["effect"],
                    "likes": comp["likes"],
                    "dislikes": comp["dislikes"],
                    "location": comp["location"],
                    "current_location": curr_loc,
                    "current_coords": curr_coords,
                    "quest_note": comp.get("quest_note"),
                    "dlc": comp.get("dlc"),
                    "affinity": round(aff, 1),
                    "percent": int(round(min(100.0, (aff / 1000.0) * 100.0))),
                    "tier": tier,
                    "unlocked": unlocked,
                    "auto_tracked": (comp.get("perk_fid") is not None),
                })

            companions_out = {
                "items": companions_items,
                "unlocked_count": comp_unlocked_count,
                "total_count": len(COMPANION_PERKS),
            }

            # Build Perk Guide & Hidden Unlocks data (live ranks & Base S.P.E.C.I.A.L. from .fos save)
            player_perks_live = ob_live.get("player_perks") or {}
            player_special_live = ob_live.get("player_special") or {}
            perks_guide_items = []
            perks_unlocked_count = 0
            perks_available_now_count = 0
            perks_stat_locked_count = 0
            perks_unlocked_ranks = 0
            perks_total_ranks = 0
            for pk in PERK_GUIDE_DATA:
                cur_rank = int(player_perks_live.get(pk["id"], 0))
                max_rank = int(pk["max_rank"])
                sp_stat = player_special_live.get(pk["special"])
                req_val = int(pk["req"])
                missing_pts = max(0, req_val - sp_stat) if sp_stat is not None else 0
                eligible = (cur_rank > 0) or (sp_stat is None) or (sp_stat >= req_val)
                perks_total_ranks += max_rank
                perks_unlocked_ranks += min(cur_rank, max_rank)
                if cur_rank > 0:
                    perks_unlocked_count += 1
                elif eligible:
                    perks_available_now_count += 1
                else:
                    perks_stat_locked_count += 1
                perks_guide_items.append({
                    "id": pk["id"],
                    "name": pk["name"],
                    "special": pk["special"],
                    "req": req_val,
                    "player_stat": sp_stat,
                    "eligible": eligible,
                    "missing_points": missing_pts,
                    "max_rank": max_rank,
                    "current_rank": cur_rank,
                    "tags": pk["tags"],
                    "official": pk["official"],
                    "hidden_unlocks": pk["hidden_unlocks"],
                })
            perks_guide_out = {
                "items": perks_guide_items,
                "special": player_special_live,
                "unlocked_perks": perks_unlocked_count,
                "available_now_perks": perks_available_now_count,
                "stat_locked_perks": perks_stat_locked_count,
                "total_perks": len(PERK_GUIDE_DATA),
                "unlocked_ranks": perks_unlocked_ranks,
                "total_ranks": perks_total_ranks,
            }

            # Build Overdue Books & Book Return Terminals data
            ob_groups_out = []
            ob_col_total = 0
            ob_total_books = 0
            ob_collected_ids = []
            for grp in OVERDUE_BOOK_GROUPS:
                dist_m = None
                direction = None
                gx, gy = grp.get("x"), grp.get("y")
                if px is not None and py is not None and gx is not None and gy is not None:
                    dx = gx - px
                    dy = gy - py
                    dist_m = int(round(math.hypot(dx, dy) / 70.0))
                    direction = compass_direction(dx, dy)
                books_out = []
                g_col = 0
                for bk in grp["books"]:
                    is_col = (bk["id"] in collected_tape_set)
                    if is_col:
                        g_col += 1
                        ob_collected_ids.append(bk["id"])
                    books_out.append({**bk, "collected": is_col})
                g_tot = len(books_out)
                ob_col_total += g_col
                ob_total_books += g_tot
                ob_groups_out.append({
                    **grp,
                    "books": books_out,
                    "collected_count": g_col,
                    "total_count": g_tot,
                    "remaining_count": g_tot - g_col,
                    "dist_m": dist_m,
                    "direction": direction,
                })
            ob_groups_out.sort(
                key=lambda x: (
                    x["remaining_count"] == 0,
                    x["dist_m"] is None,
                    x["dist_m"] if x["dist_m"] is not None else 999999,
                    x["name"],
                )
            )

            ob_machines_out = []
            for m in BOOK_RETURN_MACHINES:
                dist_m = None
                direction = None
                mx, my = m.get("x"), m.get("y")
                if px is not None and py is not None and mx is not None and my is not None:
                    dx = mx - px
                    dy = my - py
                    dist_m = int(round(math.hypot(dx, dy) / 70.0))
                    direction = compass_direction(dx, dy)
                ob_machines_out.append({
                    **m,
                    "dist_m": dist_m,
                    "direction": direction,
                })
            ob_machines_out.sort(
                key=lambda x: (
                    x["dist_m"] is None,
                    x["dist_m"] if x["dist_m"] is not None else 999999,
                    x["name"],
                )
            )

            overdue_books_out = {
                "groups": ob_groups_out,
                "machines": ob_machines_out,
                "prize_pool": BOOK_RETURN_PRIZE_POOL,
                "tokens_per_book": TOKENS_PER_BOOK,
                "xp_per_return": XP_PER_RETURN,
                "collected_count": ob_col_total,
                "total_count": ob_total_books,
                "collected_ids": ob_collected_ids,
                "held_books": ob_live.get("held_books", 0),
                "held_tokens": ob_live.get("held_tokens"),
                "terminal_token_count": ob_live.get("terminal_token_count"),
                "total_returned": ob_live.get("total_returned"),
            }

            # Build Comprehensive Quest Tracker data
            installed_plugins: set[str] | None = None
            if ob_live.get("loaded_plugins"):
                installed_plugins = set(ob_live["loaded_plugins"])
            else:
                for cand_dir in (
                    Path(r"C:\Program Files (x86)\Steam\steamapps\common\Fallout 4\Data"),
                    Path(r"C:\Program Files\Steam\steamapps\common\Fallout 4\Data"),
                    Path(r"C:\Program Files (x86)\GOG Galaxy\Games\Fallout 4\Data"),
                    Path(r"C:\GOG Games\Fallout 4\Data"),
                ):
                    if cand_dir.is_dir():
                        installed_plugins = {
                            p.name.lower()
                            for pat in ("*.esm", "*.esl", "*.esp")
                            for p in cand_dir.glob(pat)
                        }
                        break

            addon_requirements = {
                "dlcrobot.esm": "Requires Automatron DLC (DLCRobot.esm)",
                "dlccoast.esm": "Requires Far Harbor DLC (DLCCoast.esm)",
                "dlcworkshop03.esm": "Requires Vault-Tec Workshop DLC (DLCworkshop03.esm)",
                "dlcnukaworld.esm": "Requires Nuka-World DLC (DLCNukaWorld.esm)",
                "ccbgsfo4115-x02.esl": "Requires Next-Gen Update (Apr 2024) or Creation Club 'X-02 Power Armor'",
                "ccotmfo4001-remnants.esl": "Requires Next-Gen Update (Apr 2024) — Enclave Remnants",
                "ccbgsfo4044-hellfirepowerarmor.esl": "Requires Next-Gen Update (Apr 2024) or Creation Club 'Hellfire Power Armor'",
                "ccbgsfo4046-tescan.esl": "Requires Next-Gen Update (Apr 2024) or Creation Club 'Tesla Cannon'",
                "ccbgsfo4116-heavyflamer.esl": "Requires Next-Gen Update (Apr 2024) or Creation Club 'Heavy Incinerator'",
                "ccsbjfo4003-grenade.esl": "Requires Next-Gen Update (Apr 2024) or Creation Club 'Makeshift Weapon Pack'",
                "ccfsvfo4007-halloween.esl": "Requires Next-Gen Update (Apr 2024) or Creation Club 'Halloween Workshop Pack'",
            }

            quests_items_out = []
            missing_addons = []
            qt_completed = 0
            qt_active = 0
            qt_failed = 0
            cat_stats: dict[str, dict[str, int]] = {}
            for cat in QUEST_CATEGORIES:
                cat_stats[cat["id"]] = {"completed": 0, "active": 0, "failed": 0, "total": 0}

            for idx, q in enumerate(ALL_QUESTS):
                q_esm_l = q["esm"].lower()
                if installed_plugins is not None and q_esm_l != "fallout4.esm" and q_esm_l not in installed_plugins:
                    missing_addons.append({
                        "id": q["id"],
                        "name": q["name"],
                        "esm": q["esm"],
                        "requirement": addon_requirements.get(q_esm_l, f"Requires plugin {q['esm']}"),
                    })
                    continue

                fids_to_check = [q["fid"], *q.get("alt_fids", [])]
                st = _resolve_quest_status(q["esm"], fids_to_check, q["id"])
                if st == "completed":
                    qt_completed += 1
                elif st == "active":
                    qt_active += 1
                elif st == "failed":
                    qt_failed += 1

                cid = q["category"]
                if cid in cat_stats:
                    cat_stats[cid]["total"] += 1
                    if st in ("completed", "active", "failed"):
                        cat_stats[cid][st] += 1
                cat_stats["ALL"]["total"] += 1
                if st in ("completed", "active", "failed"):
                    cat_stats["ALL"][st] += 1

                q_dist = None
                q_dir = None
                if q.get("x") is not None and q.get("y") is not None and px is not None and py is not None:
                    q_dx = q["x"] - px
                    q_dy = q["y"] - py
                    q_dist = int(round(math.hypot(q_dx, q_dy) / 70.0))
                    q_dir = compass_direction(q_dx, q_dy)

                quests_items_out.append({
                    **q,
                    "order_idx": idx,
                    "status": st,
                    "toggle_id": f"quest_{q['id']}",
                    "manual_completed": f"quest_{q['id']}" in collected_tape_set,
                    "dist_m": q_dist,
                    "direction": q_dir,
                })

            qt_categories_out = [
                {
                    **cat,
                    **(cat_stats.get(cat["id"], {"completed": 0, "active": 0, "failed": 0, "total": 0})),
                }
                for cat in QUEST_CATEGORIES
            ]

            quests_tracker_out = {
                "categories": qt_categories_out,
                "items": quests_items_out,
                "missing_addons": missing_addons,
                "live_misc_quests": ob_live.get("live_misc_quests", {"misc": [], "radiant": []}),
                "completed_count": qt_completed,
                "active_count": qt_active,
                "failed_count": qt_failed,
                "total_count": len(quests_items_out),
            }

            # Build exterior Caps Stashes data (live looted status from .fos save)
            looted_caps_set = set(ob_live.get("looted_caps_stashes") or [])
            caps_stashes_items = []
            caps_collected_cnt = 0
            for cs in CAPS_STASHES_EXTERIOR:
                is_col = cs["refr_fid"] in looted_caps_set
                if is_col:
                    caps_collected_cnt += 1
                dist_m = None
                direction = None
                if px is not None and py is not None:
                    dx = cs["x"] - px
                    dy = cs["y"] - py
                    dist_m = int(round(math.hypot(dx, dy) / 70.0))
                    direction = compass_direction(dx, dy)
                caps_stashes_items.append({
                    **cs,
                    "collected": is_col,
                    "dist_m": dist_m,
                    "direction": direction,
                })
            caps_stashes_out = {
                "items": caps_stashes_items,
                "collected_count": caps_collected_cnt,
                "total_count": len(caps_stashes_items),
            }

            # Build exterior Commonwealth locks & terminals (live unlocked status from .fos save)
            ext_unlocked_set = set(self.unlocked_by_char.get(char_name, []))
            exterior_locks_out = [
                {
                    **elk,
                    "unlocked": elk["refr_fid"] in ext_unlocked_set,
                }
                for elk in EXTERIOR_LOCKS
            ]

            exterior_collectibles_out = [
                {
                    **ec,
                    "collected": ec["id"] in collected_tape_set,
                }
                for ec in EXTERIOR_COLLECTIBLES
            ]

            def _build_dlc_pois(marker_list, region_label, is_active_ws):
                out = []
                for m in marker_list:
                    rfid = m.get("refr_fid", 0)
                    m_name = m["name"].strip()
                    d_m, d_dir = None, None
                    if is_active_ws and px is not None and py is not None:
                        dx = m["x"] - px
                        dy = m["y"] - py
                        d_m = int(round(math.hypot(dx, dy) / 70.0))
                        d_dir = compass_direction(dx, dy)
                    matched_loc = match_location(m_name, "")
                    if matched_loc:
                        _rl = (matched_loc.get("region") or "").lower()
                        if ("far harbor" in region_label.lower() and "far harbor" not in _rl) or ("nuka-world" in region_label.lower() and "nuka-world" not in _rl):
                            matched_loc = None
                    loc_items = []
                    if matched_loc:
                        for it in matched_loc.get("items", []):
                            loc_items.append({**it, "collected": (it["id"] in collected_ids)})
                    loc_meta = LOCATIONS_META.get(matched_loc["id"], {}) if matched_loc else {}
                    dlc_lore = ALL_POI_LORE.get(str(rfid), {}) if rfid >= 0x01000000 else {}
                    out.append({
                        "id": matched_loc["id"] if matched_loc else f"poi_{rfid}",
                        "quest_advisor": evaluate_dungeon_decision(matched_loc["id"] if matched_loc else f"poi_{rfid}", m_name, user_quests),
                        "refr_fid": rfid,
                        "name": m_name,
                        "category": region_label,
                        "threat": loc_meta.get("threat") or dlc_lore.get("threat", "Moderate"),
                        "enemies": loc_meta.get("enemies") or dlc_lore.get("enemies", "Unknown"),
                        "lore": loc_meta.get("lore") or dlc_lore.get("lore", ""),
                        "coords": {"x": m["x"], "y": m["y"]},
                        "dist_m": d_m,
                        "direction": d_dir,
                        "type": m.get("type", 0),
                        "has_collectibles": bool(loc_items),
                        "items": loc_items,
                        "locks": [],
                        "remaining_count": sum(1 for it in loc_items if not it["collected"]),
                        "locked_count": 0,
                    })
                out.sort(key=lambda x: (x["dist_m"] is None, x["dist_m"] if x["dist_m"] is not None else 999999, x["name"]))
                return out

            farharbor_pois_out = all_pois_out if in_farharbor else _build_dlc_pois(FARHARBOR_MAP_MARKERS, "The Island (Far Harbor)", False)
            nukaworld_pois_out = all_pois_out if in_nukaworld else _build_dlc_pois(NUKAWORLD_MAP_MARKERS, "Nuka-World", False)
            collected_dlc_book_lows = {
                ITEM_FORMIDS[iid]["book_fid"] & 0xFFFFFF
                for iid in collected_ids
                if iid in ITEM_FORMIDS and ITEM_FORMIDS[iid].get("book_fid")
            }
            collected_dlc_refr_lows = {
                ITEM_FORMIDS[iid]["refr_fid"] & 0xFFFFFF
                for iid in collected_ids
                if iid in ITEM_FORMIDS and ITEM_FORMIDS[iid].get("refr_fid")
            }
            dlc_book_low_to_id = {
                ITEM_FORMIDS[iid]["book_fid"] & 0xFFFFFF: iid
                for iid in ITEM_FORMIDS
                if iid.startswith(("mag_islander_", "mag_scav_")) and ITEM_FORMIDS[iid].get("book_fid")
            }
            dlc_refr_low_to_id = {
                ITEM_FORMIDS[iid]["refr_fid"] & 0xFFFFFF: iid
                for iid in ITEM_FORMIDS
                if iid.startswith(("mag_islander_", "mag_scav_")) and ITEM_FORMIDS[iid].get("refr_fid")
            }
            dlc_refr_low_to_id.setdefault(342131, "mag_scav_3")  # SCAV! (Fun House)
            dlc_refr_low_to_id.setdefault(342146, "mag_scav_4")  # SCAV! (Grandchester Mystery Mansion)

            def _attach_dlc_mag_id(entry):
                b_low = entry.get("book_low24")
                if b_low is None and entry.get("book_fid"):
                    b_low = entry["book_fid"] & 0xFFFFFF
                r_low = entry.get("low24")
                if r_low is None and entry.get("refr_fid"):
                    r_low = entry["refr_fid"] & 0xFFFFFF
                iid = dlc_book_low_to_id.get(b_low) or dlc_refr_low_to_id.get(r_low)
                if iid and not entry.get("item_id"):
                    return {**entry, "item_id": iid}
                return entry

            farharbor_extras_out = {
                "power_armors": [
                    {**p, "claimed": (p["refr_fid"] in claimed_pa_set)}
                    for p in FARHARBOR_EXTRAS.get("power_armors", [])
                    if p["refr_fid"] not in claimed_pa_set
                ],
                "almanacs": [
                    _attach_dlc_mag_id(a) for a in FARHARBOR_EXTRAS.get("almanacs", [])
                    if (a.get("book_low24") not in collected_dlc_book_lows)
                    and (a.get("low24") not in collected_dlc_refr_lows)
                    and (_attach_dlc_mag_id(a).get("item_id") not in collected_ids)
                ],
                "locks": [
                    lk for lk in FARHARBOR_EXTRAS.get("locks", [])
                    if lk["refr_fid"] not in ext_unlocked_set
                ],
            }
            nukaworld_extras_out = {
                "power_armors": [
                    {**p, "claimed": (p["refr_fid"] in claimed_pa_set)}
                    for p in NUKAWORLD_EXTRAS.get("power_armors", [])
                    if p["refr_fid"] not in claimed_pa_set
                ],
                "scav_magazines": [
                    _attach_dlc_mag_id(m) for m in NUKAWORLD_EXTRAS.get("scav_magazines", [])
                    if ((m.get("book_low24") if m.get("book_low24") is not None else ((m["book_fid"] & 0xFFFFFF) if m.get("book_fid") else None)) not in collected_dlc_book_lows)
                    and (m.get("low24") not in collected_dlc_refr_lows)
                    and (_attach_dlc_mag_id(m).get("item_id") not in collected_ids)
                ],
                "locks": [
                    lk for lk in NUKAWORLD_EXTRAS.get("locks", [])
                    if lk["refr_fid"] not in ext_unlocked_set
                ],
                "star_cores": [
                    sc for sc in NUKAWORLD_EXTRAS.get("star_cores", [])
                    if sc.get("low24") not in ext_unlocked_set and sc.get("item_id") not in collected_ids
                ],
                "hidden_cappys": [
                    cp for cp in NUKAWORLD_EXTRAS.get("hidden_cappys", [])
                    if cp.get("low24") not in ext_unlocked_set and cp.get("item_id") not in collected_ids
                ],
                "recipes": [
                    rc for rc in NUKAWORLD_EXTRAS.get("recipes", [])
                    if rc.get("low24") not in ext_unlocked_set
                ],
                "park_territories": [
                    {
                        "key": pk,
                        "name": pname,
                        "gang_id": (gid := int((self.overdue_by_char.get(char_name) or {}).get("nuka_parks", {}).get(pk, 0))),
                        "gang_name": {0: "Unclaimed", 1: "Disciples", 2: "Operators", 3: "The Pack"}.get(gid, "Unclaimed"),
                        "color": {0: "#9aa8a0", 1: "#ff5c5c", 2: "#5ce1e6", 3: "#ffb82b"}.get(gid, "#9aa8a0"),
                        "x": px_park,
                        "y": py_park,
                    }
                    for pk, pname, px_park, py_park in (
                        ("safari", "Safari Adventure", -1899.5, 37960.1),
                        ("bottling", "World of Refreshment", 10493.8, 23506.7),
                        ("galactic", "Galactic Zone", -15265.0, -2598.1),
                        ("dryrock", "Dry Rock Gulch", -14666.2, 18836.5),
                        ("kiddie", "Kiddie Kingdom", 11600.0, 10585.3),
                    )
                ],
            }

            comp_status = companion_client.get_status()
            active_cell_id = comp_status.get("active_cell_id") or ""
            return {
                "server_start_time": SERVER_START_TIME,
                "lan_ip": get_lan_ip(),
                "port": PORT,
                "latest_save": self.latest_save,
                "live_player": self.live_player_info,
                "player_coords": {"x": px, "y": py} if px is not None else None,
                "interior_coords": self.last_interior_coords,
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
                "farharbor_pois": farharbor_pois_out,
                "nukaworld_pois": nukaworld_pois_out,
                "farharbor_extras": farharbor_extras_out,
                "nukaworld_extras": nukaworld_extras_out,
                "power_armors": power_armors_out,
                "settlements": settlements_out,
                "facility_catalog": list(WORKSHOP_FACILITY_BY_KIND.values()),
                "unmarked_secrets": unmarked_secrets_out,
                "freedom_trail": FREEDOM_TRAIL_DATA,
                "caps_stashes": caps_stashes_out,
                "exterior_locks": exterior_locks_out,
                "exterior_collectibles": exterior_collectibles_out,
                "factions": factions_out,
                "peace_guide": PEACE_ENDING_GUIDE,
                "nuka_factions": nuka_factions_out,
                "nuka_lockout_guide": NUKA_WORLD_LOCKOUT_GUIDE,
                "farharbor_factions": farharbor_factions_out,
                "farharbor_lockout_guide": FAR_HARBOR_LOCKOUT_GUIDE,
                "automatron_factions": automatron_factions_out,
                "automatron_guide": AUTOMATRON_GUIDE,
                "eddie_winter": eddie_winter_out,
                "companions": companions_out,
                "perks_guide": perks_guide_out,
                "overdue_books": overdue_books_out,
                "quests_tracker": quests_tracker_out,
                "collected_ids": sorted(collected_tape_set),
                "floorplans": DUNGEON_FLOORPLANS,
                "active_interior_markers": self._get_enriched_interior_markers_locked(active_cell_id, char_name),
                "interior_marker_counts": self.get_interior_marker_counts(char_name),
                "companion": comp_status,
            }


HTML_PAGE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, maximum-scale=1, user-scalable=no">
<meta name="theme-color" content="#071607">
<meta name="apple-mobile-web-app-capable" content="yes">
<title>Wasteland Scanner — Tactical Radar &amp; Live Automap</title>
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
    max-width: 96%;
    width: 96%;
    margin: 0 auto;
    padding: 14px 18px;
    box-sizing: border-box;
  }
  @media (min-width: 1440px) {
    .container {
      max-width: 1560px;
    }
  }
  @media (min-width: 1800px) {
    .container {
      max-width: 1760px;
    }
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
    background: var(--pip-green) !important;
    color: #031004 !important;
    border-color: var(--pip-green) !important;
    box-shadow: 0 0 15px rgba(34, 255, 85, 0.7);
    text-shadow: none !important;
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
    cursor: pointer;
    user-select: none;
  }
  .panel-title:hover {
    color: #ffffff;
  }
  .panel-chevron {
    display: inline-block;
    font-size: 0.85rem;
    margin-right: 6px;
    color: var(--pip-green);
    transition: transform 0.15s ease;
  }
  .panel.collapsed {
    padding-bottom: 10px;
  }
  .panel.collapsed > :not(.panel-title) {
    display: none !important;
  }
  .panel.collapsed .panel-title {
    margin-bottom: 0;
    border-bottom: none;
    padding-bottom: 0;
  }
  .panel.collapsed .panel-chevron {
    transform: rotate(-90deg);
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

  /* Faction Questlines & Cutoff Radar Styles */
  .tier-badge {
    display: inline-block;
    font-size: 0.68rem;
    font-weight: bold;
    padding: 2px 7px;
    border-radius: 3px;
    letter-spacing: 0.5px;
    text-transform: uppercase;
  }
  .tier-safe {
    background: rgba(34, 255, 85, 0.16);
    border: 1px solid var(--pip-green-dim);
    color: var(--pip-green);
  }
  .tier-caution {
    background: rgba(255, 184, 43, 0.2);
    border: 1px solid var(--pip-amber);
    color: var(--pip-amber);
    font-weight: bold;
  }
  .tier-danger {
    background: rgba(255, 60, 60, 0.24);
    border: 1px solid var(--pip-red);
    color: #ff9e9e;
    font-weight: bold;
  }
  .tier-endgame {
    background: rgba(196, 102, 255, 0.2);
    border: 1px solid #c466ff;
    color: #e5b8ff;
  }
  .quest-node {
    background: rgba(10, 22, 13, 0.7);
    border: 1px solid var(--pip-green-dim);
    border-radius: 5px;
    padding: 9px 11px;
    margin-bottom: 8px;
    transition: all 0.2s ease;
  }
  .quest-node.active {
    border-color: var(--pip-amber);
    background: rgba(42, 32, 8, 0.82);
    box-shadow: 0 0 10px rgba(255, 184, 43, 0.35);
  }
  .quest-node.completed {
    opacity: 0.72;
    border-color: rgba(34, 255, 85, 0.35);
  }
  .warning-box {
    background: rgba(255, 50, 50, 0.18);
    border-left: 3px solid var(--pip-red);
    padding: 7px 10px;
    margin-top: 6px;
    border-radius: 3px;
    font-size: 0.79rem;
    line-height: 1.4;
    color: #ffb8b8;
  }

  /* Dungeon Floorplan Modal */
  .floorplan-modal-backdrop {
    position: fixed;
    top: 0; left: 0; right: 0; bottom: 0;
    background: rgba(2, 8, 4, 0.88);
    backdrop-filter: blur(5px);
    z-index: 9999;
    display: none;
    align-items: center;
    justify-content: center;
    padding: 14px;
  }
  .floorplan-modal-dialog {
    background: #041206;
    border: 2px solid var(--pip-green);
    border-radius: 8px;
    max-width: 960px;
    width: 100%;
    max-height: 92vh;
    display: flex;
    flex-direction: column;
    box-shadow: 0 0 32px rgba(34, 255, 85, 0.35);
    overflow: hidden;
  }
  .floorplan-header {
    padding: 12px 16px;
    background: rgba(8, 28, 12, 0.96);
    border-bottom: 1.5px solid var(--pip-green);
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 10px;
  }
  .floorplan-body {
    padding: 16px;
    overflow-y: auto;
    flex: 1;
  }
  .floorplan-svg-wrap {
    width: 100%;
    border: 1.5px solid var(--pip-green-dim);
    border-radius: 6px;
    overflow: hidden;
    background: #041206;
    box-shadow: inset 0 0 20px rgba(0, 0, 0, 0.8);
    margin-bottom: 14px;
  }
  .floorplan-svg-wrap svg {
    display: block;
    width: 100%;
    height: auto;
  }

  .map-mode-bar {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 8px;
    flex-wrap: wrap;
    margin-bottom: 8px;
    padding: 6px 10px;
    background: rgba(3, 16, 7, 0.75);
    border: 1px solid var(--pip-green-dim);
    border-radius: 5px;
  }
  .map-mode-btns {
    display: flex;
    gap: 6px;
    align-items: center;
    flex-wrap: wrap;
  }
  .map-mode-btn {
    padding: 6px 14px;
    font-size: 0.82rem;
    font-weight: bold;
    cursor: pointer;
    border: 1.5px solid var(--pip-green-dim);
    background: rgba(0, 0, 0, 0.5);
    color: var(--pip-green);
    border-radius: 4px;
    transition: all 0.15s ease;
  }
  .map-mode-btn.armed {
    background: var(--pip-green) !important;
    color: #031005 !important;
    border-color: var(--pip-green) !important;
    box-shadow: 0 0 10px rgba(34, 255, 85, 0.4);
    text-shadow: none !important;
  }
  .companion-badge {
    font-size: 0.76rem;
    padding: 4px 10px;
    border-radius: 4px;
    background: rgba(0, 0, 0, 0.65);
    border: 1px solid #444;
    color: #aaa;
    display: flex;
    align-items: center;
    gap: 7px;
  }
  .companion-dot {
    display: inline-block;
    width: 8px;
    height: 8px;
    border-radius: 50%;
    background: #777;
    transition: all 0.3s ease;
  }
  .companion-dot.online {
    background: #22ff55;
    box-shadow: 0 0 8px #22ff55;
  }
  .live-indicator-dot {
    display: inline-block;
    width: 9px;
    height: 9px;
    border-radius: 50%;
    background: #22ff55;
    box-shadow: 0 0 8px #22ff55;
    animation: livePulse 1.4s infinite ease-in-out;
  }
  @keyframes livePulse {
    0%, 100% { opacity: 0.4; transform: scale(0.9); }
    50% { opacity: 1.0; transform: scale(1.15); }
  }

  /* Voice Alert Switch & Controls */
  .voice-badge-btn {
    padding: 6px 12px;
    font-size: 0.80rem;
    font-weight: bold;
    border-radius: 4px;
    cursor: pointer;
    font-family: Consolas, monospace;
    display: inline-flex;
    align-items: center;
    gap: 6px;
    transition: all 0.15s ease;
  }
  .voice-badge-btn.on {
    background: rgba(34, 255, 85, 0.22);
    border: 1.5px solid var(--pip-green);
    color: var(--pip-green);
    box-shadow: 0 0 10px rgba(34, 255, 85, 0.35);
  }
  .voice-badge-btn.off {
    background: rgba(45, 12, 12, 0.88);
    border: 1.5px solid var(--pip-red);
    color: #ff9494;
    box-shadow: 0 0 8px rgba(255, 92, 92, 0.25);
  }
  .voice-control-card {
    background: rgba(4, 18, 8, 0.85);
    border: 1.5px solid var(--pip-green-dim);
    border-radius: 6px;
    padding: 10px 14px;
    display: flex;
    flex-direction: column;
    gap: 8px;
    transition: all 0.2s ease;
  }
  .voice-control-card.muted {
    border-color: rgba(255, 92, 92, 0.45);
    background: rgba(22, 6, 6, 0.85);
  }
  .pip-legal-footer {
    max-width: 1220px;
    margin: 18px auto 24px auto;
    padding: 12px 16px;
    border-top: 1px solid rgba(34, 255, 85, 0.35);
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 10px;
    font-size: 0.78rem;
    color: #88cc99;
    background: rgba(4, 15, 6, 0.72);
    border-radius: 6px;
  }
  dialog.legal-dialog {
    margin: auto;
    padding: 0;
    width: min(860px, 92vw);
    max-height: 86vh;
    background: #061409;
    color: #d8ffe0;
    border: 2px solid var(--pip-green);
    border-radius: 8px;
    box-shadow: 0 0 28px rgba(34, 255, 85, 0.35);
    font-family: Consolas, monospace;
  }
  dialog.legal-dialog[open] {
    display: flex;
    flex-direction: column;
  }
  dialog.legal-dialog:modal {
    overscroll-behavior: contain;
  }
  dialog.legal-dialog::backdrop {
    overflow: hidden;
    overscroll-behavior: contain;
    background: rgba(0, 8, 2, 0.78);
    backdrop-filter: blur(2px);
  }

</style>
</head>
<body>

<header>
  <div class="brand">
    <span style="font-size:1.5rem;">☢️</span>
    <div>
      <h1>Wasteland Scanner &bull; Live Tactical Radar &amp; Field Guide</h1>
      <div id="charStatus" style="font-size:0.8rem; color:#9effb5;">Connecting to Commonwealth...</div>
    </div>
  </div>
  <div style="display:flex; align-items:center; gap:10px; flex-wrap:wrap;">
    <button id="headerVoiceToggle" class="voice-badge-btn off" onclick="toggleVoiceAlerts()" title="Click to Toggle Dungeon Voice Alerts On/Off">
      <span id="headerVoiceIcon">🔇</span>
      <span id="headerVoiceText">Voice: MUTED</span>
    </button>
    <div class="status-pill" id="saveStatus">Waiting for save file...</div>
  </div>
</header>

<div class="container">

  <div class="radar-controls">
    <div id="voiceControlCard" class="voice-control-card muted">
      <button id="btnVoiceToggle" class="voice-badge-btn off" onclick="toggleVoiceAlerts()" style="width:100%; justify-content:center; padding:9px 12px; font-size:0.85rem;">
        <span id="btnVoiceIcon">🔇</span>
        <span id="btnVoiceText">Dungeon Voice: MUTED (Silent)</span>
      </button>
      <div style="display:flex; justify-content:space-between; align-items:center; gap:10px; font-size:0.76rem; color:#88e89e; flex-wrap:wrap;">
        <label style="display:flex; align-items:center; gap:5px;" title="Set speech volume">
          <span>Vol:</span>
          <input type="range" id="voiceVolSlider" min="0.05" max="1.0" step="0.05" value="0.30" style="width:70px; accent-color:var(--pip-green); cursor:pointer;" oninput="updateVoiceVolume(this.value)">
          <span id="voiceVolDisplay" style="color:#ffffff; font-weight:bold; min-width:30px;">30%</span>
        </label>
        <label style="display:flex; align-items:center; gap:5px; cursor:pointer;" title="Play only the subtle electronic alert chime when entering locations, without speech">
          <input type="checkbox" id="chkChimeOnly" onchange="toggleChimeOnly(this.checked)">
          <span>Beep/Chime Only (No Speech)</span>
        </label>
        <label style="display:flex; align-items:center; gap:5px; cursor:pointer;" title="Play a musical fanfare when collecting Bobbleheads, Magazines, Eddie Winter Tapes, Star Cores, Cappys, or Companion Perks">
          <input type="checkbox" id="chkFanfare" checked onchange="toggleFanfare(this.checked)">
          <span>🎉 Collectible Fanfare</span>
        </label>
      </div>
    </div>
    <button class="amber" onclick="simulateAlert()">
      ⚡ Test Dungeon Alert
    </button>
    <button onclick="testNextFanfare()" style="border-color:#ffd700; color:#fff0a6; background:rgba(255,215,0,0.14); font-weight:bold;">
      🎉 Test Fanfare
    </button>
    <button id="btnFactionToggle" class="amber" style="font-weight:bold; border-color:#e5b8ff; color:#f0d4ff;" onclick="toggleFactionGuide()">
      ⚔️ Faction Quests & Cutoffs
    </button>
    <button id="btnFarHarborFactionJump" class="amber" style="font-weight:bold; border-color:#7ce0ff; color:#d8f6ff;" onclick="openFactionTheater('farharbor')">
      🌫️ Far Harbor Cutoffs
    </button>
    <button id="btnNukaFactionJump" class="amber" style="font-weight:bold; border-color:#ff9e64; color:#ffe0cc;" onclick="openFactionTheater('nukaworld')">
      🎡 Nuka-World Cutoffs
    </button>
    <button onclick="jumpToTab('tabQuests', 'quests_tracker')" style="border-color:#5ce1e6; color:#d0f8ff; background:rgba(92,225,230,0.16); font-weight:bold;">
      📜 Quest Tracker
    </button>
    <button onclick="jumpToTab('tabCompanions', 'companions')" style="border-color:#ff79c6; color:#ffd6ee; background:rgba(255,121,198,0.16); font-weight:bold;">
      🤝 Companion Perks
    </button>
    <button onclick="jumpToTab('tabPerks', 'perks_guide')" style="border-color:#ffe066; color:#fff5cc; background:rgba(255,224,102,0.16); font-weight:bold;">
      ⭐ Perk Guide
    </button>
    <button onclick="jumpToTab('tabBobble', 'bobblehead')" style="border-color:#ffd700; color:#fff0a6; background:rgba(255,215,0,0.14); font-weight:bold;">
      🎯 Bobbleheads
    </button>
    <button onclick="jumpToTab('tabMagazines', 'magazine')" style="border-color:#00e5ff; color:#bdf7ff; background:rgba(0,229,255,0.14); font-weight:bold;">
      📚 Skill Magazines
    </button>
    <button onclick="jumpToTab('tabEddieWinter', 'eddie_winter')" style="border-color:#ffb82b; color:#ffe8b3; background:rgba(255,184,43,0.15); font-weight:bold;">
      📼 Eddie Winter Tapes
    </button>
    <button onclick="jumpToTab('tabStarCores', 'star_cores')" style="border-color:#66d9ff; color:#ccf2ff; background:rgba(102,217,255,0.14); font-weight:bold;">
      ⭐ Star Cores
    </button>
    <button onclick="jumpToTab('tabHiddenCappys', 'hidden_cappys')" style="border-color:#ff6b6b; color:#ffd6d6; background:rgba(255,107,107,0.14); font-weight:bold;">
      🤠 Hidden Cappys
    </button>
    <button onclick="jumpToTab('tabOverdueBooks', 'overdue_books')" style="border-color:#ffa94d; color:#ffe3c2; background:rgba(255,169,77,0.14); font-weight:bold;">
      📖 Overdue Books
    </button>
    <button id="btnCollapseAll" onclick="toggleAllPanels()" style="border-color:var(--pip-green); color:#d8ffe0; font-weight:bold;">
      📂 Collapse All
    </button>
  </div>

  <!-- Current / Last Entered Dungeon Alert Panel -->
  <div class="panel panel-Alert" id="activeDungeonPanel">
    <div class="panel-title">
      <span id="activeTitle">📍 CURRENT DUNGEON / SELECTED LOCATION</span>
      <span id="activeRegion" style="font-size:0.82rem; color:var(--pip-amber);"></span>
    </div>
    <div id="activeItemsContainer">Loading location details...</div>
  </div>

  
  <!-- Faction Questlines & Cutoff Radar Panel -->
  <div class="panel" id="factionGuidePanel">
    <div class="panel-title">
      <span id="factionPanelTitle">⚔️ FACTION QUESTLINES & POINT OF NO RETURN RADAR</span>
      <div style="display:flex; gap:6px; align-items:center; flex-wrap:wrap;">
        <span style="font-size:0.8rem; color:#9effb5;">Live Save Sync</span>
        <button style="padding:4px 9px; font-size:0.75rem; border-color:#5ce1e6; color:#d0f8ff;" onclick="jumpToTab('tabQuests', 'quests_tracker')">📜 Full Quest Tracker</button>
        <button style="padding:4px 9px; font-size:0.75rem;" onclick="toggleFactionGuide()">Hide Panel</button>
      </div>
    </div>

    <!-- Theater Switcher (Commonwealth vs Far Harbor vs Nuka-World DLC) -->
    <div class="filter-tabs" style="margin-bottom:10px;">
      <button id="btnTheaterCommonwealth" class="armed" onclick="setFactionTheater('commonwealth')">🏛️ Commonwealth (4 Main Factions)</button>
      <button id="btnTheaterFarHarbor" onclick="setFactionTheater('farharbor')" style="border-color:#7ce0ff; color:#d8f6ff;">🌫️ Far Harbor DLC (Town, Acadia & Children of Atom)</button>
      <button id="btnTheaterNukaWorld" onclick="setFactionTheater('nukaworld')" style="border-color:#ff9e64; color:#ffe0cc;">🎡 Nuka-World DLC (3 Raider Gangs + Open Season)</button>
      <button id="btnTheaterAutomatron" onclick="setFactionTheater('automatron')" style="border-color:#ffa94d; color:#ffe3c2;">🤖 Automatron DLC (Mechanist &amp; 3-Tape Bypass)</button>
    </div>

    <!-- Golden Rule Strategy Banner (Dynamic per Theater) -->
    <div style="background:rgba(255,184,43,0.12); border:1.5px solid var(--pip-amber); border-radius:6px; padding:12px; margin-bottom:12px;">
      <div style="display:flex; justify-content:space-between; align-items:center; gap:8px; cursor:pointer;" onclick="togglePeaceSteps()">
        <div>
          <div id="peaceGuideTitle" style="font-weight:bold; color:var(--pip-amber); font-size:0.95rem;">🕊️ The 3-Faction Peace Strategy: Keep Minutemen, Brotherhood & Railroad ALL alive!</div>
          <div id="peaceGuideRule" style="font-size:0.78rem; color:#ffd899; margin-top:2px;"></div>
        </div>
        <span id="peaceToggleIcon" style="color:var(--pip-amber); font-size:0.82rem; white-space:nowrap;">[Click to View 8 Golden Steps]</span>
      </div>
      <div id="peaceStepsContainer" style="display:none; margin-top:10px; font-size:0.84rem; line-height:1.55; color:#ffe8b3; border-top:1px dashed rgba(255,184,43,0.4); padding-top:8px;">
      </div>
    </div>

    <!-- Faction Filter Tabs (Dynamic per Theater) -->
    <div id="factionFilterTabs" class="filter-tabs" style="margin-bottom:12px;">
      <button id="btnFacAll" class="armed" onclick="setFactionView('all')">🌐 All 4 Factions</button>
      <button id="btnFacBos" onclick="setFactionView('brotherhood')">🛡️ Brotherhood of Steel</button>
      <button id="btnFacRr" onclick="setFactionView('railroad')">🚂 The Railroad</button>
      <button id="btnFacInst" onclick="setFactionView('institute')">🔬 The Institute</button>
      <button id="btnFacMin" onclick="setFactionView('minutemen')">🏛️ The Minutemen</button>
    </div>

    <!-- Faction Columns Container -->
    <div id="factionColumnsContainer" style="display:grid; grid-template-columns:repeat(auto-fit, minmax(300px, 1fr)); gap:12px;">
      Loading faction questlines...
    </div>
  </div>

  <!-- Interactive Wasteland Sector & Local Automap -->
  <div class="panel">
    <div class="panel-title">
      <span id="mapMainTitle">🗺️ WASTELAND SECTOR MAP &amp; LIVE RADAR</span>
      <div id="worldMapControls" style="display:flex; gap:6px; flex-wrap:wrap;">
        <button style="padding:5px 10px; font-size:0.78rem;" onclick="centerOnPlayer(3.2)">🎯 Center on You</button>
        <button style="padding:5px 10px; font-size:0.78rem;" onclick="zoomMap(1.35)">➕ Zoom In</button>
        <button style="padding:5px 10px; font-size:0.78rem;" onclick="zoomMap(0.74)">➖ Zoom Out</button>
        <button style="padding:5px 10px; font-size:0.78rem;" onclick="resetMapView()">🗺️ Full Map</button>
        <button style="padding:5px 10px; font-size:0.78rem; border-color:#ffb82b; color:#ffe8b3;" onclick="setMapLayerPreset('clean')" title="Turn off map clutter and show only You, Active Quests, and Bobbleheads">🧹 Clean Map</button>
        <button style="padding:5px 10px; font-size:0.78rem; border-color:#22ff55; color:#d8ffe0;" onclick="setMapLayerPreset('all')" title="Turn on all Commonwealth map layers">👁️ Show All Layers</button>
      </div>
      <div id="localMapControls" style="display:none; gap:6px; flex-wrap:wrap;">
        <button style="padding:5px 10px; font-size:0.78rem; border-color:#22ff55; color:#ffffff; background:rgba(34,255,85,0.22); cursor:pointer;" onclick="requestLiveLocalMap()">📸 Request Game Snapshot</button>
        <button style="padding:5px 10px; font-size:0.78rem; border-color:#ffb82b; color:#ffb82b; cursor:pointer;" onclick="exitToWorldMap()">🚪 Exit to Commonwealth Exterior</button>
      </div>
    </div>

    <!-- Unified Seamless Map Mode Bar -->
    <div class="map-mode-bar">
      <div class="map-mode-btns">
        <button id="btnModeWorld" class="map-mode-btn armed" onclick="if(activeWorldTheater!=='commonwealth'){setWorldTheater('commonwealth',true);}else{setMapMode('world');}">🗺️ World Map (Boston)</button>
        <button id="btnWorldTheater" class="map-mode-btn" style="border-color:#7ce0ff; color:#d8f6ff;" onclick="setWorldTheater(activeWorldTheater==='farharbor'?'commonwealth':'farharbor', true)">🌫️ Far Harbor</button>
        <button id="btnWorldNuka" class="map-mode-btn" style="border-color:#ff9e66; color:#ffd8bf;" onclick="setWorldTheater(activeWorldTheater==='nukaworld'?'commonwealth':'nukaworld', true)">🎡 Nuka-World</button>
        <button id="btnModeLocal" class="map-mode-btn" onclick="setMapMode('local')">🏢 Local Map &amp; Blueprint (Interior)</button>
        <button id="btnAutoSwitch" class="map-mode-btn armed" style="border-color:#ffb82b; color:#ffb82b;" onclick="toggleAutoSwitch()">🔄 Auto-Door Switch: ON</button>
      </div>
      <div class="companion-badge" id="companionBadge">
        <span class="companion-dot" id="companionDot"></span>
        <span id="companionText">Companion Protocol: Listening for Fallout 4 (port 27000)...</span>
      </div>
    </div>

    <!-- Dedicated Map Layer Toggles Bar -->
    <div id="worldMapLayerToggles" style="display:flex; gap:6px; flex-wrap:wrap; align-items:center; margin-bottom:8px; padding:7px 10px; background:rgba(4, 18, 8, 0.85); border:1px solid rgba(34, 255, 85, 0.32); border-radius:6px;">
      <span style="font-size:0.76rem; font-weight:bold; color:#9effb5; margin-right:2px;">🗺️ MAP LAYERS:</span>
      <button id="btnLayerBobble" class="armed" style="padding:4px 9px; font-size:0.75rem; border-color:#ffd700; color:#fff0a6;" onclick="toggleMapLayer('bobble')">🎯 Bobbleheads: ON</button>
      <button id="btnLayerCollectibles" class="armed" style="padding:4px 9px; font-size:0.75rem; border-color:#22ff55; color:#d8ffe0;" onclick="toggleMapLayer('collectibles')">📚 Mags &amp; Gear: ON</button>
      <button id="btnLayerLocks" class="armed" style="padding:4px 9px; font-size:0.75rem; border-color:#ff5c5c; color:#ffb8b8;" onclick="toggleMapLayer('locks')">🔐 Locks &amp; Terminals: ON</button>
      <button id="btnPAMarkers" class="armed" style="padding:4px 9px; font-size:0.75rem; border-color:#c466ff; color:#e9c7ff;" onclick="togglePAMapMarkers()">🛡️ Power Armors: ON</button>
      <button id="btnUnmarkedSecrets" class="armed" style="padding:4px 9px; font-size:0.75rem; border-color:#00e5ff; color:#b3f7ff;" onclick="toggleUnmarkedSecrets()">👁️ Unmarked Secrets: ON</button>
      <button id="btnCapsStashes" class="armed" style="padding:4px 9px; font-size:0.75rem; border-color:#ffd700; color:#fff2a6;" onclick="toggleMapLayer('caps_stashes')">🪙 Caps Stashes: ON</button>
      <button id="btnFreedomTrail" class="armed" style="padding:4px 9px; font-size:0.75rem; border-color:#ff4d4d; color:#ffc2c2;" onclick="toggleMapLayer('freedom_trail')">🧱 Freedom Trail: ON</button>
      <button id="btnLayerSettlements" class="armed" style="padding:4px 9px; font-size:0.75rem; border-color:#22ff55; color:#b8ffc9;" onclick="toggleMapLayer('settlements')">🏠 Settlements: ON</button>
      <button id="btnLayerBaseStations" class="armed" style="padding:4px 9px; font-size:0.75rem; border-color:#ffd166; color:#fff2cc;" onclick="toggleMapLayer('base_stations')">🛠️ Stations &amp; Stores: ON</button>
      <button id="btnLayerActiveQuests" class="armed" style="padding:4px 9px; font-size:0.75rem; border-color:#ffb82b; color:#ffe8b3;" onclick="toggleMapLayer('active_quests')">⚡ Active Quests: ON</button>
      <button id="btnLayerAllQuests" style="padding:4px 9px; font-size:0.75rem; border-color:#5ce1e6; color:#d0f8ff;" onclick="toggleMapLayer('all_quests')">📜 Unstarted Quests: OFF</button>
      <button id="btnLocalOverlays" class="armed" style="padding:4px 9px; font-size:0.75rem; border-color:#22ff55; color:#ffffff;" onclick="toggleLocalMapOverlays()">🔍 Local Automap Overlays: ON</button>
      <button id="btnAllMarkers" class="armed" style="padding:4px 9px; font-size:0.75rem;" onclick="toggleAllMapMarkers()">⚪ All 314 POIs: ON</button>
      <button id="btnLayerLabels" class="armed" style="padding:4px 9px; font-size:0.75rem; border-color:#ffd700; color:#fff2b2;" onclick="cycleMapLabelsMode()">🏷️ Labels: SMART</button>
    </div>

    <div id="nukaTerritoryBar" style="display:none; gap:8px; flex-wrap:wrap; align-items:center; margin-bottom:8px; padding:7px 10px; background:rgba(24, 14, 4, 0.88); border:1px solid rgba(255, 184, 43, 0.45); border-radius:6px;"></div>

    <!-- Subtitle legend for World Map -->
    <div id="worldMapLegend" style="font-size:0.8rem; color:#9effb5; margin-bottom:8px; display:flex; flex-wrap:wrap; gap:12px;">
      <span>🔵 <b>YOU (with 100m / 300m radar)</b></span>
      <span>🟠 <b>Active Quest</b></span>
      <span>🟡 <b>Bobblehead uncollected</b></span>
      <span>🟢 <b>Magazine / Unique uncollected</b></span>
      <span>🟣 <b>Power Armor (unclaimed)</b></span>
      <span>🔷 <b>Unmarked Secret / Quest</b></span>
      <span>🏠 <b>Your Settlements</b></span>
      <span>🛠️ <b>Stores &amp; Workstations (zoom in)</b></span>
      <span>🔴 <b>Locked Safe / Terminal</b></span>
      <span><i>(Drag to pan • <b>Pinch or Scroll to zoom</b> • Drag bottom-right corner to resize height!)</i></span>
    </div>

    <!-- World Map Container -->
    <div id="worldMapWrap" style="position:relative; width:100%; height:820px; min-height:480px; resize:vertical; border:1.5px solid var(--pip-green); border-radius:6px; overflow:hidden; background:#030b04; touch-action:none;">
      <canvas id="pipboyMapCanvas" style="width:100%; height:100%; display:block; cursor:grab;"></canvas>
    </div>

    <!-- Local Interior Map Container -->
    <div id="localMapWrap" style="display:none; position:relative; width:100%; border:1.5px solid var(--pip-green); border-radius:6px; background:#041206; padding:14px; box-sizing:border-box;">
      <!-- Stitched Interactive Pan & Zoom Automap -->
      <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:8px; flex-wrap:wrap; gap:8px;">
        <div style="font-weight:bold; color:var(--pip-green); font-size:0.95rem; display:flex; align-items:center; gap:8px; flex-wrap:wrap;">
          <span class="live-indicator-dot"></span>
          <span>COMPOSITE ENGINE AUTOMAP &amp; STITCHED ARCHITECTURAL RADAR</span>
          <select id="automapFacilitySelect" onchange="switchAutomapFacility(this.value)" style="display:none; padding:3px 7px; background:#041407; border:1px solid #22ff55; color:#22ff55; font-family:inherit; font-size:0.75rem; border-radius:3px; cursor:pointer;"></select>
        </div>
        <div style="display:flex; gap:6px; align-items:center; flex-wrap:wrap;">
          <button style="padding:5px 10px; font-size:0.76rem; border-color:#22ff55; color:#ffffff; background:rgba(34,255,85,0.22); cursor:pointer;" onclick="centerAutomapOnPlayer()">🎯 Center on You</button>
          <button style="padding:5px 10px; font-size:0.76rem; border-color:#22ff55; color:#ffffff; background:rgba(34,255,85,0.22); cursor:pointer;" onclick="requestLiveLocalMap()">📸 Capture Fresh Snapshot</button>
          <button style="padding:5px 10px; font-size:0.76rem; border-color:#ffb82b; color:#ffe8b3; background:rgba(255,184,43,0.18); cursor:pointer;" onclick="exportAutomapComposite()">💾 Export High-Res PNG</button>
          <button style="padding:5px 10px; font-size:0.76rem; border-color:#22ff55; color:#22ff55; background:rgba(34,255,85,0.14); cursor:pointer;" onclick="consolidateCurrentAutomapCell()" title="Merge all saved map sections into one composite PNG per floor level and clean up loose tile files">📦 Consolidate per Floor</button>
          <button style="padding:5px 10px; font-size:0.76rem; border-color:var(--pip-green-dim); color:var(--pip-green); cursor:pointer;" onclick="toggleAutomapFullscreen()">⛶ Fullscreen</button>
          <button style="padding:5px 9px; font-size:0.72rem; border-color:rgba(255,92,92,0.4); color:#ff9999; background:rgba(20,5,5,0.5); cursor:pointer; opacity:0.85;" onclick="clearAutomapTiles()" title="Permanently delete saved local map sections for the selected zone">🗑️ Clear Zone Memory</button>
        </div>
      </div>

      <!-- Indoor Marker Overlay Toggle Bar -->
      <div id="automapOverlayBar" style="display:flex; gap:6px; align-items:center; flex-wrap:wrap; margin-bottom:8px; padding:6px 10px; background:rgba(2,20,8,0.85); border:1px solid rgba(34,255,85,0.32); border-radius:4px;">
        <span style="font-size:0.72rem; color:#88d89e; font-weight:bold; margin-right:2px;">📍 INDOOR OVERLAYS:</span>
        <button id="btnIntCollectibles" onclick="toggleAutomapLayer('collectibles')" style="padding:3px 9px; font-size:0.72rem; border-color:#ffd700; color:#fff2a8; background:rgba(255,215,0,0.18); border-radius:3px; cursor:pointer; font-weight:bold;">🎯 Collectibles &amp; Uniques: ON</button>
        <button id="btnIntBooks" onclick="toggleAutomapLayer('books')" style="padding:3px 9px; font-size:0.72rem; border-color:#ffa94d; color:#ffe0b8; background:rgba(255,169,77,0.18); border-radius:3px; cursor:pointer; font-weight:bold;">📖 Overdue Books &amp; Terminals: ON</button>
        <button id="btnIntLocks" onclick="toggleAutomapLayer('locks')" style="padding:3px 9px; font-size:0.72rem; border-color:#ff5c5c; color:#ffb8b8; background:rgba(255,92,92,0.18); border-radius:3px; cursor:pointer; font-weight:bold;">🔐 Locks &amp; Terminals: ON</button>
        <button id="btnIntPA" onclick="toggleAutomapLayer('pa')" style="padding:3px 9px; font-size:0.72rem; border-color:#bb86fc; color:#e9d6ff; background:rgba(187,134,252,0.18); border-radius:3px; cursor:pointer; font-weight:bold;">🛡️ Power Armor: ON</button>
<button id="btnIntDoors" onclick="toggleAutomapLayer('doors')" style="padding:3px 9px; font-size:0.72rem; border-color:#00e5ff; color:#b8f7ff; background:rgba(0,229,255,0.18); border-radius:3px; cursor:pointer; font-weight:bold;">🚪 Doors &amp; Exits: ON</button>
        <button id="btnIntHideDone" onclick="toggleAutomapLayer('hideDone')" style="padding:3px 9px; font-size:0.72rem; border-color:rgba(34,255,85,0.45); color:#88d89e; background:rgba(10,30,14,0.65); border-radius:3px; cursor:pointer;">✅ Hide Done: OFF</button>
        <span id="automapMarkerSummary" style="margin-left:auto; font-size:0.72rem; color:#9effb5;">0 markers mapped in cell</span>
      </div>

      <div id="localAutomapCanvasWrap" style="position:relative; width:100%; height:760px; min-height:480px; resize:vertical; border:1.5px solid rgba(34,255,85,0.45); border-radius:6px; overflow:hidden; background:#020a03; touch-action:none; margin-bottom:14px;">
        <canvas id="localAutomapCanvas" style="width:100%; height:100%; display:block; cursor:grab; image-rendering:pixelated; image-rendering:crisp-edges;"></canvas>

        <!-- Floating Hover Tooltip for Indoor Markers -->
        <div id="automapMarkerTooltip" style="display:none; position:absolute; z-index:25; pointer-events:none; max-width:300px; background:rgba(2,14,6,0.96); border:1.5px solid #ffd700; border-radius:5px; padding:8px 11px; box-shadow:0 4px 18px rgba(0,0,0,0.8); font-size:0.74rem; line-height:1.35; color:#d8ffe0;"></div>

        <!-- Floating HUD Status (Top Left) -->
        <div id="automapStatsPill" style="position:absolute; top:12px; left:12px; background:rgba(2,16,7,0.92); border:1px solid var(--pip-green); border-radius:4px; padding:6px 14px; font-size:0.78rem; color:#9effb5; pointer-events:none; z-index:10; box-shadow:0 0 10px rgba(34,255,85,0.25); max-width:calc(52% - 24px); white-space:nowrap; overflow:hidden; text-overflow:ellipsis;">
          <span>🗺️ Stitched Sections: <b id="automapTileCount" style="color:#ffffff;">0</b></span> • <span id="automapAreaSpan" style="color:#22ff55;">Waiting for engine stream...</span>
        </div>

        <!-- Floating Multi-Level Floor / Elevation Selector (Top Right) -->
        <div style="position:absolute; top:12px; right:12px; display:flex; gap:5px; align-items:center; flex-wrap:wrap; max-width:46%; justify-content:flex-end; z-index:10; background:rgba(2,16,7,0.94); border:1px solid rgba(34,255,85,0.45); border-radius:4px; padding:4px 8px; box-shadow:0 0 12px rgba(34,255,85,0.22);">
          <span style="font-size:0.72rem; color:#88d89e; font-weight:bold;">🛗 FLOOR:</span>
          <button style="padding:3px 7px; font-size:0.70rem; background:rgba(20,5,5,0.7); border:1px solid #22ff55; color:#ffffff; cursor:pointer; border-radius:3px;" onclick="stepAutomapFloor(1)" title="Step up one floor (or Ctrl + Scroll Up)">▲</button>
          <span id="automapFloorBadge" style="font-family:Consolas,monospace; font-weight:bold; color:#22ff55; font-size:0.75rem; padding:2px 7px; border:1px solid #22ff55; background:rgba(34,255,85,0.15); border-radius:3px;">● AUTO</span>
          <button style="padding:3px 7px; font-size:0.70rem; background:rgba(20,5,5,0.7); border:1px solid #22ff55; color:#ffffff; cursor:pointer; border-radius:3px;" onclick="stepAutomapFloor(-1)" title="Step down one floor (or Ctrl + Scroll Down)">▼</button>
          <div id="automapFloorPills" style="display:flex; gap:3px; align-items:center;"></div>
          <button id="btnFloorAuto" style="padding:3px 7px; font-size:0.70rem; background:rgba(34,255,85,0.25); border:1px solid #22ff55; color:#22ff55; cursor:pointer; border-radius:3px;" onclick="setAutomapFloor('auto')" title="Automatically track player active floor level">AUTO</button>
          <button id="btnFloorAll" style="padding:3px 7px; font-size:0.70rem; background:rgba(20,5,5,0.7); border:1px solid rgba(34,255,85,0.4); color:#88d89e; cursor:pointer; border-radius:3px;" onclick="setAutomapFloor('all')" title="Highlight all floors simultaneously with depth tinting">ALL</button>
        </div>

        <!-- Floating Scale Bar & Hint (Bottom Left) -->
        <div style="position:absolute; bottom:12px; left:12px; display:flex; gap:8px; align-items:center; z-index:10; pointer-events:none;">
          <div id="automapScaleBar" style="background:rgba(2,16,7,0.85); border:1px solid rgba(34,255,85,0.4); border-radius:3px; padding:4px 10px; font-size:0.72rem; color:#88d89e;">
            <span id="automapScaleText">Scale: ~10 m</span>
          </div>
          <div style="background:rgba(2,16,7,0.78); border:1px solid rgba(34,255,85,0.3); border-radius:3px; padding:4px 10px; font-size:0.72rem; color:#88d89e;">
            <span>🖱️ Drag: pan • Scroll: zoom • <b>Ctrl+Scroll: switch floor</b></span>
          </div>
        </div>

        <!-- Floating HUD On-Canvas Controls (Bottom Right - Completely Separated from Top Status!) -->
        <div style="position:absolute; bottom:12px; right:12px; display:flex; gap:6px; align-items:center; flex-wrap:wrap; z-index:10;">
          <button style="padding:6px 11px; font-size:0.78rem; background:rgba(2,16,7,0.92); border:1px solid #22ff55; color:#ffffff; cursor:pointer; box-shadow:0 0 8px rgba(34,255,85,0.25); border-radius:3px;" onclick="centerAutomapOnPlayer()" title="Center view on your position">🎯 Center</button>
          <button style="padding:6px 11px; font-size:0.78rem; background:rgba(2,16,7,0.92); border:1px solid #22ff55; color:#ffffff; cursor:pointer; box-shadow:0 0 8px rgba(34,255,85,0.25); border-radius:3px;" onclick="toggleAutomapCrispMode()" id="automapCrispBtn" title="Toggle between crisp CRT pixel rendering and smooth filtering">🔍 Crisp CRT: ON</button>
          <button style="padding:6px 11px; font-size:0.78rem; background:rgba(2,16,7,0.92); border:1px solid #22ff55; color:#ffffff; cursor:pointer; box-shadow:0 0 8px rgba(34,255,85,0.25); border-radius:3px;" onclick="zoomAutomap(1.35)" title="Zoom in">➕ Zoom In</button>
          <button style="padding:6px 11px; font-size:0.78rem; background:rgba(2,16,7,0.92); border:1px solid #22ff55; color:#ffffff; cursor:pointer; box-shadow:0 0 8px rgba(34,255,85,0.25); border-radius:3px;" onclick="zoomAutomap(0.74)" title="Zoom out">➖ Zoom Out</button>
          <button style="padding:6px 11px; font-size:0.78rem; background:rgba(2,16,7,0.92); border:1px solid #22ff55; color:#ffffff; cursor:pointer; box-shadow:0 0 8px rgba(34,255,85,0.25); border-radius:3px;" onclick="fitAllAutomapTiles()" title="Fit all sections in view">🔄 Fit All</button>
        </div>
      </div>

      <div id="localInteriorContent"></div>
    </div>
  </div>

  <!-- Live Settlement Status Panel -->
  <div class="panel">
    <div class="panel-title">
      <span>🏠 SETTLEMENT STATUS (Live from save file)</span>
      <div style="display:flex; gap:6px; align-items:center; flex-wrap:wrap;">
        <button id="btnSettTheaterBoston" class="armed" style="padding:3px 8px; font-size:0.74rem;" onclick="setUiTheaterFilter('commonwealth', true)">🗺️ Boston</button>
        <button id="btnSettTheaterFH" style="padding:3px 8px; font-size:0.74rem; border-color:#7ce0ff; color:#d8f6ff;" onclick="setUiTheaterFilter('farharbor', true)">🌫️ Far Harbor</button>
        <button id="btnSettTheaterNW" style="padding:3px 8px; font-size:0.74rem; border-color:#ff9e66; color:#ffd8bf;" onclick="setUiTheaterFilter('nukaworld', true)">🎡 Nuka-World</button>
        <span id="settlementSummary" style="font-size:0.84rem; color:#9effb5; margin-left:4px;"></span>
        <button id="btnShowAllSettlements" style="padding:4px 9px; font-size:0.76rem;" onclick="toggleShowAllSettlements()">Show all 28: OFF</button>
      </div>
    </div>
    <div id="settlementsList" style="display:grid; grid-template-columns:repeat(auto-fit, minmax(280px, 1fr)); gap:10px;"></div>
  </div>

  <!-- Search & Nearest Locations Radar -->
  <div class="panel">
    <div class="panel-title">
      <span>🧭 NEAREST LOCATIONS (Sorted by distance from you!)</span>
      <div style="display:flex; gap:6px; align-items:center; flex-wrap:wrap;">
        <button id="btnLocTheaterBoston" class="armed" style="padding:3px 8px; font-size:0.74rem;" onclick="setUiTheaterFilter('commonwealth', true)">🗺️ Boston</button>
        <button id="btnLocTheaterFH" style="padding:3px 8px; font-size:0.74rem; border-color:#7ce0ff; color:#d8f6ff;" onclick="setUiTheaterFilter('farharbor', true)">🌫️ Far Harbor</button>
        <button id="btnLocTheaterNW" style="padding:3px 8px; font-size:0.74rem; border-color:#ff9e66; color:#ffd8bf;" onclick="setUiTheaterFilter('nukaworld', true)">🎡 Nuka-World</button>
        <span id="totalProgress" style="font-size:0.85rem; margin-left:4px;"></span>
      </div>
    </div>

    <input type="text" id="searchInput" class="search-input" placeholder="Search location, Bobblehead, Power Armor, magazine, enemy, or lock level (e.g. Master, Expert, Corvega, Swan...)" oninput="renderLocationsList()">

    <div class="filter-tabs">
      <button id="tabUncollected" class="armed" onclick="setFilter('uncollected')">🧭 Nearest (Uncollected)</button>
      <button id="tabBlueprints" style="border-color:#22ff55; color:#ffffff; background:rgba(34,255,85,0.18);" onclick="setFilter('blueprints')">📐 Blueprints &amp; Maps</button>
      <button id="tabAdvisorSafe" onclick="setFilter('advisor_safe')">🟢 Safe to Clear (Standalone)</button>
      <button id="tabAdvisorWait" onclick="setFilter('advisor_wait')">⏳ Wait (Future Quests)</button>
      <button id="tabAdvisorActive" onclick="setFilter('advisor_active')">⚡ Active Quests</button>
      <button id="tabAdvisorLocal" onclick="setFilter('advisor_local')">⭐ Local Quests</button>
      <button id="tabUnmarkedSecrets" onclick="setFilter('unmarked_secrets')">👁️ Unmarked Secrets (<span id="unmarkedTabCount">13</span>)</button>
      <button id="tabPowerArmor" onclick="setFilter('power_armor')">🛡️ Power Armors (27)</button>
      <button id="tabPoiLore" onclick="setFilter('poi_lore')">📜 Field Guide (314 POIs)</button>
      <button id="tabLocks" onclick="setFilter('locks')">🔐 Has Locked Safes / Terminals</button>
      <button id="tabBobble" style="border-color:#ffd700; color:#fff0a6; background:rgba(255,215,0,0.12); font-weight:bold;" onclick="setFilter('bobblehead')">🎯 Bobbleheads (<span id="bobbleTabCount">0/20</span>)</button>
      <button id="tabMagazines" style="border-color:#00e5ff; color:#bdf7ff; background:rgba(0,229,255,0.12); font-weight:bold;" onclick="setFilter('magazine')">📚 Skill Magazines (<span id="magTabCount">0/125</span>)</button>
      <button id="tabUniques" style="border-color:#c466ff; color:#e9c7ff; background:rgba(196,102,255,0.12); font-weight:bold;" onclick="setFilter('unique')">⚔️ Unique Gear (<span id="uniqueTabCount">0/26</span>)</button>
      <button id="tabEddieWinter" style="border-color:#ffb82b; color:#ffe8b3; background:rgba(255,184,43,0.15); font-weight:bold;" onclick="setFilter('eddie_winter')">📼 Eddie Winter Tapes (<span id="eddieTabCount">0/10</span>)</button>
      <button id="tabStarCores" style="border-color:#66d9ff; color:#ccf2ff; background:rgba(102,217,255,0.13); font-weight:bold;" onclick="setFilter('star_cores')">⭐ Star Cores (<span id="starCoreTabCount">0/35</span>)</button>
      <button id="tabHiddenCappys" style="border-color:#ff6b6b; color:#ffd6d6; background:rgba(255,107,107,0.13); font-weight:bold;" onclick="setFilter('hidden_cappys')">🤠 Hidden Cappys (<span id="cappyTabCount">0/10</span>)</button>
      <button id="tabOverdueBooks" style="border-color:#ffa94d; color:#ffe3c2; background:rgba(255,169,77,0.13); font-weight:bold;" onclick="setFilter('overdue_books')">📖 Overdue Books (<span id="overdueTabCount">0/114</span>)</button>
      <button id="tabQuests" style="border-color:#5ce1e6; color:#d0f8ff; background:rgba(92,225,230,0.14); font-weight:bold;" onclick="setFilter('quests_tracker')">📜 Quest Tracker (<span id="questTabCount">0/135</span>)</button>
      <button id="tabCompanions" style="border-color:#ff79c6; color:#ffd6ee; background:rgba(255,121,198,0.13); font-weight:bold;" onclick="setFilter('companions')">🤝 Companion Perks (<span id="compTabCount">0/14</span>)</button>
      <button id="tabPerks" style="border-color:#ffe066; color:#fff5cc; background:rgba(255,224,102,0.13); font-weight:bold;" onclick="setFilter('perks_guide')">⭐ Perk Guide (<span id="perkTabCount">0/32</span>)</button>
      <button id="tabAll" onclick="setFilter('all')">🗺️ All Locations with Loot</button>
    </div>

    <div id="locationsList" class="loc-grid"></div>
  </div>

  <!-- Console & LAN Connection (PlayStation / Xbox / PC) -->
  <div class="panel">
    <div class="panel-title">
      <span>🎮 Game Connection (PlayStation / Xbox / PC)</span>
      <span id="connStatusPill" class="badge" style="background:rgba(34,255,85,0.15); border:1px solid var(--pip-green); color:var(--pip-green);">Checking...</span>
    </div>
    <div style="display:flex; flex-wrap:wrap; gap:10px; align-items:center; padding:6px 0;">
      <div style="display:flex; align-items:center; gap:6px;">
        <span style="font-size:0.84rem; color:#9effb5;">Target IP:</span>
        <input type="text" id="txtTargetHost" class="ntfy-input" style="width:145px; text-align:center; font-weight:bold;" placeholder="127.0.0.1" value="127.0.0.1">
      </div>
      <button style="padding:5px 12px; font-size:0.80rem; font-weight:bold; cursor:pointer; background:rgba(34,255,85,0.18); border-color:var(--pip-green); color:var(--pip-green);" onclick="connectTargetHost()">⚡ Connect</button>
      <button style="padding:5px 12px; font-size:0.80rem; cursor:pointer; background:rgba(0,229,255,0.16); border-color:#00e5ff; color:#b3f7ff; font-weight:bold;" onclick="discoverConsoles()">📡 Auto-Discover (UDP)</button>
      <button style="padding:5px 10px; font-size:0.75rem; cursor:pointer; opacity:0.8;" onclick="setHostPreset('127.0.0.1')">PC (Localhost)</button>
      <span id="discoverResult" style="font-size:0.82rem; color:#ffe066;"></span>
    </div>
    <div style="font-size:0.78rem; color:#8cd89e; margin-top:4px; line-height:1.45; border-top:1px dashed rgba(34,255,85,0.25); padding-top:6px;">
      💡 <b>For PlayStation / Xbox:</b> Open <i>Settings ➔ Gameplay ➔ Pip-Boy App Enabled: [ON]</i> on your console and restart Fallout 4. Make sure the console and this device are on the same Wi-Fi, enter the console IP above (or click <b>Auto-Discover</b>) for live map &amp; GPS!
    </div>
  </div>

  <!-- Android Background Push (ntfy) & PC Sound Settings -->
  <div class="panel">
    <div class="panel-title">
      <span>📱 Notification & Sound Settings</span>
    </div>
    <div class="ntfy-box">
      <label style="display:flex; align-items:center; gap:6px; cursor:pointer;">
        <input type="checkbox" id="chkNtfy" onchange="saveSettings()"> Push notifications via ntfy.sh:
      </label>
      <input type="text" id="txtNtfyTopic" class="ntfy-input" placeholder="e.g. my-wasteland-scanner-alerts" onchange="saveSettings()">
      <label style="display:flex; align-items:center; gap:6px; cursor:pointer; margin-left:8px;">
        <input type="checkbox" id="chkPcBeep" onchange="saveSettings()"> Alert tone on PC speakers
      </label>
    </div>
  </div>

</div>

<!-- Floorplan / Architectural Blueprint Modal -->
<div id="floorplanModal" class="floorplan-modal-backdrop" onclick="onFloorplanBackdropClick(event)">
  <div class="floorplan-modal-dialog" onclick="event.stopPropagation()">
    <div class="floorplan-header">
      <div>
        <div id="fpModalTitle" style="font-size:1.1rem; font-weight:bold; color:var(--pip-green); text-shadow:0 0 8px rgba(34,255,85,0.6);">📐 ARCHITECTURAL BLUEPRINT</div>
        <div id="fpModalSubtitle" style="font-size:0.80rem; color:#b0ffbb;">Floorplan Schematic &amp; Clearance Walkthrough</div>
      </div>
      <button style="padding:6px 12px; font-size:0.82rem; border-color:var(--pip-red); color:#ff9e9e;" onclick="closeFloorplanModal()">✕ CLOSE</button>
    </div>
    <div class="floorplan-body" id="fpModalBody">
      <!-- Injected dynamically -->
    </div>
  </div>
</div>

<!-- Minimal Legal Disclaimer Footer & Native Modal Dialog -->
<footer class="pip-legal-footer">
  <div>
    <b>Unofficial Third-Party Companion Tool:</b> Not affiliated with Bethesda Softworks LLC, ZeniMax Media Inc., Sony Interactive Entertainment LLC, or Microsoft Corporation. Provided &ldquo;AS IS&rdquo; with read-only local save &amp; LAN operation (zero cloud tracking).
  </div>
  <button type="button" style="padding:5px 11px; font-size:0.78rem; border-color:rgba(34,255,85,0.6);" onclick="openLegalModal('disclaimer')">📜 Legal, EULA &amp; Privacy</button>
</footer>

<dialog id="legalModal" class="legal-dialog" closedby="any" aria-labelledby="legalModalTitle">
  <div style="padding:12px 16px; border-bottom:1px solid rgba(34,255,85,0.35); display:flex; justify-content:space-between; align-items:center; gap:10px; background:rgba(8,28,12,0.95);">
    <h2 id="legalModalTitle" style="margin:0; font-size:1.02rem; color:var(--pip-green);">📜 Legal Disclaimers, EULA &amp; Privacy Notice</h2>
    <form method="dialog" style="margin:0;">
      <button type="submit" value="close" autofocus style="padding:4px 10px; font-size:0.8rem; border-color:var(--pip-red); color:#ff9e9e;">✕ Close</button>
    </form>
  </div>
  <div style="padding:8px 14px; border-bottom:1px solid rgba(34,255,85,0.2); display:flex; gap:6px; flex-wrap:wrap; background:rgba(4,16,7,0.9);">
    <button type="button" id="legalTabDisclaimer" class="armed" style="padding:4px 9px; font-size:0.76rem;" onclick="switchLegalTab('disclaimer')">⚖️ Disclaimer</button>
    <button type="button" id="legalTabEula" style="padding:4px 9px; font-size:0.76rem;" onclick="switchLegalTab('eula')">📜 EULA</button>
    <button type="button" id="legalTabPrivacy" style="padding:4px 9px; font-size:0.76rem;" onclick="switchLegalTab('privacy')">🔒 Privacy &amp; LAN</button>
    <button type="button" id="legalTabNotices" style="padding:4px 9px; font-size:0.76rem;" onclick="switchLegalTab('notices')">📦 3rd-Party Notices</button>
  </div>
  <pre id="legalModalBody" style="margin:0; padding:14px 18px; overflow-y:auto; white-space:pre-wrap; word-wrap:break-word; font-family:Consolas, monospace; font-size:0.81rem; line-height:1.48; color:#d8ffd9; flex:1 1 auto;">Loading legal documents...</pre>
</dialog>

<script>
let voiceAlertsEnabled = false; // Muted by default so no unexpected screaming!
let chimeOnlyEnabled = false;
let voiceVolume = 0.30; // 30% volume default (gentle, not loud/screechy)
let audioCtx = null;
let lastSeenEventId = null;

try {
  const savedVoice = localStorage.getItem('pipboy_voice_alerts');
  if (savedVoice !== null) {
    voiceAlertsEnabled = (savedVoice === '1');
  }
  const savedChimeOnly = localStorage.getItem('pipboy_chime_only');
  if (savedChimeOnly !== null) {
    chimeOnlyEnabled = (savedChimeOnly === '1');
  }
  const savedVol = localStorage.getItem('pipboy_voice_volume');
  if (savedVol !== null) {
    voiceVolume = parseFloat(savedVol) || 0.30;
  }
} catch (e) {}

let audioArmed = voiceAlertsEnabled;
let appData = null;
let currentFilter = 'uncollected';
let wakeLock = null;
let selectedMapLocId = null;

// Map Canvas state
const mapImg = new Image();
mapImg.src = '/worldmap.png?v=' + Date.now();
let mapLoaded = false;
mapImg.onload = () => { mapLoaded = true; drawPipboyMap(); };

const fhMapImg = new Image();
fhMapImg.src = '/worldmap_farharbor.png?v=' + Date.now();
let fhMapLoaded = false;
fhMapImg.onload = () => { fhMapLoaded = true; drawPipboyMap(); };

const nwMapImg = new Image();
nwMapImg.src = '/worldmap_nukaworld.png?v=' + Date.now();
let nwMapLoaded = false;
nwMapImg.onload = () => { nwMapLoaded = true; drawPipboyMap(); };

let allMarkersData = [];
let farharborMarkersData = [];
let nukaworldMarkersData = [];
let showAll314Markers = true;
let showPAMarkers = true;
let showUnmarkedSecrets = true;
let showCapsStashes = true;
let showFreedomTrail = true;
let showBobbleMarkers = true;
let showCollectibleMarkers = true;
let showLockMarkers = true;
let showSettlementMarkers = true;
let showBaseStations = true;
let showActiveQuestMarkers = true;
let showAllQuestMarkers = false;
let mapLabelsMode = 'smart'; // 'smart', 'hover', 'off'
let selectedMapQuestId = null;

function saveMapLayerPrefs() {
  try {
    localStorage.setItem('pipboy_map_layers_v1', JSON.stringify({
      showAll314Markers,
      showPAMarkers,
      showUnmarkedSecrets,
      showCapsStashes,
      showFreedomTrail,
      showBobbleMarkers,
      showCollectibleMarkers,
      showLockMarkers,
      showSettlementMarkers,
      showBaseStations,
      showActiveQuestMarkers,
      showAllQuestMarkers,
      showLocalMapOverlays,
      mapLabelsMode
    }));
  } catch (e) {}
}

function syncMapLayerButtons() {
  const setBtn = (id, on, text) => {
    const el = document.getElementById(id);
    if (!el) return;
    el.className = on ? 'armed' : '';
    el.innerText = text;
  };
  const secretCnt = appData?.unmarked_secrets ? appData.unmarked_secrets.length : 13;
  const capsRem = appData?.caps_stashes ? (appData.caps_stashes.total_count - appData.caps_stashes.collected_count) : 119;
  setBtn('btnLayerBobble', showBobbleMarkers, `🎯 Bobbleheads: ${showBobbleMarkers ? 'ON' : 'OFF'}`);
  setBtn('btnLayerCollectibles', showCollectibleMarkers, `📚 Mags & Gear: ${showCollectibleMarkers ? 'ON' : 'OFF'}`);
  setBtn('btnLayerLocks', showLockMarkers, `🔐 Locks & Terminals: ${showLockMarkers ? 'ON' : 'OFF'}`);
  setBtn('btnPAMarkers', showPAMarkers, `🛡️ Power Armors: ${showPAMarkers ? 'ON' : 'OFF'}`);
  setBtn('btnUnmarkedSecrets', showUnmarkedSecrets, `👁️ Unmarked Secrets (${secretCnt}): ${showUnmarkedSecrets ? 'ON' : 'OFF'}`);
  setBtn('btnCapsStashes', showCapsStashes, `🪙 Caps Stashes (${capsRem}): ${showCapsStashes ? 'ON' : 'OFF'}`);
  setBtn('btnFreedomTrail', showFreedomTrail, `🧱 Freedom Trail: ${showFreedomTrail ? 'ON' : 'OFF'}`);
  setBtn('btnLayerSettlements', showSettlementMarkers, `🏠 Settlements: ${showSettlementMarkers ? 'ON' : 'OFF'}`);
  setBtn('btnLayerBaseStations', showBaseStations, `🛠️ Stations & Stores: ${showBaseStations ? 'ON' : 'OFF'}`);
  setBtn('btnLayerActiveQuests', showActiveQuestMarkers, `⚡ Active Quests: ${showActiveQuestMarkers ? 'ON' : 'OFF'}`);
  setBtn('btnLayerAllQuests', showAllQuestMarkers, `📜 Unstarted Quests: ${showAllQuestMarkers ? 'ON' : 'OFF'}`);
  setBtn('btnLocalOverlays', showLocalMapOverlays, `🔍 Local Automap Overlays: ${showLocalMapOverlays ? 'ON' : 'OFF'}`);
  setBtn('btnAllMarkers', showAll314Markers, `⚪ All 314 POIs: ${showAll314Markers ? 'ON' : 'OFF'}`);
  const lblText = mapLabelsMode === 'smart' ? 'SMART' : (mapLabelsMode === 'hover' ? 'HOVER ONLY' : 'OFF');
  setBtn('btnLayerLabels', mapLabelsMode !== 'off', `🏷️ Labels: ${lblText}`);
}

function toggleMapLayer(layer) {
  if (layer === 'bobble') showBobbleMarkers = !showBobbleMarkers;
  else if (layer === 'collectibles') showCollectibleMarkers = !showCollectibleMarkers;
  else if (layer === 'locks') showLockMarkers = !showLockMarkers;
  else if (layer === 'settlements') showSettlementMarkers = !showSettlementMarkers;
  else if (layer === 'base_stations') showBaseStations = !showBaseStations;
  else if (layer === 'active_quests') showActiveQuestMarkers = !showActiveQuestMarkers;
  else if (layer === 'all_quests') showAllQuestMarkers = !showAllQuestMarkers;
  else if (layer === 'caps_stashes') showCapsStashes = !showCapsStashes;
  else if (layer === 'freedom_trail') showFreedomTrail = !showFreedomTrail;
  saveMapLayerPrefs();
  syncMapLayerButtons();
  drawPipboyMap();
}

function cycleMapLabelsMode() {
  if (mapLabelsMode === 'smart') mapLabelsMode = 'hover';
  else if (mapLabelsMode === 'hover') mapLabelsMode = 'off';
  else mapLabelsMode = 'smart';
  saveMapLayerPrefs();
  syncMapLayerButtons();
  drawPipboyMap();
}

function setMapLayerPreset(preset) {
  if (preset === 'clean') {
    showBobbleMarkers = true;
    showCollectibleMarkers = false;
    showLockMarkers = false;
    showPAMarkers = false;
    showUnmarkedSecrets = false;
    showCapsStashes = false;
    showSettlementMarkers = false;
    showBaseStations = false;
    showActiveQuestMarkers = true;
    showAllQuestMarkers = false;
    showAll314Markers = false;
    mapLabelsMode = 'smart';
  } else {
    showBobbleMarkers = true;
    showCollectibleMarkers = true;
    showLockMarkers = true;
    showPAMarkers = true;
    showUnmarkedSecrets = true;
    showCapsStashes = true;
    showSettlementMarkers = true;
    showBaseStations = true;
    showActiveQuestMarkers = true;
    showAll314Markers = true;
    mapLabelsMode = 'smart';
  }
  saveMapLayerPrefs();
  syncMapLayerButtons();
  drawPipboyMap();
}

function toggleUnmarkedSecrets() {
  showUnmarkedSecrets = !showUnmarkedSecrets;
  saveMapLayerPrefs();
  syncMapLayerButtons();
  drawPipboyMap();
}
let showAllSettlements = false;
let showLocalMapOverlays = true;
let outdoorMapTiles = new Map();

try {
  const savedLayers = JSON.parse(localStorage.getItem('pipboy_map_layers_v1') || 'null');
  if (savedLayers) {
    if (typeof savedLayers.showAll314Markers === 'boolean') showAll314Markers = savedLayers.showAll314Markers;
    if (typeof savedLayers.showPAMarkers === 'boolean') showPAMarkers = savedLayers.showPAMarkers;
    if (typeof savedLayers.showUnmarkedSecrets === 'boolean') showUnmarkedSecrets = savedLayers.showUnmarkedSecrets;
    if (typeof savedLayers.showCapsStashes === 'boolean') showCapsStashes = savedLayers.showCapsStashes;
    if (typeof savedLayers.showFreedomTrail === 'boolean') showFreedomTrail = savedLayers.showFreedomTrail;
    if (typeof savedLayers.showBobbleMarkers === 'boolean') showBobbleMarkers = savedLayers.showBobbleMarkers;
    if (typeof savedLayers.showCollectibleMarkers === 'boolean') showCollectibleMarkers = savedLayers.showCollectibleMarkers;
    if (typeof savedLayers.showLockMarkers === 'boolean') showLockMarkers = savedLayers.showLockMarkers;
    if (typeof savedLayers.showSettlementMarkers === 'boolean') showSettlementMarkers = savedLayers.showSettlementMarkers;
    if (typeof savedLayers.showBaseStations === 'boolean') showBaseStations = savedLayers.showBaseStations;
    if (typeof savedLayers.showActiveQuestMarkers === 'boolean') showActiveQuestMarkers = savedLayers.showActiveQuestMarkers;
    if (typeof savedLayers.showAllQuestMarkers === 'boolean') showAllQuestMarkers = savedLayers.showAllQuestMarkers;
    if (typeof savedLayers.showLocalMapOverlays === 'boolean') showLocalMapOverlays = savedLayers.showLocalMapOverlays;
    if (savedLayers.mapLabelsMode) mapLabelsMode = savedLayers.mapLabelsMode;
  }
} catch (e) {}
setTimeout(syncMapLayerButtons, 0);

function toggleLocalMapOverlays() {
  showLocalMapOverlays = !showLocalMapOverlays;
  saveMapLayerPrefs();
  syncMapLayerButtons();
  drawPipboyMap();
}

function loadOutdoorTilesForWorld(cellId) {
  fetch('/api/local_map/tiles/' + encodeURIComponent(cellId))
    .then(r => r.json())
    .then(d => {
      if (d && d.tiles) {
        for (const t of d.tiles) {
          const tileKey = cellId + ':' + t.id;
          if (!outdoorMapTiles.has(tileKey)) {
            const img = new Image();
            img.onload = () => { drawPipboyMap(); };
            img.src = '/api/local_map/tile/' + encodeURIComponent(cellId) + '/' + t.id + '?v=' + encodeURIComponent(t.timestamp || '1');
            outdoorMapTiles.set(tileKey, { ...t, cell_id: cellId, img });
          }
        }
      }
    }).catch(() => {});
}
loadOutdoorTilesForWorld('Commonwealth');
loadOutdoorTilesForWorld('DLC03FarHarbor');
loadOutdoorTilesForWorld('NukaWorld');
fetch('/api/markers').then(r => r.json()).then(d => {
  allMarkersData = d.markers || [];
  farharborMarkersData = d.farharbor_markers || [];
  nukaworldMarkersData = d.nukaworld_markers || [];
  drawPipboyMap();
}).catch(() => {});

// Calibrated Commonwealth World Map projection for worldmap.png / worldmap_extracted.png (2048x2048 px)
// Grounded against WorldMap_d.DDS isotropic 62.5px square grid (2048 / 62.5 * 8192 = 268435.5) &
// verified across Sanctuary, Beantown Brewery, Mystic River Bridge, Poseiden #18-F, Bunker Hill & The Castle
const WORLD_MIN_X = -144451.0;
const WORLD_MAX_Y = 111707.0;
const WORLD_SPAN_X = 268435.5;
const WORLD_SPAN_Y = 268435.5;
const WORLD_SPAN = 268435.5;

// Calibrated Far Harbor (DLC03FarHarbor) World Map projection for MapFarHarbor.DDS (2048x2048 px)
// Grounded against 56px per 4096-unit cell grid & aligned to live engine local-map coastlines (Far Harbor pier + Southwest Harbor)
const FH_MIN_X = -66925.71;
const FH_MAX_Y = 74313.14;
const FH_SPAN_X = 149796.57;
const FH_SPAN_Y = 149796.57;

// Calibrated Nuka-World (NukaWorld) World Map projection for NukaWorldMap.DDS (2048x2048 px)
// Aligned to Nuka-Town Market circle pixel center (u=0.559, v=0.710) & 122880-unit span
const NW_MIN_X = -67584.0;
const NW_MAX_Y = 68864.0;
const NW_SPAN_X = 122880.0;
const NW_SPAN_Y = 122880.0;

let activeWorldTheater = 'commonwealth'; // 'commonwealth' | 'farharbor' | 'nukaworld'
let userManuallySelectedTheater = false;
let uiTheaterFilter = 'commonwealth'; // 'commonwealth' | 'farharbor' | 'nukaworld'
let userManuallySelectedUiTheater = false;

function syncUiTheaterButtons() {
  const mapIds = {
    commonwealth: ['btnSettTheaterBoston', 'btnLocTheaterBoston'],
    farharbor: ['btnSettTheaterFH', 'btnLocTheaterFH'],
    nukaworld: ['btnSettTheaterNW', 'btnLocTheaterNW'],
  };
  for (const [key, ids] of Object.entries(mapIds)) {
    for (const id of ids) {
      const el = document.getElementById(id);
      if (el) el.className = (key === uiTheaterFilter) ? 'armed' : '';
    }
  }
}

function setUiTheaterFilter(theater, manual = false) {
  if (theater !== 'commonwealth' && theater !== 'farharbor' && theater !== 'nukaworld') return;
  if (manual) userManuallySelectedUiTheater = true;
  uiTheaterFilter = theater;
  syncUiTheaterButtons();
  if (manual && activeWorldTheater !== theater) {
    setWorldTheater(theater, true);
  }
  renderSettlementsList();
  renderLocationsList();
}

function isFarHarborWorldspace(cellId) {
  return cellId === 'DLC03FarHarbor' || cellId === 'TheIsland';
}

function isNukaWorldWorldspace(cellId) {
  return cellId === 'NukaWorld';
}

function isExteriorWorldspace(cellId) {
  return cellId === 'Commonwealth' || isFarHarborWorldspace(cellId) || isNukaWorldWorldspace(cellId);
}

function getWorldBounds() {
  if (activeWorldTheater === 'farharbor') {
    return { minX: FH_MIN_X, maxY: FH_MAX_Y, spanX: FH_SPAN_X, spanY: FH_SPAN_Y };
  }
  if (activeWorldTheater === 'nukaworld') {
    return { minX: NW_MIN_X, maxY: NW_MAX_Y, spanX: NW_SPAN_X, spanY: NW_SPAN_Y };
  }
  return { minX: WORLD_MIN_X, maxY: WORLD_MAX_Y, spanX: WORLD_SPAN_X, spanY: WORLD_SPAN_Y };
}

function setWorldTheater(theater, manual = false) {
  if (theater !== 'commonwealth' && theater !== 'farharbor' && theater !== 'nukaworld') return;
  if (manual) userManuallySelectedTheater = true;
  const changed = (activeWorldTheater !== theater);
  activeWorldTheater = theater;
  const btnWorld = document.getElementById('btnModeWorld');
  const btnFH = document.getElementById('btnWorldTheater');
  const btnNW = document.getElementById('btnWorldNuka');
  const isFH = (theater === 'farharbor');
  const isNW = (theater === 'nukaworld');
  if (btnWorld) {
    btnWorld.innerText = isFH ? '🗺️ World Map (Far Harbor)' : (isNW ? '🗺️ World Map (Nuka-World)' : '🗺️ World Map (Boston)');
  }
  if (btnFH) btnFH.className = isFH ? 'map-mode-btn armed' : 'map-mode-btn';
  if (btnNW) btnNW.className = isNW ? 'map-mode-btn armed' : 'map-mode-btn';
  if (changed) {
    if (currentMapMode !== 'world') setMapMode('world');
    const compMarker = appData?.companion?.player_marker;
    if (isFH && compMarker && isFarHarborWorldspace(compMarker.cell_id)) {
      const uv = worldToUV(compMarker.x, compMarker.y);
      mapCenterU = uv.u;
      mapCenterV = uv.v;
      mapZoom = 2.0;
    } else if (isNW && compMarker && isNukaWorldWorldspace(compMarker.cell_id)) {
      const uv = worldToUV(compMarker.x, compMarker.y);
      mapCenterU = uv.u;
      mapCenterV = uv.v;
      mapZoom = 2.0;
    } else if (!isFH && !isNW && compMarker && compMarker.cell_id === 'Commonwealth') {
      const uv = worldToUV(compMarker.x, compMarker.y);
      mapCenterU = uv.u;
      mapCenterV = uv.v;
      mapZoom = 2.6;
    } else {
      mapCenterU = 0.5;
      mapCenterV = 0.5;
      mapZoom = (isFH || isNW) ? 1.2 : 1.4;
    }
    drawPipboyMap();
  }
  renderNukaParkTerritories();
}

function renderNukaParkTerritories() {
  const bar = document.getElementById('nukaTerritoryBar');
  if (!bar) return;
  const parks = appData?.nukaworld_extras?.park_territories;
  if (activeWorldTheater !== 'nukaworld' || !Array.isArray(parks) || parks.length === 0) {
    bar.style.display = 'none';
    return;
  }
  const counts = { 'The Pack': 0, 'Operators': 0, 'Disciples': 0, 'Unclaimed': 0 };
  parks.forEach(p => { counts[p.gang_name] = (counts[p.gang_name] || 0) + 1; });
  const pills = parks.map(p => {
    const icon = p.gang_id ? '🚩' : '🏳️';
    return `<button onclick="centerOnCoords(${p.x}, ${p.y}, 2.4)" style="padding:3px 8px; font-size:0.74rem; border-color:${p.color}; color:${p.color}; background:rgba(0,0,0,0.42); font-weight:bold;" title="Center map on ${p.name}">${icon} ${p.name}: ${p.gang_name}</button>`;
  }).join('');
  bar.style.display = 'flex';
  bar.innerHTML = `
    <span style="font-size:0.76rem; font-weight:bold; color:#ffd8a6;">🎡 NUKA-WORLD PARKS:</span>
    <span style="font-size:0.74rem; color:#ffb82b; font-weight:bold;">Pack ${counts['The Pack']}</span>
    <span style="font-size:0.74rem; color:#5ce1e6; font-weight:bold;">Operators ${counts['Operators']}</span>
    <span style="font-size:0.74rem; color:#ff5c5c; font-weight:bold;">Disciples ${counts['Disciples']}</span>
    <span style="font-size:0.74rem; color:#9aa8a0;">Unclaimed ${counts['Unclaimed']}</span>
    <span style="opacity:0.4;">|</span>
    ${pills}
  `;
}

function toggleWorldTheater() {
  setWorldTheater(activeWorldTheater === 'farharbor' ? 'commonwealth' : 'farharbor', true);
}

let currentMapMode = 'world'; // 'world' or 'local'
let autoDoorSwitch = true;
let userManuallySelectedLocal = false;
let activeFloorplanLevel = 0;

let mapZoom = 2.6;
let mapCenterU = 0.35;
let mapCenterV = 0.08;
let hasCenteredInitially = false;
let isDraggingMap = false;
let dragStartX = 0, dragStartY = 0;
let dragMoved = false;

function setMapMode(mode) {
  const prevMode = currentMapMode;
  currentMapMode = mode;
  const isWorld = (mode === 'world');
  const btnWorld = document.getElementById('btnModeWorld');
  const btnLocal = document.getElementById('btnModeLocal');
  if (btnWorld) btnWorld.className = isWorld ? 'map-mode-btn armed' : 'map-mode-btn';
  if (btnLocal) btnLocal.className = !isWorld ? 'map-mode-btn armed' : 'map-mode-btn';
  const wrapWorld = document.getElementById('worldMapWrap');
  const wrapLocal = document.getElementById('localMapWrap');
  if (wrapWorld) wrapWorld.style.display = isWorld ? 'block' : 'none';
  if (wrapLocal) wrapLocal.style.display = !isWorld ? 'block' : 'none';
  const leg = document.getElementById('worldMapLegend');
  if (leg) leg.style.display = isWorld ? 'flex' : 'none';
  const wc = document.getElementById('worldMapControls');
  if (wc) wc.style.display = isWorld ? 'flex' : 'none';
  const lc = document.getElementById('localMapControls');
  if (lc) lc.style.display = !isWorld ? 'flex' : 'none';
  const title = document.getElementById('mapMainTitle');
  if (title) title.innerText = isWorld ? '🗺️ WASTELAND SECTOR MAP & LIVE RADAR' : '🏢 LOCAL MAP & ARCHITECTURAL BLUEPRINT';

  if (isWorld) {
    userManuallySelectedLocal = false;
    if (prevMode === 'local') {
      centerOnPlayer(activeWorldTheater === 'commonwealth' ? 16.0 : 8.0);
    } else {
      drawPipboyMap();
    }
  } else {
    renderLocalInteriorMap();
    setTimeout(() => {
      const p = (viewedAutomapCellId === 'auto') ? getLocalPlayerPosition() : null;
      if (p) {
        if (automapNeedsPlayerCenter || (automapCenterWx === 0 && automapCenterWy === 0)) {
          if (automapZoom < 0.08 || automapZoom > 1.8) automapZoom = 0.28;
          automapCenterWx = p.x;
          automapCenterWy = p.y;
          automapNeedsPlayerCenter = false;
          automapInitialFitted = true;
        }
      } else if (automapTiles.size > 0 && (!automapInitialFitted || (automapCenterWx === 0 && automapCenterWy === 0))) {
        fitAllAutomapTiles();
      }
      drawAutomapCanvas();
      startAutomapAnimation();
    }, 40);
  }
}

function toggleAutoSwitch() {
  autoDoorSwitch = !autoDoorSwitch;
  const btn = document.getElementById('btnAutoSwitch');
  if (btn) {
    btn.className = autoDoorSwitch ? 'map-mode-btn armed' : 'map-mode-btn';
    btn.innerText = `🔄 Auto-Door Switch: ${autoDoorSwitch ? 'ON' : 'OFF'}`;
  }
}

function enterInteriorFromWorld(locId) {
  if (locId) {
    selectedMapLocId = locId;
  }
  userManuallySelectedLocal = true;
  setMapMode('local');
  const wrap = document.getElementById('localMapWrap');
  if (wrap) wrap.scrollIntoView({behavior: 'smooth', block: 'center'});
}

function exitToWorldMap(locId) {
  const targetId = locId || selectedMapLocId;
  userManuallySelectedLocal = false;
  setMapMode('world');

  let targetLoc = null;
  if (targetId) {
    if (appData?.locations) targetLoc = appData.locations.find(l => l.id === targetId);
    if (!targetLoc && appData?.all_pois) targetLoc = appData.all_pois.find(p => p.id === targetId || `poi_${p.refr_fid}` === targetId);
    if (!targetLoc && appData?.floorplans && appData.floorplans[targetId]) {
      const fp = appData.floorplans[targetId];
      if (appData?.locations) targetLoc = appData.locations.find(l => l.name.toLowerCase() === fp.name.toLowerCase());
    }
  }

  const exitZoom = (activeWorldTheater === 'commonwealth') ? 16.0 : 8.0;
  if (targetLoc && targetLoc.coords) {
    centerOnCoords(targetLoc.coords.x, targetLoc.coords.y, exitZoom);
    selectedMapLocId = targetLoc.id;
  } else {
    centerOnPlayer(exitZoom);
  }
}

async function requestLiveLocalMap() {
  try {
    const res = await fetch('/api/request_local_map', {method: 'POST'});
    const data = await res.json();
    if (data.ok) {
      setTimeout(fetchStatus, 350);
    }
  } catch (e) {}
}

let automapZoom = 0.22;
let automapCenterWx = 0, automapCenterWy = 0;
let automapTiles = new Map();
let automapInitialFitted = false;
let lastLiveAutomapCellId = null;
let isDraggingAutomap = false;
let automapDragStartX = 0, automapDragStartY = 0;
let automapPinchDist = 0;
let automapEventsInitialized = false;
let automapCrispMode = true;
let automapSelectedFloor = 'auto'; // 'auto', 'all', or integer floor index (-2, -1, 0, 1...)
let automapPlayerFloor = 0;

function setAutomapFloor(fl) {
  automapSelectedFloor = fl;
  updateFloorControlsUI();
  drawAutomapCanvas();
}

function stepAutomapFloor(delta) {
  const floors = getAvailableAutomapFloors(); // Sorted highest floor first e.g. [1, 0, -1]
  if (floors.length === 0) return;

  let current = (automapSelectedFloor === 'auto' || automapSelectedFloor === 'all') ? automapPlayerFloor : automapSelectedFloor;
  let idx = floors.indexOf(current);
  if (idx === -1) idx = 0;

  // delta > 0 means step UP (toward smaller index in descending list); delta < 0 means step DOWN
  let nextIdx = idx - delta;
  if (nextIdx < 0) nextIdx = 0;
  if (nextIdx >= floors.length) nextIdx = floors.length - 1;

  setAutomapFloor(floors[nextIdx]);
}

function getAvailableAutomapFloors() {
  const set = new Set();
  for (const t of automapTiles.values()) {
    set.add((typeof t.floor === 'number') ? t.floor : 0);
  }
  if (set.size === 0) set.add(0);
  return Array.from(set).sort((a, b) => b - a); // Highest floor first
}

function getEffectiveAutomapFloor() {
  if (automapSelectedFloor === 'all') return automapPlayerFloor;
  if (automapSelectedFloor !== 'auto') return automapSelectedFloor;
  const avail = getAvailableAutomapFloors();
  if (avail.includes(automapPlayerFloor)) return automapPlayerFloor;
  return avail.includes(0) ? 0 : avail[0];
}

function updateFloorControlsUI() {
  const badge = document.getElementById('automapFloorBadge');
  const btnAuto = document.getElementById('btnFloorAuto');
  const btnAll = document.getElementById('btnFloorAll');
  const pillsEl = document.getElementById('automapFloorPills');
  const effectiveFloor = getEffectiveAutomapFloor();

  if (btnAuto) {
    btnAuto.style.background = (automapSelectedFloor === 'auto') ? 'rgba(34,255,85,0.3)' : 'rgba(20,5,5,0.6)';
    btnAuto.style.color = (automapSelectedFloor === 'auto') ? '#ffffff' : '#88d89e';
  }
  if (btnAll) {
    btnAll.style.background = (automapSelectedFloor === 'all') ? 'rgba(255,184,43,0.3)' : 'rgba(20,5,5,0.6)';
    btnAll.style.color = (automapSelectedFloor === 'all') ? '#ffb82b' : '#88d89e';
  }
  if (badge) {
    if (automapSelectedFloor === 'all') {
      badge.innerText = '👁️ ALL FLOORS';
      badge.style.color = '#ffb82b';
      badge.style.borderColor = '#ffb82b';
    } else if (automapSelectedFloor === 'auto') {
      badge.innerText = `● AUTO (F${effectiveFloor})`;
      badge.style.color = '#22ff55';
      badge.style.borderColor = '#22ff55';
    } else {
      badge.innerText = `🛗 FLOOR ${automapSelectedFloor}`;
      badge.style.color = '#00ffff';
      badge.style.borderColor = '#00ffff';
    }
  }
  if (pillsEl) {
    const floors = getAvailableAutomapFloors();
    const sig = floors.join(',') + '|' + automapSelectedFloor + '|' + effectiveFloor + '|' + automapPlayerFloor;
    if (pillsEl.dataset.sig !== sig) {
      pillsEl.dataset.sig = sig;
      if (floors.length <= 1 && floors[0] === 0) {
        pillsEl.innerHTML = '';
      } else {
        pillsEl.innerHTML = floors.map(fl => {
          const isSelected = (automapSelectedFloor !== 'all') && (fl === effectiveFloor);
          const isPlayer = (fl === automapPlayerFloor);
          const bg = isSelected ? 'rgba(34,255,85,0.28)' : 'rgba(4,28,36,0.75)';
          const bd = isSelected ? '#22ff55' : 'rgba(56,214,232,0.55)';
          const col = isSelected ? '#ffffff' : '#7ae7f5';
          const lbl = `F${fl >= 0 ? fl : fl}${isPlayer ? '•' : ''}`;
          return `<button onclick="setAutomapFloor(${fl})" title="Highlight Floor ${fl}${isPlayer ? ' (Current Player Floor)' : ''}" style="padding:2px 6px; font-size:0.68rem; font-family:Consolas,monospace; font-weight:bold; background:${bg}; border:1px solid ${bd}; color:${col}; cursor:pointer; border-radius:3px;">${lbl}</button>`;
        }).join('');
      }
    }
  }
}

function toggleAutomapCrispMode() {
  automapCrispMode = !automapCrispMode;
  const btn = document.getElementById('automapCrispBtn');
  if (btn) btn.innerText = automapCrispMode ? '🔍 Crisp CRT: ON' : '💧 Smooth Filter: ON';
  const canvas = document.getElementById('localAutomapCanvas');
  if (canvas) {
    canvas.style.imageRendering = automapCrispMode ? 'pixelated' : 'auto';
  }
  drawAutomapCanvas();
}

// Indoor Overlay State & Helpers
let showIntCollectibles = true;
let showIntBooks = true;
let showIntLocks = true;
let showIntPA = true;
let showIntDoors = true;
let hideIntDone = false;
const automapMarkersCache = new Map(); // cell_id -> array of markers
let automapMarkerHitboxes = [];        // [{ marker, floorRel, dzM, sx, sy, r }]
let automapNeedsPlayerCenter = true;
let hoveredAutomapMarkerKey = null;    // string key of hovered marker
let automapDownX = 0, automapDownY = 0;
let automapWasDragged = false;

function getAutomapMarkerKey(m) {
  return `${m.kind}:${m.id || ''}:${m.refr_fid || ''}:${Math.round(m.x)}:${Math.round(m.y)}`;
}

function getEffectiveAutomapCellId() {
  if (viewedAutomapCellId && viewedAutomapCellId !== 'auto') return viewedAutomapCellId;
  return (appData && appData.companion && appData.companion.active_cell_id) || '';
}

function getActiveAutomapMarkers() {
  const cid = getEffectiveAutomapCellId();
  if (!cid) return [];
  const liveCid = appData?.companion?.active_cell_id || '';
  if (cid.toLowerCase() === liveCid.toLowerCase() && Array.isArray(appData?.active_interior_markers)) {
    return appData.active_interior_markers;
  }
  return automapMarkersCache.get(cid) || [];
}

async function fetchAutomapMarkers(cellId) {
  if (!cellId || cellId === 'auto') return;
  try {
    const res = await fetch('/api/local_map/markers/' + encodeURIComponent(cellId));
    const data = await res.json();
    if (data && Array.isArray(data.markers)) {
      automapMarkersCache.set(cellId, data.markers);
      if (currentMapMode === 'local') drawAutomapCanvas();
    }
  } catch (e) {}
}

function toggleAutomapLayer(layer) {
  if (layer === 'collectibles') showIntCollectibles = !showIntCollectibles;
  else if (layer === 'books') showIntBooks = !showIntBooks;
  else if (layer === 'locks') showIntLocks = !showIntLocks;
  else if (layer === 'pa') showIntPA = !showIntPA;
  else if (layer === 'doors') showIntDoors = !showIntDoors;
  else if (layer === 'hideDone') hideIntDone = !hideIntDone;
  updateAutomapOverlayButtonsUI();
  drawAutomapCanvas();
}

function updateAutomapOverlayButtonsUI() {
  const setBtn = (id, active, onText, offText, onBg, onCol, onBorder) => {
    const el = document.getElementById(id);
    if (!el) return;
    el.innerText = active ? onText : offText;
    el.style.background = active ? onBg : 'rgba(10,20,12,0.55)';
    el.style.color = active ? onCol : '#6c9c78';
    el.style.borderColor = active ? onBorder : 'rgba(34,255,85,0.28)';
  };
  setBtn('btnIntCollectibles', showIntCollectibles, '🎯 Collectibles & Uniques: ON', '🎯 Collectibles & Uniques: OFF', 'rgba(255,215,0,0.18)', '#fff2a8', '#ffd700');
  setBtn('btnIntBooks', showIntBooks, '📖 Overdue Books & Terminals: ON', '📖 Overdue Books & Terminals: OFF', 'rgba(255,169,77,0.18)', '#ffe0b8', '#ffa94d');
  setBtn('btnIntLocks', showIntLocks, '🔐 Locks & Terminals: ON', '🔐 Locks & Terminals: OFF', 'rgba(255,92,92,0.18)', '#ffb8b8', '#ff5c5c');
  setBtn('btnIntPA', showIntPA, '🛡️ Power Armor: ON', '🛡️ Power Armor: OFF', 'rgba(187,134,252,0.18)', '#e9d6ff', '#bb86fc');
  setBtn('btnIntDoors', showIntDoors, '🚪 Doors & Exits: ON', '🚪 Doors & Exits: OFF', 'rgba(0,229,255,0.18)', '#b8f7ff', '#00e5ff');
  setBtn('btnIntHideDone', hideIntDone, '✅ Hide Done: ON', '✅ Hide Done: OFF', 'rgba(34,255,85,0.25)', '#ffffff', '#22ff55');
}

function isAutomapMarkerVisible(m) {
  if (hideIntDone && m.done) return false;
  const k = m.kind;
  if (k === 'bobblehead' || k === 'magazine' || k === 'unique' || k === 'special' || k === 'eddie_tape' || k === 'star_core' || k === 'caps_stash') {
    return showIntCollectibles;
  }
  if (k === 'overdue_book' || k === 'book_machine') return showIntBooks;
  if (k === 'lock') return showIntLocks;
  if (k === 'power_armor') return showIntPA;
  if (k === 'door') return showIntDoors;
  return true;
}

function isAutomapMarkerToggleable(m) {
  if (!m || !m.id) return false;
  if (m.kind === 'lock' || m.kind === 'power_armor' || m.kind === 'book_machine' || m.kind === 'door' || m.kind === 'caps_stash') return false;
  if (m.id.startsWith('star_core_int_')) return false;
  return true;
}

function buildAutomapFloorZMap() {
  const sums = new Map();
  for (const t of automapTiles.values()) {
    if (typeof t.z !== 'number' || isNaN(t.z)) continue;
    const fl = (typeof t.floor === 'number') ? t.floor : 0;
    const rec = sums.get(fl) || { total: 0, count: 0 };
    rec.total += t.z;
    rec.count += 1;
    sums.set(fl, rec);
  }
  const res = new Map();
  for (const [fl, rec] of sums.entries()) {
    res.set(fl, rec.total / rec.count);
  }
  return res;
}

function getAutomapMarkerStyle(m) {
  switch (m.kind) {
    case 'bobblehead': return { color: '#ffd700', fill: '#332800', icon: '★', shape: 'circle', label: 'Bobblehead', priority: 1 };
    case 'magazine':   return { color: '#00f0ff', fill: '#002c33', icon: '📖', shape: 'diamond', label: 'Skill Magazine', priority: 2 };
    case 'unique':     return { color: '#c77dff', fill: '#260d3d', icon: '⚔', shape: 'diamond', label: 'Unique Item', priority: 2 };
    case 'special':    return { color: '#9eff3b', fill: '#183300', icon: '✦', shape: 'circle', label: 'Special Gear', priority: 2 };
    case 'eddie_tape': return { color: '#ffb82b', fill: '#332000', icon: '📼', shape: 'circle', label: 'Eddie Holotape', priority: 2 };
    case 'star_core':  return { color: '#66d9ff', fill: '#002636', icon: '⭐', shape: 'circle', label: 'Star Core', priority: 2 };
    case 'cappy':      return { color: '#ff6b6b', fill: '#2b0505', icon: '🤠', shape: 'circle', label: 'Hidden Cappy', priority: 2 };
    case 'overdue_book': return { color: '#ffa94d', fill: '#331c00', icon: 'B', shape: 'square', label: 'Overdue Book', priority: 3 };
    case 'book_machine': return { color: '#38d6e8', fill: '#002a33', icon: '▤', shape: 'square', label: 'Book Return Terminal', priority: 2 };
    case 'caps_stash':   return { color: '#ffd700', fill: '#3a2b00', icon: '🪙', shape: 'circle', label: 'Caps Stash', priority: 3 };
    case 'power_armor':  return { color: '#bb86fc', fill: '#240f3d', icon: '🛡', shape: 'shield', label: 'Power Armor', priority: 2 };
    case 'door':         return { color: '#00e5ff', fill: 'rgba(0,20,28,0.92)', icon: '🚪', shape: 'doorway', label: 'Door / Transition', priority: 4 };
    case 'lock': {
      const isTerm = (m.lock_kind || '').toLowerCase().includes('terminal');
      return { color: '#ff5c5c', fill: '#330808', icon: isTerm ? '⌘' : '🔒', shape: 'square', label: `${m.lock_level || 'Locked'} ${m.lock_kind || 'Lock'}`, priority: 4 };
    }
    default: return { color: '#22ff55', fill: '#06260d', icon: '•', shape: 'circle', label: 'Marker', priority: 5 };
  }
}

function updateAutomapTooltipDOM(hit, mouseCssX, mouseCssY, wrapRect) {
  const tip = document.getElementById('automapMarkerTooltip');
  if (!tip) return;
  if (!hit) {
    tip.style.display = 'none';
    return;
  }
  const m = hit.marker;
  const st = getAutomapMarkerStyle(m);
  const doneBadge = m.done
    ? `<span style="color:#22ff55; font-weight:bold;">✓ ${m.kind === 'lock' ? 'UNLOCKED' : (m.kind === 'power_armor' ? 'CLAIMED' : (m.kind === 'caps_stash' ? 'LOOTED' : 'COLLECTED'))}</span>`
    : `<span style="color:${st.color}; font-weight:bold;">● ${m.kind === 'lock' ? 'LOCKED' : (m.kind === 'book_machine' ? 'BOOK RETURN TERMINAL' : (m.kind === 'door' ? 'ENTRANCE / EXIT' : (m.kind === 'caps_stash' ? 'CAPS STASH' : 'UNCOLLECTED')))}</span>`;
  let elevText = '<span style="color:#9effb5;">● Same Floor Level</span>';
  if (hit.floorRel > 0) elevText = `<span style="color:#ffd166;">▲ +${Math.max(1, Math.round(hit.dzM))}m Upstairs</span>`;
  else if (hit.floorRel < 0) elevText = `<span style="color:#7ae7f5;">▼ -${Math.max(1, Math.round(Math.abs(hit.dzM)))}m Downstairs</span>`;

  const subHtml = m.subtitle ? `<div style="color:#aef5be; margin-top:3px;">${m.subtitle}</div>` : '';
  const whereHtml = (m.where && m.where !== m.subtitle) ? `<div style="color:#7fc490; margin-top:3px; font-size:0.70rem;">${m.where}</div>` : '';
  const actionHint = isAutomapMarkerToggleable(m)
    ? `<div style="color:#ffe88a; margin-top:4px; font-size:0.68rem; border-top:1px solid rgba(255,255,255,0.12); padding-top:3px;">Click marker to toggle collected state</div>`
    : ((m.kind === 'door' && m.target_cell_id)
      ? `<div style="color:#7ae7f5; margin-top:4px; font-size:0.68rem; border-top:1px solid rgba(255,255,255,0.12); padding-top:3px;">🚪 Click door to switch map to ${m.target_cell_id === 'Commonwealth' ? 'Commonwealth (World Map)' : (m.title || m.target_cell_id)}</div>`
      : '');

  tip.style.borderColor = m.done ? '#22ff55' : st.color;
  tip.innerHTML = `
    <div style="display:flex; justify-content:space-between; gap:8px; align-items:center;">
      <span style="color:${st.color}; font-weight:bold; text-transform:uppercase; font-size:0.68rem;">${st.label}</span>
      ${doneBadge}
    </div>
    <div style="color:#ffffff; font-weight:bold; font-size:0.82rem; margin-top:2px;">${m.title}</div>
    <div style="margin-top:2px; font-size:0.70rem;">${elevText}</div>
    ${subHtml}
    ${whereHtml}
    ${actionHint}
  `;
  tip.style.display = 'block';
  const leftPos = Math.min(Math.max(10, mouseCssX + 14), Math.max(10, wrapRect.width - 315));
  const topPos = Math.min(Math.max(10, mouseCssY - 12), Math.max(10, wrapRect.height - 135));
  tip.style.left = leftPos + 'px';
  tip.style.top = topPos + 'px';
}

function hitTestAutomapMarker(cssX, cssY) {
  let best = null;
  let bestDist = Infinity;
  for (const h of automapMarkerHitboxes) {
    const d = Math.hypot(cssX - h.sx, cssY - h.sy);
    if (d <= h.r && d < bestDist) {
      best = h;
      bestDist = d;
    }
  }
  return best;
}

function initAutomapEvents() {
  if (automapEventsInitialized) return;
  const canvas = document.getElementById('localAutomapCanvas');
  if (!canvas) return;
  automapEventsInitialized = true;

  canvas.addEventListener('mousedown', e => {
    isDraggingAutomap = true;
    automapDragStartX = e.clientX;
    automapDragStartY = e.clientY;
    automapDownX = e.clientX;
    automapDownY = e.clientY;
    automapWasDragged = false;
    canvas.style.cursor = 'grabbing';
  });

  window.addEventListener('mousemove', e => {
    if (isDraggingAutomap) {
      const dx = e.clientX - automapDragStartX;
      const dy = e.clientY - automapDragStartY;
      if (Math.hypot(e.clientX - automapDownX, e.clientY - automapDownY) > 5) {
        automapWasDragged = true;
      }
      automapDragStartX = e.clientX;
      automapDragStartY = e.clientY;

      const panRot = getAutomapRotationRad();
      const pc = Math.cos(panRot), ps = Math.sin(panRot);
      automapCenterWx -= (dx * pc + dy * ps) / automapZoom;
      automapCenterWy += (dy * pc - dx * ps) / automapZoom;
      updateAutomapTooltipDOM(null);
      drawAutomapCanvas();
      return;
    }

    if (currentMapMode === 'local') {
      const rect = canvas.getBoundingClientRect();
      if (e.clientX >= rect.left && e.clientX <= rect.right && e.clientY >= rect.top && e.clientY <= rect.bottom) {
        const cssX = e.clientX - rect.left;
        const cssY = e.clientY - rect.top;
        const hit = hitTestAutomapMarker(cssX, cssY);
        const newKey = hit ? getAutomapMarkerKey(hit.marker) : null;
        if (newKey !== hoveredAutomapMarkerKey) {
          hoveredAutomapMarkerKey = newKey;
          drawAutomapCanvas();
        }
        canvas.style.cursor = hit ? 'pointer' : 'grab';
        updateAutomapTooltipDOM(hit, cssX, cssY, rect);
      } else if (hoveredAutomapMarkerKey !== null) {
        hoveredAutomapMarkerKey = null;
        updateAutomapTooltipDOM(null);
        drawAutomapCanvas();
      }
    }
  });

  canvas.addEventListener('mouseleave', () => {
    if (!isDraggingAutomap && hoveredAutomapMarkerKey !== null) {
      hoveredAutomapMarkerKey = null;
      updateAutomapTooltipDOM(null);
      drawAutomapCanvas();
    }
  });

  window.addEventListener('mouseup', e => {
    if (!isDraggingAutomap) return;
    isDraggingAutomap = false;
    const c = document.getElementById('localAutomapCanvas');
    if (c) c.style.cursor = 'grab';
    if (!automapWasDragged && currentMapMode === 'local') {
      const rect = canvas.getBoundingClientRect();
      const cssX = e.clientX - rect.left;
      const cssY = e.clientY - rect.top;
      const hit = hitTestAutomapMarker(cssX, cssY);
      if (hit && hit.marker.kind === 'door' && hit.marker.target_cell_id) {
        openDoorDestination(hit.marker);
      } else if (hit && isAutomapMarkerToggleable(hit.marker)) {
        const mId = hit.marker.id;
        toggleCollectible(mId).then(() => {
          const cid = getEffectiveAutomapCellId();
          if (cid) fetchAutomapMarkers(cid);
        });
      }
    }
  });

  canvas.addEventListener('wheel', e => {
    e.preventDefault();
    if (e.ctrlKey) {
      if (e.deltaY < 0) {
        stepAutomapFloor(1); // Ctrl + Scroll Up -> Floor Up
      } else if (e.deltaY > 0) {
        stepAutomapFloor(-1); // Ctrl + Scroll Down -> Floor Down
      }
      return;
    }
    const rect = canvas.getBoundingClientRect();
    const mouseSx = e.clientX - rect.left;
    const mouseSy = e.clientY - rect.top;

    const cursorWx = automapCenterWx + (mouseSx - canvas.width / 2) / automapZoom;
    const cursorWy = automapCenterWy - (mouseSy - canvas.height / 2) / automapZoom;

    const factor = e.deltaY < 0 ? 1.25 : 0.8;
    automapZoom = Math.max(0.01, Math.min(60.0, automapZoom * factor));

    automapCenterWx = cursorWx - (mouseSx - canvas.width / 2) / automapZoom;
    automapCenterWy = cursorWy + (mouseSy - canvas.height / 2) / automapZoom;
    drawAutomapCanvas();
  }, { passive: false });

  canvas.addEventListener('touchstart', e => {
    if (e.touches.length === 1) {
      isDraggingAutomap = true;
      automapDragStartX = e.touches[0].clientX;
      automapDragStartY = e.touches[0].clientY;
    } else if (e.touches.length === 2) {
      isDraggingAutomap = false;
      const dx = e.touches[0].clientX - e.touches[1].clientX;
      const dy = e.touches[0].clientY - e.touches[1].clientY;
      automapPinchDist = Math.hypot(dx, dy);
    }
  }, { passive: true });

  canvas.addEventListener('touchmove', e => {
    if (e.touches.length === 1 && isDraggingAutomap) {
      e.preventDefault();
      const dx = e.touches[0].clientX - automapDragStartX;
      const dy = e.touches[0].clientY - automapDragStartY;
      automapDragStartX = e.touches[0].clientX;
      automapDragStartY = e.touches[0].clientY;

      const panRot = getAutomapRotationRad();
      const pc = Math.cos(panRot), ps = Math.sin(panRot);
      automapCenterWx -= (dx * pc + dy * ps) / automapZoom;
      automapCenterWy += (dy * pc - dx * ps) / automapZoom;
      drawAutomapCanvas();
    } else if (e.touches.length === 2) {
      e.preventDefault();
      const dx = e.touches[0].clientX - e.touches[1].clientX;
      const dy = e.touches[0].clientY - e.touches[1].clientY;
      const newDist = Math.hypot(dx, dy);
      if (automapPinchDist > 5) {
        const factor = newDist / automapPinchDist;
        automapZoom = Math.max(0.01, Math.min(60.0, automapZoom * factor));
        drawAutomapCanvas();
      }
      automapPinchDist = newDist;
    }
  }, { passive: false });

  canvas.addEventListener('touchend', () => {
    isDraggingAutomap = false;
    automapPinchDist = 0;
  });

  window.addEventListener('resize', () => {
    drawAutomapCanvas();
  });
}

function zoomAutomap(factor) {
  automapZoom = Math.max(0.01, Math.min(60.0, automapZoom * factor));
  drawAutomapCanvas();
}

let viewedAutomapCellId = 'auto';

function getLocalPlayerPosition() {
  const currentCell = (viewedAutomapCellId !== 'auto') ? viewedAutomapCellId : (appData?.companion?.active_cell_id || 'Commonwealth');

  // If viewing an interior dungeon/facility
  if (currentCell !== 'Commonwealth') {
    // 1. Live companion protocol stream (HIGHEST PRIORITY - Real-time moving coordinates & heading!)
    const compMarker = appData?.companion?.player_marker;
    if (compMarker && (compMarker.cell_id === currentCell || !compMarker.cell_id)) {
      return {
        x: compMarker.x,
        y: compMarker.y,
        z: compMarker.z || 0,
        floor: (typeof compMarker.floor === 'number') ? compMarker.floor : 0,
        heading: typeof compMarker.heading === 'number' ? compMarker.heading : 0,
        source: 'live_stream',
        cell_id: currentCell
      };
    }
    // 2. Save file interior coords (Fallback if companion not connected)
    if (appData?.interior_coords && (appData.interior_coords.cell_id === currentCell || !appData.interior_coords.cell_id)) {
      return {
        x: appData.interior_coords.x,
        y: appData.interior_coords.y,
        z: appData.interior_coords.z || 0,
        floor: 0,
        heading: 0,
        source: 'save_interior',
        cell_id: currentCell
      };
    }
    // If browsing an archived dungeon where player is not currently present, center of latest tile
    if (automapTiles.size > 0) {
      const tilesArr = Array.from(automapTiles.values());
      const latestTile = tilesArr[tilesArr.length - 1];
      if (latestTile && latestTile.nw && latestTile.ne && latestTile.sw) {
        return {
          x: (latestTile.nw.x + latestTile.ne.x) / 2,
          y: (latestTile.nw.y + latestTile.sw.y) / 2,
          floor: (typeof latestTile.floor === 'number') ? latestTile.floor : 0,
          heading: 0,
          source: 'tile_center',
          cell_id: currentCell
        };
      }
    }
    return null;
  }

  // Otherwise viewing Commonwealth exterior
  const compMarker = appData?.companion?.player_marker;
  if (compMarker && (compMarker.is_exterior || compMarker.cell_id === 'Commonwealth')) {
    return {
      x: compMarker.x,
      y: compMarker.y,
      heading: typeof compMarker.heading === 'number' ? compMarker.heading : 0,
      source: 'live_stream',
      cell_id: 'Commonwealth'
    };
  }

  if (appData?.player_coords && typeof appData.player_coords.x === 'number') {
    return {
      x: appData.player_coords.x,
      y: appData.player_coords.y,
      heading: 0,
      source: 'player_coords',
      cell_id: 'Commonwealth'
    };
  }

  return null;
}

function computeTileBounds(nw, ne, sw) {
  if (!nw || !ne || !sw) return null;
  const c4_x = sw.x + (ne.x - nw.x);
  const c4_y = sw.y + (ne.y - nw.y);
  const min_x = Math.min(nw.x, ne.x, sw.x, c4_x);
  const max_x = Math.max(nw.x, ne.x, sw.x, c4_x);
  const min_y = Math.min(nw.y, ne.y, sw.y, c4_y);
  const max_y = Math.max(nw.y, ne.y, sw.y, c4_y);
  return {
    min_x,
    max_x,
    min_y,
    max_y,
    span_x: max_x - min_x,
    span_y: max_y - min_y
  };
}

function centerAutomapOnPlayer() {
  const p = getLocalPlayerPosition();
  if (p) {
    automapCenterWx = p.x;
    automapCenterWy = p.y;
    drawAutomapCanvas();
  } else {
    fitAllAutomapTiles();
  }
}

let automapAnimTimer = null;
function startAutomapAnimation() {
  if (automapAnimTimer) return;
  automapAnimTimer = setInterval(() => {
    if (currentMapMode === 'local') {
      drawAutomapCanvas();
    } else {
      clearInterval(automapAnimTimer);
      automapAnimTimer = null;
    }
  }, 120);
}

function fitAllAutomapTiles() {
  const canvas = document.getElementById('localAutomapCanvas');
  if (!canvas || (automapTiles.size === 0 && (!automapMarkers || automapMarkers.length === 0))) return;

  const rect = canvas.getBoundingClientRect();
  if (rect.width < 10 || rect.height < 10) {
    // Canvas is hidden or not laid out yet (e.g. world map mode). Defer fitting!
    return;
  }

  let minX = Infinity, maxX = -Infinity;
  let minY = Infinity, maxY = -Infinity;

  const effFloor = getEffectiveAutomapFloor();
  const floorTiles = Array.from(automapTiles.values()).filter(t => ((typeof t.floor === 'number') ? t.floor : 0) === effFloor);
  const tilesToFit = floorTiles.length > 0 ? floorTiles : Array.from(automapTiles.values());
  for (const t of tilesToFit) {
    if (t.min_x < minX) minX = t.min_x;
    if (t.max_x > maxX) maxX = t.max_x;
    if (t.min_y < minY) minY = t.min_y;
    if (t.max_y > maxY) maxY = t.max_y;
  }

  if (minX === Infinity && automapMarkers && automapMarkers.length > 0) {
    for (const m of automapMarkers) {
      if (typeof m.x !== 'number' || typeof m.y !== 'number') continue;
      if (m.x < minX) minX = m.x;
      if (m.x > maxX) maxX = m.x;
      if (m.y < minY) minY = m.y;
      if (m.y > maxY) maxY = m.y;
    }
    if (minX !== Infinity) {
      minX -= 600; maxX += 600;
      minY -= 600; maxY += 600;
    }
  }

  if (minX === Infinity) return;

  automapCenterWx = (minX + maxX) / 2;
  automapCenterWy = (minY + maxY) / 2;

  const spanX = maxX - minX;
  const spanY = maxY - minY;
  const W = rect.width;
  const H = rect.height;

  const fitZoomX = (W * 0.88) / Math.max(100, spanX);
  const fitZoomY = (H * 0.88) / Math.max(100, spanY);
  automapZoom = Math.max(0.02, Math.min(1.2, Math.min(fitZoomX, fitZoomY)));

  automapInitialFitted = true;
  drawAutomapCanvas();
}

async function clearAutomapTiles() {
  const cellName = (viewedAutomapCellId && viewedAutomapCellId !== 'auto') ? viewedAutomapCellId : (appData?.companion?.active_cell_name || 'current zone');
  const ok = confirm(`⚠️ WARNING: This permanently deletes ALL saved local map sections from disk for '${cellName}'.\n\nAre you sure you want to reset the map for this zone?`);
  if (!ok) return;
  await fetch('/api/local_map/clear', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({cell_id: viewedAutomapCellId !== 'auto' ? viewedAutomapCellId : ''})
  });
  automapTiles.clear();
  automapInitialFitted = false;
  updateFloorControlsUI();
  drawAutomapCanvas();
  const tc = document.getElementById('automapTileCount');
  if (tc) tc.innerText = '0';
  const as = document.getElementById('automapAreaSpan');
  if (as) as.innerText = 'Zone maps cleared. Waiting for new data...';
}

async function consolidateCurrentAutomapCell() {
  const cellId = (viewedAutomapCellId && viewedAutomapCellId !== 'auto') ? viewedAutomapCellId : (appData?.companion?.active_cell_id || 'Commonwealth');
  const cellName = (viewedAutomapCellId && viewedAutomapCellId !== 'auto') ? viewedAutomapCellId : (appData?.companion?.active_cell_name || 'current zone');
  const as = document.getElementById('automapAreaSpan');
  if (as) as.innerHTML = '<span style="color:#ffcc00;">⏳ Consolidating map sections per floor level...</span>';
  try {
    const res = await fetch('/api/local_map/consolidate', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({cell_id: cellId})
    });
    const d = await res.json();
    if (d && d.ok) {
      if (d.already_consolidated) {
        alert(`Zone '${cellName}' is already consolidated per floor (${d.tile_count} floor composite${d.tile_count === 1 ? '' : 's'}).`);
      } else {
        alert(
          `✨ Per-floor consolidation complete!\n\n` +
          `${d.processed_tiles} map sections stitched into ${d.floor_count} per-floor composite PNG(s) (${d.composite_size_kb} KB total).\n` +
          `${d.deleted_files} loose tile file(s) cleaned up from disk!`
        );
      }
      await switchAutomapFacility(cellId);
    } else {
      alert('Could not consolidate: ' + (d?.reason || 'Unknown error'));
    }
  } catch (e) {
    alert('Network error while consolidating: ' + e);
  }
}

async function openDoorDestination(marker) {
  const target = marker?.target_cell_id;
  if (!target) return;
  if (target === 'Commonwealth') {
    exitToWorldMap();
    return;
  }
  const sel = document.getElementById('automapFacilitySelect');
  if (sel) {
    let opt = Array.from(sel.options).find(o => o.value === target);
    if (!opt) {
      opt = document.createElement('option');
      opt.value = target;
      opt.text = `🚪 ${marker.title || target} (${target})`;
      sel.appendChild(opt);
    }
    sel.value = target;
  }
  await switchAutomapFacility(target);
}

async function switchAutomapFacility(cellId) {
  if (!cellId) return;
  viewedAutomapCellId = cellId;
  automapTiles.clear();
  automapInitialFitted = false;
  hoveredAutomapMarkerKey = null;
  updateAutomapTooltipDOM(null);

  const targetCell = (cellId === 'auto') ? (appData?.companion?.active_cell_id || 'Commonwealth') : cellId;
  await fetchAutomapMarkers(targetCell);

  try {
    const res = await fetch('/api/local_map/tiles/' + encodeURIComponent(targetCell));
    const data = await res.json();
    if (data && data.tiles) {
      for (const m of data.tiles) {
        const img = new Image();
        img.onload = () => {
          if (currentMapMode === 'local' && (viewedAutomapCellId === cellId || (cellId === 'auto' && viewedAutomapCellId === 'auto'))) {
            drawAutomapCanvas();
          }
          if (!automapInitialFitted && automapTiles.size > 0) {
            fitAllAutomapTiles();
          }
        };
        const ver = encodeURIComponent(m.timestamp || m.original_sections || '1');
        img.src = '/api/local_map/tile/' + encodeURIComponent(targetCell) + '/' + m.id + '?v=' + ver;
        const b = (m.nw && m.ne && m.sw) ? computeTileBounds(m.nw, m.ne, m.sw) : null;
        automapTiles.set(m.id, { ...m, ...(b || {}), img });
      }
    }
  } catch (e) {}

  updateFloorControlsUI();
  drawAutomapCanvas();
  setTimeout(fitAllAutomapTiles, 150);
}

function exportAutomapComposite() {
  if (automapTiles.size === 0) {
    alert('No automap tiles collected yet to export!');
    return;
  }

  const isAll = (automapSelectedFloor === 'all');
  const effFloor = getEffectiveAutomapFloor();
  const exportList = Array.from(automapTiles.values()).filter(t => {
    if (isAll) return true;
    const fl = (typeof t.floor === 'number') ? t.floor : 0;
    return fl === effFloor;
  });
  const tilesToDraw = exportList.length > 0 ? exportList : Array.from(automapTiles.values());

  let minX = Infinity, maxX = -Infinity;
  let minY = Infinity, maxY = -Infinity;

  for (const t of tilesToDraw) {
    if (t.min_x < minX) minX = t.min_x;
    if (t.max_x > maxX) maxX = t.max_x;
    if (t.min_y < minY) minY = t.min_y;
    if (t.max_y > maxY) maxY = t.max_y;
  }

  const spanX = maxX - minX;
  const spanY = maxY - minY;

  let exportScale = 0.5;
  if (spanX * exportScale > 4096 || spanY * exportScale > 4096) {
    exportScale = 4096 / Math.max(spanX, spanY);
  }

  const outW = Math.max(300, Math.floor(spanX * exportScale));
  const outH = Math.max(300, Math.floor(spanY * exportScale));

  const offCanvas = document.createElement('canvas');
  offCanvas.width = outW;
  offCanvas.height = outH;
  const offCtx = offCanvas.getContext('2d');

  offCtx.fillStyle = '#020904';
  offCtx.fillRect(0, 0, outW, outH);

  for (const t of tilesToDraw) {
    if (t.img && t.img.complete && t.img.naturalWidth > 0) {
      if (t.nw && t.ne && t.sw) {
        const nw_ox = (t.nw.x - minX) * exportScale;
        const nw_oy = (maxY - t.nw.y) * exportScale;
        const u_x = (t.ne.x - t.nw.x) * exportScale;
        const u_y = -(t.ne.y - t.nw.y) * exportScale;
        const v_x = (t.sw.x - t.nw.x) * exportScale;
        const v_y = -(t.sw.y - t.nw.y) * exportScale;
        offCtx.save();
        offCtx.translate(nw_ox, nw_oy);
        offCtx.transform(
          u_x / t.width,
          u_y / t.width,
          v_x / t.height,
          v_y / t.height,
          0,
          0
        );
        offCtx.drawImage(t.img, 0, 0);
        offCtx.restore();
      } else {
        const tsx = (t.min_x - minX) * exportScale;
        const tsy = (maxY - t.max_y) * exportScale;
        const tsw = t.span_x * exportScale;
        const tsh = t.span_y * exportScale;
        offCtx.drawImage(t.img, tsx, tsy, tsw, tsh);
      }
    }
  }

  const link = document.createElement('a');
  const floorTag = isAll ? 'AllFloors' : `Floor${effFloor}`;
  link.download = `Fallout4_Stitched_Map_${floorTag}_${Date.now()}.png`;
  link.href = offCanvas.toDataURL('image/png');
  link.click();
}

function toggleAutomapFullscreen() {
  const wrap = document.getElementById('localAutomapCanvasWrap');
  if (!wrap) return;
  if (!document.fullscreenElement) {
    wrap.requestFullscreen().catch(() => {});
  } else {
    document.exitFullscreen().catch(() => {});
  }
}

function getAutomapRotationRad() {
  for (const tile of automapTiles.values()) {
    if (tile && !tile.is_composite && !(tile.id && tile.id.startsWith('composite')) && tile.nw && tile.ne) {
      const dx = tile.ne.x - tile.nw.x;
      const dy = tile.ne.y - tile.nw.y;
      if (Math.hypot(dx, dy) > 10) {
        return Math.atan2(dy, dx);
      }
    }
  }
  return 0;
}

function worldToAutomapScreen(wx, wy, W, H, rot) {
  const rx = (wx - automapCenterWx) * automapZoom;
  const ry = -(wy - automapCenterWy) * automapZoom;
  if (!rot) return { sx: W / 2 + rx, sy: H / 2 + ry };
  const c = Math.cos(rot), s = Math.sin(rot);
  return { sx: W / 2 + rx * c - ry * s, sy: H / 2 + rx * s + ry * c };
}

function drawAutomapCanvas() {
  const canvas = document.getElementById('localAutomapCanvas');
  if (!canvas) return;
  initAutomapEvents();

  const rect = canvas.getBoundingClientRect();
  const dpr = window.devicePixelRatio || 1;
  const targetW = Math.max(10, Math.floor(rect.width * dpr));
  const targetH = Math.max(10, Math.floor(rect.height * dpr));
  if (canvas.width !== targetW || canvas.height !== targetH) {
    canvas.width = targetW;
    canvas.height = targetH;
  }

  const ctx = canvas.getContext('2d');
  ctx.save();
  ctx.scale(dpr, dpr);
  ctx.imageSmoothingEnabled = !automapCrispMode;

  const W = rect.width, H = rect.height;

  // Background
  ctx.fillStyle = '#020904';
  ctx.fillRect(0, 0, W, H);

  // Auto-fit if coordinates are uninitialized
  if (automapTiles.size > 0 && automapCenterWx === 0 && automapCenterWy === 0) {
    fitAllAutomapTiles();
  }

  // 1. Subtle architectural grid lines (every 500 game units = ~7.1 meters)
  const gridSize = 500 * automapZoom;
  if (gridSize > 12) {
    ctx.strokeStyle = 'rgba(34, 255, 85, 0.07)';
    ctx.lineWidth = 1;
    const startX = ((W / 2 - automapCenterWx * automapZoom) % gridSize + gridSize) % gridSize;
    const startY = ((H / 2 + automapCenterWy * automapZoom) % gridSize + gridSize) % gridSize;

    ctx.beginPath();
    for (let x = startX; x < W; x += gridSize) {
      ctx.moveTo(x, 0); ctx.lineTo(x, H);
    }
    for (let y = startY; y < H; y += gridSize) {
      ctx.moveTo(0, y); ctx.lineTo(W, y);
    }
    ctx.stroke();
  }

  // 2. Draw all stitched tiles (Two-pass Z-Floor rendering: Pass 1 cyan ghost blueprints, Pass 2 active emerald floor)
  let loadedCount = 0;
  let minX = Infinity, maxX = -Infinity, minY = Infinity, maxY = -Infinity;
  const effectiveFloor = getEffectiveAutomapFloor();
  const isAllFloorsMode = (automapSelectedFloor === 'all');
  const automapRot = getAutomapRotationRad();

  const orderedAutomapTiles = Array.from(automapTiles.values()).sort((a, b) => {
    const resA = (a.width || 960) / Math.max(1, a.span_x || 3870);
    const resB = (b.width || 960) / Math.max(1, b.span_x || 3870);
    if (Math.abs(resA - resB) > 0.01) return resA - resB; // Low-res legacy backdrop underneath, crisp sectors on top!
    const isRawA = !(a.is_composite || (a.id && a.id.startsWith('composite')));
    const isRawB = !(b.is_composite || (b.id && b.id.startsWith('composite')));
    if (isRawA !== isRawB) return isRawA ? 1 : -1;
    return (a.timestamp || 0) - (b.timestamp || 0);
  });

  for (let pass = 1; pass <= 2; pass++) {
    for (const tile of orderedAutomapTiles) {
      if (pass === 1) {
        if (tile.min_x < minX) minX = tile.min_x;
        if (tile.max_x > maxX) maxX = tile.max_x;
        if (tile.min_y < minY) minY = tile.min_y;
        if (tile.max_y > maxY) maxY = tile.max_y;
      }

      if (tile.img && tile.img.complete && tile.img.naturalWidth > 0) {
        if (pass === 1) loadedCount++;

        let nw_sx, nw_sy, u_sx, u_sy, v_sx, v_sy;
        if (tile.nw && tile.ne && tile.sw) {
          const p_nw = worldToAutomapScreen(tile.nw.x, tile.nw.y, W, H, automapRot);
          const p_ne = worldToAutomapScreen(tile.ne.x, tile.ne.y, W, H, automapRot);
          const p_sw = worldToAutomapScreen(tile.sw.x, tile.sw.y, W, H, automapRot);
          nw_sx = p_nw.sx;
          nw_sy = p_nw.sy;
          u_sx = p_ne.sx - p_nw.sx;
          u_sy = p_ne.sy - p_nw.sy;
          v_sx = p_sw.sx - p_nw.sx;
          v_sy = p_sw.sy - p_nw.sy;
        } else {
          const p_nw = worldToAutomapScreen(tile.min_x, tile.max_y, W, H, automapRot);
          const p_ne = worldToAutomapScreen(tile.min_x + tile.span_x, tile.max_y, W, H, automapRot);
          const p_sw = worldToAutomapScreen(tile.min_x, tile.max_y - tile.span_y, W, H, automapRot);
          nw_sx = p_nw.sx;
          nw_sy = p_nw.sy;
          u_sx = p_ne.sx - p_nw.sx;
          u_sy = p_ne.sy - p_nw.sy;
          v_sx = p_sw.sx - p_nw.sx;
          v_sy = p_sw.sy - p_nw.sy;
        }

        const min_sx = Math.min(nw_sx, nw_sx + u_sx, nw_sx + v_sx, nw_sx + u_sx + v_sx);
        const max_sx = Math.max(nw_sx, nw_sx + u_sx, nw_sx + v_sx, nw_sx + u_sx + v_sx);
        const min_sy = Math.min(nw_sy, nw_sy + u_sy, nw_sy + v_sy, nw_sy + u_sy + v_sy);
        const max_sy = Math.max(nw_sy, nw_sy + u_sy, nw_sy + v_sy, nw_sy + u_sy + v_sy);

        if (max_sx < -50 || min_sx > W + 50 || max_sy < -50 || min_sy > H + 50) continue;

        const tileFloor = (typeof tile.floor === 'number') ? tile.floor : 0;
        const isCurrentFloor = (tileFloor === effectiveFloor);

        // Pass 1 renders non-active floors underneath in steel-cyan tint; Pass 2 renders active floor bright emerald on top
        if (pass === 1 && isCurrentFloor) continue;
        if (pass === 2 && !isCurrentFloor) continue;

        ctx.save();
        if (isCurrentFloor) {
          ctx.globalAlpha = 1.0;
          if ('filter' in ctx) ctx.filter = 'none';
        } else {
          ctx.globalAlpha = isAllFloorsMode ? 0.56 : 0.24;
          if ('filter' in ctx) {
            ctx.filter = isAllFloorsMode
              ? 'hue-rotate(92deg) saturate(0.85) brightness(0.95)'
              : 'hue-rotate(92deg) saturate(0.75) brightness(0.82)';
          }
        }

        ctx.save();
        ctx.imageSmoothingEnabled = (!automapCrispMode || automapZoom < 0.12);
        ctx.translate(nw_sx, nw_sy);
        ctx.transform(
          u_sx / tile.width,
          u_sy / tile.width,
          v_sx / tile.height,
          v_sy / tile.height,
          0,
          0
        );
        ctx.drawImage(tile.img, 0, 0);
        ctx.restore();
        if ('filter' in ctx) ctx.filter = 'none';

        // Only draw sector border frame for live un-consolidated sections (keep composites borderless)
        const isCompTile = Boolean(tile.is_composite || (tile.id && tile.id.startsWith('composite')));
        if (!isCompTile) {
          if (isCurrentFloor) {
            ctx.strokeStyle = 'rgba(34, 255, 85, 0.18)';
            ctx.setLineDash([4, 6]);
          } else {
            ctx.strokeStyle = 'rgba(56, 214, 232, 0.08)';
            ctx.setLineDash([2, 8]);
          }
          ctx.lineWidth = 1;
          ctx.beginPath();
          ctx.moveTo(nw_sx, nw_sy);
          ctx.lineTo(nw_sx + u_sx, nw_sy + u_sy);
          ctx.lineTo(nw_sx + u_sx + v_sx, nw_sy + u_sy + v_sy);
          ctx.lineTo(nw_sx + v_sx, nw_sy + v_sy);
          ctx.closePath();
          ctx.stroke();
          ctx.setLineDash([]);
        }
        ctx.restore();
      }
    }
  }

  // 3. Collect & classify indoor markers for active cell, render off-floor markers before player chevron
  const allCellMarkers = getActiveAutomapMarkers();
  const visibleMarkers = allCellMarkers.filter(isAutomapMarkerVisible);
  const floorZMap = buildAutomapFloorZMap();
  const curFloorZ = floorZMap.get(effectiveFloor);
  const Z_FLOOR_TOL = 145;
  automapMarkerHitboxes = [];

  const preparedMarkers = visibleMarkers.map(m => {
    let floorRel = 0;
    let dzM = 0;
    if (!isAllFloorsMode && typeof curFloorZ === 'number' && typeof m.z === 'number') {
      const dz = m.z - curFloorZ;
      dzM = dz / 70.0;
      if (dz > Z_FLOOR_TOL) floorRel = 1;
      else if (dz < -Z_FLOOR_TOL) floorRel = -1;
    }
    const { sx, sy } = worldToAutomapScreen(m.x, m.y, W, H, automapRot);
    return { marker: m, floorRel, dzM, sx, sy, style: getAutomapMarkerStyle(m) };
  }).sort((a, b) => {
    // Draw dimmed/done/off-floor first, active uncollected collectibles last on top
    const sa = (a.floorRel === 0 ? 10 : 0) + (!a.marker.done ? 5 : 0) - a.style.priority;
    const sb = (b.floorRel === 0 ? 10 : 0) + (!b.marker.done ? 5 : 0) - b.style.priority;
    return sa - sb;
  });

  function drawSingleAutomapMarker(item) {
    const { marker: m, floorRel, sx, sy, style } = item;
    if (sx < -60 || sx > W + 60 || sy < -60 || sy > H + 60) return;

    const isHovered = (hoveredAutomapMarkerKey === getAutomapMarkerKey(m));
    const onFloor = (floorRel === 0 || isAllFloorsMode);
    let alpha = 1.0;
    if (m.done) {
      alpha = onFloor ? 0.82 : 0.55;
    } else if (!onFloor) {
      alpha = (m.kind === 'door') ? 0.88 : 0.50;
    }
    if (isHovered) alpha = 1.0;

    const radius = isHovered ? 13 : (m.kind === 'lock' ? 9 : 11);
    const strokeCol = m.done ? '#d0e2f2' : style.color;
    const fillCol = m.done ? '#18222c' : style.fill;

    ctx.save();
    ctx.globalAlpha = alpha;

    // Outer pulse / highlight ring on uncollected priority markers on active floor
    if (!m.done && onFloor && m.kind !== 'lock' && m.kind !== 'door') {
      const pulse = 0.5 + 0.5 * Math.sin(Date.now() / 360 + sx * 0.02);
      ctx.strokeStyle = style.color;
      ctx.lineWidth = isHovered ? 2.5 : 1.3;
      ctx.globalAlpha = alpha * (isHovered ? 0.95 : (0.28 + 0.35 * pulse));
      ctx.beginPath();
      ctx.arc(sx, sy, radius + (isHovered ? 6 : 3 + pulse * 3), 0, Math.PI * 2);
      ctx.stroke();
      ctx.globalAlpha = alpha;
    }

    if (style.shape === 'doorway') {
      // High-contrast cyan Fallout 4 Pip-Boy Local Map [ ] doorway frame
      const dw = isHovered ? 10 : 8;
      const dh = isHovered ? 12 : 10;
      ctx.fillStyle = fillCol;
      ctx.fillRect(sx - dw, sy - dh, dw * 2, dh * 2);
      ctx.strokeStyle = isHovered ? '#ffffff' : '#00e5ff';
      ctx.lineWidth = isHovered ? 2.6 : 2.1;
      ctx.beginPath();
      ctx.moveTo(sx - dw, sy + dh);
      ctx.lineTo(sx - dw, sy - dh);
      ctx.lineTo(sx + dw, sy - dh);
      ctx.lineTo(sx + dw, sy + dh);
      ctx.stroke();
      ctx.fillStyle = isHovered ? '#ffffff' : '#00e5ff';
      ctx.beginPath();
      ctx.arc(sx + dw * 0.45, sy + 1, 1.7, 0, Math.PI * 2);
      ctx.fill();
    } else {
      // Marker background shape
      ctx.fillStyle = fillCol;
      ctx.strokeStyle = isHovered ? '#ffffff' : strokeCol;
      ctx.lineWidth = isHovered ? 2.4 : 1.7;
      ctx.beginPath();
      if (style.shape === 'diamond') {
        ctx.moveTo(sx, sy - radius);
        ctx.lineTo(sx + radius, sy);
        ctx.lineTo(sx, sy + radius);
        ctx.lineTo(sx - radius, sy);
        ctx.closePath();
      } else if (style.shape === 'square') {
        const r = radius * 0.86;
        ctx.rect(sx - r, sy - r, r * 2, r * 2);
      } else {
        ctx.arc(sx, sy, radius, 0, Math.PI * 2);
      }
      ctx.fill();
      ctx.stroke();

      // Inner symbol or checkmark
      ctx.fillStyle = m.done ? '#ffffff' : '#ffffff';
      ctx.font = m.kind === 'lock' ? 'bold 10px Consolas, sans-serif' : 'bold 11px Consolas, sans-serif';
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.fillText(m.done ? '✓' : style.icon, sx, sy + 0.5);
    }

    // Elevation arrow badge (upstairs / downstairs) when not on active floor
    if (floorRel !== 0) {
      ctx.fillStyle = floorRel > 0 ? '#ffd166' : '#7ae7f5';
      ctx.font = 'bold 10px Consolas, monospace';
      ctx.fillText(floorRel > 0 ? '▲' : '▼', sx + radius + 5, sy - radius + 2);
    }

    ctx.restore();
    automapMarkerHitboxes.push({ marker: m, floorRel, dzM: item.dzM, sx, sy, r: radius + 6 });
  }

  // Draw subtle cyan X=0 and Y=0 coordinate axes for local cell origin (0, 0)
  {
    const { sx: axX, sy: axY } = worldToAutomapScreen(0, 0, W, H, automapRot);
    const L = Math.max(W, H) * 2;
    const cx = Math.cos(automapRot), sx_r = Math.sin(automapRot);
    ctx.save();
    ctx.strokeStyle = 'rgba(0, 229, 255, 0.55)';
    ctx.lineWidth = 1.4;
    ctx.setLineDash([6, 5]);
    // X=0 axis (world Y-axis direction: screen (-sin, cos) rotated)
    ctx.beginPath();
    ctx.moveTo(axX + sx_r * L, axY - cx * L);
    ctx.lineTo(axX - sx_r * L, axY + cx * L);
    ctx.stroke();
    // Y=0 axis (world X-axis direction: screen (cos, sin) rotated)
    ctx.beginPath();
    ctx.moveTo(axX - cx * L, axY - sx_r * L);
    ctx.lineTo(axX + cx * L, axY + sx_r * L);
    ctx.stroke();
    ctx.setLineDash([]);
    ctx.font = 'bold 10px Consolas, monospace';
    ctx.strokeStyle = 'rgba(2, 14, 6, 0.9)';
    ctx.lineWidth = 3;
    ctx.fillStyle = '#80f0ff';
    if (axX >= -40 && axX <= W + 40 && axY >= -40 && axY <= H + 40) {
      ctx.strokeText('X=0', axX + 5, axY - 14);
      ctx.fillText('X=0', axX + 5, axY - 14);
      ctx.strokeText('Y=0', axX - 24, axY - 4);
      ctx.fillText('Y=0', axX - 24, axY - 4);
    }
    if (axX >= -10 && axX <= W + 10 && axY >= -10 && axY <= H + 10) {
      ctx.beginPath();
      ctx.arc(axX, axY, 4, 0, Math.PI * 2);
      ctx.fillStyle = '#00e5ff';
      ctx.fill();
      ctx.strokeStyle = '#021820';
      ctx.lineWidth = 1.4;
      ctx.stroke();
      ctx.strokeStyle = 'rgba(2, 14, 6, 0.9)';
      ctx.lineWidth = 3;
      ctx.fillStyle = '#80f0ff';
      ctx.strokeText('(0, 0)', axX + 6, axY + 12);
      ctx.fillText('(0, 0)', axX + 6, axY + 12);
    }
    ctx.restore();
  }

  // Draw off-floor markers first so active floor + player sit cleanly on top
  for (const item of preparedMarkers) {
    if (item.floorRel !== 0) drawSingleAutomapMarker(item);
  }

  // If no tiles loaded yet, show helpful status banner (still allow markers on grid!)
  if (loadedCount === 0) {
    ctx.fillStyle = '#22ff55';
    ctx.font = '14px Consolas, monospace';
    ctx.textAlign = 'center';
    ctx.fillText(
      preparedMarkers.length > 0
        ? '📍 INDOOR MARKERS LOADED • AWAITING ENGINE AUTOMAP TILES...'
        : '📡 AWAITING LOCAL MAP SNAPSHOT FROM FALLOUT 4...',
      W / 2,
      H / 2 - 10
    );
    ctx.fillStyle = '#88d89e';
    ctx.font = '12px Consolas, monospace';
    ctx.fillText('Connected over TCP Port 27000. Snapshots stitch automatically as you move!', W / 2, H / 2 + 15);
    ctx.textAlign = 'left';
  }

  // Draw active-floor markers
  for (const item of preparedMarkers) {
    if (item.floorRel === 0) drawSingleAutomapMarker(item);
  }

  // Draw non-overlapping compact label pills for uncollected priority items on current floor (or hovered)
  const placedLabelRects = [];
  for (const item of preparedMarkers) {
    const { marker: m, floorRel, sx, sy, style } = item;
    if (sx < -40 || sx > W + 40 || sy < -40 || sy > H + 40) continue;
    const isHovered = (hoveredAutomapMarkerKey === getAutomapMarkerKey(m));
    const isPriorityLabel = !m.done && (floorRel === 0 || isAllFloorsMode || m.kind === 'door') && m.kind !== 'lock' && (m.kind !== 'door' || automapZoom >= 0.05);
    if (!isHovered && !isPriorityLabel) continue;
    if (!isHovered && automapZoom < 0.06 && m.kind === 'overdue_book') continue;

    const shortTitle = m.title.length > 28 ? (m.title.slice(0, 26) + '..') : m.title;
    const coordTag = (typeof m.x === 'number' && typeof m.y === 'number') ? ` (${Math.round(m.x)}, ${Math.round(m.y)})` : '';
    const prefix = floorRel > 0 ? '▲ ' : (floorRel < 0 ? '▼ ' : '');
    const txt = prefix + shortTitle + coordTag;
    ctx.save();
    ctx.font = 'bold 10px Consolas, monospace';
    const tw = ctx.measureText(txt).width;
    const bw = tw + 10;
    const bh = 16;
    const bx = sx + 14;
    const by = sy - bh / 2;

    // Simple vertical overlap check unless hovered
    let overlaps = false;
    if (!isHovered) {
      for (const r of placedLabelRects) {
        if (bx < r.x + r.w + 3 && bx + bw + 3 > r.x && by < r.y + r.h + 2 && by + bh + 2 > r.y) {
          overlaps = true;
          break;
        }
      }
    }
    if (!overlaps) {
      placedLabelRects.push({ x: bx, y: by, w: bw, h: bh });
      ctx.fillStyle = 'rgba(2, 14, 6, 0.90)';
      ctx.strokeStyle = isHovered ? '#ffffff' : (m.done ? '#22ff55' : style.color);
      ctx.lineWidth = isHovered ? 1.5 : 1;
      ctx.fillRect(bx, by, bw, bh);
      ctx.strokeRect(bx, by, bw, bh);
      ctx.fillStyle = m.done ? '#88d89e' : '#ffffff';
      ctx.textAlign = 'left';
      ctx.textBaseline = 'middle';
      ctx.fillText(txt, bx + 5, by + bh / 2 + 0.5);
    }
    ctx.restore();
  }

  // Update summary pill in overlay bar
  const msEl = document.getElementById('automapMarkerSummary');
  if (msEl) {
    const cidNow = getEffectiveAutomapCellId() || 'Zone';
    const remCol = allCellMarkers.filter(m => !m.done && m.kind !== 'lock' && m.kind !== 'book_machine' && m.kind !== 'door').length;
    const lockCount = allCellMarkers.filter(m => !m.done && m.kind === 'lock').length;
    if (allCellMarkers.length === 0) {
      msEl.innerText = `No indoor markers in ${cidNow}`;
      msEl.style.color = '#7aa885';
    } else {
      msEl.innerText = `📍 ${cidNow}: ${remCol} collectible${remCol === 1 ? '' : 's'} left • ${lockCount} lock${lockCount === 1 ? '' : 's'}`;
      msEl.style.color = remCol > 0 ? '#ffd700' : '#9effb5';
    }
  }

  // 3b. Draw Pip-Boy Local Map Player Arrow / Chevron Cursor
  const pPos = getLocalPlayerPosition();
  if (pPos) {
    const { sx: psx, sy: psy } = worldToAutomapScreen(pPos.x, pPos.y, W, H, automapRot);

    // Draw pulsating sonar wave rings centered on player
    const nowTime = Date.now();
    const pulse1 = (nowTime % 1800) / 1800;
    const pulse2 = ((nowTime + 900) % 1800) / 1800;

    ctx.save();

    // Pulse rings
    ctx.strokeStyle = `rgba(34, 255, 85, ${0.70 * (1 - pulse1)})`;
    ctx.lineWidth = 1.6;
    ctx.beginPath();
    ctx.arc(psx, psy, 12 + pulse1 * 30, 0, Math.PI * 2);
    ctx.stroke();

    ctx.strokeStyle = `rgba(34, 255, 85, ${0.45 * (1 - pulse2)})`;
    ctx.lineWidth = 1.2;
    ctx.beginPath();
    ctx.arc(psx, psy, 12 + pulse2 * 30, 0, Math.PI * 2);
    ctx.stroke();

    // Subtle distance ring (10 meters = ~700 units)
    const r10m = 700 * automapZoom;
    if (r10m > 20 && r10m < Math.max(W, H)) {
      ctx.strokeStyle = 'rgba(34, 255, 85, 0.22)';
      ctx.lineWidth = 1;
      ctx.setLineDash([3, 5]);
      ctx.beginPath();
      ctx.arc(psx, psy, r10m, 0, Math.PI * 2);
      ctx.stroke();
      ctx.setLineDash([]);
      ctx.font = '9px Consolas, monospace';
      ctx.fillStyle = 'rgba(34, 255, 85, 0.55)';
      ctx.fillText('10m', psx + 4, psy - r10m + 10);
    }

    // Directional chevron orientation
    ctx.translate(psx, psy);
    const rotRad = ((pPos.heading || 0) * Math.PI) / 180;
    ctx.rotate(rotRad + automapRot);

    // Forward vision cone / flashlight glow
    const coneGrad = ctx.createRadialGradient(0, 0, 4, 0, -45, 65);
    coneGrad.addColorStop(0, 'rgba(34, 255, 85, 0.45)');
    coneGrad.addColorStop(0.5, 'rgba(34, 255, 85, 0.12)');
    coneGrad.addColorStop(1, 'rgba(34, 255, 85, 0)');
    ctx.fillStyle = coneGrad;
    ctx.beginPath();
    ctx.moveTo(0, 0);
    ctx.arc(0, 0, 65, -Math.PI / 2 - 0.45, -Math.PI / 2 + 0.45);
    ctx.closePath();
    ctx.fill();

    // Authentic Pip-Boy Arrow / Chevron shape
    ctx.beginPath();
    ctx.moveTo(0, -18);      // Forward tip
    ctx.lineTo(12, 12);      // Right fin
    ctx.lineTo(0, 4);        // Inverted rear notch
    ctx.lineTo(-12, 12);     // Left fin
    ctx.closePath();

    ctx.fillStyle = '#22ff55';
    ctx.shadowColor = '#22ff55';
    ctx.shadowBlur = 14;
    ctx.fill();

    ctx.strokeStyle = '#ffffff';
    ctx.lineWidth = 2;
    ctx.stroke();

    // Center core dot
    ctx.beginPath();
    ctx.arc(0, 0, 3, 0, Math.PI * 2);
    ctx.fillStyle = '#ffffff';
    ctx.fill();

    ctx.restore();

    // Player Name HUD Badge
    const pName = appData?.latest_save?.player_name || appData?.live_player?.player_name || appData?.stats?.character || 'YOU';
    ctx.font = 'bold 11px Consolas, monospace';
    const tagText = `🎯 ${pName} (You) (${Math.round(pPos.x)}, ${Math.round(pPos.y)})`;
    const tw = ctx.measureText(tagText).width;
    const badgeW = tw + 18;
    const badgeH = 20;
    const badgeX = psx - badgeW / 2;
    const badgeY = psy - 32;

    ctx.fillStyle = 'rgba(2, 14, 6, 0.90)';
    ctx.fillRect(badgeX, badgeY, badgeW, badgeH);
    ctx.strokeStyle = '#22ff55';
    ctx.lineWidth = 1;
    ctx.strokeRect(badgeX, badgeY, badgeW, badgeH);

    ctx.fillStyle = '#ffffff';
    ctx.textAlign = 'center';
    ctx.fillText(tagText, psx, badgeY + 14);
    ctx.textAlign = 'left';
  }

  // 4. Update HUD pill & Scale bar
  const tc = document.getElementById('automapTileCount');
  let compositeCount = 0;
  let origSectionTotal = 0;
  let rawCount = 0;
  for (const t of automapTiles.values()) {
    if (t.is_composite || (t.id && t.id.startsWith('composite'))) {
      compositeCount++;
      origSectionTotal += (t.original_sections || 1);
    } else {
      rawCount++;
    }
  }
  const allConsolidated = (loadedCount > 0 && rawCount === 0 && compositeCount > 0);
  const availFloors = getAvailableAutomapFloors();
  if (tc) {
    if (allConsolidated) {
      tc.innerText = `${compositeCount} floor composite${compositeCount === 1 ? '' : 's'} (${origSectionTotal} sections)`;
    } else if (compositeCount > 0) {
      tc.innerText = `${compositeCount} composite${compositeCount === 1 ? '' : 's'} + ${rawCount} live section${rawCount === 1 ? '' : 's'}`;
    } else {
      tc.innerText = `${loadedCount} ${loadedCount === 1 ? 'section' : 'sections'}`;
    }
  }

  const as = document.getElementById('automapAreaSpan');
  if (as && minX !== Infinity) {
    const wm = Math.round((maxX - minX) / 70.0);
    const hm = Math.round((maxY - minY) / 70.0);
    const flLabel = availFloors.length > 1 ? ` • ${availFloors.length} Floors` : '';
    const stateLabel = allConsolidated ? 'Consolidated per Floor' : 'Live Stream ACTIVE';
    as.innerText = `Area: ${wm}m × ${hm}m${flLabel} • ${stateLabel}`;
  }

  const sb = document.getElementById('automapScaleText');
  if (sb) {
    const px10m = Math.round(700 * automapZoom);
    sb.innerText = `Scale: [ ${px10m} px = 10 meters ]`;
  }
  ctx.restore();
}

function setFloorLevel(idx) {
  activeFloorplanLevel = idx;
  renderLocalInteriorMap();
}

function renderLocalInteriorMap() {
  const container = document.getElementById('localInteriorContent');
  if (!container) return;

  let loc = null;
  if (selectedMapLocId) {
    if (appData?.locations) loc = appData.locations.find(l => l.id === selectedMapLocId);
    if (!loc && appData?.all_pois) loc = appData.all_pois.find(p => p.id === selectedMapLocId || `poi_${p.refr_fid}` === selectedMapLocId);
    if (!loc && appData?.floorplans && appData.floorplans[selectedMapLocId]) {
      const fp = appData.floorplans[selectedMapLocId];
      loc = { id: selectedMapLocId, name: fp.name, cell_id: fp.cell_id, lore: fp.summary, threat: 'High', enemies: 'Hostiles present', items: [] };
    }
  }
  if (!loc) {
    loc = appData?.active_location;
  }

  const comp = appData?.companion || { connected: false, has_local_map: false };
  const hasLiveMap = comp.connected && comp.has_local_map && comp.local_map;

  let fp = null;
  if (loc) {
    if (appData?.floorplans) {
      fp = appData.floorplans[loc.id] || Object.values(appData.floorplans).find(f => f.cell_id === loc.id || (loc.cell_id && f.cell_id === loc.cell_id) || f.name.toLowerCase() === (loc.name || '').toLowerCase());
    }
  }

  if (!loc && !fp && !hasLiveMap) {
    container.innerHTML = `
      <div style="text-align:center; padding:50px 20px; color:#9effb5;">
        <div style="font-size:2rem; margin-bottom:12px;">🏢</div>
        <div style="font-size:1.1rem; font-weight:bold; margin-bottom:8px;">NO INTERIOR SELECTED</div>
        <div style="font-size:0.86rem; color:#88d89e; max-width:540px; margin:0 auto 16px auto; line-height:1.5;">
          Step through any dungeon door in-game (Auto-Door Switch is ON) or tap any building marker on the Commonwealth Map to enter its interior floorplan and local map!
        </div>
        <button class="map-mode-btn armed" onclick="setMapMode('world')">🗺️ Return to Commonwealth Map</button>
      </div>
    `;
    return;
  }

  const facilityName = fp?.name || loc?.name || (hasLiveMap ? 'INTERIOR CELL' : 'UNKNOWN FACILITY');
  const cellId = fp?.cell_id || loc?.cell_id || loc?.id || 'Interior';

  let liveMapHtml = '';
  if (!hasLiveMap) {
    liveMapHtml = `
      <div style="margin-bottom:14px; padding:9px 12px; background:rgba(255,184,43,0.08); border:1px solid rgba(255,184,43,0.35); border-radius:5px; font-size:0.8rem; color:#ffb82b; display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:6px;">
        <span>📡 <b>Companion Stream:</b> Set <i>Gameplay &gt; Pip-Boy App Enabled: ON</i> in your game settings to enable real-time local map streaming!</span>
        <button style="padding:3px 9px; font-size:0.74rem; cursor:pointer;" onclick="requestLiveLocalMap()">Probe Connection</button>
      </div>
    `;
  }

  let blueprintHtml = '';
  if (fp) {
    let levelBtns = '';
    if (fp.levels && fp.levels.length > 1) {
      levelBtns = `
        <div style="display:flex; gap:6px; margin-bottom:10px; flex-wrap:wrap;">
          <span style="font-size:0.82rem; color:#9effb5; align-self:center; margin-right:4px;">Floor Levels:</span>
          ${fp.levels.map((lvl, idx) => `
            <button style="padding:4px 10px; font-size:0.78rem; font-weight:bold; cursor:pointer; border:1.5px solid ${idx === activeFloorplanLevel ? '#22ff55' : 'var(--pip-green-dim)'}; background:${idx === activeFloorplanLevel ? 'var(--pip-green)' : 'rgba(0,0,0,0.4)'}; color:${idx === activeFloorplanLevel ? '#031005' : 'var(--pip-green)'};" onclick="setFloorLevel(${idx})">
              ${lvl.level_name}
            </button>
          `).join('')}
        </div>
      `;
    }

    const curLevel = fp.levels[activeFloorplanLevel] || fp.levels[0];
    const levelSvg = curLevel ? `
      <div class="floorplan-svg-wrap">
        <svg viewBox="${curLevel.svg_viewbox}" xmlns="http://www.w3.org/2000/svg">
          ${curLevel.svg_content}
        </svg>
      </div>
    ` : '';

    let stepsHtml = '';
    if (fp.walkthrough_steps && fp.walkthrough_steps.length > 0) {
      stepsHtml = `
        <div style="margin-top:14px;">
          <div style="font-weight:bold; color:var(--pip-amber); font-size:0.92rem; margin-bottom:10px; display:flex; align-items:center; gap:6px;">
            <span>🚶 STEP-BY-STEP CLEARANCE WALKTHROUGH</span>
          </div>
          <div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(280px, 1fr)); gap:10px;">
            ${fp.walkthrough_steps.map(s => `
              <div style="background:rgba(6,24,12,0.85); border:1px solid var(--pip-green-dim); border-left:3.5px solid #22ff55; border-radius:5px; padding:10px 12px;">
                <div style="font-weight:bold; color:#22ff55; font-size:0.86rem; margin-bottom:4px;">
                  ${s.step}. ${s.title}
                </div>
                <div style="color:#d8ffd9; font-size:0.82rem; line-height:1.45;">
                  ${s.desc}
                </div>
              </div>
            `).join('')}
          </div>
        </div>
      `;
    }

    blueprintHtml = `
      <div style="margin-top:10px;">
        <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:8px;">
          <div style="font-weight:bold; color:#22ff55; font-size:0.92rem;">📐 ARCHITECTURAL BLUEPRINT &amp; ROOM SCHEMATICS</div>
        </div>
        ${levelBtns}
        ${levelSvg}
        ${stepsHtml}
      </div>
    `;
  } else {
    let itemsHtml = '';
    if (loc?.items && loc.items.length > 0) {
      itemsHtml = loc.items.map(renderItemCard).join('');
    } else {
      itemsHtml = `<div style="padding:10px; color:#8cd89e; font-size:0.84rem;">ℹ️ Scavenge this interior cell for ammunition, crafting components, and safe pre-war loot!</div>`;
    }
    const locksHtml = renderLocksBar(loc?.locks);

    blueprintHtml = `
      <div style="margin-top:10px;">
        <div style="margin-bottom:10px; padding:10px 12px; background:rgba(34,255,85,0.06); border-left:3px solid var(--pip-green); font-size:0.86rem; color:#d8ffd9;">
          📜 <b>Interior Field Notes:</b> ${loc?.lore || 'Interior cell. Connects back to the Commonwealth surface.'}
        </div>
        ${locksHtml}
        <div style="margin-top:10px;">
          <div style="font-weight:bold; color:var(--pip-amber); font-size:0.88rem; margin-bottom:6px;">🏆 Collectibles &amp; Valuables in this Interior:</div>
          ${itemsHtml}
        </div>
      </div>
    `;
  }

  container.innerHTML = `
    <div style="display:flex; justify-content:space-between; align-items:center; border-bottom:1.5px solid var(--pip-green); padding-bottom:8px; margin-bottom:12px; flex-wrap:wrap; gap:8px;">
      <div>
        <div style="font-size:1.15rem; font-weight:bold; color:#ffffff; display:flex; align-items:center; gap:8px;">
          <span>📍 ${facilityName.toUpperCase()}</span>
          <span class="badge" style="background:rgba(34,255,85,0.18); border:1px solid #22ff55; color:#22ff55; font-size:0.75rem;">${cellId}</span>
        </div>
        <div style="font-size:0.8rem; color:#9effb5; margin-top:2px;">
          ${loc?.threat ? `⚠️ Threat: ${loc.threat} • ` : ''}${loc?.enemies ? `💀 Enemies: ${loc.enemies}` : ''}
        </div>
      </div>
      <button class="map-mode-btn" style="border-color:#ffb82b; color:#ffb82b;" onclick="exitToWorldMap('${loc?.id || ''}')">
        🚪 Walk Out Door to Commonwealth
      </button>
    </div>

    ${liveMapHtml}
    ${blueprintHtml}
  `;

  setTimeout(() => {
    drawAutomapCanvas();
    if (!automapInitialFitted && automapTiles.size > 0) {
      fitAllAutomapTiles();
    }
  }, 20);
}

function worldToUV(wx, wy) {
  const b = getWorldBounds();
  return {
    u: (wx - b.minX) / b.spanX,
    v: (b.maxY - wy) / b.spanY
  };
}

function centerOnPlayer(z) {
  if (z) mapZoom = z;
  let pWx = null, pWy = null;
  const compMarker = appData?.companion?.player_marker;
  if (compMarker && (compMarker.is_exterior || isExteriorWorldspace(compMarker.cell_id))) {
    if (isFarHarborWorldspace(compMarker.cell_id) && activeWorldTheater !== 'farharbor') {
      setWorldTheater('farharbor', false);
    } else if (isNukaWorldWorldspace(compMarker.cell_id) && activeWorldTheater !== 'nukaworld') {
      setWorldTheater('nukaworld', false);
    } else if (compMarker.cell_id === 'Commonwealth' && activeWorldTheater !== 'commonwealth') {
      setWorldTheater('commonwealth', false);
    }
    pWx = compMarker.x;
    pWy = compMarker.y;
  } else if (appData?.player_coords && appData.player_coords.x !== null) {
    pWx = appData.player_coords.x;
    pWy = appData.player_coords.y;
  }
  if (pWx !== null && pWy !== null) {
    const uv = worldToUV(pWx, pWy);
    mapCenterU = uv.u;
    mapCenterV = uv.v;
  }
  drawPipboyMap();
}

function centerOnCoords(wx, wy, z, questId) {
  if (z) mapZoom = z;
  if (questId) selectedMapQuestId = questId;
  const uv = worldToUV(wx, wy);
  mapCenterU = uv.u;
  mapCenterV = uv.v;
  drawPipboyMap();
  document.getElementById('pipboyMapCanvas').scrollIntoView({behavior: 'smooth', block: 'center'});
}

function zoomMap(factor) {
  mapZoom = Math.max(1.0, Math.min(180.0, mapZoom * factor));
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
  saveMapLayerPrefs();
  syncMapLayerButtons();
  drawPipboyMap();
}

function toggleAllMapMarkers() {
  showAll314Markers = !showAll314Markers;
  saveMapLayerPrefs();
  syncMapLayerButtons();
  drawPipboyMap();
}

function toggleShowAllSettlements() {
  showAllSettlements = !showAllSettlements;
  const btn = document.getElementById('btnShowAllSettlements');
  btn.className = showAllSettlements ? 'armed' : '';
  btn.innerText = showAllSettlements ? 'Show all 28: ON' : 'Show all 28: OFF';
  renderSettlementsList();
    renderFactionGuide();
}

function drawPill(ctx, x, y, w, h, fill, stroke, strokeWidth) {
  const r = 4;
  ctx.save();
  ctx.beginPath();
  if (ctx.roundRect) {
    ctx.roundRect(x, y, w, h, r);
  } else {
    ctx.moveTo(x + r, y);
    ctx.lineTo(x + w - r, y);
    ctx.quadraticCurveTo(x + w, y, x + w, y + r);
    ctx.lineTo(x + w, y + h - r);
    ctx.quadraticCurveTo(x + w, y + h, x + w - r, y + h);
    ctx.lineTo(x + r, y + h);
    ctx.quadraticCurveTo(x, y + h, x, y + h - r);
    ctx.lineTo(x, y + r);
    ctx.quadraticCurveTo(x, y, x + r, y);
    ctx.closePath();
  }
  if (fill) {
    ctx.fillStyle = fill;
    ctx.fill();
  }
  if (stroke) {
    ctx.strokeStyle = stroke;
    ctx.lineWidth = strokeWidth || 1;
    ctx.stroke();
  }
  ctx.restore();
}

let mouseMapX = null;
let mouseMapY = null;
let hoveredSpiderItems = [];
let activeSpiderClusterKey = null;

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

  const activeImg = (activeWorldTheater === 'farharbor') ? fhMapImg : (activeWorldTheater === 'nukaworld' ? nwMapImg : mapImg);
  const isImgLoaded = (activeWorldTheater === 'farharbor') ? fhMapLoaded : (activeWorldTheater === 'nukaworld' ? nwMapLoaded : mapLoaded);
  if (isImgLoaded) {
    ctx.drawImage(activeImg, originX, originY, side, side);
  }

  // 0. Draw Stitched Exterior Local Map Overlays (Explored high-res phosphor engine chunks)
  if (showLocalMapOverlays && outdoorMapTiles.size > 0) {
    const orderedOutdoor = Array.from(outdoorMapTiles.values())
      .filter(t => activeWorldTheater === 'farharbor'
        ? isFarHarborWorldspace(t.cell_id)
        : (activeWorldTheater === 'nukaworld' ? isNukaWorldWorldspace(t.cell_id) : t.cell_id === 'Commonwealth'))
      .sort((a, b) => {
      const resA = (a.width || 960) / Math.max(1, a.span_x || 3870);
      const resB = (b.width || 960) / Math.max(1, b.span_x || 3870);
      if (Math.abs(resA - resB) > 0.01) return resA - resB;
      return (a.timestamp || 0) - (b.timestamp || 0);
    });
    for (const tile of orderedOutdoor) {
      if (tile.img && tile.img.complete && tile.img.naturalWidth > 0) {
        const uv_tl = worldToUV(tile.min_x, tile.max_y);
        const uv_br = worldToUV(tile.max_x, tile.min_y);
        const tsx = originX + uv_tl.u * side;
        const tsy = originY + uv_tl.v * side;
        const tsw = (uv_br.u - uv_tl.u) * side;
        const tsh = (uv_br.v - uv_tl.v) * side;

        if (tsx + tsw < -50 || tsx > W + 50 || tsy + tsh < -50 || tsy > H + 50) continue;

        ctx.drawImage(tile.img, tsx, tsy, tsw, tsh);

        if (mapZoom >= 2.2) {
          ctx.strokeStyle = 'rgba(34, 255, 85, 0.4)';
          ctx.setLineDash([3, 4]);
          ctx.lineWidth = 1.0;
          ctx.strokeRect(tsx, tsy, tsw, tsh);
          ctx.setLineDash([]);
        }
      }
    }
  }

  const labelCandidates = [];
  const deferredPoiLabels = [];
  hoveredSpiderItems = [];

  // 0b. Draw visible cyan X=0 and Y=0 coordinate axes (origin at (0,0))
  {
    const uv0 = worldToUV(0, 0);
    const axX = originX + uv0.u * side;
    const axY = originY + uv0.v * side;
    ctx.save();
    ctx.strokeStyle = 'rgba(0, 229, 255, 0.65)';
    ctx.lineWidth = 1.6;
    ctx.setLineDash([7, 5]);
    if (axX >= -2 && axX <= W + 2) {
      ctx.beginPath();
      ctx.moveTo(axX, 0);
      ctx.lineTo(axX, H);
      ctx.stroke();
    }
    if (axY >= -2 && axY <= H + 2) {
      ctx.beginPath();
      ctx.moveTo(0, axY);
      ctx.lineTo(W, axY);
      ctx.stroke();
    }
    ctx.setLineDash([]);
    ctx.font = 'bold 11px Consolas, monospace';
    ctx.strokeStyle = 'rgba(2, 14, 6, 0.9)';
    ctx.lineWidth = 3;
    ctx.fillStyle = '#80f0ff';
    if (axX >= 0 && axX <= W) {
      ctx.strokeText('X=0', axX + 5, 16);
      ctx.fillText('X=0', axX + 5, 16);
    }
    if (axY >= 0 && axY <= H) {
      ctx.strokeText('Y=0', 8, axY - 5);
      ctx.fillText('Y=0', 8, axY - 5);
    }
    if (axX >= -10 && axX <= W + 10 && axY >= -10 && axY <= H + 10) {
      ctx.beginPath();
      ctx.arc(axX, axY, 4.2, 0, Math.PI * 2);
      ctx.fillStyle = '#00e5ff';
      ctx.fill();
      ctx.strokeStyle = '#021820';
      ctx.lineWidth = 1.5;
      ctx.stroke();
      ctx.strokeStyle = 'rgba(2, 14, 6, 0.9)';
      ctx.lineWidth = 3;
      ctx.fillStyle = '#80f0ff';
      ctx.strokeText('(0, 0)', axX + 7, axY + 13);
      ctx.fillText('(0, 0)', axX + 7, axY + 13);
    }
    ctx.restore();
  }

  // 1. Draw all vanilla map markers for the active worldspace
  const activeMarkers = (activeWorldTheater === 'farharbor')
    ? farharborMarkersData
    : (activeWorldTheater === 'nukaworld' ? nukaworldMarkersData : allMarkersData);
  if (showAll314Markers && activeMarkers.length > 0) {
    for (const m of activeMarkers) {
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

        labelCandidates.push({
          id: `poi_${m.refr_fid}`,
          name: m.name,
          displayTitle: `${m.name} (${Math.round(m.x)}, ${Math.round(m.y)})`,
          sx: sx,
          sy: sy,
          color: '#ffffff',
          isSelected: true,
          priority: 90,
          kind: 'poi',
          raw: m
        });
      } else {
        ctx.fillStyle = 'rgba(34, 255, 85, 0.45)';
        ctx.beginPath();
        ctx.arc(sx, sy, 2.8, 0, Math.PI * 2);
        ctx.fill();

        if (mapZoom >= 2.8) {
          deferredPoiLabels.push({
            id: `poi_${m.refr_fid}`,
            name: m.name,
            displayTitle: `${m.name} (${Math.round(m.x)}, ${Math.round(m.y)})`,
            sx: sx,
            sy: sy,
            color: 'rgba(180, 255, 200, 0.85)',
            isSelected: false,
            priority: 30,
            kind: 'poi',
            raw: m
          });
        }
      }
    }
  }

  // 2. Draw owned Settlements as distinct house squares (filtered to active worldspace)
  if (showSettlementMarkers && appData && appData.settlements) {
    for (const st of appData.settlements) {
      if ((st.worldspace || 'commonwealth') !== activeWorldTheater) continue;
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

      const isSel = (selectedMapLocId === (st.id || st.name));
      if (st.owned && (mapZoom >= 1.6 || hasWarn || isSel)) {
        labelCandidates.push({
          id: st.id || st.name,
          name: st.name,
          displayTitle: `🏠 ${st.name}${st.owned ? ` (${st.happiness}%)` : ''} (${Math.round(st.x)}, ${Math.round(st.y)})`,
          sx: sx,
          sy: sy,
          color: hasWarn ? '#ffaa44' : '#a8ffbe',
          isSelected: isSel,
          priority: isSel ? 92 : 60,
          kind: 'settlement',
          raw: st
        });
      }

      // 2b. Render built Stores, Crafting Workstations & Utility stations inside owned settlements when zoomed in
      if (st.owned && showBaseStations && mapZoom >= 2.1 && Array.isArray(st.facilities)) {
        for (let fi = 0; fi < st.facilities.length; fi++) {
          const fac = st.facilities[fi];
          if (fac.x === undefined || fac.y === undefined) continue;
          if (fac.kind === 'barber' || fac.kind === 'surgery') continue;
          const fuv = worldToUV(fac.x, fac.y);
          const fsx = originX + fuv.u * side;
          const fsy = originY + fuv.v * side;
          if (fsx < -30 || fsx > W + 30 || fsy < -30 || fsy > H + 30) continue;

          const isStore = fac.category === 'store';
          const isUtil = fac.category === 'utility';
          const pinCol = isStore ? '#ffd166' : (isUtil ? '#b5ff6b' : '#5ce1e6');
          const mr = isStore ? 4.5 : 3.6;

          ctx.fillStyle = pinCol;
          ctx.strokeStyle = '#031206';
          ctx.lineWidth = 1.2;
          if (isStore) {
            ctx.fillRect(fsx - mr, fsy - mr, mr * 2, mr * 2);
            ctx.strokeRect(fsx - mr, fsy - mr, mr * 2, mr * 2);
          } else {
            ctx.beginPath();
            ctx.arc(fsx, fsy, mr, 0, Math.PI * 2);
            ctx.fill();
            ctx.stroke();
          }

          if (mapZoom >= 3.2) {
            labelCandidates.push({
              id: `fac_${st.refr_fid}_${fi}`,
              name: `${fac.label} (${st.name})`,
              displayTitle: `${fac.icon || '🛠️'} ${fac.label}`,
              sx: fsx,
              sy: fsy,
              color: pinCol,
              isSelected: false,
              priority: isStore ? 68 : 48,
              kind: 'settlement_facility',
              raw: { ...fac, settlement_name: st.name, settlement_id: st.id || st.name }
            });
          }
        }
      }
    }
  }

  if ((activeWorldTheater === 'farharbor' && appData?.farharbor_extras) || (activeWorldTheater === 'nukaworld' && appData?.nukaworld_extras)) {
    const dlcExtras = (activeWorldTheater === 'farharbor') ? appData.farharbor_extras : appData.nukaworld_extras;
    const dlcMags = (activeWorldTheater === 'farharbor') ? dlcExtras.almanacs : dlcExtras.scav_magazines;
    if (showPAMarkers && Array.isArray(dlcExtras.power_armors)) {
      for (const pa of dlcExtras.power_armors) {
        const uv = worldToUV(pa.x, pa.y);
        const sx = originX + uv.u * side;
        const sy = originY + uv.v * side;
        if (sx < -30 || sx > W + 30 || sy < -30 || sy > H + 30) continue;
        ctx.fillStyle = '#c466ff';
        ctx.strokeStyle = '#ffffff';
        ctx.lineWidth = 1.6;
        ctx.beginPath();
        ctx.moveTo(sx, sy - 7);
        ctx.lineTo(sx + 6, sy);
        ctx.lineTo(sx, sy + 7);
        ctx.lineTo(sx - 6, sy);
        ctx.closePath();
        ctx.fill();
        ctx.stroke();
        labelCandidates.push({
          id: `dlc_pa_${pa.refr_fid}`,
          name: pa.name,
          displayTitle: `🛡️ ${pa.name}`,
          sx, sy,
          color: '#e9c7ff',
          isSelected: false,
          priority: 82,
          kind: 'power_armor',
          raw: pa
        });
      }
    }
    if (showCollectibleMarkers && Array.isArray(dlcMags)) {
      for (const alm of dlcMags) {
        const uv = worldToUV(alm.x, alm.y);
        const sx = originX + uv.u * side;
        const sy = originY + uv.v * side;
        if (sx < -30 || sx > W + 30 || sy < -30 || sy > H + 30) continue;
        ctx.fillStyle = '#22ff55';
        ctx.strokeStyle = '#041a08';
        ctx.lineWidth = 1.6;
        ctx.beginPath();
        ctx.arc(sx, sy, 5.5, 0, Math.PI * 2);
        ctx.fill();
        ctx.stroke();
        labelCandidates.push({
          id: `dlc_mag_${alm.refr_fid}`,
          name: alm.name,
          displayTitle: `📚 ${alm.name}`,
          sx, sy,
          color: '#a8ffbe',
          isSelected: false,
          priority: 80,
          kind: 'collectible',
          raw: alm
        });
      }
    }
    if (showCollectibleMarkers && Array.isArray(dlcExtras.star_cores)) {
      for (const sc of dlcExtras.star_cores) {
        const uv = worldToUV(sc.x, sc.y);
        const sx = originX + uv.u * side;
        const sy = originY + uv.v * side;
        if (sx < -30 || sx > W + 30 || sy < -30 || sy > H + 30) continue;
        ctx.fillStyle = '#66d9ff';
        ctx.strokeStyle = '#002636';
        ctx.lineWidth = 1.6;
        ctx.beginPath();
        ctx.arc(sx, sy, 5.5, 0, Math.PI * 2);
        ctx.fill();
        ctx.stroke();
        labelCandidates.push({
          id: `nw_sc_${sc.low24}`,
          name: sc.name,
          displayTitle: `⭐ ${sc.name}`,
          sx, sy,
          color: '#ccf2ff',
          isSelected: false,
          priority: 79,
          kind: 'star_core',
          raw: sc
        });
      }
    }
    if (showCollectibleMarkers && Array.isArray(dlcExtras.hidden_cappys)) {
      for (const cp of dlcExtras.hidden_cappys) {
        const uv = worldToUV(cp.x, cp.y);
        const sx = originX + uv.u * side;
        const sy = originY + uv.v * side;
        if (sx < -30 || sx > W + 30 || sy < -30 || sy > H + 30) continue;
        ctx.fillStyle = '#ff6b6b';
        ctx.strokeStyle = '#2b0505';
        ctx.lineWidth = 1.6;
        ctx.beginPath();
        ctx.arc(sx, sy, 5.5, 0, Math.PI * 2);
        ctx.fill();
        ctx.stroke();
        labelCandidates.push({
          id: `nw_cp_${cp.low24}`,
          name: cp.name,
          displayTitle: `🤠 ${cp.name}`,
          sx, sy,
          color: '#ffd6d6',
          isSelected: false,
          priority: 79,
          kind: 'cappy',
          raw: cp
        });
      }
    }
    if (showCollectibleMarkers && Array.isArray(dlcExtras.recipes)) {
      for (const rc of dlcExtras.recipes) {
        const uv = worldToUV(rc.x, rc.y);
        const sx = originX + uv.u * side;
        const sy = originY + uv.v * side;
        if (sx < -30 || sx > W + 30 || sy < -30 || sy > H + 30) continue;
        ctx.fillStyle = '#ff77dd';
        ctx.strokeStyle = '#2b0522';
        ctx.lineWidth = 1.6;
        ctx.beginPath();
        ctx.arc(sx, sy, 5.5, 0, Math.PI * 2);
        ctx.fill();
        ctx.stroke();
        labelCandidates.push({
          id: `nw_rc_${rc.low24}`,
          name: rc.name,
          displayTitle: `🥤 ${rc.name}`,
          sx, sy,
          color: '#ffc7f0',
          isSelected: false,
          priority: 79,
          kind: 'collectible',
          raw: rc
        });
      }
    }
    if (showLockMarkers && Array.isArray(dlcExtras.locks)) {
      for (const lk of dlcExtras.locks) {
        const uv = worldToUV(lk.x, lk.y);
        const sx = originX + uv.u * side;
        const sy = originY + uv.v * side;
        if (sx < -30 || sx > W + 30 || sy < -30 || sy > H + 30) continue;
        const isMaster = lk.level === 'Master' || lk.level === 'Expert';
        ctx.fillStyle = isMaster ? '#ff5c5c' : '#ffb82b';
        ctx.strokeStyle = '#1a0606';
        ctx.lineWidth = 1.2;
        ctx.fillRect(sx - 3.5, sy - 3.5, 7, 7);
        ctx.strokeRect(sx - 3.5, sy - 3.5, 7, 7);
        if (mapZoom >= 2.2 || isMaster) {
          labelCandidates.push({
            id: `dlc_lk_${lk.refr_fid}`,
            name: `${lk.level}: ${lk.name}`,
            displayTitle: `🔐 ${lk.level}: ${lk.name}`,
            sx, sy,
            color: isMaster ? '#ffb8b8' : '#ffe8b3',
            isSelected: false,
            priority: isMaster ? 58 : 42,
            kind: 'lock',
            raw: lk
          });
        }
      }
    }
    if (activeWorldTheater === 'nukaworld' && Array.isArray(dlcExtras.park_territories)) {
      renderNukaParkTerritories();
      for (const pk of dlcExtras.park_territories) {
        const uv = worldToUV(pk.x, pk.y);
        const sx = originX + uv.u * side;
        const sy = originY + uv.v * side;
        if (sx < -30 || sx > W + 30 || sy < -30 || sy > H + 30) continue;
        ctx.save();
        ctx.fillStyle = pk.color;
        ctx.strokeStyle = '#071209';
        ctx.lineWidth = 2;
        ctx.beginPath();
        ctx.moveTo(sx - 6, sy + 7);
        ctx.lineTo(sx - 6, sy - 8);
        ctx.lineTo(sx + 7, sy - 4);
        ctx.lineTo(sx - 6, sy);
        ctx.stroke();
        ctx.fill();
        ctx.restore();
        labelCandidates.push({
          id: `nw_park_${pk.key}`,
          name: pk.name,
          displayTitle: `${pk.gang_id ? '🚩' : '🏳️'} ${pk.name}: ${pk.gang_name}`,
          sx, sy,
          color: pk.color,
          isSelected: false,
          priority: 86,
          kind: 'park_territory',
          raw: pk
        });
      }
    }
  }

  if (activeWorldTheater === 'commonwealth') {
  // 3. Draw Power Armor spawns as purple diamonds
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
        labelCandidates.push({
          id: `pa_${pa.refr_hex}`,
          name: pa.name,
          displayTitle: `🛡️ PA (${pa.suit_label})`,
          sx: sx,
          sy: sy,
          color: '#e0b3ff',
          isSelected: false,
          priority: 50,
          kind: 'pa',
          raw: pa
        });
      }
    }
  }

  // 3b. Draw Freedom Trail red-brick route (Boston Common -> Old North Church -> Bunker Hill)
  if (showFreedomTrail && appData && appData.freedom_trail && Array.isArray(appData.freedom_trail.path) && appData.freedom_trail.path.length > 1) {
    const ftPts = appData.freedom_trail.path;
    ctx.save();
    ctx.lineCap = 'round';
    ctx.lineJoin = 'round';
    ctx.beginPath();
    for (let i = 0; i < ftPts.length; i++) {
      const uv = worldToUV(ftPts[i][0], ftPts[i][1]);
      const px = originX + uv.u * side;
      const py = originY + uv.v * side;
      if (i === 0) ctx.moveTo(px, py);
      else ctx.lineTo(px, py);
    }
    ctx.strokeStyle = 'rgba(20, 0, 0, 0.78)';
    ctx.lineWidth = Math.max(3.5, Math.min(6.5, mapZoom * 1.4));
    ctx.stroke();
    ctx.setLineDash([7, 5]);
    ctx.strokeStyle = '#ff4444';
    ctx.lineWidth = Math.max(2.0, Math.min(4.2, mapZoom * 0.9));
    ctx.stroke();
    ctx.setLineDash([]);
    if (Array.isArray(appData.freedom_trail.markers) && mapZoom >= 2.0) {
      for (const fm of appData.freedom_trail.markers) {
        const uv = worldToUV(fm.x, fm.y);
        const fx = originX + uv.u * side;
        const fy = originY + uv.v * side;
        if (fx < -20 || fx > W + 20 || fy < -20 || fy > H + 20) continue;
        ctx.fillStyle = '#ff4444';
        ctx.strokeStyle = '#ffffff';
        ctx.lineWidth = 1.4;
        ctx.beginPath();
        ctx.arc(fx, fy, 4.2, 0, Math.PI * 2);
        ctx.fill();
        ctx.stroke();
      }
    }
    ctx.restore();
  }

  // 4. Draw Unmarked Secrets as bright cyan circles with eye glyphs
  if (showUnmarkedSecrets && appData && appData.unmarked_secrets) {
    for (const sec of appData.unmarked_secrets) {
      const uv = worldToUV(sec.x, sec.y);
      const sx = originX + uv.u * side;
      const sy = originY + uv.v * side;
      if (sx < -40 || sx > W + 40 || sy < -40 || sy > H + 40) continue;

      const isSelected = (selectedMapLocId === sec.id);
      const r = isSelected ? 8.0 : 5.8;

      ctx.fillStyle = isSelected ? '#ffffff' : '#00e5ff';
      ctx.strokeStyle = '#021820';
      ctx.lineWidth = isSelected ? 2.5 : 1.8;

      ctx.beginPath();
      ctx.arc(sx, sy, r, 0, Math.PI * 2);
      ctx.fill();
      ctx.stroke();

      if (isSelected || mapZoom >= 1.6) {
        labelCandidates.push({
          id: sec.id,
          name: sec.name,
          displayTitle: `👁️ ${sec.name} (${Math.round(sec.x)}, ${Math.round(sec.y)})`,
          sx: sx,
          sy: sy,
          color: isSelected ? '#ffffff' : '#80f0ff',
          isSelected: isSelected,
          priority: isSelected ? 96 : 80,
          kind: 'secret',
          raw: sec
        });
      }
    }
  }

  // 4b. Draw unlooted exterior Caps Stashes as crisp gold coin pins
  if (showCapsStashes && appData && appData.caps_stashes && appData.caps_stashes.items) {
    ctx.save();
    for (const cs of appData.caps_stashes.items) {
      if (cs.collected) continue;
      const uv = worldToUV(cs.x, cs.y);
      const sx = originX + uv.u * side;
      const sy = originY + uv.v * side;
      if (sx < -30 || sx > W + 30 || sy < -30 || sy > H + 30) continue;

      const r = mapZoom >= 2.6 ? 5.2 : 4.2;
      ctx.fillStyle = '#ffd700';
      ctx.strokeStyle = '#3b2600';
      ctx.lineWidth = 1.6;
      ctx.beginPath();
      ctx.arc(sx, sy, r, 0, Math.PI * 2);
      ctx.fill();
      ctx.stroke();

      // Inner coin highlight
      ctx.fillStyle = '#fff5b8';
      ctx.beginPath();
      ctx.arc(sx - r * 0.25, sy - r * 0.25, Math.max(1.0, r * 0.28), 0, Math.PI * 2);
      ctx.fill();

      if (mapZoom >= 2.6) {
        labelCandidates.push({
          id: cs.id,
          name: `Caps Stash (${cs.location})`,
          displayTitle: `🪙 Caps Stash`,
          sx: sx,
          sy: sy,
          color: '#ffe566',
          isSelected: false,
          priority: 42,
          kind: 'caps_stash',
          raw: cs
        });
      }
    }
    ctx.restore();
  }

  // 4d. Draw exact-coordinate exterior Commonwealth Bobbleheads, Skill Magazines & Unique Gear when zoomed in
  if (appData && appData.exterior_collectibles && mapZoom >= 2.0 && (showBobbleMarkers || showCollectibleMarkers)) {
    ctx.save();
    for (const ec of appData.exterior_collectibles) {
      if (ec.collected) continue;
      const isBob = (ec.type === 'bobblehead');
      if (isBob && !showBobbleMarkers) continue;
      if (!isBob && !showCollectibleMarkers) continue;
      const uv = worldToUV(ec.x, ec.y);
      const sx = originX + uv.u * side;
      const sy = originY + uv.v * side;
      if (sx < -30 || sx > W + 30 || sy < -30 || sy > H + 30) continue;

      const r = mapZoom >= 2.8 ? 6.5 : 5.2;
      const col = isBob ? '#ffd700' : (ec.type === 'unique' || ec.type === 'special' ? '#c77dff' : '#00f0ff');
      const glyph = isBob ? '🎯' : (ec.type === 'unique' || ec.type === 'special' ? '⚔️' : '📖');

      ctx.fillStyle = col;
      ctx.strokeStyle = '#041418';
      ctx.lineWidth = 1.6;
      ctx.beginPath();
      if (isBob) {
        ctx.arc(sx, sy, r, 0, Math.PI * 2);
      } else {
        ctx.moveTo(sx, sy - r);
        ctx.lineTo(sx + r, sy);
        ctx.lineTo(sx, sy + r);
        ctx.lineTo(sx - r, sy);
        ctx.closePath();
      }
      ctx.fill();
      ctx.stroke();

      labelCandidates.push({
        id: ec.id,
        name: `${ec.title} (${ec.loc_name})`,
        displayTitle: `${glyph} ${ec.title}`,
        sx: sx,
        sy: sy,
        color: col,
        isSelected: false,
        priority: isBob ? 92 : 76,
        kind: 'exterior_collectible',
        raw: ec
      });
    }
    ctx.restore();
  }

  // 4c. Draw individual exterior Commonwealth locked safes, containers, doors & terminals
  if (showLockMarkers && appData && appData.exterior_locks) {
    ctx.save();
    for (const lk of appData.exterior_locks) {
      if (lk.unlocked) continue;
      const uv = worldToUV(lk.x, lk.y);
      const sx = originX + uv.u * side;
      const sy = originY + uv.v * side;
      if (sx < -30 || sx > W + 30 || sy < -30 || sy > H + 30) continue;

      const isTerm = (lk.kind === 'Terminal');
      const sz = mapZoom >= 2.6 ? 5.0 : 3.8;
      const col = lk.level === 'Master' ? '#ff3b3b' : (lk.level === 'Expert' ? '#ff6b4a' : (lk.level === 'Advanced' ? '#ff944d' : '#ffb84d'));
      ctx.fillStyle = col;
      ctx.strokeStyle = '#1f0505';
      ctx.lineWidth = 1.4;
      ctx.fillRect(sx - sz, sy - sz, sz * 2, sz * 2);
      ctx.strokeRect(sx - sz, sy - sz, sz * 2, sz * 2);

      if (mapZoom >= 2.4) {
        const glyph = isTerm ? '⌘' : '🔒';
        labelCandidates.push({
          id: lk.id,
          name: `${lk.level}: ${lk.name} (${lk.location})`,
          displayTitle: `${glyph} ${lk.level}: ${lk.name}`,
          sx: sx,
          sy: sy,
          color: '#ffb8b8',
          isSelected: false,
          priority: lk.level === 'Master' ? 56 : (lk.level === 'Expert' ? 50 : 40),
          kind: 'exterior_lock',
          raw: lk
        });
      }
    }
    ctx.restore();
  }

  // 5. Draw collectible & lock locations
  if (appData && appData.locations && (showBobbleMarkers || showCollectibleMarkers || showLockMarkers)) {
    for (const loc of appData.locations) {
      if (!loc.coords) continue;
      const uv = worldToUV(loc.coords.x, loc.coords.y);
      const sx = originX + uv.u * side;
      const sy = originY + uv.v * side;
      if (sx < -40 || sx > W + 40 || sy < -40 || sy > H + 40) continue;

      const hasUncolBobble = showBobbleMarkers && loc.items.some(i => i.type === 'bobblehead' && !i.collected);
      const hasUncolOther = showCollectibleMarkers && loc.items.some(i => i.type !== 'bobblehead' && !i.collected);
      const hasLocked = showLockMarkers && (loc.locked_count > 0);
      const isSelected = (selectedMapLocId === loc.id) || (appData.active_location && appData.active_location.id === loc.id);

      if (!hasUncolBobble && !hasUncolOther && !hasLocked && !isSelected) continue;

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
        const prefix = hasUncolBobble ? '🎯 ' : (hasUncolOther ? '⭐ ' : '🔐 ');
        const coordSuffix = loc.coords ? ` (${Math.round(loc.coords.x)}, ${Math.round(loc.coords.y)})` : '';
        labelCandidates.push({
          id: loc.id,
          name: loc.name,
          displayTitle: `${prefix}${loc.name}${coordSuffix}`,
          sx: sx,
          sy: sy,
          color: isSelected ? '#ffffff' : color,
          isSelected: isSelected,
          priority: isSelected ? 95 : (hasUncolBobble ? 75 : 65),
          kind: 'location',
          raw: loc
        });
      }
    }
  }

  // 5b. Highlight all 10 Eddie Winter Tapes & Andrew Station bunker when Eddie Winter tab is selected
  if (currentFilter === 'eddie_winter' && appData?.eddie_winter) {
    const ew = appData.eddie_winter;
    for (const tape of ew.tapes) {
      const uv = worldToUV(tape.x, tape.y);
      const sx = originX + uv.u * side;
      const sy = originY + uv.v * side;
      if (sx < -40 || sx > W + 40 || sy < -40 || sy > H + 40) continue;

      const isCol = tape.collected;
      const r = isCol ? 6 : 8;

      ctx.strokeStyle = isCol ? '#22ff55' : '#ffb82b';
      ctx.lineWidth = isCol ? 1.5 : 2.5;
      ctx.beginPath();
      ctx.arc(sx, sy, r + 3, 0, Math.PI * 2);
      ctx.stroke();

      ctx.fillStyle = isCol ? 'rgba(34, 255, 85, 0.45)' : '#ffb82b';
      ctx.beginPath();
      ctx.arc(sx, sy, r, 0, Math.PI * 2);
      ctx.fill();

      labelCandidates.push({
        id: tape.id,
        name: tape.title,
        displayTitle: `${isCol ? '✓ ' : '📼 '}Tape #${tape.number}: ${tape.loc_name}`,
        sx: sx,
        sy: sy,
        color: isCol ? '#a8ffbe' : '#ffe8b3',
        isSelected: false,
        priority: 95,
        kind: 'eddie_tape',
        raw: tape
      });
    }

    if (ew.bunker) {
      const buv = worldToUV(ew.bunker.x, ew.bunker.y);
      const bsx = originX + buv.u * side;
      const bsy = originY + buv.v * side;
      if (bsx >= -40 && bsx <= W + 40 && bsy >= -40 && bsy <= H + 40) {
        ctx.strokeStyle = ew.ready ? '#22ff55' : '#ff9500';
        ctx.lineWidth = 3.0;
        ctx.beginPath();
        ctx.arc(bsx, bsy, 12, 0, Math.PI * 2);
        ctx.stroke();

        ctx.fillStyle = ew.ready ? '#22ff55' : '#ff9500';
        ctx.beginPath();
        ctx.arc(bsx, bsy, 7, 0, Math.PI * 2);
        ctx.fill();

        labelCandidates.push({
          id: 'eddie_bunker',
          name: ew.bunker.name,
          displayTitle: `${ew.ready ? '🗝️ ' : '🔒 '}Eddie's Bunker (Andrew Station)`,
          sx: bsx,
          sy: bsy,
          color: ew.ready ? '#ffffff' : '#ffd599',
          isSelected: true,
          priority: 98,
          kind: 'eddie_bunker',
          raw: ew.bunker
        });
      }
    }
  }

  // 5c. Highlight Overdue Book locations & Book Return Terminals when Overdue Books tab is active
  if (currentFilter === 'overdue_books' && appData?.overdue_books) {
    const ob = appData.overdue_books;
    for (const grp of (ob.groups || [])) {
      if (grp.x === null || grp.x === undefined || grp.y === null || grp.y === undefined) continue;
      if (typeof overdueZoneFilter !== 'undefined' && overdueZoneFilter !== 'ALL' && grp.zone !== overdueZoneFilter) continue;
      const uv = worldToUV(grp.x, grp.y);
      const sx = originX + uv.u * side;
      const sy = originY + uv.v * side;
      if (sx < -40 || sx > W + 40 || sy < -40 || sy > H + 40) continue;

      const isCleared = (grp.remaining_count === 0);
      const r = isCleared ? 5 : 7.5;
      ctx.strokeStyle = isCleared ? '#22ff55' : '#ffa94d';
      ctx.lineWidth = isCleared ? 1.5 : 2.5;
      ctx.beginPath();
      ctx.arc(sx, sy, r + 3, 0, Math.PI * 2);
      ctx.stroke();

      ctx.fillStyle = isCleared ? 'rgba(34, 255, 85, 0.35)' : '#ffa94d';
      ctx.beginPath();
      ctx.arc(sx, sy, r, 0, Math.PI * 2);
      ctx.fill();

      if (!isCleared || mapZoom >= 2.2) {
        labelCandidates.push({
          id: grp.id,
          name: grp.name,
          displayTitle: `${isCleared ? '✓ ' : '📖 '}${grp.name} (${grp.collected_count}/${grp.total_count})`,
          sx: sx,
          sy: sy,
          color: isCleared ? '#a8ffbe' : '#ffe3c2',
          isSelected: false,
          priority: isCleared ? 70 : 94,
          kind: 'overdue_group',
          raw: grp
        });
      }
    }

    for (const mach of (ob.machines || [])) {
      if (mach.x === null || mach.x === undefined || mach.y === null || mach.y === undefined) continue;
      const uv = worldToUV(mach.x, mach.y);
      const msx = originX + uv.u * side;
      const msy = originY + uv.v * side;
      if (msx < -40 || msx > W + 40 || msy < -40 || msy > H + 40) continue;

      const hasFixed = (mach.fixed_prizes && mach.fixed_prizes.length > 0);
      const dr = hasFixed ? 9 : 7;
      ctx.save();
      ctx.translate(msx, msy);
      ctx.rotate(Math.PI / 4);
      ctx.fillStyle = hasFixed ? '#00e5ff' : '#9be8ff';
      ctx.fillRect(-dr * 0.7, -dr * 0.7, dr * 1.4, dr * 1.4);
      ctx.strokeStyle = '#072a12';
      ctx.lineWidth = 2;
      ctx.strokeRect(-dr * 0.7, -dr * 0.7, dr * 1.4, dr * 1.4);
      ctx.restore();

      if (hasFixed || mapZoom >= 2.0) {
        labelCandidates.push({
          id: mach.id,
          name: mach.name,
          displayTitle: `🏧 ${mach.name}`,
          sx: msx,
          sy: msy - 6,
          color: hasFixed ? '#9ef5ff' : '#ccf5ff',
          isSelected: Boolean(mach.highlight),
          priority: mach.highlight ? 97 : 88,
          kind: 'overdue_machine',
          raw: mach
        });
      }
    }
  }

  } // end Commonwealth-only map layers

  // 5d. Highlight Quest Giver & Starting Locations (Active Quests + optional Unstarted Quests)
  if (appData?.quests_tracker && (showActiveQuestMarkers || showAllQuestMarkers || selectedMapQuestId)) {
    const qt = appData.quests_tracker;
    const unstartedGroupsByCoord = new Map();
    for (const qItem of (qt.items || [])) {
      if (qItem.x === null || qItem.x === undefined || qItem.y === null || qItem.y === undefined) continue;
      const isFHQuest = (qItem.category === 'far_harbor');
      const isNWQuest = (qItem.category === 'nuka_world');
      if (activeWorldTheater === 'farharbor' && !isFHQuest) continue;
      if (activeWorldTheater === 'nukaworld' && !isNWQuest) continue;
      if (activeWorldTheater === 'commonwealth' && (isFHQuest || isNWQuest)) continue;
      const isSelectedQuest = (selectedMapQuestId === qItem.id);
      const isAct = (qItem.status === 'active');
      const isDone = (qItem.status === 'completed' || qItem.status === 'failed');

      if (!isSelectedQuest) {
        if (isAct && !showActiveQuestMarkers) continue;
        if (!isAct && !showAllQuestMarkers) continue;
        if (currentFilter === 'quests_tracker') {
          if (typeof questCategoryFilter !== 'undefined' && questCategoryFilter !== 'ALL' && qItem.category !== questCategoryFilter) continue;
          if (typeof matchesQuestHubAndSubgroup === 'function' && !matchesQuestHubAndSubgroup(qItem)) continue;
          if (typeof questStatusFilter !== 'undefined') {
            if (questStatusFilter === 'ACTIVE' && qItem.status !== 'active') continue;
            if (questStatusFilter === 'AVAILABLE' && qItem.status !== 'not_started') continue;
            if (questStatusFilter === 'COMPLETED' && !isDone) continue;
          }
        } else if (isDone) {
          continue;
        }
      }

      if (!isAct && !isSelectedQuest) {
        const coordKey = `${Math.round(qItem.x / 500)},${Math.round(qItem.y / 500)}`;
        if (!unstartedGroupsByCoord.has(coordKey)) {
          unstartedGroupsByCoord.set(coordKey, []);
        }
        unstartedGroupsByCoord.get(coordKey).push(qItem);
        continue;
      }

      const uv = worldToUV(qItem.x, qItem.y);
      const sx = originX + uv.u * side;
      const sy = originY + uv.v * side;
      if (sx < -40 || sx > W + 40 || sy < -40 || sy > H + 40) continue;

      const r = isSelectedQuest ? 9.5 : 8.5;
      const col = isSelectedQuest ? '#ffffff' : '#ffb82b';

      ctx.strokeStyle = col;
      ctx.lineWidth = 3.0;
      ctx.beginPath();
      ctx.arc(sx, sy, r + 3, 0, Math.PI * 2);
      ctx.stroke();

      ctx.fillStyle = isAct ? '#ffb82b' : '#5ce1e6';
      ctx.beginPath();
      ctx.arc(sx, sy, r, 0, Math.PI * 2);
      ctx.fill();

      labelCandidates.push({
        id: `q_${qItem.id}`,
        name: qItem.name,
        displayTitle: `${isAct ? '⚡ ' : '📜 '}${qItem.name} (${qItem.giver})`,
        sx: sx,
        sy: sy,
        color: isSelectedQuest ? '#ffffff' : '#ffe8b3',
        isSelected: isSelectedQuest || isAct,
        priority: isSelectedQuest ? 99 : 97,
        kind: 'quest_marker',
        raw: qItem
      });
    }

    // Draw grouped unstarted/completed quest pins per coordinate so hubs (Old North Church, Prydwen, etc.) stay clean
    for (const qGroup of unstartedGroupsByCoord.values()) {
      const firstQ = qGroup[0];
      const uv = worldToUV(firstQ.x, firstQ.y);
      const sx = originX + uv.u * side;
      const sy = originY + uv.v * side;
      if (sx < -40 || sx > W + 40 || sy < -40 || sy > H + 40) continue;

      const allDone = qGroup.every(q => q.status === 'completed' || q.status === 'failed');
      const r = allDone ? 5 : 6.8;
      const col = allDone ? '#22ff55' : '#5ce1e6';

      ctx.strokeStyle = col;
      ctx.lineWidth = allDone ? 1.5 : 2.2;
      ctx.beginPath();
      ctx.arc(sx, sy, r + 2.5, 0, Math.PI * 2);
      ctx.stroke();

      ctx.fillStyle = allDone ? 'rgba(34, 255, 85, 0.35)' : col;
      ctx.beginPath();
      ctx.arc(sx, sy, r, 0, Math.PI * 2);
      ctx.fill();

      if (mapZoom >= 1.9 || qGroup.length === 1) {
        const titleTxt = qGroup.length > 1
          ? `📜 ${firstQ.location}: ${firstQ.name} (+${qGroup.length - 1} Quests)`
          : `${allDone ? '✓ ' : '📜 '}${firstQ.name} (${firstQ.giver})`;
        labelCandidates.push({
          id: `qg_${firstQ.id}`,
          name: firstQ.name,
          displayTitle: titleTxt,
          sx: sx,
          sy: sy,
          color: allDone ? '#a8ffbe' : '#d0f8ff',
          isSelected: false,
          priority: allDone ? 62 : 84,
          kind: 'quest_marker',
          raw: firstQ
        });
      }
    }
  }

  // 6. Draw Player position + Radar distance rings (100m, 300m)
  const compMarker = appData?.companion?.player_marker;
  let pWx = null, pWy = null;
  const playerInViewedTheater = (
    (activeWorldTheater === 'farharbor' && compMarker && isFarHarborWorldspace(compMarker.cell_id)) ||
    (activeWorldTheater === 'nukaworld' && compMarker && isNukaWorldWorldspace(compMarker.cell_id)) ||
    (activeWorldTheater === 'commonwealth' && (!compMarker || compMarker.cell_id === 'Commonwealth' || (compMarker.is_exterior && !isFarHarborWorldspace(compMarker.cell_id) && !isNukaWorldWorldspace(compMarker.cell_id))))
  );
  if (playerInViewedTheater && compMarker && (compMarker.is_exterior || isExteriorWorldspace(compMarker.cell_id))) {
    pWx = compMarker.x;
    pWy = compMarker.y;
  } else if (
    appData?.player_coords && appData.player_coords.x !== null &&
    ((activeWorldTheater === 'farharbor' && isFarHarborWorldspace(appData?.latest_save?.cell_id)) ||
     (activeWorldTheater === 'nukaworld' && isNukaWorldWorldspace(appData?.latest_save?.cell_id)) ||
     (activeWorldTheater === 'commonwealth' && !isFarHarborWorldspace(appData?.latest_save?.cell_id) && !isNukaWorldWorldspace(appData?.latest_save?.cell_id)))
  ) {
    pWx = appData.player_coords.x;
    pWy = appData.player_coords.y;
  }

  if (pWx !== null && pWy !== null) {
    const puv = worldToUV(pWx, pWy);
    const px = originX + puv.u * side;
    const py = originY + puv.v * side;

    const activeSpanX = getWorldBounds().spanX;
    const r100 = (7000.0 / activeSpanX) * side;
    const r300 = (21000.0 / activeSpanX) * side;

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

    const heading = (compMarker && typeof compMarker.heading === 'number') ? compMarker.heading : null;

    if (heading !== null && heading !== undefined) {
      ctx.save();
      ctx.translate(px, py);
      ctx.rotate((heading * Math.PI) / 180);

      // Vision cone
      const coneGrad = ctx.createRadialGradient(0, 0, 3, 0, -35, 45);
      coneGrad.addColorStop(0, 'rgba(72, 209, 255, 0.45)');
      coneGrad.addColorStop(0.6, 'rgba(72, 209, 255, 0.12)');
      coneGrad.addColorStop(1, 'rgba(72, 209, 255, 0)');
      ctx.fillStyle = coneGrad;
      ctx.beginPath();
      ctx.moveTo(0, 0);
      ctx.arc(0, 0, 45, -Math.PI / 2 - 0.42, -Math.PI / 2 + 0.42);
      ctx.closePath();
      ctx.fill();

      // Directional Pip-Boy Chevron
      ctx.beginPath();
      ctx.moveTo(0, -15);
      ctx.lineTo(10, 10);
      ctx.lineTo(0, 3);
      ctx.lineTo(-10, 10);
      ctx.closePath();
      ctx.fillStyle = '#48d1ff';
      ctx.shadowColor = '#48d1ff';
      ctx.shadowBlur = 10;
      ctx.fill();
      ctx.strokeStyle = '#ffffff';
      ctx.lineWidth = 2;
      ctx.stroke();

      ctx.beginPath();
      ctx.arc(0, 0, 2.5, 0, Math.PI * 2);
      ctx.fillStyle = '#ffffff';
      ctx.fill();
      ctx.restore();
    } else {
      ctx.fillStyle = '#48d1ff';
      ctx.beginPath();
      ctx.arc(px, py, 7, 0, Math.PI * 2);
      ctx.fill();
      ctx.strokeStyle = '#ffffff';
      ctx.lineWidth = 2;
      ctx.stroke();
    }

    const pname = appData?.latest_save?.player_name || appData?.live_player?.player_name || appData?.stats?.character || 'YOU';
    labelCandidates.push({
      id: 'player',
      name: pname,
      displayTitle: `🎯 ${pname} (You) (${Math.round(pWx)}, ${Math.round(pWy)})`,
      sx: px,
      sy: py,
      color: '#48d1ff',
      isSelected: false,
      priority: 100,
      kind: 'player',
      raw: null
    });
  }

  // Add base POI labels for any marker not already labeled by another active layer
  if (deferredPoiLabels.length > 0) {
    const labeledNames = new Set(labelCandidates.map(c => (c.name || '').toLowerCase()));
    for (const pLabel of deferredPoiLabels) {
      if (!labeledNames.has((pLabel.name || '').toLowerCase())) {
        labelCandidates.push(pLabel);
      }
    }
  }

  // 7. Spatial Clustering & Hover Explosion (Spiderifier)
  const clusters = [];
  const visited = new Set();
  const CLUSTER_THRESH = 42; // Proximity threshold in screen pixels

  for (let i = 0; i < labelCandidates.length; i++) {
    if (visited.has(i)) continue;
    const cluster = [labelCandidates[i]];
    visited.add(i);

    for (let j = i + 1; j < labelCandidates.length; j++) {
      if (visited.has(j)) continue;
      const cand = labelCandidates[j];
      const isClose = cluster.some(m => Math.hypot(m.sx - cand.sx, m.sy - cand.sy) < CLUSTER_THRESH);
      if (isClose) {
        cluster.push(cand);
        visited.add(j);
      }
    }
    cluster.sort((a, b) => b.priority - a.priority);
    clusters.push(cluster);
  }

  let anyHovered = false;
  let newActiveKey = null;
  const isActivelyDragging = (isDraggingMap && dragMoved);

  for (const cluster of clusters) {
    const cx = cluster.reduce((sum, m) => sum + m.sx, 0) / cluster.length;
    const cy = cluster.reduce((sum, m) => sum + m.sy, 0) / cluster.length;
    const clusterKey = cluster.map(m => m.id).sort().join('|');

    if (cluster.length === 1) {
      // Single uncrowded marker
      const item = cluster[0];
      const nearSingle = (!isActivelyDragging && mouseMapX !== null && mouseMapY !== null &&
        Math.hypot(mouseMapX - item.sx, mouseMapY - item.sy) < 36);
      if (mapLabelsMode === 'off' && item.kind !== 'player' && !item.isSelected) continue;
      if (mapLabelsMode === 'hover' && item.kind !== 'player' && !item.isSelected && !nearSingle) continue;

      ctx.font = item.isSelected ? 'bold 12px Consolas, monospace' : '11px Consolas, monospace';
      const tw = ctx.measureText(item.displayTitle).width;
      const pillW = tw + 14;
      const pillH = 20;
      const pillX = item.sx + 8;
      const pillY = item.sy - 10;
      const pad = 5;

      const isSingleHovered = (!isActivelyDragging && mouseMapX !== null && mouseMapY !== null &&
        ((mouseMapX >= pillX - pad && mouseMapX <= pillX + pillW + pad &&
          mouseMapY >= pillY - pad && mouseMapY <= pillY + pillH + pad) ||
         Math.hypot(mouseMapX - item.sx, mouseMapY - item.sy) < 16));

      if (isSingleHovered) anyHovered = true;

      drawPill(
        ctx,
        pillX,
        pillY,
        pillW,
        pillH,
        isSingleHovered ? 'rgba(8, 44, 20, 0.98)' : 'rgba(2, 14, 6, 0.90)',
        (item.isSelected || isSingleHovered) ? '#ffffff' : (item.color || 'rgba(34, 255, 85, 0.4)'),
        (item.isSelected || isSingleHovered) ? 2.2 : 1
      );
      ctx.fillStyle = (item.isSelected || isSingleHovered) ? '#ffffff' : item.color;
      ctx.fillText(item.displayTitle, pillX + 7, pillY + 14);

      hoveredSpiderItems.push({
        item: item,
        x: pillX,
        y: pillY,
        w: pillW,
        h: pillH
      });

    } else {
      // Cluster with multiple markers (Spiderifier)
      if (mapLabelsMode === 'off' && !cluster.some(m => m.kind === 'player' || m.isSelected)) continue;
      const N = cluster.length;
      const R = Math.min(145, Math.max(58, 34 + Math.min(N, 8) * 14));
      const distToCenter = (mouseMapX !== null && mouseMapY !== null) ? Math.hypot(mouseMapX - cx, mouseMapY - cy) : 999999;
      if (mapLabelsMode === 'hover' && distToCenter > 42 && !cluster.some(m => m.kind === 'player' || m.isSelected)) continue;

      // 1. Precalculate geometry of all fanned-out exploded pills (supports 2 concentric rings for large clusters)
      const pills = [];
      for (let k = 0; k < N; k++) {
        const item = cluster[k];
        const ringRadius = (N > 8 && k >= 8) ? (R + 52) : R;
        const ringCount = (N > 8) ? (k < 8 ? 8 : (N - 8)) : N;
        const ringIdx = (N > 8 && k >= 8) ? (k - 8) : k;
        const angle = (ringIdx / ringCount) * 2 * Math.PI - Math.PI / 2;
        let fx = cx + Math.cos(angle) * ringRadius;
        let fy = cy + Math.sin(angle) * ringRadius;

        ctx.font = 'bold 11px Consolas, monospace';
        const tw = ctx.measureText(item.displayTitle).width;
        const pillW = tw + 18;
        const pillH = 22;

        fx = Math.max(pillW / 2 + 10, Math.min(W - pillW / 2 - 10, fx));
        fy = Math.max(pillH / 2 + 10, Math.min(H - pillH / 2 - 10, fy));

        const pillX = fx - pillW / 2;
        const pillY = fy - pillH / 2;
        pills.push({ item, angle, fx, fy, pillX, pillY, pillW, pillH });
      }

      // 2. Geometry of collapsed state (top item label + badge)
      const topItem = cluster[0];
      ctx.font = topItem.isSelected ? 'bold 12px Consolas, monospace' : '11px Consolas, monospace';
      const topTw = ctx.measureText(topItem.displayTitle).width;
      const topPillW = topTw + 12;
      const topPillH = 18;
      const topPillX = topItem.sx + 8;
      const topPillY = topItem.sy - 9;
      const badgeText = `+${cluster.length - 1} ✦`;
      ctx.font = 'bold 10px Consolas, monospace';
      const bw = ctx.measureText(badgeText).width + 10;
      const bx = topPillX + topPillW + 4;
      const by = topPillY;

      // 3. Hover detection zones
      const mouseNearCenter = (mouseMapX !== null && mouseMapY !== null) && (distToCenter < 52);
      const mouseNearOrigin = (mouseMapX !== null && mouseMapY !== null) &&
        cluster.some(m => Math.hypot(mouseMapX - m.sx, mouseMapY - m.sy) < 42);
      const mouseOverCollapsed = (mouseMapX !== null && mouseMapY !== null) &&
        (mouseMapX >= topPillX - 6 && mouseMapX <= bx + bw + 8 &&
         mouseMapY >= topPillY - 6 && mouseMapY <= topPillY + topPillH + 6);

      // Mouse is over or near ANY of the exploded pills (with a generous 28px safety halo!)
      const mouseOverAnyPill = (mouseMapX !== null && mouseMapY !== null) &&
        pills.some(p => mouseMapX >= p.pillX - 28 && mouseMapX <= p.pillX + p.pillW + 28 &&
                        mouseMapY >= p.pillY - 28 && mouseMapY <= p.pillY + p.pillH + 28);

      const mouseInsideClusterCircle = (mouseMapX !== null && mouseMapY !== null) && (distToCenter <= R + 55);

      let isExploded = false;
      if (!isActivelyDragging) {
        if (activeSpiderClusterKey === clusterKey) {
          // Already exploded: KEEP OPEN as long as mouse is in the cluster circle, near origins, over/near ANY pill, OR over collapsed box!
          if (mouseInsideClusterCircle || mouseNearOrigin || mouseOverAnyPill || mouseOverCollapsed) {
            isExploded = true;
            newActiveKey = clusterKey;
          }
        } else if (!newActiveKey) {
          // Explode when user moves toward center, any marker dot, or the collapsed label/badge
          if (mouseNearCenter || mouseNearOrigin || mouseOverCollapsed) {
            isExploded = true;
            newActiveKey = clusterKey;
          }
        }
      }

      if (isExploded) {
        // 💥 CLUSTER EXPLOSION (Spiderifier) 💥
        // Faint glowing boundary circle around the cluster
        ctx.save();
        ctx.strokeStyle = 'rgba(34, 255, 85, 0.35)';
        ctx.lineWidth = 1.2;
        ctx.setLineDash([4, 4]);
        ctx.beginPath();
        ctx.arc(cx, cy, R + 14, 0, Math.PI * 2);
        ctx.stroke();
        ctx.setLineDash([]);
        ctx.restore();

        for (const p of pills) {
          const pad = 5;
          const isThisPillHovered = (!isActivelyDragging && mouseMapX !== null && mouseMapY !== null &&
            mouseMapX >= p.pillX - pad && mouseMapX <= p.pillX + p.pillW + pad &&
            mouseMapY >= p.pillY - pad && mouseMapY <= p.pillY + p.pillH + pad);

          if (isThisPillHovered) {
            anyHovered = true;
            newActiveKey = clusterKey; // Unconditionally keep cluster alive while hovering on any pill!
          }

          // Spider connecting line
          ctx.save();
          ctx.strokeStyle = isThisPillHovered ? '#ffffff' : (p.item.color || '#22ff55');
          ctx.lineWidth = isThisPillHovered ? 2.5 : 1.4;
          ctx.setLineDash(isThisPillHovered ? [] : [3, 3]);
          ctx.beginPath();
          ctx.moveTo(p.item.sx, p.item.sy);
          ctx.lineTo(p.fx, p.fy);
          ctx.stroke();
          ctx.restore();

          // Origin anchor dot
          ctx.fillStyle = isThisPillHovered ? '#ffffff' : p.item.color;
          ctx.beginPath();
          ctx.arc(p.item.sx, p.item.sy, isThisPillHovered ? 4.8 : 3.2, 0, Math.PI * 2);
          ctx.fill();

          // Draw the full text box (pill)
          drawPill(
            ctx,
            p.pillX,
            p.pillY,
            p.pillW,
            p.pillH,
            isThisPillHovered ? 'rgba(10, 52, 24, 0.98)' : 'rgba(3, 16, 7, 0.92)',
            isThisPillHovered ? '#ffffff' : (p.item.isSelected ? '#ffffff' : p.item.color),
            isThisPillHovered ? 2.5 : (p.item.isSelected ? 2 : 1.2)
          );

          ctx.fillStyle = isThisPillHovered ? '#ffffff' : p.item.color;
          ctx.fillText(p.item.displayTitle, p.pillX + 8, p.pillY + 15);

          hoveredSpiderItems.push({
            item: p.item,
            x: p.pillX,
            y: p.pillY,
            w: p.pillW,
            h: p.pillH
          });
        }

      } else {
        // 💤 CROWDED BUT NOT HOVERED
        if (mouseOverCollapsed) anyHovered = true;

        drawPill(ctx, topPillX, topPillY, topPillW, topPillH, 'rgba(2, 14, 6, 0.90)', topItem.isSelected ? '#ffffff' : (topItem.color || 'rgba(34, 255, 85, 0.4)'), topItem.isSelected ? 2 : 1);
        ctx.fillStyle = topItem.isSelected ? '#ffffff' : topItem.color;
        ctx.fillText(topItem.displayTitle, topPillX + 6, topPillY + 13);

        drawPill(ctx, bx, by, bw, topPillH, mouseOverCollapsed ? 'rgba(255, 184, 43, 0.40)' : 'rgba(255, 184, 43, 0.20)', 'rgba(255, 184, 43, 0.85)', mouseOverCollapsed ? 2 : 1);
        ctx.fillStyle = '#ffb82b';
        ctx.fillText(badgeText, bx + 5, by + 12);

        hoveredSpiderItems.push({
          item: topItem,
          x: topPillX,
          y: topPillY,
          w: topPillW + 4 + bw,
          h: topPillH
        });
      }
    }
  }

  activeSpiderClusterKey = newActiveKey;
  canvas.style.cursor = isActivelyDragging ? 'grabbing' : (anyHovered ? 'pointer' : 'grab');
}

function initMapInteractions() {
  const canvas = document.getElementById('pipboyMapCanvas');
  if (!canvas) return;

  if (typeof ResizeObserver !== 'undefined') {
    const ro = new ResizeObserver(() => {
      drawPipboyMap();
      if (typeof drawAutomapCanvas === 'function') drawAutomapCanvas();
    });
    const wWrap = document.getElementById('worldMapWrap');
    const lWrap = document.getElementById('localAutomapCanvasWrap');
    if (wWrap) ro.observe(wWrap);
    if (lWrap) ro.observe(lWrap);
  }

  let isPinching = false;
  let startPinchDist = 0;
  let startPinchZoom = 1.0;

  let clickedSpiderPill = null;

  function onPointerDown(x, y) {
    if (isPinching) return;
    isDraggingMap = true;
    dragMoved = false;
    dragStartX = x;
    dragStartY = y;

    const rect = canvas.getBoundingClientRect();
    const cx = (x - rect.left) * (canvas.width / rect.width);
    const cy = (y - rect.top) * (canvas.height / rect.height);

    clickedSpiderPill = null;
    if (hoveredSpiderItems && hoveredSpiderItems.length > 0) {
      for (const sp of hoveredSpiderItems) {
        const pad = 6;
        if (cx >= sp.x - pad && cx <= sp.x + sp.w + pad && cy >= sp.y - pad && cy <= sp.y + sp.h + pad) {
          clickedSpiderPill = sp;
          break;
        }
      }
    }
  }
  function onPointerMove(x, y) {
    if (isPinching || !isDraggingMap) return;
    const dx = x - dragStartX;
    const dy = y - dragStartY;
    if (Math.hypot(dx, dy) > 5) {
      dragMoved = true;
      clickedSpiderPill = null;
    }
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
    const wasDragging = dragMoved;
    isDraggingMap = false;
    dragMoved = false;

    if (!wasDragging && appData) {
      const rect = canvas.getBoundingClientRect();
      const cx = (x - rect.left) * (canvas.width / rect.width);
      const cy = (y - rect.top) * (canvas.height / rect.height);

      // Check if user clicked on one of the exploded/spiderified items first!
      let targetItem = clickedSpiderPill ? clickedSpiderPill.item : null;
      if (!targetItem && hoveredSpiderItems && hoveredSpiderItems.length > 0) {
        for (const sp of hoveredSpiderItems) {
          const pad = 6;
          if (cx >= sp.x - pad && cx <= sp.x + sp.w + pad && cy >= sp.y - pad && cy <= sp.y + sp.h + pad) {
            targetItem = sp.item;
            break;
          }
        }
      }

      if (targetItem) {
        if (targetItem.id === 'player') {
          centerOnPlayer(3.2);
          return;
        } else if (targetItem.kind === 'cappy' && targetItem.raw && targetItem.raw.item_id) {
          jumpToHiddenCappy(targetItem.raw.item_id);
          return;
        } else if (targetItem.kind === 'collectible' && targetItem.raw && targetItem.raw.item_id && String(targetItem.id || '').startsWith('dlc_mag_')) {
          jumpToMagazine(targetItem.raw.item_id);
          return;
        } else if (targetItem.kind === 'settlement_facility' && targetItem.raw && targetItem.raw.settlement_id) {
          selectedMapLocId = targetItem.raw.settlement_id;
          renderActiveDungeon();
          drawPipboyMap();
          return;
        } else if (targetItem.id) {
          selectedMapLocId = targetItem.id;
          renderActiveDungeon();
          drawPipboyMap();
          return;
        }
      }

      const W = canvas.width, H = canvas.height;
      const side = Math.min(W, H) * mapZoom;
      const originX = W / 2 - mapCenterU * side;
      const originY = H / 2 - mapCenterV * side;

      let bestLoc = null;
      let bestDist = 26;

      // 0. Check Hidden Cappys on Nuka-World map so clicking jumps straight to the checklist row
      if (activeWorldTheater === 'nukaworld' && showCollectibleMarkers && Array.isArray(appData?.nukaworld_extras?.hidden_cappys)) {
        let bestCappy = null;
        let cappyDist = 22;
        for (const cp of appData.nukaworld_extras.hidden_cappys) {
          const uv = worldToUV(cp.x, cp.y);
          const sx = originX + uv.u * side;
          const sy = originY + uv.v * side;
          const d = Math.hypot(cx - sx, cy - sy);
          if (d < cappyDist) {
            cappyDist = d;
            bestCappy = cp;
          }
        }
        if (bestCappy && bestCappy.item_id) {
          jumpToHiddenCappy(bestCappy.item_id);
          return;
        }
      }

      // 0b. Check DLC Magazines (SCAV! on Nuka-World, Islander's Almanac on Far Harbor)
      if ((activeWorldTheater === 'nukaworld' || activeWorldTheater === 'farharbor') && showCollectibleMarkers) {
        const dlcMags = (activeWorldTheater === 'farharbor') ? appData?.farharbor_extras?.almanacs : appData?.nukaworld_extras?.scav_magazines;
        if (Array.isArray(dlcMags)) {
          let bestMag = null;
          let magDist = 22;
          for (const m of dlcMags) {
            const uv = worldToUV(m.x, m.y);
            const sx = originX + uv.u * side;
            const sy = originY + uv.v * side;
            const d = Math.hypot(cx - sx, cy - sy);
            if (d < magDist) {
              magDist = d;
              bestMag = m;
            }
          }
          if (bestMag && bestMag.item_id) {
            jumpToMagazine(bestMag.item_id);
            return;
          }
        }
      }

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

      // Check Unmarked Secrets
      if (!bestLoc && showUnmarkedSecrets && appData.unmarked_secrets) {
        for (const sec of appData.unmarked_secrets) {
          const uv = worldToUV(sec.x, sec.y);
          const sx = originX + uv.u * side;
          const sy = originY + uv.v * side;
          const d = Math.hypot(cx - sx, cy - sy);
          if (d < bestDist) {
            bestDist = d;
            bestLoc = sec;
          }
        }
      }

      // Check settlements
      if (!bestLoc && appData.settlements) {
        for (const st of appData.settlements) {
          if (!st.owned && !showAllSettlements) continue;
          const uv = worldToUV(st.x, st.y);
          const sx = originX + uv.u * side;
          const sy = originY + uv.v * side;
          const d = Math.hypot(cx - sx, cy - sy);
          if (d < bestDist) {
            bestDist = d;
            bestLoc = st;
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
        selectedMapLocId = bestLoc.id || bestLoc.name;
        renderActiveDungeon();
        drawPipboyMap();
      }
    }
  }

  canvas.addEventListener('mousedown', e => onPointerDown(e.clientX, e.clientY));
  canvas.addEventListener('mousemove', e => {
    const rect = canvas.getBoundingClientRect();
    mouseMapX = (e.clientX - rect.left) * (canvas.width / rect.width);
    mouseMapY = (e.clientY - rect.top) * (canvas.height / rect.height);
    if (!isDraggingMap || !dragMoved) {
      drawPipboyMap();
    }
  });
  canvas.addEventListener('mouseleave', () => {
    activeSpiderClusterKey = null;
    mouseMapX = null;
    mouseMapY = null;
    drawPipboyMap();
  });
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
        const newZoom = Math.max(1.0, Math.min(180.0, startPinchZoom * scale));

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
    const factor = e.deltaY < 0 ? 1.25 : 0.8;
    const newZoom = Math.max(1.0, Math.min(180.0, mapZoom * factor));
    if (newZoom === mapZoom) return;

    const rect = canvas.getBoundingClientRect();
    const mouseSx = (e.clientX - rect.left) * (canvas.width / rect.width);
    const mouseSy = (e.clientY - rect.top) * (canvas.height / rect.height);
    const W = canvas.width, H = canvas.height;
    const oldSide = Math.min(W, H) * mapZoom;
    const newSide = Math.min(W, H) * newZoom;

    const uAtMid = mapCenterU + (mouseSx - W / 2) / oldSide;
    const vAtMid = mapCenterV + (mouseSy - H / 2) / oldSide;

    mapZoom = newZoom;
    mapCenterU = Math.max(0.0, Math.min(1.0, uAtMid - (mouseSx - W / 2) / newSide));
    mapCenterV = Math.max(0.0, Math.min(1.0, vAtMid - (mouseSy - H / 2) / newSide));

    drawPipboyMap();
  }, {passive: false});
}
window.addEventListener('DOMContentLoaded', () => {
  initMapInteractions();
  updateVoiceUI();
});
window.addEventListener('resize', drawPipboyMap);

function initAudioContextOnUserGesture() {
  try {
    const AudioContext = window.AudioContext || window.webkitAudioContext;
    if (!audioCtx) audioCtx = new AudioContext();
    if (audioCtx.state === 'suspended') audioCtx.resume();
  } catch (e) {}
}

function updateVoiceUI() {
  const isVoiceOn = voiceAlertsEnabled && !chimeOnlyEnabled;

  const hBtn = document.getElementById('headerVoiceToggle');
  const hIcon = document.getElementById('headerVoiceIcon');
  const hText = document.getElementById('headerVoiceText');
  if (hBtn) {
    hBtn.className = voiceAlertsEnabled ? 'voice-badge-btn on' : 'voice-badge-btn off';
  }
  if (hIcon) hIcon.textContent = voiceAlertsEnabled ? (chimeOnlyEnabled ? '🔔' : '🔊') : '🔇';
  if (hText) hText.textContent = voiceAlertsEnabled ? (chimeOnlyEnabled ? 'Chime Only' : 'Voice: ON') : 'Voice: MUTED';

  const card = document.getElementById('voiceControlCard');
  if (card) {
    card.className = voiceAlertsEnabled ? 'voice-control-card' : 'voice-control-card muted';
  }
  const btn = document.getElementById('btnVoiceToggle');
  const bIcon = document.getElementById('btnVoiceIcon');
  const bText = document.getElementById('btnVoiceText');
  if (btn) {
    btn.className = voiceAlertsEnabled ? 'voice-badge-btn on' : 'voice-badge-btn off';
  }
  if (bIcon) bIcon.textContent = voiceAlertsEnabled ? (chimeOnlyEnabled ? '🔔' : '🔊') : '🔇';
  if (bText) {
    bText.textContent = voiceAlertsEnabled
      ? (chimeOnlyEnabled ? 'Dungeon Alert: CHIME ONLY (Voice Muted)' : 'Dungeon Voice: ACTIVE / ON (Talking)')
      : 'Dungeon Voice: MUTED / OFF (Silent)';
  }

  const slider = document.getElementById('voiceVolSlider');
  if (slider) slider.value = voiceVolume;
  const volDisp = document.getElementById('voiceVolDisplay');
  if (volDisp) volDisp.textContent = Math.round(voiceVolume * 100) + '%';

  const chkChime = document.getElementById('chkChimeOnly');
  if (chkChime) chkChime.checked = chimeOnlyEnabled;
}

function toggleVoiceAlerts() {
  initAudioContextOnUserGesture();
  voiceAlertsEnabled = !voiceAlertsEnabled;
  audioArmed = voiceAlertsEnabled;
  try {
    localStorage.setItem('pipboy_voice_alerts', voiceAlertsEnabled ? '1' : '0');
  } catch (e) {}
  if (!voiceAlertsEnabled) {
    if ('speechSynthesis' in window) {
      window.speechSynthesis.cancel();
    }
  } else {
    playPipBoyChime();
    if (!chimeOnlyEnabled) {
      speakAlert('Voice alerts enabled', true);
    }
  }
  updateVoiceUI();
}

function toggleChimeOnly(val) {
  chimeOnlyEnabled = !!val;
  try {
    localStorage.setItem('pipboy_chime_only', chimeOnlyEnabled ? '1' : '0');
  } catch (e) {}
  if (chimeOnlyEnabled && 'speechSynthesis' in window) {
    window.speechSynthesis.cancel();
  }
  updateVoiceUI();
}

function updateVoiceVolume(val) {
  voiceVolume = parseFloat(val) || 0.30;
  try {
    localStorage.setItem('pipboy_voice_volume', voiceVolume.toString());
  } catch (e) {}
  const volDisp = document.getElementById('voiceVolDisplay');
  if (volDisp) volDisp.textContent = Math.round(voiceVolume * 100) + '%';
}

function enableTabletAudio() {
  toggleVoiceAlerts();
}

function playPipBoyChime() {
  initAudioContextOnUserGesture();
  if (!audioCtx) return;
  try {
    const now = audioCtx.currentTime;
    const notes = [587.33, 880.0, 1174.66];
    notes.forEach((freq, idx) => {
      const osc = audioCtx.createOscillator();
      const gain = audioCtx.createGain();
      osc.type = 'triangle';
      osc.frequency.setValueAtTime(freq, now + idx * 0.11);
      gain.gain.setValueAtTime(0.18 * voiceVolume, now + idx * 0.11);
      gain.gain.exponentialRampToValueAtTime(0.001, now + idx * 0.11 + 0.35);
      osc.connect(gain);
      gain.connect(audioCtx.destination);
      osc.start(now + idx * 0.11);
      osc.stop(now + idx * 0.11 + 0.36);
    });
  } catch (e) {}
}

let fanfareEnabled = true;
try {
  const savedFanfare = localStorage.getItem('pipboy_fanfare');
  if (savedFanfare !== null) fanfareEnabled = (savedFanfare === '1');
} catch (e) {}

function toggleFanfare(val) {
  fanfareEnabled = !!val;
  try { localStorage.setItem('pipboy_fanfare', fanfareEnabled ? '1' : '0'); } catch (e) {}
  if (fanfareEnabled) {
    initAudioContextOnUserGesture();
    playCollectibleFanfare('bobblehead');
  }
}

function playCollectibleFanfare(category = 'magazine') {
  if (!fanfareEnabled) return;
  initAudioContextOnUserGesture();
  if (!audioCtx) return;
  if (audioCtx.state === 'suspended') {
    audioCtx.resume().catch(() => {});
  }
  const vol = Math.max(0.18, voiceVolume || 0.35);
  const presets = {
    bobblehead: {
      wave: 'sawtooth',
      notes: [
        { f: 523.25, t: 0.00, d: 0.14 },
        { f: 659.25, t: 0.11, d: 0.14 },
        { f: 783.99, t: 0.22, d: 0.14 },
        { f: 1046.50, t: 0.34, d: 0.38 },
        { f: 1318.51, t: 0.46, d: 0.48 }
      ]
    },
    magazine: {
      wave: 'triangle',
      notes: [
        { f: 587.33, t: 0.00, d: 0.11 },
        { f: 739.99, t: 0.09, d: 0.11 },
        { f: 880.00, t: 0.18, d: 0.12 },
        { f: 1174.66, t: 0.28, d: 0.38 }
      ]
    },
    eddie_winter: {
      wave: 'triangle',
      notes: [
        { f: 392.00, t: 0.00, d: 0.15 },
        { f: 466.16, t: 0.13, d: 0.15 },
        { f: 587.33, t: 0.26, d: 0.15 },
        { f: 739.99, t: 0.39, d: 0.18 },
        { f: 783.99, t: 0.54, d: 0.46 }
      ]
    },
    companion: {
      wave: 'sine',
      notes: [
        { f: 440.00, t: 0.00, d: 0.16 },
        { f: 554.37, t: 0.12, d: 0.16 },
        { f: 659.25, t: 0.24, d: 0.16 },
        { f: 880.00, t: 0.36, d: 0.34 },
        { f: 1108.73, t: 0.48, d: 0.50 }
      ]
    },
    star_core: {
      wave: 'sine',
      notes: [
        { f: 659.25, t: 0.00, d: 0.10 },
        { f: 880.00, t: 0.08, d: 0.10 },
        { f: 1174.66, t: 0.16, d: 0.11 },
        { f: 1567.98, t: 0.25, d: 0.14 },
        { f: 2093.00, t: 0.35, d: 0.40 }
      ]
    },
    cappy: {
      wave: 'square',
      notes: [
        { f: 523.25, t: 0.00, d: 0.10 },
        { f: 659.25, t: 0.10, d: 0.10 },
        { f: 587.33, t: 0.20, d: 0.10 },
        { f: 783.99, t: 0.30, d: 0.12 },
        { f: 1046.50, t: 0.42, d: 0.36 }
      ]
    },
    unique: {
      wave: 'sawtooth',
      notes: [
        { f: 261.63, t: 0.00, d: 0.22 },
        { f: 523.25, t: 0.10, d: 0.16 },
        { f: 659.25, t: 0.22, d: 0.16 },
        { f: 783.99, t: 0.34, d: 0.16 },
        { f: 1046.50, t: 0.46, d: 0.45 }
      ]
    },
    overdue_book: {
      wave: 'triangle',
      notes: [
        { f: 440.00, t: 0.00, d: 0.10 },
        { f: 554.37, t: 0.09, d: 0.10 },
        { f: 659.25, t: 0.18, d: 0.12 },
        { f: 880.00, t: 0.28, d: 0.26 },
        { f: 1108.73, t: 0.38, d: 0.32 }
      ]
    }
  };
  const cfg = presets[category] || presets.magazine;
  try {
    const now = audioCtx.currentTime;
    cfg.notes.forEach(n => {
      const osc = audioCtx.createOscillator();
      const gain = audioCtx.createGain();
      osc.type = cfg.wave;
      osc.frequency.setValueAtTime(n.f, now + n.t);
      const peak = (cfg.wave === 'sawtooth' || cfg.wave === 'square') ? 0.10 * vol : 0.20 * vol;
      gain.gain.setValueAtTime(0.001, now + n.t);
      gain.gain.linearRampToValueAtTime(peak, now + n.t + 0.02);
      gain.gain.exponentialRampToValueAtTime(0.001, now + n.t + n.d);
      osc.connect(gain);
      gain.connect(audioCtx.destination);
      osc.start(now + n.t);
      osc.stop(now + n.t + n.d + 0.02);
    });
  } catch (e) {}
}

function showFanfareToast(header, title, color = '#22ff55') {
  let box = document.getElementById('fanfareToastContainer');
  if (!box) {
    box = document.createElement('div');
    box.id = 'fanfareToastContainer';
    box.style.cssText = 'position:fixed; bottom:20px; right:20px; z-index:9999; display:flex; flex-direction:column; gap:8px; max-width:360px; pointer-events:none;';
    document.body.appendChild(box);
  }
  const el = document.createElement('div');
  el.style.cssText = `background:rgba(6,18,10,0.95); border:2px solid ${color}; border-radius:8px; padding:12px 16px; box-shadow:0 0 18px ${color}55; color:#ffffff; font-family:inherit; transition:opacity 0.4s, transform 0.3s;`;
  el.innerHTML = `<div style="font-size:0.78rem; font-weight:bold; color:${color}; letter-spacing:0.5px;">${header}</div><div style="font-size:0.96rem; font-weight:bold; margin-top:3px;">${title}</div>`;
  box.appendChild(el);
  setTimeout(() => { el.style.opacity = '0'; el.style.transform = 'translateY(8px)'; }, 4000);
  setTimeout(() => { if (el.parentNode) el.parentNode.removeChild(el); }, 4500);
}

let testFanfareIdx = 0;
function testNextFanfare() {
  const demos = [
    { cat: 'eddie_winter', hdr: '📼 EDDIE WINTER TAPE FOUND!', title: 'Eddie Winter Holotape (Noir Sting)', col: '#ffb82b' },
    { cat: 'bobblehead', hdr: '🎯 BOBBLEHEAD COLLECTED!', title: 'Vault-Tec Bobblehead (Heroic Brass)', col: '#ffd700' },
    { cat: 'magazine', hdr: '📚 SKILL MAGAZINE COLLECTED!', title: 'Perk Magazine Issue (Retro Synth)', col: '#00e5ff' },
    { cat: 'star_core', hdr: '⭐ STAR CORE INSTALLED!', title: 'Galactic Zone Star Core (Sci-Fi)', col: '#66d9ff' },
    { cat: 'cappy', hdr: '🤠 HIDDEN CAPPY FOUND!', title: 'Cappy in a Haystack Clue (Carnival)', col: '#ff6b6b' },
    { cat: 'overdue_book', hdr: '📖 OVERDUE BOOK COLLECTED!', title: 'Boston Library Overdue Book (+5 Tokens)', col: '#ffa94d' },
    { cat: 'companion', hdr: '🤝 COMPANION PERK UNLOCKED!', title: 'Max Affinity Companion Perk', col: '#ff79c6' },
    { cat: 'unique', hdr: '⚔️ UNIQUE GEAR COLLECTED!', title: 'Iconic Wasteland Loot', col: '#c466ff' }
  ];
  const d = demos[testFanfareIdx % demos.length];
  testFanfareIdx++;
  playCollectibleFanfare(d.cat);
  showFanfareToast(d.hdr, d.title, d.col);
}

function resolveCollectibleMeta(id, data) {
  if (id.startsWith('ob_')) {
    for (const grp of (data.overdue_books && data.overdue_books.groups || [])) {
      const bk = (grp.books || []).find(b => b.id === id);
      if (bk) {
        return {
          cat: 'overdue_book',
          hdr: '📖 OVERDUE BOOK COLLECTED!',
          title: `${bk.label} (${grp.name} • +5 Tokens)`,
          col: '#ffa94d'
        };
      }
    }
    return { cat: 'overdue_book', hdr: '📖 OVERDUE BOOK COLLECTED!', title: id, col: '#ffa94d' };
  }
  if (id.startsWith('holotape_eddie_')) {
    const t = (data.eddie_winter && data.eddie_winter.tapes || []).find(x => x.id === id);
    return { cat: 'eddie_winter', hdr: '📼 EDDIE WINTER TAPE FOUND!', title: t ? `Eddie Winter Holotape ${t.number} (${t.loc_name})` : id, col: '#ffb82b' };
  }
  if (id.startsWith('star_core_')) {
    const sc = (typeof NUKA_STAR_CORES !== 'undefined') ? NUKA_STAR_CORES.find(x => x.id === id) : null;
    return { cat: 'star_core', hdr: '⭐ STAR CORE INSTALLED!', title: sc ? `${sc.name} (${sc.zone})` : id, col: '#66d9ff' };
  }
  if (id.startsWith('cappy_')) {
    const cp = (typeof NUKA_HIDDEN_CAPPYS !== 'undefined') ? NUKA_HIDDEN_CAPPYS.find(x => x.id === id) : null;
    return { cat: 'cappy', hdr: '🤠 HIDDEN CAPPY FOUND!', title: cp ? `${cp.name} [Clue: ${cp.letter}]` : id, col: '#ff6b6b' };
  }
  if (id.startsWith('quest_')) {
    const qid = id.slice(6);
    const qObj = (data.quests_tracker?.items || []).find(x => x.id === qid);
    return { cat: 'unique', hdr: '📜 QUEST COMPLETED!', title: qObj ? `${qObj.name} (${qObj.sub_group})` : id, col: '#5ce1e6' };
  }
  for (const loc of (data.locations || [])) {
    const it = (loc.items || []).find(x => x.id === id);
    if (it) {
      if (it.type === 'bobblehead') return { cat: 'bobblehead', hdr: '🎯 BOBBLEHEAD COLLECTED!', title: `${it.title} (${loc.name})`, col: '#ffd700' };
      if (it.type === 'magazine') return { cat: 'magazine', hdr: '📚 SKILL MAGAZINE COLLECTED!', title: `${it.title} (${loc.name})`, col: '#00e5ff' };
      return { cat: 'unique', hdr: '⚔️ UNIQUE GEAR COLLECTED!', title: `${it.title} (${loc.name})`, col: '#c466ff' };
    }
  }
  return { cat: 'unique', hdr: '🎉 COLLECTIBLE FOUND!', title: id, col: '#22ff55' };
}

let prevCollectedIds = null;
let prevUnlockedCompanions = null;

function speakAlert(text, force = false) {
  if (!('speechSynthesis' in window)) return;
  // If voice is muted or chime only is selected, silence immediately unless explicitly forced by button click
  if (!force && (!voiceAlertsEnabled || chimeOnlyEnabled)) {
    window.speechSynthesis.cancel();
    return;
  }
  try {
    window.speechSynthesis.cancel();
    const utter = new SpeechSynthesisUtterance(text);
    utter.lang = 'en-US';
    utter.volume = Math.max(0.05, Math.min(1.0, voiceVolume));
    utter.rate = 0.96; // Calmer, less frantic

    const voices = window.speechSynthesis.getVoices();
    if (voices && voices.length > 0) {
      const preferred = voices.find(v => v.lang.startsWith('en') && (v.name.includes('Natural') || v.name.includes('Online') || v.name.includes('Google') || v.name.includes('David') || v.name.includes('George')));
      if (preferred) utter.voice = preferred;
    }

    window.speechSynthesis.speak(utter);
  } catch (e) {}
}

async function simulateAlert(locId) {
  initAudioContextOnUserGesture();
  await fetch('/api/simulate', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({loc_id: locId || null})
  });
  await fetchStatus();
}

function badgeForType(t) {
  if (t === 'bobblehead') return '<span class="badge badge-bobblehead">Bobblehead</span>';
  if (t === 'magazine') return '<span class="badge badge-magazine">Magazine</span>';
  if (t === 'unique') return '<span class="badge badge-unique">Unique Weapon/Gear</span>';
  if (t === 'power_armor') return '<span class="badge badge-power_armor">Power Armor</span>';
  if (t === 'holotape') return '<span class="badge" style="background:#ffb82b22; border:1px solid #ffb82b; color:#ffb82b;">📼 Eddie Winter Holotape</span>';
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
        <div class="item-where">📍 <b>Location:</b> ${item.where}</div>
      </div>
    </div>
  `;
}

function renderLocksBar(locks) {
  if (!locks || locks.length === 0) return '';
  const chips = locks.map(lk => {
    const icon = lk.kind === 'Terminal' ? '💻' : (lk.kind === 'Door' ? '🚪' : '🔒');
    const cls = 'lock-chip' + (lk.level === 'Master' ? ' master' : '') + (lk.unlocked ? ' unlocked' : '');
    const status = lk.unlocked ? ' (Unlocked ✓)' : '';
    return `<span class="${cls}">${icon} <b>${lk.level}</b>: ${lk.name}${status}</span>`;
  }).join('');
  return `<div class="locks-bar"><span style="font-size:0.78rem; color:#9effb5; align-self:center;">Locks &amp; terminals:</span> ${chips}</div>`;
}

async function toggleCollectible(itemId) {
  const charName = appData?.latest_save?.player_name || appData?.live_player?.player_name || appData?.stats?.character || 'Vault Dweller';
  await fetch('/api/toggle', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({character: charName, item_id: itemId})
  });
  await fetchStatus();
}

function toggleItem(itemId) {
  return toggleCollectible(itemId);
}

async function toggleOverdueGroup(itemIds, markCollected) {
  const charName = appData?.latest_save?.player_name || appData?.live_player?.player_name || appData?.stats?.character || 'Vault Dweller';
  await fetch('/api/toggle_batch', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({character: charName, item_ids: itemIds, collected: markCollected})
  });
  await fetchStatus();
}

async function saveSettings() {
  const ntfy_enabled = document.getElementById('chkNtfy').checked;
  const ntfy_topic = document.getElementById('txtNtfyTopic').value.trim();
  const pc_beep_enabled = document.getElementById('chkPcBeep').checked;
  const target_host = document.getElementById('txtTargetHost') ? document.getElementById('txtTargetHost').value.trim() : '127.0.0.1';
  await fetch('/api/settings', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({ntfy_enabled, ntfy_topic, pc_beep_enabled, target_host})
  });
}

async function connectTargetHost() {
  const host = document.getElementById('txtTargetHost').value.trim();
  if (!host) return;
  const pill = document.getElementById('connStatusPill');
  if (pill) {
    pill.innerText = `Connecting to ${host}...`;
    pill.style.color = '#ffb82b';
    pill.style.borderColor = '#ffb82b';
    pill.style.background = 'rgba(255,184,43,0.12)';
  }
  await fetch('/api/companion/connect', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({host})
  });
  await fetchStatus();
}

function setHostPreset(ip) {
  const input = document.getElementById('txtTargetHost');
  if (input) {
    input.value = ip;
    connectTargetHost();
  }
}

async function discoverConsoles() {
  const resEl = document.getElementById('discoverResult');
  if (resEl) resEl.innerText = 'Searching LAN for Fallout 4 games (UDP 28000)...';
  try {
    const res = await fetch('/api/companion/discover', {method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify({timeout: 2.5})});
    const data = await res.json();
    if (data.consoles && data.consoles.length > 0) {
      const c = data.consoles[0];
      const foundIp = c.ip;
      const mName = c.machine_type || c.machine_name || 'Console';
      if (resEl) resEl.innerText = `✨ Found ${mName} at ${foundIp}! Connecting...`;
      setHostPreset(foundIp);
    } else {
      if (resEl) resEl.innerText = '⚪ No console found via UDP. Enter PlayStation IP manually!';
    }
  } catch (err) {
    if (resEl) resEl.innerText = 'Discovery error: ' + err.message;
  }
}

function jumpToHiddenCappy(cappyId) {
  jumpToTab('tabHiddenCappys', 'hidden_cappys');
  setTimeout(() => {
    const el = document.getElementById(`cappyCard_${cappyId}`);
    if (el) {
      el.scrollIntoView({ behavior: 'smooth', block: 'center' });
      const prevShadow = el.style.boxShadow;
      el.style.boxShadow = '0 0 18px rgba(255, 215, 0, 0.9)';
      el.style.borderColor = '#ffd700';
      setTimeout(() => { el.style.boxShadow = prevShadow; }, 2200);
    }
  }, 80);
}

function jumpToMagazine(magId) {
  activeMagazineSeries = 'ALL';
  jumpToTab('tabMagazines', 'magazine');
  setTimeout(() => {
    let el = document.getElementById(`magCard_${magId}`);
    if (!el) {
      const searchEl = document.getElementById('searchInput');
      if (searchEl && searchEl.value) {
        searchEl.value = '';
        renderMagazinesSection();
        el = document.getElementById(`magCard_${magId}`);
      }
    }
    if (el) {
      el.scrollIntoView({ behavior: 'smooth', block: 'center' });
      const prevShadow = el.style.boxShadow;
      el.style.boxShadow = '0 0 18px rgba(0, 229, 255, 0.9)';
      el.style.borderColor = '#00e5ff';
      setTimeout(() => { el.style.boxShadow = prevShadow; }, 2200);
    }
  }, 80);
}

function jumpToTab(tabId, filterName) {
  const tab = document.getElementById(tabId);
  if (tab) {
    const panel = tab.closest('.panel');
    if (panel && panel.classList.contains('collapsed')) {
      panel.classList.remove('collapsed');
      if (typeof saveCollapsedState === 'function') saveCollapsedState();
      if (typeof updateCollapseAllButton === 'function') updateCollapseAllButton();
    }
    setFilter(filterName);
    tab.scrollIntoView({ behavior: 'smooth', block: 'start' });
  }
}

function setFilter(f) {
  currentFilter = f;
  const tabs = {
    'uncollected': 'tabUncollected',
    'advisor_safe': 'tabAdvisorSafe',
    'advisor_wait': 'tabAdvisorWait',
    'advisor_active': 'tabAdvisorActive',
    'advisor_local': 'tabAdvisorLocal',
    'blueprints': 'tabBlueprints',
    'unmarked_secrets': 'tabUnmarkedSecrets',
    'power_armor': 'tabPowerArmor',
    'poi_lore': 'tabPoiLore',
    'locks': 'tabLocks',
    'bobblehead': 'tabBobble',
    'magazine': 'tabMagazines',
    'unique': 'tabUniques',
    'eddie_winter': 'tabEddieWinter',
    'star_cores': 'tabStarCores',
    'hidden_cappys': 'tabHiddenCappys',
    'overdue_books': 'tabOverdueBooks',
    'quests_tracker': 'tabQuests',
    'companions': 'tabCompanions',
    'perks_guide': 'tabPerks',
    'all': 'tabAll'
  };
  Object.keys(tabs).forEach(k => {
    const el = document.getElementById(tabs[k]);
    if (el) el.className = (k === f) ? 'armed' : '';
  });
  renderLocationsList();
  if (typeof drawPipboyMap === 'function') drawPipboyMap();
}

const openFacilityDrawers = new Set();

function toggleFacilityDrawer(refrFid) {
  const key = String(refrFid);
  if (openFacilityDrawers.has(key)) openFacilityDrawers.delete(key);
  else openFacilityDrawers.add(key);
  renderSettlementsList();
  renderActiveDungeon();
}

async function toggleSettlementFacility(refrFid, kind) {
  const charName = appData?.stats?.character || 'Vault Dweller';
  try {
    const res = await fetch('/api/settlement/toggle_facility', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ character: charName, refr_fid: refrFid, kind })
    });
    const out = await res.json();
    if (out && out.ok) {
      await fetchStatus();
    }
  } catch (e) {}
}

function buildSettlementFacilitiesHtml(st, compact = false) {
  if (!st || !st.owned) return '';
  const facs = Array.isArray(st.facilities) ? st.facilities : [];
  const manualSet = new Set(st.manual_facilities || []);
  const catalog = Array.isArray(appData?.facility_catalog) ? appData.facility_catalog : [];

  // Aggregate instances by (category, kind, label) so multiples collapse into clean pills (e.g. Weapons Workbench x2)
  const grouped = new Map();
  for (const f of facs) {
    const k = `${f.category || 'workstation'}|${f.kind}|${f.label || f.short_label}`;
    if (!grouped.has(k)) grouped.set(k, { ...f, count: 0 });
    grouped.get(k).count += 1;
  }

  const orderCat = { store: 0, workstation: 1, utility: 2 };
  const sortedPills = Array.from(grouped.values()).sort((a, b) => {
    const ca = orderCat[a.category] ?? 9;
    const cb = orderCat[b.category] ?? 9;
    if (ca !== cb) return ca - cb;
    return (a.label || '').localeCompare(b.label || '');
  });

  const pillsHtml = sortedPills.length > 0
    ? sortedPills.map(f => {
        const isStore = f.category === 'store';
        const isUtil = f.category === 'utility';
        const bg = isStore ? 'rgba(255,209,102,0.16)' : (isUtil ? 'rgba(181,255,107,0.12)' : 'rgba(92,225,230,0.13)');
        const border = isStore ? 'rgba(255,209,102,0.65)' : (isUtil ? 'rgba(181,255,107,0.5)' : 'rgba(92,225,230,0.5)');
        const col = isStore ? '#ffe8a3' : (isUtil ? '#dcffad' : '#baf6ff');
        const cntTxt = f.count > 1 ? ` &times;${f.count}` : '';
        const srcTitle = f.source === 'built' ? 'Detected in save (Player-built)' : (f.source === 'vanilla' ? 'Pre-existing settlement station' : 'Manually marked');
        return `<span title="${srcTitle}" style="background:${bg}; border:1px solid ${border}; color:${col}; font-size:0.74rem; padding:2px 7px; border-radius:4px; display:inline-flex; align-items:center; gap:3px;">${f.icon || '🛠️'} ${f.label || f.short_label}${cntTxt}</span>`;
      }).join('')
    : `<span style="font-size:0.75rem; color:#88cc99; font-style:italic;">No stores or workstations detected yet</span>`;

  const drawerOpen = openFacilityDrawers.has(String(st.refr_fid));
  let drawerHtml = '';
  if (drawerOpen && catalog.length > 0) {
    const autoKinds = new Set(facs.filter(f => f.source !== 'manual').map(f => f.kind));
    drawerHtml = `
      <div style="margin-top:8px; padding:8px; background:rgba(3,14,6,0.9); border:1px dashed rgba(34,255,85,0.38); border-radius:5px;">
        <div style="font-size:0.73rem; color:#9effb5; margin-bottom:6px;">
          Toggle built <b>Stores &amp; Workstations</b> manually (synced to your playthrough • ideal for PS5/console or interior builds):
        </div>
        <div style="display:flex; flex-wrap:wrap; gap:5px;">
          ${catalog.map(c => {
            const isAuto = autoKinds.has(c.kind);
            const isMan = manualSet.has(c.kind);
            const on = isAuto || isMan;
            const style = on
              ? 'background:rgba(34,255,85,0.22); border:1px solid #22ff55; color:#e6ffeb;'
              : 'background:rgba(8,22,10,0.7); border:1px solid rgba(34,255,85,0.25); color:#82b88f;';
            const tag = isAuto ? ' (Auto)' : (isMan ? ' ✓' : '');
            return `<button style="padding:3px 7px; font-size:0.72rem; border-radius:4px; cursor:pointer; ${style}" onclick="toggleSettlementFacility(${st.refr_fid}, '${c.kind}')">${c.icon} ${c.short_label}${tag}</button>`;
          }).join('')}
        </div>
      </div>
    `;
  }

  return `
    <div style="margin-top:${compact ? '6px' : '8px'}; padding-top:${compact ? '6px' : '7px'}; border-top:1px dotted rgba(34,255,85,0.25);">
      <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:6px;">
        <div style="display:flex; flex-wrap:wrap; gap:5px; align-items:center;">
          <span style="font-size:0.74rem; font-weight:bold; color:#9effb5;">🛠️ Stores &amp; Stations:</span>
          ${pillsHtml}
        </div>
        <button style="padding:2px 8px; font-size:0.71rem; border-color:rgba(255,209,102,0.55); color:#ffe8a3; background:rgba(255,209,102,0.10);" onclick="toggleFacilityDrawer(${st.refr_fid})">${drawerOpen ? '✕ Close' : '+ Mark Built'}</button>
      </div>
      ${drawerHtml}
    </div>
  `;
}

function renderSettlementsList() {
  if (!appData || !appData.settlements) return;
  const listEl = document.getElementById('settlementsList');
  const sumEl = document.getElementById('settlementSummary');
  syncUiTheaterButtons();

  const theaterSetts = appData.settlements.filter(s => (s.worldspace || 'commonwealth') === uiTheaterFilter);
  const owned = theaterSetts.filter(s => s.owned);
  const totalPop = owned.reduce((acc, s) => acc + (s.population || 0), 0);
  const totalUnassigned = owned.reduce((acc, s) => acc + (s.unassigned || 0), 0);
  if (sumEl) {
    sumEl.innerText = `Owned: ${owned.length} / ${theaterSetts.length} • Settlers: ${totalPop} (${totalUnassigned} unassigned)`;
  }
  const btnAll = document.getElementById('btnShowAllSettlements');
  if (btnAll) {
    btnAll.innerText = `Show all ${theaterSetts.length}: ${showAllSettlements ? 'ON' : 'OFF'}`;
  }

  const visible = showAllSettlements ? theaterSetts : owned;
  if (visible.length === 0) {
    const tLabel = uiTheaterFilter === 'farharbor' ? 'Far Harbor' : (uiTheaterFilter === 'nukaworld' ? 'Nuka-World' : 'Commonwealth');
    listEl.innerHTML = `<div style="padding:10px; color:#9effb5;">No owned settlements in ${tLabel} yet. Click "Show all ${theaterSetts.length}" to view unclaimed workshops.</div>`;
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
              <button style="padding:3px 7px; font-size:0.72rem;" onclick="centerOnCoords(${st.x}, ${st.y}, 3.6)">🗺️ Map</button>
            </div>
          </div>
          <div style="font-size:0.8rem; color:#88cc99; margin-top:4px;">Unclaimed settlement</div>
        </div>
      `;
    }

    const hasWarn = st.warnings && st.warnings.length > 0;
    const borderCol = hasWarn ? 'var(--pip-amber)' : 'var(--pip-green)';
    const trendArrow = st.happiness_target > st.happiness ? `📈 → ${st.happiness_target}%` : (st.happiness_target < st.happiness ? `📉 → ${st.happiness_target}%` : `• Target ${st.happiness_target}%`);
    const warnHtml = hasWarn
      ? `<div style="margin-top:7px; display:flex; flex-wrap:wrap; gap:5px;">` +
        st.warnings.map(w => `<span style="background:rgba(255,92,92,0.2); border:1px solid var(--pip-red); color:#ff9e9e; font-size:0.75rem; padding:2px 6px; border-radius:4px; font-weight:bold;">⚠️ ${w}</span>`).join('') +
        `</div>`
      : `<div style="margin-top:6px; font-size:0.76rem; color:#77ff99;">✓ All basic needs met</div>`;

    const foodVal = Math.round(st.food || 0);
    const waterVal = Math.round(st.water || 0);
    const safetyVal = Math.round(st.safety || 0);
    const powerVal = Math.round(st.power || 0);

    return `
      <div style="border:1.5px solid ${borderCol}; border-radius:6px; padding:10px; background:rgba(8,26,11,0.78);">
        <div style="display:flex; justify-content:space-between; align-items:center; gap:6px; border-bottom:1px dotted rgba(34,255,85,0.25); padding-bottom:6px;">
          <div style="font-weight:bold; font-size:0.98rem;">🏠 ${st.name}</div>
          <div style="display:flex; gap:5px; align-items:center;">
            ${distBadge}
            <button style="padding:3px 7px; font-size:0.72rem;" onclick="centerOnCoords(${st.x}, ${st.y}, 3.6)">🗺️ Map</button>
          </div>
        </div>
        <div style="display:grid; grid-template-columns:repeat(3, 1fr); gap:6px; margin-top:8px; font-size:0.83rem;">
          <div>👥 <b>Pop:</b> ${st.population} ${st.unassigned > 0 ? `<span style="color:var(--pip-amber);">(${st.unassigned} unassigned)</span>` : ''}</div>
          <div>😊 <b>Happiness:</b> ${st.happiness}% <span style="font-size:0.74rem; color:#9effb5;">(${trendArrow})</span></div>
          <div>🛏️ <b>Beds:</b> <span style="color:${st.beds < st.population ? 'var(--pip-red)' : 'var(--pip-green)'};">${st.beds}</span></div>
          <div>🌽 <b>Food:</b> <span style="color:${foodVal < st.population ? 'var(--pip-red)' : 'var(--pip-green)'};">${foodVal}</span></div>
          <div>💧 <b>Water:</b> <span style="color:${waterVal < st.population ? 'var(--pip-red)' : 'var(--pip-green)'};">${waterVal}</span></div>
          <div>🛡️ <b>Defense:</b> <span style="color:${safetyVal < st.population ? 'var(--pip-red)' : 'var(--pip-green)'};">${safetyVal}</span></div>
        </div>
        <div style="display:flex; justify-content:space-between; align-items:center; margin-top:5px; font-size:0.78rem; color:#9effb5;">
          <span>⚡ Power: ${powerVal}</span>
          <span>📻 Recruitment Beacon: ${st.radio > 0 ? 'ON 📡' : 'OFF'}</span>
        </div>
        ${warnHtml}
        ${buildSettlementFacilitiesHtml(st, false)}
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
  if (loc.category) parts.push(`Category: ${loc.category}`);
  if (loc.threat) parts.push(`Threat level: ${loc.threat}`);
  if (loc.enemies) parts.push(`Enemies: ${loc.enemies}`);
  if (loc.lore) parts.push(loc.lore);
  if (loc.items && loc.items.length > 0) {
    const uncol = loc.items.filter(i => !i.collected);
    if (uncol.length > 0) {
      parts.push(`There are ${uncol.length} valuable items to collect here.`);
    }
  }
  speakAlert(parts.join('. '), true);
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
    if (!loc && appData?.unmarked_secrets) {
      loc = appData.unmarked_secrets.find(s => s.id === selectedMapLocId) || null;
    }
    if (!loc && appData?.settlements) {
      loc = appData.settlements.find(s => s.id === selectedMapLocId || s.name === selectedMapLocId) || null;
    }
  }
  if (!loc) {
    loc = appData?.active_location;
  }

  if (!loc) {
    titleEl.innerText = '📍 NO LOCATION SELECTED YET';
    regionEl.innerText = '';
    container.innerHTML = '<div style="color:#9effb5;">Step through any door in-game or <b>tap any marker on the map below</b> to inspect field notes, history, enemies, locks, and collectibles!</div>';
    return;
  }

  const distTxt = (loc.dist_m !== null && loc.dist_m !== undefined) ? ` • 🧭 ${loc.dist_m} m ${loc.direction || ''}` : '';
  const remCount = (loc.remaining_count !== undefined) ? loc.remaining_count : 0;
  titleEl.innerText = `📍 ${loc.name} ${remCount > 0 ? `(${remCount} left)` : ''}${distTxt}`;

  const catBadge = loc.category ? `<span class="badge" style="background:rgba(34,255,85,0.14); border:1px solid var(--pip-green-dim); color:var(--pip-green);">🏷️ ${loc.category}</span>` : '';
  const threatBadge = loc.threat ? `<span class="badge" style="background:rgba(255,170,0,0.14); border:1px solid rgba(255,170,0,0.4); color:var(--pip-amber);">⚠️ Threat: ${loc.threat}</span>` : '';
  const enemyBadge = loc.enemies ? `<span class="badge" style="background:rgba(255,80,80,0.14); border:1px solid rgba(255,80,80,0.35); color:#ff9999;">💀 Enemies: ${loc.enemies}</span>` : '';
  const respawnBadge = loc.respawn ? `<span class="badge" title="In-game respawn timer (Normal: 7 in-game days if visited, 20 in-game days if Cleared; Survival: 35d / 80d). Re-entering resets the timer." style="background:rgba(0,0,0,0.38); border:1px solid ${loc.respawn.color}; color:${loc.respawn.color};">${loc.respawn.badge_text}</span>` : '';

  let matchedSettlement = null;
  if (appData?.settlements && appData.settlements.length > 0) {
    const norm = (s) => (s || '').toLowerCase().replace(/[-_']/g, ' ').replace(/\s+/g, ' ').trim();
    const locNorm = norm(loc.name);
    const lx = loc.coords ? loc.coords.x : (loc.x !== undefined ? loc.x : null);
    const ly = loc.coords ? loc.coords.y : (loc.y !== undefined ? loc.y : null);
    matchedSettlement = appData.settlements.find(s => {
      const sn = norm(s.name);
      if (sn && locNorm && (sn === locNorm || locNorm.startsWith(sn + ' ') || sn.startsWith(locNorm + ' '))) return true;
      if (lx !== null && ly !== null && s.x !== undefined && s.y !== undefined) {
        return Math.hypot(lx - s.x, ly - s.y) < 1200;
      }
      return false;
    }) || null;
  }

  const settlementBadge = matchedSettlement
    ? (matchedSettlement.owned
        ? `<span class="badge" style="background:rgba(34,255,85,0.2); border:1px solid #22ff55; color:#a8ffbe;">🏠 Your Settlement</span>`
        : `<span class="badge" style="background:rgba(255,184,43,0.18); border:1px solid #ffb82b; color:#ffe08a;">🏠 Claimable Settlement</span>`)
    : '';

  const hasFloorplan = (appData?.floorplans && (appData.floorplans[loc.id] || Object.values(appData.floorplans).find(f => f.cell_id === loc.id || f.name.toLowerCase() === (loc.name || '').toLowerCase()))) ? true : false;
  const fpTargetId = hasFloorplan ? (appData.floorplans[loc.id] ? loc.id : Object.keys(appData.floorplans).find(k => appData.floorplans[k].cell_id === loc.id || appData.floorplans[k].name.toLowerCase() === (loc.name || '').toLowerCase())) : null;
  const enterInteriorBtn = `<button style="padding:4px 10px; font-size:0.75rem; border-color:#00e5ff; color:#b3f7ff; background:rgba(0,229,255,0.18); font-weight:bold; cursor:pointer;" onclick="enterInteriorFromWorld('${fpTargetId || loc.id}')">🏢 Enter Interior Map &amp; Blueprint</button>`;

  regionEl.innerHTML = `
    <div style="display:flex; gap:6px; flex-wrap:wrap; align-items:center;">
      ${settlementBadge} ${catBadge} ${threatBadge} ${enemyBadge} ${respawnBadge}
      <button style="padding:4px 9px; font-size:0.75rem; margin-left:4px;" onclick="readPoiLore('${loc.id}')">🔊 Read Field Guide</button>
      ${enterInteriorBtn}
    </div>
  `;

  let loreHtml = '';
  if (loc.lore) {
    loreHtml = `
      <div style="margin-bottom:12px; padding:10px 12px; background:rgba(6,25,12,0.65); border-left:3px solid var(--pip-green); font-size:0.88rem; line-height:1.48; color:#d8ffd9; border-radius:3px;">
        📜 <b>History & Field Notes:</b> ${loc.lore}
      </div>
    `;
  }

  let itemsHtml = '';
  if (loc.items && loc.items.length > 0) {
    itemsHtml = loc.items.map(renderItemCard).join('');
  } else {
    itemsHtml = `<div style="padding:8px; color:#8cd89e; font-size:0.83rem;">ℹ️ No unique perk magazines or bobbleheads cataloged here. Free to scavenge for ammo, scrap, and pre-war loot!</div>`;
  }

  if (loc.coords && loc.coords.x !== null && loc.coords.y !== null) {
    const catLower = String(loc.category || '').toLowerCase();
    const paPool = catLower.includes('nuka-world')
      ? (appData?.nukaworld_extras?.power_armors || [])
      : (catLower.includes('far harbor') ? (appData?.farharbor_extras?.power_armors || []) : (appData?.power_armors || []));
    const nearbyPAs = paPool.filter(pa => !pa.claimed && pa.x != null && pa.y != null && Math.hypot(pa.x - loc.coords.x, pa.y - loc.coords.y) <= 5000);
    if (nearbyPAs.length > 0) {
      itemsHtml += nearbyPAs.map(pa => {
        const distM = Math.round(Math.hypot(pa.x - loc.coords.x, pa.y - loc.coords.y) / 70);
        return `<div style="margin-top:6px; padding:7px 10px; background:rgba(36, 14, 56, 0.72); border:1px solid #c466ff; border-radius:5px; font-size:0.83rem; color:#edd6ff;">🛡️ <b>Power Armor Nearby:</b> ${pa.name}${pa.suit_label ? ` (${pa.suit_label})` : ''} <span style="opacity:0.75;">(${distM} m from marker)</span></div>`;
      }).join('');
    }
  }

  const locksHtml = renderLocksBar(loc.locks);

    const adv = loc.quest_advisor || { status: 'standalone', badge_text: '🟢 SAFE TO CLEAR NOW', badge_color: '#22ff55', quest_name: 'Standalone Location', faction: 'None', advice: 'Standalone Commonwealth location. No blocking main or faction quests. Safe to explore and loot immediately!' };
  const advHtml = `
    <div style="margin-bottom:12px; padding:10px 14px; background:rgba(6,22,12,0.88); border:1.5px solid ${adv.badge_color}; border-radius:6px; box-shadow:0 0 10px ${adv.badge_color}33;">
      <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:6px; margin-bottom:6px;">
        <span class="badge" style="font-size:0.84rem; font-weight:bold; background:${adv.badge_color}22; border:1px solid ${adv.badge_color}; color:${adv.badge_color}; padding:4px 10px;">
          ${adv.badge_text}
        </span>
        <span style="font-size:0.80rem; color:#c6ffd0;">
          Quest: <b style="color:#ffffff;">${adv.quest_name}</b> ${adv.faction && adv.faction !== 'None' ? `(${adv.faction})` : ''}
        </span>
      </div>
      <div style="font-size:0.86rem; line-height:1.44; color:#ffffff;">
        💡 <b>Clearance Advice:</b> ${adv.advice}
      </div>
    </div>
  `;

  if (loc.is_unmarked) {
    const secHtml = `
      <div style="margin-bottom:12px; padding:12px 14px; background:rgba(0,229,255,0.12); border:1.5px solid #00e5ff; border-radius:6px; box-shadow:0 0 12px rgba(0,229,255,0.25);">
        <div style="font-weight:bold; color:#00e5ff; font-size:0.92rem; margin-bottom:4px;">
          🎁 Unmarked Secret Loot:
        </div>
        <div style="color:#ffffff; font-size:0.90rem; font-weight:bold;">
          ${loc.secret_loot}
        </div>
        <div style="color:#d8f8ff; font-size:0.85rem; line-height:1.48; margin-top:8px;">
          ${loc.description}
        </div>
        <div style="color:#ffe066; font-size:0.83rem; line-height:1.4; margin-top:8px; padding-top:8px; border-top:1px dashed rgba(0,229,255,0.35);">
          💡 <b>Entry & Tactical Tips:</b> ${loc.tips}
        </div>
      </div>
    `;
    container.innerHTML = secHtml;
    return;
  }

  let floorplanBanner = '';
  if (hasFloorplan) {
    floorplanBanner = `
      <div style="margin-bottom:12px; padding:11px 14px; background:rgba(34,255,85,0.12); border:1.5px solid var(--pip-green); border-radius:6px; display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:10px; box-shadow:0 0 14px rgba(34,255,85,0.22);">
        <div>
          <div style="font-weight:bold; color:var(--pip-green); font-size:0.92rem; display:flex; align-items:center; gap:6px;">
            <span>📐 ARCHITECTURAL BLUEPRINT AVAILABLE</span>
          </div>
          <div style="color:#d8ffd9; font-size:0.80rem; margin-top:2px;">
            Multi-level interior vector schematic with elevation, drainage pumps, and loot pins.
          </div>
        </div>
        <button style="padding:7px 15px; font-size:0.82rem; font-weight:bold; background:var(--pip-green); color:#031004; border:none; border-radius:4px; cursor:pointer; font-family:Consolas, monospace; letter-spacing:0.5px; box-shadow:0 0 10px rgba(34,255,85,0.5);" onclick="openFloorplanModal('${fpTargetId}')">
          📐 VIEW INTERIOR MAP
        </button>
      </div>
    `;
  }

  let settlementBanner = '';
  if (matchedSettlement) {
    const st = matchedSettlement;
    if (st.owned) {
      settlementBanner = `
        <div style="margin-bottom:12px; padding:10px 14px; background:rgba(14,42,20,0.85); border:1.5px solid #22ff55; border-radius:6px;">
          <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px;">
            <div>
              <div style="font-weight:bold; color:#a8ffbe; font-size:0.92rem;">🏠 YOUR SETTLEMENT (CLAIMED)</div>
              <div style="font-size:0.82rem; color:#d8ffd9; margin-top:2px;">
                👥 ${st.population} settlers &bull; 😊 ${st.happiness}% happiness &bull; 🛏️ ${st.beds} beds &bull; 🌽 ${Math.round(st.food)} food &bull; 💧 ${Math.round(st.water)} water &bull; 🛡️ ${Math.round(st.safety)} defense
              </div>
            </div>
            ${st.warnings && st.warnings.length > 0 ? `<span class="badge" style="background:rgba(255,184,43,0.18); border:1px solid #ffb82b; color:#ffe08a;">⚠️ ${st.warnings.join(', ')}</span>` : ''}
          </div>
          ${buildSettlementFacilitiesHtml(st, true)}
        </div>
      `;
    } else {
      settlementBanner = `
        <div style="margin-bottom:12px; padding:10px 14px; background:rgba(42,30,8,0.75); border:1.5px solid #ffb82b; border-radius:6px;">
          <div style="font-weight:bold; color:#ffe08a; font-size:0.92rem;">🏠 CLAIMABLE SETTLEMENT (WORKSHOP AVAILABLE!)</div>
          <div style="font-size:0.83rem; color:#fff2cc; margin-top:3px; line-height:1.42;">
            This location can be claimed as a <b>Settlement</b>! Clear out any enemies in the area (or complete the settlers' quest) and then activate the red <b>Workshop</b> to start building.
          </div>
        </div>
      `;
    }
  }

  container.innerHTML = floorplanBanner + settlementBanner + advHtml + loreHtml + itemsHtml + locksHtml;
}

function speakEddieTape(num) {
  if (!appData || !appData.eddie_winter) return;
  const t = appData.eddie_winter.tapes.find(x => x.number === num);
  if (!t) return;
  speakAlert(`Eddie Winter Holotape ${t.number} at ${t.loc_name}. ${t.where}`, true);
}

function renderEddieWinterSection() {
  if (!appData || !appData.eddie_winter) return;
  const ew = appData.eddie_winter;
  const q = (document.getElementById('searchInput').value || '').trim().toLowerCase();
  const listEl = document.getElementById('locationsList');

  const progressPct = Math.round((ew.collected_count / ew.total_count) * 100);

  const keypadSlots = ew.tapes.map(t => {
    if (t.collected) {
      return `
        <div style="flex:1; min-width:48px; background:rgba(255,184,43,0.18); border:1.5px solid #ffb82b; border-radius:4px; padding:6px 2px; text-align:center;">
          <div style="font-size:0.65rem; color:#ffe8b3;">TAPE ${t.number}</div>
          <div style="font-size:1.05rem; font-weight:bold; color:#ffffff;">✓ CODE</div>
          <div style="font-size:0.62rem; color:#a8ffbe;">DECIPHERED</div>
        </div>
      `;
    } else {
      return `
        <div style="flex:1; min-width:48px; background:rgba(20,20,20,0.5); border:1px dashed #666; border-radius:4px; padding:6px 2px; text-align:center; opacity:0.65;">
          <div style="font-size:0.65rem; color:#888;">TAPE ${t.number}</div>
          <div style="font-size:1.05rem; font-weight:bold; color:#aaa;">🔒 [ ? ]</div>
          <div style="font-size:0.62rem; color:#ff7777;">LOCKED</div>
        </div>
      `;
    }
  }).join('');

  const bunker = ew.bunker;
  const isCaseClosed = Boolean(ew.case_closed || bunker.case_closed);
  const bunkerDistBadge = (bunker && bunker.dist_m !== null && bunker.dist_m !== undefined)
    ? `<span class="dist-pill" style="border-color:${bunker.ready ? '#22ff55' : '#ff9500'}; color:#ffffff;">🧭 ${bunker.dist_m} m ${bunker.direction || ''}</span>`
    : '';

  const bunkerTitle = isCaseClosed
    ? `✅ CASE CLOSED: ${bunker.name}`
    : (bunker.ready ? `🗝️ READY TO BREACH: ${bunker.name}` : `🔒 DESTINATION: ${bunker.name}`);
  const bunkerStatusHtml = isCaseClosed
    ? '<span style="color:#22ff55; font-weight:bold;">✅ Case Closed! All 10 holotapes acquired, Eddie Winter has been dealt with in Andrew Station, and Nick Valentine\'s <i>Close to Metal</i> perk is unlocked!</span>'
    : (bunker.ready
      ? '<span style="color:#22ff55; font-weight:bold;">All 10 holotapes acquired! The keypad cipher code is complete. You can now unlock the bunker blast door in Andrew Station and confront Eddie Winter!</span>'
      : `<span style="color:#ffb82b;">Bunker keypad locked. Requires all 10 holotapes (${ew.collected_count}/10 gathered, ${10 - ew.collected_count} remaining).</span>`);

  const bunkerCard = `
    <div style="border:2px solid ${bunker.ready || isCaseClosed ? '#22ff55' : '#ff9500'}; border-radius:8px; padding:14px; background:${isCaseClosed ? 'rgba(10,30,14,0.86)' : 'rgba(25,18,6,0.85)'}; box-shadow:0 0 14px ${bunker.ready || isCaseClosed ? 'rgba(34,255,85,0.25)' : 'rgba(255,149,0,0.2)'}; margin-bottom:14px;">
      <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px;">
        <div>
          <div style="font-size:1.15rem; font-weight:bold; color:${bunker.ready || isCaseClosed ? '#22ff55' : '#ffb82b'};">
            ${bunkerTitle}
          </div>
          <div style="font-size:0.83rem; color:#ffe8b3; margin-top:3px;">
            📍 Andrew Station (Subway Tunnels Sub-Level) • Target: Mob Boss <b>Eddie Winter</b>
          </div>
        </div>
        <div style="display:flex; gap:8px; align-items:center;">
          ${bunkerDistBadge}
          <button style="padding:6px 12px; font-size:0.82rem; border-color:#ffb82b; color:#ffe8b3; background:rgba(255,184,43,0.18);" onclick="centerOnCoords(${bunker.x}, ${bunker.y}, 3.8)">🗺️ Center Andrew Station</button>
        </div>
      </div>
      <div style="margin-top:10px; padding:9px 12px; background:rgba(0,0,0,0.35); border-left:3px solid ${bunker.ready || isCaseClosed ? '#22ff55' : '#ff9500'}; border-radius:4px; font-size:0.84rem; line-height:1.45; color:#f0f0f0;">
        <b>Status:</b> ${bunkerStatusHtml}
        <div style="margin-top:6px; color:#c6ffd0;">
          🎁 <b>Mission Rewards:</b> Unique Weapon <b>Eddie\'s Peace</b> (.44 Revolver with +50% limb damage) &amp; Nick Valentine Companion Perk <b>Close to Metal</b> (+1 terminal guess, 50% faster lockout cooldown).
        </div>
      </div>
    </div>
  `;

  const filteredTapes = ew.tapes.filter(t => {
    if (!q) return true;
    return (t.title + ' ' + t.loc_name + ' ' + t.where).toLowerCase().includes(q);
  });

  const tapesHtml = filteredTapes.map(t => {
    const isCol = t.collected;
    const colClass = isCol ? 'item-card collected' : 'item-card';
    const checkMark = isCol ? '✓' : '';
    const distBadge = (t.dist_m !== null && t.dist_m !== undefined)
      ? `<span class="dist-pill" style="font-size:0.75rem; padding:2px 7px;">🧭 ${t.dist_m} m ${t.direction || ''}</span>`
      : '';

    return `
      <div class="${colClass}" style="border:1.5px solid ${isCol ? 'var(--pip-green-dim)' : '#ffb82b'}; border-radius:6px; padding:12px; background:rgba(18,14,4,0.7); margin-bottom:8px; display:flex; gap:12px; align-items:flex-start; ${isCol ? 'opacity:0.6;' : ''}">
        <div class="check-box" style="margin-top:4px; border-color:${isCol ? 'var(--pip-green)' : '#ffb82b'}; color:${isCol ? 'var(--pip-green)' : '#ffb82b'}; cursor:pointer;" onclick="toggleCollectible('${t.id}')">${checkMark}</div>
        <div style="flex:1;">
          <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:6px;">
            <div style="font-size:1.0rem; font-weight:bold; color:${isCol ? '#a8ffbe' : '#ffe8b3'};">
              📼 ${t.title} <span style="font-size:0.80rem; font-weight:normal; color:#ffb82b; margin-left:6px;">[Digit Code #${t.number}]</span>
            </div>
            <div style="display:flex; gap:6px; align-items:center;">
              ${distBadge}
              <button style="padding:4px 9px; font-size:0.76rem; border-color:#ffb82b; color:#ffe8b3;" onclick="centerOnCoords(${t.x}, ${t.y}, 4.0)">🗺️ Show on Map</button>
              <button style="padding:4px 9px; font-size:0.76rem;" onclick="speakEddieTape(${t.number})">🔊 Read Aloud</button>
            </div>
          </div>
          <div style="font-size:0.86rem; color:#ffb82b; margin-top:3px; font-weight:bold;">
            📍 Precinct / Station: ${t.loc_name}
          </div>
          <div style="font-size:0.82rem; color:#e0e0e0; margin-top:4px; line-height:1.4; padding:6px 8px; background:rgba(0,0,0,0.3); border-left:2px solid ${isCol ? 'var(--pip-green)' : '#ffb82b'}; border-radius:2px;">
            🔍 <b>Exact Spot:</b> ${t.where}
          </div>
        </div>
      </div>
    `;
  }).join('');

  listEl.innerHTML = `
    <div style="border:2px solid #ffb82b; border-radius:8px; padding:14px; background:rgba(28,20,6,0.9); margin-bottom:14px; box-shadow:0 0 12px rgba(255,184,43,0.2);">
      <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px;">
        <div>
          <div style="font-size:1.18rem; font-weight:bold; color:#ffb82b; letter-spacing:1px;">
            📁 CASE FILE: OPERATION LONG TIME COMING (NICK VALENTINE)
          </div>
          <div style="font-size:0.83rem; color:#ffe8b3; margin-top:3px;">
            Target: <b>Eddie Winter</b> • Pre-War Boston Mob Kingpin • Status: ${isCaseClosed ? '<b style="color:#22ff55;">✅ CASE CLOSED — Justice Served!</b>' : 'Hidden in Andrew Station Bunker'}
          </div>
        </div>
        <div style="font-size:1.0rem; font-weight:bold; color:${isCaseClosed ? '#a8ffbe' : '#ffe8b3'}; padding:4px 10px; background:${isCaseClosed ? 'rgba(34,255,85,0.2)' : 'rgba(255,184,43,0.18)'}; border:1px solid ${isCaseClosed ? '#22ff55' : '#ffb82b'}; border-radius:4px;">
          ${isCaseClosed ? `✅ CASE CLOSED • ${ew.collected_count}/${ew.total_count}` : `Tapes: ${ew.collected_count} / ${ew.total_count} (${progressPct}%)`}
        </div>
      </div>
      <div style="margin-top:10px; font-size:0.84rem; line-height:1.45; color:#f5f0e1;">
        Before the Great War, detective Nick Valentine (the human original) pursued notorious gangster Eddie Winter. Winter struck a deal, became a ghoul intentionally before the bombs fell, and sealed himself inside a subterranean concrete fallout shelter beneath Andrew Station. The Commonwealth police precincts confiscated 10 audio holotapes containing numerical cipher fragments for his bunker blast door keypad. Reconstruct all 10 code fragments to bring Eddie Winter to justice.
      </div>

      <div style="margin-top:12px;">
        <div style="font-size:0.76rem; color:#ffe8b3; margin-bottom:5px; font-weight:bold; letter-spacing:0.5px;">
          🔢 10-DIGIT BUNKER KEYPAD CODE CIPHER:
        </div>
        <div style="display:flex; gap:6px; flex-wrap:wrap;">
          ${keypadSlots}
        </div>
      </div>
    </div>

    ${bunkerCard}

    <div style="font-size:0.92rem; font-weight:bold; color:#ffb82b; margin:12px 0 8px 0; letter-spacing:0.5px;">
      📼 POLICE PRECINCT EVIDENCE LOCKERS &amp; HOLOTAPE REPOSITORIES (10 LOCATIONS)
    </div>
    ${tapesHtml}
  `;
}

function renderCompanionsSection() {
  if (!appData || !appData.companions) return;
  const compData = appData.companions;
  const q = (document.getElementById('searchInput').value || '').trim().toLowerCase();
  const listEl = document.getElementById('locationsList');

  const progressPct = Math.round((compData.unlocked_count / compData.total_count) * 100);
  const items = compData.items
    .filter(c => {
      if (!q) return true;
      return (c.companion + ' ' + c.perk_name + ' ' + c.effect + ' ' + c.likes + ' ' + c.location + ' ' + (c.current_location || '') + ' ' + (c.dlc || '')).toLowerCase().includes(q);
    })
    .slice()
    .sort((a, b) => {
      if (a.unlocked !== b.unlocked) return a.unlocked ? 1 : -1; // Show locked targets first so the next goal stands out
      return b.affinity - a.affinity;
    });

  const headerHtml = `
    <div style="border:2px solid #ff79c6; border-radius:8px; padding:14px; background:rgba(36, 12, 28, 0.86); margin-bottom:12px;">
      <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px;">
        <div style="font-size:1.1rem; font-weight:bold; color:#ff9ed5;">🤝 COMPANION PERKS &amp; AFFINITY TRACKER</div>
        <span class="badge" style="background:rgba(255,121,198,0.2); border:1px solid #ff79c6; color:#ffd6ee; font-size:0.86rem;">
          ${compData.unlocked_count} / ${compData.total_count} Unlocked (${progressPct}%)
        </span>
      </div>
      <div style="background:#071209; border:1px solid rgba(255,121,198,0.5); border-radius:4px; height:12px; margin:10px 0; overflow:hidden;">
        <div style="background:linear-gradient(90deg, #ff79c6, #22ff55); height:100%; width:${progressPct}%; transition:width 0.3s;"></div>
      </div>
      <div style="font-size:0.82rem; color:#ffe6f4; line-height:1.45;">
        <b>Affinity Tiers in Fallout 4:</b> 0–249 <b>Neutral</b> &bull; 250 <b>Liked</b> &bull; 500 <b>Admired</b> &bull; 750 <b>Idolized</b> &bull; 1000 <b>Max (Perk Unlocked!)</b>.<br>
        <span style="color:#a8ffbe;">⚡ Base-game companions are synced live from your latest <code>.fos</code> save file (both Affinity and Perk unlock status).</span>
        <span style="color:#ffd180;">💡 Note: Dogmeat &amp; Ada have no Affinity perk (Dogmeat uses the standard <i>Attack Dog</i> perk instead).</span>
      </div>
    </div>
  `;

  if (items.length === 0) {
    listEl.innerHTML = headerHtml + '<div style="padding:12px; color:#ffd6ee;">No companions matched your search.</div>';
    return;
  }

  const cardsHtml = items.map(c => {
    const isUnlocked = c.unlocked;
    const borderCol = isUnlocked ? '#22ff55' : (c.affinity >= 500 ? '#ffb82b' : 'rgba(255,121,198,0.45)');
    const bgCol = isUnlocked ? 'rgba(14, 34, 18, 0.72)' : 'rgba(18, 12, 20, 0.78)';
    const dlcBadge = c.dlc
      ? `<span class="badge" style="background:rgba(160,120,255,0.18); border:1px solid #a078ff; color:#dfd1ff; font-size:0.72rem;">📦 ${c.dlc}</span>`
      : '';
    const statusBadge = isUnlocked
      ? `<span class="badge" style="background:rgba(34,255,85,0.2); border:1px solid #22ff55; color:#a8ffbe;">✅ PERK UNLOCKED</span>`
      : `<span class="badge" style="background:rgba(255,184,43,0.16); border:1px solid #ffb82b; color:#ffe08a;">📊 ${c.tier} (${Math.round(c.affinity)} / 1000)</span>`;
    const toggleBtn = !c.auto_tracked
      ? `<button style="padding:4px 9px; font-size:0.74rem;" onclick="toggleItem('${c.id}')">${isUnlocked ? '✓ Unlocked (Undo)' : 'Mark Unlocked'}</button>`
      : '';
    const barFill = isUnlocked ? 'linear-gradient(90deg, #22ff55, #69ff94)' : 'linear-gradient(90deg, #ff79c6, #ffb82b)';

    return `
      <div style="border:1px solid ${borderCol}; border-radius:7px; padding:12px; background:${bgCol}; margin-bottom:8px;">
        <div class="loc-header" style="align-items:flex-start;">
          <div>
            <div style="font-size:1.0rem; font-weight:bold; color:#ffffff;">
              👤 ${c.companion} <span style="color:#ff9ed5;">➔ 🏆 ${c.perk_name}</span> ${dlcBadge}
            </div>
            <div style="font-size:0.78rem; color:#9effb5; margin-top:3px;">📍 <b>Pickup Location:</b> ${c.location}</div>
            <div style="font-size:0.78rem; color:${(c.current_location || '').startsWith('Following') ? '#ffe08a' : '#7ae7f5'}; margin-top:2px;">🧭 <b>Current Location:</b> ${c.current_location || 'Unknown'}</div>
          </div>
          <div style="display:flex; gap:6px; align-items:center; flex-wrap:wrap;">
            ${statusBadge}
            ${toggleBtn}
          </div>
        </div>

        <div style="margin:8px 0; padding:8px 10px; background:rgba(0,0,0,0.32); border-left:3px solid ${borderCol}; border-radius:3px; font-size:0.86rem; color:#eaffef;">
          <b>Effect:</b> ${c.effect}
        </div>

        <div style="margin:8px 0 6px 0;">
          <div style="display:flex; justify-content:space-between; font-size:0.75rem; color:#ffd6ee; margin-bottom:3px;">
            <span>Affinity Progress</span>
            <span><b>${c.percent}%</b> (${Math.round(c.affinity)} / 1000)</span>
          </div>
          <div style="background:#071209; border:1px solid rgba(255,121,198,0.35); border-radius:4px; height:9px; overflow:hidden;">
            <div style="background:${barFill}; height:100%; width:${c.percent}%; transition:width 0.3s;"></div>
          </div>
        </div>

        <div style="font-size:0.78rem; line-height:1.45; color:#c8ffd4; margin-top:6px;">
          <span style="color:#69ff94;">👍 <b>Likes:</b></span> ${c.likes}<br>
          <span style="color:#ff8f8f;">👎 <b>Dislikes:</b></span> ${c.dislikes}
          ${c.quest_note ? `<br><span style="color:#ffd180;">⚠️ <b>Requirement:</b> ${c.quest_note}</span>` : ''}
        </div>
      </div>
    `;
  }).join('');

  listEl.innerHTML = headerHtml + cardsHtml;
}

let activePerkSpecial = 'ALL';
let activePerkTag = 'ALL';
let activePerkOwned = 'ALL'; // 'ALL', 'UNLOCKED', 'AVAILABLE', 'STAT_LOCKED'
let hideMaxedPerks = false;
try { hideMaxedPerks = localStorage.getItem('pipboy_hide_maxed_perks') === '1'; } catch (e) {}

function setPerkSpecialFilter(sp) {
  activePerkSpecial = sp;
  renderPerksGuideSection();
}

function setPerkTagFilter(tg) {
  activePerkTag = tg;
  renderPerksGuideSection();
}

function setPerkOwnedFilter(ow) {
  activePerkOwned = ow;
  renderPerksGuideSection();
}

function toggleHideMaxedPerks() {
  hideMaxedPerks = !hideMaxedPerks;
  try { localStorage.setItem('pipboy_hide_maxed_perks', hideMaxedPerks ? '1' : '0'); } catch (e) {}
  renderPerksGuideSection();
}

function renderPerksGuideSection() {
  if (!appData || !appData.perks_guide) return;
  const pg = appData.perks_guide;
  const spStats = pg.special || {};
  const hasSpecial = Object.keys(spStats).length > 0;
  const q = (document.getElementById('searchInput').value || '').trim().toLowerCase();
  const listEl = document.getElementById('locationsList');

  const specials = [
    { id: 'ALL', label: 'ALL S.P.E.C.I.A.L.' },
    { id: 'STR', label: hasSpecial && spStats.STR != null ? `STR ${spStats.STR}` : 'STR' },
    { id: 'PER', label: hasSpecial && spStats.PER != null ? `PER ${spStats.PER}` : 'PER' },
    { id: 'END', label: hasSpecial && spStats.END != null ? `END ${spStats.END}` : 'END' },
    { id: 'CHA', label: hasSpecial && spStats.CHA != null ? `CHA ${spStats.CHA}` : 'CHA' },
    { id: 'INT', label: hasSpecial && spStats.INT != null ? `INT ${spStats.INT}` : 'INT' },
    { id: 'AGI', label: hasSpecial && spStats.AGI != null ? `AGI ${spStats.AGI}` : 'AGI' },
    { id: 'LCK', label: hasSpecial && spStats.LCK != null ? `LCK ${spStats.LCK}` : 'LCK' }
  ];
  const tags = [
    { id: 'ALL', label: 'All Hidden Unlocks' },
    { id: 'recipes', label: '🧪 Recipes & Crafting' },
    { id: 'settlement', label: '🏗️ Settlement & Workshop' },
    { id: 'combat', label: '⚔️ Combat & Crits' },
    { id: 'survival', label: '☢️ Survival & Utility' }
  ];
  const specialColors = {
    STR: '#ff7070', PER: '#5ce1e6', END: '#7dff9b',
    CHA: '#ff9ed5', INT: '#ffe066', AGI: '#66b3ff', LCK: '#d59bff'
  };
  const tagLabels = {
    recipes: '🧪 Recipes',
    settlement: '🏗️ Settlement',
    combat: '⚔️ Combat',
    survival: '☢️ Survival'
  };

  const filtered = pg.items.filter(p => {
    if (hideMaxedPerks && p.current_rank >= p.max_rank) return false;
    if (activePerkSpecial !== 'ALL' && p.special !== activePerkSpecial) return false;
    if (activePerkTag !== 'ALL' && !(p.tags || []).includes(activePerkTag)) return false;
    if (activePerkOwned === 'UNLOCKED' && p.current_rank <= 0) return false;
    if (activePerkOwned === 'AVAILABLE' && !(p.current_rank <= 0 && p.eligible)) return false;
    if (activePerkOwned === 'STAT_LOCKED' && !(p.current_rank <= 0 && !p.eligible)) return false;
    if (q) {
      const hay = (
        p.name + ' ' + p.special + ' ' + p.official + ' ' +
        (p.tags || []).join(' ') + ' ' + (p.hidden_unlocks || []).join(' ')
      ).toLowerCase();
      if (!hay.includes(q)) return false;
    }
    return true;
  }).slice().sort((a, b) => {
    // 1. Unlocked first, 2. Available Now (meets S.P.E.C.I.A.L.), 3. Needs Higher S.P.E.C.I.A.L. (fewest missing points first)
    const tier = (p) => (p.current_rank > 0 ? 0 : (p.eligible ? 1 : 2));
    const td = tier(a) - tier(b);
    if (td !== 0) return td;
    if (tier(a) === 2 && a.missing_points !== b.missing_points) {
      return a.missing_points - b.missing_points;
    }
    const spOrder = ['STR', 'PER', 'END', 'CHA', 'INT', 'AGI', 'LCK'];
    const sd = spOrder.indexOf(a.special) - spOrder.indexOf(b.special);
    if (sd !== 0) return sd;
    return a.req - b.req;
  });

  const spBtns = specials.map(s => {
    const active = activePerkSpecial === s.id;
    const col = specialColors[s.id] || '#ffe066';
    return `<button onclick="setPerkSpecialFilter('${s.id}')" style="padding:4px 9px; font-size:0.76rem; font-weight:bold; border-color:${active ? col : 'rgba(255,224,102,0.35)'}; color:${active ? '#071209' : col}; background:${active ? col : 'rgba(0,0,0,0.35)'};">${s.label}</button>`;
  }).join('');

  const tagBtns = tags.map(t => {
    const active = activePerkTag === t.id;
    return `<button onclick="setPerkTagFilter('${t.id}')" style="padding:4px 9px; font-size:0.76rem; border-color:${active ? '#22ff55' : 'rgba(34,255,85,0.35)'}; color:${active ? '#071209' : '#b8ffca'}; background:${active ? '#22ff55' : 'rgba(0,0,0,0.35)'}; font-weight:${active ? 'bold' : 'normal'};">${t.label}</button>`;
  }).join('');

  const availCnt = pg.available_now_perks ?? pg.items.filter(p => p.current_rank <= 0 && p.eligible).length;
  const lockedCnt = pg.stat_locked_perks ?? pg.items.filter(p => p.current_rank <= 0 && !p.eligible).length;
  const maxedCnt = pg.items.filter(p => p.current_rank >= p.max_rank).length;
  const hideMaxedBtn = `<button onclick="toggleHideMaxedPerks()" style="padding:4px 9px; font-size:0.75rem; border-color:${hideMaxedPerks ? '#22ff55' : 'rgba(34,255,85,0.4)'}; color:${hideMaxedPerks ? '#071209' : '#b8ffca'}; background:${hideMaxedPerks ? '#22ff55' : 'rgba(0,0,0,0.35)'}; font-weight:${hideMaxedPerks ? 'bold' : 'normal'};">✅ Hide Maxed (${maxedCnt}): ${hideMaxedPerks ? 'ON' : 'OFF'}</button>`;
  const ownedBtns = [
    { id: 'ALL', label: `All (${pg.total_perks})`, col: '#00e5ff' },
    { id: 'UNLOCKED', label: `⭐ Unlocked (${pg.unlocked_perks})`, col: '#ffe066' },
    { id: 'AVAILABLE', label: `🟢 Available Now (${availCnt})`, col: '#22ff55' },
    { id: 'STAT_LOCKED', label: `🔒 Need Higher S.P.E.C.I.A.L. (${lockedCnt})`, col: '#ff7b7b' }
  ].map(o => {
    const active = activePerkOwned === o.id;
    return `<button onclick="setPerkOwnedFilter('${o.id}')" style="padding:4px 9px; font-size:0.75rem; border-color:${active ? o.col : 'rgba(255,255,255,0.28)'}; color:${active ? '#071209' : o.col}; background:${active ? o.col : 'rgba(0,0,0,0.35)'}; font-weight:${active ? 'bold' : 'normal'};">${o.label}</button>`;
  }).join('') + hideMaxedBtn;

  const specialSummaryHtml = hasSpecial ? `
    <div style="display:flex; flex-wrap:wrap; align-items:center; gap:6px; margin-top:8px; padding:7px 10px; background:rgba(0,0,0,0.36); border:1px solid rgba(255,224,102,0.3); border-radius:5px; font-size:0.78rem;">
      <span style="color:#ffe066; font-weight:bold;">🧬 Base S.P.E.C.I.A.L. (Live from Save):</span>
      ${['STR','PER','END','CHA','INT','AGI','LCK'].map(k => {
        const col = specialColors[k];
        return `<span style="padding:2px 7px; border-radius:4px; border:1px solid ${col}; color:${col}; background:rgba(0,0,0,0.45); font-weight:bold;">${k} ${spStats[k] ?? '?'}</span>`;
      }).join('')}
      <span style="color:#9effb5; font-size:0.74rem; margin-left:4px;">(Perk Chart uses Base stats + Bobbleheads, not temporary gear/chem buffs)</span>
    </div>
  ` : '';

  const headerHtml = `
    <div style="border:2px solid #ffe066; border-radius:8px; padding:14px; background:rgba(32, 26, 8, 0.88); margin-bottom:12px;">
      <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px;">
        <div style="font-size:1.1rem; font-weight:bold; color:#ffe066;">⭐ PERK GUIDE &amp; HIDDEN UNLOCKS</div>
        <div style="display:flex; gap:6px; flex-wrap:wrap;">
          <span class="badge" style="background:rgba(255,224,102,0.2); border:1px solid #ffe066; color:#fff5cc; font-size:0.84rem;">
            ${pg.unlocked_perks} / ${pg.total_perks} Active
          </span>
          <span class="badge" style="background:rgba(34,255,85,0.16); border:1px solid #22ff55; color:#b8ffca; font-size:0.84rem;">
            🟢 ${availCnt} Available Now
          </span>
          <span class="badge" style="background:rgba(255,107,107,0.16); border:1px solid #ff7b7b; color:#ffd6d6; font-size:0.84rem;">
            🔒 ${lockedCnt} Need Higher S.P.E.C.I.A.L.
          </span>
        </div>
      </div>
      <div style="font-size:0.82rem; color:#fff3c4; line-height:1.45; margin-top:8px;">
        Many Fallout 4 perks silently unlock <b>Chemistry Station recipes</b> (Refreshing Beverage, Antibiotics, Overdrive, Poisoned Caltrops), <b>Settlement workshop structures</b> (Industrial Water Purifier, Clinics, Heavy/Missile Turrets, Scavenging &amp; Stores), <b>Automatron robot parts</b>, and unlisted combat mechanics that never appear on the Perk Chart.<br>
        <span style="color:#a8ffbe;">⚡ Perk ranks &amp; S.P.E.C.I.A.L. eligibility are synced live from your latest <code>.fos</code> save file. Use the search bar above to search any recipe or mechanic (e.g. <i>"Refreshing Beverage"</i>, <i>"Jet Pack"</i>, <i>"Dogmeat"</i>, <i>"Turret"</i>).</span>
      </div>
      ${specialSummaryHtml}
      <div style="display:flex; flex-wrap:wrap; gap:5px; margin-top:10px;">${spBtns}</div>
      <div style="display:flex; flex-wrap:wrap; gap:5px; margin-top:6px;">${tagBtns}</div>
      <div style="display:flex; flex-wrap:wrap; gap:5px; margin-top:6px;">${ownedBtns}</div>
    </div>
  `;

  if (filtered.length === 0) {
    listEl.innerHTML = headerHtml + '<div style="padding:12px; color:#fff5cc;">No perks matched your current filter/search.</div>';
    return;
  }

  const cardsHtml = filtered.map(p => {
    const spCol = specialColors[p.special] || '#ffe066';
    const isMax = p.current_rank >= p.max_rank;
    const isUnlocked = p.current_rank > 0;
    const isEligible = p.eligible !== false;
    const missing = p.missing_points || 0;
    const playerStat = p.player_stat;

    const borderCol = isMax
      ? '#22ff55'
      : (isUnlocked
        ? '#ffe066'
        : (isEligible ? '#00e5ff' : 'rgba(255,107,107,0.42)'));
    const bgCol = isUnlocked
      ? 'rgba(20, 26, 12, 0.86)'
      : (isEligible ? 'rgba(10, 24, 22, 0.82)' : 'rgba(22, 12, 14, 0.72)');
    const cardOpacity = (!isUnlocked && !isEligible) ? '0.82' : '1.0';
    const stars = '★'.repeat(p.current_rank) + '☆'.repeat(Math.max(0, p.max_rank - p.current_rank));

    const rankBadge = isMax
      ? `<span class="badge" style="background:rgba(34,255,85,0.22); border:1px solid #22ff55; color:#a8ffbe; font-size:0.8rem;">✅ MAXED (${stars} ${p.current_rank}/${p.max_rank})</span>`
      : (isUnlocked
        ? `<span class="badge" style="background:rgba(255,224,102,0.2); border:1px solid #ffe066; color:#fff5cc; font-size:0.8rem;">⭐ RANK ${p.current_rank}/${p.max_rank} (${stars})</span>`
        : (isEligible
          ? `<span class="badge" style="background:rgba(34,255,85,0.18); border:1px solid #22ff55; color:#a8ffbe; font-size:0.78rem;">🟢 AVAILABLE NOW (${stars})</span>`
          : `<span class="badge" style="background:rgba(255,85,85,0.2); border:1px solid #ff7b7b; color:#ffd6d6; font-size:0.78rem;">🔒 NEED +${missing} ${p.special} (Have ${playerStat} / Need ${p.req})</span>`));

    const reqPillStyle = (!isUnlocked && !isEligible)
      ? `background:rgba(255,85,85,0.22); border:1px solid #ff7b7b; color:#ffb8b8;`
      : `background:rgba(0,0,0,0.45); border:1px solid ${spCol}; color:${spCol};`;
    const reqPillText = (playerStat != null)
      ? `${p.special} ${p.req} (You: ${playerStat})`
      : `${p.special} ${p.req}`;

    const tagBadges = (p.tags || []).map(t =>
      `<span class="badge" style="background:rgba(0,229,255,0.12); border:1px solid rgba(0,229,255,0.4); color:#c7f7ff; font-size:0.72rem;">${tagLabels[t] || t}</span>`
    ).join(' ');

    const hiddenItems = (p.hidden_unlocks || []).map(u =>
      `<li style="margin-bottom:4px;">${u}</li>`
    ).join('');

    return `
      <div style="border:1px solid ${borderCol}; border-radius:7px; padding:12px; background:${bgCol}; opacity:${cardOpacity}; margin-bottom:8px;">
        <div class="loc-header" style="align-items:flex-start; gap:8px;">
          <div>
            <div style="font-size:1.02rem; font-weight:bold; color:#ffffff; display:flex; align-items:center; flex-wrap:wrap; gap:7px;">
              <span class="badge" style="${reqPillStyle} font-size:0.76rem;">${reqPillText}</span>
              <span>${p.name}</span>
              ${tagBadges}
            </div>
          </div>
          <div>${rankBadge}</div>
        </div>

        <div style="margin:8px 0 6px 0; padding:7px 10px; background:rgba(0,0,0,0.3); border-left:3px solid rgba(255,255,255,0.35); border-radius:3px; font-size:0.82rem; color:#c8e6cf;">
          <b style="color:#ffffff;">Official Chart Description:</b> ${p.official}
        </div>

        <div style="margin-top:7px; padding:9px 11px; background:rgba(255,224,102,0.08); border:1px solid rgba(255,224,102,0.38); border-left:3px solid #ffe066; border-radius:4px;">
          <div style="font-size:0.82rem; font-weight:bold; color:#ffe066; margin-bottom:5px;">🔍 Hidden Unlocks &amp; Unlisted Benefits</div>
          <ul style="margin:0; padding-left:18px; font-size:0.83rem; line-height:1.45; color:#f4ffe8;">
            ${hiddenItems}
          </ul>
        </div>
      </div>
    `;
  }).join('');

  listEl.innerHTML = headerHtml + cardsHtml;
}

let activeMagazineSeries = 'ALL';

function getMagazineSeriesName(title) {
  if (!title) return 'Other';
  let s = title.replace(/\s+#\d+.*$/, '').replace(/\s+\(.*\)$/, '').trim();
  if (s.startsWith('Astoundingly Awesome Tales')) return 'Astoundingly Awesome Tales';
  if (s.startsWith('Grognak the Barbarian')) return 'Grognak the Barbarian';
  if (s.startsWith('Guns and Bullets')) return 'Guns and Bullets';
  if (s.startsWith('Massachusetts Surgical Journal')) return 'Massachusetts Surgical Journal';
  if (s.startsWith('Tales of a Junktown Jerky Vendor')) return 'Tales of a Junktown Jerky Vendor';
  if (s.startsWith('U.S. Covert Operations Manual')) return 'U.S. Covert Operations Manual';
  if (s.startsWith('Wasteland Survival Guide')) return 'Wasteland Survival Guide';
  if (s.startsWith('Tesla Science Magazine')) return 'Tesla Science Magazine';
  if (s.startsWith('Tumblers Today')) return 'Tumblers Today';
  if (s.startsWith('Live & Love')) return 'Live & Love';
  if (s.startsWith('Picket Fences')) return 'Picket Fences';
  if (s.startsWith('Unstoppables')) return 'Unstoppables';
  if (s.startsWith('Hot Rodder')) return 'Hot Rodder';
  if (s.startsWith('La Coiffe')) return 'La Coiffe';
  if (s.startsWith('Total Hack')) return 'Total Hack';
  if (s.startsWith('RobCo Fun')) return 'RobCo Fun (Games)';
  if (s.startsWith('SCAV!')) return 'SCAV! (Nuka-World)';
  if (s.startsWith("Islander's Almanac")) return "Islander's Almanac (Far Harbor)";
  if (s.startsWith('Vim!')) return 'Vim! Recipes & Paint (Far Harbor)';
  return s;
}

function collectFlatItemsByTypes(types) {
  const out = [];
  if (!appData || !appData.locations) return out;
  appData.locations.forEach(loc => {
    (loc.items || []).forEach(it => {
      if (types.includes(it.type)) {
        out.push({
          ...it,
          loc_id: loc.id,
          loc_name: loc.name,
          region: loc.region,
          dist_m: loc.dist_m,
          direction: loc.direction,
          coords: loc.coords
        });
      }
    });
  });
  return out;
}

function renderCollectibleCards(items, accentColor, emptyMsg) {
  if (items.length === 0) {
    return `<div style="padding:12px; color:#c8ffd4;">${emptyMsg}</div>`;
  }
  return items.map(it => {
    const isCol = !!it.collected;
    const borderCol = isCol ? '#22ff55' : accentColor;
    const bgCol = isCol ? 'rgba(14, 34, 18, 0.65)' : 'rgba(10, 18, 14, 0.78)';
    const statusBadge = isCol
      ? `<span class="badge" style="background:rgba(34,255,85,0.2); border:1px solid #22ff55; color:#a8ffbe;">✅ COLLECTED</span>`
      : `<span class="badge" style="background:rgba(255,184,43,0.16); border:1px solid #ffb82b; color:#ffe08a;">⏳ UNCOLLECTED</span>`;
    const distBadge = (it.dist_m !== null && it.dist_m !== undefined)
      ? `<span class="dist-pill">🧭 ${it.dist_m} m ${it.direction || ''}</span>`
      : '';
    const mapBtn = (it.coords && it.coords.x !== null && it.coords.x !== undefined)
      ? `<button style="padding:4px 9px; font-size:0.74rem; border-color:${accentColor}; color:#ffffff;" onclick="centerOnCoords(${it.coords.x}, ${it.coords.y}, 3.4); selectedMapLocId='${it.loc_id}'; renderActiveDungeon();">🗺️ Show on Map</button>`
      : '';
    const toggleBtn = `<button style="padding:4px 9px; font-size:0.74rem;" onclick="toggleItem('${it.id}')">${isCol ? '✓ Collected (Undo)' : 'Mark Collected'}</button>`;

    return `
      <div id="magCard_${it.id}" style="border:1px solid ${borderCol}; border-radius:7px; padding:11px; background:${bgCol}; margin-bottom:8px; ${isCol ? 'opacity:0.72;' : ''}">
        <div class="loc-header" style="align-items:flex-start;">
          <div>
            <div style="font-size:0.98rem; font-weight:bold; color:#ffffff;">${it.title}</div>
            <div style="font-size:0.78rem; color:#9effb5; margin-top:2px;">📍 ${it.loc_name} <span style="opacity:0.75;">(${it.region})</span></div>
          </div>
          <div style="display:flex; gap:6px; align-items:center; flex-wrap:wrap;">
            ${distBadge}
            ${statusBadge}
            ${mapBtn}
            ${toggleBtn}
          </div>
        </div>
        ${it.effect ? `<div style="margin:7px 0 5px 0; padding:6px 10px; background:rgba(0,0,0,0.32); border-left:3px solid ${borderCol}; border-radius:3px; font-size:0.84rem; color:#eaffef;"><b>Effect:</b> ${it.effect}</div>` : ''}
        ${it.where ? `<div style="font-size:0.80rem; color:#c8ffd4; line-height:1.4; margin-top:4px;">🔎 <b>Where:</b> ${it.where}</div>` : ''}
      </div>
    `;
  }).join('');
}

function renderBobbleheadsSection() {
  const q = (document.getElementById('searchInput').value || '').trim().toLowerCase();
  const listEl = document.getElementById('locationsList');
  const all = collectFlatItemsByTypes(['bobblehead']);
  const collectedCount = all.filter(i => i.collected).length;
  const totalCount = all.length;
  const pct = totalCount ? Math.round((collectedCount / totalCount) * 100) : 0;

  const filtered = all
    .filter(it => {
      if (!q) return true;
      return (it.title + ' ' + (it.effect || '') + ' ' + (it.where || '') + ' ' + it.loc_name + ' ' + it.region).toLowerCase().includes(q);
    })
    .sort((a, b) => {
      if (!!a.collected !== !!b.collected) return a.collected ? 1 : -1;
      const da = (a.dist_m !== null && a.dist_m !== undefined) ? a.dist_m : 999999;
      const db = (b.dist_m !== null && b.dist_m !== undefined) ? b.dist_m : 999999;
      if (da !== db) return da - db;
      return a.title.localeCompare(b.title);
    });

  const headerHtml = `
    <div style="border:2px solid #ffd700; border-radius:8px; padding:14px; background:rgba(34, 28, 8, 0.85); margin-bottom:12px;">
      <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px;">
        <div style="font-size:1.1rem; font-weight:bold; color:#ffe66d;">🎯 VAULT-TEC BOBBLEHEADS</div>
        <span class="badge" style="background:rgba(255,215,0,0.2); border:1px solid #ffd700; color:#fff5b8; font-size:0.86rem;">
          ${collectedCount} / ${totalCount} Collected (${pct}%)
        </span>
      </div>
      <div style="background:#071209; border:1px solid rgba(255,215,0,0.5); border-radius:4px; height:12px; margin:10px 0; overflow:hidden;">
        <div style="background:linear-gradient(90deg, #ffb82b, #22ff55); height:100%; width:${pct}%; transition:width 0.3s;"></div>
      </div>
      <div style="font-size:0.82rem; color:#fff4cc; line-height:1.45;">
        Includes all <b>7 S.P.E.C.I.A.L.</b> Bobbleheads (+1 permanent stat, even past 10 if picked up at 10!) and <b>13 Skill</b> Bobbleheads. Synced live from your <code>.fos</code> save file.
      </div>
    </div>
  `;

  listEl.innerHTML = headerHtml + renderCollectibleCards(filtered, '#ffd700', 'No Bobbleheads matched your search.');
}

function renderMagazinesSection() {
  const q = (document.getElementById('searchInput').value || '').trim().toLowerCase();
  const listEl = document.getElementById('locationsList');
  const all = collectFlatItemsByTypes(['magazine']);
  const collectedCount = all.filter(i => i.collected).length;
  const totalCount = all.length;
  const pct = totalCount ? Math.round((collectedCount / totalCount) * 100) : 0;

  // Build series breakdown
  const seriesStats = {};
  all.forEach(it => {
    const s = getMagazineSeriesName(it.title);
    if (!seriesStats[s]) seriesStats[s] = { total: 0, collected: 0 };
    seriesStats[s].total++;
    if (it.collected) seriesStats[s].collected++;
  });
  const seriesNames = Object.keys(seriesStats).sort();
  if (activeMagazineSeries !== 'ALL' && !seriesStats[activeMagazineSeries]) {
    activeMagazineSeries = 'ALL';
  }

  const seriesPillsHtml = `
    <div style="display:flex; flex-wrap:wrap; gap:6px; margin-top:10px;">
      <button style="padding:4px 9px; font-size:0.74rem; border-color:${activeMagazineSeries === 'ALL' ? '#22ff55' : '#00e5ff'}; background:${activeMagazineSeries === 'ALL' ? 'rgba(34,255,85,0.22)' : 'rgba(0,229,255,0.1)'}; color:#ffffff;" onclick="activeMagazineSeries='ALL'; renderMagazinesSection();">
        All Series (${collectedCount}/${totalCount})
      </button>
      ${seriesNames.map(s => {
        const st = seriesStats[s];
        const done = st.collected === st.total;
        const active = activeMagazineSeries === s;
        return `<button style="padding:4px 9px; font-size:0.74rem; border-color:${active ? '#22ff55' : (done ? '#69ff94' : 'rgba(0,229,255,0.55)')}; background:${active ? 'rgba(34,255,85,0.22)' : (done ? 'rgba(34,255,85,0.1)' : 'rgba(0,229,255,0.08)')}; color:${done ? '#a8ffbe' : '#d8faff'};" onclick="activeMagazineSeries='${s.replace(/'/g, "\\'")}'; renderMagazinesSection();">${done ? '✅ ' : ''}${s} (${st.collected}/${st.total})</button>`;
      }).join('')}
    </div>
  `;

  const filtered = all
    .filter(it => {
      if (activeMagazineSeries !== 'ALL' && getMagazineSeriesName(it.title) !== activeMagazineSeries) return false;
      if (!q) return true;
      return (it.title + ' ' + (it.effect || '') + ' ' + (it.where || '') + ' ' + it.loc_name + ' ' + it.region).toLowerCase().includes(q);
    })
    .sort((a, b) => {
      if (!!a.collected !== !!b.collected) return a.collected ? 1 : -1;
      const da = (a.dist_m !== null && a.dist_m !== undefined) ? a.dist_m : 999999;
      const db = (b.dist_m !== null && b.dist_m !== undefined) ? b.dist_m : 999999;
      if (da !== db) return da - db;
      return a.title.localeCompare(b.title);
    });

  const headerHtml = `
    <div style="border:2px solid #00e5ff; border-radius:8px; padding:14px; background:rgba(6, 28, 34, 0.86); margin-bottom:12px;">
      <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px;">
        <div style="font-size:1.1rem; font-weight:bold; color:#80f3ff;">📚 SKILL MAGAZINES &amp; PERK ISSUES</div>
        <span class="badge" style="background:rgba(0,229,255,0.2); border:1px solid #00e5ff; color:#d4fbff; font-size:0.86rem;">
          ${collectedCount} / ${totalCount} Collected (${pct}%)
        </span>
      </div>
      <div style="background:#071209; border:1px solid rgba(0,229,255,0.5); border-radius:4px; height:12px; margin:10px 0; overflow:hidden;">
        <div style="background:linear-gradient(90deg, #00e5ff, #22ff55); height:100%; width:${pct}%; transition:width 0.3s;"></div>
      </div>
      <div style="font-size:0.82rem; color:#d8faff; line-height:1.45;">
        Filter by magazine series below! Every issue grants a permanent perk or settlement/paint unlock (including <b>RobCo Fun</b> holotape mini-games).
      </div>
      ${seriesPillsHtml}
    </div>
  `;

  listEl.innerHTML = headerHtml + renderCollectibleCards(filtered, '#00e5ff', 'No Skill Magazines matched your filter.');
}

function renderUniquesSection() {
  const q = (document.getElementById('searchInput').value || '').trim().toLowerCase();
  const listEl = document.getElementById('locationsList');
  const all = collectFlatItemsByTypes(['unique', 'special']);
  const collectedCount = all.filter(i => i.collected).length;
  const totalCount = all.length;
  const pct = totalCount ? Math.round((collectedCount / totalCount) * 100) : 0;

  const filtered = all
    .filter(it => {
      if (!q) return true;
      return (it.title + ' ' + (it.effect || '') + ' ' + (it.where || '') + ' ' + it.loc_name + ' ' + it.region).toLowerCase().includes(q);
    })
    .sort((a, b) => {
      if (!!a.collected !== !!b.collected) return a.collected ? 1 : -1;
      const da = (a.dist_m !== null && a.dist_m !== undefined) ? a.dist_m : 999999;
      const db = (b.dist_m !== null && b.dist_m !== undefined) ? b.dist_m : 999999;
      if (da !== db) return da - db;
      return a.title.localeCompare(b.title);
    });

  const headerHtml = `
    <div style="border:2px solid #c466ff; border-radius:8px; padding:14px; background:rgba(24, 12, 34, 0.86); margin-bottom:12px;">
      <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px;">
        <div style="font-size:1.1rem; font-weight:bold; color:#e5b8ff;">⚔️ UNIQUE WEAPONS, GEAR &amp; SPECIAL ITEMS</div>
        <span class="badge" style="background:rgba(196,102,255,0.2); border:1px solid #c466ff; color:#f0d6ff; font-size:0.86rem;">
          ${collectedCount} / ${totalCount} Collected (${pct}%)
        </span>
      </div>
      <div style="background:#071209; border:1px solid rgba(196,102,255,0.5); border-radius:4px; height:12px; margin:10px 0; overflow:hidden;">
        <div style="background:linear-gradient(90deg, #c466ff, #22ff55); height:100%; width:${pct}%; transition:width 0.3s;"></div>
      </div>
      <div style="font-size:0.82rem; color:#f0d6ff; line-height:1.45;">
        Iconic unique weapons, armor, and special collectibles (such as <b>You're SPECIAL!</b>, <b>Cryolator</b>, <b>Deliverer</b>, <b>Kremvh's Tooth</b>, and <b>Grognak's Axe</b>).
      </div>
    </div>
  `;

  listEl.innerHTML = headerHtml + renderCollectibleCards(filtered, '#c466ff', 'No unique items matched your search.');
}

const NUKA_STAR_CORES = [
  { id: 'star_core_01', zone: 'Galactic Zone & Starport Nuka', name: 'Star Control Mainframe', where: 'Inside the central Star Control chamber (plugged into / next to the mainframe console).' },
  { id: 'star_core_02', zone: 'Galactic Zone & Starport Nuka', name: 'Starport Nuka (Ground Floor)', where: 'On a desk near a dead body on the ground floor of Starport Nuka.' },
  { id: 'star_core_03', zone: 'Galactic Zone & Starport Nuka', name: 'Starport Nuka (Upper Level)', where: 'Locked inside a glass display case on the 2nd floor of Starport Nuka (hack nearby terminal).' },
  { id: 'star_core_04', zone: 'Galactic Zone & Starport Nuka', name: 'Behind Star Control', where: 'In the dumpster / maintenance area directly behind the Star Control building.' },
  { id: 'star_core_05', zone: 'Galactic Zone & Starport Nuka', name: 'Star Walk (Outer Area)', where: 'Inside a small metal cage enclosure at the start/bottom of the outdoor Star Walk path.' },
  { id: 'star_core_06', zone: 'Galactic Zone & Starport Nuka', name: 'Arcjet G-Force (Outer Area)', where: 'Sitting near the Arcjet G-Force ride control booth/panel.' },
  { id: 'star_core_07', zone: 'Galactic Zone & Starport Nuka', name: 'Splashdown (Outer Area)', where: 'Inside the Splashdown ride ticket / control booth.' },

  { id: 'star_core_08', zone: 'RobCo Battlezone', name: 'Main Stage (Left)', where: 'On the main arena staging area floor near the left-side terminals.' },
  { id: 'star_core_09', zone: 'RobCo Battlezone', name: 'Main Stage (Right)', where: 'On the right side of the main arena staging area.' },
  { id: 'star_core_10', zone: 'RobCo Battlezone', name: 'Control Room', where: 'In the elevated control room overlooking the arena behind the stands.' },
  { id: 'star_core_11', zone: 'RobCo Battlezone', name: 'Control Room Back Office', where: 'In the back office section behind the Battlezone control room.' },
  { id: 'star_core_12', zone: 'RobCo Battlezone', name: 'Robot Maintenance', where: 'In the backstage robot maintenance and repair tunnels.' },
  { id: 'star_core_13', zone: 'RobCo Battlezone', name: 'Gift Shop', where: 'Sitting on a shelf inside the RobCo Battlezone gift shop.' },

  { id: 'star_core_14', zone: 'Nuka-Galaxy', name: 'Boarding Area', where: 'In the main queue / boarding room before entering the Nuka-Galaxy roller coaster.' },
  { id: 'star_core_15', zone: 'Nuka-Galaxy', name: 'Employee Area (Lower)', where: 'In the employee-only sector past the initial loading zone.' },
  { id: 'star_core_16', zone: 'Nuka-Galaxy', name: 'Employee Area (Upper)', where: 'Further inside the upper employee locker / break rooms.' },
  { id: 'star_core_17', zone: 'Nuka-Galaxy', name: 'Asteroid Corridor', where: 'Along the space-themed corridor section featuring floating asteroids.' },
  { id: 'star_core_18', zone: 'Nuka-Galaxy', name: 'Battle Scene', where: 'Out in the open near the large robot battle diorama room.' },
  { id: 'star_core_19', zone: 'Nuka-Galaxy', name: 'Terminal Turn-off', where: 'Tucked into a corner near a sharp right-turn computer terminal.' },
  { id: 'star_core_20', zone: 'Nuka-Galaxy', name: "Ride's End Controls", where: "Right next to the Nuka-Galaxy ride's exit maintenance controls." },

  { id: 'star_core_21', zone: 'Vault-Tec: Among the Stars', name: 'Planetscape Room', where: 'In the initial walkthrough diorama room with the model planets.' },
  { id: 'star_core_22', zone: 'Vault-Tec: Among the Stars', name: 'Living Space Office', where: 'In the mock-up Vault living quarters office space.' },
  { id: 'star_core_23', zone: 'Vault-Tec: Among the Stars', name: 'Observation Room A', where: 'Inside the first main viewing / observation room.' },
  { id: 'star_core_24', zone: 'Vault-Tec: Among the Stars', name: 'Observation Room B', where: 'In the second adjacent observation area.' },
  { id: 'star_core_25', zone: 'Vault-Tec: Among the Stars', name: 'Observation Room C', where: 'In the third connected observation section.' },
  { id: 'star_core_26', zone: 'Vault-Tec: Among the Stars', name: 'Reactor Room', where: 'Down in the simulated Vault reactor maintenance chamber.' },

  { id: 'star_core_27', zone: 'Starlight Interstellar Theater', name: 'Snack Bar', where: "On the counter / shelf of the theater's snack bar area." },
  { id: 'star_core_28', zone: 'Starlight Interstellar Theater', name: 'Restrooms', where: 'Inside the customer restroom facilities.' },
  { id: 'star_core_29', zone: 'Starlight Interstellar Theater', name: 'Kitchen Pantry', where: 'In the food storage pantry behind the concession stands.' },
  { id: 'star_core_30', zone: 'Starlight Interstellar Theater', name: 'Projector Booth', where: 'Up in the main theater projection and control booth.' },

  { id: 'star_core_31', zone: 'Outside Galactic Zone', name: 'Nuka-Town U.S.A. Market', where: 'Inside the covered Nuka-Town Market on a shelf near the back vendors.' },
  { id: 'star_core_32', zone: 'Outside Galactic Zone', name: 'Nuka-Cade', where: 'In the back utility / storage room of the Nuka-Cade arcade.' },
  { id: 'star_core_33', zone: 'Outside Galactic Zone', name: 'Nuka-World Junkyard', where: 'Inside the main metal warehouse building in the Junkyard west of the park (Note: this core respawns over time!).' },
  { id: 'star_core_34', zone: 'Outside Galactic Zone', name: 'Dry Rock Gulch', where: 'Near the collapsed wooden roller coaster tracks / staging area.' },
  { id: 'star_core_35', zone: 'Outside Galactic Zone', name: 'World of Refreshment (Bottling Plant)', where: 'Inside the Nuka-Cola Bottling Plant near the Quantum mixing vats / machinery.' }
];

const NUKA_HIDDEN_CAPPYS = [
  { id: 'cappy_01', zone: 'Nuka-Town U.S.A.', letter: 'G', name: 'Fizztop Mountain Base', where: 'Near the base of Fizztop Mountain facing the central Nuka-Town fountain (alley/wall behind Nuka-Cade).' },
  { id: 'cappy_02', zone: 'Galactic Zone', letter: 'S', name: 'Under Starport Nuka', where: 'Under/below Starport Nuka near the Employees Only sign in the lower plaza.' },
  { id: 'cappy_03', zone: 'Galactic Zone', letter: 'R', name: 'Near Spacewalk / Star Control', where: 'Behind Star Control / near the Spacewalk (Vault-Tec: Among the Stars) entrance, on the exterior maintenance wall.' },
  { id: 'cappy_04', zone: 'Dry Rock Gulch', letter: 'H', name: "Mad Mulligan's Mine (Interior)", where: "Inside Mad Mulligan's Minecart Coaster, on the corrugated metal wall near the wooden crate/bridge." },
  { id: 'cappy_05', zone: 'Dry Rock Gulch', letter: 'E', name: 'Dry Rock Graveyard', where: "In the small graveyard across from the Giddyup Kid animatronic, check the back of a gravestone near the south/back wall." },
  { id: 'cappy_06', zone: 'Safari Adventure', letter: 'N', name: 'Primate House (Animal Statue)', where: 'Outside the Primate House in Safari Adventure, check near the animal statue by the building.' },
  { id: 'cappy_07', zone: 'Safari Adventure', letter: 'E', name: 'Safari Hedge Maze', where: 'Inside the Safari Adventure hedge maze near the treehouse, on one of the stone walls.' },
  { id: 'cappy_08', zone: 'World of Refreshment', letter: 'R', name: 'Bottling Plant Boat Ride', where: 'Inside the Nuka-Cola Bottling Plant boat ride river, in the Old West / Nuka-Wild section.' },
  { id: 'cappy_09', zone: 'Kiddie Kingdom', letter: 'F', name: 'Funhouse (Interior)', where: 'Inside the Kiddie Kingdom Funhouse, check behind one of the doors off the rotating floor room.' },
  { id: 'cappy_10', zone: 'Kiddie Kingdom', letter: 'I', name: 'King Cola Castle (Upper)', where: "Head up the stairs at King Cola's Castle and check the upper walls / tower." }
];

let activeStarCoreZone = 'ALL';

function renderStarCoresSection() {
  const q = (document.getElementById('searchInput').value || '').trim().toLowerCase();
  const listEl = document.getElementById('locationsList');
  const colSet = new Set((appData && appData.collected_ids) || []);

  const zoneStats = {};
  let collectedCount = 0;
  NUKA_STAR_CORES.forEach(sc => {
    const done = colSet.has(sc.id);
    if (done) collectedCount++;
    if (!zoneStats[sc.zone]) zoneStats[sc.zone] = { total: 0, collected: 0 };
    zoneStats[sc.zone].total++;
    if (done) zoneStats[sc.zone].collected++;
  });
  const totalCount = NUKA_STAR_CORES.length;
  const pct = Math.round((collectedCount / totalCount) * 100);
  const zones = Object.keys(zoneStats);

  const zonePills = `
    <div style="display:flex; flex-wrap:wrap; gap:6px; margin-top:10px;">
      <button style="padding:4px 9px; font-size:0.74rem; border-color:${activeStarCoreZone === 'ALL' ? '#22ff55' : '#66d9ff'}; background:${activeStarCoreZone === 'ALL' ? 'rgba(34,255,85,0.22)' : 'rgba(102,217,255,0.1)'}; color:#ffffff;" onclick="activeStarCoreZone='ALL'; renderStarCoresSection();">
        All Zones (${collectedCount}/${totalCount})
      </button>
      ${zones.map(z => {
        const st = zoneStats[z];
        const done = st.collected === st.total;
        const active = activeStarCoreZone === z;
        return `<button style="padding:4px 9px; font-size:0.74rem; border-color:${active ? '#22ff55' : (done ? '#69ff94' : 'rgba(102,217,255,0.55)')}; background:${active ? 'rgba(34,255,85,0.22)' : 'rgba(102,217,255,0.08)'}; color:${done ? '#a8ffbe' : '#ccf2ff'};" onclick="activeStarCoreZone='${z.replace(/'/g, "\\'")}'; renderStarCoresSection();">${done ? '✅ ' : ''}${z} (${st.collected}/${st.total})</button>`;
      }).join('')}
    </div>
  `;

  const filtered = NUKA_STAR_CORES
    .filter(sc => {
      if (activeStarCoreZone !== 'ALL' && sc.zone !== activeStarCoreZone) return false;
      if (!q) return true;
      return (sc.name + ' ' + sc.zone + ' ' + sc.where).toLowerCase().includes(q);
    })
    .sort((a, b) => Number(colSet.has(a.id)) - Number(colSet.has(b.id)));

  const headerHtml = `
    <div style="border:2px solid #66d9ff; border-radius:8px; padding:14px; background:rgba(8, 24, 36, 0.86); margin-bottom:12px;">
      <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px;">
        <div style="font-size:1.1rem; font-weight:bold; color:#9ee8ff;">⭐ NUKA-WORLD STAR CORES (GALACTIC ZONE)</div>
        <span class="badge" style="background:rgba(102,217,255,0.2); border:1px solid #66d9ff; color:#e0f7ff; font-size:0.86rem;">
          ${collectedCount} / ${totalCount} Installed (${pct}%)
        </span>
      </div>
      <div style="background:#071209; border:1px solid rgba(102,217,255,0.5); border-radius:4px; height:12px; margin:10px 0; overflow:hidden;">
        <div style="background:linear-gradient(90deg, #66d9ff, #22ff55); height:100%; width:${pct}%; transition:width 0.3s;"></div>
      </div>
      <div style="font-size:0.82rem; color:#d8f5ff; line-height:1.45;">
        <b>Milestones:</b> <b>20 Cores</b> = Shut down Galactic Zone defense robots &bull; <b>35 Cores</b> = Unlock the <b>Quantum X-01 Power Armor</b> display case in Star Control!
        <span style="color:#ffe08a;">(Tip: The Nuka-World Junkyard Star Core respawns over time.)</span>
      </div>
      ${zonePills}
    </div>
  `;

  const cardsHtml = filtered.length === 0
    ? '<div style="padding:12px; color:#ccf2ff;">No Star Cores matched your search.</div>'
    : filtered.map(sc => {
        const done = colSet.has(sc.id);
        return `
          <div style="border:1px solid ${done ? '#22ff55' : '#66d9ff'}; border-radius:7px; padding:11px; background:${done ? 'rgba(14,34,18,0.65)' : 'rgba(8,18,26,0.78)'}; margin-bottom:8px; ${done ? 'opacity:0.72;' : ''}">
            <div class="loc-header" style="align-items:flex-start;">
              <div>
                <div style="font-size:0.96rem; font-weight:bold; color:#ffffff;">⭐ ${sc.name}</div>
                <div style="font-size:0.78rem; color:#9ee8ff; margin-top:2px;">📍 Zone: ${sc.zone}</div>
              </div>
              <div style="display:flex; gap:6px; align-items:center; flex-wrap:wrap;">
                <span class="badge" style="background:${done ? 'rgba(34,255,85,0.2)' : 'rgba(255,184,43,0.16)'}; border:1px solid ${done ? '#22ff55' : '#ffb82b'}; color:${done ? '#a8ffbe' : '#ffe08a'};">${done ? '✅ COLLECTED' : '⏳ MISSING'}</span>
                <button style="padding:4px 9px; font-size:0.74rem;" onclick="toggleItem('${sc.id}')">${done ? '✓ Collected (Undo)' : 'Mark Collected'}</button>
              </div>
            </div>
            <div style="font-size:0.81rem; color:#d8f5ff; margin-top:6px; line-height:1.4;">🔎 <b>Where:</b> ${sc.where}</div>
          </div>
        `;
      }).join('');

  listEl.innerHTML = headerHtml + cardsHtml;
}

function renderHiddenCappysSection() {
  const q = (document.getElementById('searchInput').value || '').trim().toLowerCase();
  const listEl = document.getElementById('locationsList');
  const colSet = new Set((appData && appData.collected_ids) || []);

  const collectedCount = NUKA_HIDDEN_CAPPYS.filter(c => colSet.has(c.id)).length;
  const totalCount = NUKA_HIDDEN_CAPPYS.length;
  const pct = Math.round((collectedCount / totalCount) * 100);

  const filtered = NUKA_HIDDEN_CAPPYS
    .filter(c => {
      if (!q) return true;
      return (c.name + ' ' + c.zone + ' ' + c.letter + ' ' + c.where).toLowerCase().includes(q);
    })
    .sort((a, b) => Number(colSet.has(a.id)) - Number(colSet.has(b.id)));

  const headerHtml = `
    <div style="border:2px solid #ff6b6b; border-radius:8px; padding:14px; background:rgba(36, 12, 14, 0.86); margin-bottom:12px;">
      <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px;">
        <div style="font-size:1.1rem; font-weight:bold; color:#ffb3b3;">🤠 HIDDEN CAPPYS (CAPPY IN A HAYSTACK)</div>
        <span class="badge" style="background:rgba(255,107,107,0.2); border:1px solid #ff6b6b; color:#ffd6d6; font-size:0.86rem;">
          ${collectedCount} / ${totalCount} Found (${pct}%)
        </span>
      </div>
      <div style="background:#071209; border:1px solid rgba(255,107,107,0.5); border-radius:4px; height:12px; margin:10px 0; overflow:hidden;">
        <div style="background:linear-gradient(90deg, #ff6b6b, #22ff55); height:100%; width:${pct}%; transition:width 0.3s;"></div>
      </div>
      <div style="font-size:0.82rem; color:#ffe6e6; line-height:1.45;">
        <b>Important:</b> You <b>must wear the Cappy Glasses</b> (from Sierra Petrovita in Nuka-Town USA) and remove any Power Armor helmet to see and scan the clues!
        Completing all 10 reveals the vault password <b>B-R-A-D-B-E-R-T-O-N</b> beneath the Bottling Plant (rewards <b>Nuka-Nuke Launcher</b> + Nuka-Cola Jumpsuit).
      </div>
    </div>
  `;

  const cardsHtml = filtered.length === 0
    ? '<div style="padding:12px; color:#ffd6d6;">No Hidden Cappys matched your search.</div>'
    : filtered.map(c => {
        const done = colSet.has(c.id);
        return `
          <div id="cappyCard_${c.id}" style="border:1px solid ${done ? '#22ff55' : '#ff6b6b'}; border-radius:7px; padding:11px; background:${done ? 'rgba(14,34,18,0.65)' : 'rgba(28,12,14,0.78)'}; margin-bottom:8px; ${done ? 'opacity:0.72;' : ''}">
            <div class="loc-header" style="align-items:flex-start;">
              <div>
                <div style="font-size:0.96rem; font-weight:bold; color:#ffffff;">🤠 ${c.name} <span class="badge" style="background:rgba(255,184,43,0.18); border:1px solid #ffb82b; color:#ffe08a; font-size:0.72rem;">Clue: ${c.letter}</span></div>
                <div style="font-size:0.78rem; color:#ffb3b3; margin-top:2px;">📍 Zone: ${c.zone}</div>
              </div>
              <div style="display:flex; gap:6px; align-items:center; flex-wrap:wrap;">
                <span class="badge" style="background:${done ? 'rgba(34,255,85,0.2)' : 'rgba(255,184,43,0.16)'}; border:1px solid ${done ? '#22ff55' : '#ffb82b'}; color:${done ? '#a8ffbe' : '#ffe08a'};">${done ? '✅ FOUND' : '⏳ MISSING'}</span>
                <button style="padding:4px 9px; font-size:0.74rem;" onclick="toggleItem('${c.id}')">${done ? '✓ Found (Undo)' : 'Mark Found'}</button>
              </div>
            </div>
            <div style="font-size:0.81rem; color:#ffe6e6; margin-top:6px; line-height:1.4;">🔎 <b>Where:</b> ${c.where}</div>
          </div>
        `;
      }).join('');

  listEl.innerHTML = headerHtml + cardsHtml;
}

let overdueZoneFilter = 'ALL';
let overdueHideCleared = false;
let overdueShowMachines = true;
let overdueShowPrizePool = false;

function toggleOverdueGroupById(groupId, markCollected) {
  const grp = (appData?.overdue_books?.groups || []).find(g => g.id === groupId);
  if (!grp) return;
  const ids = (grp.books || []).map(b => b.id);
  if (ids.length > 0) toggleOverdueGroup(ids, markCollected);
}

function renderOverdueBooksSection() {
  const ob = appData && appData.overdue_books;
  const listEl = document.getElementById('locationsList');
  if (!ob) {
    listEl.innerHTML = '<div style="padding:12px; color:#ffe3c2;">Loading Overdue Books data...</div>';
    return;
  }

  const q = (document.getElementById('searchInput').value || '').trim().toLowerCase();
  const groups = ob.groups || [];
  const machines = ob.machines || [];
  const prizePool = ob.prize_pool || [];
  const totalCount = ob.total_count || 0;
  const collectedCount = ob.collected_count || 0;
  const pct = totalCount > 0 ? Math.round((collectedCount / totalCount) * 100) : 0;

  const heldBooks = ob.held_books || 0;
  const heldBookValue = heldBooks * (ob.tokens_per_book || 5);
  const heldTokens = ob.held_tokens;
  const termTokens = ob.terminal_token_count;
  const totalReturned = ob.total_returned;
  const availableTokens = Math.max(heldTokens ?? 0, termTokens ?? 0);
  const combinedPotential = availableTokens + heldBookValue;

  const zoneOrder = ['Commonwealth', 'Far Harbor', 'Nuka-World', 'Automatron', 'Vault-Tec Workshop'];
  const zoneStats = {};
  groups.forEach(g => {
    if (!zoneStats[g.zone]) zoneStats[g.zone] = { total: 0, collected: 0 };
    zoneStats[g.zone].total += (g.total_count || 0);
    zoneStats[g.zone].collected += (g.collected_count || 0);
  });
  const activeZones = zoneOrder.filter(z => zoneStats[z]);

  const zonePills = `
    <div style="display:flex; flex-wrap:wrap; gap:6px; margin-top:10px; align-items:center;">
      <button style="padding:4px 9px; font-size:0.74rem; border-color:${overdueZoneFilter === 'ALL' ? '#22ff55' : '#ffa94d'}; background:${overdueZoneFilter === 'ALL' ? 'rgba(34,255,85,0.22)' : 'rgba(255,169,77,0.12)'}; color:#ffffff;" onclick="overdueZoneFilter='ALL'; renderLocationsList(); if(typeof drawPipboyMap==='function') drawPipboyMap();">
        All Zones (${collectedCount}/${totalCount})
      </button>
      ${activeZones.map(z => {
        const st = zoneStats[z];
        const done = st.collected === st.total;
        const active = overdueZoneFilter === z;
        const label = z === 'Vault-Tec Workshop' ? 'Vault 88' : z;
        return `<button style="padding:4px 9px; font-size:0.74rem; border-color:${active ? '#22ff55' : (done ? '#69ff94' : 'rgba(255,169,77,0.55)')}; background:${active ? 'rgba(34,255,85,0.22)' : 'rgba(255,169,77,0.08)'}; color:${done ? '#a8ffbe' : '#ffe3c2'};" onclick="overdueZoneFilter='${z.replace(/'/g, "\\'")}'; renderLocationsList(); if(typeof drawPipboyMap==='function') drawPipboyMap();">${done ? '✅ ' : ''}${label} (${st.collected}/${st.total})</button>`;
      }).join('')}
      <button style="padding:4px 9px; font-size:0.74rem; margin-left:auto; border-color:${overdueHideCleared ? '#22ff55' : '#ffa94d'}; background:${overdueHideCleared ? 'rgba(34,255,85,0.2)' : 'rgba(255,169,77,0.08)'}; color:#ffe3c2;" onclick="overdueHideCleared=!overdueHideCleared; renderLocationsList();">
        ${overdueHideCleared ? '👁️ Showing Missing Only' : '👁️ Hide Cleared Locations'}
      </button>
    </div>
  `;

  const statusBadges = `
    <div style="display:flex; flex-wrap:wrap; gap:8px; margin-top:8px;">
      <span class="badge" style="background:rgba(255,169,77,0.18); border:1px solid #ffa94d; color:#ffe3c2; font-size:0.76rem;">
        📖 Books Carried: <b>${heldBooks}</b> (+${heldBookValue} Tokens)
      </span>
      <span class="badge" style="background:rgba(0,229,255,0.16); border:1px solid #00e5ff; color:#ccf5ff; font-size:0.76rem;">
        🎟️ Tokens Carried: <b>${heldTokens !== null && heldTokens !== undefined ? heldTokens : '—'}</b>
      </span>
      <span class="badge" style="background:rgba(255,215,0,0.16); border:1px solid #ffd700; color:#fff2b2; font-size:0.76rem;">
        🏧 Machine Balance: <b>${termTokens !== null && termTokens !== undefined ? termTokens : '—'}</b>
      </span>
      ${totalReturned !== null && totalReturned !== undefined ? `
        <span class="badge" style="background:rgba(34,255,85,0.15); border:1px solid #22ff55; color:#b8ffc9; font-size:0.76rem;">
          ✅ Books Returned: <b>${totalReturned}</b>
        </span>
      ` : ''}
    </div>
  `;

  const bplNote = combinedPotential >= 50
    ? `<div style="margin-top:8px; padding:7px 10px; border-radius:6px; border:1px solid #ffd700; background:rgba(255,215,0,0.12); color:#fff2b2; font-size:0.8rem;">
         ⭐ <b>Enough for Unique Magazine!</b> With your tokens (${availableTokens}) + carried books (${heldBooks} = ${heldBookValue}), you can afford the <b>Massachusetts Surgical Journal (+2% Limb Damage)</b> for <b>50 Tokens</b> at <b>Boston Public Library (SE Room)</b>!
       </div>`
    : '';

  const machinesCardsHtml = machines.map(m => {
    const hasUnique = (m.fixed_prizes || []).some(p => p.is_unique);
    const hasFixed = (m.fixed_prizes || []).length > 0;
    const borderCol = hasUnique ? '#ffd700' : (hasFixed ? '#00e5ff' : 'rgba(155,232,255,0.35)');
    const distBadge = (m.dist_m !== null && m.dist_m !== undefined)
      ? `<span class="dist-pill" style="font-size:0.72rem; padding:2px 6px;">🧭 ${m.dist_m} m ${m.direction || ''}</span>`
      : `<span class="badge" style="font-size:0.72rem;">🌐 ${m.zone}</span>`;
    const mapBtn = (m.x !== null && m.x !== undefined && m.y !== null && m.y !== undefined)
      ? `<button style="padding:3px 8px; font-size:0.72rem; border-color:#00e5ff; color:#a6f5ff;" onclick="centerOnCoords(${m.x}, ${m.y}, 4.2)">🗺️ Map</button>`
      : '';
    const fixedHtml = hasFixed
      ? `<div style="display:flex; flex-wrap:wrap; gap:5px; margin-top:6px;">
          ${m.fixed_prizes.map(p => `
            <span class="badge" style="font-size:0.71rem; border:1px solid ${p.is_unique ? '#ffd700' : '#00e5ff'}; background:${p.is_unique ? 'rgba(255,215,0,0.18)' : 'rgba(0,229,255,0.12)'}; color:${p.is_unique ? '#fff2b2' : '#ccf5ff'};">
              ${p.is_unique ? '⭐ UNIQUE: ' : '🎁 '}${p.name}${p.count > 1 ? ` x${p.count}` : ''} &bull; <b>${p.cost} Tokens</b>
            </span>
          `).join('')}
        </div>`
      : '';
    return `
      <div style="border:1px solid ${borderCol}; border-radius:6px; padding:9px 10px; background:${hasUnique ? 'rgba(42,32,10,0.68)' : 'rgba(8,24,28,0.68)'};">
        <div style="display:flex; justify-content:space-between; align-items:flex-start; gap:8px; flex-wrap:wrap;">
          <div style="font-weight:bold; font-size:0.86rem; color:${hasUnique ? '#ffd700' : '#ccf5ff'};">🏧 ${m.name}</div>
          <div style="display:flex; gap:6px; align-items:center;">${distBadge}${mapBtn}</div>
        </div>
        ${m.highlight ? `<div style="font-size:0.75rem; color:#ffe08a; margin-top:3px;">★ ${m.highlight}</div>` : ''}
        <div style="font-size:0.74rem; color:#b8e7f0; margin-top:3px; line-height:1.35;">${m.note}</div>
        ${fixedHtml}
      </div>
    `;
  }).join('');

  const prizePoolHtml = overdueShowPrizePool ? `
    <div style="margin-top:10px; padding:10px; border-radius:6px; border:1px solid rgba(255,169,77,0.45); background:rgba(16,12,8,0.85);">
      <div style="font-size:0.82rem; font-weight:bold; color:#ffe3c2; margin-bottom:6px;">
        🎁 Random Pre-War Prize Pool (${prizePool.length} Possible Items &bull; 5 Slots Rolled per Terminal &bull; Cost = Caps Value / 2)
      </div>
      <div style="display:grid; grid-template-columns:repeat(auto-fill, minmax(210px, 1fr)); gap:5px;">
        ${prizePool.map(p => `
          <div style="display:flex; justify-content:space-between; padding:4px 8px; border-radius:4px; border:1px solid rgba(255,169,77,0.22); background:rgba(34,24,14,0.55); font-size:0.74rem;">
            <span style="color:#ffe8cc;">${p.name}</span>
            <span style="color:#ffd700; font-weight:bold;">${p.tokens} Tokens <span style="color:#999; font-weight:normal;">(${p.caps_value}c)</span></span>
          </div>
        `).join('')}
      </div>
    </div>
  ` : '';

  const machinesPanel = `
    <div style="border:1px solid #00e5ff; border-radius:8px; padding:11px 13px; background:rgba(8,22,26,0.84); margin-bottom:12px;">
      <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px;">
        <div style="font-size:0.95rem; font-weight:bold; color:#9ef5ff;">
          🏧 BOOK RETURN TERMINALS &amp; TOKEN REWARDS (${machines.length} Locations)
        </div>
        <div style="display:flex; gap:6px; flex-wrap:wrap;">
          <button style="padding:4px 9px; font-size:0.74rem; border-color:#ffa94d; color:#ffe3c2;" onclick="overdueShowPrizePool=!overdueShowPrizePool; renderLocationsList();">
            ${overdueShowPrizePool ? '▾ Hide Prize Pool (26)' : '▸ Show Random Prize Pool (26)'}
          </button>
          <button style="padding:4px 9px; font-size:0.74rem; border-color:#00e5ff; color:#ccf5ff;" onclick="overdueShowMachines=!overdueShowMachines; renderLocationsList();">
            ${overdueShowMachines ? '▾ Collapse Terminals' : '▸ Expand Terminals'}
          </button>
        </div>
      </div>
      ${overdueShowMachines ? `<div style="display:grid; grid-template-columns:repeat(auto-fill, minmax(310px, 1fr)); gap:8px; margin-top:10px;">${machinesCardsHtml}</div>` : ''}
      ${prizePoolHtml}
    </div>
  `;

  const headerHtml = `
    <div style="border:2px solid #ffa94d; border-radius:8px; padding:14px; background:rgba(28, 18, 8, 0.88); margin-bottom:12px;">
      <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px;">
        <div style="font-size:1.1rem; font-weight:bold; color:#ffe3c2;">📖 OVERDUE BOOKS &amp; BOOK RETURN TERMINALS</div>
        <span class="badge" style="background:rgba(255,169,77,0.2); border:1px solid #ffa94d; color:#ffe3c2; font-size:0.86rem;">
          ${collectedCount} / ${totalCount} Collected (${pct}%)
        </span>
      </div>
      <div style="background:#071209; border:1px solid rgba(255,169,77,0.5); border-radius:4px; height:12px; margin:10px 0; overflow:hidden;">
        <div style="background:linear-gradient(90deg, #ffa94d, #22ff55); height:100%; width:${pct}%; transition:width 0.3s;"></div>
      </div>
      <div style="font-size:0.82rem; color:#ffedd6; line-height:1.45;">
        Return <b>Overdue Books</b> to any Book Return Terminal for <b>+${ob.xp_per_return || 5} XP</b> and <b>+${ob.tokens_per_book || 5} Book Return Tokens</b> each.
        <b>Best Reward:</b> Spend <b>50 Tokens</b> (10 books) at <b>Boston Public Library (SE Room)</b> for the unique <b>Massachusetts Surgical Journal</b> (+2% Limb Damage)!
      </div>
      ${statusBadges}
      ${bplNote}
      ${zonePills}
    </div>
    ${machinesPanel}
  `;

  const filteredGroups = groups.filter(grp => {
    if (overdueZoneFilter !== 'ALL' && grp.zone !== overdueZoneFilter) return false;
    if (overdueHideCleared && grp.remaining_count === 0) return false;
    if (!q) return true;
    const bookTxt = (grp.books || []).map(b => `${b.label} ${b.id}`).join(' ');
    return `${grp.name} ${grp.zone} ${grp.where} ${bookTxt}`.toLowerCase().includes(q);
  });

  const cardsHtml = filteredGroups.length === 0
    ? '<div style="padding:12px; color:#ffe3c2;">No Overdue Book locations matched your current filter or search.</div>'
    : filteredGroups.map(grp => {
        const cleared = grp.remaining_count === 0;
        const distBadge = (grp.dist_m !== null && grp.dist_m !== undefined)
          ? `<span class="dist-pill" style="font-size:0.74rem; padding:2px 6px;">🧭 ${grp.dist_m} m ${grp.direction || ''}</span>`
          : '';
        const mapBtn = (grp.x !== null && grp.x !== undefined && grp.y !== null && grp.y !== undefined)
          ? `<button style="padding:4px 9px; font-size:0.74rem; border-color:#ffa94d; color:#ffe3c2;" onclick="centerOnCoords(${grp.x}, ${grp.y}, 4.2)">🗺️ Show on Map</button>`
          : '';
        const bulkBtn = grp.total_count > 1
          ? (grp.remaining_count > 0
              ? `<button style="padding:4px 9px; font-size:0.74rem; border-color:#22ff55; color:#b8ffc9;" onclick="toggleOverdueGroupById('${grp.id}', true)">✓ Mark All Collected</button>`
              : `<button style="padding:4px 9px; font-size:0.74rem; border-color:#ffb82b; color:#ffe08a;" onclick="toggleOverdueGroupById('${grp.id}', false)">↺ Reset Group</button>`)
          : '';
        const booksHtml = (grp.books || []).map(b => `
          <div style="display:flex; justify-content:space-between; align-items:center; gap:8px; padding:6px 9px; margin-top:5px; border-radius:5px; border:1px solid ${b.collected ? 'rgba(34,255,85,0.4)' : 'rgba(255,169,77,0.35)'}; background:${b.collected ? 'rgba(14,34,18,0.5)' : 'rgba(36,24,12,0.55)'};">
            <div style="display:flex; align-items:center; gap:8px;">
              <input type="checkbox" ${b.collected ? 'checked' : ''} onchange="toggleCollectible('${b.id}')" style="cursor:pointer; width:16px; height:16px; accent-color:#ffa94d;">
              <span style="font-size:0.84rem; color:${b.collected ? '#a8ffbe' : '#ffffff'}; ${b.collected ? 'text-decoration:line-through; opacity:0.8;' : 'font-weight:bold;'}">📖 ${b.label}</span>
            </div>
            <span class="badge" style="font-size:0.7rem; background:${b.collected ? 'rgba(34,255,85,0.18)' : 'rgba(255,169,77,0.18)'}; border:1px solid ${b.collected ? '#22ff55' : '#ffa94d'}; color:${b.collected ? '#a8ffbe' : '#ffe3c2'};">
              ${b.collected ? '✅ COLLECTED' : '+5 Tokens'}
            </span>
          </div>
        `).join('');

        return `
          <div style="border:1px solid ${cleared ? '#22ff55' : '#ffa94d'}; border-radius:7px; padding:11px; background:${cleared ? 'rgba(14,34,18,0.62)' : 'rgba(26,18,10,0.8)'}; margin-bottom:9px; ${cleared ? 'opacity:0.75;' : ''}">
            <div class="loc-header" style="align-items:flex-start;">
              <div>
                <div style="font-size:0.97rem; font-weight:bold; color:#ffffff; display:flex; align-items:center; gap:6px; flex-wrap:wrap;">
                  <span>📖 ${grp.name}</span>
                  ${distBadge}
                  <span class="badge" style="font-size:0.71rem; border:1px solid rgba(255,169,77,0.45); color:#ffe3c2;">${grp.zone}</span>
                  ${grp.has_machine ? '<span class="badge" style="font-size:0.71rem; border:1px solid #00e5ff; background:rgba(0,229,255,0.16); color:#9ef5ff;">🏧 Machine Inside</span>' : ''}
                </div>
                <div style="font-size:0.79rem; color:#ffddb8; margin-top:4px; line-height:1.35;">🔎 ${grp.where}</div>
              </div>
              <div style="display:flex; gap:6px; align-items:center; flex-wrap:wrap;">
                <span class="badge" style="background:${cleared ? 'rgba(34,255,85,0.2)' : 'rgba(255,169,77,0.2)'}; border:1px solid ${cleared ? '#22ff55' : '#ffa94d'}; color:${cleared ? '#a8ffbe' : '#ffe3c2'};">
                  ${cleared ? `✅ ALL FOUND (${grp.total_count})` : `📖 ${grp.remaining_count}/${grp.total_count} LEFT`}
                </span>
                ${mapBtn}
                ${bulkBtn}
              </div>
            </div>
            ${booksHtml}
          </div>
        `;
      }).join('');

  listEl.innerHTML = headerHtml + cardsHtml;
}

let questCategoryFilter = 'ALL';
let questStatusFilter = 'ALL';
let questSortMode = 'SMART';
let questHubFilter = 'ALL';
let questSubgroupFilter = 'ALL';

const QUEST_HUB_FILTERS = [
  { id: 'ALL', label: '🌐 All Hubs / Pickups', match: null },
  { id: 'DIAMOND_CITY', label: '🏙️ Diamond City', match: ['diamond city', 'valentine detective', 'kellogg'] },
  { id: 'GOODNEIGHBOR', label: '🏮 Goodneighbor', match: ['goodneighbor'] },
  { id: 'BUNKER_HILL', label: '🏛️ Bunker Hill', match: ['bunker hill'] },
  { id: 'VAULT_81', label: '⚙️ Vault 81', match: ['vault 81'] },
  { id: 'CABOT_HOUSE', label: '🎩 Cabot House', match: ['cabot house', 'parsons'] },
  { id: 'SANCTUARY_CONCORD', label: '📍 Sanctuary & Concord', match: ['sanctuary', 'concord', 'museum of freedom'] },
  { id: 'NEXT_GEN', label: '☢️ Next-Gen / Enclave', match: ['next-gen update'] }
];

function matchesQuestHubAndSubgroup(qItem) {
  if (questHubFilter !== 'ALL') {
    const hub = QUEST_HUB_FILTERS.find(h => h.id === questHubFilter);
    if (hub && hub.match) {
      const hay = `${qItem.sub_group || ''} ${qItem.location || ''} ${qItem.giver || ''} ${qItem.prereqs || ''}`.toLowerCase();
      if (!hub.match.some(kw => hay.includes(kw))) return false;
    }
  }
  if (questSubgroupFilter !== 'ALL' && (qItem.sub_group || '') !== questSubgroupFilter) {
    return false;
  }
  return true;
}

function setQuestCategoryFilter(catId) {
  questCategoryFilter = catId;
  questSubgroupFilter = 'ALL';
  renderLocationsList();
  drawPipboyMap();
}

function setQuestHubFilter(hubId) {
  questHubFilter = hubId;
  renderLocationsList();
  drawPipboyMap();
}

function setQuestSubgroupFilter(subName) {
  questSubgroupFilter = subName || 'ALL';
  renderLocationsList();
  drawPipboyMap();
}

function setQuestStatusFilter(st) {
  questStatusFilter = st;
  renderLocationsList();
  drawPipboyMap();
}

function setQuestSortMode(mode) {
  questSortMode = mode;
  renderLocationsList();
}

function renderQuestsTrackerSection() {
  const listEl = document.getElementById('locationsList');
  if (!appData || !appData.quests_tracker) {
    listEl.innerHTML = '<div style="padding:12px;">Loading Quest Tracker...</div>';
    return;
  }
  const qt = appData.quests_tracker;
  const qSearch = (document.getElementById('searchInput').value || '').trim().toLowerCase();
  const categories = qt.categories || [];
  const items = qt.items || [];

  const totalCount = qt.total_count || items.length;
  const completedCount = qt.completed_count || 0;
  const activeCount = qt.active_count || 0;
  const failedCount = qt.failed_count || 0;
  const notStartedCount = Math.max(0, totalCount - completedCount - activeCount - failedCount);
  const pct = totalCount > 0 ? Math.round((completedCount / totalCount) * 100) : 0;
  const actPct = totalCount > 0 ? Math.round((activeCount / totalCount) * 100) : 0;

  const catLookup = {};
  categories.forEach(c => { catLookup[c.id] = c; });

  const statusPillsHtml = [
    { id: 'ALL', label: `🌐 All Statuses (${totalCount})`, color: '#5ce1e6' },
    { id: 'ACTIVE', label: `⚡ Active Quest (${activeCount})`, color: '#ffb82b' },
    { id: 'AVAILABLE', label: `⏳ Not Started (${notStartedCount})`, color: '#b8f2ff' },
    { id: 'COMPLETED', label: `✅ Completed / Cut Off (${completedCount + failedCount})`, color: '#22ff55' }
  ].map(st => {
    const isAct = (questStatusFilter === st.id);
    return `<button style="padding:5px 11px; font-size:0.78rem; border-color:${isAct ? st.color : 'rgba(92,225,230,0.35)'}; background:${isAct ? 'rgba(92,225,230,0.22)' : 'rgba(8,22,26,0.75)'}; color:${isAct ? '#ffffff' : st.color}; font-weight:${isAct ? 'bold' : 'normal'};" onclick="setQuestStatusFilter('${st.id}')">${st.label}</button>`;
  }).join('');

  const sortPillsHtml = [
    { id: 'SMART', label: '📊 Sort: Active First' },
    { id: 'STORY', label: '📖 Sort: Storyline Order' },
    { id: 'DISTANCE', label: '🧭 Sort: Nearest Distance' }
  ].map(sm => {
    const isSel = (questSortMode === sm.id);
    return `<button style="padding:4px 9px; font-size:0.74rem; border-color:${isSel ? '#ffd700' : 'rgba(255,215,0,0.35)'}; background:${isSel ? 'rgba(255,215,0,0.2)' : 'rgba(18,16,6,0.75)'}; color:${isSel ? '#ffffff' : '#ffe89e'}; font-weight:${isSel ? 'bold' : 'normal'};" onclick="setQuestSortMode('${sm.id}')">${sm.label}</button>`;
  }).join('');

  const catPillsHtml = categories.map(cat => {
    const isSel = (questCategoryFilter === cat.id);
    const actBadge = cat.active > 0 ? ` <span style="color:#ffb82b; font-weight:bold;">⚡${cat.active}</span>` : '';
    const catLabel = (cat.icon && cat.name) ? `${cat.icon} ${cat.name}` : (cat.label || cat.name || cat.id);
    return `<button style="padding:5px 10px; font-size:0.77rem; border-color:${isSel ? cat.color : 'rgba(255,255,255,0.24)'}; background:${isSel ? 'rgba(92,225,230,0.24)' : 'rgba(10,20,24,0.75)'}; color:${isSel ? '#ffffff' : cat.color}; font-weight:${isSel ? 'bold' : 'normal'};" onclick="setQuestCategoryFilter('${cat.id}')">${catLabel} (${cat.completed}/${cat.total})${actBadge}</button>`;
  }).join('');

  const headerHtml = `
    <div style="border:2px solid #5ce1e6; border-radius:8px; padding:14px; background:rgba(6, 20, 26, 0.9); margin-bottom:12px;">
      <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px;">
        <div>
          <div style="font-size:1.12rem; font-weight:bold; color:#d0f8ff;">📜 COMMONWEALTH &amp; DLC MASTER QUEST TRACKER</div>
          <div style="font-size:0.79rem; color:#9be7f2; margin-top:2px;">Live Save-File Detection • Quest Givers, Locations, Prerequisites, Rewards &amp; Faction Cutoffs</div>
        </div>
        <div style="display:flex; gap:6px; align-items:center; flex-wrap:wrap;">
          ${activeCount > 0 ? `<span class="badge" style="background:rgba(255,184,43,0.22); border:1px solid #ffb82b; color:#ffe8b3; font-size:0.84rem; font-weight:bold;">⚡ ${activeCount} Active Now</span>` : ''}
          <span class="badge" style="background:rgba(34,255,85,0.18); border:1px solid #22ff55; color:#b8ffc9; font-size:0.84rem;">
            ✅ ${completedCount} / ${totalCount} Completed (${pct}%)
          </span>
          <button style="padding:5px 10px; font-size:0.76rem; border-color:#e5b8ff; color:#f0d4ff; background:rgba(229,184,255,0.15); font-weight:bold;" onclick="toggleFactionGuide()">
            ⚔️ 3-Faction Peace &amp; Cutoff Guide
          </button>
        </div>
      </div>

      <div style="background:#051114; border:1px solid rgba(92,225,230,0.45); border-radius:4px; height:12px; margin:10px 0; overflow:hidden; display:flex;">
        <div style="background:linear-gradient(90deg, #19b850, #22ff55); height:100%; width:${pct}%; transition:width 0.3s;" title="Completed: ${completedCount}"></div>
        <div style="background:#ffb82b; height:100%; width:${actPct}%; transition:width 0.3s;" title="Active Quests: ${activeCount}"></div>
      </div>

      <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px; margin-top:8px;">
        <div style="display:flex; gap:6px; flex-wrap:wrap;">
          ${statusPillsHtml}
        </div>
        <div style="display:flex; gap:5px; flex-wrap:wrap;">
          ${sortPillsHtml}
        </div>
      </div>

      <div style="display:flex; gap:6px; flex-wrap:wrap; margin-top:10px; padding-top:9px; border-top:1px dashed rgba(92,225,230,0.28);">
        ${catPillsHtml}
      </div>
      <div style="display:flex; gap:6px; flex-wrap:wrap; align-items:center; justify-content:space-between; margin-top:8px; padding-top:8px; border-top:1px dashed rgba(92,225,230,0.2);">
        <div style="display:flex; gap:5px; flex-wrap:wrap; align-items:center;">
          <span style="font-size:0.74rem; color:#8ce0ec; margin-right:2px;">📍 Pickup Hub:</span>
          ${QUEST_HUB_FILTERS.map(h => {
            const isSel = (questHubFilter === h.id);
            return `<button style="padding:3px 8px; font-size:0.73rem; border-color:${isSel ? '#00e5ff' : 'rgba(92,225,230,0.28)'}; background:${isSel ? 'rgba(0,229,255,0.22)' : 'rgba(6,18,22,0.72)'}; color:${isSel ? '#ffffff' : '#9fe8f5'}; font-weight:${isSel ? 'bold' : 'normal'};" onclick="setQuestHubFilter('${h.id}')">${h.label}</button>`;
          }).join('')}
        </div>
        <div style="display:flex; gap:5px; align-items:center;">
          <span style="font-size:0.74rem; color:#8ce0ec;">📂 Sub-group:</span>
          <select onchange="setQuestSubgroupFilter(this.value)" style="background:#051418; color:#d0f8ff; border:1px solid rgba(92,225,230,0.4); border-radius:4px; padding:3px 7px; font-size:0.74rem; max-width:230px;">
            <option value="ALL">All Sub-groups</option>
            ${Array.from(new Set(items.filter(q => questCategoryFilter === 'ALL' || q.category === questCategoryFilter).map(q => q.sub_group).filter(Boolean))).sort().map(sg => `<option value="${sg.replace(/"/g, '&quot;')}" ${questSubgroupFilter === sg ? 'selected' : ''}>${sg}</option>`).join('')}
          </select>
        </div>
      </div>
    </div>
    ${(qt.missing_addons && qt.missing_addons.length > 0) ? `
      <details style="border:1px solid rgba(255,184,43,0.45); border-radius:8px; padding:10px 12px; background:rgba(36,24,4,0.82); margin-bottom:12px;">
        <summary style="cursor:pointer; font-size:0.84rem; font-weight:bold; color:#ffe08a;">
          ℹ️ ${qt.missing_addons.length} add-on / Next-Gen quest${qt.missing_addons.length === 1 ? '' : 's'} hidden (not detected in your active game/save) — click to see requirements
        </summary>
        <div style="margin-top:8px; font-size:0.79rem; color:#ffefc2; line-height:1.5;">
          ${qt.missing_addons.map(m => `<div>• <b>${m.name}</b> — ${m.requirement}</div>`).join('')}
        </div>
      </details>
    ` : ''}
  `;

  let liveMiscHtml = '';
  if (questCategoryFilter === 'ALL' || questCategoryFilter === 'misc') {
    const lm = qt.live_misc_quests || { misc: [], radiant: [] };
    const filterLive = (arr) => (arr || []).filter(x => {
      if (questStatusFilter === 'ACTIVE' && x.status !== 'active') return false;
      if (questStatusFilter === 'AVAILABLE') return false;
      if (questStatusFilter === 'COMPLETED' && x.status !== 'completed' && x.status !== 'failed') return false;
      if (qSearch && !`${x.text} ${x.objective || ''}`.toLowerCase().includes(qSearch)) return false;
      return true;
    });
    const radList = filterLive(lm.radiant);
    const miscList = filterLive(lm.misc);
    const activeRad = radList.filter(x => x.status === 'active');
    const activeMisc = miscList.filter(x => x.status === 'active');
    const doneMisc = miscList.filter(x => x.status !== 'active');
    const totalLive = radList.length + miscList.length;

    if (totalLive > 0) {
      const renderRow = (item, kindLabel) => {
        const isAct = item.status === 'active';
        const isFail = item.status === 'failed';
        const icon = isAct ? '⚡' : (isFail ? '❌' : '✅');
        const col = isAct ? '#ffe8b3' : (isFail ? '#ffb3b3' : '#9effb5');
        const objTxt = item.objective ? ` <span style="color:#a9d8df;">— ${item.objective}</span>` : '';
        return `<div style="padding:5px 8px; border-bottom:1px dashed rgba(184,233,148,0.18); font-size:0.82rem; color:${col};">
          <span>${icon} <b>${item.text}</b>${objTxt}</span>
          <span style="float:right; font-size:0.71rem; opacity:0.8;">${kindLabel}</span>
        </div>`;
      };
      liveMiscHtml = `
        <details ${(questCategoryFilter === 'misc' || activeMisc.length > 0 || activeRad.length > 0) ? 'open' : ''} style="border:1px solid #b8e994; border-radius:8px; padding:10px 12px; background:rgba(14, 28, 16, 0.86); margin-bottom:12px;">
          <summary style="cursor:pointer; font-size:0.88rem; font-weight:bold; color:#d8ffbe;">
            📌 LIVE PIP-BOY MISCELLANEOUS &amp; RADIANT QUESTS (${activeMisc.length + activeRad.length} active • ${doneMisc.length} completed)
          </summary>
          <div id="liveMiscScrollBox" style="margin-top:8px; max-height:320px; overflow-y:auto;">
            ${activeRad.map(x => renderRow(x, 'Radiant')).join('')}
            ${activeMisc.map(x => renderRow(x, 'Misc Objective')).join('')}
            ${doneMisc.map(x => renderRow(x, 'Done')).join('')}
            ${radList.filter(x => x.status !== 'active').map(x => renderRow(x, 'Radiant Done')).join('')}
          </div>
        </details>
      `;
    } else if (questCategoryFilter === 'misc') {
      liveMiscHtml = `
        <div style="border:1px dashed rgba(184,233,148,0.45); border-radius:8px; padding:10px 12px; background:rgba(12,24,14,0.65); margin-bottom:12px; font-size:0.81rem; color:#c8ebb2;">
          📌 <b>Live Miscellaneous &amp; Radiant Quests:</b> Connect the Pip-Boy Companion stream (in-game Pip-Boy App enabled) to auto-sync your active Miscellaneous objectives &amp; Radiant tasks here.
        </div>
      `;
    }
  }

  const filtered = items.filter(qItem => {
    if (questCategoryFilter !== 'ALL' && qItem.category !== questCategoryFilter) return false;
    if (!matchesQuestHubAndSubgroup(qItem)) return false;
    if (questStatusFilter === 'ACTIVE' && qItem.status !== 'active') return false;
    if (questStatusFilter === 'AVAILABLE' && qItem.status !== 'not_started') return false;
    if (questStatusFilter === 'COMPLETED' && qItem.status !== 'completed' && qItem.status !== 'failed') return false;
    if (!qSearch) return true;
    const hay = `${qItem.name} ${qItem.sub_group} ${qItem.giver} ${qItem.location} ${qItem.prereqs} ${qItem.desc} ${qItem.rewards} ${qItem.id}`.toLowerCase();
    return hay.includes(qSearch);
  });

  const statusRank = { 'active': 0, 'not_started': 1, 'failed': 2, 'completed': 3 };
  filtered.sort((a, b) => {
    if (questSortMode === 'SMART') {
      const ra = statusRank[a.status] ?? 1;
      const rb = statusRank[b.status] ?? 1;
      if (ra !== rb) return ra - rb;
      return (a.order_idx || 0) - (b.order_idx || 0);
    }
    if (questSortMode === 'DISTANCE') {
      const da = (a.dist_m !== null && a.dist_m !== undefined) ? a.dist_m : 999999;
      const db = (b.dist_m !== null && b.dist_m !== undefined) ? b.dist_m : 999999;
      if (da !== db) return da - db;
      return (a.order_idx || 0) - (b.order_idx || 0);
    }
    return (a.order_idx || 0) - (b.order_idx || 0);
  });

  const cardsHtml = filtered.length === 0
    ? '<div style="padding:14px; color:#d0f8ff; border:1px solid rgba(92,225,230,0.35); border-radius:6px;">No quests matched your selected category, status filter, or search text.</div>'
    : filtered.map(qItem => {
        const catMeta = catLookup[qItem.category] || { icon: '📜', name: qItem.category, label: qItem.category, color: '#5ce1e6' };
        const catIcon = catMeta.icon || (catMeta.label ? catMeta.label.split(' ')[0] : '📜');
        const catName = catMeta.name || catMeta.label || qItem.category;
        const isDone = (qItem.status === 'completed');
        const isAct = (qItem.status === 'active');
        const isFail = (qItem.status === 'failed');

        let statusBadge = '';
        let borderCol = catMeta.color || '#5ce1e6';
        let bgCol = 'rgba(8, 20, 26, 0.82)';

        if (isAct) {
          statusBadge = '<span class="badge" style="background:rgba(255,184,43,0.28); border:1px solid #ffb82b; color:#ffe8b3; font-size:0.75rem; font-weight:bold; animation:pulseBorder 1.8s infinite;">⚡ ACTIVE QUEST</span>';
          borderCol = '#ffb82b';
          bgCol = 'rgba(34, 24, 8, 0.86)';
        } else if (isDone) {
          statusBadge = `<span class="badge" style="background:rgba(34,255,85,0.2); border:1px solid #22ff55; color:#a8ffbe; font-size:0.74rem;">✅ COMPLETED${qItem.manual_completed ? ' (Manual)' : ''}</span>`;
          borderCol = '#22ff55';
          bgCol = 'rgba(10, 28, 14, 0.65)';
        } else if (isFail) {
          statusBadge = '<span class="badge" style="background:rgba(255,92,92,0.22); border:1px solid #ff5c5c; color:#ffb3b3; font-size:0.74rem;">❌ FAILED / CUT OFF</span>';
          borderCol = '#ff5c5c';
          bgCol = 'rgba(30, 10, 12, 0.72)';
        } else {
          statusBadge = '<span class="badge" style="background:rgba(255,255,255,0.07); border:1px solid rgba(255,255,255,0.25); color:#cfe8ee; font-size:0.73rem;">⏳ NOT STARTED</span>';
        }

        let tierBadge = '';
        if (qItem.tier === 'safe') {
          tierBadge = '<span class="tier-badge tier-safe">🟢 SAFE ZONE</span>';
        } else if (qItem.tier === 'caution') {
          tierBadge = '<span class="tier-badge tier-caution">🟡 SWEET SPOT / CAUTION</span>';
        } else if (qItem.tier === 'danger') {
          tierBadge = '<span class="tier-badge tier-danger">🔴 POINT OF NO RETURN</span>';
        } else if (qItem.tier === 'endgame') {
          tierBadge = '<span class="tier-badge tier-endgame">🏁 ENDGAME</span>';
        }

        const distBadge = (qItem.dist_m !== null && qItem.dist_m !== undefined)
          ? `<span class="dist-pill" style="font-size:0.74rem; padding:2px 7px;">🧭 ${qItem.dist_m} m ${qItem.direction || ''}</span>`
          : '';
        const mapBtn = (qItem.x !== null && qItem.x !== undefined && qItem.y !== null && qItem.y !== undefined)
          ? `<button style="padding:4px 9px; font-size:0.74rem; border-color:#5ce1e6; color:#d0f8ff;" onclick="centerOnCoords(${qItem.x}, ${qItem.y}, 4.2, '${qItem.id}')">🗺️ Show on Map</button>`
          : '';

        const cutoffHtml = qItem.cutoff_warning
          ? `<div style="margin-top:8px; padding:7px 10px; border-radius:5px; border:1px solid #ff5c5c; background:rgba(255,60,60,0.16); color:#ffd6d6; font-size:0.8rem; font-weight:bold;">⚠️ ${qItem.cutoff_warning}</div>`
          : '';

        return `
          <div style="border:1.5px solid ${borderCol}; border-radius:7px; padding:12px; background:${bgCol}; margin-bottom:9px; ${isDone ? 'opacity:0.82;' : ''}">
            <div style="display:flex; justify-content:space-between; align-items:flex-start; gap:8px; flex-wrap:wrap;">
              <div style="display:flex; align-items:center; gap:8px; flex-wrap:wrap;">
                <input type="checkbox" ${isDone ? 'checked' : ''} onchange="toggleCollectible('${qItem.toggle_id}')" title="Click to toggle manual quest completion" style="cursor:pointer; width:17px; height:17px; accent-color:#22ff55;">
                <span style="font-size:1.0rem; font-weight:bold; color:${isAct ? '#ffd700' : (isDone ? '#a8ffbe' : '#ffffff')}; ${isDone ? 'text-decoration:line-through;' : ''}">
                  ${qItem.name}
                </span>
                <span class="badge" style="font-size:0.72rem; border:1px solid ${catMeta.color}; color:${catMeta.color}; background:rgba(0,0,0,0.35);">
                  ${catIcon} ${qItem.sub_group || catName}
                </span>
                ${tierBadge}
              </div>
              <div style="display:flex; gap:6px; align-items:center; flex-wrap:wrap;">
                ${distBadge}
                ${statusBadge}
                ${mapBtn}
              </div>
            </div>

            <div style="font-size:0.83rem; color:#d8f5fa; margin-top:7px; line-height:1.4;">
              ${qItem.desc}
            </div>

            <div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(230px, 1fr)); gap:7px; margin-top:9px; padding-top:8px; border-top:1px dashed rgba(255,255,255,0.14); font-size:0.79rem;">
              <div style="background:rgba(0,0,0,0.28); padding:5px 8px; border-radius:4px; border-left:2.5px solid #ffd700;">
                <span style="color:#ffe599; font-weight:bold;">👤 Quest Giver:</span>
                <span style="color:#ffffff;"> ${qItem.giver || 'Automatic / N/A'}</span>
              </div>
              <div style="background:rgba(0,0,0,0.28); padding:5px 8px; border-radius:4px; border-left:2.5px solid #5ce1e6;">
                <span style="color:#9ef5ff; font-weight:bold;">📍 Starting Location:</span>
                <span style="color:#ffffff;"> ${qItem.location || 'Commonwealth'}</span>
              </div>
              <div style="background:rgba(0,0,0,0.28); padding:5px 8px; border-radius:4px; border-left:2.5px solid #ffa94d;">
                <span style="color:#ffd8a8; font-weight:bold;">🔑 Prerequisites:</span>
                <span style="color:#ffffff;"> ${qItem.prereqs || 'None'}</span>
              </div>
              <div style="background:rgba(0,0,0,0.28); padding:5px 8px; border-radius:4px; border-left:2.5px solid #22ff55;">
                <span style="color:#a8ffbe; font-weight:bold;">🎁 Key Rewards:</span>
                <span style="color:#ffffff;"> ${qItem.rewards || 'XP & Caps'}</span>
              </div>
            </div>
            ${cutoffHtml}
          </div>
        `;
      }).join('');

  const prevMiscScrollEl = document.getElementById('liveMiscScrollBox');
  const prevMiscScrollTop = prevMiscScrollEl ? prevMiscScrollEl.scrollTop : 0;
  listEl.innerHTML = headerHtml + liveMiscHtml + cardsHtml;
  const newMiscScrollEl = document.getElementById('liveMiscScrollBox');
  if (newMiscScrollEl && prevMiscScrollTop > 0) newMiscScrollEl.scrollTop = prevMiscScrollTop;
}

function renderLocationsList() {
  if (!appData) return;
  const q = (document.getElementById('searchInput').value || '').trim().toLowerCase();
  const listEl = document.getElementById('locationsList');

  // Special mode: Eddie Winter Case File tab
  if (currentFilter === 'eddie_winter') {
    renderEddieWinterSection();
    return;
  }

  // Special mode: Companion Perks tab
  if (currentFilter === 'companions') {
    renderCompanionsSection();
    return;
  }

  // Special mode: Perk Guide & Hidden Unlocks tab
  if (currentFilter === 'perks_guide') {
    renderPerksGuideSection();
    return;
  }

  // Special mode: Bobbleheads tab
  if (currentFilter === 'bobblehead') {
    renderBobbleheadsSection();
    return;
  }

  // Special mode: Skill Magazines tab
  if (currentFilter === 'magazine') {
    renderMagazinesSection();
    return;
  }

  // Special mode: Unique Gear & Special Items tab
  if (currentFilter === 'unique') {
    renderUniquesSection();
    return;
  }

  // Special mode: Nuka-World Star Cores tab
  if (currentFilter === 'star_cores') {
    renderStarCoresSection();
    return;
  }

  // Special mode: Nuka-World Hidden Cappys tab
  if (currentFilter === 'hidden_cappys') {
    renderHiddenCappysSection();
    return;
  }

  // Special mode: Overdue Books & Book Return Terminals tab
  if (currentFilter === 'overdue_books') {
    renderOverdueBooksSection();
    return;
  }

  // Special mode: Comprehensive Quest Tracker tab
  if (currentFilter === 'quests_tracker') {
    renderQuestsTrackerSection();
    return;
  }

  // Special mode: Unmarked Secrets tab
  if (currentFilter === 'unmarked_secrets') {
    const secs = (appData.unmarked_secrets || []).filter(s => {
      if (!q) return true;
      return (s.name + ' ' + s.category + ' ' + s.secret_loot + ' ' + s.description + ' ' + s.tips).toLowerCase().includes(q);
    });
    if (secs.length === 0) {
      listEl.innerHTML = '<div style="padding:12px; color:#9effb5;">No unmarked secrets matched your search.</div>';
      return;
    }
    listEl.innerHTML = secs.map(s => {
      const distBadge = (s.dist_m !== null && s.dist_m !== undefined) ? `<span class="dist-pill">🧭 ${s.dist_m} m ${s.direction || ''}</span>` : '';
      return `
        <div style="border:1.5px solid #00e5ff; border-radius:6px; padding:12px; background:rgba(2,20,26,0.78); box-shadow:0 0 8px rgba(0,229,255,0.15);">
          <div class="loc-header">
            <div>
              <div class="loc-name" style="color:#70f0ff;">👁️ ${s.name}</div>
              <div class="loc-region" style="color:var(--pip-amber);">⚠️ Threat: ${s.threat}</div>
            </div>
            <div style="display:flex; gap:6px; align-items:center; flex-wrap:wrap;">
              ${distBadge}
              <button style="padding:5px 9px; font-size:0.76rem; border-color:#00e5ff; color:#a6f5ff;" onclick="centerOnCoords(${s.x}, ${s.y}, 3.5); selectedMapLocId='${s.id}'; renderActiveDungeon();">🗺️ Show on Map</button>
              <button style="padding:5px 9px; font-size:0.76rem;" onclick="speakAlert('${s.name.replace("'", "")}. ${s.secret_loot.replace("'", "")}', true)">🔊 Read Aloud</button>
            </div>
          </div>
          <div style="margin-top:8px; padding:8px 10px; background:rgba(0,229,255,0.08); border-left:3px solid #00e5ff; border-radius:3px; font-size:0.83rem; line-height:1.4; color:#ffffff;">
            🎁 <b>Secret Loot:</b> ${s.secret_loot}
            <div style="color:#cceeff; margin-top:4px;">${s.description}</div>
            <div style="color:#ffe066; margin-top:4px; font-size:0.80rem;">💡 <b>Entry / Tips:</b> ${s.tips}</div>
          </div>
        </div>
      `;
    }).join('');
    return;
  }

  // Special mode: Power Armors tab
  if (currentFilter === 'power_armor') {
    const pas = (appData.power_armors || []).filter(pa => {
      if (!q) return true;
      return (pa.name + ' ' + pa.suit_label + ' ' + pa.near_name).toLowerCase().includes(q);
    });
    if (pas.length === 0) {
      listEl.innerHTML = '<div style="padding:12px; color:#9effb5;">No Power Armors matched your search.</div>';
      return;
    }
    listEl.innerHTML = pas.map(pa => {
      const distBadge = (pa.dist_m !== null && pa.dist_m !== undefined)
        ? `<span class="dist-pill">🧭 ${pa.dist_m} m ${pa.direction || ''}</span>`
        : '';
      const statusBadge = pa.claimed
        ? `<span class="status-pill" style="opacity:0.6;">✓ Already claimed / moved</span>`
        : `<span class="status-pill" style="border-color:#c466ff; color:#e5b8ff; background:rgba(196,102,255,0.16); font-weight:bold;">🛡️ IN THE WASTELAND</span>`;
      return `
        <div style="border:1px solid ${pa.claimed ? 'var(--pip-green-dim)' : '#c466ff'}; border-radius:6px; padding:10px; background:rgba(12,18,22,0.7); ${pa.claimed ? 'opacity:0.55;' : ''}">
          <div class="loc-header">
            <div>
              <div class="loc-name" style="color:${pa.claimed ? 'var(--pip-green)' : '#e5b8ff'};">🛡️ ${pa.name}</div>
              <div class="loc-region" style="color:var(--pip-amber);">⚡ Model: ${pa.suit_label}</div>
              <div style="font-size:0.84rem; color:#b8ffcc; margin-top:3px;">📍 Outdoor spawn in Commonwealth (${pa.near_dist_m} m from <b>${pa.near_name}</b>) • RefID: ${pa.refr_hex}</div>
            </div>
            <div style="display:flex; gap:6px; align-items:center; flex-wrap:wrap;">
              ${distBadge}
              ${statusBadge}
              <button style="padding:5px 9px; font-size:0.76rem;" onclick="centerOnCoords(${pa.x}, ${pa.y}, 4.2)">🗺️ Show on Map</button>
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
      listEl.innerHTML = '<div style="padding:12px; color:#9effb5;">No locations in the field guide matched your search.</div>';
      return;
    }
    listEl.innerHTML = pois.map(p => {
      const distBadge = (p.dist_m !== null && p.dist_m !== undefined)
        ? `<span class="dist-pill">🧭 ${p.dist_m} m ${p.direction || ''}</span>`
        : '';
      const colBadge = (p.remaining_count > 0)
        ? `<span class="badge badge-magazine" style="font-size:0.75rem;">⭐ ${p.remaining_count} collectible left</span>`
        : (p.has_collectibles ? `<span class="status-pill">✓ Cleared</span>` : `<span class="status-pill" style="opacity:0.6;">⚪ Exploration</span>`);
      return `
        <div style="border:1px solid var(--pip-green-dim); border-radius:6px; padding:10px; background:rgba(12,18,22,0.7);">
          <div class="loc-header">
            <div>
              <div class="loc-name" style="color:var(--pip-green);">📍 ${p.name}</div>
              <div style="font-size:0.78rem; color:var(--pip-amber); margin-top:2px;">🏷️ ${p.category} • ⚠️ Threat: ${p.threat} • 💀 ${p.enemies}</div>
            </div>
            <div style="display:flex; gap:6px; align-items:center; flex-wrap:wrap;">
              ${distBadge}
              ${colBadge}
              ${(appData?.floorplans && (appData.floorplans[p.id] || appData.floorplans[`poi_${p.refr_fid}`])) ? `<button style="padding:5px 9px; font-size:0.76rem; border-color:#22ff55; color:#22ff55; background:rgba(34,255,85,0.12);" onclick="openFloorplanModal('${p.id}')">📐 Blueprint</button>` : ''}
              <button style="padding:5px 9px; font-size:0.76rem;" onclick="centerOnCoords(${p.coords.x}, ${p.coords.y}, 3.8); selectedMapLocId='${p.id}'; renderActiveDungeon();">🗺️ Show on Map</button>
              <button style="padding:5px 9px; font-size:0.76rem;" onclick="readPoiLore('${p.id}')">🔊 Read Aloud</button>
            </div>
          </div>
          ${p.quest_advisor ? `
            <div style="margin:6px 0 8px 0; padding:5px 9px; background:${p.quest_advisor.badge_color}18; border-left:3px solid ${p.quest_advisor.badge_color}; border-radius:3px; font-size:0.79rem; line-height:1.35; color:#ffffff;">
              <span style="font-weight:bold; color:${p.quest_advisor.badge_color};">${p.quest_advisor.badge_text}</span>
              <div style="color:#e0e0e0; margin-top:2px;">${p.quest_advisor.advice}</div>
            </div>
          ` : ''}
          <div style="font-size:0.83rem; line-height:1.42; color:#c6ffd0; margin-top:8px; padding-left:8px; border-left:2px solid var(--pip-green-dim);">
            ${p.lore}
          </div>
        </div>
      `;
    }).join('');
    return;
  }

  // DLC Theater Nearest Locations view (Far Harbor / Nuka-World) when on default Nearest tab
  if ((uiTheaterFilter === 'farharbor' || uiTheaterFilter === 'nukaworld') && currentFilter === 'uncollected') {
    const dlcList = (uiTheaterFilter === 'farharbor' ? (appData.farharbor_pois || []) : (appData.nukaworld_pois || [])).filter(p => {
      if (!q) return true;
      return (p.name + ' ' + (p.category || '')).toLowerCase().includes(q);
    });
    const tName = uiTheaterFilter === 'farharbor' ? 'Far Harbor' : 'Nuka-World';
    if (dlcList.length === 0) {
      listEl.innerHTML = `<div style="padding:12px; color:#9effb5;">No ${tName} locations matched your search.</div>`;
      return;
    }
    listEl.innerHTML = dlcList.map(p => {
      const distBadge = (p.dist_m !== null && p.dist_m !== undefined)
        ? `<span class="dist-pill">🧭 ${p.dist_m} m ${p.direction || ''}</span>`
        : '';
      return `
        <div style="border:1px solid var(--pip-green-dim); border-radius:6px; padding:10px; background:rgba(12,18,22,0.7);">
          <div class="loc-header">
            <div>
              <div class="loc-name" style="color:var(--pip-green);">📍 ${p.name}</div>
              <div style="font-size:0.78rem; color:var(--pip-amber); margin-top:2px;">🏷️ ${p.category || tName}</div>
            </div>
            <div style="display:flex; gap:6px; align-items:center; flex-wrap:wrap;">
              ${distBadge}
              ${(uiTheaterFilter === 'farharbor' || uiTheaterFilter === 'nukaworld') ? `<button style="padding:5px 9px; font-size:0.76rem;" onclick="if(activeWorldTheater!=='${uiTheaterFilter}') setWorldTheater('${uiTheaterFilter}', true); centerOnCoords(${p.coords.x}, ${p.coords.y}, 3.6); selectedMapLocId='${p.id}'; renderActiveDungeon();">🗺️ Show on Map</button>` : ''}
            </div>
          </div>
          ${p.quest_advisor ? `
            <div style="margin:6px 0 2px 0; padding:5px 9px; background:${p.quest_advisor.badge_color}18; border-left:3px solid ${p.quest_advisor.badge_color}; border-radius:3px; font-size:0.79rem; line-height:1.35; color:#ffffff;">
              <span style="font-weight:bold; color:${p.quest_advisor.badge_color};">${p.quest_advisor.badge_text}</span>
              <div style="color:#e0e0e0; margin-top:2px;">${p.quest_advisor.advice}</div>
            </div>
          ` : ''}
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
    if (currentFilter === 'advisor_safe') {
      return (loc.quest_advisor && loc.quest_advisor.status === 'standalone');
    }
    if (currentFilter === 'advisor_wait') {
      return (loc.quest_advisor && loc.quest_advisor.status === 'wait');
    }
    if (currentFilter === 'advisor_active') {
      return (loc.quest_advisor && loc.quest_advisor.status === 'active');
    }
    if (currentFilter === 'advisor_local') {
      return (loc.quest_advisor && loc.quest_advisor.status === 'local_quest');
    }
    if (currentFilter === 'blueprints') {
      return (appData?.floorplans && (appData.floorplans[loc.id] || Object.values(appData.floorplans).find(f => f.cell_id === loc.id || f.name.toLowerCase() === loc.name.toLowerCase())));
    }
    if (currentFilter === 'locks') {
      return loc.locked_count > 0;
    }
    return true;
  });

  if (filtered.length === 0) {
    listEl.innerHTML = '<div style="padding:12px; color:#9effb5;">No locations matched your filter.</div>';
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
            <span class="status-pill">${loc.remaining_count} left</span>
            ${(appData?.floorplans && (appData.floorplans[loc.id] || Object.values(appData.floorplans).find(f => f.cell_id === loc.id || f.name.toLowerCase() === loc.name.toLowerCase()))) ? `<button style="padding:5px 9px; font-size:0.76rem; border-color:#22ff55; color:#22ff55; background:rgba(34,255,85,0.12); font-weight:bold;" onclick="openFloorplanModal('${appData.floorplans[loc.id] ? loc.id : Object.keys(appData.floorplans).find(k => appData.floorplans[k].cell_id === loc.id || appData.floorplans[k].name.toLowerCase() === loc.name.toLowerCase())}')">📐 Blueprint</button>` : ''}
            <button style="padding:5px 9px; font-size:0.76rem;" onclick="simulateAlert('${loc.id}')">🔊 Read Aloud</button>
          </div>
        </div>
        ${loc.quest_advisor ? `
          <div style="margin:7px 0 9px 0; padding:6px 10px; background:${loc.quest_advisor.badge_color}18; border-left:3px solid ${loc.quest_advisor.badge_color}; border-radius:3px; font-size:0.81rem; line-height:1.35; color:#ffffff;">
            <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:4px;">
              <span style="font-weight:bold; color:${loc.quest_advisor.badge_color};">${loc.quest_advisor.badge_text}</span>
              ${loc.quest_advisor.quest_name && loc.quest_advisor.quest_name !== 'None (Standalone)' ? `<span style="font-size:0.77rem; color:#b0ffb8;">${loc.quest_advisor.quest_name}</span>` : ''}
            </div>
            <div style="color:#d5e5d5; margin-top:3px;">${loc.quest_advisor.advice}</div>
          </div>
        ` : ''}
        <div style="margin-top:8px;">
          ${loc.items.map(renderItemCard).join('')}
          ${renderLocksBar(loc.locks)}
        </div>
      </div>
    `;
  }).join('');
}


let currentFactionTheater = 'commonwealth';
let currentFactionView = 'all';
let showPeaceSteps = false;
let hideCompletedFactionQuests = localStorage.getItem('hideCompletedFactionQuests') === '1';

const FACTION_THEATER_META = {
  commonwealth: {
    title: '⚔️ FACTION QUESTLINES & POINT OF NO RETURN RADAR',
    icon: '🕊️',
    btnId: 'btnTheaterCommonwealth',
    factionsField: 'factions',
    guideField: 'peace_guide',
    keys: ['brotherhood', 'railroad', 'institute', 'minutemen'],
    tabs: [
      ['all', '🌐 All 4 Factions'],
      ['brotherhood', '🛡️ Brotherhood of Steel'],
      ['railroad', '🚂 The Railroad'],
      ['institute', '🔬 The Institute'],
      ['minutemen', '🏛️ The Minutemen']
    ]
  },
  farharbor: {
    title: '🌫️ FAR HARBOR FACTIONS & POINT OF NO RETURN RADAR',
    icon: '⚓',
    btnId: 'btnTheaterFarHarbor',
    factionsField: 'farharbor_factions',
    guideField: 'farharbor_lockout_guide',
    keys: ['far_harbor', 'acadia', 'children_of_atom', 'fh_commonwealth'],
    tabs: [
      ['all', '🌐 All 4 Far Harbor Paths'],
      ['far_harbor', '⚓ Far Harbor Town'],
      ['acadia', '🧠 Acadia (DiMA)'],
      ['children_of_atom', '☢️ Children of Atom'],
      ['fh_commonwealth', '🦅 Commonwealth & Kasumi']
    ]
  },
  nukaworld: {
    title: '🎡 NUKA-WORLD FACTIONS & POINT OF NO RETURN RADAR',
    icon: '🎢',
    btnId: 'btnTheaterNukaWorld',
    factionsField: 'nuka_factions',
    guideField: 'nuka_lockout_guide',
    keys: ['operators', 'pack', 'disciples', 'traders'],
    tabs: [
      ['all', '🌐 All 4 Nuka-World Factions'],
      ['operators', '💼 The Operators'],
      ['pack', '🐺 The Pack'],
      ['disciples', '🩸 The Disciples'],
      ['traders', '⚖️ Traders & Open Season']
    ]
  },
  automatron: {
    title: '🤖 AUTOMATRON DLC & THE MECHANIST TACTICAL RADAR',
    icon: '🤖',
    btnId: 'btnTheaterAutomatron',
    factionsField: 'automatron_factions',
    guideField: 'automatron_guide',
    keys: ['automatron_story', 'mechanist_bypass', 'mechanist_secrets'],
    tabs: [
      ['all', '🌐 All 3 Automatron Panels'],
      ['automatron_story', '🤖 Automatron Storyline'],
      ['mechanist_bypass', '🗝️ 3-Tape Elevator Bypass'],
      ['mechanist_secrets', '🎁 Secrets, Loot & Settlement Tips']
    ]
  }
};

function openFactionTheater(theater) {
  const p = document.getElementById('factionGuidePanel');
  if (p) {
    p.style.display = 'block';
    const btn = document.getElementById('btnFactionToggle');
    if (btn) btn.className = 'armed';
    p.scrollIntoView({behavior: 'smooth', block: 'start'});
  }
  setFactionTheater(theater);
}

function setFactionTheater(theater) {
  if (!FACTION_THEATER_META[theater]) return;
  currentFactionTheater = theater;
  currentFactionView = 'all';
  for (const [k, m] of Object.entries(FACTION_THEATER_META)) {
    const el = document.getElementById(m.btnId);
    if (el) el.className = (k === theater) ? 'armed' : '';
  }
  renderFactionGuide();
}

function toggleFactionGuide() {
  const p = document.getElementById('factionGuidePanel');
  if (!p) return;
  const isHidden = (p.style.display === 'none');
  p.style.display = isHidden ? 'block' : 'none';
  const btn = document.getElementById('btnFactionToggle');
  if (btn) btn.className = isHidden ? 'armed' : 'amber';
  if (isHidden) {
    p.scrollIntoView({behavior: 'smooth', block: 'start'});
  }
}

function togglePeaceSteps() {
  showPeaceSteps = !showPeaceSteps;
  const c = document.getElementById('peaceStepsContainer');
  const ic = document.getElementById('peaceToggleIcon');
  if (c) c.style.display = showPeaceSteps ? 'block' : 'none';
  if (ic) ic.innerText = showPeaceSteps ? '[Click to Collapse]' : '[Click to View 8 Golden Steps]';
}

function setFactionView(fKey) {
  currentFactionView = fKey;
  renderFactionGuide();
}

function toggleHideCompletedFactionQuests() {
  hideCompletedFactionQuests = !hideCompletedFactionQuests;
  localStorage.setItem('hideCompletedFactionQuests', hideCompletedFactionQuests ? '1' : '0');
  renderFactionGuide();
}

function renderFactionGuide() {
  if (!appData) return;
  const meta = FACTION_THEATER_META[currentFactionTheater] || FACTION_THEATER_META.commonwealth;
  const facMap = appData[meta.factionsField];
  const guide = appData[meta.guideField];
  if (!facMap) return;

  const panelTitleEl = document.getElementById('factionPanelTitle');
  if (panelTitleEl) panelTitleEl.innerText = meta.title;

  const guideTitleEl = document.getElementById('peaceGuideTitle');
  const guideRuleEl = document.getElementById('peaceGuideRule');
  const stepsEl = document.getElementById('peaceStepsContainer');
  if (guide) {
    if (guideTitleEl) guideTitleEl.innerText = `${meta.icon} ${guide.title}`;
    if (guideRuleEl) guideRuleEl.innerText = guide.rule || '';
    if (stepsEl && Array.isArray(guide.steps)) {
      stepsEl.innerHTML = `<ol style="margin:0; padding-left:20px;">${guide.steps.map(s => `<li style="margin-bottom:4px;">${s.replace(/^\d+\.\s*/, '')}</li>`).join('')}</ol>`;
    }
  }

  const tabsEl = document.getElementById('factionFilterTabs');
  if (tabsEl) {
    const hideBtn = `<button class="${hideCompletedFactionQuests ? 'armed' : ''}" style="margin-left:auto;" onclick="toggleHideCompletedFactionQuests()">${hideCompletedFactionQuests ? '🙈 Hide Completed: ON' : '👁️ Hide Completed'}</button>`;
    tabsEl.innerHTML = meta.tabs.map(([key, label]) =>
      `<button class="${currentFactionView === key ? 'armed' : ''}" onclick="setFactionView('${key}')">${label}</button>`
    ).join('') + hideBtn;
  }

  const container = document.getElementById('factionColumnsContainer');
  if (!container) return;

  const facKeys = (currentFactionView === 'all') ? meta.keys : [currentFactionView];

  const savedScrolls = {};
  container.querySelectorAll('[data-fac-scroll]').forEach(el => {
    savedScrolls[el.dataset.facScroll] = el.scrollTop;
  });

  const newHtml = facKeys.map(k => {
    const fac = facMap[k];
    if (!fac) return '';

    const visibleQuests = hideCompletedFactionQuests
      ? fac.quests.filter(q => q.status !== 'completed')
      : fac.quests;

    const questItemsHtml = visibleQuests.length ? visibleQuests.map(q => {
      let statusBadge = '';
      if (q.status === 'completed') {
        statusBadge = '<span class="badge" style="background:rgba(34,255,85,0.18); border:1px solid #22ff55; color:#22ff55; font-size:0.72rem;">✓ COMPLETED</span>';
      } else if (q.status === 'active') {
        statusBadge = '<span class="badge" style="background:rgba(255,184,43,0.3); border:1px solid #ffb82b; color:#ffb82b; font-size:0.74rem; font-weight:bold; animation:pulseBorder 1.8s infinite;">⚡ ACTIVE (IN QUEST LOG)</span>';
      } else if (q.status === 'failed') {
        statusBadge = '<span class="badge" style="background:rgba(255,92,92,0.22); border:1px solid #ff5c5c; color:#ffb3b3; font-size:0.72rem;">❌ FAILED / CUT OFF</span>';
      } else {
        statusBadge = '<span class="badge" style="background:rgba(255,255,255,0.06); border:1px solid rgba(255,255,255,0.22); color:#aaa; font-size:0.72rem;">⚪ Not Started</span>';
      }

      let tierBadge = '';
      if (q.tier === 'safe') {
        tierBadge = '<span class="tier-badge tier-safe">🟢 SAFE ZONE</span>';
      } else if (q.tier === 'caution') {
        tierBadge = '<span class="tier-badge tier-caution">🟡 SWEET SPOT / CAUTION</span>';
      } else if (q.tier === 'danger') {
        tierBadge = '<span class="tier-badge tier-danger">🔴 POINT OF NO RETURN</span>';
      } else if (q.tier === 'endgame') {
        tierBadge = '<span class="tier-badge tier-endgame">🏁 ENDGAME</span>';
      } else {
        tierBadge = '<span class="tier-badge tier-safe">⚪ OPTIONAL</span>';
      }

      const warnHtml = q.cutoff_warning
        ? `<div class="warning-box">⚠️ ${q.cutoff_warning}</div>`
        : '';

      const qDistHtml = (q.dist_m !== null && q.dist_m !== undefined)
        ? `<span class="dist-pill" style="font-size:0.7rem; padding:1px 6px;">🧭 ${q.dist_m} m ${q.direction || ''}</span>`
        : '';
      const qMapBtn = (q.x !== null && q.x !== undefined && q.y !== null && q.y !== undefined)
        ? `<button style="padding:2px 7px; font-size:0.7rem; border-color:#5ce1e6; color:#d0f8ff;" onclick="centerOnCoords(${q.x}, ${q.y}, 4.0)">🗺️ Map</button>`
        : '';

      const metaHtml = `
        <div style="font-size:0.75rem; color:#9effb5; margin-top:5px; padding-top:4px; border-top:1px dashed rgba(255,255,255,0.12); display:flex; flex-direction:column; gap:2px;">
          ${q.giver ? `<div><b style="color:#ffe599;">👤 Giver:</b> ${q.giver}</div>` : ''}
          ${q.location ? `<div style="display:flex; justify-content:space-between; align-items:center; gap:4px; flex-wrap:wrap;"><span><b style="color:#9ef5ff;">📍 Start:</b> ${q.location}</span><span style="display:flex; gap:4px; align-items:center;">${qDistHtml}${qMapBtn}</span></div>` : ''}
          ${q.prereqs ? `<div><b style="color:#ffd8a8;">🔑 Prereqs:</b> ${q.prereqs}</div>` : ''}
        </div>
      `;

      const nodeClass = 'quest-node ' + (q.status === 'active' ? 'active' : (q.status === 'completed' ? 'completed' : ''));

      return `
        <div class="${nodeClass}">
          <div style="display:flex; justify-content:space-between; align-items:center; gap:6px; flex-wrap:wrap;">
            <div style="font-weight:bold; font-size:0.88rem; color:${q.status === 'active' ? 'var(--pip-amber)' : (q.status === 'completed' ? 'var(--pip-green)' : '#ddd')}; display:flex; align-items:center; gap:6px;">
              <input type="checkbox" ${q.status === 'completed' ? 'checked' : ''} onchange="toggleCollectible('${q.toggle_id || ('quest_' + q.id)}')" title="Toggle manual completion" style="cursor:pointer; width:14px; height:14px; accent-color:#22ff55;">
              <span>${q.name}</span>
            </div>
            <div style="display:flex; gap:5px; align-items:center; flex-wrap:wrap;">
              ${statusBadge}
              ${tierBadge}
            </div>
          </div>
          <div style="font-size:0.8rem; color:#b0e6bf; margin-top:4px; line-height:1.35;">
            ${q.desc}
          </div>
          ${metaHtml}
          ${warnHtml}
        </div>
      `;
    }).join('') : `<div style="font-size:0.82rem; color:#88d69a; padding:12px; text-align:center; border:1px dashed rgba(34,255,85,0.28); border-radius:4px;">✅ All quests in this faction are completed!</div>`;

    const rewardsPills = (fac.key_rewards || []).map(r => `
      <span style="display:inline-block; font-size:0.73rem; background:rgba(255,255,255,0.06); border:1px solid rgba(255,255,255,0.18); border-radius:3px; padding:2px 6px; margin:2px 2px 0 0; color:#c6ffd0;">
        🎁 ${r}
      </span>
    `).join('');

    return `
      <div style="border:1.5px solid ${fac.color || 'var(--pip-green)'}; border-radius:6px; padding:12px; background:rgba(6,18,10,0.85); display:flex; flex-direction:column;">
        <div style="border-bottom:1px solid ${fac.color || 'var(--pip-green)'}; padding-bottom:8px; margin-bottom:10px;">
          <div style="display:flex; justify-content:space-between; align-items:center;">
            <span style="font-size:1.1rem; font-weight:bold; color:${fac.color};">${fac.icon} ${fac.name}</span>
            <span class="status-pill" style="border-color:${fac.color}; color:${fac.color}; font-size:0.75rem;">${fac.completed_count} / ${fac.total_count} Done</span>
          </div>
          <div style="font-size:0.8rem; color:#9effb5; margin-top:4px;">
            ${fac.summary}
          </div>
          <div style="margin-top:8px; background:rgba(255,184,43,0.14); border:1px solid var(--pip-amber); padding:5px 8px; border-radius:4px; font-size:0.78rem; color:#ffe599;">
            🛑 <b>Max Safe Point:</b> ${fac.max_safe_quest}
          </div>
          <div style="margin-top:8px;">
            ${rewardsPills}
          </div>
        </div>
        <div data-fac-scroll="${k}" style="flex:1; overflow-y:auto; max-height:560px; padding-right:4px;">
          ${questItemsHtml}
        </div>
      </div>
    `;
  }).join('');

  if (container.dataset.lastHtml !== newHtml) {
    container.dataset.lastHtml = newHtml;
    container.innerHTML = newHtml;
    container.querySelectorAll('[data-fac-scroll]').forEach(el => {
      const k = el.dataset.facScroll;
      if (savedScrolls[k] !== undefined) el.scrollTop = savedScrolls[k];
    });
  }
}

let clientObservedServerStartTime = null;

async function fetchStatus() {
  try {
    const res = await fetch('/api/status');
    const data = await res.json();

    if (data.server_start_time) {
      if (clientObservedServerStartTime === null) {
        clientObservedServerStartTime = data.server_start_time;
      } else if (clientObservedServerStartTime !== data.server_start_time) {
        console.log("Server update/restart detected! Auto-reloading page...");
        location.reload();
        return;
      }
    }

    appData = data;

    const liveLocalPos = getLocalPlayerPosition();
    if (liveLocalPos && typeof liveLocalPos.floor === 'number') {
      automapPlayerFloor = liveLocalPos.floor;
    }
    updateFloorControlsUI();

    if (data.latest_save) {
      const s = data.latest_save;
      document.getElementById('charStatus').innerText =
        `Character: ${s.player_name} (Level ${s.level}) • Current Zone: ${s.location_name}`;
      document.getElementById('saveStatus').innerText =
        `Last save: ${s.time_str.split(' ')[1]}`;
    } else if (data.live_player) {
      const lp = data.live_player;
      document.getElementById('charStatus').innerText =
        `Character: ${lp.player_name} (Level ${lp.level}) • Current Zone: ${lp.location_name}`;
      document.getElementById('saveStatus').innerText =
        data.companion?.connected ? `Console Live (Wi-Fi): ${data.companion.host}` : 'Console Mode (Standby)';
    } else {
      const charEl = document.getElementById('charStatus');
      const saveEl = document.getElementById('saveStatus');
      if (charEl) charEl.innerText = `Console / Network Mode • ${data.companion?.connected ? 'Online' : 'Awaiting Connection'}`;
      if (saveEl) saveEl.innerText = data.player_coords ? `GPS: X:${Math.round(data.player_coords.x)}, Y:${Math.round(data.player_coords.y)}` : 'Click Auto-Discover (UDP) below to pair PS5 / Xbox';
    }

    document.getElementById('totalProgress').innerText =
      `Collected (${data.stats.character}): ${data.stats.total_collected} / ${data.stats.total_items}`;

    if (data.eddie_winter) {
      const ewEl = document.getElementById('eddieTabCount');
      if (ewEl) ewEl.innerText = `${data.eddie_winter.collected_count}/${data.eddie_winter.total_count}${data.eddie_winter.case_closed ? ' ✓' : ''}`;
    }
    if (data.companions) {
      const compEl = document.getElementById('compTabCount');
      if (compEl) compEl.innerText = `${data.companions.unlocked_count}/${data.companions.total_count}`;
    }
    if (data.perks_guide) {
      const pkEl = document.getElementById('perkTabCount');
      if (pkEl) pkEl.innerText = `${data.perks_guide.unlocked_perks}/${data.perks_guide.total_perks}`;
    }
    if (data.locations) {
      let bCol = 0, bTot = 0, mCol = 0, mTot = 0, uCol = 0, uTot = 0;
      data.locations.forEach(loc => {
        (loc.items || []).forEach(it => {
          if (it.type === 'bobblehead') { bTot++; if (it.collected) bCol++; }
          else if (it.type === 'magazine') { mTot++; if (it.collected) mCol++; }
          else if (it.type === 'unique' || it.type === 'special') { uTot++; if (it.collected) uCol++; }
        });
      });
      const bEl = document.getElementById('bobbleTabCount');
      if (bEl) bEl.innerText = `${bCol}/${bTot}`;
      const mEl = document.getElementById('magTabCount');
      if (mEl) mEl.innerText = `${mCol}/${mTot}`;
      const uEl = document.getElementById('uniqueTabCount');
      if (uEl) uEl.innerText = `${uCol}/${uTot}`;
    }
    if (data.unmarked_secrets) {
      const usEl = document.getElementById('unmarkedTabCount');
      if (usEl) usEl.innerText = `${data.unmarked_secrets.length}`;
      syncMapLayerButtons();
    }
    const colSet = new Set(data.collected_ids || []);
    if (prevCollectedIds === null) {
      prevCollectedIds = colSet;
    } else {
      const newlyCollected = [...colSet].filter(id => !prevCollectedIds.has(id));
      prevCollectedIds = colSet;
      if (newlyCollected.length > 0 && newlyCollected.length <= 5) {
        newlyCollected.forEach((id, idx) => {
          const meta = resolveCollectibleMeta(id, data);
          setTimeout(() => {
            playCollectibleFanfare(meta.cat);
            showFanfareToast(meta.hdr, meta.title, meta.col);
          }, idx * 700);
        });
      }
    }
    if (data.companions && data.companions.items) {
      const unlSet = new Set(data.companions.items.filter(c => c.unlocked).map(c => c.id));
      if (prevUnlockedCompanions === null) {
        prevUnlockedCompanions = unlSet;
      } else {
        const newlyUnl = [...unlSet].filter(id => !prevUnlockedCompanions.has(id));
        prevUnlockedCompanions = unlSet;
        if (newlyUnl.length > 0 && newlyUnl.length <= 3) {
          newlyUnl.forEach(id => {
            const c = data.companions.items.find(x => x.id === id);
            playCollectibleFanfare('companion');
            showFanfareToast('🤝 COMPANION PERK UNLOCKED!', c ? `${c.companion}: ${c.perk_name}` : id, '#ff79c6');
          });
        }
      }
    }
    const scEl = document.getElementById('starCoreTabCount');
    if (scEl && typeof NUKA_STAR_CORES !== 'undefined') {
      const scCol = NUKA_STAR_CORES.filter(x => colSet.has(x.id)).length;
      scEl.innerText = `${scCol}/${NUKA_STAR_CORES.length}`;
    }
    const cpEl = document.getElementById('cappyTabCount');
    if (cpEl && typeof NUKA_HIDDEN_CAPPYS !== 'undefined') {
      const cpCol = NUKA_HIDDEN_CAPPYS.filter(x => colSet.has(x.id)).length;
      cpEl.innerText = `${cpCol}/${NUKA_HIDDEN_CAPPYS.length}`;
    }
    const obEl = document.getElementById('overdueTabCount');
    if (obEl && data.overdue_books) {
      obEl.innerText = `${data.overdue_books.collected_count}/${data.overdue_books.total_count}`;
    }
    const qtEl = document.getElementById('questTabCount');
    if (qtEl && data.quests_tracker) {
      const actStr = data.quests_tracker.active_count > 0 ? ` • ⚡${data.quests_tracker.active_count}` : '';
      qtEl.innerText = `${data.quests_tracker.completed_count}/${data.quests_tracker.total_count}${actStr}`;
    }

    if (!hasCenteredInitially && data.player_coords && data.player_coords.x !== null) {
      hasCenteredInitially = true;
      centerOnPlayer(2.8);
    }

    if (lastSeenEventId === null) {
      const chkF = document.getElementById('chkFanfare');
      if (chkF) chkF.checked = fanfareEnabled;
      document.getElementById('chkNtfy').checked = !!data.settings.ntfy_enabled;
      document.getElementById('txtNtfyTopic').value = data.settings.ntfy_topic || '';
      document.getElementById('chkPcBeep').checked = !!data.settings.pc_beep_enabled;
      if (document.getElementById('txtTargetHost') && data.settings.target_host) {
        document.getElementById('txtTargetHost').value = data.settings.target_host;
      }
      lastSeenEventId = data.event_counter;
    } else if (data.event_counter > lastSeenEventId && data.last_alert) {
      lastSeenEventId = data.event_counter;
      selectedMapLocId = null;
      const alertObj = data.last_alert;
      if (voiceAlertsEnabled || chimeOnlyEnabled) {
        playPipBoyChime();
      }
      if (voiceAlertsEnabled && !chimeOnlyEnabled) {
        speakAlert(alertObj.speech_text, false);
      }
      if ('Notification' in window && Notification.permission === 'granted') {
        new Notification(`☢️ ${alertObj.location_name}`, { body: alertObj.speech_text });
      }
    }

    const comp = data.companion || null;
    if (comp) {
      const dot = document.getElementById('companionDot');
      const txt = document.getElementById('companionText');
      const pill = document.getElementById('connStatusPill');
      if (pill) {
        if (comp.connected) {
          pill.innerText = `Connected: ${comp.host}:${comp.port}`;
          pill.style.color = 'var(--pip-green)';
          pill.style.borderColor = 'var(--pip-green)';
          pill.style.background = 'rgba(34,255,85,0.18)';
        } else {
          pill.innerText = `Disconnected (Probing ${comp.host}:${comp.port})`;
          pill.style.color = '#ffaa00';
          pill.style.borderColor = '#ffaa00';
          pill.style.background = 'rgba(255,170,0,0.12)';
        }
      }
      if (dot && txt) {
        if (comp.connected) {
          dot.className = 'companion-dot online';
          txt.innerHTML = `<b style="color:#22ff55;">LIVE COMPANION STREAM ONLINE</b> • ${comp.host}:${comp.port} (${comp.has_local_map ? 'Local Map Streaming' : 'Connected'})`;
        } else {
          dot.className = 'companion-dot';
          txt.innerText = `Companion Protocol: Probing ${comp.host || '127.0.0.1'}:${comp.port || 27000}...`;
        }
      }

      // CRITICAL: When live cell switches, reset automap tiles, floor selection, and re-center on player!
      if (lastLiveAutomapCellId !== comp.active_cell_id) {
        lastLiveAutomapCellId = comp.active_cell_id;
        if (viewedAutomapCellId === 'auto') {
          automapTiles.clear();
          automapInitialFitted = false;
          automapNeedsPlayerCenter = true;
        }
        if (comp.active_cell_id && Array.isArray(data.active_interior_markers)) {
          automapMarkersCache.set(comp.active_cell_id, data.active_interior_markers);
        }
      } else if (comp.active_cell_id && Array.isArray(data.active_interior_markers)) {
        automapMarkersCache.set(comp.active_cell_id, data.active_interior_markers);
      }

      const isViewingLive = (viewedAutomapCellId === 'auto' || viewedAutomapCellId === comp.active_cell_id);

      if (comp.tiles_manifest && comp.tiles_manifest.length > 0) {
        if (isViewingLive) {
          const validIds = new Set(comp.tiles_manifest.map(m => m.id));
          let listChanged = false;
          for (const existingKey of Array.from(automapTiles.keys())) {
            if (!validIds.has(existingKey)) {
              automapTiles.delete(existingKey);
              listChanged = true;
            }
          }
          for (const m of comp.tiles_manifest) {
            const prev = automapTiles.get(m.id);
            const ver = encodeURIComponent(m.timestamp || m.original_sections || '1');
            const needsReload = !prev || prev.timestamp !== m.timestamp || prev.original_sections !== m.original_sections || prev.floor !== m.floor;
            if (needsReload) {
              const img = new Image();
              img.onload = () => {
                if (currentMapMode === 'local' && (viewedAutomapCellId === 'auto' || viewedAutomapCellId === comp.active_cell_id)) {
                  const p = (viewedAutomapCellId === 'auto') ? getLocalPlayerPosition() : null;
                  if (automapNeedsPlayerCenter && p) {
                    if (automapZoom < 0.08 || automapZoom > 1.8) automapZoom = 0.28;
                    automapCenterWx = p.x;
                    automapCenterWy = p.y;
                    automapNeedsPlayerCenter = false;
                    automapInitialFitted = true;
                    drawAutomapCanvas();
                  } else if (!automapInitialFitted || (automapCenterWx === 0 && automapCenterWy === 0)) {
                    fitAllAutomapTiles();
                  } else {
                    drawAutomapCanvas();
                  }
                }
              };
              img.src = '/api/local_map/tile/' + encodeURIComponent(comp.active_cell_id || 'Commonwealth') + '/' + m.id + '?v=' + ver;
              const b = (m.nw && m.ne && m.sw) ? computeTileBounds(m.nw, m.ne, m.sw) : null;
              automapTiles.set(m.id, { ...m, ...(b || {}), img });
              listChanged = true;
            }
          }
          if (listChanged) {
            updateFloorControlsUI();
          }
        }
        if (isExteriorWorldspace(comp.active_cell_id)) {
          const validOutdoorIds = new Set(comp.tiles_manifest.map(m => comp.active_cell_id + ':' + m.id));
          const prefix = comp.active_cell_id + ':';
          for (const existingKey of Array.from(outdoorMapTiles.keys())) {
            if (existingKey.startsWith(prefix) && !validOutdoorIds.has(existingKey)) {
              outdoorMapTiles.delete(existingKey);
            }
          }
          for (const m of comp.tiles_manifest) {
            const tileKey = prefix + m.id;
            const prev = outdoorMapTiles.get(tileKey);
            const ver = encodeURIComponent(m.timestamp || m.original_sections || '1');
            if (!prev || prev.cell_id !== comp.active_cell_id || prev.timestamp !== m.timestamp || prev.original_sections !== m.original_sections) {
              const img = new Image();
              img.onload = () => { if (currentMapMode === 'world') drawPipboyMap(); };
              img.src = '/api/local_map/tile/' + encodeURIComponent(comp.active_cell_id) + '/' + m.id + '?v=' + ver;
              const b = (m.nw && m.ne && m.sw) ? computeTileBounds(m.nw, m.ne, m.sw) : null;
              outdoorMapTiles.set(tileKey, { ...m, cell_id: comp.active_cell_id, ...(b || {}), img });
            }
          }
        }
      } else if (comp.local_map && comp.local_map.png_base64 && isViewingLive) {
        const lm = comp.local_map;
        const tid = 'initial_tile';
        if (!automapTiles.has(tid)) {
          const img = new Image();
          img.onload = () => {
            if (currentMapMode === 'local' && (viewedAutomapCellId === 'auto' || viewedAutomapCellId === comp.active_cell_id)) {
              drawAutomapCanvas();
            }
            if (!automapInitialFitted && automapTiles.size > 0) {
              fitAllAutomapTiles();
            }
          };
          img.src = lm.png_base64;
          const b = computeTileBounds(lm.nw, lm.ne, lm.sw) || { min_x: 0, max_x: 0, min_y: 0, max_y: 0, span_x: 0, span_y: 0 };
          automapTiles.set(tid, {
            id: tid,
            width: lm.width,
            height: lm.height,
            nw: lm.nw,
            ne: lm.ne,
            sw: lm.sw,
            ...b,
            img
          });
        }
      }

      if (comp.all_facilities && comp.all_facilities.length > 0) {
        const sel = document.getElementById('automapFacilitySelect');
        if (sel) {
          sel.style.display = 'inline-block';
          const currentChosen = (viewedAutomapCellId === 'auto') ? 'auto' : viewedAutomapCellId;
          const liveName = comp.active_cell_name || comp.active_cell_id || 'Live';
          const mCounts = data.interior_marker_counts || {};
          const signature = currentChosen + '|' + comp.active_cell_id + '|' + comp.all_facilities.map(f => {
            const mc = mCounts[f.cell_id] || {};
            return `${f.cell_id}:${f.tile_count}:${mc.remaining || 0}:${mc.total || 0}`;
          }).join(',');
          if (sel.dataset.lastSig !== signature) {
            sel.dataset.lastSig = signature;
            const liveMc = mCounts[comp.active_cell_id] || {};
            const liveBadge = (liveMc.remaining > 0) ? ` [🎯 ${liveMc.remaining} left]` : (liveMc.total > 0 ? ` [${liveMc.total}📍]` : '');
            let opts = `<option value="auto" ${currentChosen === 'auto' ? 'selected' : ''}>🟢 Live Stream (${liveName})${liveBadge}</option>`;
            opts += comp.all_facilities.map(f => {
              const isLive = (f.cell_id === comp.active_cell_id);
              const isSel = (currentChosen === f.cell_id);
              const flCount = Array.isArray(f.floors) ? f.floors.length : 0;
              const flTag = flCount > 1 ? ` • ${flCount} floors` : '';
              const mc = mCounts[f.cell_id] || {};
              const mTag = (mc.remaining > 0) ? ` • 🎯 ${mc.remaining} left` : (mc.total > 0 ? ` • ${mc.total}📍` : '');
              return `<option value="${f.cell_id}" ${isSel ? 'selected' : ''}>🏢 ${f.location_name || f.cell_id} (${f.tile_count} ${f.tile_count === 1 ? 'layer' : 'layers'}${flTag}${mTag})${isLive ? ' • Current' : ''}</option>`;
            }).join('');
            sel.innerHTML = opts;
          }
        }
      }
    }

    if (!userManuallySelectedTheater && comp && comp.connected && comp.active_cell_id) {
      if (isFarHarborWorldspace(comp.active_cell_id) && activeWorldTheater !== 'farharbor') {
        setWorldTheater('farharbor', false);
      } else if (isNukaWorldWorldspace(comp.active_cell_id) && activeWorldTheater !== 'nukaworld') {
        setWorldTheater('nukaworld', false);
      } else if (comp.active_cell_id === 'Commonwealth' && activeWorldTheater !== 'commonwealth') {
        setWorldTheater('commonwealth', false);
      }
    }
    if (!userManuallySelectedUiTheater && comp && comp.connected && comp.active_cell_id) {
      const targetUi = isFarHarborWorldspace(comp.active_cell_id)
        ? 'farharbor'
        : (comp.active_cell_id === 'NukaWorld' ? 'nukaworld' : (comp.active_cell_id === 'Commonwealth' ? 'commonwealth' : null));
      if (targetUi && uiTheaterFilter !== targetUi) {
        setUiTheaterFilter(targetUi, false);
      }
    }

    if (autoDoorSwitch && !userManuallySelectedLocal) {
      let isInterior = false;
      if (comp && comp.connected && comp.active_cell_id) {
        isInterior = !isExteriorWorldspace(comp.active_cell_id);
      } else if (data.latest_save) {
        isInterior = !data.latest_save.is_exterior && !isExteriorWorldspace(data.latest_save.cell_id);
      }
      if (isInterior && currentMapMode === 'world') {
        setMapMode('local');
      } else if (!isInterior && currentMapMode === 'local') {
        setMapMode('world');
      }
    }

    if (currentMapMode === 'local' && viewedAutomapCellId === 'auto' && automapNeedsPlayerCenter) {
      const p = getLocalPlayerPosition();
      if (p) {
        if (automapZoom < 0.08 || automapZoom > 1.8) automapZoom = 0.28;
        automapCenterWx = p.x;
        automapCenterWy = p.y;
        automapNeedsPlayerCenter = false;
        automapInitialFitted = true;
        drawAutomapCanvas();
      }
    }

    renderActiveDungeon();
    renderSettlementsList();
    renderFactionGuide();
    renderLocationsList();
    if (currentMapMode === 'world') {
      drawPipboyMap();
    } else {
      renderLocalInteriorMap();
      drawAutomapCanvas();
    }
  } catch (e) {
    console.error("fetchStatus error:", e);
  }
}

function openFloorplanModal(locId) {
  if (!appData?.floorplans) return;
  const fp = appData.floorplans[locId] || Object.values(appData.floorplans).find(f => f.cell_id === locId || f.name.toLowerCase() === (locId || '').toLowerCase());
  if (!fp) {
    alert("Architectural floorplan not yet mapped for this location.");
    return;
  }
  document.getElementById('fpModalTitle').innerText = `📐 ${fp.name.toUpperCase()}`;
  document.getElementById('fpModalSubtitle').innerText = `${fp.quest ? `Quest: ${fp.quest} • ` : ''}Interior Cell: ${fp.cell_id}`;

  let levelSvg = '';
  if (fp.levels && fp.levels.length > 0) {
    const lvl = fp.levels[0];
    levelSvg = `
      <div class="floorplan-svg-wrap">
        <svg viewBox="${lvl.svg_viewbox}" xmlns="http://www.w3.org/2000/svg">
          ${lvl.svg_content}
        </svg>
      </div>
    `;
  }

  let stepsHtml = '';
  if (fp.walkthrough_steps && fp.walkthrough_steps.length > 0) {
    stepsHtml = `
      <div style="margin-top:14px;">
        <div style="font-weight:bold; color:var(--pip-amber); font-size:0.95rem; margin-bottom:10px; display:flex; align-items:center; gap:6px;">
          <span>🚶 STEP-BY-STEP CLEARANCE WALKTHROUGH</span>
        </div>
        <div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(280px, 1fr)); gap:10px;">
          ${fp.walkthrough_steps.map(s => `
            <div style="background:rgba(6,24,12,0.85); border:1px solid var(--pip-green-dim); border-left:3.5px solid #22ff55; border-radius:5px; padding:10px 12px;">
              <div style="font-weight:bold; color:#22ff55; font-size:0.86rem; margin-bottom:4px;">
                ${s.step}. ${s.title}
              </div>
              <div style="color:#d8ffd9; font-size:0.82rem; line-height:1.45;">
                ${s.desc}
              </div>
            </div>
          `).join('')}
        </div>
      </div>
    `;
  }

  document.getElementById('fpModalBody').innerHTML = `
    <div style="margin-bottom:12px; padding:10px 14px; background:rgba(34,255,85,0.06); border-left:3px solid var(--pip-green); font-size:0.86rem; line-height:1.45; color:#c6ffd0;">
      📜 <b>Facility Overview:</b> ${fp.summary}
    </div>
    ${levelSvg}
    ${stepsHtml}
  `;

  document.getElementById('floorplanModal').style.display = 'flex';
}

function closeFloorplanModal() {
  const modal = document.getElementById('floorplanModal');
  if (modal) modal.style.display = 'none';
}

function onFloorplanBackdropClick(e) {
  if (e.target && e.target.id === 'floorplanModal') {
    closeFloorplanModal();
  }
}

document.addEventListener('keydown', function(e) {
  if (e.key === 'Escape') {
    closeFloorplanModal();
  }
});

function saveCollapsedState() {
  try {
    const state = {};
    document.querySelectorAll('.container > .panel').forEach((panel, idx) => {
      const key = panel.id || `panel_${idx}`;
      state[key] = panel.classList.contains('collapsed');
    });
    localStorage.setItem('pipboy_collapsed_panels', JSON.stringify(state));
  } catch (e) {}
}

function updateCollapseAllButton() {
  const btn = document.getElementById('btnCollapseAll');
  if (!btn) return;
  const visiblePanels = Array.from(document.querySelectorAll('.container > .panel'))
    .filter(p => window.getComputedStyle(p).display !== 'none');
  const allCollapsed = visiblePanels.length > 0 && visiblePanels.every(p => p.classList.contains('collapsed'));
  btn.innerHTML = allCollapsed ? '📁 Expand All' : '📂 Collapse All';
}

function toggleAllPanels() {
  const visiblePanels = Array.from(document.querySelectorAll('.container > .panel'))
    .filter(p => window.getComputedStyle(p).display !== 'none');
  const shouldCollapse = !visiblePanels.every(p => p.classList.contains('collapsed'));
  document.querySelectorAll('.container > .panel').forEach(panel => {
    if (shouldCollapse) {
      panel.classList.add('collapsed');
    } else {
      panel.classList.remove('collapsed');
    }
  });
  saveCollapsedState();
  updateCollapseAllButton();
  if (!shouldCollapse && typeof drawPipboyMap === 'function') {
    setTimeout(() => {
      if (currentMapMode === 'world') drawPipboyMap();
      else if (typeof drawAutomapCanvas === 'function') drawAutomapCanvas();
    }, 20);
  }
}

function initCollapsiblePanels() {
  let saved = {};
  try {
    saved = JSON.parse(localStorage.getItem('pipboy_collapsed_panels') || '{}') || {};
  } catch (e) {}

  document.querySelectorAll('.container > .panel').forEach((panel, idx) => {
    const key = panel.id || `panel_${idx}`;
    const title = panel.querySelector('.panel-title');
    if (!title) return;

    if (!title.querySelector('.panel-chevron')) {
      const chev = document.createElement('span');
      chev.className = 'panel-chevron';
      chev.innerText = '▼';
      const firstChild = title.firstElementChild;
      if (firstChild && firstChild.tagName === 'SPAN') {
        firstChild.prepend(chev);
      } else {
        title.prepend(chev);
      }
    }

    if (saved[key] === true) {
      panel.classList.add('collapsed');
    }

    title.title = 'Click to collapse / expand section';
    title.addEventListener('click', (e) => {
      if (e.target.closest('button, input, label, select, a')) return;
      panel.classList.toggle('collapsed');
      saveCollapsedState();
      updateCollapseAllButton();
      if (!panel.classList.contains('collapsed') && panel.querySelector('#pipboyMapCanvas, #localAutomapCanvas')) {
        setTimeout(() => {
          if (currentMapMode === 'world' && typeof drawPipboyMap === 'function') drawPipboyMap();
          else if (typeof drawAutomapCanvas === 'function') drawAutomapCanvas();
        }, 20);
      }
    });
  });

  updateCollapseAllButton();
}

initCollapsiblePanels();

let cachedLegalDocs = null;
async function openLegalModal(tab = 'disclaimer') {
  const dlg = document.getElementById('legalModal');
  if (!dlg) return;
  if (!dlg.open) dlg.showModal();
  if (!cachedLegalDocs) {
    try {
      const res = await fetch('/api/legal');
      if (res.ok) cachedLegalDocs = await res.json();
    } catch (e) {}
  }
  switchLegalTab(tab);
}

function switchLegalTab(tab) {
  const tabs = {
    disclaimer: 'legalTabDisclaimer',
    eula: 'legalTabEula',
    privacy: 'legalTabPrivacy',
    notices: 'legalTabNotices'
  };
  for (const [k, id] of Object.entries(tabs)) {
    const btn = document.getElementById(id);
    if (btn) btn.className = (k === tab) ? 'armed' : '';
  }
  const body = document.getElementById('legalModalBody');
  if (body) {
    body.textContent = (cachedLegalDocs && cachedLegalDocs[tab]) ? cachedLegalDocs[tab] : 'Document unavailable.';
  }
}

// Progressive-enhancement light-dismiss fallback for browsers without <dialog closedby="any">
if (typeof HTMLDialogElement !== 'undefined' && !('closedBy' in HTMLDialogElement.prototype)) {
  const outside = (e, dialog) => {
    const r = dialog.getBoundingClientRect();
    return e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom;
  };
  for (const dlg of document.querySelectorAll('dialog[closedby="any"]')) {
    let pressedOutside = false;
    dlg.addEventListener('pointerdown', (e) => { pressedOutside = outside(e, dlg); });
    dlg.addEventListener('pointerup', (e) => { if (pressedOutside && outside(e, dlg)) dlg.close(); });
  }
}

const _initFaction = new URLSearchParams(window.location.search).get('faction');
if (_initFaction && FACTION_THEATER_META[_initFaction]) {
  openFactionTheater(_initFaction);
}

setInterval(fetchStatus, 1200);
fetchStatus();
</script>
</body>
</html>
"""


STATE = RadarState()


class RadarHTTPHandler(BaseHTTPRequestHandler):
    """REST + Static HTML handler serving the single-page Wasteland Scanner dashboard and API endpoints."""

    def log_message(self, format, *args):
        """Suppress noisy stdlib HTTP access logs in the console window."""
        pass

    def _send_json(self, payload: dict, status: int = 200):
        """Serialize ``payload`` as unescaped UTF-8 JSON with no-store cache headers."""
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
            global LAST_CLIENT_POLL_AT
            LAST_CLIENT_POLL_AT = time.time()
            self._send_json(STATE.get_status_snapshot())
            return

        if parsed.path == "/api/local_map":
            self._send_json(companion_client.get_status())
            return

        if parsed.path.startswith("/api/local_map/tile/"):
            rest = parsed.path[len("/api/local_map/tile/"):].strip("/")
            parts = rest.split("/")
            if len(parts) >= 2:
                cell_id, tile_id = parts[0], parts[1]
                raw = companion_client.get_tile_bytes(tile_id, cell_id=cell_id)
            else:
                tile_id = parts[0]
                raw = companion_client.get_tile_bytes(tile_id)
            if raw:
                self.send_response(200)
                self.send_header("Content-Type", "image/png")
                self.send_header("Content-Length", str(len(raw)))
                self.send_header("Cache-Control", "public, max-age=3600")
                self.end_headers()
                self.wfile.write(raw)
                return
            else:
                self._send_json({"error": "Tile not found"}, status=404)
                return

        if parsed.path == "/api/local_map/facilities":
            self._send_json({"facilities": companion_client.get_all_mapped_cells()})
            return

        if parsed.path.startswith("/api/local_map/tiles/"):
            cell_id = parsed.path[len("/api/local_map/tiles/"):]
            manifest = companion_client.get_cell_tiles_manifest(cell_id)
            self._send_json({"cell_id": cell_id, "tiles": manifest})
            return

        if parsed.path.startswith("/api/local_map/markers/"):
            cell_id = parsed.path[len("/api/local_map/markers/"):].strip("/")
            markers = STATE.get_enriched_interior_markers(cell_id)
            self._send_json({"cell_id": cell_id, "markers": markers})
            return

        if parsed.path == "/api/markers":
            self._send_json({"markers": ALL_MAP_MARKERS, "farharbor_markers": FARHARBOR_MAP_MARKERS, "nukaworld_markers": NUKAWORLD_MAP_MARKERS})
            return

        if parsed.path == "/api/legal":
            doc_files = {
                "disclaimer": ("DISCLAIMER.md", "Unofficial third-party companion tool. Not affiliated with Bethesda Softworks or ZeniMax Media. Provided AS IS without warranty."),
                "eula": ("EULA.md", "Personal use end-user license agreement. Commercial redistribution prohibited without authorization."),
                "privacy": ("PRIVACY_AND_TELEMETRY.md", "100% local-first design. Zero analytics/tracking. Saves & maps remain on your PC/LAN."),
                "notices": ("THIRD_PARTY_NOTICES.md", "Includes Python (PSF-2.0), requests (Apache-2.0), and PyInstaller bootloader exception."),
            }
            out_docs = {}
            for key, (fname, fallback) in doc_files.items():
                p = BUNDLE_DIR / "docs" / fname
                if not p.exists():
                    p = BUNDLE_DIR / fname
                if not p.exists():
                    p = BASE_DIR / fname
                try:
                    out_docs[key] = p.read_text(encoding="utf-8") if p.exists() else fallback
                except Exception:
                    out_docs[key] = fallback
            self._send_json(out_docs)
            return

        if parsed.path == "/worldmap.png":
            map_path = resolve_worldmap_path()
            if map_path.exists():
                raw = map_path.read_bytes()
                self.send_response(200)
                self.send_header("Content-Type", "image/png")
                self.send_header("Content-Length", str(len(raw)))
                self.send_header("Cache-Control", "no-cache")
                self.end_headers()
                self.wfile.write(raw)
                return

        if parsed.path == "/worldmap_farharbor.png":
            map_path = resolve_farharbor_worldmap_path()
            if map_path.exists():
                raw = map_path.read_bytes()
                self.send_response(200)
                self.send_header("Content-Type", "image/png")
                self.send_header("Content-Length", str(len(raw)))
                self.send_header("Cache-Control", "no-cache")
                self.end_headers()
                self.wfile.write(raw)
                return

        if parsed.path == "/worldmap_nukaworld.png":
            map_path = resolve_nukaworld_worldmap_path()
            if map_path.exists():
                raw = map_path.read_bytes()
                self.send_response(200)
                self.send_header("Content-Type", "image/png")
                self.send_header("Content-Length", str(len(raw)))
                self.send_header("Cache-Control", "no-cache")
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

        if parsed.path == "/api/request_local_map":
            ok = companion_client.request_local_map()
            self._send_json({"ok": ok})
            return

        if parsed.path == "/api/local_map/clear":
            cid = data.get("cell_id")
            companion_client.clear_tiles(cid if cid else None)
            self._send_json({"ok": True})
            return

        if parsed.path == "/api/local_map/switch":
            cid = data.get("cell_id", "")
            companion_client.set_active_cell(cid)
            self._send_json({"ok": True, "status": companion_client.get_status()})
            return

        if parsed.path == "/api/local_map/consolidate":
            cid = data.get("cell_id")
            if not cid and companion_client:
                cid = companion_client.active_cell_id
            res = companion_client.consolidate_cell(cid) if companion_client else {"ok": False}
            self._send_json(res)
            return

        if parsed.path == "/api/local_map/consolidate_all":
            res = companion_client.consolidate_all_cells() if companion_client else []
            self._send_json({"ok": True, "results": res})
            return

        if parsed.path == "/api/toggle":
            char_name = data.get("character", "Vault Dweller")
            item_id = data.get("item_id", "")
            now_col = STATE.toggle_collected(char_name, item_id)
            self._send_json({"ok": True, "collected": now_col})
            return

        if parsed.path == "/api/toggle_batch":
            char_name = data.get("character", "Vault Dweller")
            item_ids = data.get("item_ids") or []
            collected = bool(data.get("collected", True))
            updated = STATE.toggle_batch(char_name, list(item_ids), collected)
            self._send_json({"ok": True, "collected_count": len(updated)})
            return

        if parsed.path == "/api/settlement/toggle_facility":
            char_name = data.get("character", "Vault Dweller")
            refr_fid = int(data.get("refr_fid") or 0)
            kind = str(data.get("kind") or "").strip()
            updated = STATE.toggle_settlement_facility(char_name, refr_fid, kind)
            self._send_json({"ok": True, "manual_facilities": updated})
            return

        if parsed.path == "/api/simulate":
            loc_id = data.get("loc_id")
            STATE.trigger_simulated_alert(loc_id)
            self._send_json({"ok": True})
            return

        if parsed.path == "/api/companion/connect":
            host = str(data.get("host", "127.0.0.1")).strip()
            if host:
                with STATE.lock:
                    STATE.settings["target_host"] = host
                    STATE.save_state()
                if companion_client:
                    companion_client.set_host(host)
            st = companion_client.get_status() if companion_client else {}
            self._send_json({"ok": True, "status": st})
            return

        if parsed.path == "/api/companion/discover":
            timeout = float(data.get("timeout", 2.0))
            discovered = companion_client.discover_consoles(timeout=timeout) if companion_client else []
            self._send_json({"ok": True, "consoles": discovered})
            return

        if parsed.path == "/api/settings":
            with STATE.lock:
                if "ntfy_enabled" in data:
                    STATE.settings["ntfy_enabled"] = bool(data["ntfy_enabled"])
                if "ntfy_topic" in data:
                    STATE.settings["ntfy_topic"] = str(data["ntfy_topic"]).strip()
                if "pc_beep_enabled" in data:
                    STATE.settings["pc_beep_enabled"] = bool(data["pc_beep_enabled"])
                if "target_host" in data:
                    th = str(data["target_host"]).strip()
                    if th:
                        STATE.settings["target_host"] = th
                        if companion_client:
                            companion_client.set_host(th)
                STATE.save_state()
            self._send_json({"ok": True, "settings": STATE.settings})
            return

        self._send_json({"error": "Not found"}, status=404)


def watcher_loop():
    """Background daemon thread polling Documents\\My Games\\Fallout4\\Saves every 1s (for PC saves)."""
    while True:
        STATE.check_for_new_saves()
        time.sleep(1.0)


def kill_competing_radar_instances():
    """Ensure no stale instance holds port 8080 before starting."""
    current_pid = os.getpid()
    if sys.platform == "win32":
        try:
            import subprocess
            out = subprocess.check_output("netstat -ano", shell=True, text=True, stderr=subprocess.DEVNULL)
            pids = set()
            for line in out.splitlines():
                if f":{PORT}" in line and "LISTENING" in line:
                    parts = line.strip().split()
                    if parts and parts[-1].isdigit():
                        p = int(parts[-1])
                        if p != current_pid and p > 0:
                            pids.add(p)
            for p in pids:
                try:
                    subprocess.run(f"taskkill /F /PID {p}", shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                except Exception:
                    pass
            if pids:
                time.sleep(0.4)
        except Exception:
            pass


LAST_CLIENT_POLL_AT = 0.0


def main():
    """Start the Wasteland Scanner Companion client, save watcher, and multi-threaded web server on port 8080."""
    kill_competing_radar_instances()
    lan_ip = get_lan_ip()
    companion_client.start()
    t = threading.Thread(target=watcher_loop, daemon=True)
    t.start()

    # Automatically open web browser when launched (skip if --no-browser or an existing tab already polled)
    def _open_browser():
        if "--no-browser" in sys.argv:
            return
        start_ts = time.time()
        time.sleep(2.5)
        if LAST_CLIENT_POLL_AT >= start_ts:
            return
        try:
            webbrowser.open(f"http://localhost:{PORT}")
        except Exception:
            pass
    threading.Thread(target=_open_browser, daemon=True).start()

    server = ThreadingHTTPServer(("0.0.0.0", PORT), RadarHTTPHandler)
    print("=" * 68)
    print("  WASTELAND SCANNER — LIVE RADAR & AUTOMAP SERVER IS RUNNING!")
    print("=" * 68)
    print(f"  Open on this PC:                  http://localhost:{PORT}")
    print(f"  Open on Phone / Tablet (Wi-Fi):   http://{lan_ip}:{PORT}")
    if SAVES_DIR.exists():
        print(f"  PC Saves Folder (Watched):        {SAVES_DIR}")
    else:
        print("  Mode:                             Console / Wi-Fi Companion (PS5/Xbox)")
        print("  Tip: Open Game Connection panel -> Auto-Discover (UDP) or enter PS5 IP")
    if STATE.latest_save:
        s = STATE.latest_save
        print(f"  Active Character (Local Save):    {s['player_name']} (Level {s['level']}) @ {s['location_name']}")
    print("  Notice:                           Unofficial Fan Tool (AS IS) - see docs/DISCLAIMER.md / docs/EULA.md")
    print("=" * 68)
    server.serve_forever()


if __name__ == "__main__":
    main()
