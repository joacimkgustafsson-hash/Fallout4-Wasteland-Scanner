"""
Fallout 4 Dungeon Clearance & Quest Advisor Database.
Provides strategic advice on whether a dungeon/location is:
  - ⚡ ACTIVE QUEST: Currently in the player's quest log!
  - ⏳ WAIT (FUTURE QUEST): Tied to main story or faction quests down the road. Advises whether to wait or if doors are locked.
  - ⭐ LOCAL QUEST ON ARRIVAL: Standalone side-quest that begins on-site; safe to do whenever ready.
  - 🟢 SAFE TO CLEAR NOW: Standalone dungeon with no quest locks. Safe to explore and loot immediately!
  - 🔄 RADIANT TARGET: Common target for Minutemen/BoS radiant quests, safe to clear anytime.
"""

# Location-specific quest metadata
# Keys match COLLECTIBLES_LOCATIONS ids and common POI slugs/names
DUNGEON_QUEST_DATA = {
    # ---------------- NORTHWEST COMMONWEALTH (Early Game) ----------------
    "vault_111": {
        "quest_name": "Out of Time",
        "faction": "Main Story",
        "quest_fid": 0x01CC2A,
        "default_type": "STANDALONE",
        "advice": "SAFE: Starting area. Return anytime with Locksmith (Master) or Dogmeat trick to collect the Cryolator."
    },
    "sanctuary_hills": {
        "quest_name": "Sanctuary",
        "faction": "Minutemen",
        "quest_fid": 0x05DEE4,
        "default_type": "LOCAL_QUEST",
        "advice": "SETTLEMENT / SAFE: Sturges gives early tutorial quests to build beds, water, food, and defenses."
    },
    "red_rocket_cave": {
        "quest_name": "None (Standalone)",
        "faction": "None",
        "quest_fid": None,
        "default_type": "STANDALONE",
        "advice": "SAFE TO CLEAR NOW: Small molerat den underneath Red Rocket. No quest locks. Contains fusion core and trash loot."
    },
    "museum_of_freedom": {
        "quest_name": "When Freedom Calls",
        "faction": "Minutemen / Main Story",
        "quest_fid": 0x1A001C,
        "default_type": "LOCAL_QUEST",
        "advice": "ACTIVE / SAFE: Rescue Preston Garvey and the Concord survivors. Grants early T-45 Power Armor, Minigun, and Perception Bobblehead."
    },
    "concord_speakeasy": {
        "quest_name": "None (Standalone)",
        "faction": "None",
        "quest_fid": None,
        "default_type": "STANDALONE",
        "advice": "SAFE TO CLEAR NOW: Concord Civic Access and Speakeasy. Contains sniper rifle, X-Cell, and Day Tripper. Completely standalone."
    },
    "usaf_olivia": {
        "quest_name": "Returning the Favor",
        "faction": "Minutemen / Abernathy Farm",
        "quest_fid": 0x106F05,
        "default_type": "LOCAL_QUEST",
        "advice": "PROCEED / SAFE: Ack-Ack's raider outpost. Retrieve Blake Abernathy's locket. Safe to clear early, or pick up the quest at Abernathy Farm first!"
    },
    "thicket_excavations": {
        "quest_name": "Pull the Plug",
        "faction": "Side Quest",
        "quest_fid": 0x1073CE,
        "default_type": "LOCAL_QUEST",
        "advice": "LOCAL QUEST ON ARRIVAL: Talk to Sully Mathis at the pump to drain the quarry. Safe to do now! (Note: Later re-inhabited by raiders)."
    },
    "robotics_disposal": {
        "quest_name": "None (Standalone)",
        "faction": "None",
        "quest_fid": None,
        "default_type": "STANDALONE",
        "advice": "SAFE TO CLEAR NOW: Standalone junkyard. Contains Fat Man, Mini Nuke, Hot Rodder magazine, and a deactivated military Sentry Bot."
    },
    "gorski_cabin": {
        "quest_name": "None (Standalone)",
        "faction": "None",
        "quest_fid": None,
        "default_type": "STANDALONE",
        "advice": "SAFE TO CLEAR NOW: Wayne Gorski's underground shelter. Contains Feral Ghouls, mini nuke, and Wasteland Survival Guide #5."
    },
    "walden_pond": {
        "quest_name": "None (Standalone)",
        "faction": "None",
        "quest_fid": None,
        "default_type": "STANDALONE",
        "advice": "SAFE TO CLEAR NOW: 100% standalone. Explore the gift shop or drainage pipe to find Big Jim (legendary pipe wrench) and Tales of Junktown #1."
    },
    "sunshine_tidings": {
        "quest_name": "None (Settlement)",
        "faction": "Minutemen",
        "quest_fid": None,
        "default_type": "STANDALONE",
        "advice": "SAFE TO CLEAR NOW: Clear feral ghouls to claim the settlement. Crucial pickup: Wasteland Survival Guide #9 (+extra meat from animals!)."
    },
    "super_duper_mart": {
        "quest_name": "None (Standalone / Radiant)",
        "faction": "None",
        "quest_fid": None,
        "default_type": "STANDALONE",
        "advice": "SAFE TO CLEAR NOW: Infested supermarket in Lexington. Safe to clear anytime. Contains Tales of Junktown #4 and a Protectron."
    },
    "mystic_pines": {
        "quest_name": "None (Standalone)",
        "faction": "None",
        "quest_fid": None,
        "default_type": "STANDALONE",
        "advice": "SAFE TO CLEAR NOW: Abandoned retirement home. No enemies or locks. Contains Tales of Junktown #2 behind the reception counter."
    },
    "wicked_shipping_fleet_lockup": {
        "quest_name": "None (Standalone)",
        "faction": "None",
        "quest_fid": None,
        "default_type": "STANDALONE",
        "advice": "SAFE TO CLEAR NOW: Key warehouse location. Pick up Wicked Shipping Key to unlock all Wicked Shipping blue containers across the Commonwealth!"
    },
    "ranger_cabin": {
        "quest_name": "None (Standalone)",
        "faction": "None",
        "quest_fid": None,
        "default_type": "STANDALONE",
        "advice": "SAFE TO CLEAR NOW: Isolated wooden shack. Free loot and Wasteland Survival Guide #8 (+5% melee damage)."
    },

    # ---------------- CAMBRIDGE & CENTRAL ----------------
    "corvega_assembly_plant": {
        "quest_name": "The First Step",
        "faction": "Minutemen",
        "quest_fid": 0x11B36E,
        "default_type": "WAIT",
        "advice": "WAIT OR PROCEED: Primary target for Minutemen 'The First Step' (from Tenpines Bluff). Very large dungeon. If cleared early, Jared and raiders may respawn when quest starts."
    },
    "arcjet_systems": {
        "quest_name": "Call to Arms",
        "faction": "Brotherhood of Steel",
        "quest_fid": 0x06F5C1,
        "default_type": "WAIT",
        "advice": "WAIT: Tied to Paladin Danse's quest 'Call to Arms'. Deep rocket test facilities and engine core doors are locked until Danse opens them."
    },
    "cambridge_police_station": {
        "quest_name": "Fire Support / Semper Invicta",
        "faction": "Brotherhood of Steel",
        "quest_fid": 0x05DDAB,
        "default_type": "LOCAL_QUEST",
        "advice": "ACTIVE / SAFE: Assist Paladin Danse against ghouls to start the Brotherhood questline. Safe and recommended to visit early!"
    },
    "college_square": {
        "quest_name": "Cleansing the Commonwealth",
        "faction": "Brotherhood / Standalone",
        "quest_fid": None,
        "default_type": "STANDALONE",
        "advice": "SAFE TO CLEAR NOW: Ghoul-infested subway station. Often targeted by BoS radiant quests, but 100% safe to clear now for Live & Love #8."
    },
    "fraternal_post_115": {
        "quest_name": "None (Radiant Pool)",
        "faction": "Minutemen / BoS",
        "quest_fid": None,
        "default_type": "STANDALONE",
        "advice": "SAFE TO CLEAR NOW: Veteran post occupied by super mutants. Contains Guns and Bullets #6."
    },
    "cambridge_polymer_labs": {
        "quest_name": "Cambridge Polymer Labs",
        "faction": "Side Quest",
        "quest_fid": 0x0284BC,
        "default_type": "LOCAL_QUEST",
        "advice": "LOCAL QUEST ON ARRIVAL: Molly the robot locks you inside for an emergency research test. Load Unidentified Sample 611 (Gold), Unidentified Sample 3111 (Lithium Hydride), and U-238 into the fabricator to craft the unique Piezonucleic Power Armor torso!"
    },
    "beantown_brewery": {
        "quest_name": "Confidence Man",
        "faction": "Side Quest",
        "quest_fid": 0x022A05,
        "default_type": "WAIT",
        "advice": "WAIT: Major destination for 'Confidence Man' (helping Travis Miles, given by Vadim Bobrov in Diamond City Dugout Inn). Best done during that quest."
    },
    "greenetech_genetics": {
        "quest_name": "Hunter/Hunted",
        "faction": "Main Story",
        "quest_fid": 0x0229EB,
        "default_type": "WAIT",
        "advice": "WAIT: Tied to Main Quest 'Hunter/Hunted' to obtain the Courser chip. The upper floors and main elevators are inaccessible early."
    },
    "switchboard": {
        "quest_name": "Tradecraft",
        "faction": "The Railroad",
        "quest_fid": 0x06FA37,
        "default_type": "WAIT",
        "advice": "WAIT: Former DIA headquarters. Secret tunnel entrance and security doors are locked until Deacon guides you through 'Tradecraft'."
    },
    "slocums_joe_hq": {
        "quest_name": "Tradecraft / Standalone",
        "faction": "The Railroad",
        "quest_fid": 0x06FA37,
        "default_type": "WAIT",
        "advice": "WAIT: The basement contains the secret escape elevator into The Switchboard. Wait until starting 'Tradecraft' with Deacon."
    },
    "wattz_consumer_electronics": {
        "quest_name": "Speak of the Devil (Black Devil / X-02 Power Armor)",
        "faction": "Next-Gen Update / Enclave",
        "quest_fid": None,
        "default_type": "LOCAL_QUEST",
        "advice": "LOCAL QUEST START (SAFE TO CLEAR): Read Connie's Terminal & clues inside Wattz Consumer Electronics to start/advance the 'Speak of the Devil' questline (Black Devil / X-02 Enclave Power Armor). Robotics showroom guarded by Protectrons, Mr. Handys & Synths — also grab Total Hack #3 (Control Protectrons) in the locked basement server room!"
    },

    # ---------------- NORTHEAST COMMONWEALTH (Malden / Salem / Coastal) ----------------
    "weston_water": {
        "quest_name": "Troubled Waters",
        "faction": "Settlement (Graygarden)",
        "quest_fid": 0x0482CD,
        "default_type": "LOCAL_QUEST",
        "advice": "WAIT OR PROCEED: Graygarden Supervisor White asks you to drain the pumps. Best to pick up the quest from Graygarden first!"
    },
    "vault_75": {
        "quest_name": "Vault 75",
        "faction": "Side Quest",
        "quest_fid": 0x0FCB15,
        "default_type": "LOCAL_QUEST",
        "advice": "LOCAL QUEST ON ARRIVAL: Located in the Malden Middle School basement. Entering the vault triggers the standalone quest. Safe to do anytime!"
    },
    "med_tek_research": {
        "quest_name": "Long Road Ahead (Part 2)",
        "faction": "Companion (MacCready)",
        "quest_fid": 0x027411,
        "default_type": "WAIT",
        "advice": "WAIT: MacCready's personal companion quest (Part 2 at 750+ affinity)! The lower executive laboratories and cure for his son are locked until MacCready enters with his password."
    },
    "mass_pike_interchange": {
        "quest_name": "Long Road Ahead (Part 1)",
        "faction": "Companion (MacCready)",
        "quest_fid": 0x027411,
        "default_type": "WAIT",
        "advice": "WAIT: Part 1 of MacCready's personal companion quest (at 250+ affinity) sends you up the Mass Pike Interchange overpass to eliminate Gunner commanders Barnes and Winlock. Safe to grab Grognak, or wait to clear the top camp with MacCready!"
    },
    "parsons_state_insane_asylum": {
        "quest_name": "The Secret of Cabot House",
        "faction": "Side Quest (Cabots)",
        "quest_fid": 0x022A00,
        "default_type": "WAIT",
        "advice": "WAIT: Main Asylum doors are heavily guarded by armed mercenaries who shoot on sight. Inaccessible until hired by Jack Cabot in Cabot House."
    },
    "cabot_house": {
        "quest_name": "Special Delivery / The Secret of Cabot House",
        "faction": "Side Quest",
        "quest_fid": 0x09138A,
        "default_type": "LOCAL_QUEST",
        "advice": "LOCAL QUEST ON ARRIVAL: Talk to Edward Deegan or press the intercom to start the Cabot mystery questline. Grants Lorenzo's Artifact gun or Mysterious Serum!"
    },
    "saugus_ironworks": {
        "quest_name": "Out of the Fire",
        "faction": "Side Quest (Finch Farm)",
        "quest_fid": 0x026340,
        "default_type": "WAIT",
        "advice": "WAIT OR CAUTION: Fortress of 'The Forged' raiders wielding flamethrowers and power armor. Tied to 'Out of the Fire' from Abraham Finch. High danger!"
    },
    "dunwich_borers": {
        "quest_name": "The Gilded Grasshopper / Standalone",
        "faction": "Side Quest / Nick Valentine",
        "quest_fid": 0x0229FD,
        "default_type": "STANDALONE",
        "advice": "SAFE TO CLEAR NOW: Famous haunted quarry. Contains Sneak Bobblehead and Kremvh's Tooth at the bottom of the submerged shrine. Safe to clear anytime!"
    },
    "museum_of_witchcraft": {
        "quest_name": "The Devil's Due",
        "faction": "Side Quest",
        "quest_fid": 0x14B717,
        "default_type": "LOCAL_QUEST",
        "advice": "LOCAL QUEST ON ARRIVAL: Inspect the body outside to start 'The Devil's Due'. High threat interior (Savage Deathclaw). Safe to do whenever prepared!"
    },
    "rook_family_house": {
        "quest_name": "Gun Run",
        "faction": "Side Quest",
        "quest_fid": 0x1243D6,
        "default_type": "LOCAL_QUEST",
        "advice": "LOCAL QUEST ON ARRIVAL: Help Barney Rook shoot mirelurks in Salem to receive Reba II (.50 cal sniper rifle with +50% mirelurk/bug damage)."
    },
    "longneck_lukowskis": {
        "quest_name": "Mystery Meat",
        "faction": "Side Quest",
        "quest_fid": 0x02633E,
        "default_type": "LOCAL_QUEST",
        "advice": "LOCAL QUEST ON ARRIVAL: Argue with Theodore Collins inside the cannery to investigate the canned meat. Barter Bobblehead inside. Safe to do now!"
    },
    "mahkra_fishpacking": {
        "quest_name": "None (Standalone)",
        "faction": "None",
        "quest_fid": None,
        "default_type": "STANDALONE",
        "advice": "SAFE TO CLEAR NOW: Synth infested cannery. Contains Tesla Science #6 and over 80 aluminum trays (best aluminum farming spot in the game!)."
    },
    "revere_satellite_array": {
        "quest_name": "The Lost Patrol",
        "faction": "Brotherhood / Standalone",
        "quest_fid": 0x0B1D79,
        "default_type": "STANDALONE",
        "advice": "SAFE TO CLEAR NOW: Super mutant array. Contains US Covert Ops #7 on the dish catwalk. Also part of BoS 'The Lost Patrol'."
    },
    "national_guard_training_yard": {
        "quest_name": "The Lost Patrol",
        "faction": "Brotherhood / Standalone",
        "quest_fid": 0x0B1D79,
        "default_type": "STANDALONE",
        "advice": "SAFE TO CLEAR NOW: Ghoul military depot. Contains full Power Armor sets in the armory. Safe to loot anytime!"
    },
    "lynn_woods": {
        "quest_name": "None (Standalone)",
        "faction": "None",
        "quest_fid": None,
        "default_type": "STANDALONE",
        "advice": "SAFE TO CLEAR NOW: Brick tower with a siren switch. Flipping the siren summons 2 Deathclaws to fight the local raiders!"
    },
    "breakheart_banks": {
        "quest_name": "None (Standalone)",
        "faction": "None",
        "quest_fid": None,
        "default_type": "STANDALONE",
        "advice": "SAFE TO CLEAR NOW: Super mutant dairy farm. No quest locks."
    },
    "sandy_coves": {
        "quest_name": "None (Standalone)",
        "faction": "None",
        "quest_fid": None,
        "default_type": "STANDALONE",
        "advice": "SAFE TO CLEAR NOW: Convalescent home in Salem with friendly security robots. Safe to loot."
    },
    "revere_beach_station": {
        "quest_name": "None (Standalone)",
        "faction": "None",
        "quest_fid": None,
        "default_type": "STANDALONE",
        "advice": "SAFE TO CLEAR NOW: Raider subway station. Contains Live & Love #7. Safe to clear anytime."
    },

    # ---------------- BOSTON DOWNTOWN & CHARLESTOWN ----------------
    "bunker_hill": {
        "quest_name": "The Battle of Bunker Hill",
        "faction": "Faction Climax (All Factions)",
        "quest_fid": 0x0A8258,
        "default_type": "LOCAL_QUEST",
        "advice": "TRADING HUB / FUTURE BATTLE: Safe market hub early on. Later becomes the massive 3-way faction battle. Do NOT shoot allies during the battle!"
    },
    "uss_constitution": {
        "quest_name": "Last Voyage of the U.S.S. Constitution",
        "faction": "Side Quest",
        "quest_fid": 0x022A02,
        "default_type": "LOCAL_QUEST",
        "advice": "LOCAL QUEST ON ARRIVAL: Join Captain Ironsides and the robot crew against scavengers. Rewards the unique Broadsider cannon! Safe to do now!"
    },
    "badtfel_regional_office": {
        "quest_name": "Boston After Dark / Nick Detective Cases",
        "faction": "Railroad / Nick Valentine",
        "quest_fid": None,
        "default_type": "STANDALONE",
        "advice": "SAFE TO CLEAR NOW: Contains Nick Valentine case file and police armory. Safe to clear anytime."
    },
    "pickman_gallery": {
        "quest_name": "Pickman's Gift",
        "faction": "Side Quest",
        "quest_fid": 0x04AD05,
        "default_type": "LOCAL_QUEST",
        "advice": "LOCAL QUEST ON ARRIVAL: Fight raiders to rescue Pickman in the basement. He rewards you with Pickman's Blade (insane bleed damage!). Safe now!"
    },
    "old_north_church": {
        "quest_name": "Road to Freedom / The Railroad HQ",
        "faction": "The Railroad",
        "quest_fid": 0x0459D2,
        "default_type": "LOCAL_QUEST",
        "advice": "LOCAL QUEST / SAFE: Solve the Freedom Trail dial puzzle in the catacombs ('R-A-I-L-R-O-A-D') to enter Railroad HQ."
    },
    "vault_114": {
        "quest_name": "Unlikely Valentine",
        "faction": "Main Story",
        "quest_fid": 0x01F25E,
        "default_type": "WAIT",
        "advice": "WAIT: Enter Park Street Station to rescue Nick Valentine from Skinny Malone's mobsters. Part of the core story."
    },
    "diamond_city": {
        "quest_name": "Jewel of the Commonwealth",
        "faction": "Main Story / City Hub",
        "quest_fid": 0x0229E5,
        "default_type": "LOCAL_QUEST",
        "advice": "CITY HUB: Major central settlement. Numerous shops, side quests, companions (Piper, Nick), and the Valentine Detective Agency."
    },
    "goodneighbor": {
        "quest_name": "The Memory Den / Side Quests",
        "faction": "Major City Hub",
        "quest_fid": 0x108EC0,
        "default_type": "LOCAL_QUEST",
        "advice": "CITY HUB: Criminal haven. Home of Hancock, Bobbi No-Nose, Fred Allen, and the Memory Den."
    },
    "boston_public_library": {
        "quest_name": "Public Knowledge",
        "faction": "Side Quest (Daisy)",
        "quest_fid": 0x10B654,
        "default_type": "LOCAL_QUEST",
        "advice": "PROCEED / SAFE: Clear super mutants for Daisy in Goodneighbor, or enter directly for the Intelligence Bobblehead."
    },
    "hubris_comics": {
        "quest_name": "The Silver Shroud",
        "faction": "Side Quest",
        "quest_fid": 0x027556,
        "default_type": "WAIT",
        "advice": "WAIT OR PROCEED: Target for 'The Silver Shroud' quest. Contains Grognak's Axe, Silver Shroud Costume, and Unstoppables #1. Safe to visit, but don't lose the costume!"
    },
    "trinity_tower": {
        "quest_name": "Curtain Call",
        "faction": "Side Quest",
        "quest_fid": 0x146C84,
        "default_type": "LOCAL_QUEST",
        "advice": "LOCAL QUEST ON ARRIVAL: Tune into Trinity Tower Radio to start 'Curtain Call'. Climb the tower to rescue Rex Goodman and recruit Strong."
    },
    "combat_zone": {
        "quest_name": "The Combat Zone",
        "faction": "Companion Quest (Cait)",
        "quest_fid": 0x02074B,
        "default_type": "LOCAL_QUEST",
        "advice": "LOCAL QUEST ON ARRIVAL: Clear the arena raiders to hire Cait as a companion. Tommy Lonegan hands her contract over. Safe to do anytime!"
    },
    "faneuil_hall": {
        "quest_name": "The Gilded Grasshopper",
        "faction": "Side Quest (Nick Valentine)",
        "quest_fid": 0x0229FD,
        "default_type": "STANDALONE",
        "advice": "STANDALONE / OPTIONAL QUEST: Climb the roof to find the grasshopper weathervane for Shem Drowne's legendary sword."
    },
    "mass_fusion_building": {
        "quest_name": "Mass Fusion / Spoils of War",
        "faction": "Institute / BoS Climax",
        "quest_fid": 0x15BD39,
        "default_type": "WAIT",
        "advice": "WAIT: Crucial endgame faction turning point. Executive penthouse and Beryllium Agitator reactor are sealed until the endgame quest."
    },
    "fens_street_sewer": {
        "quest_name": "None (Standalone)",
        "faction": "None",
        "quest_fid": None,
        "default_type": "STANDALONE",
        "advice": "SAFE TO CLEAR NOW: The hunting grounds of 'The Fens Phantom' serial killer. Creepy holotape scavenger hunt with no quest dependencies."
    },
    "boy_lston_club": {
        "quest_name": "None (Standalone)",
        "faction": "None",
        "quest_fid": None,
        "default_type": "STANDALONE",
        "advice": "SAFE TO CLEAR NOW: Pre-war elite club where members toasted with poisoned wine on the day the bombs fell. Safe to loot."
    },
    "mass_bay_medical_center": {
        "quest_name": "None (Standalone)",
        "faction": "None",
        "quest_fid": None,
        "default_type": "STANDALONE",
        "advice": "SAFE TO CLEAR NOW: Gunner hospital fortress. No major quest dependencies."
    },

    # ---------------- WEST & SOUTHWEST COMMONWEALTH ----------------
    "boston_mayoral_shelter": {
        "quest_name": "None (Standalone)",
        "faction": "None",
        "quest_fid": None,
        "default_type": "STANDALONE",
        "advice": "SAFE TO CLEAR NOW: Massive underground bunker where Mayor Evans took refuge. Contains a Deathclaw and tragedy holotapes. Safe to explore!"
    },
    "fort_hagen": {
        "quest_name": "Reunions",
        "faction": "Main Story",
        "quest_fid": 0x0229E7,
        "default_type": "WAIT",
        "advice": "WAIT: Critical Main Quest dungeon! Command center and subterranean elevator remain sealed until trailing Kellogg with Dogmeat."
    },
    "federal_ration_stockpile": {
        "quest_name": "None (Standalone)",
        "faction": "None",
        "quest_fid": None,
        "default_type": "STANDALONE",
        "advice": "SAFE TO CLEAR NOW: Major raider stronghold ruled by Red Tourette. Sneak Bobblehead and US Covert Ops #2. 100% safe to clear anytime!"
    },
    "vault_81": {
        "quest_name": "Here Kitty, Kitty / Hole in the Wall",
        "faction": "Side Quest",
        "quest_fid": 0x022A0A,
        "default_type": "LOCAL_QUEST",
        "advice": "LOCAL QUEST ON ARRIVAL: Working pre-war vault. Buy Overseer's Guardian rifle and cure the secret section to recruit Curie! Safe to visit now."
    },
    "vault_95": {
        "quest_name": "Benign Intervention",
        "faction": "Companion (Cait)",
        "quest_fid": 0x1666C5,
        "default_type": "WAIT",
        "advice": "WAIT: Cait's companion quest! Contains the detox chamber to cure her Chem addiction. Best visited when Cait asks for your help."
    },
    "crater_of_atom": {
        "quest_name": "The Glowing Sea",
        "faction": "Main Story",
        "quest_fid": 0x06B500,
        "default_type": "WAIT",
        "advice": "WAIT: Children of Atom pilgrimage site in the Glowing Sea. Mother Isolde directs you toward Brian Virgil."
    },
    "virgils_laboratory": {
        "quest_name": "The Glowing Sea / The Molecular Level",
        "faction": "Main Story",
        "quest_fid": 0x06B500,
        "default_type": "WAIT",
        "advice": "WAIT: Rocky cave home of Dr. Brian Virgil. Essential NPC for deciphering how to teleport inside the Institute."
    },
    "sentinel_site": {
        "quest_name": "Liberty Reprimed / Airship Down",
        "faction": "Faction Endgame",
        "quest_fid": 0x0AE51C,
        "default_type": "WAIT",
        "advice": "WAIT: Nuclear missile silo in the deep Glowing Sea. Nuclear warhead reserves are accessed during late Brotherhood/Institute quests."
    },
    "federal_surveillance_center": {
        "quest_name": "Blind Betrayal",
        "faction": "Brotherhood of Steel",
        "quest_fid": 0x0B9F9D,
        "default_type": "WAIT",
        "advice": "WAIT: Listening Post Bravo. The hidden elevator bunker is sealed until Elder Maxson orders you to find Paladin Danse."
    },

    # ---------------- SOUTHEAST COMMONWEALTH & QUINCY ----------------
    "egret_tours_marina": {
        "quest_name": "Phyllis Daily (Settlement Unlock)",
        "faction": "Settlement / Unmarked Encounter",
        "quest_fid": None,
        "default_type": "LOCAL_QUEST",
        "advice": "GOOD-GUY UNLOCK: Read Phyllis Daily's terminal upstairs (Novice) before confronting her about her grandson Samuel, then pass the peaceful Charisma speech checks (persuade her she's human & forgive herself). She stays peacefully and unlocks Egret Tours Marina's Workshop! Also grab Wasteland Survival Guide #5 on the diner counter."
    },
    "the_castle": {
        "quest_name": "Taking Independence / Old Guns",
        "faction": "Minutemen",
        "quest_fid": 0x03A457,
        "default_type": "WAIT",
        "advice": "WAIT OR PROCEED: Former Minutemen stronghold. Kill the Mirelurk Queen to claim it. Best to take it when Preston gives 'Taking Independence'."
    },
    "fort_strong": {
        "quest_name": "Show No Mercy",
        "faction": "Brotherhood of Steel",
        "quest_fid": 0x0537FF,
        "default_type": "WAIT",
        "advice": "WAIT: Super mutant behemoth armory. Sub-level blast doors and Mini Nuke stockpile are locked until Elder Maxson orders the Vertibird assault."
    },
    "quincy_ruins": {
        "quest_name": "None (Standalone)",
        "faction": "None",
        "quest_fid": None,
        "default_type": "STANDALONE",
        "advice": "SAFE TO CLEAR NOW: High-difficulty Gunner stronghold (Tessa, Clint, Baker). Gunner power armors and Good Intentions laser rifle. Safe anytime!"
    },
    "gunners_plaza": {
        "quest_name": "None (Standalone)",
        "faction": "None",
        "quest_fid": None,
        "default_type": "STANDALONE",
        "advice": "SAFE TO CLEAR NOW: Primary military headquarters of the Gunners led by Captain Wes. Contains Small Guns Bobblehead and Fat Man. Safe to raid!"
    },
    "university_point": {
        "quest_name": "None (Standalone)",
        "faction": "None",
        "quest_fid": None,
        "default_type": "STANDALONE",
        "advice": "SAFE TO CLEAR NOW: Synth infested ruins. Unlock the secret mayor vault in the Credit Union for Prototype UP77 (infinite ammo laser rifle!)."
    },
    "poseidon_energy": {
        "quest_name": "None (Standalone)",
        "faction": "None",
        "quest_fid": None,
        "default_type": "STANDALONE",
        "advice": "SAFE TO CLEAR NOW: Massive power plant guarded by raiders. Contains Endurance Bobblehead & Tesla Science #5. 100% safe to clear now!"
    },
    "wreck_of_the_fms_northern_star": {
        "quest_name": "None (Standalone)",
        "faction": "None",
        "quest_fid": None,
        "default_type": "STANDALONE",
        "advice": "SAFE TO CLEAR NOW: Grounded freighter occupied by Norwegian ghoul sailors. Grab Agility Bobblehead on the bow catwalk."
    },
    "spectacle_island": {
        "quest_name": "None (Settlement)",
        "faction": "Minutemen / Standalone",
        "quest_fid": None,
        "default_type": "STANDALONE",
        "advice": "SAFE TO CLEAR NOW: Huge island settlement. Activate the ship generator and transmission tower to defeat the Mirelurk Queen."
    },
    "atom_cats_garage": {
        "quest_name": "Atom Cats / Warwick Pump",
        "faction": "Side Quest",
        "quest_fid": 0x048516,
        "default_type": "LOCAL_QUEST",
        "advice": "LOCAL QUEST ON ARRIVAL: Hang out with the greaser power armor gang. Buy custom T-60 mods and help fix Warwick Homestead pump."
    },
    "halluci_gen": {
        "quest_name": "HalluciGen Gas",
        "faction": "Side Quest (Fred Allen)",
        "quest_fid": None,
        "default_type": "LOCAL_QUEST",
        "advice": "PROCEED / SAFE: Gunner research lab leaking psychoactive gas making Gunners fight each other. Safe to loot for HalluciGen canisters!"
    },
    "libertalia": {
        "quest_name": "Synth Retention",
        "faction": "The Institute",
        "quest_fid": 0x0E2058,
        "default_type": "WAIT",
        "advice": "WAIT: Floating raider shantytown built on shipwrecks. Target of Institute quest 'Synth Retention' to reclaim rogue synth Gabriel."
    },
    "ticonderoga": {
        "quest_name": "Operation Ticonderoga",
        "faction": "The Railroad",
        "quest_fid": 0x07CC61,
        "default_type": "WAIT",
        "advice": "WAIT: Major Railroad safehouse. Courser assault mission triggers late in the Railroad storyline."
    },
    "malden_center": {
        "quest_name": "Memory Interrupted",
        "faction": "The Railroad",
        "quest_fid": 0x0A8BAF,
        "default_type": "WAIT",
        "advice": "WAIT: Subway station where synth refugee rescue mission takes place with Glory. Wait for Railroad quest."
    },
    "andrew_station": {
        "quest_name": "Long Time Coming",
        "faction": "Companion (Nick Valentine)",
        "quest_fid": 0x0229FE,
        "default_type": "WAIT",
        "advice": "WAIT: Gang hideout of pre-war mob boss Eddie Winter. Unlocked after collecting all 10 Eddie Winter holotapes for Nick."
    },
    "milton_general_hospital": {
        "quest_name": "The Silver Shroud Climax",
        "faction": "Side Quest",
        "quest_fid": 0x027556,
        "default_type": "WAIT",
        "advice": "WAIT: Sinjin holds Kent Connolly hostage in the basement during 'The Silver Shroud'. Better to wait for the quest."
    },
    "shamrock_taphouse": {
        "quest_name": "Trouble Brewin'",
        "faction": "Side Quest",
        "quest_fid": 0x17D18C,
        "default_type": "LOCAL_QUEST",
        "advice": "LOCAL QUEST ON ARRIVAL: Clear raiders and rescue 'Drinkin' Buddy', a brewing protectron that serves ice-cold beer! Safe now."
    },
    "south_boston_military_checkpoint": {
        "quest_name": "None (Standalone)",
        "faction": "None",
        "quest_fid": None,
        "default_type": "STANDALONE",
        "advice": "SAFE TO CLEAR NOW: Expert terminal opens the power armor cage (spawns X-01 at level 28+!). Safe to loot anytime."
    },
    "jamaica_plain": {
        "quest_name": "Treasures of Jamaica Plain",
        "faction": "Side Quest",
        "quest_fid": 0x11132D,
        "default_type": "LOCAL_QUEST",
        "advice": "LOCAL QUEST ON ARRIVAL: Town hall basement contains the legendary pre-war laser gauntlet and 2076 World Series Baseball Bat!"
    },
    "graygarden_homestead": {
        "quest_name": "Troubled Waters / Pinned",
        "faction": "Settlement / The Institute",
        "quest_fid": 0x055BE4,
        "default_type": "LOCAL_QUEST",
        "advice": "SETTLEMENT FARMHOUSE / SAFE: Pre-war farmhouse at Graygarden settlement. Safe to scavenge and sleep. (Note: Later in the Institute storyline 'Pinned', scientist TS Wallace barricades himself inside this house)."
    },
    "the_institute": {
        "quest_name": "The Molecular Level / Institute Storyline",
        "faction": "The Institute",
        "quest_fid": 0x0B1752,
        "default_type": "WAIT",
        "advice": "WAIT: Completely sealed subterranean headquarters. Accessible only after constructing the Signal Interceptor during 'The Molecular Level'."
    }
}


def evaluate_dungeon_decision(loc_id: str, loc_name: str, user_quests_set: set) -> dict:
    """
    Evaluates whether a dungeon or POI is safe to clear now, has an active quest,
    is tied to a future quest, or triggers a local quest.
    """
    # Exact key aliases for map markers that legitimately map to an interior quest hub
    poi_name_aliases = {
        "graygarden": "graygarden_homestead",
        "vault 81 atrium": "vault_81",
        "the shamrock taphouse": "shamrock_taphouse",
        "diamond city market": "diamond_city",
        "home plate": "diamond_city",
        "concord civic access": "concord_speakeasy",
        "park street station": "vault_114",
        "malden middle school": "vault_75",
        "abandoned shack": "federal_surveillance_center",
        "lonely chapel": "federal_ration_stockpile",
        "railroad hq": "old_north_church",
        "mass fusion executive suite": "mass_fusion_building",
        "rocky cave": "virgils_laboratory",
    }

    # Look up in database by ID, exact normalized name, or curated alias map (never arbitrary substrings)
    data = DUNGEON_QUEST_DATA.get(loc_id)
    if not data:
        norm_name = (loc_name or "").strip().lower()
        alias_id = poi_name_aliases.get(norm_name)
        if alias_id:
            data = DUNGEON_QUEST_DATA.get(alias_id)
        if not data:
            for k, v in DUNGEON_QUEST_DATA.items():
                if norm_name == k.replace("_", " "):
                    data = v
                    break

    # If location is not in specific database, it is a standalone Commonwealth POI!
    if not data:
        return {
            "status": "standalone",
            "badge_text": "🟢 SAFE TO CLEAR NOW",
            "badge_color": "#22ff55",
            "quest_name": "Standalone Location",
            "faction": "None",
            "advice": "Standalone Commonwealth location. No blocking main or faction quests. Safe to explore and loot immediately!"
        }

    q_fid = data.get("quest_fid")
    q_name = data.get("quest_name", "Unknown Quest")
    faction = data.get("faction", "None")

    # Check if quest is in player save
    is_in_save = (q_fid is not None and q_fid in user_quests_set)

    # 1. If currently active in player's save:
    if is_in_save:
        # Check if the quest is still active or completed
        # For our primary advisor, if it's currently active:
        return {
            "status": "active",
            "badge_text": "⚡ ACTIVE QUEST NOW",
            "badge_color": "#ffaa00",
            "quest_name": q_name,
            "faction": faction,
            "advice": f"You currently have this quest active in your log! Proceeding here directly advances '{q_name}'."
        }

    # 2. If it's a WAIT / Future quest:
    if data["default_type"] == "WAIT":
        return {
            "status": "wait",
            "badge_text": "⏳ WAIT / FUTURE QUEST",
            "badge_color": "#ff4444",
            "quest_name": q_name,
            "faction": faction,
            "advice": data["advice"]
        }

    # 3. If it's a LOCAL QUEST ON ARRIVAL:
    if data["default_type"] == "LOCAL_QUEST":
        return {
            "status": "local_quest",
            "badge_text": "⭐ LOCAL QUEST ON ARRIVAL",
            "badge_color": "#44ccff",
            "quest_name": q_name,
            "faction": faction,
            "advice": data["advice"]
        }

    # 4. Standalone / Safe to clear now:
    return {
        "status": "standalone",
        "badge_text": "🟢 SAFE TO CLEAR NOW",
        "badge_color": "#22ff55",
        "quest_name": q_name,
        "faction": faction,
        "advice": data["advice"]
    }
