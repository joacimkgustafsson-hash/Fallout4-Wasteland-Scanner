"""
Fallout 4 Faction Questlines, Cutoff Points & 'Point of No Return' Database.
Defines quest flow, FormIDs, rewards, safe stopping points, and hostile triggers
for all 4 factions: Minutemen, Brotherhood of Steel, The Railroad, and The Institute.
"""

FACTION_QUESTS = {
    "brotherhood": {
        "id": "bos",
        "name": "Brotherhood of Steel",
        "icon": "🛡️",
        "color": "#e5b8ff",
        "summary": "Militaristic techno-religious order dedicated to eradicating synths, super mutants, and securing advanced technology.",
        "max_safe_quest": "Blind Betrayal (Complete) - STOP before talking to Kells for Tactical Thinking!",
        "key_rewards": [
            "Righteous Authority (Laser Rifle)",
            "T-60 Power Armor (Knight & Paladin models)",
            "Vertibird Signal Grenades (Fast travel in Survival)",
            "Paladin Danse companion & 'Know Your Enemy' perk"
        ],
        "quests": [
            {
                "id": "BoS100",
                "fid": 0x05DDAB,
                "name": "Fire Support",
                "tier": "safe",
                "desc": "Assist Paladin Danse defending Cambridge Police Station against feral ghouls.",
                "cutoff_warning": None
            },
            {
                "id": "BoS101",
                "fid": 0x06F5C1,
                "name": "Call to Arms",
                "tier": "safe",
                "desc": "Retrieve the Deep Range Transmitter from ArcJet Systems with Danse. Rewards Righteous Authority.",
                "cutoff_warning": None
            },
            {
                "id": "BoS201",
                "fid": 0x02BF21,
                "name": "Semper Invicta",
                "tier": "safe",
                "desc": "Join the Brotherhood as an Initiate; complete support missions for Rhys and Haylen.",
                "cutoff_warning": None
            },
            {
                "id": "BoS202",
                "fid": 0x0537FF,
                "name": "Shadow of Steel",
                "tier": "safe",
                "desc": "Board the Vertibird to the command airship Prydwen upon its arrival in the Commonwealth.",
                "cutoff_warning": None
            },
            {
                "id": "BoS203",
                "fid": 0x09FF4E,
                "name": "Tour of Duty",
                "tier": "safe",
                "desc": "Meet Elder Maxson and the senior officers aboard the Prydwen. Promoted to Knight, awarded T-60 Power Armor.",
                "cutoff_warning": None
            },
            {
                "id": "BoS204",
                "fid": 0x13C640,
                "name": "Show No Mercy",
                "tier": "safe",
                "desc": "Clear Super Mutants from Fort Strong using Vertibird minigun. Unlocks Vertibird Signal Grenades.",
                "cutoff_warning": None
            },
            {
                "id": "BoS301",
                "fid": 0x0AE51C,
                "name": "From Within",
                "tier": "safe",
                "desc": "Recruit Dr. Madison Li from the Institute to return to the Brotherhood.",
                "cutoff_warning": None
            },
            {
                "id": "BoS302",
                "fid": 0x0B9F9D,
                "name": "Outside the Wire",
                "tier": "safe",
                "desc": "Deliver the Institute network scanner holotape to Proctor Ingram.",
                "cutoff_warning": None
            },
            {
                "id": "BoS302B",
                "fid": 0x107A1C,
                "name": "Liberty Reprimed",
                "tier": "safe",
                "desc": "Rebuild Liberty Prime by sourcing high-powered magnets and nuclear bombs.",
                "cutoff_warning": None
            },
            {
                "id": "BoS303",
                "fid": 0x0FDC8C,
                "name": "Blind Betrayal",
                "tier": "caution",
                "desc": "Confront Paladin Danse at Listening Post Bravo. Save him or execute him. Promoted to Paladin, unlocks Danse perk.",
                "cutoff_warning": "SWEET SPOT ALERT: Turn this in to Maxson, BUT DO NOT TALK TO CAPTAIN KELLS NEXT!"
            },
            {
                "id": "BoS304",
                "fid": 0x173ED9,
                "name": "Tactical Thinking",
                "tier": "danger",
                "desc": "Elder Maxson orders the total annihilation of the Railroad.",
                "cutoff_warning": "CRITICAL CUTOFF: TALKING TO KELLS IMMEDIATELY MAKES THE RAILROAD PERMANENT ENEMIES! Do not speak to Kells if you want to keep the Railroad alive."
            },
            {
                "id": "BoS305",
                "fid": 0x182EAE,
                "name": "Spoils of War",
                "tier": "danger",
                "desc": "Retrieve the Beryllium Agitator from Mass Fusion.",
                "cutoff_warning": "CRITICAL CUTOFF: BOARDING THE VERTIBIRD TO MASS FUSION MAKES THE INSTITUTE PERMANENT ENEMIES!"
            },
            {
                "id": "BoS306",
                "fid": 0x182EAF,
                "name": "Ad Victoriam",
                "tier": "endgame",
                "desc": "March alongside Liberty Prime to the C.I.T. ruins to breach the Institute.",
                "cutoff_warning": "Endgame quest. Full-scale assault on the Institute."
            },
            {
                "id": "BoS307",
                "fid": 0x10C3CE,
                "name": "The Nuclear Option (Brotherhood)",
                "tier": "endgame",
                "desc": "Detonate a nuclear charge inside the Institute reactor.",
                "cutoff_warning": "Destroys the Institute permanently."
            }
        ]
    },
    "railroad": {
        "id": "rr",
        "name": "The Railroad",
        "icon": "🚂",
        "color": "#66d9ff",
        "summary": "Underground abolitionist network dedicated to freeing sentient Generation 3 synths from Institute enslavement.",
        "max_safe_quest": "Underground Undercover (Part 1 - up to 'Continue working with Father') & Tradecraft (Ballistic Weave!)",
        "key_rewards": [
            "Deliverer (Unique silenced 10mm pistol)",
            "Ballistic Weave armor modification (from PAM/Tinker Tom!)",
            "Deacon companion & 'Cloak & Dagger' sneak perk",
            "Stealth Boy upgrades & Railway Rifle"
        ],
        "quests": [
            {
                "id": "RR101",
                "fid": 0x0459D2,
                "name": "Road to Freedom",
                "tier": "safe",
                "desc": "Follow the Freedom Trail through Boston to the Old North Church crypt.",
                "cutoff_warning": None
            },
            {
                "id": "RR102",
                "fid": 0x06FA37,
                "name": "Tradecraft",
                "tier": "safe",
                "desc": "Infiltrate the Slocum's Joe switchboard with Deacon. Rewards Deliverer pistol. CRITICAL: Complete PAM DIA cache quests right after for Ballistic Weave!",
                "cutoff_warning": None
            },
            {
                "id": "RR201",
                "fid": 0x0B2D48,
                "name": "Underground Undercover",
                "tier": "caution",
                "desc": "Work covertly with synth patriot 'Z1-14' inside the Institute to orchestrate a mass synth rebellion.",
                "cutoff_warning": "SAFE TO RUN IN PARALLEL: The quest halts at 'Continue working with Father'. Do not finish Institute quests past 'Powering Up'!"
            },
            {
                "id": "RR301",
                "fid": 0x07CC61,
                "name": "Operation Ticonderoga",
                "tier": "safe",
                "desc": "Investigate Ticonderoga safehouse following an Institute Courser raid.",
                "cutoff_warning": None
            },
            {
                "id": "RR302",
                "fid": 0x02C8CB,
                "name": "Precipice of War",
                "tier": "danger",
                "desc": "Defend Old North Church from a surprise Brotherhood of Steel assault.",
                "cutoff_warning": "CRITICAL CUTOFF: MAKES THE BROTHERHOOD OF STEEL PERMANENT ENEMIES! Defending church initiates total war with BoS."
            },
            {
                "id": "RR303",
                "fid": 0x043275,
                "name": "Rockets' Red Glare",
                "tier": "danger",
                "desc": "Hijack a Brotherhood Vertibird and plant explosive charges on the Prydwen.",
                "cutoff_warning": "DESTROYS THE PRYDWEN and wipes out the Brotherhood of Steel leadership permanently."
            },
            {
                "id": "RR304",
                "fid": 0x142FD3,
                "name": "The Nuclear Option (Railroad)",
                "tier": "endgame",
                "desc": "Lead the synth rebellion and detonate the Institute reactor.",
                "cutoff_warning": "Destroys the Institute permanently."
            }
        ]
    },
    "institute": {
        "id": "inst",
        "name": "The Institute",
        "icon": "🔬",
        "color": "#a8ffbe",
        "summary": "Advanced scientific Directorate operating beneath the CIT ruins, creating synthetic humans and pursuing technological supremacy.",
        "max_safe_quest": "Mankind - Redefined & Synth Retention (Stop before stepping into Mass Fusion teleporter!)",
        "key_rewards": [
            "Institute teleportation relay (Instant fast travel)",
            "X6-88 Courser companion & 'Shield Harmonics' perk",
            "White Institute Power Armor paint scheme",
            "Advanced Institute laser weaponry & synth relay grenades"
        ],
        "quests": [
            {
                "id": "MQ207",
                "fid": 0x0229EC,
                "name": "Institutionalized",
                "tier": "safe",
                "desc": "Enter the Institute via the Signal Interceptor, meet Father, and tour the four Divisions.",
                "cutoff_warning": None
            },
            {
                "id": "Inst301",
                "fid": 0x0E2058,
                "name": "Mankind - Redefined",
                "tier": "safe",
                "desc": "Attend the Directorate director board meeting where Father names you his successor.",
                "cutoff_warning": None
            },
            {
                "id": "Inst302",
                "fid": 0x0A8258,
                "name": "Synth Retention",
                "tier": "safe",
                "desc": "Assist Courser X6-88 in recapturing a rogue synth raider boss at Libertalia.",
                "cutoff_warning": None
            },
            {
                "id": "Inst303",
                "fid": 0x02B4E9,
                "name": "The Battle of Bunker Hill",
                "tier": "caution",
                "desc": "Three-way battle for four escaped synths at Bunker Hill.",
                "cutoff_warning": "SAFE IF HANDLED WISELY: You can inform BoS and Railroad, walk through without shooting anyone, free the synths, and tell Father you were ambushed on the CIT roof!"
            },
            {
                "id": "InstM03",
                "fid": 0x0B2D47,
                "name": "Pinned",
                "tier": "caution",
                "desc": "Recruit scientist Wallace. Minutemen surround the house.",
                "cutoff_warning": "USE SPEECH CHECK: As General of the Minutemen, order them to stand down peacefully so neither faction turns hostile!"
            },
            {
                "id": "Inst305",
                "fid": 0x0A274B,
                "name": "Mass Fusion",
                "tier": "danger",
                "desc": "Secure the Beryllium Agitator from the Mass Fusion executive building.",
                "cutoff_warning": "CRITICAL CUTOFF: STEPPING ONTO THE TRANSMITTER RELAY MAKES THE BROTHERHOOD PERMANENT ENEMIES! (The game gives a warning popup)."
            },
            {
                "id": "Inst306",
                "fid": 0x0AC7B3,
                "name": "End of the Line",
                "tier": "danger",
                "desc": "Father orders the total extermination of the Railroad leadership.",
                "cutoff_warning": "CRITICAL CUTOFF: KILLING DESDEMONA LOCKS OUT THE RAILROAD. Warn Desdemona instead if doing Underground Undercover."
            },
            {
                "id": "Inst307",
                "fid": 0x0BACFF,
                "name": "Airship Down",
                "tier": "endgame",
                "desc": "Transmit a virus to Liberty Prime to fire its laser at the Prydwen.",
                "cutoff_warning": "Destroys the Brotherhood of Steel."
            },
            {
                "id": "Inst308",
                "fid": 0x0BAD00,
                "name": "Nuclear Family",
                "tier": "endgame",
                "desc": "The Institute victory cinematic. Complete control over the Commonwealth.",
                "cutoff_warning": "Final Institute ending."
            }
        ]
    },
    "minutemen": {
        "id": "min",
        "name": "The Minutemen",
        "icon": "🏛️",
        "color": "#ffd24d",
        "summary": "Civilian militia dedicated to mutual defense. The fallback faction that NEVER locks you out of the story and can achieve peace with both BoS and Railroad!",
        "max_safe_quest": "Entire questline is safe! Only attacks the Institute if banished, and only attacks BoS if you provoke them.",
        "key_rewards": [
            "The Castle fortress & Armory",
            "Artillery Smoke Grenades (Orbital-style artillery barrage anywhere in range)",
            "Laser Musket upgrades & Minuteman General Uniform",
            "Preston Garvey companion & 'United We Stand' perk"
        ],
        "quests": [
            {
                "id": "Min01",
                "fid": 0x05DEE4,
                "name": "When Freedom Calls",
                "tier": "safe",
                "desc": "Rescue Preston Garvey and the Concord survivors from the Museum of Freedom.",
                "cutoff_warning": None
            },
            {
                "id": "Min02",
                "fid": 0x03A457,
                "name": "Sanctuary",
                "tier": "safe",
                "desc": "Help Sturges build basic beds, water, food, and defenses at Sanctuary Hills.",
                "cutoff_warning": None
            },
            {
                "id": "Min03",
                "fid": 0x0AA778,
                "name": "The First Step",
                "tier": "safe",
                "desc": "Help Tenpines Bluff by clearing raiders at Corvega Assembly Plant.",
                "cutoff_warning": None
            },
            {
                "id": "Min04",
                "fid": 0x0AA779,
                "name": "Taking Independence",
                "tier": "safe",
                "desc": "Retake The Castle fortress and defeat the Mirelurk Queen.",
                "cutoff_warning": None
            },
            {
                "id": "Min05",
                "fid": 0x0AA77A,
                "name": "Old Guns",
                "tier": "safe",
                "desc": "Unlock the Castle armory with Ronnie Shaw; build and test artillery pieces. Grants Artillery Smoke Grenades!",
                "cutoff_warning": None
            },
            {
                "id": "Min06",
                "fid": 0x0B1752,
                "name": "Inside Job",
                "tier": "safe",
                "desc": "Scan the Institute network using the holotape from Sturges.",
                "cutoff_warning": None
            },
            {
                "id": "Min07",
                "fid": 0x0AA77B,
                "name": "Form Ranks",
                "tier": "caution",
                "desc": "Recruit at least 8 settlements to prepare for conflict if banished from the Institute.",
                "cutoff_warning": "Triggers automatically if you become banished from the Institute."
            },
            {
                "id": "Min08",
                "fid": 0x0AA77C,
                "name": "Defend the Castle",
                "tier": "danger",
                "desc": "Defend The Castle against massive waves of Institute synths.",
                "cutoff_warning": "Permanent war with the Institute."
            },
            {
                "id": "Min09",
                "fid": 0x0AA77D,
                "name": "The Nuclear Option (Minutemen)",
                "tier": "endgame",
                "desc": "Infiltrate the Institute through the cooling drainage pipe and destroy it.",
                "cutoff_warning": "BEST ENDING: If Brotherhood and Railroad are not hostile, BOTH SURVIVE IN TOTAL PEACE alongside Minutemen!"
            },
            {
                "id": "Min10",
                "fid": 0x0AA77E,
                "name": "With Our Powers Combined",
                "tier": "optional_war",
                "desc": "Optional: Fire Castle artillery batteries to shoot down the Prydwen IF the Brotherhood is made hostile.",
                "cutoff_warning": "Optional only if you decide to declare war on the Brotherhood of Steel."
            }
        ]
    }
}

PEACE_ENDING_GUIDE = {
    "title": "The Golden Rule: 3-Faction Peaceful Coexistence Ending",
    "rule": "You can keep The Minutemen, Brotherhood of Steel, AND The Railroad alive and friendly at the same time!",
    "steps": [
        "1. Complete Brotherhood quests up through 'Blind Betrayal'. Do NOT speak to Kells for 'Tactical Thinking'!",
        "2. Complete Railroad quests up through 'Tradecraft' (get Ballistic Weave!) and progress 'Underground Undercover' until it says 'Continue working with Father'.",
        "3. Complete Institute quests up through 'Mankind - Redefined' and 'The Battle of Bunker Hill'.",
        "4. STOP before 'Mass Fusion' (do not board the Vertibird or use the Institute relay).",
        "5. Get banished from the Institute (e.g. tell Father on the CIT roof after Bunker Hill that you disagree with him, or shoot a named scientist).",
        "6. Talk to Preston Garvey to trigger 'Form Ranks' -> 'Defend the Castle' -> 'The Nuclear Option (Minutemen)'.",
        "7. ISSUE THE EVACUATION ALARM during the assault (keeps the Railroad happy).",
        "8. Result: The Institute is gone. The Minutemen, Brotherhood of Steel, and Railroad all celebrate your victory and coexist peacefully indefinitely!"
    ]
}

