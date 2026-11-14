# -*- mode: python ; coding: utf-8 -*-
# PyInstaller specification for building the standalone Windows executable:
#   Wasteland_Scanner.exe
#
# IMPORTANT: Intentionally excludes `local_maps_db/` and `collected_state.json`
# so each player starts with a clean map & playthrough state.

a = Analysis(
    ['pipboy_radar.py'],
    pathex=['.'],
    binaries=[],
    datas=[
        ('locations_meta.json', '.'),
        ('all_map_markers.json', '.'),
        ('all_poi_lore.json', '.'),
        ('power_armors_and_settlements.json', '.'),
        ('unmarked_secrets.json', '.'),
        ('worldmap.png', '.'),
        ('README.md', '.'),
        ('DISCLAIMER.md', '.'),
        ('EULA.md', '.'),
        ('PRIVACY_AND_TELEMETRY.md', '.'),
        ('THIRD_PARTY_NOTICES.md', '.'),
    ],
    hiddenimports=[
        'collectibles_db',
        'faction_quests_db',
        'quests_db',
        'dungeon_advisor_db',
        'dungeon_floorplans_db',
        'overdue_books_db',
        'pipboy_companion',
        'interior_markers_db',
        'ba2_map_extractor',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name='Wasteland_Scanner',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=True,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
