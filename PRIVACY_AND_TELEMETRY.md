# Privacy & Network Transparency Policy

**Software:** Wasteland Scanner — Tactical Radar & Live Automap  
**Effective Version:** 1.0  

This document explains clearly what data the Software reads, stores, and transmits over your network.

---

## 1. Local-First Design (Zero Analytics or Tracking)

- **No telemetry or analytics:** The Software contains **no** usage tracking, advertising SDKs, crash-report uploaders, account logins, or remote license phone-home checks.
- **Zero cloud storage by default:** All game progress, collectibles, quests, and automaps remain exclusively on your local PC.

---

## 2. Data Stored Locally on Your PC

When you run the Software, it creates and updates only local files in its working folder:
- **`collected_state.json`** — Stores your character checklist completions (manual and auto-detected), unlocked safes/terminals, Power Armor tracking, manual settlement store/station toggles, and your local dashboard settings (e.g., Target IP and notification preferences).
- **`local_maps_db/`** — Stores rendered PNG map tiles and per-floor composite images stitched from your own gameplay session.

You can delete these files at any time to erase all local state.

---

## 3. Data Read From Your PC or Console

Depending on how you connect:
- **PC Save Mode (Read-Only):** The Software monitors `Documents\My Games\Fallout4\Saves` for `.fos` files and parses header metadata, coordinates, and ChangeForm progress strictly in memory without modifying the files.
- **PlayStation / Xbox / PC Companion Mode (LAN/Wi-Fi):** When paired with an in-game console/PC over **UDP port `28000`** and **TCP port `27000`**, the Software receives live Pip-Boy companion protocol packets (zone/cell name, coordinates, heading, quests, inventory collectibles, settlements, and 1-byte automap bitmaps) over your local home network.

---

## 4. Local Web Server Security (`TCP 8080`)

- The Software binds an HTTP web dashboard on **`0.0.0.0:8080`** so your phone or tablet on the same home Wi-Fi can open `http://<YOUR-PC-LAN-IP>:8080`.
- Traffic on your local network uses unencrypted HTTP and has **no authentication password**.
- **Security Recommendation:** Only allow TCP port `8080` on **Private / Home networks** in Windows Defender Firewall. Do **not** port-forward port `8080` to the public internet or run this server on untrusted public Wi-Fi hotspots.

---

## 5. Optional Outbound Connections (Opt-In Only)

- **ntfy Push Alerts (Disabled by Default):** Inside Settings, you may optionally enable `ntfy` mobile notifications and enter a custom topic name. Only when explicitly enabled by you does the Software send an HTTP POST containing the discovered dungeon name and nearby uncollected collectible alert to `https://ntfy.sh/<your-topic>` (note: public `ntfy.sh` topics are readable by anyone who knows the topic string—choose an unguessable topic name).
- When `ntfy` is disabled (default), the Software makes **zero outbound internet requests**.
