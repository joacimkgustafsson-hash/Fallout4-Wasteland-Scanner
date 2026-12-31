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
        ('data/locations_meta.json', 'data'),
        ('data/all_map_markers.json', 'data'),
        ('data/all_poi_lore.json', 'data'),
        ('data/power_armors_and_settlements.json', 'data'),
        ('data/unmarked_secrets.json', 'data'),
        ('data/freedom_trail.json', 'data'),
        ('data/caps_stashes.json', 'data'),
        ('data/exterior_locks.json', 'data'),
        ('data/exterior_collectibles.json', 'data'),
        ('data/location_respawn_meta.json', 'data'),
        ('maps/worldmap.png', 'maps'),
        ('maps/worldmap_farharbor.png', 'maps'),
        ('maps/worldmap_nukaworld.png', 'maps'),
        ('README.md', '.'),
        ('docs/DISCLAIMER.md', 'docs'),
        ('docs/EULA.md', 'docs'),
        ('docs/PRIVACY_AND_TELEMETRY.md', 'docs'),
        ('docs/THIRD_PARTY_NOTICES.md', 'docs'),
    ],
    hiddenimports=[
        'db.collectibles_db',
        'db.faction_quests_db',
        'db.quests_db',
        'db.dungeon_advisor_db',
        'db.dungeon_floorplans_db',
        'db.overdue_books_db',
        'db.perks_db',
        'db.interior_markers_db',
        'db.door_markers_db',
        'pipboy_companion',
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
