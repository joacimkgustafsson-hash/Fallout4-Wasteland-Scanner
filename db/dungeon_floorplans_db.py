"""
Fallout 4 Dungeon Floorplans & Architectural Schematics Database.
Provides multi-level vector blueprints, room-by-room walkthroughs,
and exact coordinates for collectible loot, pump switches, elevators, and terminals.
"""

DUNGEON_FLOORPLANS = {
    "weston_water": {
        "id": "weston_water",
        "name": "Weston Water Treatment Plant",
        "cell_id": "WestonWaterTreatment01",
        "quest": "Troubled Waters (Supervisor White / Graygarden)",
        "summary": "Deep four-tiered subterranean water treatment reservoir. Initially flooded with murky irradiated water and infested with Super Mutants and Mirelurks. As you push deeper, activate the three flood pumps to drain the water and reveal the main turbine generator.",
        "levels": [
            {
                "id": "lvl_all",
                "name": "Complete Facility Overview (All 4 Levels)",
                "elevation": "Surface to -60 ft",
                "svg_viewbox": "0 0 900 600",
                "svg_content": """
                    <defs>
                      <pattern id="grid" width="30" height="30" patternUnits="userSpaceOnUse">
                        <path d="M 30 0 L 0 0 0 30" fill="none" stroke="rgba(34,255,85,0.08)" stroke-width="1"/>
                      </pattern>
                      <filter id="glow" x="-20%" y="-20%" width="140%" height="140%">
                        <feGaussianBlur stdDeviation="3" result="blur" />
                        <feComposite in="SourceGraphic" in2="blur" operator="over" />
                      </filter>
                    </defs>
                    <rect width="900" height="600" fill="#041206"/>
                    <rect width="900" height="600" fill="url(#grid)" />

                    <!-- Outer Foundation Perimeter -->
                    <rect x="50" y="40" width="800" height="520" rx="12" fill="none" stroke="rgba(34,255,85,0.3)" stroke-width="2" stroke-dasharray="6,4"/>

                    <!-- LEVEL 1: Upper Observation & Reception (Top Left) -->
                    <g id="lvl1_zone">
                      <rect x="70" y="60" width="320" height="180" rx="8" fill="rgba(34,255,85,0.06)" stroke="#22ff55" stroke-width="2.5"/>
                      <text x="85" y="88" fill="#22ff55" font-family="Consolas, monospace" font-size="14" font-weight="bold">LEVEL 1: UPPER ENTRY &amp; OBSERVATION</text>
                      
                      <!-- Elevator from surface -->
                      <rect x="85" y="110" width="70" height="70" fill="rgba(0,229,255,0.15)" stroke="#00e5ff" stroke-width="2"/>
                      <text x="92" y="145" fill="#00e5ff" font-family="Consolas, monospace" font-size="11" font-weight="bold">🚪 ELEVATOR</text>
                      <text x="96" y="160" fill="#a6f5ff" font-family="Consolas, monospace" font-size="9">From Surface</text>

                      <!-- Security / Reception Room -->
                      <rect x="180" y="110" width="90" height="90" fill="rgba(34,255,85,0.08)" stroke="#22ff55" stroke-width="1.8"/>
                      <text x="188" y="135" fill="#ffffff" font-family="Consolas, monospace" font-size="10" font-weight="bold">Security Desk</text>
                      <circle cx="225" cy="165" r="5" fill="#ffaa00"/>
                      <text x="235" y="168" fill="#ffaa00" font-family="Consolas, monospace" font-size="9">Terminal</text>

                      <!-- Observation Office & Picket Fences #2 -->
                      <rect x="290" y="110" width="85" height="110" fill="rgba(255,184,43,0.15)" stroke="#ffb82b" stroke-width="2.5" filter="url(#glow)"/>
                      <text x="296" y="132" fill="#ffb82b" font-family="Consolas, monospace" font-size="10" font-weight="bold">Observation</text>
                      <text x="304" y="146" fill="#ffe082" font-family="Consolas, monospace" font-size="9">Office</text>
                      
                      <!-- Picket Fences Star Pin -->
                      <polygon points="332,165 336,177 348,177 338,185 342,197 332,189 322,197 326,185 316,177 328,177" fill="#ffb82b" stroke="#ffffff" stroke-width="1.2"/>
                      <text x="295" y="212" fill="#ffffff" font-family="Consolas, monospace" font-size="10" font-weight="bold">⭐ Picket Fences #2</text>
                    </g>

                    <!-- CENTRAL MAIN FLOODED RESERVOIR (Massive Hall) -->
                    <g id="main_reservoir">
                      <rect x="420" y="60" width="410" height="480" rx="10" fill="rgba(0,180,216,0.12)" stroke="#00b4d8" stroke-width="2.5"/>
                      <text x="440" y="90" fill="#00e5ff" font-family="Consolas, monospace" font-size="15" font-weight="bold">💧 MAIN RESERVOIR CAVERN (Flooded Hall)</text>
                      <text x="440" y="108" fill="#90e0ef" font-family="Consolas, monospace" font-size="10">Super Mutants &amp; Mirelurk Infestation • Drained in 3 stages</text>

                      <!-- LEVEL 2: First Pump Catwalk (Top Ring) -->
                      <rect x="450" y="130" width="350" height="70" rx="6" fill="rgba(34,255,85,0.05)" stroke="#22ff55" stroke-width="1.8"/>
                      <text x="465" y="155" fill="#22ff55" font-family="Consolas, monospace" font-size="11" font-weight="bold">LEVEL 2: Upper Catwalks &amp; Pump Station #1</text>
                      
                      <!-- Pump Switch #1 Button -->
                      <circle cx="760" cy="165" r="12" fill="#ff4444" stroke="#ffffff" stroke-width="2"/>
                      <text x="756" y="169" fill="#ffffff" font-family="Consolas, monospace" font-size="11" font-weight="bold">1</text>
                      <text x="640" y="185" fill="#ff9999" font-family="Consolas, monospace" font-size="10" font-weight="bold">🔘 Flood Pump Switch #1</text>

                      <!-- LEVEL 3: Mid-Level Machinery & Corridors -->
                      <rect x="450" y="230" width="350" height="90" rx="6" fill="rgba(34,255,85,0.05)" stroke="#22ff55" stroke-width="1.8"/>
                      <text x="465" y="255" fill="#22ff55" font-family="Consolas, monospace" font-size="11" font-weight="bold">LEVEL 3: Mid-Level Pipes &amp; Pump Station #2</text>
                      <text x="465" y="272" fill="#b8ffcc" font-family="Consolas, monospace" font-size="9">Submerged Pipe Tunnels • Mirelurk Egg Clutch</text>
                      
                      <!-- Pump Switch #2 Button -->
                      <circle cx="480" cy="295" r="12" fill="#ff4444" stroke="#ffffff" stroke-width="2"/>
                      <text x="476" y="299" fill="#ffffff" font-family="Consolas, monospace" font-size="11" font-weight="bold">2</text>
                      <text x="500" y="300" fill="#ff9999" font-family="Consolas, monospace" font-size="10" font-weight="bold">🔘 Flood Pump Switch #2</text>

                      <!-- LEVEL 4: Deep Cavern Floor & Main Turbine (Bottom) -->
                      <rect x="450" y="350" width="350" height="170" rx="8" fill="rgba(34,255,85,0.08)" stroke="#22ff55" stroke-width="2.5"/>
                      <text x="465" y="375" fill="#22ff55" font-family="Consolas, monospace" font-size="12" font-weight="bold">LEVEL 4: MAIN DRAINAGE TURBINE (Deep Bottom)</text>
                      
                      <!-- Main Master Drainage Button -->
                      <circle cx="500" cy="425" r="15" fill="#ffaa00" stroke="#ffffff" stroke-width="2.5" filter="url(#glow)"/>
                      <text x="494" y="430" fill="#000000" font-family="Consolas, monospace" font-size="14" font-weight="bold">★</text>
                      <text x="525" y="425" fill="#ffcc00" font-family="Consolas, monospace" font-size="11" font-weight="bold">🔘 MAIN FLOOD CONTROL BUTTON</text>
                      <text x="525" y="440" fill="#fff3b0" font-family="Consolas, monospace" font-size="9">Empties all water &amp; completes 'Troubled Waters'!</text>

                      <!-- Generator Room & Fusion Core -->
                      <rect x="465" y="465" width="160" height="45" rx="4" fill="rgba(255,230,0,0.18)" stroke="#ffe600" stroke-width="2"/>
                      <text x="475" y="485" fill="#ffe600" font-family="Consolas, monospace" font-size="10" font-weight="bold">☢️ FUSION CORE</text>
                      <text x="475" y="498" fill="#fff7b2" font-family="Consolas, monospace" font-size="9">Basement Generator</text>

                      <!-- Quick Exit Surface Elevator -->
                      <rect x="670" y="465" width="120" height="45" rx="4" fill="rgba(0,229,255,0.15)" stroke="#00e5ff" stroke-width="2"/>
                      <text x="680" y="485" fill="#00e5ff" font-family="Consolas, monospace" font-size="10" font-weight="bold">🚪 EXIT ELEVATOR</text>
                      <text x="680" y="498" fill="#a6f5ff" font-family="Consolas, monospace" font-size="9">Straight to surface</text>
                    </g>

                    <!-- CONNECTING STAIRS & PIPE PASSAGES -->
                    <g id="passages">
                      <path d="M 390 145 L 450 145" stroke="#22ff55" stroke-width="4" stroke-dasharray="4,4"/>
                      <text x="395" y="135" fill="#22ff55" font-family="Consolas, monospace" font-size="9">Stairs Down</text>

                      <path d="M 760 200 L 760 230" stroke="#22ff55" stroke-width="4" stroke-dasharray="4,4"/>
                      <text x="768" y="218" fill="#22ff55" font-family="Consolas, monospace" font-size="9">Stairs</text>

                      <path d="M 480 320 L 480 350" stroke="#22ff55" stroke-width="4" stroke-dasharray="4,4"/>
                      <text x="488" y="338" fill="#22ff55" font-family="Consolas, monospace" font-size="9">Stairs</text>
                    </g>

                    <!-- LEGEND BOX (Bottom Left) -->
                    <g id="legend">
                      <rect x="70" y="280" width="320" height="260" rx="8" fill="rgba(6,24,12,0.85)" stroke="var(--pip-green-dim)" stroke-width="1.5"/>
                      <text x="85" y="308" fill="#22ff55" font-family="Consolas, monospace" font-size="12" font-weight="bold">📐 ARCHITECTURAL BLUEPRINT LEGEND</text>
                      
                      <circle cx="95" cy="335" r="6" fill="#ffb82b"/>
                      <text x="110" y="339" fill="#ffffff" font-family="Consolas, monospace" font-size="11">Picket Fences #2 (Observation Office filing cabinet)</text>

                      <circle cx="95" cy="365" r="6" fill="#ff4444"/>
                      <text x="110" y="369" fill="#ffffff" font-family="Consolas, monospace" font-size="11">Pump Switches 1 &amp; 2 (Drain water progressively)</text>

                      <circle cx="95" cy="395" r="6" fill="#ffaa00"/>
                      <text x="110" y="399" fill="#ffffff" font-family="Consolas, monospace" font-size="11">Main Flood Control (Empties entire cavern)</text>

                      <circle cx="95" cy="425" r="6" fill="#ffe600"/>
                      <text x="110" y="429" fill="#ffffff" font-family="Consolas, monospace" font-size="11">Fusion Core (Revealed generator at bottom)</text>

                      <circle cx="95" cy="455" r="6" fill="#00e5ff"/>
                      <text x="110" y="459" fill="#ffffff" font-family="Consolas, monospace" font-size="11">Elevators (Top entry &amp; bottom express exit)</text>

                      <rect x="85" y="480" width="290" height="48" rx="4" fill="rgba(34,255,85,0.06)" stroke="rgba(34,255,85,0.2)"/>
                      <text x="95" y="498" fill="#aaffbb" font-family="Consolas, monospace" font-size="9.5">💡 PRO TIP: Grab Picket Fences #2 on Level 1</text>
                      <text x="95" y="515" fill="#aaffbb" font-family="Consolas, monospace" font-size="9.5">BEFORE hitting the pumps, so you don't miss it!</text>
                    </g>
                """
            }
        ],
        "walkthrough_steps": [
            {
                "step": 1,
                "title": "Level 1: Entry & Collect Picket Fences #2",
                "desc": "Take the main elevator down from the surface substation. Head through the security reception room into the glass observation office overlooking the flooded turbine hall. Pick up Picket Fences #2 directly from the top of the metal filing cabinet beside the desk!"
            },
            {
                "step": 2,
                "title": "Level 2: Cross Upper Catwalk & Press Pump Switch #1",
                "desc": "Exit the observation office and walk down the metal steps onto the upper catwalk ring. Eliminate the Super Mutants and cross to the east wall. Press Flood Pump Switch #1. The water level immediately drops by 10 feet, revealing the next set of stairs."
            },
            {
                "step": 3,
                "title": "Level 3: Pipe Tunnels & Press Pump Switch #2",
                "desc": "Follow the revealed metal stairs down to the middle pipe machinery level. Watch out for Mirelurks and hatchlings. Traverse the walkway to the west side and press Flood Pump Switch #2. The water drops a further 20 feet, uncovering the deep cavern floor."
            },
            {
                "step": 4,
                "title": "Level 4: Main Flood Control, Fusion Core & Express Exit",
                "desc": "Descend the final spiral staircase to the dry concrete basin floor. Push the large central Main Flood Control Button to completely empty the facility. Enter the newly unlocked generator room to claim the Fusion Core, then take the express exit elevator directly back to the surface!"
            }
        ]
    },

    "museum_of_freedom": {
        "id": "museum_of_freedom",
        "name": "Museum of Freedom",
        "cell_id": "ConcordMuseum01",
        "quest": "When Freedom Calls (Preston Garvey / Minutemen)",
        "summary": "Historic multi-story museum in Concord where Preston Garvey and the Quincy survivors are besieged by Gristle's raiders. Contains a basement generator with a Fusion Core, a ground-floor RobCo Fun magazine, top-floor Perception Bobblehead, and rooftop T-45 Power Armor with a Minigun.",
        "levels": [
            {
                "id": "lvl_all",
                "name": "Complete Museum Layout (Basement, Floors 1-3 & Roof)",
                "elevation": "Basement to Rooftop",
                "svg_viewbox": "0 0 900 600",
                "svg_content": """
                    <defs>
                      <pattern id="mf_grid" width="30" height="30" patternUnits="userSpaceOnUse">
                        <path d="M 30 0 L 0 0 0 30" fill="none" stroke="rgba(34,255,85,0.08)" stroke-width="1"/>
                      </pattern>
                      <filter id="mf_glow" x="-20%" y="-20%" width="140%" height="140%">
                        <feGaussianBlur stdDeviation="3" result="blur" />
                        <feComposite in="SourceGraphic" in2="blur" operator="over" />
                      </filter>
                    </defs>
                    <rect width="900" height="600" fill="#041206"/>
                    <rect width="900" height="600" fill="url(#mf_grid)" />

                    <!-- Outer Museum Structure -->
                    <rect x="50" y="40" width="800" height="520" rx="10" fill="none" stroke="rgba(34,255,85,0.3)" stroke-width="2" stroke-dasharray="6,4"/>

                    <!-- BASEMENT ZONE (Bottom Left) -->
                    <g id="basement_mf">
                      <rect x="70" y="370" width="300" height="170" rx="6" fill="rgba(34,255,85,0.05)" stroke="#22ff55" stroke-width="2"/>
                      <text x="85" y="395" fill="#22ff55" font-family="Consolas, monospace" font-size="13" font-weight="bold">BASEMENT: MAINTENANCE &amp; POWER</text>
                      <path d="M 120 370 L 120 415 L 160 415" fill="none" stroke="#22ff55" stroke-width="3" stroke-dasharray="3,3"/>
                      <text x="125" y="410" fill="#a6f5ff" font-family="Consolas, monospace" font-size="9">Stairs from Floor 1</text>
                      
                      <!-- Security Gate & Generator -->
                      <rect x="170" y="415" width="180" height="105" rx="4" fill="rgba(255,230,0,0.12)" stroke="#ffe600" stroke-width="1.8"/>
                      <text x="180" y="435" fill="#ffe600" font-family="Consolas, monospace" font-size="10" font-weight="bold">🔒 Locked Security Gate (Novice)</text>
                      <circle cx="190" cy="460" r="6" fill="#ffaa00"/>
                      <text x="202" y="464" fill="#ffffff" font-family="Consolas, monospace" font-size="9">Terminal or Lockpick</text>

                      <!-- Fusion Core Pin -->
                      <rect x="250" y="455" width="85" height="50" rx="4" fill="rgba(255,230,0,0.25)" stroke="#ffe600" stroke-width="2" filter="url(#mf_glow)"/>
                      <text x="256" y="475" fill="#ffe600" font-family="Consolas, monospace" font-size="10" font-weight="bold">☢️ FUSION CORE</text>
                      <text x="258" y="492" fill="#ffffff" font-family="Consolas, monospace" font-size="8.5">Needed for Armor!</text>
                    </g>

                    <!-- FLOOR 1: ENTRANCE & ROBCO FUN (Top Left) -->
                    <g id="floor1_mf">
                      <rect x="70" y="60" width="300" height="290" rx="6" fill="rgba(34,255,85,0.06)" stroke="#22ff55" stroke-width="2"/>
                      <text x="85" y="85" fill="#22ff55" font-family="Consolas, monospace" font-size="13" font-weight="bold">FLOOR 1: LOBBY &amp; EXHIBITION</text>

                      <!-- Main Front Entry Doors -->
                      <rect x="85" y="105" width="85" height="40" fill="rgba(0,229,255,0.15)" stroke="#00e5ff" stroke-width="1.8"/>
                      <text x="92" y="125" fill="#00e5ff" font-family="Consolas, monospace" font-size="9.5" font-weight="bold">🚪 FRONT ENTRY</text>
                      <text x="92" y="138" fill="#a6f5ff" font-family="Consolas, monospace" font-size="8">Concord Street</text>

                      <!-- Central Mural Hall -->
                      <rect x="85" y="160" width="160" height="90" fill="rgba(34,255,85,0.04)" stroke="#22ff55" stroke-width="1.2"/>
                      <text x="95" y="180" fill="#22ff55" font-family="Consolas, monospace" font-size="10" font-weight="bold">Historic Mural Hallway</text>
                      <text x="95" y="195" fill="#b8ffcc" font-family="Consolas, monospace" font-size="8.5">Raider skirmish zone</text>

                      <!-- Terminal Room & RobCo Fun Magazine -->
                      <rect x="190" y="105" width="165" height="110" rx="4" fill="rgba(255,184,43,0.15)" stroke="#ffb82b" stroke-width="2" filter="url(#mf_glow)"/>
                      <text x="200" y="125" fill="#ffb82b" font-family="Consolas, monospace" font-size="10" font-weight="bold">Office / Gift Shop</text>
                      
                      <!-- Star Pin Atomic Command -->
                      <polygon points="272,145 276,157 288,157 278,165 282,177 272,169 262,177 266,165 256,157 268,157" fill="#ffb82b" stroke="#ffffff" stroke-width="1.2"/>
                      <text x="200" y="195" fill="#ffffff" font-family="Consolas, monospace" font-size="9.5" font-weight="bold">⭐ RobCo Fun</text>
                      <text x="200" y="208" fill="#ffe082" font-family="Consolas, monospace" font-size="8.5">(Atomic Command)</text>

                      <!-- Grand Staircase Up -->
                      <rect x="85" y="270" width="110" height="65" fill="rgba(34,255,85,0.08)" stroke="#22ff55" stroke-width="1.5"/>
                      <text x="95" y="295" fill="#22ff55" font-family="Consolas, monospace" font-size="9.5" font-weight="bold">Grand Stairs</text>
                      <text x="95" y="310" fill="#a6f5ff" font-family="Consolas, monospace" font-size="8.5">Up to 2nd Floor</text>
                    </g>

                    <!-- FLOOR 2 & 3: MEZZANINE & PRESTON GARVEY (Top Right) -->
                    <g id="floor3_mf">
                      <rect x="400" y="60" width="430" height="250" rx="8" fill="rgba(34,255,85,0.06)" stroke="#22ff55" stroke-width="2"/>
                      <text x="415" y="85" fill="#22ff55" font-family="Consolas, monospace" font-size="13" font-weight="bold">FLOOR 2 &amp; 3: MEZZANINE &amp; PRESTON'S OFFICE</text>

                      <!-- Broken Walkway / Diorama -->
                      <rect x="415" y="105" width="220" height="90" rx="4" fill="rgba(34,255,85,0.04)" stroke="#22ff55" stroke-width="1.2"/>
                      <text x="425" y="125" fill="#22ff55" font-family="Consolas, monospace" font-size="10" font-weight="bold">Broken Bridge &amp; Diorama</text>
                      <text x="425" y="140" fill="#ff9999" font-family="Consolas, monospace" font-size="8.5">Raider ambushes from rafters</text>

                      <!-- Preston's Barricaded Office (Level 3) -->
                      <rect x="655" y="105" width="160" height="190" rx="6" fill="rgba(255,184,43,0.15)" stroke="#ffb82b" stroke-width="2.5" filter="url(#mf_glow)"/>
                      <text x="665" y="128" fill="#ffb82b" font-family="Consolas, monospace" font-size="11" font-weight="bold">PRESTON'S ROOM</text>
                      <text x="665" y="142" fill="#ffffff" font-family="Consolas, monospace" font-size="8.5">Minutemen Survivors</text>

                      <!-- Bobblehead Pin -->
                      <polygon points="735,160 740,175 755,175 742,185 747,200 735,190 723,200 728,185 715,175 730,175" fill="#ffb82b" stroke="#ffffff" stroke-width="1.5"/>
                      <text x="668" y="222" fill="#ffffff" font-family="Consolas, monospace" font-size="10" font-weight="bold">🎯 PERCEPTION</text>
                      <text x="668" y="235" fill="#ffcc00" font-family="Consolas, monospace" font-size="9">BOBBLEHEAD</text>
                      <text x="668" y="250" fill="#ffe082" font-family="Consolas, monospace" font-size="8">On desk by terminal</text>

                      <!-- Exit to Roof Door -->
                      <rect x="415" y="210" width="120" height="50" rx="4" fill="rgba(0,229,255,0.15)" stroke="#00e5ff" stroke-width="1.8"/>
                      <text x="425" y="232" fill="#00e5ff" font-family="Consolas, monospace" font-size="9.5" font-weight="bold">🚪 DOOR TO ROOF</text>
                      <text x="425" y="247" fill="#a6f5ff" font-family="Consolas, monospace" font-size="8.5">Access to Vertibird</text>
                    </g>

                    <!-- ROOFTOP & VERTIBIRD BATTLE ARENA (Bottom Right) -->
                    <g id="roof_mf">
                      <rect x="400" y="330" width="430" height="210" rx="8" fill="rgba(196,102,255,0.10)" stroke="#c466ff" stroke-width="2.2"/>
                      <text x="415" y="355" fill="#e5b8ff" font-family="Consolas, monospace" font-size="13" font-weight="bold">ROOFTOP: CRASHED VERTIBIRD &amp; POWER ARMOR</text>

                      <!-- Vertibird Wreckage -->
                      <ellipse cx="615" cy="435" rx="140" ry="55" fill="rgba(196,102,255,0.12)" stroke="#c466ff" stroke-width="1.8" stroke-dasharray="4,4"/>
                      <text x="560" y="420" fill="#e5b8ff" font-family="Consolas, monospace" font-size="11" font-weight="bold">Military Vertibird Wreck</text>

                      <!-- T-45 Power Armor Station -->
                      <rect x="495" y="435" width="115" height="55" rx="5" fill="rgba(196,102,255,0.25)" stroke="#e5b8ff" stroke-width="2" filter="url(#mf_glow)"/>
                      <text x="502" y="455" fill="#ffffff" font-family="Consolas, monospace" font-size="10" font-weight="bold">🛡️ T-45 ARMOR</text>
                      <text x="502" y="470" fill="#e5b8ff" font-family="Consolas, monospace" font-size="8.5">Insert Fusion Core!</text>

                      <!-- Minigun Weapon -->
                      <rect x="625" y="435" width="105" height="55" rx="5" fill="rgba(255,170,0,0.25)" stroke="#ffaa00" stroke-width="2"/>
                      <text x="632" y="455" fill="#ffffff" font-family="Consolas, monospace" font-size="10" font-weight="bold">💥 MINIGUN</text>
                      <text x="632" y="470" fill="#ffd580" font-family="Consolas, monospace" font-size="8.5">Looted from door</text>

                      <!-- Street Overlook -->
                      <path d="M 415 510 L 815 510" stroke="rgba(255,92,92,0.8)" stroke-width="2" stroke-dasharray="5,3"/>
                      <text x="425" y="528" fill="#ff9e9e" font-family="Consolas, monospace" font-size="9">Overlook ledge: Fire down at Gristle &amp; the Concord Deathclaw!</text>
                    </g>
                """
            }
        ],
        "walkthrough_steps": [
            {
                "step": 1,
                "title": "Ground Floor & Basement Fusion Core",
                "desc": "Enter through the front doors. Head downstairs into the maintenance basement and pick the Novice security cage (or hack terminal) to claim the Fusion Core from the yellow generator."
            },
            {
                "step": 2,
                "title": "Lobby: RobCo Fun (Atomic Command)",
                "desc": "Return to the ground floor. In the small terminal room / gift shop next to the main entry hallway, pick up the RobCo Fun magazine off the desk."
            },
            {
                "step": 3,
                "title": "Top Floor: Meet Preston & Perception Bobblehead",
                "desc": "Fight your way up the grand staircase and cross the broken mezzanine to the top floor. Speak with Preston Garvey in the barricaded room and grab the Perception Bobblehead from the small wooden table next to the broken terminal."
            },
            {
                "step": 4,
                "title": "Roof: T-45 Power Armor, Minigun & Deathclaw",
                "desc": "Exit through the rooftop door. Insert the Fusion Core into the T-45 Power Armor suit, rip the Minigun from the crashed Vertibird, and jump down or snipe Gristle and the Concord Deathclaw from above!"
            }
        ]
    },

    "corvega_assembly_plant": {
        "id": "corvega_assembly_plant",
        "name": "Corvega Assembly Plant",
        "cell_id": "CorvegaAssembly01",
        "quest": "The First Step (Tenpines Bluff / Minutemen)",
        "summary": "Vast automotive manufacturing labyrinth in Lexington taken over by Jared's raiders. Contains the Repair Bobblehead on the high exterior roof sphere, Grognak the Barbarian #2 on Jared's desk, and a Fusion Core in the lower engine basement.",
        "levels": [
            {
                "id": "lvl_all",
                "name": "Full Assembly Plant (Factory Floor, Jared's Office & High Roof)",
                "elevation": "Basement to High Catwalks",
                "svg_viewbox": "0 0 900 600",
                "svg_content": """
                    <defs>
                      <pattern id="cg_grid" width="30" height="30" patternUnits="userSpaceOnUse">
                        <path d="M 30 0 L 0 0 0 30" fill="none" stroke="rgba(34,255,85,0.08)" stroke-width="1"/>
                      </pattern>
                      <filter id="cg_glow" x="-20%" y="-20%" width="140%" height="140%">
                        <feGaussianBlur stdDeviation="3" result="blur" />
                        <feComposite in="SourceGraphic" in2="blur" operator="over" />
                      </filter>
                    </defs>
                    <rect width="900" height="600" fill="#041206"/>
                    <rect width="900" height="600" fill="url(#cg_grid)" />

                    <!-- Outer Factory Envelope -->
                    <rect x="50" y="40" width="800" height="520" rx="10" fill="none" stroke="rgba(34,255,85,0.3)" stroke-width="2" stroke-dasharray="6,4"/>

                    <!-- HIGH EXTERIOR ROOF (Top Left) -->
                    <g id="roof_corvega">
                      <rect x="70" y="60" width="350" height="210" rx="8" fill="rgba(0,229,255,0.06)" stroke="#00e5ff" stroke-width="2"/>
                      <text x="85" y="85" fill="#00e5ff" font-family="Consolas, monospace" font-size="13" font-weight="bold">EXTERIOR ROOF: BLUE CATWALKS &amp; SPHERE</text>

                      <!-- Blue Spherical Corvega Globe -->
                      <circle cx="280" cy="165" r="50" fill="rgba(0,180,216,0.15)" stroke="#00b4d8" stroke-width="2.5"/>
                      <text x="245" y="160" fill="#90e0ef" font-family="Consolas, monospace" font-size="9.5" font-weight="bold">Corvega Globe</text>
                      <text x="252" y="174" fill="#a6f5ff" font-family="Consolas, monospace" font-size="8">Sphere Walkway</text>

                      <!-- Repair Bobblehead Pin at catwalk tip -->
                      <polygon points="340,150 345,165 360,165 347,175 352,190 340,180 328,190 333,175 320,165 335,165" fill="#ffb82b" stroke="#ffffff" stroke-width="1.5" filter="url(#cg_glow)"/>
                      <text x="270" y="225" fill="#ffffff" font-family="Consolas, monospace" font-size="10.5" font-weight="bold">🎯 REPAIR BOBBLEHEAD</text>
                      <text x="270" y="240" fill="#ffe082" font-family="Consolas, monospace" font-size="8.5">On outermost catwalk tip!</text>

                      <!-- Blue Gantries -->
                      <path d="M 85 165 L 230 165" stroke="#00e5ff" stroke-width="3" stroke-dasharray="4,4"/>
                      <text x="95" y="155" fill="#00e5ff" font-family="Consolas, monospace" font-size="9">Blue Stairs from Ground</text>
                    </g>

                    <!-- JARED'S SUSPENDED OFFICE (Top Right) -->
                    <g id="office_corvega">
                      <rect x="450" y="60" width="380" height="210" rx="8" fill="rgba(255,184,43,0.12)" stroke="#ffb82b" stroke-width="2.5" filter="url(#cg_glow)"/>
                      <text x="465" y="85" fill="#ffb82b" font-family="Consolas, monospace" font-size="13" font-weight="bold">JARED'S SUPERVISOR COMMAND OFFICE</text>
                      <text x="465" y="102" fill="#ffe8b3" font-family="Consolas, monospace" font-size="9">Suspended high above the factory assembly floor</text>

                      <!-- Boss Jared marker -->
                      <circle cx="530" cy="150" r="14" fill="#ff4444" stroke="#ffffff" stroke-width="2"/>
                      <text x="525" y="154" fill="#ffffff" font-family="Consolas, monospace" font-size="10" font-weight="bold">☠️</text>
                      <text x="555" y="150" fill="#ff9999" font-family="Consolas, monospace" font-size="10.5" font-weight="bold">Raider Boss Jared</text>
                      <text x="555" y="165" fill="#ffffff" font-family="Consolas, monospace" font-size="8.5">Target for 'The First Step'</text>

                      <!-- Grognak Magazine Pin -->
                      <polygon points="720,135 724,147 736,147 726,155 730,167 720,159 710,167 714,155 704,147 716,147" fill="#ffb82b" stroke="#ffffff" stroke-width="1.2"/>
                      <text x="650" y="195" fill="#ffffff" font-family="Consolas, monospace" font-size="10" font-weight="bold">⭐ Grognak the Barbarian #2</text>
                      <text x="650" y="210" fill="#ffe082" font-family="Consolas, monospace" font-size="8.5">On desk beside computer terminal</text>
                    </g>

                    <!-- MAIN ASSEMBLY HALL (Bottom Left) -->
                    <g id="main_assembly">
                      <rect x="70" y="295" width="450" height="245" rx="8" fill="rgba(34,255,85,0.06)" stroke="#22ff55" stroke-width="2"/>
                      <text x="85" y="320" fill="#22ff55" font-family="Consolas, monospace" font-size="13" font-weight="bold">MAIN AUTOMOTIVE ASSEMBLY FLOOR</text>

                      <!-- Assembly Line Conveyor -->
                      <rect x="90" y="340" width="310" height="40" rx="4" fill="rgba(34,255,85,0.04)" stroke="#22ff55" stroke-width="1.5"/>
                      <text x="100" y="365" fill="#22ff55" font-family="Consolas, monospace" font-size="10">Automated Vehicle Chassis Conveyor</text>

                      <!-- Stamping Presses & Gantries -->
                      <rect x="90" y="400" width="140" height="60" fill="rgba(34,255,85,0.04)" stroke="#22ff55" stroke-width="1"/>
                      <text x="100" y="435" fill="#b8ffcc" font-family="Consolas, monospace" font-size="9">Overhead Crane Track</text>

                      <rect x="250" y="400" width="150" height="60" fill="rgba(34,255,85,0.04)" stroke="#22ff55" stroke-width="1"/>
                      <text x="260" y="435" fill="#b8ffcc" font-family="Consolas, monospace" font-size="9">Gantry Turrets &amp; Barricades</text>

                      <text x="90" y="505" fill="#ffaa00" font-family="Consolas, monospace" font-size="9.5">💡 Multiple turret terminals: Hack to turn turrets against raiders!</text>
                    </g>

                    <!-- BASEMENT ENGINE ROOM & FUSION CORE (Bottom Right) -->
                    <g id="basement_corvega">
                      <rect x="545" y="295" width="285" height="245" rx="8" fill="rgba(255,230,0,0.08)" stroke="#ffe600" stroke-width="2"/>
                      <text x="560" y="320" fill="#ffe600" font-family="Consolas, monospace" font-size="13" font-weight="bold">LOWER ENGINE LAB / PITS</text>
                      
                      <!-- Stairs Down -->
                      <path d="M 520 380 L 565 380" stroke="#22ff55" stroke-width="3" stroke-dasharray="3,3"/>
                      <text x="500" y="370" fill="#22ff55" font-family="Consolas, monospace" font-size="8.5">Stairs</text>

                      <!-- Fusion Core Generator -->
                      <rect x="580" y="360" width="160" height="75" rx="6" fill="rgba(255,230,0,0.22)" stroke="#ffe600" stroke-width="2" filter="url(#cg_glow)"/>
                      <text x="592" y="390" fill="#ffe600" font-family="Consolas, monospace" font-size="11" font-weight="bold">☢️ FUSION CORE</text>
                      <text x="592" y="408" fill="#fff7b2" font-family="Consolas, monospace" font-size="9">In basement generator</text>

                      <!-- Company Floor Safe -->
                      <rect x="580" y="455" width="160" height="50" rx="4" fill="rgba(34,255,85,0.08)" stroke="#22ff55" stroke-width="1.5"/>
                      <text x="592" y="480" fill="#ffffff" font-family="Consolas, monospace" font-size="9.5" font-weight="bold">🔒 Master Locked Safe</text>
                      <text x="592" y="495" fill="#aaffbb" font-family="Consolas, monospace" font-size="8.5">Key in supervisor office</text>
                    </g>
                """
            }
        ],
        "walkthrough_steps": [
            {
                "step": 1,
                "title": "Roof: Repair Bobblehead on Blue Sphere",
                "desc": "Before diving inside, climb the external blue gantry stairs on the exterior roof. Follow the catwalk all the way to the blue Corvega globe sphere. The Repair Bobblehead rests right on the catwalk tip (+10% Fusion Core duration!)."
            },
            {
                "step": 2,
                "title": "Enter Assembly Hall via Roof Trapdoor",
                "desc": "Drop through the rooftop entrance down onto the high gantry catwalks inside the factory. Use the height advantage to snipe raiders along the conveyor line below."
            },
            {
                "step": 3,
                "title": "Clear Jared's Office & Grognak Magazine #2",
                "desc": "Advance across the elevated gantry to Jared's supervisor office. Eliminate Raider boss Jared, then pick up Grognak the Barbarian #2 from the desk beside his computer terminal."
            },
            {
                "step": 4,
                "title": "Basement Engine Lab: Fusion Core",
                "desc": "Descend the stairs to the lower maintenance pits beneath the assembly lines. Harvest the Fusion Core from the yellow generator and loot the floor safe before heading out."
            }
        ]
    },

    "beantown_brewery": {
        "id": "beantown_brewery",
        "name": "Beantown Brewery",
        "cell_id": "BeantownBrewery01",
        "quest": "Confidence Man (Travis & Vadim) / Raider Outpost",
        "summary": "Riverside industrial brewery taken over by Tower Tom and his raiders. Contains giant fermenting vats, suspended metal bridge offices, Picket Fences #1 on Tower Tom's desk, and the unique Gwinnett Stout Holotape recipe in the cellar.",
        "levels": [
            {
                "id": "lvl_all",
                "name": "Brewery Floor, Suspended Office & Maturation Cellar",
                "elevation": "Basement to High Catwalks",
                "svg_viewbox": "0 0 900 600",
                "svg_content": """
                    <defs>
                      <pattern id="bb_grid" width="30" height="30" patternUnits="userSpaceOnUse">
                        <path d="M 30 0 L 0 0 0 30" fill="none" stroke="rgba(34,255,85,0.08)" stroke-width="1"/>
                      </pattern>
                      <filter id="bb_glow" x="-20%" y="-20%" width="140%" height="140%">
                        <feGaussianBlur stdDeviation="3" result="blur" />
                        <feComposite in="SourceGraphic" in2="blur" operator="over" />
                      </filter>
                    </defs>
                    <rect width="900" height="600" fill="#041206"/>
                    <rect width="900" height="600" fill="url(#bb_grid)" />

                    <!-- Outer Foundation -->
                    <rect x="50" y="40" width="800" height="520" rx="10" fill="none" stroke="rgba(34,255,85,0.3)" stroke-width="2" stroke-dasharray="6,4"/>

                    <!-- ENTRY LOADING BAY (Left) -->
                    <g id="loading_bb">
                      <rect x="70" y="60" width="220" height="230" rx="6" fill="rgba(34,255,85,0.06)" stroke="#22ff55" stroke-width="2"/>
                      <text x="85" y="85" fill="#22ff55" font-family="Consolas, monospace" font-size="12" font-weight="bold">ENTRY &amp; LOADING BAY</text>
                      
                      <!-- Entrance Door -->
                      <rect x="85" y="105" width="90" height="40" fill="rgba(0,229,255,0.15)" stroke="#00e5ff" stroke-width="1.5"/>
                      <text x="92" y="128" fill="#00e5ff" font-family="Consolas, monospace" font-size="9" font-weight="bold">🚪 FRONT ENTRY</text>

                      <!-- Tripwires / Gas Cans -->
                      <rect x="85" y="170" width="180" height="50" fill="rgba(255,92,92,0.12)" stroke="#ff5c5c" stroke-width="1.5"/>
                      <text x="95" y="190" fill="#ff5c5c" font-family="Consolas, monospace" font-size="9.5" font-weight="bold">⚠️ TRIPWIRE TRAPS</text>
                      <text x="95" y="205" fill="#ffb8b8" font-family="Consolas, monospace" font-size="8">Gas canister fire trap</text>
                    </g>

                    <!-- CENTRAL BREWERY VAT HALL (Center) -->
                    <g id="vats_bb">
                      <rect x="315" y="60" width="515" height="280" rx="8" fill="rgba(34,255,85,0.05)" stroke="#22ff55" stroke-width="2"/>
                      <text x="330" y="85" fill="#22ff55" font-family="Consolas, monospace" font-size="13" font-weight="bold">FERMENTATION VATS &amp; SUSPENDED OFFICE</text>

                      <!-- Giant Brewing Vats -->
                      <circle cx="390" cy="180" r="45" fill="rgba(34,255,85,0.08)" stroke="#22ff55" stroke-width="2"/>
                      <text x="365" y="184" fill="#aaffbb" font-family="Consolas, monospace" font-size="10">Vat 1</text>

                      <circle cx="750" cy="180" r="45" fill="rgba(34,255,85,0.08)" stroke="#22ff55" stroke-width="2"/>
                      <text x="725" y="184" fill="#aaffbb" font-family="Consolas, monospace" font-size="10">Vat 2</text>

                      <!-- Suspended Metal Office Bridge between vats -->
                      <rect x="470" y="130" width="220" height="110" rx="6" fill="rgba(255,184,43,0.18)" stroke="#ffb82b" stroke-width="2.5" filter="url(#bb_glow)"/>
                      <text x="480" y="152" fill="#ffb82b" font-family="Consolas, monospace" font-size="11" font-weight="bold">TOWER TOM'S OFFICE</text>
                      <text x="480" y="167" fill="#ffe082" font-family="Consolas, monospace" font-size="8.5">Suspended above fermentation floor</text>

                      <!-- Boss Tower Tom -->
                      <circle cx="510" cy="195" r="10" fill="#ff4444" stroke="#ffffff" stroke-width="1.5"/>
                      <text x="506" y="198" fill="#ffffff" font-family="Consolas, monospace" font-size="8.5">☠️</text>
                      <text x="525" y="198" fill="#ff9999" font-family="Consolas, monospace" font-size="9" font-weight="bold">Tower Tom</text>

                      <!-- Picket Fences Star Pin -->
                      <polygon points="650,175 654,187 666,187 656,195 660,207 650,199 640,207 644,195 634,187 646,187" fill="#ffb82b" stroke="#ffffff" stroke-width="1.2"/>
                      <text x="585" y="225" fill="#ffffff" font-family="Consolas, monospace" font-size="9.5" font-weight="bold">⭐ Picket Fences #1</text>
                      <text x="585" y="238" fill="#ffe082" font-family="Consolas, monospace" font-size="8.5">On floor by desk!</text>
                    </g>

                    <!-- BASEMENT DISTILLERY & CELLAR (Bottom) -->
                    <g id="cellar_bb">
                      <rect x="70" y="360" width="760" height="180" rx="8" fill="rgba(0,229,255,0.06)" stroke="#00e5ff" stroke-width="2"/>
                      <text x="85" y="385" fill="#00e5ff" font-family="Consolas, monospace" font-size="13" font-weight="bold">BASEMENT MATURATION CELLAR &amp; HOLDING CAGES</text>

                      <!-- Vadim's Holding Cell (Confidence Man) -->
                      <rect x="95" y="410" width="200" height="90" rx="4" fill="rgba(196,102,255,0.12)" stroke="#c466ff" stroke-width="1.5"/>
                      <text x="105" y="435" fill="#e5b8ff" font-family="Consolas, monospace" font-size="10" font-weight="bold">🔒 Vadim's Hostage Cage</text>
                      <text x="105" y="452" fill="#ffffff" font-family="Consolas, monospace" font-size="8.5">'Confidence Man' Quest</text>

                      <!-- Recipe & Liquor Cache -->
                      <rect x="330" y="410" width="240" height="90" rx="4" fill="rgba(34,255,85,0.08)" stroke="#22ff55" stroke-width="1.5"/>
                      <text x="340" y="435" fill="#22ff55" font-family="Consolas, monospace" font-size="10" font-weight="bold">🍺 Gwinnett Recipe Terminal</text>
                      <text x="340" y="452" fill="#ffffff" font-family="Consolas, monospace" font-size="8.5">Gwinnett Stout Holotape recipe</text>

                      <!-- Steamer Trunk -->
                      <rect x="610" y="410" width="190" height="90" rx="4" fill="rgba(255,184,43,0.12)" stroke="#ffb82b" stroke-width="1.5"/>
                      <text x="620" y="435" fill="#ffb82b" font-family="Consolas, monospace" font-size="10" font-weight="bold">🧰 Raider Steamer Trunk</text>
                      <text x="620" y="452" fill="#ffffff" font-family="Consolas, monospace" font-size="8.5">Ammo, caps, and weapon mods</text>
                    </g>
                """
            }
        ],
        "walkthrough_steps": [
            {
                "step": 1,
                "title": "Disarm Entrance Tripwires",
                "desc": "Enter the brewery loading bay crouched. Look down to disarm the tripwires wired to overhead flammable gas canisters."
            },
            {
                "step": 2,
                "title": "Cross Fermenting Vat Catwalks",
                "desc": "Push into the cavernous brewing hall. Eliminate raiders throwing molotovs from the catwalks connecting the giant fermentation tanks."
            },
            {
                "step": 3,
                "title": "Tower Tom & Picket Fences #1",
                "desc": "Take the metal ramp into the suspended central foreman's office. Take down Tower Tom and pick up Picket Fences #1 directly from the floor beside the desk!"
            },
            {
                "step": 4,
                "title": "Cellar: Rescue Vadim & Gwinnett Recipe",
                "desc": "Head down into the basement cellar to rescue Vadim Bobrov (if on 'Confidence Man') and hack the brewing terminal for the rare Gwinnett Stout Holotape recipe."
            }
        ]
    },

    "super_duper_mart": {
        "id": "super_duper_mart",
        "name": "Super Duper Mart",
        "cell_id": "LexingtonSuperDuperMart01",
        "quest": "Exploration / Railroad Dead Drop / Ghoul Purge",
        "summary": "Large suburban supermarket in Lexington infested by dozens of dormant feral ghouls. Features grocery aisles, a locked pharmacy with Tales of a Junktown Jerky Vendor #4, Milton the Protectron, and a rear loading bay with a Fusion Core.",
        "levels": [
            {
                "id": "lvl_all",
                "name": "Supermarket Floor, Pharmacy & Back Loading Dock",
                "elevation": "Ground Floor & Backroom",
                "svg_viewbox": "0 0 900 600",
                "svg_content": """
                    <defs>
                      <pattern id="sd_grid" width="30" height="30" patternUnits="userSpaceOnUse">
                        <path d="M 30 0 L 0 0 0 30" fill="none" stroke="rgba(34,255,85,0.08)" stroke-width="1"/>
                      </pattern>
                      <filter id="sd_glow" x="-20%" y="-20%" width="140%" height="140%">
                        <feGaussianBlur stdDeviation="3" result="blur" />
                        <feComposite in="SourceGraphic" in2="blur" operator="over" />
                      </filter>
                    </defs>
                    <rect width="900" height="600" fill="#041206"/>
                    <rect width="900" height="600" fill="url(#sd_grid)" />

                    <!-- Outer Supermarket Perimeter -->
                    <rect x="50" y="40" width="800" height="520" rx="10" fill="none" stroke="rgba(34,255,85,0.3)" stroke-width="2" stroke-dasharray="6,4"/>

                    <!-- MAIN SHOPPING AISLES (Center-Left) -->
                    <g id="aisles_sd">
                      <rect x="70" y="60" width="450" height="320" rx="8" fill="rgba(34,255,85,0.05)" stroke="#22ff55" stroke-width="2"/>
                      <text x="85" y="88" fill="#22ff55" font-family="Consolas, monospace" font-size="13" font-weight="bold">MAIN GROCERY AISLES &amp; CHECKOUT LANES</text>

                      <!-- Entry Sliding Doors -->
                      <rect x="85" y="110" width="110" height="40" fill="rgba(0,229,255,0.15)" stroke="#00e5ff" stroke-width="1.8"/>
                      <text x="92" y="132" fill="#00e5ff" font-family="Consolas, monospace" font-size="9" font-weight="bold">🚪 FRONT DOORS</text>
                      <text x="92" y="145" fill="#a6f5ff" font-family="Consolas, monospace" font-size="8">Lexington Square</text>

                      <!-- Shelving Aisles -->
                      <rect x="85" y="180" width="300" height="25" rx="3" fill="rgba(34,255,85,0.04)" stroke="#22ff55" stroke-width="1.2"/>
                      <text x="95" y="196" fill="#b8ffcc" font-family="Consolas, monospace" font-size="9">Aisle 1: Canned food &amp; scrap</text>

                      <rect x="85" y="225" width="300" height="25" rx="3" fill="rgba(34,255,85,0.04)" stroke="#22ff55" stroke-width="1.2"/>
                      <text x="95" y="241" fill="#b8ffcc" font-family="Consolas, monospace" font-size="9">Aisle 2: Overturned carts &amp; ghouls</text>

                      <rect x="85" y="270" width="300" height="25" rx="3" fill="rgba(34,255,85,0.04)" stroke="#22ff55" stroke-width="1.2"/>
                      <text x="95" y="286" fill="#b8ffcc" font-family="Consolas, monospace" font-size="9">Aisle 3: Detergents &amp; ammo boxes</text>

                      <text x="85" y="340" fill="#ff5c5c" font-family="Consolas, monospace" font-size="9.5">⚠️ Dormant Feral Ghouls: Sprinting awakens swarms of 10+ ghouls!</text>
                    </g>

                    <!-- PHARMACY COUNTER (Top Right) -->
                    <g id="pharmacy_sd">
                      <rect x="545" y="60" width="285" height="200" rx="8" fill="rgba(255,184,43,0.15)" stroke="#ffb82b" stroke-width="2.5" filter="url(#sd_glow)"/>
                      <text x="560" y="85" fill="#ffb82b" font-family="Consolas, monospace" font-size="12" font-weight="bold">NORTHWEST PHARMACY</text>
                      
                      <!-- Counter & Magazine Rack -->
                      <rect x="560" y="105" width="150" height="40" fill="rgba(255,184,43,0.12)" stroke="#ffb82b" stroke-width="1.5"/>
                      <text x="570" y="128" fill="#ffe082" font-family="Consolas, monospace" font-size="9.5" font-weight="bold">Prescription Counter</text>

                      <!-- Magazine Star Pin -->
                      <polygon points="775,120 779,132 791,132 781,140 785,152 775,144 765,152 769,140 759,132 771,132" fill="#ffb82b" stroke="#ffffff" stroke-width="1.5"/>
                      <text x="560" y="172" fill="#ffffff" font-family="Consolas, monospace" font-size="10" font-weight="bold">⭐ Tales of a Junktown Jerky #4</text>
                      <text x="560" y="187" fill="#ffe082" font-family="Consolas, monospace" font-size="8.5">On wire magazine rack beside register!</text>
                    </g>

                    <!-- EMPLOYEE BREAK ROOM & PROTECTRON (Bottom Left) -->
                    <g id="staff_sd">
                      <rect x="70" y="405" width="370" height="135" rx="6" fill="rgba(34,255,85,0.06)" stroke="#22ff55" stroke-width="1.8"/>
                      <text x="85" y="430" fill="#22ff55" font-family="Consolas, monospace" font-size="12" font-weight="bold">STAFF BREAK ROOM &amp; SECURITY</text>

                      <!-- Milton Protectron Pod -->
                      <circle cx="120" cy="475" r="16" fill="#00e5ff" stroke="#ffffff" stroke-width="2"/>
                      <text x="115" y="480" fill="#031004" font-family="Consolas, monospace" font-size="11" font-weight="bold">🤖</text>
                      <text x="145" y="472" fill="#00e5ff" font-family="Consolas, monospace" font-size="10" font-weight="bold">Milton the Protectron</text>
                      <text x="145" y="488" fill="#a6f5ff" font-family="Consolas, monospace" font-size="8.5">Terminal in office: Set to 'Subway Steward'</text>
                    </g>

                    <!-- REAR LOADING BAY & FUSION CORE (Bottom Right) -->
                    <g id="loading_sd">
                      <rect x="465" y="280" width="365" height="260" rx="8" fill="rgba(255,230,0,0.08)" stroke="#ffe600" stroke-width="2"/>
                      <text x="480" y="305" fill="#ffe600" font-family="Consolas, monospace" font-size="13" font-weight="bold">BACK LOADING DOCK &amp; POWER ROOM</text>

                      <!-- Fusion Core Generator -->
                      <rect x="480" y="330" width="160" height="70" rx="5" fill="rgba(255,230,0,0.22)" stroke="#ffe600" stroke-width="2" filter="url(#sd_glow)"/>
                      <text x="492" y="358" fill="#ffe600" font-family="Consolas, monospace" font-size="11" font-weight="bold">☢️ FUSION CORE</text>
                      <text x="492" y="375" fill="#fff7b2" font-family="Consolas, monospace" font-size="9">In backup generator</text>

                      <!-- Locked Wall Safe -->
                      <rect x="660" y="330" width="150" height="70" rx="5" fill="rgba(34,255,85,0.08)" stroke="#22ff55" stroke-width="1.5"/>
                      <text x="670" y="358" fill="#ffffff" font-family="Consolas, monospace" font-size="10" font-weight="bold">🔒 Master Wall Safe</text>
                      <text x="670" y="375" fill="#aaffbb" font-family="Consolas, monospace" font-size="8.5">Key in pharmacy desk</text>
                    </g>
                """
            }
        ],
        "walkthrough_steps": [
            {
                "step": 1,
                "title": "Sneak Through Checkout Aisles",
                "desc": "Enter the store crouched. Do not sprint or shoot unsilenced weapons, as dozens of feral ghouls are sleeping on the floor and in ventilation shafts."
            },
            {
                "step": 2,
                "title": "Northwest Pharmacy: Tales of a Junktown Jerky #4",
                "desc": "Advance to the pharmacy counter in the rear northwest corner. Look on the wire magazine display spinner right beside the cash register to grab Tales of a Junktown Jerky Vendor #4!"
            },
            {
                "step": 3,
                "title": "Activate Milton the Protectron",
                "desc": "Access the employee office terminal. Activate Milton the Protectron and set his personality to 'Subway Steward' to wipe out the remaining ghoul hordes for you."
            },
            {
                "step": 4,
                "title": "Back Loading Dock: Fusion Core & Master Safe",
                "desc": "Unlock the staff door into the back loading bay. Harvest the Fusion Core from the industrial generator and crack the Master wall safe."
            }
        ]
    },

    "hubris_comics": {
        "id": "hubris_comics",
        "name": "Hubris Comics",
        "cell_id": "HubrisComics01",
        "quest": "The Silver Shroud (Kent Connolly / Goodneighbor)",
        "summary": "Four-story comic publishing and television broadcast headquarters in Boston. Infested with feral ghouls. Contains Unstoppables #1, Grognak's Axe, the wearable Grognak Costume, the Silver Shroud armor with prop SMG, and Astoundingly Awesome Tales #12.",
        "levels": [
            {
                "id": "lvl_all",
                "name": "All 4 Floors: Retail Shop, Offices, Wardrobe & Studio",
                "elevation": "Floors 1 to 4",
                "svg_viewbox": "0 0 900 600",
                "svg_content": """
                    <defs>
                      <pattern id="hc_grid" width="30" height="30" patternUnits="userSpaceOnUse">
                        <path d="M 30 0 L 0 0 0 30" fill="none" stroke="rgba(34,255,85,0.08)" stroke-width="1"/>
                      </pattern>
                      <filter id="hc_glow" x="-20%" y="-20%" width="140%" height="140%">
                        <feGaussianBlur stdDeviation="3" result="blur" />
                        <feComposite in="SourceGraphic" in2="blur" operator="over" />
                      </filter>
                    </defs>
                    <rect width="900" height="600" fill="#041206"/>
                    <rect width="900" height="600" fill="url(#hc_grid)" />

                    <!-- Outer Foundation -->
                    <rect x="50" y="40" width="800" height="520" rx="10" fill="none" stroke="rgba(34,255,85,0.3)" stroke-width="2" stroke-dasharray="6,4"/>

                    <!-- FLOOR 1: COMIC SHOP (Top Left) -->
                    <g id="fl1_hc">
                      <rect x="70" y="60" width="360" height="230" rx="8" fill="rgba(34,255,85,0.06)" stroke="#22ff55" stroke-width="2"/>
                      <text x="85" y="85" fill="#22ff55" font-family="Consolas, monospace" font-size="13" font-weight="bold">FLOOR 1: COMIC RETAIL SHOP</text>

                      <!-- Checkout Register -->
                      <rect x="85" y="105" width="160" height="60" rx="4" fill="rgba(255,184,43,0.15)" stroke="#ffb82b" stroke-width="2" filter="url(#hc_glow)"/>
                      <text x="95" y="125" fill="#ffb82b" font-family="Consolas, monospace" font-size="10" font-weight="bold">Front Cash Counter</text>
                      
                      <!-- Unstoppables Star Pin -->
                      <polygon points="215,120 219,132 231,132 221,140 225,152 215,144 205,152 209,140 199,132 211,132" fill="#ffb82b" stroke="#ffffff" stroke-width="1.2"/>
                      <text x="95" y="152" fill="#ffffff" font-family="Consolas, monospace" font-size="9" font-weight="bold">⭐ Unstoppables #1</text>

                      <!-- Grognak's Axe Case -->
                      <rect x="85" y="180" width="220" height="65" rx="4" fill="rgba(255,230,0,0.18)" stroke="#ffe600" stroke-width="2" filter="url(#hc_glow)"/>
                      <text x="95" y="202" fill="#ffe600" font-family="Consolas, monospace" font-size="10.5" font-weight="bold">🪓 GROGNAK'S AXE</text>
                      <text x="95" y="217" fill="#ffffff" font-family="Consolas, monospace" font-size="8.5">In locked glass display case (Advanced)</text>
                      <text x="95" y="230" fill="#aaffbb" font-family="Consolas, monospace" font-size="8">High stagger &amp; bleed melee weapon!</text>
                    </g>

                    <!-- FLOOR 2: EDITORIAL & COMIC WRITERS (Bottom Left) -->
                    <g id="fl2_hc">
                      <rect x="70" y="315" width="360" height="225" rx="8" fill="rgba(34,255,85,0.05)" stroke="#22ff55" stroke-width="1.8"/>
                      <text x="85" y="340" fill="#22ff55" font-family="Consolas, monospace" font-size="13" font-weight="bold">FLOOR 2: EDITORIAL OFFICE &amp; CUBICLES</text>
                      
                      <!-- Writer Desks -->
                      <rect x="85" y="365" width="140" height="65" fill="rgba(34,255,85,0.04)" stroke="#22ff55" stroke-width="1"/>
                      <text x="95" y="390" fill="#b8ffcc" font-family="Consolas, monospace" font-size="9">Scriptwriter Desks</text>
                      <text x="95" y="405" fill="#aaffbb" font-family="Consolas, monospace" font-size="8">Loot desk drawers</text>

                      <!-- Terminal -->
                      <rect x="250" y="365" width="160" height="65" fill="rgba(34,255,85,0.06)" stroke="#22ff55" stroke-width="1.2"/>
                      <text x="260" y="390" fill="#ffffff" font-family="Consolas, monospace" font-size="9.5" font-weight="bold">Production Terminal</text>
                      <text x="260" y="405" fill="#b8ffcc" font-family="Consolas, monospace" font-size="8">Silver Shroud draft lore</text>

                      <!-- Wooden Stairs Up -->
                      <path d="M 370 450 L 415 450" stroke="#22ff55" stroke-width="3" stroke-dasharray="3,3"/>
                      <text x="360" y="440" fill="#22ff55" font-family="Consolas, monospace" font-size="8.5">Stairs Up</text>
                    </g>

                    <!-- FLOOR 3: WARDROBE & GROGNAK COSTUME (Top Right) -->
                    <g id="fl3_hc">
                      <rect x="460" y="60" width="370" height="230" rx="8" fill="rgba(196,102,255,0.12)" stroke="#c466ff" stroke-width="2"/>
                      <text x="475" y="85" fill="#e5b8ff" font-family="Consolas, monospace" font-size="13" font-weight="bold">FLOOR 3: WARDROBE &amp; PROP STORAGE</text>

                      <!-- Grognak Costume Shelf -->
                      <rect x="475" y="110" width="230" height="75" rx="5" fill="rgba(196,102,255,0.22)" stroke="#e5b8ff" stroke-width="2" filter="url(#hc_glow)"/>
                      <text x="485" y="135" fill="#ffffff" font-family="Consolas, monospace" font-size="11" font-weight="bold">🥋 GROGNAK COSTUME</text>
                      <text x="485" y="152" fill="#e5b8ff" font-family="Consolas, monospace" font-size="9">In open metal wardrobe unit</text>
                      <text x="485" y="167" fill="#ffe082" font-family="Consolas, monospace" font-size="8.5">+2 Strength &amp; +20% Melee Damage!</text>
                    </g>

                    <!-- FLOOR 4: SOUND STAGE & SILVER SHROUD (Bottom Right) -->
                    <g id="fl4_hc">
                      <rect x="460" y="315" width="370" height="225" rx="8" fill="rgba(255,184,43,0.15)" stroke="#ffb82b" stroke-width="2.5" filter="url(#hc_glow)"/>
                      <text x="475" y="340" fill="#ffb82b" font-family="Consolas, monospace" font-size="13" font-weight="bold">FLOOR 4: BROADCAST STUDIO &amp; DRESSING ROOM</text>

                      <!-- Sound Stage (Glowing One Boss) -->
                      <rect x="475" y="360" width="160" height="85" rx="4" fill="rgba(255,92,92,0.12)" stroke="#ff5c5c" stroke-width="1.5"/>
                      <text x="485" y="385" fill="#ff5c5c" font-family="Consolas, monospace" font-size="10" font-weight="bold">☢️ Sound Stage Studio</text>
                      <text x="485" y="400" fill="#ff9999" font-family="Consolas, monospace" font-size="8.5">Boss: Glowing One ghoul</text>

                      <!-- Star Dressing Room -->
                      <rect x="650" y="360" width="165" height="155" rx="6" fill="rgba(255,184,43,0.2)" stroke="#ffb82b" stroke-width="2"/>
                      <text x="660" y="380" fill="#ffb82b" font-family="Consolas, monospace" font-size="10" font-weight="bold">⭐ Star Dressing Room</text>
                      
                      <!-- Silver Shroud Mannequin -->
                      <text x="660" y="405" fill="#ffffff" font-family="Consolas, monospace" font-size="9.5" font-weight="bold">🧥 Silver Shroud Armor</text>
                      <text x="660" y="420" fill="#ffffff" font-family="Consolas, monospace" font-size="9.5" font-weight="bold">🔫 Prop Submachine Gun</text>

                      <!-- Astoundingly Awesome Tales Star Pin -->
                      <polygon points="765,440 769,452 781,452 771,460 775,472 765,464 755,472 759,460 749,452 761,452" fill="#ffb82b" stroke="#ffffff" stroke-width="1.2"/>
                      <text x="660" y="495" fill="#ffffff" font-family="Consolas, monospace" font-size="9" font-weight="bold">⭐ Astoundingly Awesome #12</text>
                      <text x="660" y="508" fill="#ffe082" font-family="Consolas, monospace" font-size="8">On makeup vanity table</text>
                    </g>
                """
            }
        ],
        "walkthrough_steps": [
            {
                "step": 1,
                "title": "Floor 1: Unstoppables #1 & Grognak's Axe",
                "desc": "Right inside the front entrance, grab Unstoppables #1 from the checkout counter. Pick the Advanced glass case directly behind the register to claim Grognak's Axe!"
            },
            {
                "step": 2,
                "title": "Floor 2: Clear Ghoul Swarms",
                "desc": "Fight up the stairs through feral ghouls. Check the desks and production terminal for pre-war Silver Shroud script lore."
            },
            {
                "step": 3,
                "title": "Floor 3: Claim Grognak Costume",
                "desc": "On the 3rd floor wardrobe department, locate the open metal clothing rack to take the Grognak Costume (+2 Strength, +20% melee damage!)."
            },
            {
                "step": 4,
                "title": "Floor 4: Glowing One, Silver Shroud & Astoundingly Awesome #12",
                "desc": "Eliminate the Glowing One on the film stage. Enter the star dressing room to take the Silver Shroud costume and prop submachine gun from the mannequin, and grab Astoundingly Awesome Tales #12 from the makeup vanity."
            }
        ]
    },

    "arcjet_systems": {
        "id": "arcjet_systems",
        "name": "ArcJet Systems",
        "cell_id": "ArcJetSystems01",
        "quest": "Call to Arms (Paladin Danse / Brotherhood of Steel)",
        "summary": "Pre-war aerospace propulsion testing facility. Infiltrated alongside Paladin Danse to recover the Deep Range Transmitter. Features labs, a CEO executive office with Tesla Science Magazine #1, and the Deep Core Engine Room with the unique Junk Jet and rocket test button.",
        "levels": [
            {
                "id": "lvl_all",
                "name": "Atrium, Executive Suite & Deep Core Rocket Silo",
                "elevation": "Ground Floor to Sub-level Silo",
                "svg_viewbox": "0 0 900 600",
                "svg_content": """
                    <defs>
                      <pattern id="aj_grid" width="30" height="30" patternUnits="userSpaceOnUse">
                        <path d="M 30 0 L 0 0 0 30" fill="none" stroke="rgba(34,255,85,0.08)" stroke-width="1"/>
                      </pattern>
                      <filter id="aj_glow" x="-20%" y="-20%" width="140%" height="140%">
                        <feGaussianBlur stdDeviation="3" result="blur" />
                        <feComposite in="SourceGraphic" in2="blur" operator="over" />
                      </filter>
                    </defs>
                    <rect width="900" height="600" fill="#041206"/>
                    <rect width="900" height="600" fill="url(#aj_grid)" />

                    <!-- Outer Foundation -->
                    <rect x="50" y="40" width="800" height="520" rx="10" fill="none" stroke="rgba(34,255,85,0.3)" stroke-width="2" stroke-dasharray="6,4"/>

                    <!-- ATRIUM & ENTRANCE (Top Left) -->
                    <g id="atrium_aj">
                      <rect x="70" y="60" width="320" height="210" rx="8" fill="rgba(34,255,85,0.06)" stroke="#22ff55" stroke-width="2"/>
                      <text x="85" y="85" fill="#22ff55" font-family="Consolas, monospace" font-size="13" font-weight="bold">ATRIUM &amp; SECURITY CHECKPOINT</text>

                      <!-- Entrance Door -->
                      <rect x="85" y="105" width="100" height="40" fill="rgba(0,229,255,0.15)" stroke="#00e5ff" stroke-width="1.8"/>
                      <text x="92" y="128" fill="#00e5ff" font-family="Consolas, monospace" font-size="9.5" font-weight="bold">🚪 FACILITY ENTRY</text>

                      <!-- Paladin Danse Marker -->
                      <circle cx="230" cy="125" r="12" fill="#00e5ff" stroke="#ffffff" stroke-width="2"/>
                      <text x="223" y="129" fill="#031004" font-family="Consolas, monospace" font-size="10" font-weight="bold">🛡️</text>
                      <text x="250" y="128" fill="#00e5ff" font-family="Consolas, monospace" font-size="10" font-weight="bold">Paladin Danse</text>
                      <text x="250" y="142" fill="#a6f5ff" font-family="Consolas, monospace" font-size="8.5">Follow his lead</text>

                      <!-- Security Turrets -->
                      <rect x="85" y="170" width="180" height="40" fill="rgba(255,92,92,0.12)" stroke="#ff5c5c" stroke-width="1.5"/>
                      <text x="95" y="195" fill="#ff5c5c" font-family="Consolas, monospace" font-size="9.5" font-weight="bold">⚠️ Automated Ceiling Turrets</text>
                    </g>

                    <!-- LEVEL 2: CEO EXECUTIVE OFFICE (Top Right) -->
                    <g id="ceo_aj">
                      <rect x="420" y="60" width="410" height="210" rx="8" fill="rgba(255,184,43,0.15)" stroke="#ffb82b" stroke-width="2.5" filter="url(#aj_glow)"/>
                      <text x="435" y="85" fill="#ffb82b" font-family="Consolas, monospace" font-size="13" font-weight="bold">LEVEL 2: CEO EXECUTIVE SUITE</text>
                      <text x="435" y="102" fill="#ffe082" font-family="Consolas, monospace" font-size="8.5">Take stairs up before riding elevator down to core</text>

                      <!-- Executive Lounge & Coffee Table -->
                      <rect x="435" y="120" width="220" height="70" rx="5" fill="rgba(255,184,43,0.12)" stroke="#ffb82b" stroke-width="1.5"/>
                      <text x="445" y="142" fill="#ffb82b" font-family="Consolas, monospace" font-size="10" font-weight="bold">Executive Sofa &amp; Coffee Table</text>

                      <!-- Star Pin Tesla Science -->
                      <polygon points="730,140 734,152 746,152 736,160 740,172 730,164 720,172 724,160 714,152 726,152" fill="#ffb82b" stroke="#ffffff" stroke-width="1.5"/>
                      <text x="445" y="215" fill="#ffffff" font-family="Consolas, monospace" font-size="10.5" font-weight="bold">⭐ Tesla Science Magazine #1</text>
                      <text x="445" y="230" fill="#ffe082" font-family="Consolas, monospace" font-size="9">On coffee table next to the computer terminal!</text>
                    </g>

                    <!-- DEEP CORE ENGINE TESTING CHAMBER (Bottom) -->
                    <g id="engine_core_aj">
                      <rect x="70" y="300" width="760" height="240" rx="8" fill="rgba(0,180,216,0.10)" stroke="#00b4d8" stroke-width="2.5"/>
                      <text x="85" y="325" fill="#00e5ff" font-family="Consolas, monospace" font-size="14" font-weight="bold">SUB-LEVEL: DEEP CORE XMB-780 ROCKET ENGINE SILO</text>

                      <!-- Massive Rocket Engine Nozzle -->
                      <ellipse cx="260" cy="430" rx="140" ry="60" fill="rgba(255,92,92,0.15)" stroke="#ff5c5c" stroke-width="2.2"/>
                      <text x="180" y="425" fill="#ff9999" font-family="Consolas, monospace" font-size="11" font-weight="bold">🔥 XMB-780 Rocket Thruster</text>
                      <text x="180" y="442" fill="#ffffff" font-family="Consolas, monospace" font-size="9">Incinerates swarms of Gen-1 synths</text>

                      <!-- Observation Booth & Control Panel -->
                      <rect x="450" y="350" width="360" height="170" rx="8" fill="rgba(34,255,85,0.08)" stroke="#22ff55" stroke-width="2"/>
                      <text x="465" y="375" fill="#22ff55" font-family="Consolas, monospace" font-size="12" font-weight="bold">OBSERVATION &amp; TEST CONTROL BOOTH</text>

                      <!-- Engine Test Fire Button -->
                      <circle cx="500" cy="430" r="18" fill="#ff4444" stroke="#ffffff" stroke-width="2.5" filter="url(#aj_glow)"/>
                      <text x="494" y="435" fill="#ffffff" font-family="Consolas, monospace" font-size="14" font-weight="bold">🔴</text>
                      <text x="530" y="428" fill="#ff4444" font-family="Consolas, monospace" font-size="11" font-weight="bold">ENGINE TEST BUTTON</text>
                      <text x="530" y="444" fill="#ffffff" font-family="Consolas, monospace" font-size="9">Press to test fire and roast synths!</text>

                      <!-- Unique Weapon Junk Jet -->
                      <rect x="480" y="470" width="310" height="40" rx="4" fill="rgba(255,230,0,0.22)" stroke="#ffe600" stroke-width="2" filter="url(#aj_glow)"/>
                      <text x="495" y="492" fill="#ffe600" font-family="Consolas, monospace" font-size="11" font-weight="bold">💥 JUNK JET (Unique Heavy Weapon)</text>
                      <text x="495" y="504" fill="#fff7b2" font-family="Consolas, monospace" font-size="8.5">On table to the left of the glass viewing window!</text>
                    </g>
                """
            }
        ],
        "walkthrough_steps": [
            {
                "step": 1,
                "title": "Clear Atrium with Paladin Danse",
                "desc": "Follow Paladin Danse into the lobby. Take down ceiling laser turrets and let Danse absorb synth laser fire."
            },
            {
                "step": 2,
                "title": "Level 2 CEO Office: Tesla Science #1",
                "desc": "Before taking the elevator down to the reactor level, walk up the stairs to the 2nd floor executive office. Grab Tesla Science Magazine #1 from the coffee table by the couch!"
            },
            {
                "step": 3,
                "title": "Descend to Core & Claim the Junk Jet",
                "desc": "Take the maintenance elevator down into the rocket propulsion silo. Enter the control observation room and pick up the unique Junk Jet heavy weapon resting on the table beside the window!"
            },
            {
                "step": 4,
                "title": "Push the Engine Test Button!",
                "desc": "When synths flood the engine pit around Danse, push the red button on the control console to fire the rocket thruster, instantly incinerating the entire synth garrison!"
            }
        ]
    }
}
