# -*- coding: utf-8 -*-
"""
Fallout 4 Complete Collectibles Database (English Edition).
=========================================================
Exports:
  - ``COLLECTIBLES_LOCATIONS``: Curated list of Fallout 4 locations containing Bobbleheads,
    Skill Magazines, Unique Weapons/Armor, and special Vault/bunker collectibles.
  - ``ITEM_FORMIDS``: Verified Fallout4.esm FormIDs (and Misc item IDs) used for automatic
    binary detection from PC ``.fos`` saves AND PlayStation/Xbox Channel 3 inventory streams.
  - ``match_location(location_name, cell_id)``: Helper that maps save/protocol cell names
    to entries in ``COLLECTIBLES_LOCATIONS``.
"""

COLLECTIBLES_LOCATIONS = [
    {
        "id": "vault_111",
        "name": "Vault 111",
        "aliases": [
            "Vault 111",
            "Vault111Cryo",
            "Vault111Start"
        ],
        "region": "Northwestern Commonwealth",
        "items": [
            {
                "id": "mag_robco_1",
                "type": "magazine",
                "title": "RobCo Fun (Red Menace)",
                "effect": "Unlocks the 'Red Menace' retro arcade game holotape for your Pip-Boy",
                "where": "In the Overseer's Office – load the holotape from the terminal in the room (or from the cafeteria terminal)."
            },
            {
                "id": "uniq_cryolator",
                "type": "unique",
                "title": "Cryolator (Unique Cryo Heavy Weapon)",
                "effect": "Freezes enemies solid with cryo damage (requires Master Lockpicking or commanding Dogmeat to fetch it!)",
                "where": "Inside a locked wall case in the Overseer's Office."
            }
        ]
    },
    {
        "id": "sanctuary_hills",
        "name": "Sanctuary",
        "aliases": [
            "Sanctuary",
            "Sanctuary Hills",
            "SanctuaryRootCellar01",
            "Root Cellar"
        ],
        "region": "Northwestern Commonwealth",
        "items": [
            {
                "id": "special_book",
                "type": "special",
                "title": "You're SPECIAL! Book",
                "effect": "+1 permanent point to any S.P.E.C.I.A.L. attribute",
                "where": "In your pre-war home (Shaun's nursery), on the floor beneath the dresser."
            },
            {
                "id": "mag_grognak_1",
                "type": "magazine",
                "title": "Grognak the Barbarian #1",
                "effect": "+5% Critical Damage for Unarmed and Melee attacks permanently",
                "where": "In your pre-war home, resting on the kitchen counter."
            }
        ]
    },
    {
        "id": "red_rocket_cave",
        "name": "Mole Rat Den",
        "aliases": [
            "Mole Rat Den",
            "RedRocketCave01",
            "Red Rocket Truck Stop"
        ],
        "region": "Northwestern Commonwealth",
        "items": [
            {
                "id": "fc_redrocket",
                "type": "special",
                "title": "Fusion Core",
                "effect": "Fusion Core fuel for Power Armor and Gatling Lasers",
                "where": "At the very back of the mole rat den beneath Red Rocket Truck Stop."
            }
        ]
    },
    {
        "id": "museum_of_freedom",
        "name": "Museum of Freedom",
        "aliases": [
            "Museum of Freedom",
            "ConcordMuseum01",
            "ConcordMuseum"
        ],
        "region": "Northwestern Commonwealth (Concord)",
        "items": [
            {
                "id": "bbh_perception",
                "type": "bobblehead",
                "title": "Perception Bobblehead",
                "effect": "+1 Perception permanently",
                "where": "Museum of Freedom – top floor in the room where Preston Garvey is barricaded, on a small wooden table next to the broken terminal."
            },
            {
                "id": "mag_robcofun_2",
                "type": "magazine",
                "title": "RobCo Fun (Atomic Command)",
                "effect": "Unlocks the 'Atomic Command' game holotape for your Pip-Boy",
                "where": "Museum of Freedom – in the room with the terminal on the ground floor next to the front doors."
            },
            {
                "id": "pa_museum",
                "type": "power_armor",
                "title": "T-45 Power Armor + Fusion Core + Minigun",
                "effect": "Complete set of T-45 Power Armor with heavy Minigun",
                "where": "Museum of Freedom – on the rooftop next to the crashed military Vertibird."
            }
        ]
    },
    {
        "id": "concord_speakeasy",
        "name": "Concord Civic Access",
        "aliases": [
            "Concord Civic Access",
            "ConcordSpeakeasy",
            "ConcordUnderground01"
        ],
        "region": "Concord",
        "items": [
            {
                "id": "mag_taboo_1",
                "type": "magazine",
                "title": "Taboo Tattoos #1 (Eagle)",
                "effect": "Unlocks a unique eagle chest tattoo",
                "where": "In Concord Civic Access sewers – in the small maintenance room near the exit with the red door, next to a mattress."
            }
        ]
    },
    {
        "id": "usaf_olivia",
        "name": "USAF Satellite Station Olivia",
        "aliases": [
            "USAF Satellite Station Olivia",
            "USAFSatellite01"
        ],
        "region": "Northwestern Commonwealth",
        "items": [
            {
                "id": "mag_covert_1",
                "type": "magazine",
                "title": "U.S. Covert Operations Manual #1",
                "effect": "Permanently more difficult to detect while sneaking",
                "where": "USAF Satellite Station Olivia – in the locked basement security room next to the computer terminal."
            }
        ]
    },
    {
        "id": "thicket_excavations",
        "name": "Thicket Excavations",
        "aliases": [
            "Thicket Excavations",
            "ThicketExcavations01"
        ],
        "region": "Northwestern Commonwealth",
        "items": [
            {
                "id": "mag_taboo_2",
                "type": "magazine",
                "title": "Taboo Tattoos #2",
                "effect": "Unlocks a unique sailor skull tattoo",
                "where": "Thicket Excavations – inside the yellow mobile trailer perched on the quarry rim (near Sully Mathis), on a small table."
            }
        ]
    },
    {
        "id": "robotics_disposal",
        "name": "Robotics Disposal Ground",
        "aliases": [
            "Robotics Disposal Ground"
        ],
        "region": "Northwestern Commonwealth",
        "items": [
            {
                "id": "mag_hotrod_1",
                "type": "magazine",
                "title": "Hot Rodder #1 (Flame Job)",
                "effect": "Unlocks the Flame Job custom Power Armor paint scheme (+Agility)",
                "where": "Robotics Disposal Ground – inside the small office shack, on the desk next to the terminal."
            },
            {
                "id": "uniq_fatman_rdg",
                "type": "unique",
                "title": "Fat Man + Mini Nuke",
                "effect": "Catapults tactical mini-nuclear warheads",
                "where": "Robotics Disposal Ground – resting on scrap vehicle parts near the deactivated military Sentry Bot."
            }
        ]
    },
    {
        "id": "gorski_cabin",
        "name": "Gorski Cabin",
        "aliases": [
            "Gorski Cabin",
            "GorskiCabin01"
        ],
        "region": "Northwestern Commonwealth",
        "items": [
            {
                "id": "mag_wsg_1",
                "type": "magazine",
                "title": "Wasteland Survival Guide (Guide to Diamond City)",
                "effect": "Diamond City is permanently marked on your map",
                "where": "Gorski Cabin – downstairs in the underground fallout shelter beneath the floor hatch, on the desk beside the terminal."
            }
        ]
    },
    {
        "id": "walden_pond",
        "name": "Walden Pond",
        "aliases": [
            "Walden Pond",
            "WaldenPond01"
        ],
        "region": "Northwestern Commonwealth",
        "items": [
            {
                "id": "mag_junktown_1",
                "type": "magazine",
                "title": "Tales of a Junktown Jerky Vendor #1",
                "effect": "Permanently better buying and selling prices with merchants",
                "where": "Walden Pond – enter through the drainage pipe by the pond into the subterranean cavern, on a barrel next to the lantern."
            },
            {
                "id": "uniq_bigjim",
                "type": "unique",
                "title": "Big Jim (Unique Pipe Wrench)",
                "effect": "20% chance to cripple the target's legs on hit",
                "where": "Walden Pond – in the underground drainage cave on a wooden tool table next to the bed."
            }
        ]
    },
    {
        "id": "sunshine_tidings",
        "name": "Sunshine Tidings Co-op",
        "aliases": [
            "Sunshine Tidings Co-op",
            "Sunshine Tidings"
        ],
        "region": "Northwestern Commonwealth",
        "items": [
            {
                "id": "mag_wsg_9",
                "type": "magazine",
                "title": "Wasteland Survival Guide #9",
                "effect": "Permanently collect +1 extra meat from slain animals (Crucial for Survival mode!)",
                "where": "Inside the locked cabin on the far west side (next to the two silos), on the floor beside the mattress and metal cabinet."
            }
        ]
    },
    {
        "id": "super_duper_mart",
        "name": "Super Duper Mart",
        "aliases": [
            "Super Duper Mart",
            "LexingtonSuperDuperMart01",
            "SuperDuperMart01"
        ],
        "region": "Lexington",
        "items": [
            {
                "id": "mag_junktown_2",
                "type": "magazine",
                "title": "Tales of a Junktown Jerky Vendor #4",
                "effect": "Permanently better buying and selling prices with merchants",
                "where": "Super Duper Mart – on the magazine rack near the pharmacy counter in the northwest corner of the store."
            }
        ]
    },
    {
        "id": "switchboard",
        "name": "The Switchboard",
        "aliases": [
            "The Switchboard",
            "Switchboard01"
        ],
        "region": "Lexington (Railroad Quest: Tradecraft)",
        "items": [
            {
                "id": "mag_covert_2",
                "type": "magazine",
                "title": "U.S. Covert Operations Manual #2",
                "effect": "Permanently more difficult to detect while sneaking",
                "where": "In the Executive Offices, one flight of stairs above the main elevator room – on a desk beneath a green banker's lamp."
            },
            {
                "id": "uniq_deliverer",
                "type": "unique",
                "title": "Deliverer (Unique Silenced Pistol)",
                "effect": "25% lower AP cost in V.A.T.S. and increased accuracy",
                "where": "Awarded by Deacon at the end of the Railroad quest 'Tradecraft' inside the vault."
            }
        ]
    },
    {
        "id": "corvega_assembly_plant",
        "name": "Corvega Assembly Plant",
        "aliases": [
            "Corvega Assembly Plant",
            "CorvegaAssemblyPlant01",
            "Corvega"
        ],
        "region": "Lexington",
        "items": [
            {
                "id": "bbh_repair",
                "type": "bobblehead",
                "title": "Repair Bobblehead",
                "effect": "Fusion Cores last 10% longer permanently",
                "where": "Outdoors on the factory roof! Climb the blue catwalks to the top of the giant spherical Corvega globe, resting on the walkway tip."
            },
            {
                "id": "mag_grognak_2",
                "type": "magazine",
                "title": "Grognak the Barbarian #2",
                "effect": "+5% Critical Damage with unarmed and melee attacks",
                "where": "Inside the assembly plant, on the top floor where Raider boss Jared is located – on the desk next to the computer terminal."
            }
        ]
    },
    {
        "id": "arcjet_systems",
        "name": "ArcJet Systems",
        "aliases": [
            "ArcJet Systems",
            "ArcJetSystems01",
            "ArcJet01"
        ],
        "region": "Western Commonwealth",
        "items": [
            {
                "id": "mag_tesla_1",
                "type": "magazine",
                "title": "Tesla Science Magazine #1",
                "effect": "Energy weapons inflict +5% critical damage permanently",
                "where": "On the second floor of the office wing (CEO's Office), on the coffee table in front of the sofa next to the terminal."
            },
            {
                "id": "uniq_junkjet",
                "type": "unique",
                "title": "Junk Jet (Unique Heavy Weapon)",
                "effect": "Launches any miscellaneous junk from your inventory as deadly high-velocity projectiles!",
                "where": "In the engine core control room for the rocket thruster, on the table to the left of the viewing window."
            }
        ]
    },
    {
        "id": "cambridge_police_station",
        "name": "Cambridge Police Station",
        "aliases": [
            "Cambridge Police Station",
            "CambridgePD01"
        ],
        "region": "Cambridge",
        "items": [
            {
                "id": "mag_guns_cambridge",
                "type": "magazine",
                "title": "Guns and Bullets (\"Bear Proofing Your Campsite\")",
                "effect": "+5% Critical Damage with ballistic firearms permanently",
                "where": "Inside the station chief's office on the ground floor, locked inside the Expert Safe. (NOTE: The safe and magazine only spawn after the Brotherhood arrives on the Prydwen and reinforces the station!)"
            }
        ]
    },
    {
        "id": "college_square",
        "name": "College Square Station",
        "aliases": [
            "College Square",
            "College Square Station",
            "CollegeSquare01",
            "CollegeSquareStation01"
        ],
        "region": "Cambridge",
        "items": [
            {
                "id": "mag_live_love_1",
                "type": "magazine",
                "title": "Live & Love #2",
                "effect": "Companions do +5% damage.",
                "where": "Down in College Square Station, behind the ticket counter to the left before heading down the stairs – resting on top of the wall safe."
            }
        ]
    },
    {
        "id": "fraternal_post_115",
        "name": "Fraternal Post 115",
        "aliases": [
            "Fraternal Post 115",
            "FraternalPost11501",
            "FraternalPost01"
        ],
        "region": "Cambridge",
        "items": [
            {
                "id": "mag_guns_2",
                "type": "magazine",
                "title": "Guns and Bullets #2",
                "effect": "+5% Critical Damage with ballistic weapons permanently",
                "where": "On the stage in the main hall with American flags, on the lectern/podium at the microphone."
            }
        ]
    },
    {
        "id": "cambridge_polymer_labs",
        "name": "Cambridge Polymer Labs",
        "aliases": [
            "Cambridge Polymer Labs",
            "CambridgePolymerLabs01"
        ],
        "region": "Cambridge",
        "items": [
            {
                "id": "mag_msj_1",
                "type": "magazine",
                "title": "Massachusetts Surgical Journal #1",
                "effect": "Inflict +2% limb damage permanently",
                "where": "In the Director's Office on the top floor (accessed via the ventilation duct at the end of the research lab) – on the desk."
            },
            {
                "id": "uniq_piezonucleic",
                "type": "unique",
                "title": "Piezonucleic Power Armor Chest",
                "effect": "Radiation exposure increases Action Point refresh rate",
                "where": "Complete the polymer fabricator experiment using Unidentified Sample 611 (Gold), Unidentified Sample 3111 (Lithium Hydride), and U-238 (ignore decoy samples #49, #65, #413, #11317)!"
            }
        ]
    },
    {
        "id": "greenetech_genetics",
        "name": "Greenetech Genetics",
        "aliases": [
            "Greenetech Genetics",
            "GreenetechGenetics01"
        ],
        "region": "Cambridge (Main Quest: Hunter/Hunted)",
        "items": [
            {
                "id": "mag_msj_2",
                "type": "magazine",
                "title": "Massachusetts Surgical Journal #2",
                "effect": "Inflict +2% limb damage permanently",
                "where": "On the third floor lounge area along the catwalk bridge between offices, on a coffee table between two red sofas."
            }
        ]
    },
    {
        "id": "beantown_brewery",
        "name": "Beantown Brewery",
        "aliases": [
            "Beantown Brewery",
            "BeantownBrewery01"
        ],
        "region": "Cambridge / Western Commonwealth",
        "items": [
            {
                "id": "mag_picket_1",
                "type": "magazine",
                "title": "Picket Fences #1",
                "effect": "Unlocks white picket fencing for your settlements",
                "where": "In the suspended foreman's office hanging above the brewery vats (where Tower Tom camps) – on the floor beside the desk."
            }
        ]
    },
    {
        "id": "weston_water",
        "name": "Weston Water Treatment Plant",
        "aliases": [
            "Weston Water Treatment Plant",
            "WestonWaterTreatment01",
            "WestonWater01"
        ],
        "region": "Western Commonwealth",
        "items": [
            {
                "id": "mag_picket_2",
                "type": "magazine",
                "title": "Picket Fences #5",
                "effect": "Unlocks high-tech patio lighting in settlement workshop mode",
                "where": "Take the elevator down and enter the observation office above the generator floor – on top of a filing cabinet."
            }
        ]
    },
    {
        "id": "vault_75",
        "name": "Vault 75",
        "aliases": [
            "Vault 75",
            "Vault75",
            "Vault7501",
            "Malden Middle School"
        ],
        "region": "Malden (under Malden Middle School)",
        "items": [
            {
                "id": "bbh_science",
                "type": "bobblehead",
                "title": "Science Bobblehead",
                "effect": "Permanently gives one extra guess when hacking terminals",
                "where": "Vault 75 – in the basement laboratory overlooking the firing range, resting on the desk in the glass observation room."
            },
            {
                "id": "mag_grognak_3",
                "type": "magazine",
                "title": "Grognak the Barbarian #3",
                "effect": "+5% Critical Damage for unarmed and melee attacks",
                "where": "Vault 75 – in the subterranean combat simulator arena, on the bed inside the observation barracks."
            }
        ]
    },
    {
        "id": "med_tek_research",
        "name": "Med-Tek Research",
        "aliases": [
            "Med-Tek Research",
            "MedTekResearch01"
        ],
        "region": "Malden (MacCready's Companion Quest: Long Road Ahead)",
        "items": [
            {
                "id": "mag_msj_3",
                "type": "magazine",
                "title": "Massachusetts Surgical Journal #3",
                "effect": "Inflict +2% limb damage permanently",
                "where": "Deep in the secret sub-level lab (requires Jacob's password from MacCready), on the central table in the room where the cure is retrieved."
            }
        ]
    },
    {
        "id": "parsons_state_insane_asylum",
        "name": "Parsons State Insane Asylum",
        "aliases": [
            "Parsons State Insane Asylum",
            "Parsons State Administration",
            "Parsons State Basement",
            "ParsonsState01",
            "ParsonsState02",
            "ParsonsState03"
        ],
        "region": "Northeastern Commonwealth (The Secret of Cabot House)",
        "items": [
            {
                "id": "bbh_charisma",
                "type": "bobblehead",
                "title": "Charisma Bobblehead",
                "effect": "+1 Charisma permanently",
                "where": "In Jack Cabot's office on the ground floor near the elevator to the asylum wing, on the desk."
            },
            {
                "id": "mag_msj_4",
                "type": "magazine",
                "title": "Massachusetts Surgical Journal #4",
                "effect": "Inflict +2% limb damage permanently",
                "where": "Deep in the basement inside Lorenzo Cabot's containment chamber, on a small table beside his bed."
            }
        ]
    },
    {
        "id": "lynn_woods",
        "name": "Lynn Woods",
        "aliases": [
            "Lynn Woods"
        ],
        "region": "Northeastern Commonwealth",
        "items": [
            {
                "id": "mag_wsg_3",
                "type": "magazine",
                "title": "Wasteland Survival Guide (The Scrapyard)",
                "effect": "Access new decoration items in workshop settlements",
                "where": "Inside the largest wooden shack at the base of the stone tower, on the floor beside the sleeping bag."
            }
        ]
    },
    {
        "id": "saugus_ironworks",
        "name": "Saugus Ironworks",
        "aliases": [
            "Saugus Ironworks",
            "SaugusIronworks01",
            "SaugusIronworks02"
        ],
        "region": "Northeastern Commonwealth",
        "items": [
            {
                "id": "bbh_explosives",
                "type": "bobblehead",
                "title": "Explosives Bobblehead",
                "effect": "Permanently gain +15% damage with all explosives (grenades, mines, missiles)",
                "where": "In the Blast Furnace chamber where boss Slag is fought – on the catwalk directly behind Slag, on the console by the steam valves."
            },
            {
                "id": "mag_picket_3",
                "type": "magazine",
                "title": "Picket Fences #3",
                "effect": "Unlocks decorative statues to construct in your settlements",
                "where": "In the Blast Furnace area where Slag is fought, on the catwalk under the Steamer Trunk next to the furnace."
            },
            {
                "id": "uniq_shishkebab",
                "type": "unique",
                "title": "Shishkebab (Unique Flaming Katana)",
                "effect": "Inflicts physical and energy fire damage with lingering burn effects",
                "where": "Looted from the body of Forged boss Slag in the Blast Furnace."
            }
        ]
    },
    {
        "id": "dunwich_borers",
        "name": "Dunwich Borers",
        "aliases": [
            "Dunwich Borers",
            "DunwichBorers01",
            "DunwichBorers"
        ],
        "region": "Northeastern Commonwealth",
        "items": [
            {
                "id": "bbh_sneak",
                "type": "bobblehead",
                "title": "Sneak Bobblehead",
                "effect": "Permanently 10% harder to detect while sneaking",
                "where": "Dunwich Borers – at Station 4 deep underground, on a metal table next to a lantern right before descending into the flooded shaft."
            },
            {
                "id": "mag_awesome_1",
                "type": "magazine",
                "title": "Astoundingly Awesome Tales #3",
                "effect": "Take 5% less damage from robots permanently",
                "where": "At Station 3 at the bottom of the open pit, on a table beneath the terminal near the elevator shaft."
            },
            {
                "id": "uniq_kremvh",
                "type": "unique",
                "title": "Kremvh's Tooth (Sacrificial Blade)",
                "effect": "Targets take poison and severe bleeding damage from dark eldritch power",
                "where": "Submerged at the bottom of the deep flooded ritual altar pit past Station 4, resting beside two Mini Nukes."
            }
        ]
    },
    {
        "id": "rook_family_house",
        "name": "Rook Family House",
        "aliases": [
            "Rook Family House",
            "RookFamilyHouse01",
            "Barney's Bunker"
        ],
        "region": "Salem (Northeastern Commonwealth)",
        "items": [
            {
                "id": "mag_guns_3",
                "type": "magazine",
                "title": "Guns and Bullets #3",
                "effect": "Ballistic weapons inflict +5% critical damage permanently",
                "where": "Down in Barney Rook's basement bunker, on the metal desk next to the lantern."
            },
            {
                "id": "uniq_reba2",
                "type": "unique",
                "title": "Reba II (Unique Sniper Rifle)",
                "effect": "Exterminator's effect: Inflicts +50% extra damage against Mirelurks and bugs",
                "where": "Awarded by Barney Rook for activating his five perimeter turrets in Salem."
            }
        ]
    },
    {
        "id": "museum_of_witchcraft",
        "name": "Museum of Witchcraft",
        "aliases": [
            "Museum of Witchcraft",
            "MuseumOfWitchcraft01",
            "WitchcraftMuseum01"
        ],
        "region": "Salem",
        "items": [
            {
                "id": "mag_grognak_4",
                "type": "magazine",
                "title": "Grognak the Barbarian #4",
                "effect": "+5% Critical Damage for unarmed and melee attacks",
                "where": "On the upper floor in the southern adjacent room where the Deathclaw stalks, on the table with two candlesticks."
            }
        ]
    },
    {
        "id": "sandy_coves",
        "name": "Sandy Coves Convalescent Home",
        "aliases": [
            "Sandy Coves Convalescent Home",
            "SandyCoves01"
        ],
        "region": "Salem",
        "items": [
            {
                "id": "mag_msj_5",
                "type": "magazine",
                "title": "Massachusetts Surgical Journal #5",
                "effect": "Inflict +2% limb damage permanently",
                "where": "Behind the locked security door by reception directly to the left of the entrance (hack Novice terminal on counter) – on the shelf."
            }
        ]
    },
    {
        "id": "longneck_lukowskis",
        "name": "Longneck Lukowski's Cannery",
        "aliases": [
            "Longneck Lukowski's Cannery",
            "LongneckLukowskis01"
        ],
        "region": "Northeastern Coast",
        "items": [
            {
                "id": "bbh_barter",
                "type": "bobblehead",
                "title": "Barter Bobblehead",
                "effect": "Prices are permanently 5% better with all merchants",
                "where": "Longneck Lukowski's Cannery – in the catwalk office overlooking the canning floor, resting on top of the broken computer console."
            },
            {
                "id": "mag_junktown_3",
                "type": "magazine",
                "title": "Tales of a Junktown Jerky Vendor #3",
                "effect": "Permanently better buying and selling prices with merchants",
                "where": "In the catwalk office overlooking the canning floor, on the desk right beside the Barter Bobblehead."
            }
        ]
    },
    {
        "id": "mahkra_fishpacking",
        "name": "Mahkra Fishpacking",
        "aliases": [
            "Mahkra Fishpacking",
            "MahkraFishpacking01"
        ],
        "region": "Northeastern Coast",
        "items": [
            {
                "id": "mag_tesla_2",
                "type": "magazine",
                "title": "Tesla Science Magazine #2",
                "effect": "Energy weapons inflict +5% critical damage permanently",
                "where": "In the lowest basement freezer level, on a small table beside a mattress and a skeleton in the corner."
            }
        ]
    },
    {
        "id": "revere_satellite_array",
        "name": "Revere Satellite Array",
        "aliases": [
            "Revere Satellite Array"
        ],
        "region": "Northeastern Coast",
        "items": [
            {
                "id": "mag_covert_3",
                "type": "magazine",
                "title": "U.S. Covert Operations Manual #3",
                "effect": "Permanently harder to detect while sneaking",
                "where": "In the center satellite dish (the one without a roof), inside the shack on a small table next to a broken terminal."
            }
        ]
    },
    {
        "id": "revere_beach_station",
        "name": "Revere Beach Station",
        "aliases": [
            "Revere Beach Station",
            "RevereBeachStation01"
        ],
        "region": "Northeastern Coast",
        "items": [
            {
                "id": "mag_live_love_2",
                "type": "magazine",
                "title": "Live & Love #5",
                "effect": "Gain +1 Luck from alcohol when adventuring with a companion.",
                "where": "Inside the boiler room on the upper promenade of the subway station, resting on top of crates."
            }
        ]
    },
    {
        "id": "national_guard_training_yard",
        "name": "National Guard Training Yard",
        "aliases": [
            "National Guard Training Yard",
            "NationalGuardTrainingYard01",
            "NationalGuard01",
            "NationalGuard02"
        ],
        "region": "Malden / County Crossing",
        "items": [
            {
                "id": "mag_covert_4",
                "type": "magazine",
                "title": "U.S. Covert Operations Manual #4",
                "effect": "Permanently more difficult to detect while sneaking",
                "where": "Inside the National Guard Barracks, on a table in the ground-floor cafeteria/kitchen area."
            },
            {
                "id": "pa_natguard",
                "type": "power_armor",
                "title": "2x Power Armor Suits",
                "effect": "Full sets of leveled Power Armor (T-45 / T-51 / T-60)",
                "where": "One suit inside the Armory (requires Master terminal) and one inside the locked military shipping container out back."
            }
        ]
    },
    {
        "id": "bunker_hill",
        "name": "Bunker Hill",
        "aliases": [
            "Bunker Hill",
            "BunkerHill01",
            "Utility Basement"
        ],
        "region": "Charlestown",
        "items": [
            {
                "id": "mag_live_love_3",
                "type": "magazine",
                "title": "Live & Love #7",
                "effect": "Gain +25% XP from persuading men.",
                "where": "At the very top of the Bunker Hill Monument, on a small table next to the wall."
            }
        ]
    },
    {
        "id": "uss_constitution",
        "name": "USS Constitution",
        "aliases": [
            "USS Constitution",
            "USSConstitution01"
        ],
        "region": "Charlestown",
        "items": [
            {
                "id": "mag_covert_5",
                "type": "magazine",
                "title": "U.S. Covert Operations Manual #5",
                "effect": "Permanently more difficult to detect while sneaking",
                "where": "In the Captain's Cabin on the middle deck towards the stern, on the corner desk."
            },
            {
                "id": "uniq_broadsider",
                "type": "unique",
                "title": "Broadsider (Unique Naval Cannon)",
                "effect": "Fires authentic heavy naval cannonballs causing catastrophic impact damage",
                "where": "Awarded by Captain Ironsides upon completing 'Last Voyage of the U.S.S. Constitution'."
            }
        ]
    },
    {
        "id": "badtfel_regional_office",
        "name": "BADTFL Regional Office",
        "aliases": [
            "BADTFL Regional Office",
            "BADTFL01"
        ],
        "region": "Charlestown / East Boston",
        "items": [
            {
                "id": "mag_guns_4",
                "type": "magazine",
                "title": "Guns and Bullets #4",
                "effect": "Ballistic weapons inflict +5% critical damage permanently",
                "where": "In the police chief's office on the ground floor with the red carpet, on the desk."
            },
            {
                "id": "holotape_eddie_0",
                "type": "holotape",
                "title": "Eddie Winter Holotape 0",
                "effect": "Nick Valentine Case File - Keypad Code Part 0",
                "where": "Down in the basement holding cells, on top of a filing cabinet in the corner near the cell block."
            }
        ]
    },
    {
        "id": "pickman_gallery",
        "name": "Pickman Gallery",
        "aliases": [
            "Pickman Gallery",
            "PickmanGallery01"
        ],
        "region": "North End (Boston)",
        "items": [
            {
                "id": "bbh_lock_picking",
                "type": "bobblehead",
                "title": "Lock Picking Bobblehead",
                "effect": "Lockpicking is permanently easier (larger sweet spot on locks)",
                "where": "At the very bottom of the catacombs where Pickman is ambushed by raiders – on the ground between two brick pillars beside the flaming barrel."
            },
            {
                "id": "mag_awesome_4",
                "type": "magazine",
                "title": "Astoundingly Awesome Tales #10",
                "effect": "Gain +5 Poison Resistance.",
                "where": "In the cavern chamber at the bottom, on the right side of the metal staircase next to an overturned barrel."
            },
            {
                "id": "uniq_pickmans_blade",
                "type": "unique",
                "title": "Pickman's Blade (Unique Combat Knife)",
                "effect": "Stealthy and fast; targets take an additional 25 points of bleed damage",
                "where": "Reward from Pickman's safe behind his painting 'Picnic for Stanley' on the ground floor."
            }
        ]
    },
    {
        "id": "old_north_church",
        "name": "Old North Church",
        "aliases": [
            "Old North Church",
            "OldNorthChurch01",
            "Railroad HQ",
            "RailroadHQ01"
        ],
        "region": "North End (Boston)",
        "items": [
            {
                "id": "mag_awesome_5",
                "type": "magazine",
                "title": "Astoundingly Awesome Tales #5",
                "effect": "Do +5% damage with the Cryolator.",
                "where": "Inside Railroad HQ (password: RAILROAD on Freedom Trail ring in catacombs) – on the metal desk in the back of HQ, next to Tinker Tom's terminal."
            }
        ]
    },
    {
        "id": "cabot_house",
        "name": "Cabot House",
        "aliases": [
            "Cabot House",
            "CabotHouse01"
        ],
        "region": "Beacon Hill (Boston)",
        "items": [
            {
                "id": "mag_msj_6",
                "type": "magazine",
                "title": "Massachusetts Surgical Journal #6",
                "effect": "Inflict +2% limb damage permanently",
                "where": "On the top floor (3rd floor), in the bedroom far to the right – on the wooden desk."
            },
            {
                "id": "uniq_zetagun",
                "type": "unique",
                "title": "Zeta Gun + Mini Nuke",
                "effect": "Unique alien energy blaster with concussive energy waves",
                "where": "In Jack Cabot's basement laboratory after beginning his quests."
            }
        ]
    },
    {
        "id": "boston_mayoral_shelter",
        "name": "Boston Mayoral Shelter",
        "aliases": [
            "Boston Mayoral Shelter",
            "BostonMayoralShelter01"
        ],
        "region": "Western Commonwealth",
        "items": [
            {
                "id": "mag_awesome_1_regen",
                "type": "magazine",
                "title": "Astoundingly Awesome Tales #1",
                "effect": "Automatically regenerate 1 Health point per minute",
                "where": "At the bottom of the bunker, in the lower bedroom/nursery – on the small table next to the mattress."
            }
        ]
    },
    {
        "id": "fort_hagen",
        "name": "Fort Hagen",
        "aliases": [
            "Fort Hagen",
            "Fort Hagen Command Center",
            "FortHagen01",
            "FortHagen02"
        ],
        "region": "Western Commonwealth (Main Quest: Reunions)",
        "items": [
            {
                "id": "bbh_energy_weapons",
                "type": "bobblehead",
                "title": "Energy Weapons Bobblehead",
                "effect": "Permanently gain +25% Critical Damage with energy weapons",
                "where": "In Fort Hagen Command Center kitchen, on a small table between two refrigerators."
            },
            {
                "id": "mag_guns_5",
                "type": "magazine",
                "title": "Guns and Bullets #5",
                "effect": "+5% Critical Damage with ballistic firearms permanently",
                "where": "In the first section (Fort Hagen): on the upper east side in the kitchen/mess hall – on the round table."
            },
            {
                "id": "mag_covert_6",
                "type": "magazine",
                "title": "U.S. Covert Operations Manual #6",
                "effect": "Permanently harder to detect while sneaking",
                "where": "In the Command Center: in the bedroom adjacent to the chamber where you confront Kellogg – on the nightstand beside the bed."
            },
            {
                "id": "uniq_kelloggs_pistol",
                "type": "unique",
                "title": "Kellogg's Pistol (.44 Revolver)",
                "effect": "Relentless legendary effect: Refills all Action Points on a Critical Hit!",
                "where": "Looted from Kellogg's body after defeating him in the command center."
            },
            {
                "id": "mag_robcofun_pipfall",
                "type": "magazine",
                "title": "RobCo Fun (Pipfall)",
                "effect": "Unlocks the 'Pipfall' retro arcade game holotape for your Pip-Boy",
                "where": "Under the computer console in the room where you confront Kellogg."
            }
        ]
    },
    {
        "id": "federal_ration_stockpile",
        "name": "Federal Ration Stockpile",
        "aliases": [
            "Federal Ration Stockpile",
            "FederalRationStockpile01",
            "Lonely Chapel",
            "LonelyChapel01"
        ],
        "region": "Western Commonwealth",
        "items": [
            {
                "id": "mag_covert_7",
                "type": "magazine",
                "title": "U.S. Covert Operations Manual #7",
                "effect": "Permanently more difficult to detect while sneaking",
                "where": "Deep in the underground tunnel network in Red Tourette's living quarters, on the coffee table."
            }
        ]
    },
    {
        "id": "vault_81",
        "name": "Vault 81",
        "aliases": [
            "Vault 81",
            "Vault81",
            "Vault8101",
            "Vault81Secret",
            "Secret Vault 81"
        ],
        "region": "Central Commonwealth (west of Diamond City)",
        "items": [
            {
                "id": "bbh_medicine",
                "type": "bobblehead",
                "title": "Medicine Bobblehead",
                "effect": "Stimpaks permanently heal 10% more damage",
                "where": "Vault 81 – in the secret medical laboratory (during 'Hole in the Wall'), on the desk in Curie's corner."
            },
            {
                "id": "mag_taboo_3",
                "type": "magazine",
                "title": "Taboo Tattoos #3 (Skulls Are Cool)",
                "effect": "Unlocks a unique skull tattoo",
                "where": "At Horatio the barber in Vault 81 – on a rolling cart with mirror inside the salon."
            },
            {
                "id": "uniq_overseers_guardian",
                "type": "unique",
                "title": "Overseer's Guardian (Unique Combat Rifle)",
                "effect": "Two-shot legendary effect: Fires an additional projectile with every shot!",
                "where": "Purchased from Alexis Combes in the Vault 81 market depot."
            }
        ]
    },
    {
        "id": "diamond_city",
        "name": "Diamond City",
        "aliases": [
            "Diamond City",
            "Diamond City Market",
            "Security Office",
            "DmndSecurity01",
            "Valentine Detective Agency",
            "DmndValentines01",
            "Fallon's Basement",
            "DmndFallons01",
            "Schoolhouse",
            "DmndSchoolhouse01"
        ],
        "region": "Boston",
        "items": [
            {
                "id": "mag_robcofun_3",
                "type": "magazine",
                "title": "RobCo Fun (Zeta Invaders)",
                "effect": "Unlocks the 'Zeta Invaders' retro arcade game holotape for your Pip-Boy",
                "where": "Inside the Valentine Detective Agency (Nick Valentine's office) – on the desk next to Ellie Perkins."
            },
            {
                "id": "holotape_eddie_1",
                "type": "holotape",
                "title": "Eddie Winter Holotape 1",
                "effect": "Nick Valentine Case File - Keypad Code Part 1",
                "where": "Given to you directly by Nick Valentine when you reach high affinity (750+ / Admired) and he starts his personal quest 'Long Time Coming' (originally filed in his Diamond City agency)."
            },
            {
                "id": "mag_live_love_4",
                "type": "magazine",
                "title": "Live & Love #9",
                "effect": "Robot companions inflict +5% damage.",
                "where": "Inside the Diamond City Schoolhouse, on the ground floor in the sleeping quarters – on the nightstand between the bunk beds."
            }
        ]
    },
    {
        "id": "vault_114",
        "name": "Vault 114",
        "aliases": [
            "Vault 114",
            "Vault114",
            "Vault11401",
            "Vault11402",
            "Park Street Station",
            "ParkStreetStation01"
        ],
        "region": "Boston Common (Main Quest: Unlikely Valentine)",
        "items": [
            {
                "id": "bbh_speech",
                "type": "bobblehead",
                "title": "Speech Bobblehead",
                "effect": "All vendors have 100 more caps for bartering permanently",
                "where": "Vault 114 – resting on the desk in the Overseer's Office where Nick Valentine is held hostage."
            },
            {
                "id": "mag_awesome_6",
                "type": "magazine",
                "title": "Astoundingly Awesome Tales #7",
                "effect": "Gain +5 Action Points.",
                "where": "In the blocked hallway in the residential wing beneath the 'Laundry' sign, resting on a shipping container."
            }
        ]
    },
    {
        "id": "boston_public_library",
        "name": "Boston Public Library",
        "aliases": [
            "Boston Public Library",
            "BostonPublicLibrary01"
        ],
        "region": "Back Bay (Boston)",
        "items": [
            {
                "id": "bbh_intelligence",
                "type": "bobblehead",
                "title": "Intelligence Bobblehead",
                "effect": "+1 Intelligence permanently",
                "where": "Boston Public Library – in the northwest computer control room on the second floor, resting on top of the computer bank."
            },
            {
                "id": "mag_msj_7",
                "type": "magazine",
                "title": "Massachusetts Surgical Journal #7",
                "effect": "Inflict +2% limb damage permanently",
                "where": "Redeem from the Book Return Terminal in the southeast room (costs 50 Overdue Book tokens)!"
            }
        ]
    },
    {
        "id": "hubris_comics",
        "name": "Hubris Comics",
        "aliases": [
            "Hubris Comics",
            "HubrisComics01"
        ],
        "region": "Boston Common / Back Bay",
        "items": [
            {
                "id": "mag_awesome_7",
                "type": "magazine",
                "title": "Astoundingly Awesome Tales #4",
                "effect": "Do +5% damage with the Alien Blaster.",
                "where": "On the top floor (4th floor, just before the TV studio with the Glowing One ghoul), in the star dressing room – on the vanity table."
            },
            {
                "id": "mag_unstoppables_1",
                "type": "magazine",
                "title": "Unstoppables #1",
                "effect": "+1% chance to completely avoid all damage from an attack",
                "where": "Right on the front cash register counter as you enter the ground floor (Silver Shroud armor/gun is on the top floor studio!)."
            },
            {
                "id": "uniq_grognak_axe",
                "type": "unique",
                "title": "Grognak's Axe (Unique Battleaxe)",
                "effect": "Hits cause stagger and targets take bleeding damage with reduced AP cost",
                "where": "Hubris Comics – in the display case behind the front register on the ground floor (Advanced lock)."
            },
            {
                "id": "uniq_silver_shroud_costume",
                "type": "unique",
                "title": "Silver Shroud Costume & Hat",
                "effect": "Quest item for Kent Connolly ('The Silver Shroud') — upgraded by Kent into high-DR Silver Shroud Armor (+1 AGI, +1 PER, -15% human dmg)",
                "where": "Hubris Comics – on the top floor (4th floor) TV studio, on the mannequin next to the camera."
            },
            {
                "id": "uniq_silver_shroud_prop_gun",
                "type": "special",
                "title": "Silver Submachine Gun Prop",
                "effect": "Optional Silver Shroud collectible for Kent Connolly — Kent converts it into a working Silver Submachine Gun!",
                "where": "Hubris Comics – on the top floor (4th floor) TV studio, inside the studio display/set area."
            },
            {
                "id": "uniq_silver_shroud_photo",
                "type": "special",
                "title": "Silver Shroud Photo (Kent Connolly)",
                "effect": "Optional Silver Shroud memorabilia for Kent Connolly in The Memory Den (bonus caps & dialogue during 'The Silver Shroud')",
                "where": "Hubris Comics – on the 2nd floor, on a table/desk in the display room."
            }
        ]
    },
    {
        "id": "trinity_tower",
        "name": "Trinity Tower",
        "aliases": [
            "Trinity Tower",
            "TrinityTower01"
        ],
        "region": "Back Bay (Boston)",
        "items": [
            {
                "id": "bbh_melee",
                "type": "bobblehead",
                "title": "Melee Bobblehead",
                "effect": "Permanently gain +25% Critical Damage with melee weapons",
                "where": "Trinity Tower – at the absolute pinnacle, on a table inside the cage holding Rex Goodman and Strong."
            }
        ]
    },
    {
        "id": "mass_fusion_building",
        "name": "Mass Fusion Building",
        "aliases": [
            "Mass Fusion Building",
            "Mass Fusion Executive Suite",
            "MassFusion01",
            "MassFusion02"
        ],
        "region": "Financial District (Boston)",
        "items": [
            {
                "id": "bbh_strength",
                "type": "bobblehead",
                "title": "Strength Bobblehead",
                "effect": "Permanently gain +1 Strength",
                "where": "Mass Fusion Building – on the fifth-floor executive mezzanine, resting atop the giant metal statue overlooking the atrium."
            },
            {
                "id": "mag_tesla_3",
                "type": "magazine",
                "title": "Tesla Science Magazine #3",
                "effect": "+5% Critical Damage with energy weapons",
                "where": "Take the glass atrium lift to the upper Executive Suite; on the top office floor, resting on the computer desk beside the floor-to-ceiling windows."
            },
            {
                "id": "uniq_freefall_legs",
                "type": "unique",
                "title": "Freefall Legs (Unique Combat Armor Legs)",
                "effect": "Completely eliminates all falling damage when both leg pieces are equipped!",
                "where": "Mass Fusion Building – hidden in a locked safe in a 28th-floor executive office, accessible with a jetpack."
            }
        ]
    },
    {
        "id": "fens_street_sewer",
        "name": "Fens Street Sewer",
        "aliases": [
            "Fens Street Sewer",
            "FensStreetSewer01"
        ],
        "region": "Fenway (near Diamond City)",
        "items": [
            {
                "id": "mag_tumblers_1",
                "type": "magazine",
                "title": "Tumblers Today #1",
                "effect": "Lockpicking is permanently easier",
                "where": "In the sewer cell block where the serial killer arranged skeletons – on a small cabinet beside the holotape."
            }
        ]
    },
    {
        "id": "goodneighbor",
        "name": "Goodneighbor",
        "aliases": [
            "Goodneighbor",
            "The Memory Den",
            "GoodneighborTheMemoryDen",
            "GoodneighborTheMemoryDen01",
            "The Third Rail",
            "GoodneighborTheThirdRail",
            "Hotel Rexford",
            "GoodneighborHotelRexford",
            "Old State House",
            "GoodneighborOldStateHouse",
            "Bobbi's Place",
            "GoodneighborBobbisPlace"
        ],
        "region": "Theater / Financial District (Boston)",
        "items": [
            {
                "id": "mag_robcofun_4",
                "type": "magazine",
                "title": "RobCo Fun (Grognak & the Ruby Ruins)",
                "effect": "Unlocks the 'Grognak & the Ruby Ruins' retro RPG game holotape for your Pip-Boy",
                "where": "In the Memory Den basement where Dr. Amari works, on the metal desk at the back."
            },
            {
                "id": "mag_live_love_5",
                "type": "magazine",
                "title": "Live & Love #5",
                "effect": "Gain +5% XP while traveling with a companion permanently!",
                "where": "Inside Hotel Rexford in Goodneighbor: directly to the right on the bar counter in the lobby as you enter."
            },
            {
                "id": "mag_live_love_6",
                "type": "magazine",
                "title": "Live & Love #6",
                "effect": "Companions gain +5 Damage Resistance and Energy Resistance.",
                "where": "Inside The Third Rail bar in Goodneighbor: go down the stairs and into the men's restroom (door behind bartender Whitechapel Charlie) – on the vanity table in the back."
            }
        ]
    },
    {
        "id": "faneuil_hall",
        "name": "Faneuil Hall",
        "aliases": [
            "Faneuil Hall",
            "FaneuilHall01"
        ],
        "region": "Financial District (Boston)",
        "items": [
            {
                "id": "mag_live_love_7",
                "type": "magazine",
                "title": "Live & Love #1",
                "effect": "Companions gain +10 health.",
                "where": "At the top in the attic of Faneuil Hall (just before the door leading to the roof) – on a small side table by the sofa."
            }
        ]
    },
    {
        "id": "combat_zone",
        "name": "Combat Zone",
        "aliases": [
            "Combat Zone",
            "CombatZone01"
        ],
        "region": "Theater District (Boston)",
        "items": [
            {
                "id": "mag_picket_4",
                "type": "magazine",
                "title": "Picket Fences #4 (Modern Lawn Care!)",
                "effect": "Unlocks potted plants and decorative topiary for your settlements (plus Cait can be recruited here!)",
                "where": "At the edge of the fighting cage in Combat Zone – on a table with beer bottles to the left of the stairs leading to the cage."
            }
        ]
    },
    {
        "id": "boy_lston_club",
        "name": "Boylston Club",
        "aliases": [
            "Boylston Club",
            "BoylstonClub01"
        ],
        "region": "Boston Common",
        "items": [
            {
                "id": "mag_grognak_5",
                "type": "magazine",
                "title": "Grognak the Barbarian #5",
                "effect": "+5% Critical Damage with unarmed and melee attacks",
                "where": "In the upper lounge of the exclusive gentlemen's club, on the low table in the corner surrounded by armchairs."
            }
        ]
    },
    {
        "id": "medford_memorial_hospital",
        "name": "Medford Memorial Hospital",
        "aliases": [
            "Medford Memorial Hospital",
            "MedfordMemorial01"
        ],
        "region": "Northern Commonwealth / Malden",
        "items": [
            {
                "id": "mag_msj_8",
                "type": "magazine",
                "title": "Massachusetts Surgical Journal #8",
                "effect": "Inflict +2% limb damage permanently",
                "where": "Inside the filing/storage room on the west side balcony above the main lobby (accessible via the upper walkway / locked door), on a shelf."
            }
        ]
    },
    {
        "id": "vault_95",
        "name": "Vault 95",
        "aliases": [
            "Vault 95",
            "Vault95",
            "Vault9501"
        ],
        "region": "Glowing Sea Border (Cait's companion quest: Benign Intervention)",
        "items": [
            {
                "id": "bbh_big_guns",
                "type": "bobblehead",
                "title": "Big Guns Bobblehead",
                "effect": "+25% Critical Damage with heavy weapons (Minigun, Gatling Laser, Fat Man, Missile Launcher)",
                "where": "In the Living Quarters (north side of the vault): go up a flight of stairs and into the room with a broken wall breach – resting on top of a radio."
            }
        ]
    },
    {
        "id": "poseidon_energy",
        "name": "Poseidon Energy",
        "aliases": [
            "Poseidon Energy",
            "PoseidonEnergy01"
        ],
        "region": "Southeastern Commonwealth (Quincy/Coast)",
        "items": [
            {
                "id": "bbh_endurance",
                "type": "bobblehead",
                "title": "Endurance Bobblehead",
                "effect": "Permanently gain +1 Endurance",
                "where": "Poseidon Energy – in the central metal catwalk office suspended above the main turbine chamber, on the desk."
            },
            {
                "id": "mag_tesla_4",
                "type": "magazine",
                "title": "Tesla Science #4",
                "effect": "Energy weapons inflict +5% critical damage permanently",
                "where": "Inside the central metal catwalk office suspended above the main turbine chamber, on the desk next to the terminal (right beside the Endurance Bobblehead)."
            }
        ]
    },
    {
        "id": "quincy_ruins",
        "name": "Quincy Police Station",
        "aliases": [
            "Quincy Ruins",
            "Quincy Police Station",
            "QuincyPD01"
        ],
        "region": "Southeastern Commonwealth",
        "items": [
            {
                "id": "mag_guns_6",
                "type": "magazine",
                "title": "Guns and Bullets #6",
                "effect": "Ballistic weapons inflict +5% critical damage permanently",
                "where": "Up on the highway overpass command trailer suspended between the freeway spans, on the desk."
            },
            {
                "id": "holotape_eddie_3",
                "type": "holotape",
                "title": "Eddie Winter Holotape 3",
                "effect": "Nick Valentine Case File - Keypad Code Part 3",
                "where": "Downstairs in the basement holding cells, inside a metal locker at the far end of the cell row."
            }
        ]
    },
    {
        "id": "wreck_of_the_fms_northern_star",
        "name": "Wreck of the FMS Northern Star",
        "aliases": [
            "Wreck of the FMS Northern Star",
            "FMSNorthernStar"
        ],
        "region": "Southeastern Coast (Warwick)",
        "items": [
            {
                "id": "bbh_agility",
                "type": "bobblehead",
                "title": "Agility Bobblehead",
                "effect": "Permanently gain +1 Agility",
                "where": "Wreck of the FMS Northern Star – at the very tip of the ship's bow on the wooden catwalk plank overlooking the ocean."
            },
            {
                "id": "mag_junktown_4",
                "type": "magazine",
                "title": "Tales of a Junktown Jerky Vendor #4",
                "effect": "Permanently better buying and selling prices with merchants",
                "where": "On the ship deck of FMS Northern Star, on a metal table with umbrella on the upper platform."
            }
        ]
    },
    {
        "id": "spectacle_island",
        "name": "Spectacle Island",
        "aliases": [
            "Spectacle Island"
        ],
        "region": "Southeastern Coast",
        "items": [
            {
                "id": "bbh_luck",
                "type": "bobblehead",
                "title": "Luck Bobblehead",
                "effect": "Permanently gain +1 Luck",
                "where": "Spectacle Island – inside the locker on the wheelhouse deck of the green tugboat beached on the southern shore."
            }
        ]
    },
    {
        "id": "atom_cats_garage",
        "name": "Atom Cats Garage",
        "aliases": [
            "Atom Cats Garage"
        ],
        "region": "Southeastern Coast",
        "items": [
            {
                "id": "bbh_unarmed",
                "type": "bobblehead",
                "title": "Unarmed Bobblehead",
                "effect": "Permanently gain +25% Critical Damage with unarmed strikes",
                "where": "Atom Cats Garage – resting on the hood of the rusty yellow convertible sedan inside the main garage workshop."
            },
            {
                "id": "mag_hotrod_2",
                "type": "magazine",
                "title": "Hot Rodder #2 (Shark Paint)",
                "effect": "Unlocks the Shark paint scheme for Power Armor",
                "where": "Inside Zeke's trailer behind the garage, on the nightstand next to the bed."
            }
        ]
    },
    {
        "id": "gunners_plaza",
        "name": "Gunners Plaza",
        "aliases": [
            "Gunners Plaza",
            "GunnersPlaza01",
            "GunnersPlaza02"
        ],
        "region": "Southern Commonwealth",
        "items": [
            {
                "id": "bbh_small_guns",
                "type": "bobblehead",
                "title": "Small Guns Bobblehead",
                "effect": "Permanently gain +25% Critical Damage with ballistic small arms",
                "where": "Gunners Plaza – on the broadcast desk in the recording studio on the first floor (opened with recording room key)."
            },
            {
                "id": "mag_guns_7",
                "type": "magazine",
                "title": "Guns and Bullets #7",
                "effect": "Ballistic weapons inflict +5% critical damage permanently",
                "where": "On the mezzanine lounge on the southeast side with the sofas and pool table, on the coffee table."
            }
        ]
    },
    {
        "id": "milton_general_hospital",
        "name": "Milton General Hospital",
        "aliases": [
            "Milton General Hospital",
            "MiltonGeneral01",
            "Milton Parking Garage"
        ],
        "region": "Southern Commonwealth (The Silver Shroud)",
        "items": [
            {
                "id": "mag_unstoppables_2",
                "type": "magazine",
                "title": "Unstoppables #2",
                "effect": "+1% chance to completely avoid damage",
                "where": "Halfway through the hospital on the 2nd floor, in a room with broken mannequins and bookshelves – on the low shelf by the wall."
            },
            {
                "id": "mag_hotrod_3",
                "type": "magazine",
                "title": "Hot Rodder #3 (Hot Pink)",
                "effect": "Unlocks the Hot Pink custom Power Armor paint scheme (+Agility)",
                "where": "In the Milton Parking Garage opposite the hospital (the trap maze labyrinth) – at the very top in the reward bedroom with the bed."
            }
        ]
    },
    {
        "id": "fallons_department_store",
        "name": "Fallon's Department Store",
        "aliases": [
            "Fallon's Department Store",
            "FallonsDepartmentStore01"
        ],
        "region": "Southern Commonwealth (near Milton General)",
        "items": [
            {
                "id": "mag_la_coiffe_1",
                "type": "magazine",
                "title": "La Coiffe #1 (Megaton Hair)",
                "effect": "Unlocks the Megaton hairstyle at any barber",
                "where": "On the 3rd floor (top floor) on the west side, in a locker/office room with an octagonal table."
            }
        ]
    },
    {
        "id": "shaw_high_school",
        "name": "Shaw High School",
        "aliases": [
            "Shaw High School",
            "ShawHighSchool01"
        ],
        "region": "Southern Commonwealth",
        "items": [
            {
                "id": "mag_unstoppables_3",
                "type": "magazine",
                "title": "Unstoppables #3",
                "effect": "+1% chance to completely avoid all damage from an attack",
                "where": "Inside the library where the Super Mutant boss and a captive raider are caged – on the long office table in the small side room."
            }
        ]
    },
    {
        "id": "suffolk_county_charter_school",
        "name": "Suffolk County Charter School",
        "aliases": [
            "Suffolk County Charter School",
            "SuffolkCountyCharterSchool01"
        ],
        "region": "Southern Coast",
        "items": [
            {
                "id": "mag_unstoppables_4",
                "type": "magazine",
                "title": "Unstoppables #4",
                "effect": "+1% chance to completely avoid all damage from an attack",
                "where": "On the top floor (3rd floor) in the far classroom/library – on a desk by the window."
            }
        ]
    },
    {
        "id": "university_point",
        "name": "University Point: Sedgwick Hall",
        "aliases": [
            "University Point",
            "University Point: Sedgwick Hall",
            "UniversityPoint01",
            "UniversityPoint02"
        ],
        "region": "Southeastern Commonwealth",
        "items": [
            {
                "id": "mag_tesla_5",
                "type": "magazine",
                "title": "Tesla Science Magazine #5",
                "effect": "+5% Critical Damage with energy weapons permanently",
                "where": "Inside Sedgwick Hall (main building with Synths): head to the top floor and cross the wooden planks to the computer lab in the northeast corner – on a small table."
            },
            {
                "id": "uniq_prototype_up77",
                "type": "unique",
                "title": "Prototype UP77 'Limitless Potential' (Unique Laser Rifle)",
                "effect": "Neverending legendary effect: Unlimited magazine capacity (never needs reloading!)",
                "where": "In the secret hidden mayor's vault inside the Credit Union bank basement."
            }
        ]
    },
    {
        "id": "shamrock_taphouse",
        "name": "Shamrock Taphouse",
        "aliases": [
            "Shamrock Taphouse",
            "The Shamrock Taphouse",
            "ShamrockTaphouse01"
        ],
        "region": "Waterfront (Boston)",
        "items": [
            {
                "id": "mag_total_hack_2",
                "type": "magazine",
                "title": "Total Hack #2 (Spotlight Override)",
                "effect": "Unlocks spotlight override software for your Pip-Boy",
                "where": "On the ground floor bar counter in the game room, held in the hands of a mannequin standing to the right of the pool table."
            },
            {
                "id": "uniq_drinking_buddy",
                "type": "unique",
                "title": "Drinkin' Buddy (Brewing Protectron)",
                "effect": "Dispenses ice-cold beer and chilled Nuka-Cola daily, tells jokes, and can be sent to any of your settlements!",
                "where": "In the basement brewery beneath Shamrock Taphouse."
            }
        ]
    },
    {
        "id": "harbormaster_hotel",
        "name": "Harbormaster Hotel",
        "aliases": [
            "Harbormaster Hotel",
            "Waterfront12"
        ],
        "region": "Waterfront (Boston)",
        "items": [
            {
                "id": "note_harbormaster",
                "type": "special",
                "title": "Rooftop Sniper Post & Steamer Trunk",
                "effect": "Rooftop sniper vantage point and boss Steamer Trunk",
                "where": "Take the elevator to the penthouse roof terrace."
            }
        ]
    },
    {
        "id": "gwinnett_brewery",
        "name": "Gwinnett Brewery",
        "aliases": [
            "Gwinnett Brewery",
            "Gwinnett Restaurant",
            "The Gwinnett Restaurant",
            "GwinnettBrewery01",
            "GwinnettRestaurant01"
        ],
        "region": "South Boston",
        "items": [
            {
                "id": "mag_junktown_5",
                "type": "magazine",
                "title": "Tales of a Junktown Jerky Vendor #5",
                "effect": "Better buying and selling prices with vendors",
                "where": "Inside the brewery, climb the pipes and catwalks to the suspended office hanging above the vats, on the metal desk."
            }
        ]
    },
    {
        "id": "south_boston_military_checkpoint",
        "name": "South Boston Military Checkpoint",
        "aliases": [
            "South Boston Military Checkpoint"
        ],
        "region": "South Boston",
        "items": [
            {
                "id": "mag_guns_8",
                "type": "magazine",
                "title": "Guns and Bullets #8",
                "effect": "+5% Critical Damage with ballistic weapons permanently",
                "where": "Inside the guard shack, on the metal desk along the east wall (plus a Power Armor frame in the security cage outside!)."
            }
        ]
    },
    {
        "id": "andrew_station",
        "name": "Andrew Station",
        "aliases": [
            "Andrew Station",
            "AndrewStation01",
            "Eddie Winter's Hideout"
        ],
        "region": "South Boston",
        "items": [
            {
                "id": "uniq_eddie_peace",
                "type": "unique",
                "title": "Eddie's Peace (Unique .44 Pistol)",
                "effect": "Inflicts +50% limb damage to enemies (Nick Valentine's companion quest reward)",
                "where": "Deep in Andrew Station behind the keypad-locked bunker door."
            }
        ]
    },
    {
        "id": "the_castle",
        "name": "The Castle",
        "aliases": [
            "The Castle",
            "CastleTunnel01",
            "Fort Independence"
        ],
        "region": "South Boston",
        "items": [
            {
                "id": "mag_guns_9",
                "type": "magazine",
                "title": "Guns and Bullets #9",
                "effect": "+5% Critical Damage with ballistic weapons permanently",
                "where": "In the center of the courtyard inside the radio tent – on the desk beside the radio transmitter."
            },
            {
                "id": "uniq_last_minute",
                "type": "unique",
                "title": "The Last Minute (Unique Gauss Rifle)",
                "effect": "Crippling legendary effect: Inflicts +50% extra limb damage",
                "where": "Purchased from Ronnie Shaw after completing 'Old Guns' (a free Fat Man is also in the armory!)."
            }
        ]
    },
    {
        "id": "halluci_gen",
        "name": "HalluciGen, Inc.",
        "aliases": [
            "HalluciGen, Inc.",
            "HalluciGen01"
        ],
        "region": "Back Bay (Boston)",
        "items": [
            {
                "id": "mag_tesla_6",
                "type": "magazine",
                "title": "Tesla Science Magazine #6",
                "effect": "Energy weapons inflict +5% critical damage permanently",
                "where": "In the northeast observation laboratory with the Tesla coils, on the metal workbench."
            }
        ]
    },
    {
        "id": "virgils_laboratory",
        "name": "Virgil's Laboratory",
        "aliases": [
            "Virgil's Laboratory",
            "VirgilsLab01",
            "Rocky Cave"
        ],
        "region": "The Glowing Sea",
        "items": [
            {
                "id": "mag_tesla_7",
                "type": "magazine",
                "title": "Tesla Science Magazine #7",
                "effect": "+5% Critical Damage with energy weapons permanently",
                "where": "Inside Virgil's cave in the Glowing Sea – on the broken metal table directly to the left of the broken Protectron and refrigerator."
            }
        ]
    },
    {
        "id": "the_institute",
        "name": "The Institute",
        "aliases": [
            "The Institute",
            "InstituteConcourse",
            "InstituteOldRobotics",
            "Old Robotics",
            "InstituteBioScience",
            "InstituteFEVLab",
            "InstituteAdvancedSystems"
        ],
        "region": "Under CIT Ruins",
        "items": [
            {
                "id": "mag_awesome_institute",
                "type": "magazine",
                "title": "Astoundingly Awesome Tales #9",
                "effect": "Your canine companion permanently takes 10% less damage.",
                "where": "In Madison Holdren's private quarters (reached from the Concourse via the stairs above BioScience) – out on the small triangular balcony, resting on the table."
            }
        ]
    },
    {
        "id": "vault_88",
        "name": "Vault 88",
        "aliases": [
            "Vault 88",
            "DLC06VaultWorkshop",
            "Quincy Quarries"
        ],
        "region": "Vault-Tec Workshop DLC",
        "items": [
            {
                "id": "pa_vault88",
                "type": "power_armor",
                "title": "X-01 / Leveled Power Armor + 4+ Fusion Cores + 3 Mini Nukes",
                "effect": "Abundant rare settlement resources, uranium ore, and a complete set of leveled Power Armor",
                "where": "Uncovered while excavating the sealed tunnel sectors (the North-East Sector and the Water Pump Chamber) within Vault 88."
            }
        ]
    },
    {
        "id": "acadia_far_harbor",
        "name": "Acadia",
        "aliases": [
            "Acadia",
            "DLC03Acadia"
        ],
        "region": "Far Harbor (The Island)",
        "items": [
            {
                "id": "mag_islander_acadia",
                "type": "magazine",
                "title": "Islander's Almanac #2 (Children of Atom Expose)",
                "effect": "Permanently take 10% less damage from radiation attacks",
                "where": "On the lowest floor of the observatory (Acadia) – at Dejen's vendor/reception counter on the south side."
            }
        ]
    },
    {
        "id": "libertalia",
        "name": "Libertalia",
        "aliases": [
            "Libertalia"
        ],
        "region": "Northeastern Coast",
        "items": [
            {
                "id": "mag_covert_8",
                "type": "magazine",
                "title": "U.S. Covert Operations Manual #8",
                "effect": "Permanently more difficult to detect while sneaking",
                "where": "Halfway up the exterior catwalks of the main derelict freighter, on a small red table under a metal staircase."
            },
            {
                "id": "uniq_fusil_terribles",
                "type": "unique",
                "title": "Le Fusil Terribles (Unique Combat Shotgun)",
                "effect": "Violent legendary effect: +25% damage and limb damage with increased recoil",
                "where": "In the captain's cabin at the very top of the main shipwreck in Libertalia, on a wooden crate."
            }
        ]
    },
    {
        "id": "wreck_of_the_uss_riptide",
        "name": "Wreck of the USS Riptide",
        "aliases": [
            "Wreck of the USS Riptide"
        ],
        "region": "Boston (Charles River, between Cambridge and Back Bay)",
        "items": [
            {
                "id": "mag_wsg_4",
                "type": "magazine",
                "title": "Wasteland Survival Guide (Farming the Wastes)",
                "effect": "Heal 50% more from fruits and vegetables",
                "where": "Under the bridge inside the pilothouse of the grounded tugboat, on the table."
            }
        ]
    },
    {
        "id": "egret_tours_marina",
        "name": "Egret Tours Marina",
        "aliases": [
            "Egret Tours Marina"
        ],
        "region": "Southern Commonwealth",
        "items": [
            {
                "id": "mag_wsg_5",
                "type": "magazine",
                "title": "Wasteland Survival Guide (The Bright Side of Radiation Poisoning)",
                "effect": "Heal +50% from irradiated packaged food and drink",
                "where": "Inside the small waterfront diner out on the pier – on the counter next to the cash register."
            }
        ]
    },
    {
        "id": "crater_house",
        "name": "Crater House",
        "aliases": [
            "Crater House"
        ],
        "region": "Northeastern Coast (near Salem)",
        "items": [
            {
                "id": "mag_wsg_6",
                "type": "magazine",
                "title": "Wasteland Survival Guide (Insect Repellent Special)",
                "effect": "Take 5% less damage from insects",
                "where": "In the stilt shack down in the radioactive crater (Children of Atom), on the table beneath the sleeping loft."
            }
        ]
    },
    {
        "id": "nahant_oceanological_society",
        "name": "Nahant Oceanological Society",
        "aliases": [
            "Nahant Oceanological Society",
            "NahantOceanological01"
        ],
        "region": "Nahant (near Libertalia)",
        "items": [
            {
                "id": "mag_wsg_7",
                "type": "magazine",
                "title": "Wasteland Survival Guide (Coupon Crazy)",
                "effect": "+10% discount from food and drink vendors",
                "where": "In the main building, inside the ground-floor office – on the metal desk."
            }
        ]
    },
    {
        "id": "old_gullet_sinkhole",
        "name": "Old Gullet Sinkhole",
        "aliases": [
            "Old Gullet Sinkhole",
            "OldGulletSinkhole01"
        ],
        "region": "Malden",
        "items": [
            {
                "id": "mag_wsg_8",
                "type": "magazine",
                "title": "Wasteland Survival Guide (Water Aerobics for Ghouls)",
                "effect": "Permanently swim +25% faster",
                "where": "Drop down into the flooded sinkhole cavern (beware the Deathclaw!) – on a concrete block next to the cooking spit."
            }
        ]
    },
    {
        "id": "hardware_town",
        "name": "Hardware Town",
        "aliases": [
            "Hardware Town",
            "HardwareTown01"
        ],
        "region": "Fenway (near Diamond City)",
        "items": [
            {
                "id": "mag_picket_5",
                "type": "magazine",
                "title": "Picket Fences #2",
                "effect": "Unlocks patio furniture in settlement workshop mode",
                "where": "In the upstairs office overlooking the store showroom floor in Hardware Town, on the center desk."
            }
        ]
    },
    {
        "id": "back_street_apparel",
        "name": "Back Street Apparel",
        "aliases": [
            "Back Street Apparel",
            "BackStreetApparel01"
        ],
        "region": "Back Bay / Fenway",
        "items": [
            {
                "id": "mag_grognak_6",
                "type": "magazine",
                "title": "Grognak the Barbarian #6",
                "effect": "+5% Critical Damage with unarmed and melee attacks",
                "where": "In the ruined apartment upstairs where Raider boss Clutch is camped, on the living room table near the sofa and safe."
            }
        ]
    },
    {
        "id": "db_technical_high_school",
        "name": "D.B. Technical High School",
        "aliases": [
            "D.B. Technical High School",
            "DBTechHighSchool01",
            "DBTech01"
        ],
        "region": "Theater District / South Boston",
        "items": [
            {
                "id": "mag_unstoppables_5",
                "type": "magazine",
                "title": "Unstoppables #5",
                "effect": "+1% chance to completely avoid damage from enemy attacks",
                "where": "Down in the flooded basement swimming pool area where Raider boss Bosco is camped, on a table."
            },
            {
                "id": "uniq_mascot_head",
                "type": "unique",
                "title": "Mascot Head (Unique Bear Mascot Helmet)",
                "effect": "Unique novelty helmet worn by Raider boss Bosco",
                "where": "Looted from Bosco beside the pool in the basement."
            }
        ]
    },
    {
        "id": "jamaica_plain",
        "name": "Jamaica Plain",
        "aliases": [
            "Jamaica Plain",
            "JamaicaPlain01",
            "Jamaica Plain Town Hall Basement"
        ],
        "region": "Southern Commonwealth",
        "items": [
            {
                "id": "uniq_world_series_bat",
                "type": "unique",
                "title": "2076 World Series Baseball Bat",
                "effect": "Small chance to send enemies flying through the air into the horizon with a grand slam sound effect!",
                "where": "In the basement vault beneath Jamaica Plain Town Hall (past the laser tripwires), in the center display case."
            }
        ]
    },
    {
        "id": "ticonderoga",
        "name": "Ticonderoga",
        "aliases": [
            "Ticonderoga",
            "Ticonderoga01"
        ],
        "region": "Cambridge / Monsignor Plaza (Railroad Safehouse)",
        "items": [
            {
                "id": "mag_guns_10",
                "type": "magazine",
                "title": "Guns and Bullets #10",
                "effect": "+5% Critical Damage with ballistic weapons permanently",
                "where": "At the top in the northwest corner, inside the office with desk and panoramic window."
            }
        ]
    },
    {
        "id": "easy_city_downs",
        "name": "Easy City Downs",
        "aliases": [
            "Easy City Downs"
        ],
        "region": "East Boston",
        "items": [
            {
                "id": "mag_tumblers_3",
                "type": "magazine",
                "title": "Tumblers Today #3",
                "effect": "Lockpicking sweet spot is permanently wider",
                "where": "In the announcer's commentary booth at the robot racetrack (where Eager Ernie sits), on the footstool beside the black sofa."
            }
        ]
    },
    {
        "id": "west_everett_estates",
        "name": "West Everett Estates",
        "aliases": [
            "West Everett Estates",
            "WestEverettEstates01"
        ],
        "region": "Malden / Charlestown",
        "items": [
            {
                "id": "mag_tumblers_4",
                "type": "magazine",
                "title": "Tumblers Today #4",
                "effect": "Lockpicking sweet spot is permanently wider",
                "where": "Inside Lance and Wayne's backyard fallout shelter (beneath the blue shack in the northeast corner), on the shelf."
            }
        ]
    },
    {
        "id": "malden_center",
        "name": "Malden Center",
        "aliases": [
            "Malden Center",
            "MaldenCenter01"
        ],
        "region": "Malden",
        "items": [
            {
                "id": "mag_tumblers_4",
                "type": "magazine",
                "title": "Tumblers Today (Malden Center)",
                "effect": "Lockpicking sweet spot is permanently wider",
                "where": "In the subway tunnel / raider camp area inside one of the open cargo train cars, on a small crate/table."
            },
            {
                "id": "holotape_eddie_2",
                "type": "holotape",
                "title": "Eddie Winter Holotape 2",
                "effect": "Nick Valentine Case File - Keypad Code Part 2",
                "where": "On the 2nd floor of the police department section, on a desk right beside a computer terminal."
            }
        ]
    },
    {
        "id": "wattz_consumer_electronics",
        "name": "Wattz Consumer Electronics",
        "aliases": [
            "Wattz Consumer Electronics",
            "Wattz01"
        ],
        "region": "Cambridge",
        "items": [
            {
                "id": "mag_total_hack_3",
                "type": "magazine",
                "title": "Total Hack #3 (Control Protectrons)",
                "effect": "Unlocks source code to hack and reprogram Protectron robots via terminal",
                "where": "In the basement server and terminal room (behind a locked door), on the desk."
            }
        ]
    },
    {
        "id": "irish_pride_industries",
        "name": "Irish Pride Industries Shipyard",
        "aliases": [
            "Irish Pride Industries Shipyard",
            "IrishPrideShipyard01"
        ],
        "region": "Charlestown",
        "items": [
            {
                "id": "mag_taboo_4",
                "type": "magazine",
                "title": "Taboo Tattoos #4 (Anchor)",
                "effect": "Unlocks an anchor tattoo for character customization",
                "where": "Inside the drydocked ship hull under construction, on the metal table in the center breakroom."
            }
        ]
    },
    {
        "id": "mass_pike_tunnel",
        "name": "Mass Pike Tunnel",
        "aliases": [
            "Mass Pike Tunnel West",
            "Mass Pike Tunnel East",
            "MassPikeTunnel01"
        ],
        "region": "Boston",
        "items": [
            {
                "id": "mag_taboo_5",
                "type": "magazine",
                "title": "Taboo Tattoos #5 (Lucky Clover)",
                "effect": "Unlocks a four-leaf clover tattoo",
                "where": "Inside the maintenance utility room south of the main ghoul barricade, on the floor beside a skeleton."
            }
        ]
    },
    {
        "id": "charlestown_laundromat",
        "name": "Charlestown Laundromat",
        "aliases": [
            "Charlestown Laundromat"
        ],
        "region": "Charlestown",
        "items": [
            {
                "id": "mag_la_coiffe_2",
                "type": "magazine",
                "title": "La Coiffe #2 (The Hornet's Nest)",
                "effect": "Unlocks the Beehive hairstyle at any barber",
                "where": "In the small Charlestown laundromat – in a shopping basket on top of one of the washing machines."
            }
        ]
    },
    {
        "id": "sentinel_site",
        "name": "Sentinel Site",
        "aliases": [
            "Sentinel Site",
            "SentinelSite01",
            "Sentinel Site Prescott"
        ],
        "region": "The Glowing Sea",
        "items": [
            {
                "id": "mag_awesome_sentinel",
                "type": "magazine",
                "title": "Astoundingly Awesome Tales #13",
                "effect": "Gain +5 Radiation Resistance.",
                "where": "In the control booth at the bottom beside the nuclear silos – on the metal desk."
            }
        ]
    },
    {
        "id": "federal_surveillance_center",
        "name": "Federal Surveillance Center K-21B",
        "aliases": [
            "Federal Surveillance Center K-21B",
            "Abandoned Shack",
            "SurveillanceCenter01"
        ],
        "region": "The Glowing Sea",
        "items": [
            {
                "id": "mag_covert_9",
                "type": "magazine",
                "title": "U.S. Covert Operations Manual #9",
                "effect": "Permanently more difficult to detect while sneaking",
                "where": "On the lowest floor of the hidden bunker beneath Abandoned Shack, on a table in the breakroom."
            },
            {
                "id": "pa_x01_k21b",
                "type": "power_armor",
                "title": "Power Armor (High chance of X-01 at high level)",
                "effect": "Power Armor frame with partial or full military plating",
                "where": "At the bottom level of the subterranean military installation."
            }
        ]
    },
    {
        "id": "coast_guard_pier",
        "name": "Coast Guard Pier",
        "aliases": [
            "Coast Guard Pier",
            "CoastGuardPier01"
        ],
        "region": "Western/Southern River",
        "items": [
            {
                "id": "mag_awesome_coastguard",
                "type": "magazine",
                "title": "Astoundingly Awesome Tales #11",
                "effect": "Do +5% damage with scoped weapons.",
                "where": "Inside the locked holding cell (unlocked via adjacent terminal) – on the toilet."
            },
            {
                "id": "holotape_eddie_9",
                "type": "holotape",
                "title": "Eddie Winter Holotape 9",
                "effect": "Nick Valentine Case File - Keypad Code Part 9",
                "where": "On the 2nd floor, resting right on top of the Expert-locked safe."
            }
        ]
    },
    {
        "id": "skylanes_flight_1981",
        "name": "Skylanes Flight 1981",
        "aliases": [
            "Skylanes Flight 1981"
        ],
        "region": "North-Central Commonwealth",
        "items": [
            {
                "id": "mag_awesome_skylanes",
                "type": "magazine",
                "title": "Astoundingly Awesome Tales #1",
                "effect": "Do +5% damage against Mirelurks.",
                "where": "Beneath the cockpit of the crashed airliner, inside the small lavatory on top of the sink."
            }
        ]
    },
    {
        "id": "outpost_zimonja",
        "name": "Outpost Zimonja",
        "aliases": [
            "Outpost Zimonja"
        ],
        "region": "Northern Edge of the Commonwealth",
        "items": [
            {
                "id": "mag_awesome_zimonja",
                "type": "magazine",
                "title": "Astoundingly Awesome Tales #3",
                "effect": "Do +5% damage at night.",
                "where": "On the workshop bench beneath the radio broadcast tower (beware Raider boss Boomer wielding a Fat Man!)."
            }
        ]
    },
    {
        "id": "east_boston_preparatory_school",
        "name": "East Boston Preparatory School",
        "aliases": [
            "East Boston Preparatory School",
            "EastBostonPrepSchool01"
        ],
        "region": "East Boston",
        "items": [
            {
                "id": "mag_awesome_ebprep",
                "type": "magazine",
                "title": "Astoundingly Awesome Tales #14",
                "effect": "RadAway heals +5% radiation damage.",
                "where": "On the top floor (3rd floor) in the computer lab in the southeast corner – on the desk."
            }
        ]
    },
    {
        "id": "crater_of_atom",
        "name": "Crater of Atom",
        "aliases": [
            "Crater of Atom"
        ],
        "region": "The Glowing Sea",
        "items": [
            {
                "id": "mag_awesome_crater",
                "type": "magazine",
                "title": "Astoundingly Awesome Tales #12",
                "effect": "Do +5% damage against Ghouls.",
                "where": "At the top inside the central metal shack (where Mother Isolde resides) – on a table on the top floor."
            }
        ]
    },
    {
        "id": "ranger_cabin",
        "name": "Ranger Cabin",
        "aliases": [
            "Ranger Cabin",
            "RangerCabinExt"
        ],
        "region": "Northwestern Commonwealth (near Sanctuary)",
        "items": [
            {
                "id": "mag_wsg_ranger",
                "type": "magazine",
                "title": "Wasteland Survival Guide (Ranger Cabin)",
                "effect": "Take 5% less damage from melee attacks permanently",
                "where": "Inside the small ranger cabin south of Sanctuary – on the side table."
            }
        ]
    },
    {
        "id": "wicked_shipping_fleet_lockup",
        "name": "Wicked Shipping Fleet Lockup",
        "aliases": [
            "Wicked Shipping Fleet Lockup",
            "WickedShipping"
        ],
        "region": "Northwestern Commonwealth (near Abernathy Farm)",
        "items": [
            {
                "id": "mag_grognak_wicked",
                "type": "magazine",
                "title": "Grognak the Barbarian (Wicked Shipping)",
                "effect": "+5% Critical Damage with melee weapons permanently",
                "where": "On the desk in the office section of the main warehouse (where the trailer key is also located)."
            }
        ]
    },
    {
        "id": "mystic_pines",
        "name": "Mystic Pines",
        "aliases": [
            "Mystic Pines",
            "MysticPinesExt",
            "MysticPines01"
        ],
        "region": "Lexington (North)",
        "items": [
            {
                "id": "mag_junktown_mystic",
                "type": "magazine",
                "title": "Tales of a Junktown Jerky Vendor #5",
                "effect": "Permanently better buying and selling prices with merchants",
                "where": "Mystic Pines – on the nightstand beside the television set in the room behind the reception desk."
            },
            {
                "id": "item_fusion_core_mystic",
                "type": "special",
                "title": "Fusion Core (Basement Generator)",
                "effect": "100% charged Fusion Core fuel for Power Armor and Gatling Lasers",
                "where": "In the basement behind the locked blue door (Expert/Advanced), installed inside the large green generator."
            }
        ]
    },
    {
        "id": "fort_strong",
        "name": "Fort Strong",
        "aliases": [
            "Fort Strong",
            "FortStrong01",
            "FortStrongExt"
        ],
        "region": "Boston Harbor (Eastern Islands)",
        "items": [
            {
                "id": "mag_covert_strong",
                "type": "magazine",
                "title": "U.S. Covert Operations Manual",
                "effect": "Permanently more difficult to detect while sneaking",
                "where": "Fort Strong – on the bottom floor of the substation armory, on a military desk next to the terminal."
            }
        ]
    },
    {
        "id": "boston_common",
        "name": "Boston Common",
        "aliases": [
            "Boston Common",
            "Parkman Bandstand",
            "Vault114Ext"
        ],
        "region": "Central Boston",
        "items": [
            {
                "id": "mag_grognak_boston_common",
                "type": "magazine",
                "title": "Grognak the Barbarian",
                "effect": "+5% Critical Damage for Unarmed and Melee attacks",
                "where": "Boston Common – in the center bandstand gazebo beside Swan's pond, resting on the floor near the skeleton."
            }
        ]
    },
    {
        "id": "mass_pike_interchange",
        "name": "Mass Pike Interchange",
        "aliases": [
            "Mass Pike Interchange",
            "MassPikeInterchangeExt04"
        ],
        "region": "Western Commonwealth (Gunner highway overpass stronghold)",
        "items": [
            {
                "id": "mag_grognak_masspike",
                "type": "magazine",
                "title": "Grognak the Barbarian",
                "effect": "+5% Critical Damage for Unarmed and Melee attacks",
                "where": "Mass Pike Interchange – top level of the elevated highway bunker, on the nightstand inside the Gunner commander's shack."
            }
        ]
    },
    {
        "id": "hyde_park",
        "name": "Hyde Park",
        "aliases": [
            "Hyde Park",
            "HydeParkExt"
        ],
        "region": "Southern Commonwealth",
        "items": [
            {
                "id": "mag_grognak_hydepark",
                "type": "magazine",
                "title": "Grognak the Barbarian",
                "effect": "+5% Critical Damage for Unarmed and Melee attacks",
                "where": "Hyde Park – on the upper floor of the central raider catwalk shack overlooking the flooded streets."
            }
        ]
    },
    {
        "id": "greater_mass_blood_clinic",
        "name": "Greater Mass Blood Clinic",
        "aliases": [
            "Greater Mass Blood Clinic",
            "GreaterMassBloodClinicExt02"
        ],
        "region": "Western Commonwealth",
        "items": [
            {
                "id": "mag_msj_bloodclinic",
                "type": "magazine",
                "title": "Massachusetts Surgical Journal",
                "effect": "+2% Limb Damage permanently",
                "where": "Greater Mass Blood Clinic – inside the second floor laboratory office on the main desk next to the blood centrifuge."
            }
        ]
    },
    {
        "id": "big_johns_salvage",
        "name": "Big John's Salvage",
        "aliases": [
            "Big John's Salvage",
            "BigJohnsSalvageExt04"
        ],
        "region": "South Boston / Dorchester",
        "items": [
            {
                "id": "mag_junktown_bigjohn",
                "type": "magazine",
                "title": "Tales of a Junktown Jerky Vendor",
                "effect": "Permanently better buying and selling prices with merchants",
                "where": "Big John's Salvage – inside the hidden fallout bunker beneath the blue shipping container, on the table."
            }
        ]
    },
    {
        "id": "four_leaf_fishpacking",
        "name": "Four Leaf Fishpacking Plant",
        "aliases": [
            "Four Leaf Fishpacking Plant",
            "FourLeafFishpacking01"
        ],
        "region": "South Boston",
        "items": [
            {
                "id": "mag_junktown_fourleaf",
                "type": "magazine",
                "title": "Tales of a Junktown Jerky Vendor",
                "effect": "Permanently better buying and selling prices with merchants",
                "where": "Four Leaf Fishpacking Plant – in the basement storage locker room, on a bench beside the lockers."
            }
        ]
    },
    {
        "id": "west_roxbury_station",
        "name": "West Roxbury Station",
        "aliases": [
            "West Roxbury Station",
            "WestRoxburyStation01"
        ],
        "region": "Southwestern Commonwealth",
        "items": [
            {
                "id": "mag_tumblers_westroxbury",
                "type": "magazine",
                "title": "Tumblers Today",
                "effect": "Increases the lockpicking sweet spot permanently",
                "where": "West Roxbury Station – in the locker room behind the maintenance tracks, inside an open locker."
            }
        ]
    },
    {
        "id": "poseidon_energy_turbine",
        "name": "Poseiden Energy Turbine #18-F",
        "aliases": [
            "Poseiden Energy Turbine #18-F",
            "PoseidonEnergyTurbineExt"
        ],
        "region": "North-Central Commonwealth",
        "items": [
            {
                "id": "mag_tumblers_poseidon",
                "type": "magazine",
                "title": "Tumblers Today",
                "effect": "Increases the lockpicking sweet spot permanently",
                "where": "Poseidon Energy Turbine #18-F – inside the metal catwalk office overlooking the turbine floor, on a shelf."
            }
        ]
    },
    {
        "id": "general_atomics_factory",
        "name": "General Atomics Factory",
        "aliases": [
            "General Atomics Factory",
            "GeneralAtomicsFactory01"
        ],
        "region": "South Boston",
        "items": [
            {
                "id": "mag_tesla_genatomics",
                "type": "magazine",
                "title": "Tesla Science Magazine",
                "effect": "+5% Critical Damage with energy weapons",
                "where": "General Atomics Factory – upstairs executive office on the metal desk next to the main computer terminal."
            }
        ]
    },
    {
        "id": "reeb_marina",
        "name": "Reeb Marina",
        "aliases": [
            "Reeb Marina",
            "ReebMarinaExt"
        ],
        "region": "Eastern Waterfront (Fort Strong Bay)",
        "items": [
            {
                "id": "mag_tesla_reeb",
                "type": "magazine",
                "title": "Tesla Science Magazine",
                "effect": "+5% Critical Damage with energy weapons",
                "where": "Reeb Marina – inside the warehouse workshop on the workbench next to the birthday cake."
            }
        ]
    },
    {
        "id": "trinity_plaza",
        "name": "Trinity Plaza (Trinity Church)",
        "aliases": [
            "Trinity Plaza",
            "Trinity Church",
            "TrinityChurch01",
            "TrinityPlaza01"
        ],
        "region": "Downtown Boston",
        "items": [
            {
                "id": "mag_awesome_trinity",
                "type": "magazine",
                "title": "Astoundingly Awesome Tales #2",
                "effect": "Do +5% damage against Super Mutants.",
                "where": "Trinity Plaza (Trinity Church) – on the central church pulpit on the lectern next to the microphone."
            }
        ]
    },
    {
        "id": "wrvr_broadcast_station",
        "name": "WRVR Broadcast Station",
        "aliases": [
            "WRVR Broadcast Station",
            "WRVRBroadcastCenter01"
        ],
        "region": "Western River / Coast Guard",
        "items": [
            {
                "id": "mag_live_love_wrvr",
                "type": "magazine",
                "title": "Live & Love #3",
                "effect": "Companions have +10 carry weight.",
                "where": "WRVR Broadcast Station – on the soundboard desk directly in front of George Cooper inside the radio studio."
            }
        ]
    },
    {
        "id": "fiddlers_green",
        "name": "Fiddler's Green Trailer Estates",
        "aliases": [
            "Fiddler's Green Trailer Estates",
            "FiddlersGreenExt"
        ],
        "region": "Western Commonwealth (near Fort Hagen)",
        "items": [
            {
                "id": "mag_live_love_fiddlers",
                "type": "magazine",
                "title": "Live & Love #4",
                "effect": "Gain +25% XP from persuading women.",
                "where": "Fiddler's Green Trailer Estates – inside the locked silver mobile home in the center of the park, on a nightstand."
            }
        ]
    },
    {
        "id": "graygarden_homestead",
        "name": "Graygarden Homestead",
        "aliases": [
            "Graygarden Homestead",
            "GraygardenHomestead01",
            "GraygardenHomestead"
        ],
        "region": "Central Commonwealth (Graygarden Settlement)",
        "items": []
    },
    {
        "id": "natick_police_department",
        "name": "Natick Police Department",
        "aliases": ["Natick Police Department", "NatickPD", "NatickBanks01"],
        "region": "Southwestern Commonwealth (Natick Banks)",
        "items": [
            {
                "id": "holotape_eddie_4",
                "type": "holotape",
                "title": "Eddie Winter Holotape 4",
                "effect": "Nick Valentine Case File - Keypad Code Part 4",
                "where": "On the ground floor inside the damaged sunken section, inside a metal wall locker."
            }
        ]
    },
    {
        "id": "nahant_sheriff_department",
        "name": "Nahant Sheriff's Department",
        "aliases": ["Nahant Sheriff's Department", "Nahant Sherrif's Department", "NahantSherrif'sDepartment", "NahantSheriff01", "NahantPD"],
        "region": "Nahant Peninsula",
        "items": [
            {
                "id": "holotape_eddie_5",
                "type": "holotape",
                "title": "Eddie Winter Holotape 5",
                "effect": "Nick Valentine Case File - Keypad Code Part 5",
                "where": "On the 2nd floor, sitting on top of a filing cabinet near the front room."
            }
        ]
    },
    {
        "id": "east_boston_police_station",
        "name": "East Boston Police Station",
        "aliases": ["East Boston Police Station", "EastBostonPD01", "EastBostonPolice"],
        "region": "East Boston",
        "items": [
            {
                "id": "holotape_eddie_6",
                "type": "holotape",
                "title": "Eddie Winter Holotape 6",
                "effect": "Nick Valentine Case File - Keypad Code Part 6",
                "where": "On the 2nd floor, on the desk in the southeast corner office room."
            }
        ]
    },
    {
        "id": "south_boston_police_department",
        "name": "South Boston Police Department",
        "aliases": ["South Boston Police Department", "SouthBostonPD01", "SouthBostonPolice"],
        "region": "South Boston",
        "items": [
            {
                "id": "holotape_eddie_7",
                "type": "holotape",
                "title": "Eddie Winter Holotape 7",
                "effect": "Nick Valentine Case File - Keypad Code Part 7",
                "where": "On the 2nd floor, resting on top of a desk in the corner."
            }
        ]
    },
    {
        "id": "police_precinct_8",
        "name": "Police Precinct 8",
        "aliases": ["Police Precinct 8", "Precinct8", "Precinct08"],
        "region": "Back Bay (near Diamond City)",
        "items": [
            {
                "id": "holotape_eddie_8",
                "type": "holotape",
                "title": "Eddie Winter Holotape 8",
                "effect": "Nick Valentine Case File - Keypad Code Part 8",
                "where": "Inside the ground floor holding cells, in the jail cell on the far right."
            }
        ]
    },
    {
        "id": "far_harbor_last_plank",
        "name": "Far Harbor (The Last Plank)",
        "aliases": ["Far Harbor", "The Last Plank", "DLC03FarHarbor"],
        "region": "Far Harbor (The Island)",
        "items": [
            {
                "id": "mag_islander_1",
                "type": "magazine",
                "title": "Islander's Almanac #1 (Far Harbor Sightseer's Guide)",
                "effect": "Unlocks Point of Interest (POI) map markers across The Island",
                "where": "Inside The Last Plank bar in Far Harbor, on a table in the windowed corner on the right side as you enter."
            }
        ]
    },
    {
        "id": "national_park_visitors_center",
        "name": "National Park Visitor's Center",
        "aliases": ["National Park Visitor's Center", "DLC03VisitorCenter"],
        "region": "Far Harbor (The Island)",
        "items": [
            {
                "id": "mag_islander_3",
                "type": "magazine",
                "title": "Islander's Almanac #3 (Recipe Roundup)",
                "effect": "Unlocks unique sludge-based and local Far Harbor recipes at cooking stations",
                "where": "Inside the main exhibition / gift shop building, on the curved counter on the right side."
            }
        ]
    },
    {
        "id": "brookes_head_lighthouse",
        "name": "Brooke's Head Lighthouse",
        "aliases": ["Brooke's Head Lighthouse", "DLC03BrookesHeadLighthouse"],
        "region": "Far Harbor (The Island)",
        "items": [
            {
                "id": "mag_islander_4",
                "type": "magazine",
                "title": "Islander's Almanac #4 (Precision Hunting)",
                "effect": "Permanently gain +5% V.A.T.S. hit chance against animals",
                "where": "Climb to the very top room of the lighthouse; resting on a small dresser/table next to a window."
            }
        ]
    },
    {
        "id": "northwood_ridge_quarry",
        "name": "Northwood Ridge Quarry",
        "aliases": ["Northwood Ridge Quarry", "DLC03NorthwoodRidgeQuarry"],
        "region": "Far Harbor (The Island)",
        "items": [
            {
                "id": "mag_islander_5",
                "type": "magazine",
                "title": "Islander's Almanac #5 (Pincer Dodge)",
                "effect": "Permanently take 5% less damage from Mirelurk melee attacks",
                "where": "In the makeshift Trapper camp at the very end of the quarry cave system, on a table next to a mattress."
            }
        ]
    },
    {
        "id": "vim_pop_factory",
        "name": "Vim! Pop Factory",
        "aliases": ["Vim! Pop Factory", "Vim Pop Factory", "DLC03VimPopFactory"],
        "region": "Far Harbor (The Island)",
        "items": [
            {
                "id": "mag_vim_drink_recipes",
                "type": "magazine",
                "title": "Vim! Drink Recipes (R&D Terminal)",
                "effect": "Unlocks Vim!, Vim! Quartz, Vim! Refresh, and Vim! Captain's Blend crafting recipes at cooking stations",
                "where": "Inside the R&D / executive offices of Vim! Pop Factory; download the beverage formulas from the R&D terminal."
            },
            {
                "id": "mag_vim_pa_paint",
                "type": "magazine",
                "title": "Vim! Power Armor Paint Schematics",
                "effect": "Unlocks permanent Vim! and Vim! Quartz paint schemes for T-51 Power Armor",
                "where": "Inside the Vim! Pop Factory room beneath the giant 'Vim! Quartz' wall mural, on the terminal next to the red T-51 Power Armor."
            }
        ]
    },
    {
        "id": "nw_galactic_zone_starport",
        "name": "Galactic Zone (Starport Nuka)",
        "aliases": ["Starport Nuka", "Galactic Zone", "DLC04GalacticZone"],
        "region": "Nuka-World",
        "items": [
            {
                "id": "mag_scav_1",
                "type": "magazine",
                "title": "SCAV! #1 (The Terrible Truce)",
                "effect": "Permanently increases Speech challenge success chance by +10% (Villainous Virtuosity)",
                "where": "Behind the main Starport Nuka tower building, near a camper, campfire, and sleeping mats – sitting on top of a brown crate."
            }
        ]
    },
    {
        "id": "nw_junkyard",
        "name": "Nuka-World Junkyard",
        "aliases": ["Nuka-World Junkyard", "DLC04Junkyard"],
        "region": "Nuka-World",
        "items": [
            {
                "id": "mag_scav_2",
                "type": "magazine",
                "title": "SCAV! #2 (Fear the Knife King)",
                "effect": "+25% damage with combat knives and switchblades (Bladed Bravado)",
                "where": "Inside the barn/building on the east side of the junkyard, up the metal stairs on the top floor desk next to a wall safe and terminal."
            }
        ]
    },
    {
        "id": "nw_kiddie_kingdom_funhouse",
        "name": "Kiddie Kingdom (The Funhouse)",
        "aliases": ["Kiddie Kingdom", "The Funhouse", "Fun House", "DLC04KiddieKingdom"],
        "region": "Nuka-World",
        "items": [
            {
                "id": "mag_scav_3",
                "type": "magazine",
                "title": "SCAV! #3 (Mutant Fists of Stephie Knuckles)",
                "effect": "+10% unarmed / hand-to-hand damage (Pugilistic Propensities)",
                "where": "Inside the Funhouse Hypno Halls (after the rotating bottle room): take the first tunnel right, then turn left to a dead-end wall – on the floor near a dead raider."
            }
        ]
    },
    {
        "id": "nw_grandchester_mansion",
        "name": "Grandchester Mystery Mansion",
        "aliases": ["Grandchester Mystery Mansion", "DLC04GrandchesterMansion"],
        "region": "Nuka-World",
        "items": [
            {
                "id": "mag_scav_4",
                "type": "magazine",
                "title": "SCAV! #4 (Nuka Brahmin Stampede!)",
                "effect": "+5% explosives damage (Cautionary Crafts)",
                "where": "At the very end of the mansion tour near the exit sign, pick the Master-locked employees-only door, go up to the attic/workroom – on a box to your right."
            }
        ]
    },
    {
        "id": "nw_dry_rock_gulch_employee",
        "name": "Dry Rock Gulch (Employee Area)",
        "aliases": ["Dry Rock Gulch", "DLC04DryRockGulch"],
        "region": "Nuka-World",
        "items": [
            {
                "id": "mag_scav_5",
                "type": "magazine",
                "title": "SCAV! #5 (That No-Caps Rage)",
                "effect": "Bonus Strength and Endurance when carrying fewer Caps (up to +3 STR/END under 100 Caps)",
                "where": "On the roof of the central Dry Rock Gulch Employee Area building (easiest after restoring park power or using a Jetpack / southeast wall terminal)."
            }
        ]
    },
    {
        "id": "enclave_camp_south",
        "name": "Southern Enclave Encampment",
        "aliases": ["Southern Enclave Encampment", "Enclave Southern Encampment"],
        "region": "Southern Commonwealth (Echoes of the Past)",
        "coords": {"x": -14538.1, "y": -101036.5},
        "items": [
            {
                "id": "mag_enclave_1",
                "type": "magazine",
                "title": "Enclave Entrenchment Manual (EC 20-01)",
                "effect": "Unlocks Enclave Barricades, Flags, Banners & Storage Crates at settlement workshops",
                "where": "Southern Enclave Encampment (south of Gunners Plaza, in a woodland clearing) – inside the campsite."
            }
        ]
    },
    {
        "id": "enclave_camp_east",
        "name": "Eastern Enclave Encampment",
        "aliases": ["Eastern Enclave Encampment", "Enclave Eastern Encampment"],
        "region": "Northeastern Coast (Echoes of the Past)",
        "coords": {"x": 64090.3, "y": 85244.8},
        "items": [
            {
                "id": "mag_enclave_2",
                "type": "magazine",
                "title": "Enclave Entrenchment Manual (EC 20-02)",
                "effect": "Unlocks the Enclave Laser Turret and Enclave Com Tower at settlement workshops",
                "where": "Eastern Enclave Encampment (east/northeast of Parsons State Insane Asylum near the coast) – by the camp terminal/tents."
            }
        ]
    },
    {
        "id": "enclave_camp_west",
        "name": "Western Enclave Encampment",
        "aliases": ["Western Enclave Encampment", "Enclave Western Encampment"],
        "region": "North-Central Commonwealth (Echoes of the Past)",
        "coords": {"x": 1588.8, "y": 68373.7},
        "items": [
            {
                "id": "mag_enclave_3",
                "type": "magazine",
                "title": "Enclave Entrenchment Manual (EC 20-03)",
                "effect": "Unlocks Enclave settlement fortifications & Enclave Power Armor paint/workshop schematics",
                "where": "Western Enclave Encampment (west of Wildwood Cemetery) – on a table/desk inside the camp."
            }
        ]
    }
]

ITEM_FORMIDS = {
    # 20 Bobbleheads (MISC base + REFR placed in world)
    "bbh_perception":     {"misc_fid": 0x178B5D, "refr_fid": 0x180A2F},
    "bbh_repair":         {"misc_fid": 0x178B5E, "refr_fid": 0x180A19},
    "bbh_science":        {"misc_fid": 0x178B5F, "refr_fid": 0x180A3D},
    "bbh_charisma":       {"misc_fid": 0x178B54, "refr_fid": 0x180A1B},
    "bbh_explosives":     {"misc_fid": 0x178B57, "refr_fid": 0x180A35},
    "bbh_sneak":          {"misc_fid": 0x178B61, "refr_fid": 0x180A1D},
    "bbh_barter":         {"misc_fid": 0x178B52, "refr_fid": 0x180A2C},
    "bbh_lock_picking":   {"misc_fid": 0x178B59, "refr_fid": 0x180A32},
    "bbh_energy_weapons": {"misc_fid": 0x178B56, "refr_fid": 0x180A27},
    "bbh_medicine":       {"misc_fid": 0x178B5B, "refr_fid": 0x180A28},
    "bbh_speech":         {"misc_fid": 0x178B62, "refr_fid": 0x180A3B},
    "bbh_intelligence":   {"misc_fid": 0x178B58, "refr_fid": 0x180A17},
    "bbh_melee":          {"misc_fid": 0x178B5C, "refr_fid": 0x180A43},
    "bbh_strength":       {"misc_fid": 0x178B63, "refr_fid": 0x180A2D},
    "bbh_big_guns":       {"misc_fid": 0x178B53, "refr_fid": 0x180A3F},
    "bbh_endurance":      {"misc_fid": 0x178B55, "refr_fid": 0x180A33},
    "bbh_agility":        {"misc_fid": 0x178B51, "refr_fid": 0x180A42},
    "bbh_luck":           {"misc_fid": 0x178B5A, "refr_fid": 0x180A38},
    "bbh_unarmed":        {"misc_fid": 0x178B64, "refr_fid": 0x180A23},
    "bbh_small_guns":     {"misc_fid": 0x178B60, "refr_fid": 0x180A1F},
    "special_book":       {"refr_fid": 0x1A62D4},

    # Perk Magazines (BOOK base + REFR placed in cell)
    "mag_grognak_1":          {"book_fid": 0x08E743, "refr_fid": 0x019A92},  # Sanctuary
    "mag_grognak_wicked":     {"book_fid": 0x08E741, "refr_fid": 0x185CF0},  # Wicked Shipping
    "mag_grognak_2":          {"book_fid": 0x08E744, "refr_fid": 0x180A1A},  # Corvega Assembly Plant
    "mag_grognak_3":          {"book_fid": 0x08E745, "refr_fid": 0x180A3E},  # Vault 75
    "mag_grognak_4":          {"book_fid": 0x08E74A, "refr_fid": 0x185CE8},  # Museum of Witchcraft
    "mag_grognak_5":          {"book_fid": 0x08E742, "refr_fid": 0x249A5E},  # Boylston Club
    "mag_grognak_6":          {"book_fid": 0x08E748, "refr_fid": 0x185CA5},  # Back Street Apparel

    "mag_robco_1":            {"misc_fid": 0x000E5082, "custom_name": b"Red Menace"},  # Vault 111
    "mag_robcofun_2":         {"book_fid": 0x184DA1, "refr_fid": 0x249C7E},  # Museum of Freedom
    "mag_robcofun_3":         {"book_fid": 0x1C1418, "refr_fid": 0x249C81},  # Valentine Detective Agency
    "mag_robcofun_4":         {"book_fid": 0x184DB2, "refr_fid": 0x249C82},  # Memory Den

    "mag_taboo_1":            {"book_fid": 0x184DA5, "refr_fid": 0x184DA6},  # Concord Civic Access
    "mag_taboo_2":            {"book_fid": 0x185CE2, "refr_fid": 0x185CE3},  # Thicket Excavations
    "mag_taboo_3":            {"book_fid": 0x180A2A, "refr_fid": 0x180A29},  # Vault 81
    "mag_taboo_4":            {"book_fid": 0x184DC0, "refr_fid": 0x184DC1},  # Irish Pride Shipyard
    "mag_taboo_5":            {"book_fid": 0x184D9B, "refr_fid": 0x184D9C},  # Mass Pike Tunnel

    "mag_covert_1":           {"book_fid": 0x08E740, "refr_fid": 0x185CE7},  # USAF Satellite Station Olivia
    "mag_covert_2":           {"book_fid": 0x08E737, "refr_fid": 0x184D87},  # The Switchboard
    "mag_covert_3":           {"book_fid": 0x08E73F, "refr_fid": 0x185CCF},  # Revere Satellite Array
    "mag_covert_4":           {"book_fid": 0x08E73E, "refr_fid": 0x185CC1},  # National Guard Training Yard
    "mag_covert_5":           {"book_fid": 0x08E738, "refr_fid": 0x184DA0},  # USS Constitution
    "mag_covert_6":           {"book_fid": 0x08E73C, "refr_fid": 0x180A26},  # Fort Hagen
    "mag_covert_7":           {"book_fid": 0x08E739, "refr_fid": 0x184DA9},  # Federal Ration Stockpile
    "mag_covert_8":           {"book_fid": 0x08E73D, "refr_fid": 0x185CB3},  # Libertalia
    "mag_covert_9":           {"book_fid": 0x08E73A, "refr_fid": 0x184DAA},  # Federal Surveillance Center K-21B

    "mag_hotrod_1":           {"book_fid": 0x185CD1, "refr_fid": 0x20E896},  # Robotics Disposal Ground
    "mag_hotrod_2":           {"book_fid": 0x180A24, "refr_fid": 0x05226B},  # Atom Cats Garage
    "mag_hotrod_3":           {"book_fid": 0x185CBF, "refr_fid": 0x20E895},  # Milton Parking Garage

    "mag_wsg_1":              {"book_fid": 0x185CBA, "refr_fid": 0x185CBB},  # Gorski Cabin
    "mag_wsg_3":              {"book_fid": 0x135F0E, "refr_fid": 0x185CB2},  # Lynn Woods
    "mag_wsg_4":              {"book_fid": 0x08E75E, "refr_fid": 0x184D99},  # Wreck of the USS Riptide
    "mag_wsg_5":              {"book_fid": 0x135F0D, "refr_fid": 0x184DA4},  # Egret Tours Marina
    "mag_wsg_6":              {"book_fid": 0x135F0A, "refr_fid": 0x184D9D},  # Crater House
    "mag_wsg_7":              {"book_fid": 0x185CBD, "refr_fid": 0x185CBE},  # Nahant Oceanological Society
    "mag_wsg_8":              {"book_fid": 0x185CC4, "refr_fid": 0x1C6241},  # Old Gullet Sinkhole
    "mag_wsg_9":              {"book_fid": 0x185CD8, "refr_fid": 0x185CD9},  # Sunshine Tidings Co-op
    "mag_wsg_ranger":         {"book_fid": 0x185CCA, "refr_fid": 0x185CCB},  # Ranger Cabin

    "mag_junktown_1":         {"book_fid": 0x092A69, "refr_fid": 0x185CEA},  # Walden Pond
    "mag_junktown_2":         {"book_fid": 0x092A65, "refr_fid": 0x072F76},  # Super Duper Mart
    "mag_junktown_3":         {"book_fid": 0x092A66, "refr_fid": 0x180A2B},  # Longneck Lukowski's Cannery
    "mag_junktown_4":         {"book_fid": 0x092A6A, "refr_fid": 0x049830},  # Wreck of the FMS Northern Star
    "mag_junktown_5":         {"book_fid": 0x092A68, "refr_fid": 0x185CDF},  # Gwinnett Brewery
    "mag_junktown_mystic":    {"book_fid": 0x092A67, "refr_fid": 0x185CBC},  # Mystic Pines

    "mag_tesla_1":            {"book_fid": 0x092A78, "refr_fid": 0x184D96},  # ArcJet Systems
    "mag_tesla_2":            {"book_fid": 0x092A7B, "refr_fid": 0x185CB4},  # Mahkra Fishpacking
    "mag_tesla_3":            {"book_fid": 0x092A7C, "refr_fid": 0x180A2E},  # Mass Fusion Building
    "mag_tesla_4":            {"book_fid": 0x092A7F, "refr_fid": 0x180A34},  # Poseidon Energy
    "mag_tesla_5":            {"book_fid": 0x092A7D, "refr_fid": 0x185CB8},  # University Point
    "mag_tesla_6":            {"book_fid": 0x092A7E, "refr_fid": 0x185CC6},  # HalluciGen, Inc.
    "mag_tesla_7":            {"book_fid": 0x092A7A, "refr_fid": 0x184DB4},  # Virgil's Laboratory

    "mag_guns_cambridge":     {"book_fid": 0x092A8D, "refr_fid": None},       # Cambridge Police Station (in Expert Safe)
    "mag_guns_1":             {"book_fid": 0x092A8D, "refr_fid": None},       # Cambridge Police Station alias
    "mag_guns_2":             {"book_fid": 0x092A88, "refr_fid": 0x184DB0},  # Fraternal Post 115
    "mag_guns_3":             {"book_fid": 0x092A8A, "refr_fid": 0x185CB6},  # Rook Family House (Barney's Bunker)
    "mag_guns_4":             {"book_fid": 0x092A83, "refr_fid": 0x184D86},  # BADTFL Regional Office
    "mag_guns_5":             {"book_fid": 0x092A87, "refr_fid": 0x184D97},  # Fort Hagen
    "mag_guns_6":             {"book_fid": 0x092A8B, "refr_fid": 0x185CC9},  # Quincy Ruins
    "mag_guns_7":             {"book_fid": 0x092A89, "refr_fid": 0x180A20},  # Gunners Plaza
    "mag_guns_8":             {"book_fid": 0x092A8C, "refr_fid": 0x185CD6},  # South Boston Military Checkpoint
    "mag_guns_9":             {"book_fid": 0x092A8E, "refr_fid": 0x185CDC},  # The Castle
    "mag_guns_10":            {"book_fid": 0x092A8F, "refr_fid": 0x185CA8},  # Ticonderoga

    "mag_live_love_1":        {"book_fid": 0x184DB9, "refr_fid": 0x184DBA},  # College Square
    "mag_live_love_2":        {"book_fid": 0x185CCD, "refr_fid": 0x185CCE},  # Revere Beach Station
    "mag_live_love_3":        {"book_fid": 0x1C2E26, "refr_fid": 0x2301CF},  # Bunker Hill
    "mag_live_love_4":        {"book_fid": 0x1D1CD6, "refr_fid": 0x23B4FF},  # Diamond City Schoolhouse
    "mag_live_love_5":        {"book_fid": 0x1C2E28, "refr_fid": 0x23B4FE},  # Hotel Rexford
    "mag_live_love_6":        {"book_fid": 0x1C2E24, "refr_fid": 0x23B4FD},  # The Third Rail
    "mag_live_love_7":        {"book_fid": 0x184DA7, "refr_fid": 0x184DA8},  # Faneuil Hall

    "mag_msj_1":              {"book_fid": 0x08E74D, "refr_fid": 0x184D94},  # Cambridge Polymer Labs
    "mag_msj_2":              {"book_fid": 0x08E74B, "refr_fid": 0x184D8E},  # Greenetech Genetics
    "mag_msj_3":              {"book_fid": 0x08E751, "refr_fid": 0x184DBF},  # Med-Tek Research
    "mag_msj_4":              {"book_fid": 0x08E74E, "refr_fid": 0x180A1C},  # Parsons State Basement
    "mag_msj_5":              {"book_fid": 0x1D1F55, "refr_fid": 0x1FB9FE},  # Sandy Coves Convalescent Home
    "mag_msj_6":              {"book_fid": 0x08E74F, "refr_fid": 0x184D93},  # Cabot House
    "mag_msj_7":              {"book_fid": 0x08E74C, "refr_fid": 0x1A4BF8},  # Boston Public Library
    "mag_msj_8":              {"book_fid": 0x1D1F53, "refr_fid": 0x1FB9FD},  # Medford Memorial Hospital

    "mag_picket_1":           {"book_fid": 0x184D8B, "refr_fid": 0x184D8C},  # Beantown Brewery
    "mag_picket_2":           {"book_fid": 0x185CEE, "refr_fid": 0x185CEF},  # Weston Water Treatment Plant
    "mag_picket_3":           {"book_fid": 0x180A36, "refr_fid": 0x180A37},  # Saugus Ironworks
    "mag_picket_4":           {"book_fid": 0x185CDD, "refr_fid": 0x185CDE},  # Combat Zone
    "mag_picket_5":           {"book_fid": 0x184DB7, "refr_fid": 0x184DB8},  # Hardware Town

    "mag_awesome_1":          {"book_fid": 0x16969C, "refr_fid": 0x048B74},  # Dunwich Borers
    "mag_awesome_4":          {"book_fid": 0x16969E, "refr_fid": 0x180A31},  # Pickman Gallery
    "mag_awesome_5":          {"book_fid": 0x1696A2, "refr_fid": 0x185CA7},  # Old North Church (Railroad HQ)
    "mag_awesome_1_regen":    {"book_fid": 0x16969A, "refr_fid": 0x184D8F},  # Boston Mayoral Shelter
    "mag_awesome_6":          {"book_fid": 0x1696A1, "refr_fid": 0x180A3C},  # Vault 114
    "mag_awesome_7":          {"book_fid": 0x16969D, "refr_fid": 0x23B4FB},  # Hubris Comics
    "mag_awesome_institute":  {"book_fid": 0x1696A5, "refr_fid": 0x245D04},  # The Institute
    "mag_awesome_sentinel":   {"book_fid": 0x1696A3, "refr_fid": 0x185CAA},  # Sentinel Site
    "mag_awesome_coastguard": {"book_fid": 0x16969B, "refr_fid": 0x184D9A},  # Coast Guard Pier
    "mag_awesome_skylanes":   {"book_fid": 0x16969F, "refr_fid": 0x185CD4},  # Skylanes Flight 1981
    "mag_awesome_zimonja":    {"book_fid": 0x1696A0, "refr_fid": 0x1955B5},  # Outpost Zimonja
    "mag_awesome_ebprep":     {"book_fid": 0x1696A4, "refr_fid": 0x249C7F},  # East Boston Preparatory School
    "mag_awesome_crater":     {"book_fid": 0x1696A6, "refr_fid": 0x23B4FC},  # Crater of Atom

    "mag_tumblers_1":         {"book_fid": 0x092A6F, "refr_fid": 0x184DAB},  # Fens Street Sewer
    "mag_tumblers_3":         {"book_fid": 0x092A6D, "refr_fid": 0x184DA3},  # Easy City Downs
    "mag_tumblers_4":         {"book_fid": 0x092A71, "refr_fid": 0x185CB5},  # Malden Center

    "mag_unstoppables_1":     {"book_fid": 0x135F07, "refr_fid": 0x185CA6},  # Hubris Comics
    "mag_unstoppables_2":     {"book_fid": 0x135F05, "refr_fid": 0x184DAC},  # Milton General Hospital
    "mag_unstoppables_3":     {"book_fid": 0x135F03, "refr_fid": 0x184D98},  # Shaw High School
    "mag_unstoppables_4":     {"book_fid": 0x135F06, "refr_fid": 0x184DBD},  # Suffolk County Charter School
    "mag_unstoppables_5":     {"book_fid": 0x135F04, "refr_fid": 0x184D9F},  # D.B. Technical High School

    "mag_total_hack_2":       {"book_fid": 0x094735, "refr_fid": 0x185CE1},  # Shamrock Taphouse
    "mag_total_hack_3":       {"book_fid": 0x094734, "refr_fid": 0x184D91},  # Wattz Consumer Electronics

    "mag_la_coiffe_1":        {"book_fid": 0x09473E, "refr_fid": 0x184D89},  # Fallon's Department Store
    "mag_la_coiffe_2":        {"book_fid": 0x1C63ED, "refr_fid": 0x240CFD},  # Charlestown Laundromat

    # Additional magazines
    "mag_covert_strong":          {"book_fid": 0x08E73B, "refr_fid": 0x184DAE},  # Fort Strong
    "mag_grognak_boston_common":  {"book_fid": 0x08E746, "refr_fid": 0x185CDB},  # Boston Common
    "mag_grognak_masspike":       {"book_fid": 0x08E747, "refr_fid": 0x185CB7},  # Mass Pike Interchange
    "mag_grognak_hydepark":       {"book_fid": 0x08E749, "refr_fid": 0x184DBE},  # Hyde Park
    "mag_msj_bloodclinic":        {"book_fid": 0x08E750, "refr_fid": 0x184DB6},  # Greater Mass Blood Clinic
    "mag_junktown_bigjohn":       {"book_fid": 0x092A63, "refr_fid": 0x184D8D},  # Big John's Salvage
    "mag_junktown_fourleaf":      {"book_fid": 0x092A64, "refr_fid": 0x184DAF},  # Four Leaf Fishpacking Plant
    "mag_tumblers_westroxbury":   {"book_fid": 0x092A70, "refr_fid": 0x03ECEA},  # West Roxbury Station
    "mag_tumblers_poseidon":      {"book_fid": 0x092A72, "refr_fid": 0x185CC7},  # Poseiden Energy Turbine #18-F
    "mag_tesla_genatomics":       {"book_fid": 0x092A79, "refr_fid": 0x2212FD},  # General Atomics Factory
    "mag_tesla_reeb":             {"book_fid": 0x092A80, "refr_fid": 0x185CCC},  # Reeb Marina
    "mag_awesome_trinity":        {"book_fid": 0x1696A7, "refr_fid": 0x23B4FA},  # Trinity Plaza (Trinity Church)
    "mag_robcofun_pipfall":       {"book_fid": 0x184DC4, "refr_fid": 0x249C80},  # Fort Hagen Command Center
    "mag_live_love_wrvr":         {"book_fid": 0x184DC6, "refr_fid": 0x184DC5},  # WRVR Broadcast Station
    "mag_live_love_fiddlers":     {"book_fid": 0x185CC2, "refr_fid": 0x185CC3},  # Fiddler's Green Trailer Estates

    # Unique Weapons & Equipment (static REFRs + CustomItemQuest dynamic named instances)
    "uniq_fatman_rdg":        {"refr_fid": 0x1C1450, "any_cf": True},         # Fat Man at Robotics Disposal Ground
    "uniq_cryolator":         {"fid": 0x00171B2B, "refr_fid": 0x198A16, "custom_name": b"Cryolator"},  # Cryolator in Vault 111
    "uniq_junkjet":           {"fid": 0x000E942B, "refr_fid": 0x1BBE35, "custom_name": b"Junk Jet"},   # Junk Jet in ArcJet Systems
    "uniq_shishkebab":        {"fid": 0x000FA2FB, "custom_name": b"Shishkebab"},
    "uniq_mascot_head":       {"fid": 0x0011E46D, "custom_name": b"Mascot Head"},
    "uniq_freefall_legs":     {"custom_name": b"Freefall"},
    "uniq_zetagun":           {"custom_name": b"Zeta Gun"},

    # Far Harbor & Nuka-World Magazines
    "mag_islander_1":         {"esm": "DLCCoast.esm", "book_fid": 0x04EF8F, "refr_fid": 0x054108, "perk_fid": 0x050B34},  # Islander's Almanac 03 (The Last Plank)
    "mag_islander_acadia":    {"esm": "DLCCoast.esm", "book_fid": 0x04EF92, "refr_fid": 0x054109, "perk_fid": 0x050B35},  # Islander's Almanac 04 (Acadia)
    "mag_islander_3":         {"esm": "DLCCoast.esm", "book_fid": 0x04EF94, "refr_fid": 0x05410B, "perk_fid": 0x050B36},  # Islander's Almanac 05 (National Park Visitor's Center)
    "mag_islander_4":         {"esm": "DLCCoast.esm", "book_fid": 0x04EF8D, "refr_fid": 0x05410A, "perk_fid": 0x050B33},  # Islander's Almanac 02 (Brooke's Head Lighthouse)
    "mag_islander_5":         {"esm": "DLCCoast.esm", "book_fid": 0x04EF8B, "refr_fid": 0x054107, "perk_fid": 0x050B32},  # Islander's Almanac 01 (Northwood Ridge Quarry)
    "mag_scav_1":             {"esm": "DLCNukaWorld.esm", "book_fid": 0x02A9F3, "custom_name": b"SCAV! Issue #1"},
    "mag_scav_2":             {"esm": "DLCNukaWorld.esm", "book_fid": 0x02A9F4, "custom_name": b"SCAV! Issue #2"},
    "mag_scav_3":             {"esm": "DLCNukaWorld.esm", "book_fid": 0x02A9F5, "custom_name": b"SCAV! Issue #3"},
    "mag_scav_4":             {"esm": "DLCNukaWorld.esm", "book_fid": 0x02A9F6, "custom_name": b"SCAV! Issue #4"},
    "mag_scav_5":             {"esm": "DLCNukaWorld.esm", "book_fid": 0x02A9F7, "custom_name": b"SCAV! Issue #5"},
    "mag_enclave_1":          {"esm": "ccOTMFO4001-Remnants.esl", "book_fid": 0x0001FE, "refr_fid": 0x000204},
    "mag_enclave_2":          {"esm": "ccOTMFO4001-Remnants.esl", "book_fid": 0x000200, "refr_fid": 0x000208},
    "mag_enclave_3":          {"esm": "ccOTMFO4001-Remnants.esl", "book_fid": 0x000202, "refr_fid": 0x000209},
    "uniq_bigjim":            {"custom_name": b"Big Jim\x00"},
    "uniq_reba2":             {"custom_name": b"Reba II\x00"},
    "uniq_fusil_terribles":   {"custom_name": b"Le Fusil Terribles\x00"},
    "uniq_pickmans_blade":    {"custom_name": b"Pickman's Blade\x00"},
    "uniq_eddie_peace":       {"custom_name": b"Eddie's Peace\x00"},
    "uniq_kremvh":            {"custom_name": b"Kremvh's Tooth\x00"},
    "uniq_prototype_up77":    {"custom_name": b"Limitless Potential\x00"},
    "uniq_world_series_bat":  {"custom_name": b"2076 World Series Baseball Bat\x00"},
    "uniq_kelloggs_pistol":   {"custom_name": b"Kellogg's Pistol\x00"},
    "uniq_grognak_axe":       {"custom_name": b"Grognak's Axe\x00"},
    "uniq_deliverer":         {"custom_name": b"Deliverer\x00"},
    "uniq_broadsider":        {"custom_name": b"Broadsider\x00"},
    "uniq_overseers_guardian":{"custom_name": b"Overseer's Guardian\x00"},
    "uniq_last_minute":       {"custom_name": b"The Last Minute\x00"},
    "uniq_piezonucleic":      {"fid": 0x001C0382, "misc_fid": 0x001C0382, "custom_name": b"Piezonucleic"},
    "uniq_silver_shroud_costume":  {"fid": 0x000E1A25, "misc_fid": 0x0003450A, "custom_name": (b"Silver Shroud Costume", b"Silver Shroud Armor")},
    "uniq_silver_shroud_prop_gun": {"fid": 0x0008BB31, "misc_fid": 0x0008BB31, "custom_name": b"Silver Submachine Gun"},
    "uniq_silver_shroud_photo":    {"book_fid": 0x0018AC1E, "refr_fid": 0x0018AC51, "custom_name": b"Silver Shroud Photo"},

    # Eddie Winter Holotapes (Nick Valentine: "Long Time Coming")
    "holotape_eddie_0":       {"misc_fid": 0x000EBE77},  # BADTFL Regional Office
    "holotape_eddie_1":       {"misc_fid": 0x000EBE78},  # Valentine Detective Agency
    "holotape_eddie_2":       {"misc_fid": 0x000EBE79},  # Malden Center
    "holotape_eddie_3":       {"misc_fid": 0x000EBE7A},  # Quincy Police Station
    "holotape_eddie_4":       {"misc_fid": 0x000EBE7B},  # Natick Police Department
    "holotape_eddie_5":       {"misc_fid": 0x000EBE7C},  # Nahant Sheriff's Department
    "holotape_eddie_6":       {"misc_fid": 0x000EBE7D},  # East Boston Police Station
    "holotape_eddie_7":       {"misc_fid": 0x000EBE7E},  # South Boston Police Department
    "holotape_eddie_8":       {"misc_fid": 0x000EBE7F},  # Police Precinct 8
    "holotape_eddie_9":       {"misc_fid": 0x000D4D93},  # Coast Guard Pier
}


def match_location(location_name: str, cell_id: str):
    """
    Match a save file's location_name and cell_id against COLLECTIBLES_LOCATIONS.
    Returns the matching dict or None.
    """
    loc_norm = (location_name or "").strip().lower()
    cell_norm = (cell_id or "").strip().lower()

    # Generic outdoor worldspace names shouldn't trigger an indoor dungeon match on their own
    generic_worldspaces = {
        "commonwealth",
        "the island",
        "nuka-world",
        "nukaworld",
        "dlc03farharbor",
    }

    # Pass 1: exact location name or cell EditorID match across all aliases
    for entry in COLLECTIBLES_LOCATIONS:
        for alias in entry["aliases"]:
            a_norm = alias.lower()
            if loc_norm and loc_norm not in generic_worldspaces and loc_norm == a_norm:
                return entry
            if cell_norm and cell_norm not in generic_worldspaces and cell_norm == a_norm:
                return entry

    # Pass 2: cell EditorID prefix/containment (e.g. Vault111Cryo02), or explicit display-name prefix
    for entry in COLLECTIBLES_LOCATIONS:
        for alias in entry["aliases"]:
            a_norm = alias.lower()
            if cell_norm and cell_norm not in generic_worldspaces:
                if cell_norm.startswith(a_norm) or (len(a_norm) >= 6 and a_norm in cell_norm):
                    return entry
            # Only match colon-qualified display names (e.g. "University Point: Sedgwick Hall"),
            # never unrelated sibling POIs that share a prefix ("Fort Hagen Filling Station").
            if loc_norm and loc_norm not in generic_worldspaces and " " in alias:
                if loc_norm.startswith(a_norm + ":") or a_norm.startswith(loc_norm + ":"):
                    return entry

    # Smart interior fallback: if inside any named interior cell not in generic worldspaces
    if loc_norm and loc_norm not in generic_worldspaces:
        return {
            "id": "cell_" + (cell_norm or loc_norm.replace(" ", "_")),
            "name": location_name.strip(),
            "aliases": [location_name.strip(), cell_id.strip()],
            "region": "Interior Location",
            "items": []
        }
    return None
