"""
Fallout 4 Faction Questlines, Cutoff Points & 'Point of No Return' Database.
Defines quest flow, verified Fallout4.esm FormIDs, quest givers, starting locations,
prerequisites, rewards, safe stopping points, and hostile triggers for all 4 main factions:
Minutemen, Brotherhood of Steel, The Railroad, and The Institute.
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
            "Righteous Authority (Lucky Laser Rifle)",
            "T-60 Power Armor (Knight & Paladin models)",
            "Vertibird Signal Grenades (Fast travel in Survival)",
            "Paladin Danse companion & 'Know Your Enemy' perk"
        ],
        "quests": [
            {
                "id": "BoS000",
                "fid": 0x1826BF,
                "name": "Reveille",
                "giver": "Military Frequency AF95 / Prydwen Arrival",
                "location": "Cambridge Police Station",
                "x": -28908.5,
                "y": 10171.9,
                "prereqs": "Tune in to Military Frequency AF95 near Cambridge, or witness the Prydwen arrive after 'Reunions'.",
                "tier": "safe",
                "desc": "Follow the distress signal on Military Frequency AF95 to Cambridge Police Station.",
                "cutoff_warning": None
            },
            {
                "id": "BoS100",
                "fid": 0x05DDAB,
                "name": "Fire Support",
                "giver": "Paladin Danse",
                "location": "Cambridge Police Station",
                "x": -28908.5,
                "y": 10171.9,
                "prereqs": "Approach Cambridge Police Station courtyard.",
                "tier": "safe",
                "desc": "Assist Paladin Danse, Scribe Haylen, and Knight Rhys in defending Cambridge Police Station against feral ghouls.",
                "cutoff_warning": None
            },
            {
                "id": "BoS101",
                "fid": 0x06F5C1,
                "name": "Call to Arms",
                "giver": "Paladin Danse",
                "location": "Cambridge Police Station -> ArcJet Systems",
                "x": -28908.5,
                "y": 10171.9,
                "prereqs": "Complete 'Fire Support'.",
                "tier": "safe",
                "desc": "Retrieve the Deep Range Transmitter from ArcJet Systems with Danse. Rewards Righteous Authority.",
                "cutoff_warning": None
            },
            {
                "id": "BoS200",
                "fid": 0x02BF20,
                "name": "Semper Invicta",
                "giver": "Paladin Danse",
                "location": "Cambridge Police Station",
                "x": -28908.5,
                "y": 10171.9,
                "prereqs": "Complete 'Call to Arms'.",
                "tier": "safe",
                "desc": "Join the Brotherhood as an Initiate; complete one support mission each for Knight Rhys ('Cleansing the Commonwealth') and Scribe Haylen ('Quartermastery').",
                "cutoff_warning": None
            },
            {
                "id": "BoS201",
                "fid": 0x02BF21,
                "name": "Shadow of Steel",
                "giver": "Paladin Danse / Radio Freedom AF95",
                "location": "Cambridge Police Station -> The Prydwen (Boston Airport)",
                "x": -28908.5,
                "y": 10171.9,
                "prereqs": "Complete 'Reunions' (Main Story) and 'Call to Arms'.",
                "tier": "safe",
                "desc": "Board the Vertibird on the Cambridge Police Station roof with Danse and fly to the command airship Prydwen.",
                "cutoff_warning": None
            },
            {
                "id": "BoS201B",
                "fid": 0x0537FC,
                "name": "Tour of Duty",
                "giver": "Elder Arthur Maxson",
                "location": "The Prydwen (Boston Airport)",
                "x": 48073.9,
                "y": -3332.0,
                "prereqs": "Complete 'Shadow of Steel'.",
                "tier": "safe",
                "desc": "Meet Proctor Ingram, Proctor Teagan, Proctor Quinlan, and Knight-Captain Cade aboard the Prydwen. Unlocks T-60 Power Armor bay and Paladin Danse as a companion.",
                "cutoff_warning": None
            },
            {
                "id": "BoS202",
                "fid": 0x0537FF,
                "name": "Show No Mercy",
                "giver": "Elder Arthur Maxson",
                "location": "The Prydwen -> Fort Strong",
                "x": 48073.9,
                "y": -3332.0,
                "prereqs": "Complete 'Tour of Duty'.",
                "tier": "safe",
                "desc": "Clear Super Mutants and a Behemoth from Fort Strong using a Vertibird minigun. Unlocks Vertibird Signal Grenades.",
                "cutoff_warning": None
            },
            {
                "id": "BoS203",
                "fid": 0x09FF4E,
                "name": "From Within",
                "giver": "Elder Arthur Maxson",
                "location": "The Prydwen -> The Institute",
                "x": 48073.9,
                "y": -3332.0,
                "prereqs": "Complete 'Show No Mercy' and reach the Institute in 'The Molecular Level'.",
                "tier": "safe",
                "desc": "Convince Dr. Madison Li inside the Institute (or recruit Dr. Scara in Diamond City) to work on the Brotherhood's secret project.",
                "cutoff_warning": None
            },
            {
                "id": "BoS204",
                "fid": 0x13C640,
                "name": "Outside the Wire",
                "giver": "Proctor Ingram",
                "location": "Boston Airport / The Institute",
                "x": 48073.9,
                "y": -3332.0,
                "prereqs": "Build the Signal Interceptor with the Brotherhood or bring the network holotape back from the Institute.",
                "tier": "safe",
                "desc": "Insert the Network Scanner holotape into an Institute terminal and deliver the encrypted data to Proctor Ingram.",
                "cutoff_warning": None
            },
            {
                "id": "BoS301",
                "fid": 0x0AE51C,
                "name": "Liberty Reprimed",
                "giver": "Proctor Ingram",
                "location": "Boston Airport",
                "x": 48073.9,
                "y": -3332.0,
                "prereqs": "Complete 'From Within' and 'Outside the Wire'.",
                "tier": "safe",
                "desc": "Rebuild Liberty Prime at Boston Airport by sourcing high-powered magnets and Mark 28 nuclear bombs from the Glowing Sea.",
                "cutoff_warning": None
            },
            {
                "id": "BoS302",
                "fid": 0x0B9F9D,
                "name": "Blind Betrayal",
                "giver": "Elder Arthur Maxson / Proctor Quinlan",
                "location": "The Prydwen -> Listening Post Bravo",
                "x": 38353.5,
                "y": 62590.9,
                "prereqs": "Complete 'Liberty Reprimed'.",
                "tier": "caution",
                "desc": "Track Paladin Danse to Listening Post Bravo after Quinlan's decryption reveals Danse is a synth. Spare or execute him; promoted to Paladin and unlocks Danse's max affinity perk.",
                "cutoff_warning": "SWEET SPOT ALERT: Turn this in to Maxson on the Prydwen flight deck, BUT DO NOT TALK TO CAPTAIN KELLS NEXT!"
            },
            {
                "id": "BoS302B",
                "fid": 0x107A1C,
                "name": "Tactical Thinking",
                "giver": "Lancer-Captain Kells",
                "location": "The Prydwen -> Old North Church",
                "x": 48073.9,
                "y": -3332.0,
                "prereqs": "Complete 'Blind Betrayal'.",
                "tier": "danger",
                "desc": "Elder Maxson and Captain Kells order the total annihilation of the Railroad and reprogramming of P.A.M.",
                "cutoff_warning": "CRITICAL CUTOFF: FINISHING YOUR CONVERSATION WITH CAPTAIN KELLS IMMEDIATELY MAKES THE RAILROAD PERMANENT ENEMIES!"
            },
            {
                "id": "BoS303",
                "fid": 0x0FDC8C,
                "name": "Spoils of War",
                "giver": "Proctor Ingram",
                "location": "Boston Airport -> Mass Fusion Building",
                "x": 18693.8,
                "y": -7164.1,
                "prereqs": "Complete 'Tactical Thinking' (or inform Proctor Ingram during Institute quest 'Mass Fusion').",
                "tier": "danger",
                "desc": "Fly to the Mass Fusion roof and retrieve the Beryllium Agitator for Liberty Prime.",
                "cutoff_warning": "CRITICAL CUTOFF: BOARDING THE VERTIBIRD TO MASS FUSION MAKES THE INSTITUTE PERMANENT ENEMIES!"
            },
            {
                "id": "BoS304",
                "fid": 0x173ED9,
                "name": "Ad Victoriam",
                "giver": "Proctor Ingram",
                "location": "Boston Airport -> C.I.T. Ruins",
                "x": 48073.9,
                "y": -3332.0,
                "prereqs": "Complete 'Spoils of War'.",
                "tier": "endgame",
                "desc": "Power up Liberty Prime and march across Boston to the C.I.T. Ruins to blast open the Institute.",
                "cutoff_warning": "Endgame quest. Full-scale Brotherhood assault on the Institute."
            },
            {
                "id": "MQ302BoS",
                "fid": 0x10C64B,
                "alt_fids": [0x0229EE],
                "name": "The Nuclear Option (Brotherhood)",
                "giver": "Elder Arthur Maxson",
                "location": "C.I.T. Ruins -> The Institute",
                "x": -16793.7,
                "y": -2777.4,
                "prereqs": "Complete 'Ad Victoriam'.",
                "tier": "endgame",
                "desc": "Storm the Institute with the Brotherhood of Steel and detonate a fusion pulse charge on the reactor.",
                "cutoff_warning": "Destroys the Institute permanently. Unlocks 'A New Dawn' (Sentinel rank & Jetpack mod)."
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
            "Deliverer (Unique VATS silenced 10mm pistol)",
            "Ballistic Weave armor modification (from P.A.M. / Tinker Tom!)",
            "Deacon companion & 'Cloak & Dagger' sneak perk",
            "Stealth Boy upgrades & Railway Rifle"
        ],
        "quests": [
            {
                "id": "RR101",
                "fid": 0x0459D2,
                "name": "Road to Freedom",
                "giver": "Diamond City Guards / Boston Common Tour Bot",
                "location": "Boston Common -> Old North Church",
                "x": 12705.6,
                "y": -17196.1,
                "prereqs": "Overhear guards in Diamond City/Goodneighbor talking about the Freedom Trail, or inspect the red brick trail at Boston Common.",
                "tier": "safe",
                "desc": "Follow the red brick Freedom Trail through Boston to the Old North Church crypt and enter passphrase 'RAILROAD'.",
                "cutoff_warning": None
            },
            {
                "id": "RR102",
                "fid": 0x06FA37,
                "name": "Tradecraft",
                "giver": "Desdemona & Deacon",
                "location": "Old North Church -> Lexington (Slocum's Joe HQ)",
                "x": 29036.9,
                "y": 1093.0,
                "prereqs": "Complete 'Road to Freedom'.",
                "tier": "safe",
                "desc": "Infiltrate the former Railroad HQ (The Switchboard) beneath Slocum's Joe Corporate HQ with Deacon. Rewards Deliverer pistol and Deacon companion!",
                "cutoff_warning": None
            },
            {
                "id": "RRM01",
                "fid": 0x05FD90,
                "name": "Boston After Dark",
                "giver": "Doctor Carrington",
                "location": "Railroad HQ (Old North Church)",
                "x": 29036.9,
                "y": 1093.0,
                "prereqs": "Complete 'Tradecraft'.",
                "tier": "safe",
                "desc": "Escort escaped synth H2-22 from Bunker Hill to Old Gullet Sinkhole and Ticonderoga with High Rise. Unlocks P.A.M.'s 'Mercer Safehouse' and 'Jackpot' (Ballistic Weave!).",
                "cutoff_warning": None
            },
            {
                "id": "RRR03",
                "fid": 0x0B926B,
                "name": "Jackpot (DIA Cache - Ballistic Weave)",
                "giver": "P.A.M. & Tinker Tom",
                "location": "Railroad HQ (Old North Church)",
                "x": 29036.9,
                "y": 1093.0,
                "prereqs": "Complete 'Boston After Dark' and 'Mercer Safehouse' for P.A.M.",
                "tier": "safe",
                "desc": "Secure a pre-war DIA cache for P.A.M., then speak with Tinker Tom to permanently unlock Ballistic Weave (+110 DR/ER on regular clothes and hats)!",
                "cutoff_warning": None
            },
            {
                "id": "RR201",
                "fid": 0x0B2D48,
                "name": "Underground Undercover",
                "giver": "Desdemona",
                "location": "Railroad HQ -> The Institute",
                "x": 29036.9,
                "y": 1093.0,
                "prereqs": "Complete 'Tradecraft' and enter the Institute during 'Institutionalized'.",
                "tier": "caution",
                "desc": "Work covertly with Liam Binet ('Patriot') and Z1-14 inside the Institute to arm a mass synth rebellion while maintaining your cover with Father.",
                "cutoff_warning": "SAFE TO RUN IN PARALLEL: Halts at 'Continue working with Father'. Stop before finishing Institute quests past 'Powering Up' if doing the 3-Faction Peace ending!"
            },
            {
                "id": "RR301",
                "fid": 0x07CC61,
                "name": "Operation Ticonderoga",
                "giver": "Desdemona",
                "location": "Railroad HQ -> Ticonderoga Safehouse",
                "x": 5023.0,
                "y": 3699.9,
                "prereqs": "Complete 'Institutionalized' and 'Boston After Dark'.",
                "tier": "safe",
                "desc": "Eliminate the two Institute Coursers raiding Ticonderoga safehouse.",
                "cutoff_warning": None
            },
            {
                "id": "RR302",
                "fid": 0x02C8CB,
                "name": "Precipice of War",
                "giver": "Desdemona",
                "location": "Railroad HQ (Old North Church)",
                "x": 29036.9,
                "y": 1093.0,
                "prereqs": "Warn Desdemona during Institute quest 'End of the Line' while progressing 'Underground Undercover'.",
                "tier": "danger",
                "desc": "Defend Old North Church and Railroad HQ against a sudden Brotherhood of Steel breach.",
                "cutoff_warning": "CRITICAL CUTOFF: MAKES THE BROTHERHOOD OF STEEL PERMANENT ENEMIES! Initiates total war with BoS."
            },
            {
                "id": "RR303",
                "fid": 0x043275,
                "name": "Rockets' Red Glare",
                "giver": "Desdemona & Deacon",
                "location": "Cambridge Police Station -> The Prydwen",
                "x": 48073.9,
                "y": -3332.0,
                "prereqs": "Complete 'Precipice of War'.",
                "tier": "danger",
                "desc": "Hijack a Brotherhood Vertibird with Deacon and Tinker Tom and plant explosive charges aboard the Prydwen.",
                "cutoff_warning": "DESTROYS THE PRYDWEN and wipes out the Brotherhood of Steel leadership permanently."
            },
            {
                "id": "MQ302RR",
                "fid": 0x10C64C,
                "alt_fids": [0x0229EE],
                "name": "The Nuclear Option (Railroad)",
                "giver": "Desdemona & Z1-14",
                "location": "The Institute",
                "x": -16793.7,
                "y": -2777.4,
                "prereqs": "Complete 'Rockets' Red Glare' and 'Underground Undercover'.",
                "tier": "endgame",
                "desc": "Teleport Railroad heavies into the Institute, evacuate the synths, and detonate the reactor.",
                "cutoff_warning": "Destroys the Institute permanently."
            }
        ]
    },
    "institute": {
        "id": "inst",
        "name": "The Institute",
        "icon": "🔬",
        "color": "#a8ffbe",
        "summary": "Advanced scientific Directorate operating beneath the C.I.T. Ruins, creating synthetic humans and pursuing technological supremacy.",
        "max_safe_quest": "Mankind - Redefined & The Battle of Bunker Hill (Stop before stepping into the Mass Fusion teleporter!)",
        "key_rewards": [
            "Institute Teleportation Relay (Instant fast travel anywhere)",
            "X6-88 Courser companion & 'Shield Harmonics' perk",
            "White Institute Power Armor paint scheme",
            "Experiment 18-A (Unique Plasma Rifle) & Synth Relay Grenades"
        ],
        "quests": [
            {
                "id": "MQ207",
                "fid": 0x0229EC,
                "name": "Institutionalized",
                "giver": "Father (Shaun)",
                "location": "The Institute",
                "x": -16793.7,
                "y": -2777.4,
                "prereqs": "Teleport into the Institute during 'The Molecular Level'.",
                "tier": "safe",
                "desc": "Meet Father in the Institute, agree to look around, and introduce yourself to the four Division Heads (Dr. Li, Allie Filmore, Justin Ayo, Clayton Holdren).",
                "cutoff_warning": None
            },
            {
                "id": "Inst301",
                "fid": 0x0E2058,
                "name": "Synth Retention",
                "giver": "Father",
                "location": "The Institute -> Libertalia",
                "x": 69500.0,
                "y": 22500.0,
                "prereqs": "Complete 'Institutionalized'.",
                "tier": "safe",
                "desc": "Meet Courser X6-88 outside Libertalia and reclaim the rogue synth raider boss Gabriel.",
                "cutoff_warning": None
            },
            {
                "id": "Inst302",
                "fid": 0x0A8258,
                "name": "The Battle of Bunker Hill",
                "giver": "Father",
                "location": "The Institute -> Bunker Hill -> C.I.T. Ruins",
                "x": 18232.3,
                "y": 14378.2,
                "prereqs": "Complete 'Synth Retention'.",
                "tier": "caution",
                "desc": "Three-way battle between Institute, Brotherhood, and Railroad over four escaped synths beneath Bunker Hill, followed by meeting Father on the C.I.T. roof.",
                "cutoff_warning": "SAFE IF HANDLED WISELY: You can warn Desdemona & Maxson, walk through without shooting allies, free the synths, and tell Father you were ambushed (or banish yourself here for the Minutemen ending!)."
            },
            {
                "id": "Inst303",
                "fid": 0x02B4E9,
                "name": "Mankind - Redefined",
                "giver": "Father",
                "location": "The Institute",
                "x": -16793.7,
                "y": -2777.4,
                "prereqs": "Complete 'The Battle of Bunker Hill'.",
                "tier": "safe",
                "desc": "Attend the Directorate board meeting where Father announces his illness and names you his successor. Unlocks X6-88 as a companion.",
                "cutoff_warning": None
            },
            {
                "id": "InstMassFusion",
                "fid": 0x15BD39,
                "name": "Mass Fusion",
                "giver": "Allie Filmore",
                "location": "The Institute -> Mass Fusion Building",
                "x": 18693.8,
                "y": -7164.1,
                "prereqs": "Complete 'Mankind - Redefined'.",
                "tier": "danger",
                "desc": "Relay to the Mass Fusion Executive Suite to secure the Beryllium Agitator before the Brotherhood of Steel.",
                "cutoff_warning": "CRITICAL CUTOFF: STEPPING ONTO THE INSTITUTE RELAY TO MASS FUSION MAKES THE BROTHERHOOD OF STEEL PERMANENT ENEMIES! (Or inform Proctor Ingram to side with BoS instead)."
            },
            {
                "id": "MinVsInst",
                "fid": 0x055BE4,
                "name": "Pinned",
                "giver": "Father",
                "location": "The Institute -> Greygarden Homestead",
                "x": -47985.4,
                "y": 18472.8,
                "prereqs": "Complete 'Mass Fusion'.",
                "tier": "caution",
                "desc": "Recruit civilian scientist T.S. Wallace while Minutemen forces surround the house.",
                "cutoff_warning": "USE SPEECH CHECK: Order the Minutemen to stand down peacefully so you don't turn them or the Institute hostile."
            },
            {
                "id": "Inst305",
                "fid": 0x0A274B,
                "name": "Powering Up",
                "giver": "Father",
                "location": "The Institute -> Diamond City Radio",
                "x": -16793.7,
                "y": -2777.4,
                "prereqs": "Complete 'Pinned'.",
                "tier": "caution",
                "desc": "Record a radio broadcast for the Commonwealth, reconfigure the Diamond City transmitter, and start the Institute reactor.",
                "cutoff_warning": "WARNING: Completing 'Powering Up' advances 'Underground Undercover' to its final phase — do not finish if you plan a peaceful Minutemen ending."
            },
            {
                "id": "Inst306",
                "fid": 0x0AC7B3,
                "name": "End of the Line",
                "giver": "Father",
                "location": "The Institute -> Old North Church",
                "x": 29036.9,
                "y": 1093.0,
                "prereqs": "Complete 'Powering Up'.",
                "tier": "danger",
                "desc": "Father orders you to eliminate Desdemona and the Railroad leadership.",
                "cutoff_warning": "CRITICAL CUTOFF: KILLING DESDEMONA DESTROYS THE RAILROAD. Warn Desdemona instead if completing the Railroad ending ('Precipice of War')."
            },
            {
                "id": "Inst307",
                "fid": 0x0BACFF,
                "name": "Airship Down",
                "giver": "Father & Dr. Madison Li",
                "location": "The Institute -> Boston Airport",
                "x": 48073.9,
                "y": -3332.0,
                "prereqs": "Complete 'End of the Line'.",
                "tier": "endgame",
                "desc": "Destroy Boston Airport's generators and hack Liberty Prime to shoot down the Prydwen.",
                "cutoff_warning": "Destroys the Brotherhood of Steel permanently."
            },
            {
                "id": "Inst308",
                "fid": 0x0BAD00,
                "name": "Nuclear Family",
                "giver": "Father",
                "location": "The Institute",
                "x": -16793.7,
                "y": -2777.4,
                "prereqs": "Complete 'Airship Down'.",
                "tier": "endgame",
                "desc": "Speak with Father one last time and become Director of the Institute.",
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
            "The Castle Fortress, Radio Freedom & Armory",
            "Artillery Smoke Grenades (Heavy artillery barrage)",
            "Flare Gun & Minuteman General's Uniform",
            "Preston Garvey companion & 'United We Stand' perk"
        ],
        "quests": [
            {
                "id": "Min00",
                "fid": 0x1A001C,
                "name": "When Freedom Calls",
                "giver": "Preston Garvey",
                "location": "Museum of Freedom (Concord)",
                "x": -57011.8,
                "y": 70392.1,
                "prereqs": "Complete 'Out of Time' (or enter Concord).",
                "tier": "safe",
                "desc": "Rescue Preston Garvey and the Quincy survivors from raiders and a Deathclaw in Concord. Grants T-45 Power Armor & Minigun.",
                "cutoff_warning": None
            },
            {
                "id": "MinRecruit00",
                "fid": 0x11B36E,
                "name": "The First Step",
                "giver": "Preston Garvey",
                "location": "Sanctuary Hills -> Tenpines Bluff / Oberland Station",
                "x": -80768.2,
                "y": 88174.8,
                "prereqs": "Complete 'When Freedom Calls' and speak to Preston in Sanctuary.",
                "tier": "safe",
                "desc": "Help a nearby settlement clear raiders (typically Corvega Assembly Plant) and become General of the Minutemen. Unlocks Preston Garvey as a companion & Flare Gun.",
                "cutoff_warning": None
            },
            {
                "id": "Min01",
                "fid": 0x05DEE4,
                "name": "Sanctuary",
                "giver": "Sturges",
                "location": "Sanctuary Hills",
                "x": -80768.2,
                "y": 88174.8,
                "prereqs": "Escort Preston's group to Sanctuary in 'When Freedom Calls'.",
                "tier": "safe",
                "desc": "Help Sturges build beds, clean water, food crops, and defenses for the Sanctuary settlers.",
                "cutoff_warning": None
            },
            {
                "id": "Min02",
                "fid": 0x03A457,
                "name": "Taking Independence",
                "giver": "Preston Garvey",
                "location": "Sanctuary Hills -> The Castle",
                "x": 48321.9,
                "y": -46600.1,
                "prereqs": "Complete 'The First Step' and hold at least 4 Minutemen settlements.",
                "tier": "safe",
                "desc": "Retake Fort Independence (The Castle), defeat the Mirelurk Queen, and power up the Radio Freedom transmitter.",
                "cutoff_warning": None
            },
            {
                "id": "Min03",
                "fid": 0x0AA778,
                "name": "Old Guns",
                "giver": "Ronnie Shaw",
                "location": "The Castle",
                "x": 48321.9,
                "y": -46600.1,
                "prereqs": "Complete 'Taking Independence' (wait ~2 in-game days for Ronnie Shaw to arrive at The Castle).",
                "tier": "safe",
                "desc": "Clear the Castle tunnels with Ronnie Shaw, defeat the Sentry Bot 'Sarge', unlock the Armory (The Last Minute Gauss Rifle!), and test artillery.",
                "cutoff_warning": None
            },
            {
                "id": "Min207",
                "fid": 0x136329,
                "name": "Inside Job",
                "giver": "Sturges",
                "location": "Sanctuary Hills -> The Institute",
                "x": -80768.2,
                "y": 88174.8,
                "prereqs": "Build the Signal Interceptor with the Minutemen or speak to Sturges after entering the Institute.",
                "tier": "safe",
                "desc": "Insert the Network Scanner holotape into an Institute terminal and bring it back to Sturges.",
                "cutoff_warning": None
            },
            {
                "id": "Min301",
                "fid": 0x0DDFDB,
                "name": "Form Ranks",
                "giver": "Preston Garvey",
                "location": "Sanctuary Hills / The Castle",
                "x": 48321.9,
                "y": -46600.1,
                "prereqs": "Become Banished from the Institute ('Banished from the Institute' 0x16D036) when holding fewer than 8 settlements.",
                "tier": "caution",
                "desc": "Recruit at least 8 allied settlements into the Minutemen so you have the manpower to defend against the Institute.",
                "cutoff_warning": "Triggers automatically once you are banished from the Institute."
            },
            {
                "id": "MinDefendCastle",
                "fid": 0x0BDB04,
                "name": "Defend the Castle",
                "giver": "Preston Garvey / Ronnie Shaw / Radio Freedom",
                "location": "The Castle",
                "x": 48321.9,
                "y": -46600.1,
                "prereqs": "Become Banished from the Institute and have 8+ Minutemen settlements.",
                "tier": "danger",
                "desc": "Defend The Castle against waves of Institute Synths and Coursers.",
                "cutoff_warning": "Starts the final Minutemen endgame sequence. Ensure you have finished all desired BoS/Railroad quests before getting banished from the Institute!"
            },
            {
                "id": "MQ302Min",
                "fid": 0x10C64A,
                "alt_fids": [0x0229EE],
                "name": "The Nuclear Option (Minutemen)",
                "giver": "Preston Garvey & Sturges",
                "location": "The Castle -> The Institute",
                "x": -16793.7,
                "y": -2777.4,
                "prereqs": "Complete 'Defend the Castle' and 'Inside Job'.",
                "tier": "endgame",
                "desc": "Infiltrate the Institute through the underwater cooling pipe, issue the evacuation order, and detonate the reactor.",
                "cutoff_warning": "BEST ENDING: Issue the Evacuation Order on Father's terminal! If BoS and Railroad are not hostile, ALL 3 FACTIONS SURVIVE IN TOTAL PEACE!"
            },
            {
                "id": "MinDestBoS",
                "fid": 0x0DFB3C,
                "name": "With Our Powers Combined",
                "giver": "Preston Garvey & Ronnie Shaw",
                "location": "The Castle",
                "x": 48321.9,
                "y": -46600.1,
                "prereqs": "Complete 'The Nuclear Option' AND become permanent enemies with the Brotherhood of Steel.",
                "tier": "optional_war",
                "desc": "Optional: Use artillery at 5 settlements to shoot down the Prydwen and defend The Castle against BoS Vertibirds.",
                "cutoff_warning": "OPTIONAL: Only starts if you intentionally make the Brotherhood of Steel hostile."
            }
        ]
    }
}

PEACE_ENDING_GUIDE = {
    "title": "The Golden Rule: 3-Faction Peaceful Coexistence Ending",
    "rule": "You can keep The Minutemen, Brotherhood of Steel, AND The Railroad alive and friendly at the same time!",
    "steps": [
        "1. Complete Brotherhood quests up through 'Blind Betrayal'. Turn it in to Maxson, then DO NOT speak to Captain Kells for 'Tactical Thinking'!",
        "2. Complete Railroad quests up through 'Tradecraft', 'Boston After Dark', and PAM's 'Jackpot' (unlock Ballistic Weave!). Progress 'Underground Undercover' until it says 'Continue working with Father'.",
        "3. Complete Institute quests up through 'The Battle of Bunker Hill' and 'Mankind - Redefined'.",
        "4. STOP before 'Mass Fusion': Do NOT step onto the Institute relay to Mass Fusion or board the BoS Vertibird!",
        "5. Get Banished from the Institute:Either tell Father on the C.I.T. roof after Bunker Hill that you set the synths free and are done with him, or eliminate a named Institute scientist.",
        "6. Speak to Preston Garvey to trigger 'Form Ranks' / 'Defend the Castle' with the Minutemen.",
        "7. During 'The Nuclear Option (Minutemen)', activate the Evacuation Order (BD-2) on Father's terminal so Desdemona and the Railroad stay friendly!",
        "8. Enjoy the Commonwealth with Minutemen, Brotherhood of Steel, and Railroad all alive and friendly!"
    ]
}

NUKA_WORLD_FACTION_QUESTS = {
    "operators": {
        "id": "operators",
        "name": "The Operators",
        "icon": "💼",
        "color": "#7de2d1",
        "summary": "Calculated, caps-obsessed mercenaries led by Mags & William Black and Lizzie Wyath at The Parlor. Reward stealth, sniper, and silenced-weapon builds.",
        "max_safe_quest": "The Grand Tour (Assign 2+ Parks to Operators) -> Keep equal or ahead in Home Sweet Home to survive Power Play!",
        "key_rewards": [
            "Ace Operator Perk (+25% Silenced Damage & +10% Stealth)",
            "Smooth Operator Chem (+3 CHA, +10% Prices, +25% Speech)",
            "Persuasion Grenades & Operators Heavy Armor",
            "Surviving Boss Reward: Unique Relentless Handmade Rifle"
        ],
        "quests": [
            {
                "id": "DLC04MQ01",
                "esm": "DLCNukaWorld.esm",
                "fid": 0x000801,
                "name": "Taken For A Ride",
                "giver": "Porter Gage",
                "location": "Nuka-Station -> Cola-Cars Arena (Nuka-World)",
                "x": None,
                "y": None,
                "prereqs": "Complete 'All Aboard' at the Nuka-World Transit Center.",
                "tier": "safe",
                "desc": "Survive the Raider Gauntlet and use the Thirst Zapper to short out Overboss Colter's Electrified Power Armor.",
                "cutoff_warning": None
            },
            {
                "id": "DLC04MQ02_Op",
                "esm": "DLCNukaWorld.esm",
                "fid": 0x000802,
                "name": "An Ambitious Plan (Meet Mags & Lizzie)",
                "giver": "Mags Black & Lizzie Wyath",
                "location": "The Parlor (Nuka-Town USA)",
                "x": None,
                "y": None,
                "prereqs": "Complete 'Taken For A Ride' and speak to Porter Gage at Fizztop Grille.",
                "tier": "safe",
                "desc": "Introduce yourself to Mags & William Black in The Parlor and talk to Lizzie Wyath to unlock Smooth Operator & Persuasion Grenade recipes.",
                "cutoff_warning": "SIDE TIP: While in Nuka-Town Market, buy 'Splattercannon' (Aaron Corbett) and 'Throatslicer' (Katelyn Alden) BEFORE ever starting Open Season!"
            },
            {
                "id": "DLC04MQ03_Op",
                "esm": "DLCNukaWorld.esm",
                "fid": 0x000803,
                "name": "The Grand Tour (Operators Park Split)",
                "giver": "Porter Gage",
                "location": "Nuka-World (Galactic Zone / Dry Rock Gulch / Bottling Plant)",
                "x": None,
                "y": None,
                "prereqs": "Complete 'An Ambitious Plan'.",
                "tier": "safe",
                "desc": "Clear all 5 Theme Park zones and hoist a gang flag at each. Assign Operators 2-3 parks (e.g., Galactic Zone + World of Refreshment) if you want the Ace Operator perk.",
                "cutoff_warning": "SAFE WITH PRESTON: Clearing and assigning the 5 Nuka-World parks does NOT anger Preston Garvey or any Commonwealth faction."
            },
            {
                "id": "DLC04MQ04_Op",
                "esm": "DLCNukaWorld.esm",
                "fid": 0x000804,
                "name": "Home Sweet Home (Operators Outposts)",
                "giver": "Shank",
                "location": "Nuka-Town USA -> Commonwealth Settlements",
                "x": None,
                "y": None,
                "prereqs": "Complete 'The Grand Tour'.",
                "tier": "danger",
                "desc": "Take over 3 Commonwealth Outposts + 1 Vassal with Shank. Give Operators at least enough Parks + Outposts to stay out of last place. Build up to 8 Outposts later for Wasteland Warlord Rank 3 (Tribute Chests).",
                "cutoff_warning": "PRESTON GARVEY LOCKOUT: Planting your 1st Raider Outpost flag in the Commonwealth PERMANENTLY locks out Preston Garvey as a companion if you already rescued/joined the Minutemen (even if you do Open Season later)."
            },
            {
                "id": "DLC04MQ05_Op",
                "esm": "DLCNukaWorld.esm",
                "fid": 0x000805,
                "name": "Power Play (Operators Loyal -> Ace Operator)",
                "giver": "Porter Gage & Mags Black",
                "location": "Nuka-World Power Plant",
                "x": None,
                "y": None,
                "prereqs": "Complete 'Home Sweet Home' with Operators tied for 1st or 2nd most territories (Parks + Outposts).",
                "tier": "endgame",
                "desc": "Side with the two highest-territory gangs at the Nuka-World Power Plant, defeat the betraying gang, and restore power to Nuka-World.",
                "cutoff_warning": "PERMANENT LOCKOUT CHECK: Only 2 gangs survive! If Operators had the FEWEST territories (5 Parks + 3 Outposts = 8), Mags rebels here and 'Ace Operator' (+25% silenced damage) is LOST FOREVER."
            }
        ]
    },
    "pack": {
        "id": "pack",
        "name": "The Pack",
        "icon": "🐺",
        "color": "#ff9e64",
        "summary": "Primal, colorful beast-tamers led by Mason in the Bradberton Amphitheater. Grants the single strongest all-round Nuka-World combat perk.",
        "max_safe_quest": "Pick ONLY Aggressive dialogue on 1st chat with Mason (Problem Solver!) -> Assign 2+ Parks -> Keep out of last place!",
        "key_rewards": [
            "Pack Alpha Perk (+25% Damage Resistance & +25% Melee/Unarmed Damage)",
            "Problem Solver (MISSABLE Free Furious Handmade Rifle!)",
            "Predator Grenades (Summons Friendly Beasts)",
            "Pack Heavy Armor & Animal Helmets"
        ],
        "quests": [
            {
                "id": "DLC04MQ01",
                "esm": "DLCNukaWorld.esm",
                "fid": 0x000801,
                "name": "Taken For A Ride",
                "giver": "Porter Gage",
                "location": "Nuka-Station -> Cola-Cars Arena",
                "x": None,
                "y": None,
                "prereqs": "Ride the Nuka-Express in 'All Aboard'.",
                "tier": "safe",
                "desc": "Clear the Gauntlet and defeat Overboss Colter.",
                "cutoff_warning": None
            },
            {
                "id": "DLC04MQ02_Pack",
                "esm": "DLCNukaWorld.esm",
                "fid": 0x000802,
                "name": "An Ambitious Plan — Assert Dominance (Problem Solver!)",
                "giver": "Mason",
                "location": "Bradberton Amphitheater (Nuka-Town USA)",
                "x": None,
                "y": None,
                "prereqs": "Speak to Porter Gage at Fizztop Grille, then visit Mason for the first time.",
                "tier": "caution",
                "desc": "Introduce yourself to Mason backstage at the Bradberton Amphitheater and unlock Predator Grenade schematics.",
                "cutoff_warning": "ONE-TIME MISSABLE WEAPON: On your VERY FIRST conversation with Mason, pick ONLY the Aggressive / Right-side dialogue options on every line (plus the final Speech check) to win 'Problem Solver' (Unique Furious Handmade Rifle) FREE. Picking any non-aggressive option permanently misses it!"
            },
            {
                "id": "DLC04MQ03_Pack",
                "esm": "DLCNukaWorld.esm",
                "fid": 0x000803,
                "name": "The Grand Tour (Pack Park Split)",
                "giver": "Porter Gage",
                "location": "Safari Adventure / Kiddie Kingdom",
                "x": None,
                "y": None,
                "prereqs": "Complete 'An Ambitious Plan'.",
                "tier": "safe",
                "desc": "Clear the 5 Theme Parks and assign The Pack 2-3 parks (e.g., Safari Adventure & Kiddie Kingdom) to build their territory lead early.",
                "cutoff_warning": "SAFE WITH PRESTON: Assigning parks in Nuka-World does NOT count as Commonwealth raiding and will not upset Preston Garvey."
            },
            {
                "id": "DLC04MQ04_Pack",
                "esm": "DLCNukaWorld.esm",
                "fid": 0x000804,
                "name": "Home Sweet Home (Pack Outposts)",
                "giver": "Shank",
                "location": "Nuka-Town USA -> Commonwealth Settlements",
                "x": None,
                "y": None,
                "prereqs": "Complete 'The Grand Tour'.",
                "tier": "danger",
                "desc": "Claim 3 Commonwealth Raider Outposts + 1 Vassal settlement. Pack Outposts can build Booze Stills and Pick-Me-Up chem stations (which keep generating chems even if you betray raiders later!).",
                "cutoff_warning": "PRESTON GARVEY LOCKOUT: Taking even 1 Commonwealth Outpost permanently disables Preston Garvey as a companion if you already joined the Minutemen."
            },
            {
                "id": "DLC04MQ05_Pack",
                "esm": "DLCNukaWorld.esm",
                "fid": 0x000805,
                "name": "Power Play (Pack Loyal -> Pack Alpha)",
                "giver": "Porter Gage & Mason",
                "location": "Nuka-World Power Plant",
                "x": None,
                "y": None,
                "prereqs": "Finish 'Home Sweet Home' with The Pack having more territories than the betrayed gang.",
                "tier": "endgame",
                "desc": "Clear the rebel gang at the Power Plant and switch Nuka-World's grid back on.",
                "cutoff_warning": "PERMANENT LOCKOUT CHECK: If The Pack has the fewest total territories (or loses a last-place tiebreaker), Mason betrays you and 'Pack Alpha' (+25% DR & +25% melee damage) is LOST FOREVER."
            }
        ]
    },
    "disciples": {
        "id": "disciples",
        "name": "The Disciples",
        "icon": "🩸",
        "color": "#ff5c7c",
        "summary": "Sadistic knife-wielding raiders led by Nisha, Savoy & Dixie atop Fizztop Mountain. Best sacrificed in Power Play unless playing pure VATS Melee.",
        "max_safe_quest": "Buy 'Throatslicer' in Market + collect Dixie's/Savoy's items -> Recommended Gang to Betray (0 Territories) unless VATS Melee!",
        "key_rewards": [
            "Chosen Disciple Perk (Melee Kills Restore 25% AP)",
            "Surviving Boss Reward: Instigating Disciples Cutlass",
            "Frenzy Grenades & Disciples Spiked Armor",
            "Throatslicer (Buy from Katelyn Alden before Open Season!)"
        ],
        "quests": [
            {
                "id": "DLC04MQ01",
                "esm": "DLCNukaWorld.esm",
                "fid": 0x000801,
                "name": "Taken For A Ride",
                "giver": "Porter Gage",
                "location": "Nuka-Station -> Cola-Cars Arena",
                "x": None,
                "y": None,
                "prereqs": "Arrive in Nuka-World via Nuka-Express.",
                "tier": "safe",
                "desc": "Defeat Overboss Colter and take over Fizztop Grille above Disciples territory.",
                "cutoff_warning": None
            },
            {
                "id": "DLC04MQ02_Disc",
                "esm": "DLCNukaWorld.esm",
                "fid": 0x000802,
                "name": "An Ambitious Plan (Meet Nisha)",
                "giver": "Nisha, Savoy & Dixie",
                "location": "Fizztop Mountain (Nuka-Town USA)",
                "x": None,
                "y": None,
                "prereqs": "Speak to Porter Gage at Fizztop Grille.",
                "tier": "safe",
                "desc": "Meet Nisha atop Fizztop Mountain and speak to Dixie/Savoy for Frenzy Grenade recipes.",
                "cutoff_warning": "RECOMMENDED BETRAYAL PLANNING: Decide your build NOW! Rifles/Stealth/Heavy players -> plan to keep Operators + Pack (sacrifice Disciples). Pure VATS Blitz/Melee -> keep Pack + Disciples (sacrifice Operators)."
            },
            {
                "id": "DLC04MQ03_Disc",
                "esm": "DLCNukaWorld.esm",
                "fid": 0x000803,
                "name": "The Grand Tour (Territory Cutoff Decision)",
                "giver": "Porter Gage",
                "location": "Nuka-World Theme Parks",
                "x": None,
                "y": None,
                "prereqs": "Complete 'An Ambitious Plan'.",
                "tier": "caution",
                "desc": "Assign all 5 Parks across the gangs. To guarantee NO tie for last place, give your two chosen gangs 2-3 parks each and give the gang you intend to sacrifice ZERO (0) parks!",
                "cutoff_warning": "TIEBREAKER TRAP: Out of 8 territories before Power Play (5 Parks + 3 Outposts), a tie for fewest territories (e.g. 4-2-2) causes the game to RANDOMLY pick which tied gang betrays you! Give your sacrificed gang 0 territories."
            },
            {
                "id": "DLC04MQ04_Disc",
                "esm": "DLCNukaWorld.esm",
                "fid": 0x000804,
                "name": "Home Sweet Home (Disciples Outposts)",
                "giver": "Shank",
                "location": "Nuka-Town USA -> Commonwealth Settlements",
                "x": None,
                "y": None,
                "prereqs": "Complete 'The Grand Tour'.",
                "tier": "danger",
                "desc": "Assign 3 Commonwealth Outposts via Shank. Skip giving any Outposts to The Disciples if sacrificing them for Ace Operator + Pack Alpha.",
                "cutoff_warning": "PRESTON GARVEY LOCKOUT: Establishing ANY Raider Outpost in the Commonwealth permanently loses Preston Garvey as a companion if you already joined the Minutemen."
            },
            {
                "id": "DLC04MQ05_Disc",
                "esm": "DLCNukaWorld.esm",
                "fid": 0x000805,
                "name": "Power Play (Disciples Betrayal / Survival)",
                "giver": "Nisha / Porter Gage",
                "location": "Nuka-World Power Plant",
                "x": None,
                "y": None,
                "prereqs": "Complete 'Home Sweet Home'.",
                "tier": "endgame",
                "desc": "Whichever gang ended with the fewest total territories (Disciples if left at 0) becomes hostile at the Power Plant. Defeat their boss on the roof and turn on the power.",
                "cutoff_warning": "POINT OF NO RETURN: The betrayed gang is wiped out permanently and their Power Play perk is locked forever. Loot the defeated boss's body/inventory before leaving!"
            }
        ]
    },
    "traders": {
        "id": "traders",
        "name": "Traders, Gage & Open Season",
        "icon": "⚖️",
        "color": "#ffd166",
        "summary": "The enslaved Nuka-Town Traders, Porter Gage's companion arc, and the Minutemen/Preston redemption path ('Open Season').",
        "max_safe_quest": "Max Gage Affinity ('Lessons in Blood') + buy Market Uniques (+ optional Power Play + 8 Outposts) BEFORE firing Open Season!",
        "key_rewards": [
            "Lessons in Blood (Gage Perk: +5% Kill XP & +10 DR) — Grab BEFORE Open Season!",
            "Aeternus (Infinite-Ammo Gatling Laser from Amoral Combat #6)",
            "Preserves Preston Garvey (IF stopped before Home Sweet Home OR done pre-Concord!)",
            "Frees Traders & Unlocks Nuka-World Red Rocket Workshop"
        ],
        "quests": [
            {
                "id": "DLC04MQ00",
                "esm": "DLCNukaWorld.esm",
                "fid": 0x000800,
                "name": "All Aboard",
                "giver": "Nuka-Cola Family Radio / Harvey",
                "location": "Nuka-World Transit Center (Commonwealth West)",
                "x": -111604.3,
                "y": 20804.9,
                "prereqs": "Recommended Level 30+ (or walk directly to Transit Center).",
                "tier": "safe",
                "desc": "Defeat the Gunners, speak to Harvey, power the terminal, and board the Nuka-Express monorail to Nuka-World.",
                "cutoff_warning": None
            },
            {
                "id": "DLC04COMGage",
                "esm": "DLCNukaWorld.esm",
                "fid": 0x027715,
                "name": "Porter Gage Max Affinity ('Lessons in Blood')",
                "giver": "Porter Gage",
                "location": "Fizztop Grille / Traveling in Nuka-World",
                "x": None,
                "y": None,
                "prereqs": "Complete 'An Ambitious Plan' to recruit Porter Gage as a companion.",
                "tier": "caution",
                "desc": "Take Gage along while clearing the 5 Theme Parks (he likes lockpicking, weapon modding, and tough choices) until hitting 1000 affinity for 'Lessons in Blood' (+5% XP per kill, +10 DR).",
                "cutoff_warning": "HARD LOCKOUT ON OPEN SEASON: Starting 'Open Season' turns Porter Gage permanently hostile and unrecruitable! ALWAYS earn 'Lessons in Blood' before betraying the Raiders."
            },
            {
                "id": "DLC04SettlementFF01",
                "esm": "DLCNukaWorld.esm",
                "fid": 0x039262,
                "name": "Amoral Combat (Earn 'Aeternus')",
                "giver": "Fritsch",
                "location": "Nuka-Cade -> Cola-Cars Arena",
                "x": None,
                "y": None,
                "prereqs": "Complete 'The Grand Tour'. Revisit Nuka-Town repeatedly until Fritsch alerts you of a new challenger.",
                "tier": "caution",
                "desc": "Win 6 Arena gauntlet duels in Cola-Cars Arena. Duel #6 pits you against the Rogue Brotherhood Knight, who drops 'Aeternus' (Never-Ending Gatling Laser).",
                "cutoff_warning": "TIP: Completing the 6 duels while the gangs and Fritsch are peaceful guarantees smooth triggers without faction interference."
            },
            {
                "id": "DLC04PrestonWipeOutRaiders",
                "esm": "DLCNukaWorld.esm",
                "fid": 0x0337CC,
                "name": "Preston Garvey Ultimatum (Concord vs Outposts)",
                "giver": "Preston Garvey",
                "location": "Sanctuary Hills / The Castle / Commonwealth",
                "x": None,
                "y": None,
                "prereqs": "Planting a Raider Outpost flag in the Commonwealth while already aligned with Preston Garvey.",
                "tier": "danger",
                "desc": "Decide how to handle Commonwealth raiding versus Preston's loyalty.",
                "cutoff_warning": "TWO RULES FOR PRESTON: (1) If you ALREADY rescued Preston & joined the Minutemen, planting your 1st Raider flag in 'Home Sweet Home' PERMANENTLY locks out Preston as a companion forever — stop after 'The Grand Tour' if you want to keep him! (2) If you have NOT become General in Concord yet, finish Power Play + 8 Outposts FIRST, then complete 'Open Season' before rescuing/joining Preston: he forgives everything!"
            },
            {
                "id": "DLC04RaiderKickout",
                "esm": "DLCNukaWorld.esm",
                "fid": 0x027704,
                "name": "Open Season (Free the Nuka-World Traders)",
                "giver": "Mackenzie Bridgeman (or Preston Garvey)",
                "location": "Nuka-Town Market (Nuka-World)",
                "x": None,
                "y": None,
                "prereqs": "Speak to Dr. Mackenzie Bridgeman in the Market (or Preston Garvey), OR shoot any named Raider Boss.",
                "tier": "danger",
                "desc": "Eliminate all three Raider gang leaders (Mags/William Black, Mason, Nisha) and Porter Gage, freeing the Nuka-Town traders and unlocking the Nuka-World Power Plant roof switch directly.",
                "cutoff_warning": "POINT OF NO RETURN: Immediately fails any unfinished 'The Grand Tour', 'Home Sweet Home', or 'Power Play' quests and locks out un-earned Gang Perks & Gage's perk. OPTIMAL ORDER: Earn Gage Perk + 2 Gang Perks (via Power Play) + build Tribute Chests/Pick-Me-Up stations at 8 Outposts FIRST, buy Splattercannon & Throatslicer, THEN trigger Open Season — you keep all perks & chests and reclaim every settlement!"
            }
        ]
    }
}

NUKA_WORLD_LOCKOUT_GUIDE = {
    "title": "Nuka-World Golden Lockout Plan: Max Perks, Uniques & Reclaim Everything",
    "rule": "Out of 8 Territories (5 Parks + 3 Outposts), the 1 Gang with the FEWEST always betrays you in 'Power Play'. Decide Preston Garvey's fate BEFORE 'Home Sweet Home'!",
    "steps": [
        "1. 'All Aboard' & 'Taken For A Ride': Ride the Nuka-Express, defeat Colter with the Thirst Zapper, and become Overboss (100% safe with all Commonwealth factions).",
        "2. 'An Ambitious Plan' — MISSABLE 'Problem Solver': On your VERY FIRST chat with Mason (The Pack), choose ONLY Aggressive / Right-hand dialogue options (and pass the final Speech check) to receive 'The Problem Solver' (Furious Handmade Rifle) FREE! Also talk to Lizzie (Smooth Operator) and Dixie, and buy 'Splattercannon' + 'Throatslicer' in the Market.",
        "3. 'The Grand Tour' (5 Parks) — SAFE WITH PRESTON: Clear all 5 parks! Two side-quest lockouts inside parks: collect Rachel's Holotape in Bradberton BEFORE fighting Oswald in Kiddie Kingdom (for 'Oswald's Top Hat' peacefully), and put ONLY 3 Fusion Cores (NOT 4!) in the UFO power box during 'Trip to the Stars'. Clearing the 5 parks does NOT upset Preston Garvey.",
        "4. Pick Which 1 Gang to Betray (NEVER Tie!): For Rifle/Stealth/General builds, give Operators + Pack all 5 parks & 3 outposts (e.g. 4-4-0) and give Disciples 0 -> unlocks 'Ace Operator' + 'Pack Alpha'. Pure VATS Melee players should keep Pack + Disciples (4-4-0) and give Operators 0 instead.",
        "5. Max Porter Gage BEFORE Betraying Raiders: Travel with Gage through the parks to hit 1000 affinity and claim 'Lessons in Blood' (+5% Kill XP, +10 DR). Gage becomes permanently hostile the second 'Open Season' starts!",
        "6. THE PRESTON GARVEY DECISION ('Home Sweet Home' Cutoff): If you ALREADY rescued Preston & became Minutemen General and want to keep him as a companion, STOP after Step 5 and skip straight to Step 8 ('Open Season') — planting even 1 Commonwealth Raider flag locks out Preston as a companion forever! If you haven't rescued Preston from Concord yet (or don't mind losing him as a companion), proceed to 'Home Sweet Home'.",
        "7. 'Home Sweet Home' + 'Power Play' + 8 Outposts: Claim 3 Commonwealth Outposts + 1 Vassal, defeat the betraying gang at the Power Plant, throw the roof switch for Nuka-World Power & 'Nuka-World Red Rocket', and claim BOTH surviving Gang Perks permanently. Expand to 8 Outposts to unlock Wasteland Warlord Rank 3 ('Tribute Chests' + 'Pick-Me-Up' chem stations — built chests & stations KEEP working forever!). Also run 6 'Amoral Combat' fights for 'Aeternus'.",
        "8. Optional Full Redemption ('Open Season' LAST): Once you own Gage's perk, 2 Gang perks, 'Problem Solver', 'Aeternus', and Tribute Chests/Pick-Me-Up stations, talk to Mackenzie Bridgeman (or shoot a Raider Boss) for 'Open Season'. You wipe out the Raiders, free the Market traders, reclaim every Commonwealth settlement for the Minutemen, KEEP all unlocked perks & chests — and if you haven't joined Concord's Minutemen yet, Preston forgives you 100%!"
    ]
}

FAR_HARBOR_FACTION_QUESTS = {
    "far_harbor": {
        "id": "far_harbor",
        "name": "Far Harbor Town (Harbormen)",
        "icon": "⚓",
        "color": "#7ce0ff",
        "summary": "The resilient dockside townsfolk led by Captain Avery, Allen Lee, Old Longfellow, and The Mariner. Holding out behind Fog Condensers.",
        "max_safe_quest": "Finish ALL Town quests (The Changing Tide, Hull Breach 1-3 — spare Machete Mike!) -> Keep Allen Lee away from Acadia!",
        "key_rewards": [
            "Far Harbor Survivalist (+5 DR) OR Peace Coexistence",
            "Hunter's Wisdom (Old Longfellow Perk: -25% Animal/Sea Damage)",
            "Defender's Harpoon Gun, Admiral's Friend & Captain's Hat",
            "4 Island Settlements (Longfellow's, Dalton Farm, Echo Lake, Visitor's Center)"
        ],
        "quests": [
            {
                "id": "DLC03MQ01",
                "esm": "DLCCoast.esm",
                "fid": 0x001B3F,
                "name": "Far From Home",
                "giver": "Ellie Perkins / Kenji & Rei Nakano",
                "location": "Nakano Residence (NE Commonwealth Coast)",
                "x": 93942.1,
                "y": 102910.2,
                "prereqs": "Complete 'Getting a Clue' or walk directly to the Nakano Residence in far NE Commonwealth.",
                "tier": "safe",
                "desc": "Search the Nakano boathouse safe, take their boat north through the fog, and land at Far Harbor.",
                "cutoff_warning": None
            },
            {
                "id": "DLC03MQ02",
                "esm": "DLCCoast.esm",
                "fid": 0x001B40,
                "name": "Walk in the Park",
                "giver": "Captain Avery & Old Longfellow",
                "location": "Far Harbor Docks -> Acadia",
                "x": None,
                "y": None,
                "prereqs": "Arrive at Far Harbor docks.",
                "tier": "safe",
                "desc": "Help Captain Avery defend the Hull against Gulpers and hire Old Longfellow at The Last Plank to guide you through the Fog to Acadia.",
                "cutoff_warning": None
            },
            {
                "id": "DLC03FarHarborM03",
                "esm": "DLCCoast.esm",
                "fid": 0x04E779,
                "alt_fids": [0x00A992, 0x00AEC3, 0x00A990, 0x00AEC4, 0x02039A, 0x02399F],
                "name": "The Changing Tide & Town Side Quests (Spare Machete Mike!)",
                "giver": "Avery, The Mariner, Mitch, Teddy Wright & Cassie",
                "location": "Far Harbor Docks / Island Settlements",
                "x": None,
                "y": None,
                "prereqs": "Finish Walk in the Park; speak to Avery, Mariner, Mitch, Teddy Wright, and Cassie Dalton.",
                "tier": "caution",
                "desc": "Complete Rite of Passage, Blood Tide, Turn Back the Fog, and Hull Breach 1-3 BEFORE finishing the main plot so the entire Island backs Avery and unlocks all 4 settlements.",
                "cutoff_warning": "MACHETE MIKE TRAP: In Hull Breach 1, do NOT kill Machete Mike for his 2,000-3,000 caps! Killing him PERMANENTLY locks out Hull Breach 2 & 3 and The Great Hunt (Red Death)! Also finish these quests BEFORE judging DiMA so townsfolk spare Acadia if needed."
            },
            {
                "id": "DLC03MQ05_FH",
                "esm": "DLCCoast.esm",
                "fid": 0x001B43,
                "name": "The Way Life Should Be (Allen Lee vs Captain Avery)",
                "giver": "Allen Lee / Captain Avery / DiMA",
                "location": "Vim! Pop Factory -> Far Harbor",
                "x": None,
                "y": None,
                "prereqs": "Recover DiMA's Memory #1 in 'Best Left Forgotten'.",
                "tier": "danger",
                "desc": "Uncover the real Captain Avery's remains and holotape in the Vim! Pop Factory basement and decide who learns the truth.",
                "cutoff_warning": "POINT OF NO RETURN (ALLEN LEE): Showing the holotape/skull to Allen Lee incites an angry dock mob that slaughters everyone in Acadia! For 3-Faction Peace, keep DiMA's secret instead."
            },
            {
                "id": "DLC03MQ06_FH",
                "esm": "DLCCoast.esm",
                "fid": 0x001B44,
                "name": "Cleansing the Land (Wind Turbine Kill Switch Warning)",
                "giver": "DiMA's Memory #3 / Tektus",
                "location": "DiMA's Wind Farm Maintenance Building",
                "x": None,
                "y": None,
                "prereqs": "Retrieve the Wind Farm Kill Switch code from Memory #3.",
                "tier": "danger",
                "desc": "Do NOT turn off the Fog Condenser Wind Turbines unless intentionally wiping out Far Harbor Town for the Children of Atom.",
                "cutoff_warning": "TOTAL TOWN WIPEOUT: Using the Wind Turbine Kill Switch lets the Fog overwhelm Far Harbor permanently — killing Avery, Mariner, Allen, Mitch, and locking out all Town merchants & quests forever."
            }
        ]
    },
    "acadia": {
        "id": "acadia",
        "name": "Acadia (DiMA & Synths)",
        "icon": "🧠",
        "color": "#b8ffd0",
        "summary": "Independent synth sanctuary atop the mountain led by DiMA, Faraday, and Chase — sheltering Kasumi Nakano.",
        "max_safe_quest": "Complete all 4 Acadian Ideals + 5 VR Memories -> Keep DiMA's secret in The Way Life Should Be -> Finish Reformation!",
        "key_rewards": [
            "Protector of Acadia (+1000 DR & +1000 ER at <20% HP for 30s)",
            "Destroyer of Acadia (4x Damage at <20% HP if Acadia wiped out)",
            "Assault Marine Armor Caches (Memory #5) & Dejen's Merchant Discount",
            "Acadia's Shield, Bloodletter & Admiral's Friend"
        ],
        "quests": [
            {
                "id": "DLC03MQ03",
                "esm": "DLCCoast.esm",
                "fid": 0x001B41,
                "name": "Where You Belong (Meet DiMA & Kasumi)",
                "giver": "DiMA & Kasumi Nakano",
                "location": "Acadia Observatory",
                "x": None,
                "y": None,
                "prereqs": "Complete 'Walk in the Park'. Bring Nick Valentine for special brother dialogue!",
                "tier": "safe",
                "desc": "Meet DiMA and Kasumi in Acadia, uncover DiMA's link to the Children of Atom submarine base, and begin investigating DiMA's hidden memories.",
                "cutoff_warning": "SECRET ALERT: Talking about Acadia to BoS Captain Kells or Institute Dr. Moseley starts raids that destroy Acadia. Keep Acadia's secret until all quests & merchants are done!"
            },
            {
                "id": "DLC03AcadiaQuestPointers",
                "esm": "DLCCoast.esm",
                "fid": 0x0456D3,
                "alt_fids": [0x01536F, 0x04049B, 0x04B1F6, 0x04B95A],
                "name": "Acadian Ideals (All 4 Acadia Side Quests)",
                "giver": "Faraday, Chase, Cog & Jule",
                "location": "Acadia",
                "x": None,
                "y": None,
                "prereqs": "Complete 'Where You Belong'.",
                "tier": "caution",
                "desc": "Complete Data Recovery, The Arrival, The Price of Memory, and Hunting the Hunter to earn Dejen's permanent merchant discount, Bloodletter, and Acadia's Shield.",
                "cutoff_warning": "FINISH BEFORE ANY RAID: If Acadia falls to Allen Lee, BoS, or Institute, all 4 side quests, Dejen's barter discount, and Brook's Head Lighthouse uniques become permanently unobtainable."
            },
            {
                "id": "DLC03MQ04",
                "esm": "DLCCoast.esm",
                "fid": 0x001B42,
                "name": "Best Left Forgotten (All 5 VR Memory Puzzles)",
                "giver": "DiMA & Faraday",
                "location": "The Nucleus Command Center",
                "x": None,
                "y": None,
                "prereqs": "Gain access to The Nucleus via 'Visions in the Fog'.",
                "tier": "safe",
                "desc": "Solve all 5 Indexer puzzles inside Faraday's simulation of DiMA's memories. Puzzle #2 locates the Nuclear Launch Key; #3 locates Wind Farm Kill Switch; #5 reveals Assault Marine Armor caches.",
                "cutoff_warning": "Complete ALL 5 puzzles (only #1-#3 are mandatory for story, #4-#5 unlock Nick dialogue & full Recon/Assault Marine Armor shipments)."
            },
            {
                "id": "DLC03MQ05_Acadia",
                "esm": "DLCCoast.esm",
                "fid": 0x001B43,
                "name": "The Way Life Should Be (DiMA's Secret Decision)",
                "giver": "DiMA",
                "location": "Acadia -> Far Harbor",
                "x": None,
                "y": None,
                "prereqs": "Recover Captain Avery's skull & locket in Vim! Pop Factory.",
                "tier": "caution",
                "desc": "Confront DiMA quietly about replacing Avery. Keeping his secret unlocks 'Reformation'. Convincing him to confess triggers his public trial in Far Harbor.",
                "cutoff_warning": "REFORMATION CUTOFF: Persuading DiMA to turn himself in gets DiMA executed (even if Far Harbor spares Acadia afterward, DiMA's death LOCKS OUT the peaceful 'Reformation' synth-Tektus ending!)."
            },
            {
                "id": "DLC03MQ06a",
                "esm": "DLCCoast.esm",
                "fid": 0x02127F,
                "name": "Reformation (3-Faction Peaceful Coexistence!)",
                "giver": "DiMA",
                "location": "Acadia -> Martin's Refuge -> The Nucleus",
                "x": None,
                "y": None,
                "prereqs": "Keep DiMA's secret in 'The Way Life Should Be' and discuss sparing The Nucleus when holding the Launch Key.",
                "tier": "endgame",
                "desc": "Recover Confessor Martin's holotape, confront High Confessor Tektus to leave peacefully, and replace him with DiMA's cooperative synth.",
                "cutoff_warning": "GOLDEN 3-FACTION PEACE: Keeps Far Harbor, Acadia, AND Children of Atom all alive & friendly forever, and grants 'Protector of Acadia'!"
            }
        ]
    },
    "children_of_atom": {
        "id": "children_of_atom",
        "name": "Children of Atom (Nucleus)",
        "icon": "☢️",
        "color": "#c2ff66",
        "summary": "Devoted radiation worshippers inside the Nucleus submarine base under High Confessor Tektus and Grand Zealot Richter.",
        "max_safe_quest": "Finish ALL 4 Nucleus quests (Atom's Judgement!) & buy Kiloton Radium Rifle BEFORE nuking Nucleus or picking Wind Turbines!",
        "key_rewards": [
            "Inquisitor / Crusader of Atom (Up to +100% Weapon Damage w/ Rads — ONLY if Far Harbor falls!)",
            "Kiloton Radium Rifle (Buy from Kane BEFORE nuking!)",
            "Atom's Judgement (Unique Fusion-Core Super Sledge) & Inquisitor's Cowl",
            "Atom's Bulwark & Robe of Atom's Devoted"
        ],
        "quests": [
            {
                "id": "DLC03AtomM01",
                "esm": "DLCCoast.esm",
                "fid": 0x00AFB1,
                "name": "Visions in the Fog",
                "giver": "Grand Zealot Richter",
                "location": "The Nucleus Entrance -> Spring Shrine",
                "x": None,
                "y": None,
                "prereqs": "Travel to The Nucleus during 'Where You Belong'.",
                "tier": "safe",
                "desc": "Drink from the irradiated spring, follow the Mother of the Fog shadow to the hidden shrine, and recover the sacred icon to join the Children of Atom peacefully.",
                "cutoff_warning": None
            },
            {
                "id": "DLC03CoA_QuestPointers",
                "esm": "DLCCoast.esm",
                "fid": 0x0500E4,
                "alt_fids": [0x01B0AF, 0x02C8B3, 0x01055C, 0x02B500],
                "name": "What Atom Requires (Nucleus Side Quests & Vendors)",
                "giver": "Tektus, Richter, Sister Mai & Zealot Ware",
                "location": "The Nucleus",
                "x": None,
                "y": None,
                "prereqs": "Complete 'Visions in the Fog'.",
                "tier": "caution",
                "desc": "Finish The Heretic ('Atom's Judgement'!), Witch Hunt (Inquisitor's Cowl), Brother Devin, and Ablutions ('Atom's Bulwark'). Buy 'Kiloton Radium Rifle' from Brother Kane!",
                "cutoff_warning": "PRE-NUKE CHECKLIST: If you later detonate The Nucleus in 'Cleansing the Land', every Nucleus NPC, quest, Atom's Judgement, and Kiloton Radium Rifle disappears FOREVER. Finish all 4 quests and buy Kane's inventory FIRST!"
            },
            {
                "id": "DLC03MQ06_CoA_Peace",
                "esm": "DLCCoast.esm",
                "fid": 0x02127F,
                "name": "Reformation — Replace Tektus (Peaceful Nucleus)",
                "giver": "DiMA & High Confessor Tektus",
                "location": "Martin's Refuge -> Nucleus Command Tunnels",
                "x": None,
                "y": None,
                "prereqs": "Keep DiMA alive in 'The Way Life Should Be' and pass speech/tapes check on Tektus.",
                "tier": "caution",
                "desc": "Show Tektus Confessor Martin's New Holotape inside Martin's Refuge and persuade him to seek Division quietly — keeping Richter, Kane, and Mai alive under a peaceful synth Tektus.",
                "cutoff_warning": "Keeps ALL Nucleus merchants (Kiloton Radium Rifle / Zealot gear) accessible forever alongside Far Harbor and Acadia!"
            },
            {
                "id": "DLC03MQ06_CoA_Nuke",
                "esm": "DLCCoast.esm",
                "fid": 0x001B44,
                "name": "Cleansing the Land — Launch Key (Destroy Nucleus)",
                "giver": "DiMA's Memory #2 / Allen Lee / Tektus",
                "location": "Harbor Grand Hotel -> Nucleus Launch Key Console",
                "x": None,
                "y": None,
                "prereqs": "Retrieve Nuclear Launch Key from Harbor Grand Hotel.",
                "tier": "danger",
                "desc": "Insert the Nuclear Launch Key into the Nucleus submarine reactor (either detonating or convincing Tektus to embrace Division) to obliterate The Nucleus.",
                "cutoff_warning": "DESTROYS THE NUCLEUS: Rewards 'Far Harbor Survivalist' (+5 DR) & Far Harbor favor, but permanently wipes out The Nucleus, all Atom vendors, and 'Inquisitor of Atom'."
            },
            {
                "id": "DLC03MQ06_CoA_Wind",
                "esm": "DLCCoast.esm",
                "fid": 0x001B44,
                "name": "Cleansing the Land — Wind Turbines (Inquisitor / Crusader)",
                "giver": "High Confessor Tektus",
                "location": "DiMA's Wind Farm Building",
                "x": None,
                "y": None,
                "prereqs": "Complete 'Witch Hunt' first if you want the upgraded 'Inquisitor of Atom' perk name.",
                "tier": "endgame",
                "desc": "Shut down Far Harbor's Fog Condensers on Tektus's orders, turning the Fog loose on Far Harbor Town.",
                "cutoff_warning": "INQUISITOR OF ATOM EXCLUSIVITY: Grants up to +100% weapon damage scaling with Radiation! HOWEVER, Far Harbor Town dies completely and you lose 'Far Harbor Survivalist' and Town quests/vendors forever."
            }
        ]
    },
    "fh_commonwealth": {
        "id": "fh_commonwealth",
        "name": "Commonwealth Tie-Ins & Kasumi",
        "icon": "🦅",
        "color": "#ffb3b3",
        "summary": "Reporting Acadia to the Commonwealth factions (BoS, Institute, Railroad) plus resolving Kasumi Nakano's fate.",
        "max_safe_quest": "Tell Railroad ONLY if desired — NEVER report Acadia to BoS (Kells) or Institute (Moseley) until you are ready for Acadia to be wiped out!",
        "key_rewards": [
            "Saves Kasumi Nakano (Returns home safely to Parents)",
            "Kenji Nakano's Legendary Weapon/Armor Stash + 800 Caps",
            "Destroyer of Acadia (4x <20% HP dmg) if BoS/Institute wipe Acadia",
            "Preserves Old Longfellow & Nick Valentine approvals"
        ],
        "quests": [
            {
                "id": "DLC03Acadia_RR",
                "esm": "DLCCoast.esm",
                "fid": 0x0203CC,
                "name": "The Price of Freedom (Tell The Railroad)",
                "giver": "Desdemona / Old Man Stockton",
                "location": "Railroad HQ -> Acadia",
                "x": -9446.0,
                "y": 5379.0,
                "prereqs": "Discover Acadia during 'Where You Belong'.",
                "tier": "safe",
                "desc": "Inform The Railroad about Acadia's synth refuge. A Railroad liaison visits peacefully without harming anyone.",
                "cutoff_warning": "COMPLETELY SAFE: Unlike BoS and Institute, informing The Railroad causes zero hostility and does not interrupt any Far Harbor quests."
            },
            {
                "id": "DLC03Acadia_BoS",
                "esm": "DLCCoast.esm",
                "fid": 0x013F39,
                "name": "Search and Destroy (Report Acadia to Brotherhood)",
                "giver": "Lancer-Captain Kells",
                "location": "The Prydwen -> Acadia",
                "x": 48073.9,
                "y": -3332.0,
                "prereqs": "Discover Acadia and speak to Captain Kells aboard The Prydwen.",
                "tier": "danger",
                "desc": "Lead a Brotherhood of Steel Knight/Paladin strike force into Acadia to purge every synth.",
                "cutoff_warning": "HARD ACADIA LOCKOUT: Executing this raid kills DiMA, Faraday, Chase, Dejen, and Kasumi permanently! Fails unfinished Acadia side quests, locks 'Reformation' & 'Protector of Acadia', and upsets Nick/Longfellow."
            },
            {
                "id": "DLC03Acadia_Institute",
                "esm": "DLCCoast.esm",
                "fid": 0x013F3A,
                "name": "Forbidden Knowledge (Report Acadia to Institute)",
                "giver": "Dr. William Moseley",
                "location": "The Institute (SRB) -> Acadia",
                "x": -16793.7,
                "y": -2777.4,
                "prereqs": "Discover Acadia and report to SRB inside The Institute.",
                "tier": "danger",
                "desc": "Deploy Institute Coursers to forcibly reset and reclaim every synth in Acadia.",
                "cutoff_warning": "HARD ACADIA LOCKOUT: Destroys Acadia as a safe hub forever, kills/captures DiMA and Kasumi, and blocks 'Reformation' & Acadia merchants."
            },
            {
                "id": "DLC03MQPostQuest",
                "esm": "DLCCoast.esm",
                "fid": 0x004F2C,
                "name": "Close to Home (Kasumi Finale)",
                "giver": "Kasumi Nakano / Kenji Nakano",
                "location": "Acadia -> Nakano Residence (Commonwealth NE)",
                "x": 93942.1,
                "y": 102910.2,
                "prereqs": "Resolve Far Harbor's main conflict ('Reformation' or 'Cleansing the Land').",
                "tier": "endgame",
                "desc": "Tell Kasumi the Island is safe so she returns home to Kenji & Rei Nakano, then dig up Kenji's buried reward stash beside the boathouse.",
                "cutoff_warning": "If Acadia fell to Allen Lee, BoS, or Institute, Kasumi dies in the crossfire and cannot return home cleanly."
            }
        ]
    }
}

FAR_HARBOR_LOCKOUT_GUIDE = {
    "title": "Far Harbor Golden Peace Strategy: Keep Far Harbor, Acadia & Children of Atom ALL Alive!",
    "rule": "Finish EVERY Town, Acadia & Nucleus side quest + spare Machete Mike FIRST, hide Acadia from BoS/Institute, keep DiMA's secret, and replace Tektus via 'Reformation'!",
    "steps": [
        "1. Far Harbor Town Side Quests FIRST (Spare Machete Mike!): Complete 'Walk in the Park', 'Rite of Passage', 'Blood Tide', 'Turn Back the Fog', 'The Changing Tide', and 'Hull Breach 1-3'. CRITICAL: Do NOT kill Machete Mike in Hull Breach 1 or Hull Breach 2-3 & Red Death lock out forever!",
        "2. Old Longfellow & Settlements: Travel with Old Longfellow on the Island to earn 'Hunter's Wisdom' (-25% animal/sea damage) and claim all 4 Far Harbor settlements.",
        "3. Acadia Side Quests + All 5 VR Memories: Finish all 4 'Acadian Ideals' missions (earning Dejen's discount + 'Acadia's Shield') and solve ALL 5 VR index puzzles in 'Best Left Forgotten' (Puzzle #5 unlocks the Assault Marine Armor caches!).",
        "4. Children of Atom Side Quests & Vendors BEFORE Any Ending: Complete 'Visions in the Fog', 'The Heretic' (Atom's Judgement!), 'Witch Hunt', 'Brother Devin', and 'Ablutions' inside The Nucleus, and buy 'Kiloton Radium Rifle' from Brother Kane.",
        "5. Hide Acadia from BoS & Institute: Do NOT report Acadia to Captain Kells ('Search and Destroy') or Dr. Moseley ('Forbidden Knowledge') — both wipe out Acadia, Kasumi, and 'Reformation'. (Telling The Railroad is safe.)",
        "6. Keep DiMA's Secret in 'The Way Life Should Be': Recover Avery's holotape in Vim! Pop Factory, confront DiMA privately, and DO NOT tell Allen Lee (causes Acadia massacre) or push DiMA to turn himself in (locks out 'Reformation').",
        "7. Complete 'Reformation' (3-Faction Peace Ending!): Bring the Nuclear Launch Key to DiMA to start 'Reformation', fetch Martin's New Holotape at Fringe Cove / Martin's Refuge, and convince Tektus to accept Division quietly. ALL 3 Island factions stay alive & peaceful and you earn 'Protector of Acadia'!",
        "8. Note on Mutually Exclusive Perks & Kasumi Finale: End with 'Close to Home' at Nakano Residence for Kenji's stash! (Optional alternate endings: nuking Nucleus grants 'Far Harbor Survivalist' +5 DR; shutting down Wind Turbines wipes out Far Harbor Town for 'Inquisitor of Atom' up to +100% rad-scaled dmg; destroying Acadia grants 'Destroyer of Acadia'.)"
    ]
}

AUTOMATRON_FACTION_QUESTS = {
    "automatron_story": {
        "id": "automatron_story",
        "name": "Automatron Storyline (Ada & Mechanist)",
        "icon": "🤖",
        "color": "#ffa94d",
        "summary": "Hunt down the Mechanist's rogue robots with Ada, unlock the Robot Workbench, and resolve the crisis beneath RobCo Sales & Service Center.",
        "max_safe_quest": "Entire questline is safe! Wearing the Silver Shroud Costume + sparing Isabel Cruz gives the best peaceful/good-guy outcome.",
        "key_rewards": [
            "Ada companion & ALL Robot Workbench mods unlocked",
            "The Mechanist's Armor & Helmet (Isabel Cruz)",
            "Protectron's Gaze (Unique Laser Pistol)",
            "The Mechanist's Lair (Indoor Settlement!)"
        ],
        "quests": [
            {
                "id": "DLC01MQ01",
                "esm": "DLCRobot.esm",
                "fid": 0x000806,
                "alt_fids": [0x000805],
                "name": "Mechanical Menace",
                "giver": "Caravan Distress Frequency & Ada",
                "location": "East of Wattz Consumer Electronics",
                "x": -6048.0,
                "y": 22912.0,
                "prereqs": "Reach Level 15+ and tune in to Caravan Distress Frequency.",
                "tier": "safe",
                "desc": "Rescue Ada from the hostile robot ambush east of Wattz Consumer Electronics. Tip: Robotics Expert Rank 1+ lets you Shut Down or Self-Destruct heavy robots immediately.",
                "cutoff_warning": None
            },
            {
                "id": "DLC01MQ02",
                "esm": "DLCRobot.esm",
                "fid": 0x000801,
                "name": "A New Threat",
                "giver": "Ada",
                "location": "General Atomics Factory",
                "x": 37859.4,
                "y": -35456.2,
                "prereqs": "Complete 'Mechanical Menace'.",
                "tier": "safe",
                "desc": "Recover a Radar Beacon from a Mechanist Robobrain in General Atomics Factory, then build a Robot Workbench at a settlement and install it on Ada.",
                "cutoff_warning": None
            },
            {
                "id": "DLC01MQ04",
                "esm": "DLCRobot.esm",
                "fid": 0x002833,
                "alt_fids": [0x000803],
                "name": "Headhunting",
                "giver": "Ada & Jezebel",
                "location": "Fort Hagen Satellite Array (Hangar)",
                "x": -100535.5,
                "y": -2366.1,
                "prereqs": "Complete 'A New Threat'.",
                "tier": "safe",
                "desc": "Infiltrate the Rust Devils' base at Fort Hagen Satellite Array, retrieve Jezebel's head, build her a robot body (any cheap frame works!), and craft the M-SAT mod on Ada.",
                "cutoff_warning": "TIP: Robotics Expert + Science! let you shut down Rust Devil Tankbots/Assaultrons and craft top-tier robot mods."
            },
            {
                "id": "DLC01MQ05",
                "esm": "DLCRobot.esm",
                "fid": 0x0010F5,
                "name": "Restoring Order",
                "giver": "Ada",
                "location": "RobCo Sales & Service Center -> Mechanist's Lair",
                "x": 42649.3,
                "y": 16275.1,
                "prereqs": "Complete 'Headhunting' and install M-SAT on a robot companion.",
                "tier": "caution",
                "desc": "Breach The Mechanist's Lair beneath RobCo Sales & Service Center. Either survive the final arena robot gauntlet OR collect the 3 Supervisor Holotapes to take the back elevator bypass!",
                "cutoff_warning": "GOOD GUY & EASTER EGG TIP: Wear the Silver Shroud Costume when confronting The Mechanist for unique heroic dialogue, and spare Isabel Cruz to keep her alive as a radiant quest giver & unlock her gear!"
            },
            {
                "id": "DLC01RogueRobot",
                "esm": "DLCRobot.esm",
                "fid": 0x003E8A,
                "alt_fids": [0x003E8F, 0x003E90, 0x008508, 0x00AF4C, 0x00AF4D, 0x00AF50, 0x00AF51, 0x00D5FC],
                "name": "Rogue Robot (Post-Game)",
                "giver": "Isabel Cruz (The Mechanist) / Ada",
                "location": "The Mechanist's Lair",
                "x": 42649.3,
                "y": 16275.1,
                "prereqs": "Complete 'Restoring Order' (sparing Isabel lets her assign these directly).",
                "tier": "endgame",
                "desc": "Repeatable post-game missions to hunt down remaining rogue robot patrols across the Commonwealth.",
                "cutoff_warning": None
            }
        ]
    },
    "mechanist_bypass": {
        "id": "mechanist_bypass",
        "name": "Mechanist's Lair: 3-Tape Elevator Bypass",
        "icon": "🗝️",
        "color": "#5ce1e6",
        "summary": "Skip the brutal multi-wave final arena fight inside Mechanist's Lair! Collect all 3 Supervisor Holotapes along the dungeon path, then backtrack to the entrance elevator.",
        "max_safe_quest": "Collect all 3 holotapes BEFORE stepping onto the final control-room catwalk.",
        "key_rewards": [
            "Skips the entire multi-wave final robot gauntlet",
            "Goes straight to peaceful confrontation with Isabel Cruz",
            "Curie / Good-Guy friendly resolution",
            "Still unlocks ALL Robot Workbench mods & Mechanist's Lair"
        ],
        "quests": [
            {
                "id": "MechTape1",
                "esm": "DLCRobot.esm",
                "fid": 0,
                "name": "1. Lead Engineer's Holotape",
                "giver": "Quality Control Section",
                "location": "Mechanist's Lair -> Quality Control Office",
                "x": 42649.3,
                "y": 16275.1,
                "prereqs": "Progress into the Quality Control area inside Mechanist's Lair.",
                "tier": "safe",
                "desc": "Found inside the Quality Control office on the desk/cabinet right next to the Lead Engineer's Terminal.",
                "cutoff_warning": None
            },
            {
                "id": "MechTape2",
                "esm": "DLCRobot.esm",
                "fid": 0,
                "name": "2. Facilities Director's Holotape",
                "giver": "Facilities Management Section",
                "location": "Mechanist's Lair -> Facilities Management",
                "x": 42649.3,
                "y": 16275.1,
                "prereqs": "Continue past Quality Control into Facilities Management.",
                "tier": "safe",
                "desc": "Rests on the filing cabinet / shelf directly underneath the Facilities Management Terminal, right beside an ammo box.",
                "cutoff_warning": None
            },
            {
                "id": "MechTape3",
                "esm": "DLCRobot.esm",
                "fid": 0,
                "name": "3. Chief Scientist's Holotape",
                "giver": "Brain Extraction / Lab Section",
                "location": "Mechanist's Lair -> Brain Extraction Lab",
                "x": 42649.3,
                "y": 16275.1,
                "prereqs": "Reach the Brain Extraction / Robobrain lab near the end of the dungeon.",
                "tier": "safe",
                "desc": "Located on a shelf directly underneath the Cerebral Reconditioning Terminal.",
                "cutoff_warning": None
            },
            {
                "id": "MechBypassTerminal",
                "esm": "DLCRobot.esm",
                "fid": 0,
                "name": "4. Elevator Access Terminal (Master)",
                "giver": "Decontamination Corridor Security Room",
                "location": "Backtrack to Dungeon Entrance Security Room",
                "x": 42649.3,
                "y": 16275.1,
                "prereqs": "All 3 Supervisor Holotapes + Master Hacker (or security override).",
                "tier": "caution",
                "desc": "Backtrack to the decontamination corridor security room near the entrance. Hack/access the Master-locked Elevator Access Terminal, load all 3 holotapes for voice authorization, and ride the elevator straight to Isabel Cruz!",
                "cutoff_warning": "Remember to bring Ada (with M-SAT) or equip the Silver Shroud Costume before riding up!"
            }
        ]
    },
    "mechanist_secrets": {
        "id": "mechanist_secrets",
        "name": "Secrets, Loot & Settlement Tips",
        "icon": "🎁",
        "color": "#a8ffbe",
        "summary": "Missable schematics, Easter Eggs, bug-prevention tips, and post-quest settlement tricks inside The Mechanist's Lair.",
        "max_safe_quest": "Grab the Eyebot Pod Schematic and spare Isabel Cruz before leaving the Lair!",
        "key_rewards": [
            "Eyebot Pod Workshop Schematic (Finds Fusion Cores & Mini Nukes!)",
            "Silver Shroud Costume Unique Dialogue",
            "Isabel Cruz Merchant & Rogue Robot Missions",
            "Mechanist's Lair Indoor Robot Provisioner Hub"
        ],
        "quests": [
            {
                "id": "MechEyebotPod",
                "esm": "DLCRobot.esm",
                "fid": 0,
                "name": "Eyebot Pod Schematic (Workshop Blueprint)",
                "giver": "Mechanist's Control Room",
                "location": "Mechanist's Lair -> Control Room Table/Shelf",
                "x": 42649.3,
                "y": 16275.1,
                "prereqs": "Reach the Mechanist's Control Room during or after 'Restoring Order'.",
                "tier": "safe",
                "desc": "Pick up the Eyebot Pod Schematic in the Mechanist's control room! Unlocks the Eyebot Pod in your Workshop so you can dispatch Eyebots to locate Fusion Cores, Mini Nukes, and rare ammo.",
                "cutoff_warning": None
            },
            {
                "id": "MechSilverShroud",
                "esm": "DLCRobot.esm",
                "fid": 0,
                "name": "Silver Shroud Costume Easter Egg",
                "giver": "Isabel Cruz (The Mechanist)",
                "location": "Mechanist's Lair -> Control Room",
                "x": 42649.3,
                "y": 16275.1,
                "prereqs": "Wear the Silver Shroud Costume when confronting The Mechanist.",
                "tier": "safe",
                "desc": "Equipping the Silver Shroud Costume unlocks unique [Speak as Shroud] dialogue options to talk Isabel Cruz down peacefully (Curie loves peaceful endings!).",
                "cutoff_warning": None
            },
            {
                "id": "MechMSATTip",
                "esm": "DLCRobot.esm",
                "fid": 0,
                "name": "M-SAT Companion & Isabel Merchant Tip",
                "giver": "Ada & Isabel Cruz",
                "location": "Robot Workbench -> Mechanist's Lair",
                "x": 42649.3,
                "y": 16275.1,
                "prereqs": "Install M-SAT on Ada (avoid Codsworth/Curie) & spare Isabel.",
                "tier": "caution",
                "desc": "Always install the M-SAT on Ada rather than Codsworth or Curie to prevent security door/dialogue bugs. Sparing Isabel rewards The Mechanist's Armor & Helmet, Protectron's Gaze, and makes her a robot-parts vendor.",
                "cutoff_warning": None
            },
            {
                "id": "MechLairSettlement",
                "esm": "DLCRobot.esm",
                "fid": 0,
                "name": "Mechanist's Lair (Robot Provisioner Hub)",
                "giver": "Workshop Unlocked Post-Quest",
                "location": "The Mechanist's Lair (Indoor Settlement)",
                "x": 42649.3,
                "y": 16275.1,
                "prereqs": "Complete 'Restoring Order'.",
                "tier": "endgame",
                "desc": "Unlocks as an indoor settlement with no dirt/open water — making it ideal as a central Supply Line hub where you build robot Provisioners on the Robot Workbench and route them to every settlement.",
                "cutoff_warning": None
            }
        ]
    }
}

AUTOMATRON_GUIDE = {
    "title": "Automatron & The Mechanist Tactical Guide (Robotics Expert + 3-Tape Peaceful Bypass)",
    "rule": "Bring Robotics Expert to shut down Sentry Bots/Assaultrons, wear the Silver Shroud Costume for bonus dialogue, and collect all 3 Supervisor Holotapes to skip the final arena fight!",
    "steps": [
        "1. Robotics Expert Advantage: Rank 1 lets you Shut Down or Self-Destruct tough Assaultrons, Sentry Bots, and Rust Devil Tankbots mid-combat. Rank 2 lets you Incite them against each other, and Rank 1 also unlocks top-tier Robot Workbench upgrades.",
        "2. Bring Ada + M-SAT: You must install the M-SAT mod on Ada (or another robot companion) at a Robot Workbench to open the Mechanist's Lair security doors inside RobCo Sales & Service Center.",
        "3. Collect the 3 Bypass Holotapes Inside Mechanist's Lair: (1) Lead Engineer's Holotape next to the Lead Engineer's Terminal in Quality Control; (2) Facilities Director's Holotape on the shelf under the Facilities Management Terminal; (3) Chief Scientist's Holotape under the Cerebral Reconditioning Terminal in the Brain Extraction lab.",
        "4. Use the Back Entrance Elevator (Skip Final Battle): Backtrack to the decontamination corridor security room near the entrance, unlock the Master-locked Elevator Access Terminal, and load all 3 holotapes for voice authorization to ride straight up behind the Mechanist.",
        "5. Good Guy & Silver Shroud Ending: Wear the Silver Shroud Costume (or pass Speech checks) to talk Isabel Cruz down peacefully! She gives you The Mechanist's Armor & Helmet, Protectron's Gaze, unlocks all Robot Workbench mods, and grants The Mechanist's Lair settlement (Curie approves!)."
    ]
}
