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
]
