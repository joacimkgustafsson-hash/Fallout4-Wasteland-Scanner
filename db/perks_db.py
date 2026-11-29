# -*- coding: utf-8 -*-
"""
Fallout 4 Perk Guide & Hidden Unlocks Database.
Verified Fallout4.esm PERK FormIDs for live rank detection from .fos saves,
paired with hidden crafting recipes, settlement unlocks, Automatron parts, and combat synergies.
All UI-facing strings are strictly in English.
"""

PERK_GUIDE_DATA = [
    # --- INTELLIGENCE ---
    {
        "id": "perk_chemist",
        "name": "Chemist",
        "special": "INT",
        "req": 7,
        "max_rank": 4,
        "rank_fids": [0x0E36FF, 0x0E3700, 0x0E3701, 0x1D2458],
        "tags": ["recipes", "survival", "combat"],
        "official": "Chems last +50% / +100% / +150% / +200% longer.",
        "hidden_unlocks": [
            "Rank 1 unlocks crafting Refreshing Beverage (heals 500 HP, removes 1000 Rads & all addictions — Survival god-tier!)",
            "Rank 1 unlocks crafting Antibiotics (cures all Survival diseases) & Herbal remedies",
            "Rank 1 unlocks crafting Overdrive (+25% dmg & +25% crit chance OUTSIDE V.A.T.S.), Fury, Ultra Jet, Psychobuff, Berry Mentats & Poisoned Caltrops (great caps farm!)",
            "Rank 1 unlocks crafting Skeeto Spit & Far Harbor Vim! / Nuka-World chem recipes"
        ],
    },
    {
        "id": "perk_science",
        "name": "Science!",
        "special": "INT",
        "req": 6,
        "max_rank": 4,
        "rank_fids": [0x0264D9, 0x0264DA, 0x0264DB, 0x16578F],
        "tags": ["recipes", "settlement", "combat"],
        "official": "Access to Rank 1–4 high-tech weapon, armor, and Power Armor mods.",
        "hidden_unlocks": [
            "Rank 1 unlocks Industrial Water Purifier (40 Water — foundation of Purified Water cap farming!) and Heavy Laser Turrets",
            "Rank 1–4 unlocks Fusion Generator (100 Power — Wasteland Workshop), Decontamination Arch, and Missile Turrets (with Gun Nut)",
            "Rank 4 unlocks Power Armor Jet Pack, Targeting HUD (highlights living enemies red), and Stealth Boy torso mod",
            "Required alongside Robotics Expert for high-tier Automatron Robot Workbench energy weapons & armor"
        ],
    },
    {
        "id": "perk_gun_nut",
        "name": "Gun Nut",
        "special": "INT",
        "req": 3,
        "max_rank": 4,
        "rank_fids": [0x04A0DA, 0x04A0DB, 0x04A0DC, 0x16578E],
        "tags": ["recipes", "settlement", "combat"],
        "official": "Access to Rank 1–4 ballistic weapon modifications.",
        "hidden_unlocks": [
            "Rank 1 unlocks Heavy Machinegun Turrets in settlements (huge defense upgrade over Mk1 turrets)",
            "Rank 3 (with Science! 1) unlocks Missile Turrets in settlements",
            "Tip: You can often strip high-tier mods off looted/bought guns at a weapon workbench and attach them without Gun Nut!"
        ],
    },
    {
        "id": "perk_medic",
        "name": "Medic",
        "special": "INT",
        "req": 2,
        "max_rank": 4,
        "rank_fids": [0x04C926, 0x06FA1C, 0x06FA1D, 0x065E35],
        "tags": ["settlement", "survival"],
        "official": "Stimpaks and RadAway restore 40% / 60% / 80% / 100% of lost health/radiation.",
        "hidden_unlocks": [
            "Rank 1 unlocks building First Aid Stations & Clinics / Surgery Centers in settlements (with Local Leader 2) — doctors cure Survival diseases & rads for 15 Caps!",
            "Rank 4 significantly increases the heal-over-time speed of Stimpaks & RadAway (critical in Survival mode)"
        ],
    },
    {
        "id": "perk_scrapper",
        "name": "Scrapper",
        "special": "INT",
        "req": 5,
        "max_rank": 2,
        "rank_fids": [0x065E65, 0x1D2483],
        "tags": ["recipes", "settlement"],
        "official": "Salvage uncommon (Rank 1) and rare (Rank 2) components from weapons & armor; highlights tagged items.",
        "hidden_unlocks": [
            "Rank 2 makes ANY container or world item holding your tagged junk components glow bright green/cyan — massive time-saver for Screws, Aluminum, Adhesive & Fiber Optics!",
            "Scrapping modded Pipe/Institute/Laser rifles with Rank 2 yields Copper, Screws, Plastic, Fiber Optics, Nuclear Material & Circuitry"
        ],
    },
    {
        "id": "perk_hacker",
        "name": "Hacker",
        "special": "INT",
        "req": 4,
        "max_rank": 4,
        "rank_fids": [0x052403, 0x052404, 0x052405, 0x1D245D],
        "tags": ["survival"],
        "official": "Hack Advanced (1), Expert (2), Master (3) terminals; never locked out (4).",
        "hidden_unlocks": [
            "Only 13 reachable password-less Master terminals exist in the entire game + DLCs (e.g. Prydwen Armory cage, Bridgeway Trust vault, FEV Lab laser grid)",
            "Bracket Trick works at ANY rank: click matching pairs like [..], {..}, <..>, (..) on the same line to remove duds or reset tries",
            "Rank 4 is largely unnecessary because backing out on 1 try left resets all 4 guesses immediately"
        ],
    },
    {
        "id": "perk_robotics_expert",
        "name": "Robotics Expert",
        "special": "INT",
        "req": 8,
        "max_rank": 3,
        "rank_fids": [0x04D889, 0x065E64, 0x1ACF96],
        "tags": ["recipes", "combat"],
        "official": "Hack robots to shut down (1), incite (2), or command (3).",
        "hidden_unlocks": [
            "Unlocks high-tier Automatron Robot Workbench mods (Sentry Bot, Assaultron Laser Head, Robobrain & Mr. Handy parts)",
            "Works on Gen 1/2 Synths & Sentry Bots — instant shutdown eliminates some of the deadliest enemies in the game!"
        ],
    },
    {
        "id": "perk_nuclear_physicist",
        "name": "Nuclear Physicist",
        "special": "INT",
        "req": 9,
        "max_rank": 3,
        "rank_fids": [0x1D246F, 0x1D2470, 0x1D2471],
        "tags": ["combat", "survival"],
        "official": "Radiation weapons deal +50%/+100% dmg; Fusion Cores last +25%/+50%/+100% longer; eject cores as grenades (3).",
        "hidden_unlocks": [
            "Doubles the Radiation damage on the Kiloton Radium Rifle (Far Harbor), Gamma Gun & Atom's Judgement!",
            "Doubles Gatling Laser ammo per Fusion Core (500 -> 1000 shots per core!)",
            "Warning on Rank 3: Pressing Grenade with no grenades equipped ejects a live Fusion Core right behind you"
        ],
    },

    # --- STRENGTH ---
    {
        "id": "perk_armorer",
        "name": "Armorer",
        "special": "STR",
        "req": 3,
        "max_rank": 4,
        "rank_fids": [0x04B254, 0x04B255, 0x04B256, 0x1797EA],
        "tags": ["recipes", "combat"],
        "official": "Access to Rank 1–4 armor and Power Armor mods.",
        "hidden_unlocks": [
            "Required to craft Ballistic Weave Mk II–V (up to 110 DR + 110 ER on regular under-clothes AND another 110 DR/ER on a battered fedora/newsboy cap once unlocked via Railroad DIA caches!)",
            "Unlocks Ultra-Light (+AP & low weight), Deep Pocketed (+Carry Weight), Dense (huge explosion resistance) & Asbestos Lining (fire immunity)"
        ],
    },
    {
        "id": "perk_blacksmith",
        "name": "Blacksmith",
        "special": "STR",
        "req": 4,
        "max_rank": 3,
        "rank_fids": [0x04B253, 0x04B26A, 0x0264D8],
        "tags": ["recipes", "combat"],
        "official": "Access to Rank 1–3 melee weapon mods.",
        "hidden_unlocks": [
            "Also required for crafting melee arms & blades in the Automatron Robot Workbench",
            "Rank 3 unlocks top-tier Power Armor arm mods (Tesla Bracers, Hydraulic Bracers)"
        ],
    },
    {
        "id": "perk_strong_back",
        "name": "Strong Back",
        "special": "STR",
        "req": 6,
        "max_rank": 4,
        "rank_fids": [0x04B24E, 0x065E5B, 0x065E5C, 0x1D2489],
        "tags": ["survival"],
        "official": "+25/+50 Carry Weight; run using AP while overencumbered (3); Fast Travel while overencumbered (4).",
        "hidden_unlocks": [
            "Rank 4 lets you loot an entire dungeon (500+ lbs of junk/armor) and Fast Travel straight back to your settlement!",
            "In Survival Mode, Rank 4 prevents periodic leg-crippling damage from being overencumbered (huge Survival QoL!)"
        ],
    },
    {
        "id": "perk_heavy_gunner",
        "name": "Heavy Gunner",
        "special": "STR",
        "req": 5,
        "max_rank": 5,
        "rank_fids": [0x04A0D6, 0x04A0D7, 0x04A0D8, 0x065E2A, 0x065E2B],
        "tags": ["combat"],
        "official": "Heavy guns deal +20% to +100% damage with improved hip-fire & stagger.",
        "hidden_unlocks": [
            "Stacks multiplicatively with Demolition Expert on the Fat Man, Missile Launcher & Broadsider!",
            "Applies to the Next-Gen Tesla Cannon & Heavy Incinerator"
        ],
    },
    {
        "id": "perk_big_leagues",
        "name": "Big Leagues",
        "special": "STR",
        "req": 2,
        "max_rank": 5,
        "rank_fids": [0x04A0B5, 0x0E36FC, 0x0E36FD, 0x0E36FE, 0x065E05],
        "tags": ["combat"],
        "official": "Melee weapons deal +20% to +100% damage, disarm, hit all targets in front (4), cripple/grand slam (5).",
        "hidden_unlocks": [
            "Warning on Rank 4: The sweeping cleave arc can accidentally hit friendly settlers/companions unless you have Inspirational Rank 1!"
        ],
    },

    # --- PERCEPTION ---
    {
        "id": "perk_demolition_expert",
        "name": "Demolition Expert",
        "special": "PER",
        "req": 5,
        "max_rank": 4,
        "rank_fids": [0x04C923, 0x04C924, 0x04C925, 0x065E13],
        "tags": ["recipes", "combat"],
        "official": "Explosives deal +25% to +100% dmg; throwing arc (2); larger radius (3); VATS-shot explosives do double dmg (4).",
        "hidden_unlocks": [
            "Rank 1 unlocks crafting ALL grenades & mines at the Chemistry Station (Frag, Plasma, Cryo, Pulse, Nuka Grenade, Bottlecap Mine)!",
            "Boosts the explosive area damage of Explosive Legendary weapons (Spray n' Pray, Kiloton Radium Rifle, Explosive Combat Shotgun) up to +100%!",
            "Stacks with Heavy Gunner on Missile Launcher, Fat Man & Next-Gen Grenade Launchers"
        ],
    },
    {
        "id": "perk_locksmith",
        "name": "Locksmith",
        "special": "PER",
        "req": 4,
        "max_rank": 4,
        "rank_fids": [0x0523FF, 0x052400, 0x052401, 0x1D246A],
        "tags": ["survival"],
        "official": "Pick Advanced (1), Expert (2), Master (3) locks; bobby pins never break (4).",
        "hidden_unlocks": [
            "Rank 3 unlocks the Cryolator display case in Vault 111 and dozens of Master safes/armories",
            "Rank 4 is usually skippable since bobby pins weigh 0 and are abundant everywhere"
        ],
    },
    {
        "id": "perk_rifleman",
        "name": "Rifleman",
        "special": "PER",
        "req": 2,
        "max_rank": 5,
        "rank_fids": [0x04A0B6, 0x04A0B7, 0x04A0B8, 0x06FA20, 0x065E52],
        "tags": ["combat"],
        "official": "Non-automatic rifles deal +20% to +100% damage and ignore up to 30% armor.",
        "hidden_unlocks": [
            "Applies to non-automatic Shotguns (Combat Shotgun, Double-Barrel), Plasma/Laser Rifles, Gauss Rifle, Overseer's Guardian (semi-auto) & Railway Rifle!"
        ],
    },

    # --- ENDURANCE ---
    {
        "id": "perk_aquaboy",
        "name": "Aquaboy / Aquagirl",
        "special": "END",
        "req": 5,
        "max_rank": 2,
        "rank_fids": [0x0E36F9, 0x1D248D],
        "tags": ["survival"],
        "official": "No radiation from swimming & breathe underwater (1); undetectable while submerged (2).",
        "hidden_unlocks": [
            "Turns Boston's rivers & ocean into completely safe, enemy-free stealth highways (huge in Survival mode!)",
            "Makes looting Spectacle Island, Nahant, Wreck of the FMS Northern Star & underwater Power Armor frames effortless"
        ],
    },
    {
        "id": "perk_lead_belly",
        "name": "Lead Belly",
        "special": "END",
        "req": 2,
        "max_rank": 3,
        "rank_fids": [0x04A0B9, 0x024B00, 0x024B01],
        "tags": ["survival"],
        "official": "Take less (1–2) or zero (3) radiation from eating and drinking.",
        "hidden_unlocks": [
            "At Rank 3, you can drink directly from any dirty puddle/river in Survival without taking Rads (note: still carries disease risk in Survival!)"
        ],
    },

    # --- CHARISMA ---
    {
        "id": "perk_cap_collector",
        "name": "Cap Collector",
        "special": "CHA",
        "req": 1,
        "max_rank": 3,
        "rank_fids": [0x1D2456, 0x0D75E2, 0x1D2457],
        "tags": ["settlement"],
        "official": "Better buying/selling prices (1–2); invest 500 Caps to permanently raise a vendor's cap pool (3).",
        "hidden_unlocks": [
            "Rank 2 is REQUIRED (with Local Leader 2) to build Level 3 Emporium stores in settlements — needed to recruit Tier 4 legendary merchants (Vault-Tec Rep, Anne Hargraves, Smiling Larry, The Scribe)!"
        ],
    },
    {
        "id": "perk_lone_wanderer",
        "name": "Lone Wanderer",
        "special": "CHA",
        "req": 3,
        "max_rank": 3,
        "rank_fids": [0x1D246B, 0x1D246D, 0x1D246E],
        "tags": ["combat", "survival"],
        "official": "When adventuring without a companion: -15%/-30% damage taken, +50/+100 Carry Weight, +25% damage (3).",
        "hidden_unlocks": [
            "SECRET SYNERGY: Works 100% WITH DOGMEAT! Dogmeat does NOT count as a companion for Lone Wanderer, so you get full damage reduction, +100 Carry Weight & +25% damage while Dogmeat holds enemies and carries extra loot!"
        ],
    },
    {
        "id": "perk_local_leader",
        "name": "Local Leader",
        "special": "CHA",
        "req": 6,
        "max_rank": 2,
        "rank_fids": [0x04D88D, 0x1D2468],
        "tags": ["settlement", "survival"],
        "official": "Establish Supply Lines between settlements (1); build Stores and Workstations in settlements (2).",
        "hidden_unlocks": [
            "Rank 1 shares ALL junk/crafting materials, food & water across every linked settlement (no need to haul junk manually!)",
            "Rank 2 unlocks Weapons, Armor, Chemistry, Cooking & Power Armor workbenches plus all 6 Vendor Store types"
        ],
    },
    {
        "id": "perk_animal_friend",
        "name": "Animal Friend",
        "special": "CHA",
        "req": 5,
        "max_rank": 3,
        "rank_fids": [0x01E67F, 0x04A0D9, 0x1D2450],
        "tags": ["settlement", "combat"],
        "official": "Aim at an animal below your level to pacify it (1), incite it to attack (2), or give it specific commands (3).",
        "hidden_unlocks": [
            "Rank 1 is REQUIRED to craft the Beta Wave Emitter in Wasteland Workshop (tames captured Deathclaws, Yao Guai, Radscorpions & Mirelurks in settlements so they never attack settlers!).",
            "Works on dogs, Yao Guai, Molerats, Radstags, and Brahmin — even mid-combat if you haven't damaged them yet."
        ],
    },
    {
        "id": "perk_party_boy",
        "name": "Party Boy / Party Girl",
        "special": "CHA",
        "req": 7,
        "max_rank": 3,
        "rank_fids": [0x04D887, 0x1D2473, 0x1D2474],
        "alt_rank_fids": [0x04D888, 0x1D2475, 0x1D2476],
        "tags": ["combat", "survival"],
        "official": "No alcohol addiction (1); double alcohol effects (2); +3 Luck while under the influence of alcohol (3).",
        "hidden_unlocks": [
            "Rank 2 doubles Dirty Wastelander to +6 STR (+60 Carry Weight & huge melee damage) and Rum/Wine/Bobrov's to +4 CHA for guaranteed speech checks!",
            "Stacks with food/chem buffs and Nuka-World/Far Harbor alcohol variants."
        ],
    },
    {
        "id": "perk_inspirational",
        "name": "Inspirational",
        "special": "CHA",
        "req": 8,
        "max_rank": 3,
        "rank_fids": [0x1D2461, 0x1D2462, 0x1D2463],
        "tags": ["combat", "survival"],
        "official": "Companions deal more damage & cannot hurt you (1); take less damage & cannot hurt you with explosives (2); +20 Carry Weight (3).",
        "hidden_unlocks": [
            "Rank 1 completely disables friendly-fire from your companion — you can give them Fat Mans, Missile Launchers, or Spray n' Pray without blowing yourself up!",
            "Rank 2 stops you from hurting your companion with your own grenades/explosives (and stops Companion Affinity drops from accidental friendly fire)."
        ],
    },
    {
        "id": "perk_wasteland_whisperer",
        "name": "Wasteland Whisperer",
        "special": "CHA",
        "req": 9,
        "max_rank": 3,
        "rank_fids": [0x1D248A, 0x1D248B, 0x1D248C],
        "tags": ["settlement", "combat"],
        "official": "Aim at a Wasteland creature below your level to pacify it (1), incite it (2), or command it (3).",
        "hidden_unlocks": [
            "Rank 1 is REQUIRED alongside Animal Friend 1 to build the Beta Wave Emitter for non-animal creatures (Deathclaws, Mirelurk Queens, Behemoths, Radscorpions, Ghouls).",
            "Can pacify Legendary creatures, Deathclaws & Feral Ghouls at range — pacified targets can be pickpocketed or safely walked past!"
        ],
    },
    {
        "id": "perk_intimidation",
        "name": "Intimidation",
        "special": "CHA",
        "req": 10,
        "max_rank": 3,
        "rank_fids": [0x1D02B5, 0x1D02B6, 0x1D02B7],
        "tags": ["combat", "survival"],
        "official": "Aim at any human opponent below your level with your weapon to pacify them (1), incite them to attack (2), or give them specific commands (3).",
        "hidden_unlocks": [
            "WORKS WITH SCOPES: You can pacify Raiders, Gunners & Trappers from sniper range through a scoped rifle before combat even starts!",
            "Pacified humans drop their weapons, can be traded with / pickpocketed freely, and stay pacified as long as you keep your gun drawn (holstering breaks pacify).",
            "Works on Legendary human enemies and Raider/Gunner bosses as long as their level is strictly lower than yours (CHA gear/chem buffs do NOT raise success rate — only player level & perk rank matter)."
        ],
    },

    # --- AGILITY ---
    {
        "id": "perk_gunslinger",
        "name": "Gunslinger",
        "special": "AGI",
        "req": 1,
        "max_rank": 5,
        "rank_fids": [0x04A09F, 0x04A0A9, 0x04A0AA, 0x06FA1E, 0x065E24],
        "tags": ["combat"],
        "official": "Non-automatic pistols deal +20% to +100% damage, increased range, disarm & cripple.",
        "hidden_unlocks": [
            "Applies to Deliverer, Kellogg's Pistol, Alien Blaster, Plasma/Laser Pistols (with pistol grip) & Gamma Gun!",
            "Increased range makes V.A.T.S. pistols accurate at sniper distances"
        ],
    },
    {
        "id": "perk_commando",
        "name": "Commando",
        "special": "AGI",
        "req": 2,
        "max_rank": 5,
        "rank_fids": [0x04A0C5, 0x04A0C6, 0x04A0C7, 0x06FA24, 0x065E0D],
        "tags": ["combat"],
        "official": "Automatic weapons deal +20% to +100% damage with improved hip-fire & stagger.",
        "hidden_unlocks": [
            "Stacks with Demolition Expert on Spray n' Pray & automatic Kiloton Radium Rifle for insane DPS!"
        ],
    },
    {
        "id": "perk_sneak",
        "name": "Sneak",
        "special": "AGI",
        "req": 3,
        "max_rank": 5,
        "rank_fids": [0x04C935, 0x0B9882, 0x0B9883, 0x0B9884, 0x0B9881],
        "tags": ["survival", "combat"],
        "official": "20%–50% harder to detect; never trigger floor traps (2) or enemy mines (3); running doesn't affect stealth (4).",
        "hidden_unlocks": [
            "Rank 3 makes you completely immune to triggering Frag Mines, Bottlecap Mines & Nuka Mines — massive lifesaver in Survival Mode (you can walk right up and disarm/loot every mine for free)!"
        ],
    },
    {
        "id": "perk_mister_sandman",
        "name": "Mister Sandman",
        "special": "AGI",
        "req": 4,
        "max_rank": 3,
        "rank_fids": [0x04B258, 0x1D2490, 0x1D2491],
        "tags": ["combat"],
        "official": "Instantly kill sleeping people; silenced weapons deal +15%/+30%/+50% sneak attack damage.",
        "hidden_unlocks": [
            "Combines with Ninja Rank 3 + Deacon's Cloak & Dagger perk for up to 4.8x silenced sneak attack multipliers!"
        ],
    },
    {
        "id": "perk_action_boy",
        "name": "Action Boy / Action Girl",
        "special": "AGI",
        "req": 5,
        "max_rank": 2,
        "rank_fids": [0x04D869, 0x065DF5],
        "alt_rank_fids": [0x04D872, 0x065DF6],
        "tags": ["combat", "survival"],
        "official": "Action Points regenerate 25% / 50% faster (75% at Rank 3 with Far Harbor).",
        "hidden_unlocks": [
            "Also speeds up sprinting recovery across the Wasteland and AP recovery while overencumbered with Strong Back 3!"
        ],
    },
    {
        "id": "perk_ninja",
        "name": "Ninja",
        "special": "AGI",
        "req": 7,
        "max_rank": 3,
        "rank_fids": [0x04D8A6, 0x0E3704, 0x0E3705],
        "tags": ["combat"],
        "official": "Ranged sneak attacks do 2.5x / 3.0x / 3.5x damage; melee sneak attacks do 4x / 5x / 10x damage.",
        "hidden_unlocks": [
            "10x melee sneak multiplier stacks with Blitz + Big Leagues for one-shotting Behemoths and Mirelurk Queens!",
            "Stacks with Mister Sandman & Deacon's Cloak & Dagger on silenced guns"
        ],
    },

    # --- LUCK ---
    {
        "id": "perk_fortune_finder",
        "name": "Fortune Finder",
        "special": "LCK",
        "req": 1,
        "max_rank": 4,
        "rank_fids": [0x04C942, 0x1ACF98, 0x1ACF99, 0x215CD4],
        "tags": ["survival"],
        "official": "Find more bottle caps in containers; enemies may explode into a shower of caps (4).",
        "hidden_unlocks": [
            "Rank 4 cap-explosions happen frequently and shower 10–30+ extra caps per proc around fallen enemies"
        ],
    },
    {
        "id": "perk_scrounger",
        "name": "Scrounger",
        "special": "LCK",
        "req": 2,
        "max_rank": 4,
        "rank_fids": [0x04A0B0, 0x1ACF9A, 0x1ACF9B, 0x1EB99C],
        "tags": ["survival", "combat"],
        "official": "Find more ammunition in containers; chance to gain ammo on final shot in clip (4).",
        "hidden_unlocks": [
            "Also increases the chance of finding bundles of 4 Fusion Cores inside random ammo boxes & green military trunks!"
        ],
    },
    {
        "id": "perk_bloody_mess",
        "name": "Bloody Mess",
        "special": "LCK",
        "req": 3,
        "max_rank": 4,
        "rank_fids": [0x04A0BB, 0x1D2453, 0x1D2454, 0x1F418E],
        "tags": ["combat"],
        "official": "+5%/+10%/+15% bonus damage in combat; exploding enemies can cause nearby enemies to explode too (4).",
        "hidden_unlocks": [
            "Universal +15% damage bonus applies to EVERY weapon type, grenades, melee, bash, and bleed/poison effects!"
        ],
    },
    {
        "id": "perk_idiot_savant",
        "name": "Idiot Savant",
        "special": "LCK",
        "req": 5,
        "max_rank": 3,
        "rank_fids": [0x1D245E, 0x1D245F, 0x1D2460],
        "tags": ["survival"],
        "official": "Randomly receive 3x (1) or 5x (2) XP for any action; lower INT increases chance.",
        "hidden_unlocks": [
            "Triggers on Quest Turn-Ins (turning a 400 XP quest into 2,000 XP!) and settlement crafting!",
            "Even at high Intelligence (INT 10+), Rank 2 still gives a meaningful average XP boost over time"
        ],
    },
    {
        "id": "perk_better_criticals",
        "name": "Better Criticals",
        "special": "LCK",
        "req": 6,
        "max_rank": 3,
        "rank_fids": [0x04D87A, 0x065E03, 0x065E04],
        "tags": ["combat"],
        "official": "Critical hits deal +50% / +100% / +150% extra damage.",
        "hidden_unlocks": [
            "Stacks with Chem 'Overdrive' (from Chemist Rank 1) which gives +25% crit chance OUTSIDE V.A.T.S., plus weapon Calibrated receivers & Righteous Authority!"
        ],
    },

    # --- REMAINING S.P.E.C.I.A.L. PERKS (COMPLETE 70/70 COVERAGE) ---
    # STRENGTH (1, 7, 8, 9, 10)
    {
        "id": "perk_iron_fist",
        "name": "Iron Fist",
        "special": "STR",
        "req": 1,
        "max_rank": 5,
        "rank_fids": [0x01DAFE, 0x01DAFF, 0x01DB00, 0x065E42, 0x065E43],
        "tags": ["combat"],
        "official": "Punching attacks do +20% to +100% more damage; disarm (2), cripple (3–4), paralyze on V.A.T.S. crit (5).",
        "hidden_unlocks": [
            "Applies to Power Fist, Deathclaw Gauntlet & Knuckles — AND works with Unarmed Power Armor mods (Tesla Bracers / Hydraulic Bracers / Rusty Knuckles)!"
        ],
    },
    {
        "id": "perk_steady_aim",
        "name": "Steady Aim",
        "special": "STR",
        "req": 7,
        "max_rank": 2,
        "rank_fids": [0x1D2487, 0x1D2488],
        "tags": ["combat"],
        "official": "Hip-fire accuracy is improved when firing any gun (1–2).",
        "hidden_unlocks": [
            "Dramatically tightens Shotgun pellet spread and Heavy Weapon (Minigun / Gatling Laser) hip-fire accuracy when running & gunning."
        ],
    },
    {
        "id": "perk_basher",
        "name": "Basher",
        "special": "STR",
        "req": 8,
        "max_rank": 4,
        "rank_fids": [0x065DF9, 0x065DFA, 0x065DFB, 0x065DFC],
        "tags": ["combat"],
        "official": "Gun bashing does +25% to +100% damage, may cripple (3), and may inflict Critical Hits (4).",
        "hidden_unlocks": [
            "SECRET MINIGUN SHREDDER SYNERGY: A Minigun with the Shredder barrel mod and ZERO 5mm ammo spins as a chainsaw melee weapon that counts as Gun Bashing — Basher doubles its DPS and shreds enemies without spending a single bullet!"
        ],
    },
    {
        "id": "perk_rooted",
        "name": "Rooted",
        "special": "STR",
        "req": 9,
        "max_rank": 3,
        "rank_fids": [0x1D247F, 0x1D2480, 0x1D2482],
        "tags": ["combat"],
        "official": "While standing still, gain +25/+50 Damage Resistance and +25%/+50% melee & unarmed damage; may disarm melee attackers (3).",
        "hidden_unlocks": [
            "WORKS DURING V.A.T.S. BLITZ: Because your character is technically 'standing still' during V.A.T.S. melee animations, Rooted triggers on every V.A.T.S. Blitz teleport strike!"
        ],
    },
    {
        "id": "perk_pain_train",
        "name": "Pain Train",
        "special": "STR",
        "req": 10,
        "max_rank": 3,
        "rank_fids": [0x04D89B, 0x065E3C, 0x065E3D],
        "tags": ["combat"],
        "official": "While wearing Power Armor, sprinting into enemies hurts & staggers them (1–2), or knocks them down with a massive impact (3).",
        "hidden_unlocks": [
            "Works in mid-air with a Power Armor Jet Pack — dropping onto enemies triggers the impact stagger!",
            "Careful around friendly NPCs & settlers: sprinting into them in Power Armor can deal damage and turn them hostile!"
        ],
    },

    # PERCEPTION (1, 3, 6, 7, 8, 9, 10)
    {
        "id": "perk_pickpocket",
        "name": "Pickpocket",
        "special": "PER",
        "req": 1,
        "max_rank": 4,
        "rank_fids": [0x04D88A, 0x0E3702, 0x0E3703, 0x1D248F],
        "tags": ["combat", "survival"],
        "official": "+25% to +100% easier pickpocketing; place live grenades in pockets (2); steal equipped weapons (3) and equipped items (4).",
        "hidden_unlocks": [
            "Rank 2 ('Shady' grenade reverse-pickpocket) silently insta-kills almost any NPC without alerting allies!",
            "Rank 4 lets you steal Fusion Cores right out of enemy Power Armor frames (forcing them to eject so you can claim the frame!), plus unique outfits like Maxson's Battlecoat."
        ],
    },
    {
        "id": "perk_awareness",
        "name": "Awareness",
        "special": "PER",
        "req": 3,
        "max_rank": 1,
        "rank_fids": [0x0D2287],
        "tags": ["combat"],
        "official": "View a target's specific damage resistances and level in V.A.T.S.",
        "hidden_unlocks": [
            "Immediately reveals hidden Legendary Synths / disguised enemies' exact level & resistances (Far Harbor adds Rank 2 for +5% V.A.T.S. hit chance & damage)."
        ],
    },
    {
        "id": "perk_night_person",
        "name": "Night Person",
        "special": "PER",
        "req": 6,
        "max_rank": 2,
        "rank_fids": [0x04C93B, 0x1D2495],
        "tags": ["survival"],
        "official": "Gain +2/+3 Intelligence & Perception between 6 PM and 6 AM; Night Vision when sneaking (2).",
        "hidden_unlocks": [
            "The +3 INT bonus at night directly boosts ALL XP gained from quests, kills, and crafting by ~9% (turn in big quests after 6 PM!).",
            "Note: Rank 2's sneak Night Vision tint can be bright in already-lit interiors."
        ],
    },
    {
        "id": "perk_refractor",
        "name": "Refractor",
        "special": "PER",
        "req": 7,
        "max_rank": 5,
        "rank_fids": [0x0CA99D, 0x0CA99E, 0x0CA99F, 0x065E4B, 0x065E4C],
        "tags": ["survival"],
        "official": "Instantly gain +10 to +50 Energy Resistance permanently.",
        "hidden_unlocks": [
            "Applies even without armor (great when wearing Charisma/dialogue outfits or a Hazmat Suit)."
        ],
    },
    {
        "id": "perk_sniper",
        "name": "Sniper",
        "special": "PER",
        "req": 8,
        "max_rank": 3,
        "rank_fids": [0x04C92A, 0x04C92B, 0x04C92C],
        "tags": ["combat"],
        "official": "Improved control & longer breath-hold with scopes (1); knock down targets with scoped non-automatic rifles (2); +25% V.A.T.S. headshot accuracy with scoped rifles (3).",
        "hidden_unlocks": [
            "Rank 2 knockdown works on HUGE enemies (Deathclaws, Behemoths, Sentry Bots) even with rapid semi-auto scoped rifles!",
            "Rank 3 stacks multiplicatively with MacCready's Killshot (+20% V.A.T.S. headshot accuracy)."
        ],
    },
    {
        "id": "perk_penetrator",
        "name": "Penetrator",
        "special": "PER",
        "req": 9,
        "max_rank": 2,
        "rank_fids": [0x024AFF, 0x1D2477],
        "tags": ["combat"],
        "official": "Target enemy body parts blocked by cover in V.A.T.S. with decreased (1) or zero (2) accuracy penalty.",
        "hidden_unlocks": [
            "LETS YOU SNIPE FUSION CORES & COMBAT INHIBITORS THROUGH ENEMIES' BODIES from the front — insta-cripples Sentry Bots, Power Armor Raiders & Mirelurks through their shells!"
        ],
    },
    {
        "id": "perk_concentrated_fire",
        "name": "Concentrated Fire",
        "special": "PER",
        "req": 10,
        "max_rank": 3,
        "rank_fids": [0x04D890, 0x1D2459, 0x1D245A],
        "tags": ["combat"],
        "official": "Every V.A.T.S. attack on the same body part gains +10%/+15%/+20% accuracy and +20% damage (3).",
        "hidden_unlocks": [
            "With low-AP pistols like Deliverer, you can queue 10+ shots on a distant head at 1% hit chance and watch accuracy jump to 95% by shot #5!"
        ],
    },

    # ENDURANCE (1, 3, 4, 6, 7, 8, 9, 10)
    {
        "id": "perk_toughness",
        "name": "Toughness",
        "special": "END",
        "req": 1,
        "max_rank": 5,
        "rank_fids": [0x04A0AB, 0x04A0AE, 0x04A0AF, 0x065E5D, 0x065E5E],
        "tags": ["survival"],
        "official": "Instantly gain +10 to +50 Damage Resistance permanently.",
        "hidden_unlocks": [
            "Flat DR is always active even inside a Hazmat Suit or tuxedo (though Railroad Ballistic Weave gives +110/+110 DR on regular clothes later)."
        ],
    },
    {
        "id": "perk_life_giver",
        "name": "Life Giver",
        "special": "END",
        "req": 3,
        "max_rank": 3,
        "rank_fids": [0x04A0CF, 0x1D2465, 0x1D2467],
        "tags": ["survival"],
        "official": "Gain +20 / +40 / +60 maximum Health, plus slow passive HP regeneration out of combat (3).",
        "hidden_unlocks": [
            "Rank 3 passive health regeneration saves huge amounts of Stimpaks & healing food in Survival Mode!"
        ],
    },
    {
        "id": "perk_chem_resistant",
        "name": "Chem Resistant",
        "special": "END",
        "req": 4,
        "max_rank": 2,
        "rank_fids": [0x04A0D5, 0x065E0C],
        "tags": ["survival", "combat"],
        "official": "50% less likely to get addicted to chems (1); completely immune to chem addiction (2).",
        "hidden_unlocks": [
            "Rank 2 pairs with Chemist so you can spam PsychoJet, Overdrive, and Bufftats every fight with zero addiction penalty (no need to carry Addictol)."
        ],
    },
    {
        "id": "perk_rad_resistant",
        "name": "Rad Resistant",
        "special": "END",
        "req": 6,
        "max_rank": 3,
        "rank_fids": [0x1D2479, 0x1D247A, 0x1D247B],
        "tags": ["survival"],
        "official": "Instantly gain +10 / +20 / +30 Radiation Resistance (+40 at Rank 4 with Far Harbor).",
        "hidden_unlocks": [
            "Helps reduce passive radiation from Radstorms and irradiated water without swapping into a Hazmat Suit."
        ],
    },
    {
        "id": "perk_adamantium_skeleton",
        "name": "Adamantium Skeleton",
        "special": "END",
        "req": 7,
        "max_rank": 3,
        "rank_fids": [0x04C92D, 0x024AFD, 0x024AFE],
        "tags": ["survival", "combat"],
        "official": "Limb damage reduced by 30% (1), 60% (2), or completely eliminated (3).",
        "hidden_unlocks": [
            "Rank 3 prevents ALL crippled limbs — including your own explosive splash damage and hard falls (in Survival Mode, limbs no longer auto-heal after combat, making this huge!)."
        ],
    },
    {
        "id": "perk_cannibal",
        "name": "Cannibal",
        "special": "END",
        "req": 8,
        "max_rank": 3,
        "rank_fids": [0x04B259, 0x1D1A62, 0x1D1A63],
        "tags": ["survival"],
        "official": "Eat human corpses to restore Health (1), plus Ghouls & Super Mutants (2), and restore significantly more Health (3).",
        "hidden_unlocks": [
            "STRONG LIKES IT: Strong gains affinity every time you eat a corpse! (Most other good-aligned companions dislike it.)",
            "SURVIVAL WARNING: Eating corpses in Survival Mode triggers the 'Dark Craving' addiction (only cured by Refreshing Beverage or Addictol/doctors)."
        ],
    },
    {
        "id": "perk_ghoulish",
        "name": "Ghoulish",
        "special": "END",
        "req": 9,
        "max_rank": 3,
        "rank_fids": [0x04D89E, 0x065E22, 0x065E23],
        "tags": ["survival"],
        "official": "Radiation now regenerates your lost Health (1–3); some Feral Ghouls may randomly become friendly (3).",
        "hidden_unlocks": [
            "Nuka-World adds Rank 4 which slowly removes stored Radiation over time!"
        ],
    },
    {
        "id": "perk_solar_powered",
        "name": "Solar Powered",
        "special": "END",
        "req": 10,
        "max_rank": 3,
        "rank_fids": [0x04D8A7, 0x1D2484, 0x1D2485],
        "tags": ["survival", "combat"],
        "official": "+2 STR & END in sunlight 6 AM–6 PM (1); sunlight slowly heals radiation (2) and health (3).",
        "hidden_unlocks": [
            "Rank 2+3 literally eliminates the need for RadAway & Stimpaks outdoors during daytime — free rad-scrubbing & healing even in Survival Mode!"
        ],
    },

    # CHARISMA (2, 4)
    {
        "id": "perk_lady_killer",
        "name": "Lady Killer / Black Widow",
        "special": "CHA",
        "req": 2,
        "max_rank": 3,
        "rank_fids": [0x019AA3, 0x065E33, 0x065E34],
        "alt_rank_fids": [0x04A0D4, 0x065E31, 0x065E32],
        "tags": ["combat"],
        "official": "+5%/+10%/+15% damage and easier persuasion in dialogue against the opposite sex (Intimidation boost at Rank 3).",
        "hidden_unlocks": [
            "Majority of human Raiders/Gunners/Trappers are male, making Black Widow (for female characters) a near-universal +15% human damage boost plus bonus dialogue persuasion!"
        ],
    },
    {
        "id": "perk_attack_dog",
        "name": "Attack Dog",
        "special": "CHA",
        "req": 4,
        "max_rank": 3,
        "rank_fids": [0x04B26D, 0x1D244D, 0x1D244E],
        "tags": ["combat"],
        "official": "Dogmeat can hold enemies (1), chance to cripple (2), and cause bleeding (3); Nuka-World adds Rank 4 (-10% dmg taken).",
        "hidden_unlocks": [
            "SYNERGY: Stacks with Lone Wanderer! You can take BOTH Attack Dog + Lone Wanderer while traveling with Dogmeat."
        ],
    },

    # INTELLIGENCE (1, 10)
    {
        "id": "perk_vans",
        "name": "V.A.N.S.",
        "special": "INT",
        "req": 1,
        "max_rank": 1,
        "rank_fids": [0x0207D1],
        "tags": ["survival"],
        "official": "Hold V.A.T.S. to display the path to your closest active quest target (Nuka-World Rank 2 gives +2 Perception).",
        "hidden_unlocks": [
            "Useful inside maze-like interiors when quest doors are tucked away; with Nuka-World DLC, Rank 2 grants a permanent +2 PER bonus!"
        ],
    },
    {
        "id": "perk_nerd_rage",
        "name": "Nerd Rage!",
        "special": "INT",
        "req": 10,
        "max_rank": 3,
        "rank_fids": [0x04D886, 0x065E37, 0x065E38],
        "tags": ["combat", "survival"],
        "official": "When Health drops below 20%, time slows down and you gain +20/+30/+40 DR and +20%/+30%/+40% damage (kills restore HP at Rank 3).",
        "hidden_unlocks": [
            "Triggers automatic Jet-style slow-motion rescue whenever you take lethal-range burst damage — huge safety net against surprise Mini Nukes or Assaultrons!"
        ],
    },

    # AGILITY (6, 8, 9, 10)
    {
        "id": "perk_moving_target",
        "name": "Moving Target",
        "special": "AGI",
        "req": 6,
        "max_rank": 3,
        "rank_fids": [0x04DDEE, 0x1D2492, 0x1E0791],
        "tags": ["survival", "combat"],
        "official": "Gain +25/+50 Damage & Energy Resistance while sprinting; sprinting costs 50% less AP (3).",
        "hidden_unlocks": [
            "Rank 3 (-50% sprint AP cost) ALSO halves AP drain while overencumbered with Strong Back Rank 3 — lets you jog/sprint across the map carrying 1,000+ lbs of loot!"
        ],
    },
    {
        "id": "perk_quick_hands",
        "name": "Quick Hands",
        "special": "AGI",
        "req": 8,
        "max_rank": 2,
        "rank_fids": [0x0221FC, 0x1D2478],
        "tags": ["combat"],
        "official": "Reload all guns faster (1); reloading in V.A.T.S. costs zero Action Points (2) (Nuka-World Rank 3: +10 AP).",
        "hidden_unlocks": [
            "Huge DPS boost for slow-reloading weapons like Double-Barrel Shotguns, Lever-Action Rifles, Missile Launchers & Fat Mans!"
        ],
    },
    {
        "id": "perk_blitz",
        "name": "Blitz",
        "special": "AGI",
        "req": 9,
        "max_rank": 2,
        "rank_fids": [0x1D2451, 0x1D2452],
        "tags": ["combat"],
        "official": "Find the gap and make the tackle: V.A.T.S. melee distance is increased significantly (1) and even further + extra damage by distance (2).",
        "hidden_unlocks": [
            "TELEPORT THROUGH HAZARDS & ELEVATION: Blitz teleports you across catwalks, over mines, and up/down ledges directly to the target in V.A.T.S.!",
            "Stacks with Rooted (+50% melee damage) & Ninja (10x melee sneak damage) on every V.A.T.S. Blitz strike!"
        ],
    },
    {
        "id": "perk_gun_fu",
        "name": "Gun Fu",
        "special": "AGI",
        "req": 10,
        "max_rank": 3,
        "rank_fids": [0x04D881, 0x1D244F, 0x1D245C],
        "tags": ["combat"],
        "official": "Do +25%/+50% damage to your 2nd/3rd V.A.T.S. target, and automatically score Critical Hits on your 4th+ target (3).",
        "hidden_unlocks": [
            "At Rank 3, you can queue 3 cheap 1-AP shots on throwaway targets/limbs and then dump guaranteed FREE Crits onto a boss on targets 4+ without spending your Crit Meter!"
        ],
    },

    # LUCK (4, 7, 8, 9, 10)
    {
        "id": "perk_mysterious_stranger",
        "name": "Mysterious Stranger",
        "special": "LCK",
        "req": 4,
        "max_rank": 3,
        "rank_fids": [0x04C929, 0x1D2493, 0x1D2494],
        "tags": ["combat"],
        "official": "The Mysterious Stranger appears occasionally in V.A.T.S. to lend a hand with deadly accuracy (fills Crit meter on kill at Rank 3).",
        "hidden_unlocks": [
            "NICK VALENTINE EASTER EGG: Nick has special unique voice lines whenever the Mysterious Stranger appears while Nick is your companion — he's been tracking the Stranger for years (see the case file under Nick's bed)!"
        ],
    },
    {
        "id": "perk_critical_banker",
        "name": "Critical Banker",
        "special": "LCK",
        "req": 7,
        "max_rank": 3,
        "rank_fids": [0x04C91F, 0x04C920, 0x04C921],
        "tags": ["combat"],
        "official": "Save 1 / 2 / 3 Critical Hits in V.A.T.S. to use whenever you need them (chance for extra crit at Rank 3).",
        "hidden_unlocks": [
            "Banked Crits NEVER expire and are 100% guaranteed to hit in V.A.T.S. regardless of range or 1% hit chance — ideal for sniping distant bosses or mini-nuke carriers!"
        ],
    },
    {
        "id": "perk_grim_reapers_sprint",
        "name": "Grim Reaper's Sprint",
        "special": "LCK",
        "req": 8,
        "max_rank": 3,
        "rank_fids": [0x04D8A2, 0x065E3E, 0x065E3F],
        "tags": ["combat"],
        "official": "Kills in V.A.T.S. have a 15% / 25% / 35% chance to restore all Action Points (and refill Crit meter at Rank 3).",
        "hidden_unlocks": [
            "Rank 3 refills BOTH full AP and your Critical Meter — creating an infinite V.A.T.S. chain-kill loop in crowded dungeons."
        ],
    },
    {
        "id": "perk_four_leaf_clover",
        "name": "Four Leaf Clover",
        "special": "LCK",
        "req": 9,
        "max_rank": 4,
        "rank_fids": [0x04D895, 0x065E20, 0x065E21, 0x1D245B],
        "tags": ["combat"],
        "official": "Each hit in V.A.T.S. has a chance to fill your Critical Meter (up to Rank 4).",
        "hidden_unlocks": [
            "MULTI-PELLET SHOTGUNS & AUTOMATIC BURSTS: Each individual shotgun pellet or V.A.T.S. burst hit rolls the Four Leaf Clover chance independently — shotguns fill your Crit meter almost every shot!"
        ],
    },
    {
        "id": "perk_ricochet",
        "name": "Ricochet",
        "special": "LCK",
        "req": 10,
        "max_rank": 3,
        "rank_fids": [0x1D247C, 0x1D247D, 0x1D247E],
        "tags": ["combat"],
        "official": "An enemy's ranged attack will sometimes ricochet back and instantly kill them; closer to death increases chance (fills Crit meter at Rank 3).",
        "hidden_unlocks": [
            "Can even ricochet and insta-kill high-level Gunners or Legendary enemies on a lucky trigger while filling your Critical Meter at Rank 3."
        ],
    },
]
