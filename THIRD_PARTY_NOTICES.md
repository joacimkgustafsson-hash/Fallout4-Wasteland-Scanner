# Third-Party Open-Source & Asset Notices

This Software makes use of third-party open-source packages and compatible data references. We gratefully acknowledge their authors and include their license notices below.

---

## 1. Python Standard Runtime
- **Component:** Python Runtime & Standard Library  
- **License:** Python Software Foundation License Version 2 (PSF-2.0)  
- **Copyright:** Copyright © 2001–2026 Python Software Foundation. All rights reserved.  
- **Website:** https://www.python.org/psf/license/

---

## 2. `requests` HTTP Library (and Dependencies)
Used only for optional user-enabled `ntfy` alert delivery and verification tools.
- **`requests`** — Apache License 2.0 (Copyright Kenneth Reitz / PSF)
- **`urllib3`** — MIT License (Copyright Andrey Petrov and contributors)
- **`charset-normalizer`** — MIT License (Copyright Ahmed TAHRI)
- **`certifi`** — Mozilla Public License 2.0 (MPL-2.0)
- **`idna`** — BSD 3-Clause License (Copyright Kim Davies)

*(Each license permits redistribution in source and binary form provided copyright and license notices are retained.)*

---

## 3. PyInstaller (Standalone `.exe` Packaging Only)
- **Component:** PyInstaller Bootloader & Bundler (`Wasteland_Scanner.exe`)  
- **License:** GNU General Public License v2 (GPLv2) with a **special Bootloader Exception** allowing PyInstaller to bundle closed or open Python applications into standalone executables without placing the bundled application code under the GPL, provided PyInstaller itself is not modified outside the exception.  
- **Website:** https://pyinstaller.org/en/stable/license.html

---

## 4. Game Compatibility & Trademark Attribution
- Game entity FormIDs, location names, quest summaries, and Companion Protocol framing are referenced for read-only interoperability with legally purchased copies of *Fallout 4* (*Bethesda Softworks LLC / ZeniMax Media Inc.*).
- No official game binary files or executables are included in this Software.
- The bundled world map background (`worldmap.png`) is original phosphor tactical vector cartography generated specifically for **Wasteland Scanner** from **public-domain U.S. Census Bureau TIGER/Line / TIGERweb** GIS boundaries (coastal hydrography, rivers, roads, and railroads; U.S. Government Works, 17 U.S.C. § 105), without using copyrighted game textures. When run on a PC where a legally owned copy of *Fallout 4* is already installed locally, the Software may optionally read the user's own local `Data/Fallout4 - Textures*.ba2` archive to render `worldmap_extracted.png` on-device for that user's local session only. Users may also supply a custom `2048x2048` `worldmap.png` alongside the executable.
- References to external game settings (`Pip-Boy App Enabled`) or compatible entities exist strictly to describe read-only third-party interoperability. *Fallout*, *Fallout 4*, and *Pip-Boy* remain trademarks of **Bethesda Softworks LLC / ZeniMax Media Inc.**
