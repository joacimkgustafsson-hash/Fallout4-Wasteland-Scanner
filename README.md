# Wasteland Scanner — Live Tactical Radar & Automap

A live second-screen **Wasteland Scanner** companion dashboard compatible with **Fallout 4** on **PlayStation 5, PlayStation 4, Xbox, and PC**.
Connect your console over Wi-Fi to draw your own **Commonwealth & multi-floor interior automaps** in real time, track collectibles inside buildings and across the wasteland, check quests and faction Points of No Return, and monitor settlements.

> **Clean Playthrough Ready:** No pre-scanned maps (`local_maps_db/`) or save progress (`collected_state.json`) are included in this package — every dungeon blueprint and collectible checkmark starts fresh for your own playthrough.

---

## Quick Start (PlayStation 5 over Wi-Fi)

### Step 1 — Enable the Pip-Boy App setting on your PS5
1. Launch **Fallout 4** on your PS5.
2. Open **Settings → Gameplay → Pip-Boy App Enabled** and switch it to **On**.
3. **Important:** Completely close and **restart Fallout 4** on the PS5 after enabling this setting, then load into your game.
4. Make sure your **PS5** and your **Windows PC** are connected to the **same home Wi-Fi / LAN network** (disable any VPN on the PC while playing).

---

### Step 2 — Run Wasteland Scanner on your PC

You can run either the standalone **Windows EXE** (easiest — no Python installation needed) or the **Python source scripts**:

#### Option A: Portable `.exe` (Recommended)
1. Extract the release `.zip` into any folder on your PC (e.g. `C:\Games\WastelandScanner\`).  
   *(Avoid `Program Files` so the app can freely write your `local_maps_db/` map tiles and `collected_state.json` beside the `.exe`.)*
2. Double-click **`Wasteland_Scanner.exe`**.
3. If Windows Defender Firewall asks for network access, allow **Private networks** so the app can discover your PS5 (UDP `28000` / TCP `27000`) and serve the dashboard to phones/tablets on your Wi-Fi.
4. Your default browser automatically opens **`http://localhost:8080`**.

#### Option B: Run from Python Source
1. Install **Python 3.10+** (check *"Add python.exe to PATH"* during setup).
2. Install the single dependency:
   ```bash
   pip install -r requirements.txt
   ```
3. Double-click **`Start_Wasteland_Scanner.bat`** (or run `python pipboy_radar.py`).

---

### Step 3 — Pair Wasteland Scanner with Your PS5
1. In the web dashboard at `http://localhost:8080`, scroll to the **🎮 Game Connection (PlayStation / Xbox / PC)** panel.
2. Make sure Fallout 4 on PS5 is loaded in-game (not sitting on the main title screen).
3. Click **`📡 Auto-Discover (UDP)`**:
   - If your PS5 responds on UDP port `28000`, Wasteland Scanner fills in your PS5's local IP address and connects automatically on TCP port `27000`!
   - **If Auto-Discover finds nothing:** Check your PS5 IP under **PS5 Settings → Network → Connection Status → View Connection Status → IP Address (IPv4)** (e.g. `192.168.1.42`), type it into **Target IP**, and click **`⚡ Connect`**.
4. Within 1–2 seconds, the top status pill turns green (**`LIVE COMPANION STREAM ONLINE`**), your **Character Name, Level, and Current Zone** update live, and your **Player Chevron (GPS + Compass Heading)** appears on the map!

---

### Step 4 — Optional: View on a Tablet or Phone (Second Screen)
Check the console window printed when the server started for your LAN URL, e.g.:
```text
Open on Phone / Tablet (Wi-Fi): http://192.168.1.25:8080
```
Open that URL in **Chrome / Safari** on any iPad, Android tablet, or phone connected to the same Wi-Fi!

---

## How to Use the Features

### 1. Live Automap & Dungeon Drawing (`Local Map & Blueprint (Interior)`)
- **Exterior vs. Interior Switching:** When **`AUTO-DOOR SWITCH`** is ON, stepping through a building door automatically switches between the **Commonwealth World Map** and the **Interior Local Automap**.
- **Organic Exploration:** As you walk around indoors or outdoors, the radar captures crisp 8-bit phosphor frames from the PS5 every few seconds and stitches them incrementally into a **single-layer Voronoi composite map** per floor (`F0`, `F-1`, `F+1`, etc.).
- **Multi-Floor Controls:** Use the **`FLOOR ▲ / ▼`**, **`AUTO`**, **`ALL`**, **`CENTER`**, and **`FIT ALL`** buttons in the automap toolbar, or **`Ctrl + Mouse Wheel`** to switch between floors inside multi-story buildings.
- **Indoor Collectible & Lock Pins:** Inside mapped buildings, collectible pins (**Bobbleheads, Skill Magazines, Eddie Winter Holotapes, Overdue Books, Power Armor, Unique Gear, Locked Safes/Terminals**) are projected directly onto your drawn floorplan. Click any pin or checklist item to mark it collected!
- **Facility Switcher:** Revisit any building you have previously drawn using the **`Mapped Facilities`** dropdown — all your maps are saved automatically to `local_maps_db/`.

### 2. Commonwealth World Map (`Commonwealth (Exterior)`)
- Shows your live **GPS position & facing arrow**, **100m / 300m radar rings**, plus toggles for:
  - **All 314 Map Markers / POIs** (with Field Guide lore, threat level, and enemy types)
  - **Power Armors**, **Unmarked Secrets**, **Your Settlements**, **Quest Markers**, and **Overdue Book / Return Terminal** pins
- Drawn exterior automap tiles are overlaid seamlessly on the Commonwealth map!

### 3. Radar Checklists & Trackers (`Nearest Locations`)
- **`Nearest (Uncollected)` / `Active Quests` / `Wait (Future Quests)` / `Safe to Clear`:** Tactical dungeon advisor sorting locations by distance from your current PS5 coordinates, warning you if a dungeon is tied to a future story/faction quest.
- **`Bobbleheads (20)` / `Skill Magazines (125)` / `Unique Gear (26)` / `Eddie Winter Tapes (10)`:** Automatically detected from your live PS5 Pip-Boy inventory, plus manual checkboxes so items you store in a container at Sanctuary stay checked!
- **`Star Cores (35)` & `Hidden Cappys (10)`:** Nuka-World checklist trackers.
- **`Overdue Books (114)` & `Book Return Terminals (12)`:** Tracks carried Overdue Books and Book Return Tokens plus the 26-item terminal prize pool.
- **`Quest Tracker` & `Faction Point of No Return Radar`:** Tracks active and completed quests live from your PS5 quest log, showing **Quest Giver, Location, Prerequisites, Rewards**, and **Cutoff Warnings** before factions turn hostile!
- **`Settlement Status` & `Companion Perks`:** Shows live settlement population, food, water, power, defense, beds, and happiness from your console stream, plus companion like/dislike cheat sheets.

---

## Where Your Data Is Stored
Everything you discover is created fresh beside the `.exe` (or scripts):
- **`local_maps_db/`** — Captured automap PNG tiles and floor composites per cell (`Commonwealth`, `MuseumOfFreedom01`, etc.).
- **`collected_state.json`** — Your checked collectibles, manually completed quests, and saved Target IP / notification settings.
- **`worldmap_extracted.png`, `worldmap_farharbor_extracted.png`, `worldmap_nukaworld_extracted.png` *(PC Fallout 4 auto-cache)* ** — If Fallout 4 (and Far Harbor / Nuka-World) is installed locally on this Windows PC, Wasteland Scanner automatically extracts and caches your own copy of the world maps from your local `Data/*.ba2` archives on first launch (never packaged or redistributed). PS5/console users without a PC install automatically use the bundled public-domain Boston GIS tactical map.
- **`worldmap.png` *(optional override)* ** — Drop any custom `2048x2048` `worldmap.png` next to `Wasteland_Scanner.exe` to override both maps automatically.

*(Want to start a brand-new playthrough cleanly? Click **Reset / Clear** per map in the UI, or back up/delete `local_maps_db/` and `collected_state.json`.)*

---

## Troubleshooting (PS5 / Windows Wi-Fi)

| Symptom | Likely Cause & Fix |
| :--- | :--- |
| **Auto-Discover finds no console** | Ensure `Settings → Gameplay → Pip-Boy App Enabled` is **ON** and Fallout 4 was **restarted** afterwards. Load an active save (the PS5 server doesn't broadcast from the main menu). Disable VPNs on your PC and enter the PS5's IPv4 address manually. |
| **Manual IP says `Probing <IP>:27000...`** | Verify PS5 and PC are on the same subnet (not Guest Wi-Fi with AP isolation). Temporarily test with Windows Defender Firewall allowing `Wasteland_Scanner.exe` / Python on Private networks. |
| **Cannot open `http://<LAN-IP>:8080` on phone/tablet** | Allow incoming TCP port `8080` on your PC's Private network firewall rule, and make sure both devices are on the same Wi-Fi SSID. |
| **Automap tiles look sparse outdoors** | Walk a short distance — Fallout 4 refreshes local map frames as your character explores, and the radar automatically drops a fresh keyframe each new sector. |
| **PS5 vs. PC Save File differences** | On PC, watching `.fos` saves also reads container locks/terminals and exact companion affinity numbers. On **PS5 / Xbox**, Bethesda's Wi-Fi protocol provides live **automaps, GPS + facing, active/completed quests, Pip-Boy inventory collectibles, and settlement stats** — and you can toggle locked safes/companions manually in the UI. |

---

## Code Architecture (For Developers & Curious Friends)

All source files are documented with docstrings and inline comments:
- `pipboy_radar.py` — Main HTTP server (`port 8080`), `RadarState` manager, PS5 Channel 3 live sync + PC `.fos` save binary scanner, and embedded HTML/CSS/Canvas single-page dashboard.
- `pipboy_companion.py` — Pure-Python Bethesda Companion Protocol client (UDP `28000` discovery, TCP `27000` heartbeat/handshake, **Channel 3** full/delta database tree decoder, **Channel 4** 8-bit phosphor Local Map decoder, per-floor Z clustering, and Voronoi composite stitcher).
- `collectibles_db.py` — Location database, FormIDs (`ITEM_FORMIDS`), and cell name matcher.
- `quests_db.py` & `faction_quests_db.py` — Complete Base + DLC quest metadata and faction Point-of-No-Return cutoff guides.
- `dungeon_advisor_db.py` & `dungeon_floorplans_db.py` — Quest clearance advisor and architectural dungeon schematic data.
- `overdue_books_db.py` — 114 verified Overdue Book placements and 12 Book Return Terminals.
- `interior_markers_db.py` — Pre-extracted ESM coordinates for placing collectibles/locks directly onto indoor automaps.
- JSON/PNG Runtime Assets: `locations_meta.json`, `all_map_markers.json`, `all_poi_lore.json`, `power_armors_and_settlements.json`, `unmarked_secrets.json`, `worldmap.png`.

---

## Legal, Disclaimers & Privacy

Before distributing or using this tool, please review the bundled legal notices:
- **[`docs/DISCLAIMER.md`](docs/DISCLAIMER.md)** — Unofficial third-party companion notice, Bethesda/ZeniMax/Sony/Microsoft non-affiliation statement, read-only save safety, "AS IS" no-warranty disclaimer, and limitation of liability.
- **[`docs/EULA.md`](docs/EULA.md)** — End-User License Agreement covering personal gameplay/LAN usage and redistribution restrictions.
- **[`docs/PRIVACY_AND_TELEMETRY.md`](docs/PRIVACY_AND_TELEMETRY.md)** — Local-first data transparency (zero tracking/analytics, LAN `TCP 8080` firewall guidance, and opt-in `ntfy` disclosure).
- **[`docs/THIRD_PARTY_NOTICES.md`](docs/THIRD_PARTY_NOTICES.md)** — Open-source attributions (Python PSF-2.0, `requests` Apache-2.0, PyInstaller GPLv2 + Bootloader Exception) and game asset notices.

You can also view all legal notices directly inside the running dashboard via the **`📜 Legal, EULA & Privacy`** button in the page footer.
