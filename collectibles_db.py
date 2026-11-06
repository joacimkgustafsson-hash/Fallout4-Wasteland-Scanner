# -*- coding: utf-8 -*-
"""
Fallout 4 Complete Collectibles Database (Bobbleheads, Perk Magazines, Unique Gear & Power Armor).
Maps both in-game Location Display Names (from .fos save header) and Cell EditorIDs (from .fos filename).
"""

COLLECTIBLES_LOCATIONS = [
    {
        "id": "vault_111",
        "name": "Vault 111",
        "aliases": ["Vault 111", "Vault111Cryo", "Vault111Start"],
        "region": "The, Northwestern Commonwealth",
        "items": [
            {
                "id": "mag_robco_1",
                "type": "magazine",
                "title": "RobCo Fun (Red Menace)",
                "effect": "Låser upp spelet 'Red Menace' på din Pip-Boy",
                "where": "I Overseer's Office – ladda holobandet från terminalen i rummet (eller i Rekreations-terminalen i cafeterian)."
            },
            {
                "id": "uniq_cryolator",
                "type": "unique",
                "title": "Cryolator (Unikt Frysvapen)",
                "effect": "Fryser fiender till is (kräver Master Lockpicking eller att du ber Dogmeat hämta den!)",
                "where": "I ett låst skåp inne i Overseer's Office."
            }
        ]
    },
    {
        "id": "sanctuary_hills",
        "name": "Sanctuary",
        "aliases": ["Sanctuary", "Sanctuary Hills", "SanctuaryRootCellar01", "Root Cellar"],
        "region": "Northwestern Commonwealth",
        "items": [
            {
                "id": "special_book",
                "type": "bobblehead",
                "title": "You're SPECIAL! (Bok)",
                "effect": "+1 valfri S.P.E.C.I.A.L.-poäng permanent",
                "where": "I ditt gamla hus (Shauns barnrum), på golvet under den lilla byrån."
            },
            {
                "id": "mag_grognak_1",
                "type": "magazine",
                "title": "Grognak the Barbarian #1",
                "effect": "+5% kritisk skada med obeväpnade och närstridsattacker",
                "where": "I ditt gamla hus, uppe på köksbänken."
            }
        ]
    },
    {
        "id": "red_rocket_cave",
        "name": "Mole Rat Den",
        "aliases": ["Mole Rat Den", "RedRocketCave01", "Red Rocket Truck Stop"],
        "region": "Northwestern Commonwealth",
        "items": [
            {
                "id": "fc_redrocket",
                "type": "special",
                "title": "Fusion Core",
                "effect": "Bränsle till Power Armor",
                "where": "Längst in i grottan (Mole Rat Den) under Red Rocket Truck Stop."
            }
        ]
    },
    {
        "id": "museum_of_freedom",
        "name": "Museum of Freedom",
        "aliases": ["Museum of Freedom", "ConcordMuseum01", "ConcordMuseum"],
        "region": "Northwestern Commonwealth (Concord)",
        "items": [
            {
                "id": "bbh_perception",
                "type": "bobblehead",
                "title": "Perception Bobblehead",
                "effect": "+1 Perception permanent",
                "where": "Högst upp (3:e våningen) i rummet där du träffar Preston Garvey – på skrivbordet vid den trasiga terminalen."
            },
            {
                "id": "mag_robcofun_2",
                "type": "magazine",
                "title": "RobCo Fun (Atomic Command)",
                "effect": "Tidning + holobandsspel 'Atomic Command'",
                "where": "I samma rum som Preston Garvey (3:e våningen), på samma skrivbord som Sturges står vid."
            },
            {
                "id": "pa_museum",
                "type": "power_armor",
                "title": "T-45 Power Armor + Fusion Core + Minigun",
                "effect": "Hel T-45 Power Armor-rustning och Minigun",
                "where": "Fusion Core sitter bakom ett galler i källaren; Power Armor och Minigun står ute på taket vid den kraschade Vertibirden."
            }
        ]
    },
    {
        "id": "concord_speakeasy",
        "name": "Concord Civic Access",
        "aliases": ["Concord Civic Access", "ConcordSpeakeasy", "ConcordUnderground01"],
        "region": "Concord",
        "items": [
            {
                "id": "mag_taboo_1",
                "type": "magazine",
                "title": "Taboo Tattoos #1 (Eagle)",
                "effect": "Låser upp ansiktstatuering (Örn)",
                "where": "I kloakerna under Concord (Concord Civic Access) – i det lilla skjul-rummet nära utgången med en röd dörr, bredvid en madrass."
            }
        ]
    },
    {
        "id": "usaf_olivia",
        "name": "USAF Satellite Station Olivia",
        "aliases": ["USAF Satellite Station Olivia", "USAFSatellite01"],
        "region": "Northwestern Commonwealth",
        "items": [
            {
                "id": "mag_covert_1",
                "type": "magazine",
                "title": "U.S. Covert Operations Manual #1",
                "effect": "Svårare att upptäckas när du smyger (Stealth)",
                "where": "Inne i det låsta datorrummet (Intelligence Room) – öppna via terminal (Novice) eller med nyckeln från verktygslådan på våningen ovanför. Ligger på skrivbordet + en Mini Nuke på golvet!"
            }
        ]
    },
    {
        "id": "thicket_excavations",
        "name": "Thicket Excavations",
        "aliases": ["Thicket Excavations", "ThicketExcavations01"],
        "region": "Northwestern Commonwealth",
        "items": [
            {
                "id": "mag_taboo_2",
                "type": "magazine",
                "title": "Taboo Tattoos #2",
                "effect": "Låser upp ansiktstatuering",
                "where": "Inne i den gula metallhusvagnen på toppen av stenbrottet (vid Sully Mathis), på ett litet bord."
            }
        ]
    },
    {
        "id": "robotics_disposal",
        "name": "Robotics Disposal Ground",
        "aliases": ["Robotics Disposal Ground"],
        "region": "Northwestern Commonwealth",
        "items": [
            {
                "id": "mag_hotrod_1",
                "type": "magazine",
                "title": "Hot Rodder #1 (Flame Job)",
                "effect": "Låser upp eldsflammor-lackering till Power Armor",
                "where": "Inne i det lilla betongskjulet, på skrivbordet bredvid terminalen."
            },
            {
                "id": "uniq_fatman_rdg",
                "type": "unique",
                "title": "Fat Man + Fusion Core",
                "effect": "Tidigt Fat Man-vapen",
                "where": "Fat Man ligger uppe på en skrotad bil vid skrotgården; aktivera och självförstör Sentry Boten via terminalen för extra Fusion Cores."
            }
        ]
    },
    {
        "id": "gorski_cabin",
        "name": "Gorski Cabin",
        "aliases": ["Gorski Cabin", "GorskiCabin01"],
        "region": "Northwestern Commonwealth",
        "items": [
            {
                "id": "mag_wsg_1",
                "type": "magazine",
                "title": "Wasteland Survival Guide #1",
                "effect": "Diamond City markeras permanent på din karta",
                "where": "Nere i källaren (rotkällaren under luckan i stugan), längst in på skrivbordet vid terminalen."
            }
        ]
    },
    {
        "id": "walden_pond",
        "name": "Walden Pond",
        "aliases": ["Walden Pond", "WaldenPond01"],
        "region": "Northwestern Commonwealth",
        "items": [
            {
                "id": "mag_junktown_1",
                "type": "magazine",
                "title": "Tales of a Junktown Jerky Vendor #1",
                "effect": "Bättre priser hos försäljare",
                "where": "Gå in genom avloppsröret vid sjön (in i källaren under souvenirbutiken) – ligger på en tunna vid lyktan."
            },
            {
                "id": "uniq_bigjim",
                "type": "unique",
                "title": "Big Jim (Unik skiftnyckel)",
                "effect": "20% chans att skada fiendens ben (cripple)",
                "where": "På ett bord inne i källaren under souvenirbutiken."
            }
        ]
    },
    {
        "id": "sunshine_tidings",
        "name": "Sunshine Tidings Co-op",
        "aliases": ["Sunshine Tidings Co-op", "Sunshine Tidings"],
        "region": "Northwestern Commonwealth",
        "items": [
            {
                "id": "mag_wsg_9",
                "type": "magazine",
                "title": "Wasteland Survival Guide #9",
                "effect": "Dubbelt så mycket kött från dödade djur (GULD för Survival!)",
                "where": "I den låsta stugan längst västerut (med två silos bredvid), på golvet bredvid madrassen och plåtskåpet."
            }
        ]
    },
    {
        "id": "super_duper_mart",
        "name": "Super Duper Mart",
        "aliases": ["Super Duper Mart", "LexingtonSuperDuperMart01", "SuperDuperMart01"],
        "region": "Lexington",
        "items": [
            {
                "id": "mag_junktown_2",
                "type": "magazine",
                "title": "Tales of a Junktown Jerky Vendor #2",
                "effect": "Bättre priser när du handlar av köpmän",
                "where": "På tidningsstället på väggen till höger om apoteksdisken (Pharmacy) längst bak i butiken."
            }
        ]
    },
    {
        "id": "switchboard",
        "name": "The Switchboard",
        "aliases": ["The Switchboard", "Switchboard01"],
        "region": "Lexington (Railroad-uppdrag: Tradecraft)",
        "items": [
            {
                "id": "mag_covert_2",
                "type": "magazine",
                "title": "U.S. Covert Operations Manual #2",
                "effect": "Svårare att bli upptäckt när du smyger",
                "where": "I kontorsdelen (Executive Offices) en trappa upp från det stora rummet med hissen – på ett skrivbord under en grön lampa."
            },
            {
                "id": "uniq_deliverer",
                "type": "unique",
                "title": "Deliverer (Unik ljuddämpad pistol)",
                "effect": "25% lägre AP-kostnad i V.A.T.S. och ökad träffsäkerhet",
                "where": "Fås av Deacon i slutet av uppdraget 'Tradecraft' inne i valvet."
            }
        ]
    },
    {
        "id": "corvega_assembly_plant",
        "name": "Corvega Assembly Plant",
        "aliases": ["Corvega Assembly Plant", "CorvegaAssemblyPlant01", "Corvega"],
        "region": "Lexington",
        "items": [
            {
                "id": "bbh_repair",
                "type": "bobblehead",
                "title": "Repair Bobblehead",
                "effect": "Fusion Cores räcker 10% längre!",
                "where": "Utomhus på taket av fabriken! Ta dig allra högst upp på de blå gångbroarna vid den stora runda Corvega-globen, längst ut på spetsen."
            },
            {
                "id": "mag_grognak_2",
                "type": "magazine",
                "title": "Grognak the Barbarian #2",
                "effect": "+5% kritisk skada med närstridsvapen",
                "where": "Inne i fabriken, högst upp i rummet där Raider-bossen Jared håller till – på skrivbordet bredvid terminalen (över en gångbro som du fäller ut med knappen)."
            }
        ]
    },
    {
        "id": "arcjet_systems",
        "name": "ArcJet Systems",
        "aliases": ["ArcJet Systems", "ArcJetSystems01", "ArcJet01"],
        "region": "Western Commonwealth",
        "items": [
            {
                "id": "mag_tesla_1",
                "type": "magazine",
                "title": "Tesla Science Magazine #1",
                "effect": "+5% kritisk skada med energivapen",
                "where": "På 2:a våningen i kontorsdelen (CEO:s kontor), på soffbordet framför soffan bredvid terminalen."
            },
            {
                "id": "uniq_junkjet",
                "type": "unique",
                "title": "Junk Jet (Unikt tungt vapen)",
                "effect": "Skjuter valfritt skrot (Junk) ur ditt inventory som ammunition!",
                "where": "I kontrollrummet för raketmotorn (Engine Core), på bordet till vänster om fönstret."
            }
        ]
    },
    {
        "id": "cambridge_police_station",
        "name": "Cambridge Police Station",
        "aliases": ["Cambridge Police Station", "CambridgePD01"],
        "region": "Cambridge",
        "items": [
            {
                "id": "mag_guns_1",
                "type": "magazine",
                "title": "Guns and Bullets #1",
                "effect": "+5% kritisk skada med ballistiska vapen",
                "where": "Inne i ett låst kassaskåp (Expert) på polischefens kontor. (Kassaskåpet låses upp först efter att Brotherhood-förstärkningarna med Prydwen har anlänt!)"
            }
        ]
    },
    {
        "id": "college_square",
        "name": "College Square Station",
        "aliases": ["College Square", "College Square Station", "CollegeSquare01", "CollegeSquareStation01"],
        "region": "Cambridge",
        "items": [
            {
                "id": "mag_live_love_1",
                "type": "magazine",
                "title": "Live & Love #1",
                "effect": "Companions får +10 Max Health permanent",
                "where": "Nere i tunnelbanestationen (College Square Station), bakom biljettkassan till vänster innan du går ner för trapporna – uppe på kassaskåpet."
            }
        ]
    },
    {
        "id": "fraternal_post_115",
        "name": "Fraternal Post 115",
        "aliases": ["Fraternal Post 115", "FraternalPost11501", "FraternalPost01"],
        "region": "Cambridge",
        "items": [
            {
                "id": "mag_guns_2",
                "type": "magazine",
                "title": "Guns and Bullets #2",
                "effect": "+5% kritisk skada med ballistiska vapen",
                "where": "På scenen i stora salen med amerikanska flaggor, på talarstolen/pulpeten vid mikrofonen."
            }
        ]
    },
    {
        "id": "cambridge_polymer_labs",
        "name": "Cambridge Polymer Labs",
        "aliases": ["Cambridge Polymer Labs", "CambridgePolymerLabs01"],
        "region": "Cambridge",
        "items": [
            {
                "id": "mag_msj_1",
                "type": "magazine",
                "title": "Massachusetts Surgical Journal #1",
                "effect": "+2% skada mot fienders kroppsdelar (limb damage)",
                "where": "På direktörens kontor (Director's Office) på övervåningen (som du når via ventilationsschaktet i slutet av labbet) – på skrivbordet."
            },
            {
                "id": "uniq_piezonucleic",
                "type": "unique",
                "title": "Piezonucleic Power Armor Chest",
                "effect": "Strålning ökar din Action Point-återhämtning",
                "where": "Slutför experimentet med guld och litiumhydrid (U-238 + Gold + Lithium Hydride) i labbet!"
            }
        ]
    },
    {
        "id": "greenetech_genetics",
        "name": "Greenetech Genetics",
        "aliases": ["Greenetech Genetics", "GreenetechGenetics01"],
        "region": "Cambridge (Huvuduppdrag: Hunter/Hunted)",
        "items": [
            {
                "id": "mag_msj_2",
                "type": "magazine",
                "title": "Massachusetts Surgical Journal #2",
                "effect": "+2% skada mot fienders kroppsdelar (limb damage)",
                "where": "Halvvägs upp i byggnaden (våning 4/5), i louncherummet med två röda soffor i en gångbro mellan rummen – på bordet mellan sofforna."
            }
        ]
    },
    {
        "id": "beantown_brewery",
        "name": "Beantown Brewery",
        "aliases": ["Beantown Brewery", "BeantownBrewery01"],
        "region": "Cambridge / Western Commonwealth",
        "items": [
            {
                "id": "mag_picket_1",
                "type": "magazine",
                "title": "Picket Fences #1",
                "effect": "Låser upp nya staket (Picket Fencing) att bygga i dina Settlements",
                "where": "Högst upp i kontoret som hänger i taket ovanför bryggerikaren (där bossen Tower Tom håller till) – på golvet vid skrivbordet."
            }
        ]
    },
    {
        "id": "weston_water",
        "name": "Weston Water Treatment Plant",
        "aliases": ["Weston Water Treatment Plant", "WestonWaterTreatment01", "WestonWater01"],
        "region": "Western Commonwealth",
        "items": [
            {
                "id": "mag_picket_2",
                "type": "magazine",
                "title": "Picket Fences #2",
                "effect": "Låser upp High-Tech lampor i Settlement-byggläget",
                "where": "Ta hissen ner och gå till det lilla kontoret med glasfönster ovanför huvudgeneratorn – ligger på ett arkivskåp vid terminalen."
            }
        ]
    },
    {
        "id": "vault_75",
        "name": "Vault 75",
        "aliases": ["Vault 75", "Vault75", "Vault7501", "Malden Middle School"],
        "region": "Malden (under Malden Middle School)",
        "items": [
            {
                "id": "bbh_science",
                "type": "bobblehead",
                "title": "Science Bobblehead",
                "effect": "+1 extra gissning när du hackar terminaler",
                "where": "I källarlabbet: i kontorsrummet på övervåningen som har utsikt ner över skjutbanan (där en Gunner Commander står med Access Card) – på skrivbordet."
            },
            {
                "id": "mag_grognak_3",
                "type": "magazine",
                "title": "Grognak the Barbarian #3",
                "effect": "+5% kritisk skada med närstridsvapen",
                "where": "Längst in i Vault 75, i Overseer's Office (kräver Admin Access Card) – uppe på dubbelsängen."
            }
        ]
    },
    {
        "id": "slocums_joe_hq",
        "name": "Slocum's Joe Corporate HQ",
        "aliases": ["Slocum's Joe Corporate HQ", "SlocumsJoeHQ01", "Slocum's Joe"],
        "region": "Malden",
        "items": [
            {
                "id": "mag_wsg_2",
                "type": "magazine",
                "title": "Wasteland Survival Guide #2",
                "effect": "+5% simhastighet och läkning från paketmat/dryck",
                "where": "På övervåningen i den förstörda byggnaden, på en trälåda bredvid en madrass."
            }
        ]
    },
    {
        "id": "med_tek_research",
        "name": "Med-Tek Research",
        "aliases": ["Med-Tek Research", "MedTekResearch01"],
        "region": "Malden (MacCreadys companion-uppdrag: Long Road Ahead)",
        "items": [
            {
                "id": "mag_msj_3",
                "type": "magazine",
                "title": "Massachusetts Surgical Journal #3",
                "effect": "+2% limb damage",
                "where": "Allra längst ner i det hemliga underjordiska labbet (Sub-level, kräver Jacob's lösenord från MacCready), på mittbordet i rummet där botemedlet hämtas."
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
        "region": "Northeastern Commonwealth (Cabot House-uppdraget)",
        "items": [
            {
                "id": "bbh_charisma",
                "type": "bobblehead",
                "title": "Charisma Bobblehead",
                "effect": "+1 Charisma permanent",
                "where": "I första delen (Parsons State Administration / ParsonsState01), på Jack Cabots kontor längst ner nära hissen till Asyl-delen – på skrivbordet."
            },
            {
                "id": "mag_msj_4",
                "type": "magazine",
                "title": "Massachusetts Surgical Journal #4",
                "effect": "+2% limb damage",
                "where": "Allra längst ner i källaren (Parsons State Basement / ParsonsState03), inne i Lorenzo Cabots glasbur – på ett litet bord vid hans säng (öppna dörren efter uppdraget)."
            }
        ]
    },
    {
        "id": "lynn_woods",
        "name": "Lynn Woods",
        "aliases": ["Lynn Woods"],
        "region": "Northeastern Commonwealth",
        "items": [
            {
                "id": "mag_wsg_3",
                "type": "magazine",
                "title": "Wasteland Survival Guide #3",
                "effect": "Permanent rabatt på mat och dryck hos köpmän",
                "where": "I det största träskjulet nedanför stentornet – på golvet vid sovsäcken."
            }
        ]
    },
    {
        "id": "breakheart_banks",
        "name": "Breakheart Banks",
        "aliases": ["Breakheart Banks"],
        "region": "Northeastern Commonwealth",
        "items": [
            {
                "id": "mag_total_hack_1",
                "type": "magazine",
                "title": "Total Hack #1 (Control Spotlights)",
                "effect": "Ger dig källkod för att styra strålkastare via terminaler",
                "where": "I det stora huset som Super Mutanterna har ockuperat, på ett bord i rummet med den trasiga väggen på övervåningen."
            }
        ]
    },
    {
        "id": "saugus_ironworks",
        "name": "Saugus Ironworks",
        "aliases": ["Saugus Ironworks", "SaugusIronworks01", "SaugusIronworks02"],
        "region": "Northeastern Commonwealth",
        "items": [
            {
                "id": "bbh_explosives",
                "type": "bobblehead",
                "title": "Explosives Bobblehead",
                "effect": "+15% skada med sprängämnen (granater, minor, missiler)",
                "where": "I masugnsrummet (Blast Furnace / SaugusIronworks02) där bossen Slag står – på gångbron precis bakom Slag, ovanpå konsolen vid ångventilerna."
            },
            {
                "id": "mag_picket_3",
                "type": "magazine",
                "title": "Picket Fences #3",
                "effect": "Låser upp statyer att bygga i dina Settlements!",
                "where": "I samma masugnsrum (Blast Furnace), på golvet precis nedanför trappan under Bobbleheaden, bredvid kistan (Steamer Trunk)."
            },
            {
                "id": "uniq_shishkebab",
                "type": "unique",
                "title": "Shishkebab (Flammande Katana)",
                "effect": "Närstridsvapen med eldsskada",
                "where": "Bärs av bossen Slag i masugnsrummet."
            }
        ]
    },
    {
        "id": "dunwich_borers",
        "name": "Dunwich Borers",
        "aliases": ["Dunwich Borers", "DunwichBorers01", "DunwichBorers"],
        "region": "Northeastern Commonwealth",
        "items": [
            {
                "id": "bbh_sneak",
                "type": "bobblehead",
                "title": "Sneak Bobblehead",
                "effect": "10% svårare att bli upptäckt när du smyger",
                "where": "Djupt inne i gruvan, vid Station 4: på ett litet metallbord precis bredvid terminalen och lyktan."
            },
            {
                "id": "mag_awesome_1",
                "type": "magazine",
                "title": "Astoundingly Awesome Tales #3",
                "effect": "Tar 5% mindre skada från robotar",
                "where": "Utomhus i botten av själva stenbrottet (eller precis nedanför trappan vid ingången till gruvgångarna, Station 3) – på ett bord under terminalen vid hisschaktet."
            },
            {
                "id": "uniq_kremvh",
                "type": "unique",
                "title": "Kremvh's Tooth (Unik ockult machete)",
                "effect": "Blödnings- och giftskada (kan även flyttas över till en annan Legendary machete!)",
                "where": "Allra längst in efter Station 4 (efter rums-hallucinationen): dyk ner i det djupa vattenhålet (ta av Power Armor först!), simma in i sidotunneln på botten – ligger på altaret bredvid två Mini Nukes."
            }
        ]
    },
    {
        "id": "rook_family_house",
        "name": "Rook Family House",
        "aliases": ["Rook Family House", "RookFamilyHouse01", "Barney's Bunker"],
        "region": "Salem (Northeastern Commonwealth)",
        "items": [
            {
                "id": "mag_guns_3",
                "type": "magazine",
                "title": "Guns and Bullets #3",
                "effect": "+5% kritisk skada med ballistiska vapen",
                "where": "Nere i Barney Rooks bunker under huset – på metallskrivbordet bredvid lyktan."
            },
            {
                "id": "uniq_reba2",
                "type": "unique",
                "title": "Reba II (Unikt prickskyttegevär)",
                "effect": "+50% skada mot Mirelurks och insekter",
                "where": "Slå på de 5 kanonerna runt huset för att hjälpa Barney (eller öppna den låsta dörren i bunkern)."
            }
        ]
    },
    {
        "id": "museum_of_witchcraft",
        "name": "Museum of Witchcraft",
        "aliases": ["Museum of Witchcraft", "MuseumOfWitchcraft01", "WitchcraftMuseum01"],
        "region": "Salem",
        "items": [
            {
                "id": "mag_grognak_4",
                "type": "magazine",
                "title": "Grognak the Barbarian #4",
                "effect": "+5% kritisk skada med närstridsvapen",
                "where": "På övervåningen (där Deathclawen lurar!), i det angränsande rummet längst söderut – på bordet med två ljusstakar."
            }
        ]
    },
    {
        "id": "sandy_coves",
        "name": "Sandy Coves Convalescent Home",
        "aliases": ["Sandy Coves Convalescent Home", "SandyCoves01"],
        "region": "Salem",
        "items": [
            {
                "id": "mag_msj_5",
                "type": "magazine",
                "title": "Massachusetts Surgical Journal #5",
                "effect": "+2% limb damage",
                "where": "Bakom den låsta säkerhetsdörren vid receptionen direkt till vänster om entrén (hacka Novice-terminalen på disken) – ligger på hyllan."
            }
        ]
    },
    {
        "id": "longneck_lukowskis",
        "name": "Longneck Lukowski's Cannery",
        "aliases": ["Longneck Lukowski's Cannery", "LongneckLukowskis01"],
        "region": "Northeastern Coast",
        "items": [
            {
                "id": "bbh_barter",
                "type": "bobblehead",
                "title": "Barter Bobblehead",
                "effect": "Alla priser hos försäljare blir 5% bättre permanent!",
                "where": "I den stora konservfabriken: gå upp på gångbroarna i taket till det lilla plåtkontoret i nordvästra hörnet ovanför fabriken – står bredvid terminalen."
            },
            {
                "id": "mag_junktown_3",
                "type": "magazine",
                "title": "Tales of a Junktown Jerky Vendor #3",
                "effect": "Ännu bättre priser hos försäljare",
                "where": "I precis samma lilla kontor uppe under taket som Barter Bobbleheaden – ligger på bordet intill!"
            }
        ]
    },
    {
        "id": "mahkra_fishpacking",
        "name": "Mahkra Fishpacking",
        "aliases": ["Mahkra Fishpacking", "MahkraFishpacking01"],
        "region": "Northeastern Coast",
        "items": [
            {
                "id": "mag_tesla_2",
                "type": "magazine",
                "title": "Tesla Science Magazine #2",
                "effect": "+5% kritisk skada med energivapen",
                "where": "Allra längst ner i källaren (ta hissen ner och följ löpande bandet till det sista rummet med Raiders) – på ett litet bord bredvid en madrass och ett skelett i hörnet."
            }
        ]
    },
    {
        "id": "revere_satellite_array",
        "name": "Revere Satellite Array",
        "aliases": ["Revere Satellite Array"],
        "region": "Northeastern Coast",
        "items": [
            {
                "id": "mag_covert_3",
                "type": "magazine",
                "title": "U.S. Covert Operations Manual #3",
                "effect": "Svårare att upptäckas när du smyger",
                "where": "I den mittersta satellit-parabolen (den utan tak på skjulet högst upp) – på ett bord bredvid en trasig terminal."
            }
        ]
    },
    {
        "id": "revere_beach_station",
        "name": "Revere Beach Station",
        "aliases": ["Revere Beach Station", "RevereBeachStation01"],
        "region": "Northeastern Coast",
        "items": [
            {
                "id": "mag_live_love_2",
                "type": "magazine",
                "title": "Live & Love #2",
                "effect": "Companions gör +5% mer skada permanent",
                "where": "På övervåningen i det trevånings trähus vid strandpromenaden där Raider-bossen håller till – på betongblocken bredvid kastrullen/eldstaden."
            }
        ]
    },
    {
        "id": "national_guard_training_yard",
        "name": "National Guard Training Yard",
        "aliases": ["National Guard Training Yard", "NationalGuardTrainingYard01", "NationalGuard01", "NationalGuard02"],
        "region": "Malden / County Crossing",
        "items": [
            {
                "id": "mag_covert_4",
                "type": "magazine",
                "title": "U.S. Covert Operations Manual #4",
                "effect": "Svårare att upptäckas när du smyger",
                "where": "I kasernerna (Barracks / andra dörren), inne i cafeterian/mässen på bottenvåningen – på ett bord nära kylskåpen."
            },
            {
                "id": "pa_natguard",
                "type": "power_armor",
                "title": "2x Power Armor-dräkter",
                "effect": "En i Armory-byggnaden (kräver Master eller lösenord) och en i containern bakom",
                "where": "I Armory-byggnaden och bakom byggnaden i en låst militärcontainer."
            }
        ]
    },
    {
        "id": "bunker_hill",
        "name": "Bunker Hill",
        "aliases": ["Bunker Hill", "BunkerHill01", "Utility Basement"],
        "region": "Charlestown",
        "items": [
            {
                "id": "mag_live_love_3",
                "type": "magazine",
                "title": "Live & Love #3",
                "effect": "+25% mer XP när du övertalar folk i dialoger mentre du reser med en Companion",
                "where": "Högst upp i själva obelisken (monumentet i mitten av Bunker Hill) – gå upp för alla trappor ända till toppen, ligger på ett litet bord."
            }
        ]
    },
    {
        "id": "uss_constitution",
        "name": "USS Constitution",
        "aliases": ["USS Constitution", "USSConstitution01"],
        "region": "Charlestown",
        "items": [
            {
                "id": "mag_covert_5",
                "type": "magazine",
                "title": "U.S. Covert Operations Manual #5",
                "effect": "Svårare att upptäckas när du smyger",
                "where": "I kaptenshytten (Captain's Cabin) på mellandäcket längst akterut – på hörn-skrivbordet."
            },
            {
                "id": "uniq_broadsider",
                "type": "unique",
                "title": "Broadsider (Bärbar skeppskanon!)",
                "effect": "Skjuter exploderande kanonkulor",
                "where": "Belöning från Captain Ironsides om du hjälper robotarna reparera skeppet i uppdraget 'Last Voyage of the U.S.S. Constitution'."
            }
        ]
    },
    {
        "id": "badtfel_regional_office",
        "name": "BADTFL Regional Office",
        "aliases": ["BADTFL Regional Office", "BADTFL01"],
        "region": "Charlestown / East Boston",
        "items": [
            {
                "id": "mag_guns_4",
                "type": "magazine",
                "title": "Guns and Bullets #4",
                "effect": "+5% kritisk skada med ballistiska vapen",
                "where": "I polischefens kontor i västra delen av bottenvåningen (rummet med röd heltäckningsmatta där Raider-bossen håller till) – på skrivbordet."
            }
        ]
    },
    {
        "id": "pickman_gallery",
        "name": "Pickman Gallery",
        "aliases": ["Pickman Gallery", "PickmanGallery01"],
        "region": "North End (Boston)",
        "items": [
            {
                "id": "bbh_lock_picking",
                "type": "bobblehead",
                "title": "Lock Picking Bobblehead",
                "effect": "Gör det betydligt lättare att dyrka lås (större 'sweet spot')",
                "where": "Allra längst ner i de underjordiska tunnlarna där Pickman blir anfallen av Raiders – på marken mellan två tegelpelare precis bredvid den brinnande tunnan."
            },
            {
                "id": "mag_awesome_4",
                "type": "magazine",
                "title": "Astoundingly Awesome Tales #6",
                "effect": "+5% skada mot Super Mutanter",
                "where": "I exakt samma grottsal längst ner som Bobbleheaden – på högra sidan av metalltrappan bredvid en vält tunna."
            },
            {
                "id": "uniq_pickmans_blade",
                "type": "unique",
                "title": "Pickman's Blade (Unik stridskniv)",
                "effect": "Extra smygskada och +25 blödningsskada",
                "where": "Rädda Pickman så ger han dig nyckeln till kassaskåpet som göms bakom tavlan ('Picnic for Stanley') på bottenvåningen i galleriet."
            }
        ]
    },
    {
        "id": "old_north_church",
        "name": "Old North Church",
        "aliases": ["Old North Church", "OldNorthChurch01", "Railroad HQ", "RailroadHQ01"],
        "region": "North End (Boston)",
        "items": [
            {
                "id": "mag_awesome_5",
                "type": "magazine",
                "title": "Astoundingly Awesome Tales #10",
                "effect": "+5% skada med kikarsikte (scoped weapons)",
                "where": "Inne i Railroad HQ (lösenord: RAILROAD på Freedom Trail-ringen i katakomberna) – på metallskrivbordet längst bak i högkvarteret, bredvid Tinker Toms terminal."
            }
        ]
    },
    {
        "id": "cabot_house",
        "name": "Cabot House",
        "aliases": ["Cabot House", "CabotHouse01"],
        "region": "Beacon Hill (Boston)",
        "items": [
            {
                "id": "mag_msj_6",
                "type": "magazine",
                "title": "Massachusetts Surgical Journal #6",
                "effect": "+2% limb damage",
                "where": "På översta våningen (3:e våningen), i sovrummet längst till höger – på träskrivbordet."
            },
            {
                "id": "uniq_zetagun",
                "type": "unique",
                "title": "Zeta Gun + Mini Nuke",
                "effect": "Unik Alien-strålpistol",
                "where": "I Jack Cabots källarlaboratorium efter att du påbörjat hans uppdrag."
            }
        ]
    },
    {
        "id": "boston_mayoral_shelter",
        "name": "Boston Mayoral Shelter",
        "aliases": ["Boston Mayoral Shelter", "BostonMayoralShelter01"],
        "region": "Western Commonwealth",
        "items": [
            {
                "id": "mag_awesome_1_regen",
                "type": "magazine",
                "title": "Astoundingly Awesome Tales #1",
                "effect": "Återhämtar 1 Health per minut automatiskt!",
                "where": "Längst ner i bunkern, i sovrummet/barnkammaren på nedervåningen – på det lilla bordet bredvid madrassen."
            }
        ]
    },
    {
        "id": "fort_hagen",
        "name": "Fort Hagen",
        "aliases": ["Fort Hagen", "Fort Hagen Command Center", "FortHagen01", "FortHagen02"],
        "region": "Western Commonwealth (Huvuduppdrag: Reunions)",
        "items": [
            {
                "id": "bbh_energy_weapons",
                "type": "bobblehead",
                "title": "Energy Weapons Bobblehead",
                "effect": "+25% kritisk skada med energivapen permanent!",
                "where": "I andra delen (Fort Hagen Command Center / FortHagen02): nere i köket/mässen på sydvästra sidan, på ett litet bord mellan två kylskåp."
            },
            {
                "id": "mag_guns_5",
                "type": "magazine",
                "title": "Guns and Bullets #5",
                "effect": "+5% kritisk skada med ballistiska vapen",
                "where": "I första delen (Fort Hagen / FortHagen01): högst upp på östra sidan i köket/matsalen – på det runda bordet."
            },
            {
                "id": "mag_covert_6",
                "type": "magazine",
                "title": "U.S. Covert Operations Manual #6",
                "effect": "Svårare att upptäckas när du smyger",
                "where": "I andra delen (Fort Hagen Command Center / FortHagen02): i sovrummet precis intill rummet där du möter Kellogg – på nattduksbordet vid dubbelsängen."
            },
            {
                "id": "uniq_kelloggs_pistol",
                "type": "unique",
                "title": "Kellogg's Pistol (.44 Revolver)",
                "effect": "Fyller på alla dina Action Points vid en Critical Hit!",
                "where": "Plockas från Kellogg när du besegrar honom."
            },
            {
                "id": "mag_robcofun_pipfall",
                "type": "magazine",
                "title": "RobCo Fun (Pip-Fall Minispel!)",
                "effect": "Spelbart Pip-Boy minispel på holotape (Pip-Fall)",
                "where": "I sovrummet precis intill Kelloggs rum (Fort Hagen Command Center / FortHagen02) – under nattduksbordet på golvet."
            }
        ]
    },
    {
        "id": "federal_ration_stockpile",
        "name": "Federal Ration Stockpile",
        "aliases": ["Federal Ration Stockpile", "FederalRationStockpile01", "Lonely Chapel", "LonelyChapel01"],
        "region": "Western Commonwealth",
        "items": [
            {
                "id": "mag_covert_7",
                "type": "magazine",
                "title": "U.S. Covert Operations Manual #7",
                "effect": "Svårare att upptäckas när du smyger",
                "where": "Allra längst in i de underjordiska tunnlarna där Raider-bossen Red Tourette håller till (kan även nås direkt bakifrån via luckan i Lonely Chapel!) – på soffbordet."
            }
        ]
    },
    {
        "id": "vault_81",
        "name": "Vault 81",
        "aliases": ["Vault 81", "Vault81", "Vault8101", "Vault81Secret", "Secret Vault 81"],
        "region": "Central Commonwealth (väster om Diamond City)",
        "items": [
            {
                "id": "bbh_medicine",
                "type": "bobblehead",
                "title": "Medicine Bobblehead",
                "effect": "Stimpaks läker 10% mer hälsa permanent!",
                "where": "I den hemliga delen av Vault 81 (under uppdraget 'Hole in the Wall') – allra längst in i det rum där du hittar roboten Curie, på skrivbordet."
            },
            {
                "id": "mag_taboo_3",
                "type": "magazine",
                "title": "Taboo Tattoos #3 (Skulls Are Cool)",
                "effect": "Låser upp dödskalle-tatuering",
                "where": "Hos frisören Horatio i vanliga Vault 81 – på en rullvagn med spegel i salongen."
            },
            {
                "id": "uniq_overseers_guardian",
                "type": "unique",
                "title": "Overseer's Guardian (Two-Shot Combat Rifle)",
                "effect": "Skjuter en extra projektil per skott – ett av spelets absolut starkaste vapen!",
                "where": "Köps av Alexis Combes i Depot-butiken inne i Vault 81."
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
                "effect": "Tidning + holobandsspel 'Zeta Invaders'",
                "where": "Inne på Valentine Detective Agency (Nick Valentines kontor) – på skrivbordet bredvid Ellie Perkins."
            },
            {
                "id": "mag_live_love_4",
                "type": "magazine",
                "title": "Live & Love #4",
                "effect": "Companions bär +10 i Carry Weight permanent",
                "where": "Inne i skolan (Schoolhouse i Diamond City), på bottenvåningen i sovdelen – på nattduksbordet vid våningssängarna."
            },
            {
                "id": "mag_picket_4",
                "type": "magazine",
                "title": "Picket Fences #4",
                "effect": "Låser upp krukväxter att inreda Settlements med",
                "where": "Inne i Fallon's Basement (klädbutiken i en källare i Diamond City) – på ett runt bord med en safe under, vid trappan."
            }
        ]
    },
    {
        "id": "vault_114",
        "name": "Vault 114",
        "aliases": ["Vault 114", "Vault114", "Vault11401", "Vault11402", "Park Street Station", "ParkStreetStation01"],
        "region": "Boston Common (Huvuduppdrag: Unlikely Valentine)",
        "items": [
            {
                "id": "bbh_speech",
                "type": "bobblehead",
                "title": "Speech Bobblehead",
                "effect": "Alla köpmän i spelet har +100 Caps mer att handla med!",
                "where": "I Overseer's Office (precis där du fritar Nick Valentine!) – på skrivbordet vid terminalen."
            },
            {
                "id": "mag_awesome_6",
                "type": "magazine",
                "title": "Astoundingly Awesome Tales #2",
                "effect": "+5% skada mot Ghouls",
                "where": "Senare i Vault 114 när du och Nick tar er mot utgången genom boendedelen (Living Quarters): i korridoren som är blockerad av lådor under skylten 'Laundry' – ligger på en container."
            }
        ]
    },
    {
        "id": "boston_public_library",
        "name": "Boston Public Library",
        "aliases": ["Boston Public Library", "BostonPublicLibrary01"],
        "region": "Back Bay (Boston)",
        "items": [
            {
                "id": "bbh_intelligence",
                "type": "bobblehead",
                "title": "Intelligence Bobblehead",
                "effect": "+1 Intelligence permanent (mer XP på allt du gör!)",
                "where": "I maskin-/datorrummet i nordvästra delen av biblioteket – på den långa datorkonsolen."
            },
            {
                "id": "mag_msj_7",
                "type": "magazine",
                "title": "Massachusetts Surgical Journal #7",
                "effect": "+2% limb damage",
                "where": "Köp den i 'Book Return Terminal'-automaten i rummet på sydöstra sidan (kostar 50 Overdue Books-poletter)!"
            }
        ]
    },
    {
        "id": "hubris_comics",
        "name": "Hubris Comics",
        "aliases": ["Hubris Comics", "HubrisComics01"],
        "region": "Boston Common / Back Bay",
        "items": [
            {
                "id": "mag_awesome_7",
                "type": "magazine",
                "title": "Astoundingly Awesome Tales #12",
                "effect": "Din hund (Dogmeat) tar 10% mindre skada!",
                "where": "Högst upp (4:e våningen, precis innan filmstudion med den lysande Glowing One-ghoulen), i sminklogen/toaletten med stjärna på dörren – på bordet."
            },
            {
                "id": "mag_unstoppables_1",
                "type": "magazine",
                "title": "Unstoppables #1",
                "effect": "+1% chans att helt undvika all skada från en attack",
                "where": "Allra längst fram vid kassadisken direkt när du går in genom entrédörren på bottenvåningen (och Silver Shroud-dräkten/vapnet finns högst upp i studion!)."
            },
            {
                "id": "uniq_grognak_axe",
                "type": "unique",
                "title": "Grognak's Axe + Grognak's Costume",
                "effect": "Unik yxa (blödning + stagger) och dräkt (+2 Strength & +20% närstridsskada!)",
                "where": "Yxa i låst monter bakom kassan på bottenvåningen; dräkten på hyllan högst upp i filmstudion."
            }
        ]
    },
    {
        "id": "trinity_tower",
        "name": "Trinity Tower",
        "aliases": ["Trinity Tower", "TrinityTower01"],
        "region": "Back Bay (Boston)",
        "items": [
            {
                "id": "bbh_melee",
                "type": "bobblehead",
                "title": "Melee Bobblehead",
                "effect": "+25% kritisk skada med närstridsvapen permanent!",
                "where": "Allra högst upp i skyskrapan, inne i cellen där Rex Goodman och Super Mutanten Strong hålls fångna – på ett bord."
            }
        ]
    },
    {
        "id": "mass_fusion_building",
        "name": "Mass Fusion Building",
        "aliases": ["Mass Fusion Building", "MassFusion01", "MassFusion02", "Mass Fusion Containment Shed"],
        "region": "Financial District (Boston)",
        "items": [
            {
                "id": "bbh_strength",
                "type": "bobblehead",
                "title": "Strength Bobblehead",
                "effect": "+1 Strength permanent (+10 Carry Weight & +10% närstridsskada)",
                "where": "På 5:e/6:e våningen upp från lobbyn: klättra ut på huvudet av den gigantiska metallstatyn i mitten av väggen som blickar ner mot lobbyn!"
            },
            {
                "id": "mag_tesla_3",
                "type": "magazine",
                "title": "Tesla Science Magazine #3",
                "effect": "+5% kritisk skada med energivapen",
                "where": "Kräver glashissen upp till kontorsvåningarna högst upp (Executive Suite): på övervåningen av kontoret, på datordisken vid fönstren."
            },
            {
                "id": "uniq_freefall_legs",
                "type": "unique",
                "title": "Freefall Legs (Unika benskydd)",
                "effect": "100% immunitet mot fallskada (som Power Armor fast utan rustning!)",
                "where": "Längst upp under kupolen (kräver Jetpack på Power Armor för att nå det dolda rummet i taket)."
            }
        ]
    },
    {
        "id": "fens_street_sewer",
        "name": "Fens Street Sewer",
        "aliases": ["Fens Street Sewer", "FensStreetSewer01"],
        "region": "Fenway (nära Diamond City)",
        "items": [
            {
                "id": "mag_tumblers_1",
                "type": "magazine",
                "title": "Tumblers Today #1",
                "effect": "Lättare att dyrka lås permanent",
                "where": "I kloaken, i cellområdet där seriemördaren har ställt upp skelett – på ett litet skåp bredvid holobandet."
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
                "effect": "Tidning + RPG-spelet 'Grognak & the Ruby Ruins' på din Pip-Boy!",
                "where": "Inne på The Memory Den: nere i källaren där Doktor Amari jobbar, på metallskrivbordet längst bak."
            },
            {
                "id": "mag_live_love_5",
                "type": "magazine",
                "title": "Live & Love #5",
                "effect": "Få +5% mer XP medan du reser med en Companion!",
                "where": "Inne på Hotel Rexford: direkt till höger på bardisken i lobbyn när du kommer in."
            },
            {
                "id": "mag_live_love_6",
                "type": "magazine",
                "title": "Live & Love #6",
                "effect": "Robot-companions gör +5% mer skada",
                "where": "Inne på baren The Third Rail: gå ner för trappan och in på herrtoaletten (dörren bakom bartendern Whitechapel Charlie) – ligger på toalettbordet längst in."
            }
        ]
    },
    {
        "id": "faneuil_hall",
        "name": "Faneuil Hall",
        "aliases": ["Faneuil Hall", "FaneuilHall01"],
        "region": "Financial District (Boston)",
        "items": [
            {
                "id": "mag_live_love_7",
                "type": "magazine",
                "title": "Live & Love #7",
                "effect": "Companions får +5 Damage Resistance & Energy Resistance",
                "where": "Högst upp på vinden i Faneuil Hall (precis innan dörren ut till taket) – på ett litet sidobord vid soffan."
            }
        ]
    },
    {
        "id": "combat_zone",
        "name": "Combat Zone",
        "aliases": ["Combat Zone", "CombatZone01"],
        "region": "Theater District (Boston)",
        "items": [
            {
                "id": "mag_awesome_8",
                "type": "magazine",
                "title": "Astoundingly Awesome Tales #8",
                "effect": "Companions tar 5% mindre skada (plus att du kan rekrytera Cait här!)",
                "where": "Framme vid kanten av slagsmålsringen – på ett bord med ölflaskor till vänster om trappan upp till buren."
            }
        ]
    },
    {
        "id": "boy_lston_club",
        "name": "Boylston Club",
        "aliases": ["Boylston Club", "BoylstonClub01"],
        "region": "Boston Common",
        "items": [
            {
                "id": "mag_grognak_5",
                "type": "magazine",
                "title": "Grognak the Barbarian #5",
                "effect": "+5% kritisk skada med närstridsvapen",
                "where": "På övervåningen i den exklusiva vin-klubben (där alla medlemmar förgiftade sig själva) – på det låga bordet i hörnet omgiven av fåtöljer och skelett."
            }
        ]
    },
    {
        "id": "mass_bay_medical_center",
        "name": "Mass Bay Medical Center",
        "aliases": ["Mass Bay Medical Center", "MassBayMedicalCenter01"],
        "region": "Theater District / Waterfront",
        "items": [
            {
                "id": "mag_msj_8",
                "type": "magazine",
                "title": "Massachusetts Surgical Journal #8",
                "effect": "+2% limb damage",
                "where": "Ta dig allra högst upp (till röntgen-/MRI-avdelningen och ta hissen ner en våning till det låsta kontoret där Gunner-bossen sitter) – på skrivbordet."
            }
        ]
    },
    {
        "id": "vault_95",
        "name": "Vault 95",
        "aliases": ["Vault 95", "Vault95", "Vault9501"],
        "region": "Glowing Sea-gränsen (Caits companion-uppdrag: Benign Intervention)",
        "items": [
            {
                "id": "bbh_big_guns",
                "type": "bobblehead",
                "title": "Big Guns Bobblehead",
                "effect": "+25% kritisk skada med tunga vapen (Minigun, Gatling Laser, Fat Man, Missile Launcher)",
                "where": "I boendedelen (Living Quarters, norra delen av valvet): gå upp en trappa och in i rummet med ett trasigt hål i väggen – står ovanpå en radio."
            }
        ]
    },
    {
        "id": "poseidon_energy",
        "name": "Poseidon Energy",
        "aliases": ["Poseidon Energy", "PoseidonEnergy01"],
        "region": "Southeastern Commonwealth (Quincy/Coast)",
        "items": [
            {
                "id": "bbh_endurance",
                "type": "bobblehead",
                "title": "Endurance Bobblehead",
                "effect": "+1 Endurance permanent (mer Max HP & billigare sprint!)",
                "where": "I det centrala kontrollrummet högst upp i mitten av kraftverket (där Raider-bossen Cutty i Power Armor håller till) – på metallskrivbordet bredvid tidningen!"
            },
            {
                "id": "mag_tesla_4",
                "type": "magazine",
                "title": "Tesla Science Magazine #4",
                "effect": "+5% kritisk skada med energivapen",
                "where": "På exakt samma metallskrivbord som Endurance Bobblehead i kontrollrummet!"
            }
        ]
    },
    {
        "id": "quincy_ruins",
        "name": "Quincy Police Station",
        "aliases": ["Quincy Ruins", "Quincy Police Station", "QuincyPD01"],
        "region": "Southeastern Commonwealth",
        "items": [
            {
                "id": "mag_guns_6",
                "type": "magazine",
                "title": "Guns and Bullets #6",
                "effect": "+5% kritisk skada med ballistiska vapen",
                "where": "Uppe på motorvägsbron (Freeway) ovanför Quincy Ruins: inne i den vita husvagnen/kommandocentralen som hänger mellan de två brohalvorna (där Gunner-bossen Baker är) – på skrivbordet."
            }
        ]
    },
    {
        "id": "wreck_of_the_fms_northern_star",
        "name": "Wreck of the FMS Northern Star",
        "aliases": ["Wreck of the FMS Northern Star", "FMSNorthernStar"],
        "region": "Southeastern Coast (Warwick)",
        "items": [
            {
                "id": "bbh_agility",
                "type": "bobblehead",
                "title": "Agility Bobblehead",
                "effect": "+1 Agility permanent (fler Action Points i V.A.T.S. och bättre Stealth!)",
                "where": "Allra längst fram i fören på det strandade skeppet (ovanför däcket där de norska Ghoul-piraterna håller till) – längst ut på träplanket som sticker ut över kanten!"
            },
            {
                "id": "mag_junktown_4",
                "type": "magazine",
                "title": "Tales of a Junktown Jerky Vendor #4",
                "effect": "Bättre priser hos försäljare",
                "where": "Mitt på skeppsdäcket, på ett metallbord med parasoll på den övre avsatsen."
            }
        ]
    },
    {
        "id": "spectacle_island",
        "name": "Spectacle Island",
        "aliases": ["Spectacle Island"],
        "region": "Southeastern Coast",
        "items": [
            {
                "id": "bbh_luck",
                "type": "bobblehead",
                "title": "Luck Bobblehead",
                "effect": "+1 Luck permanent (snabbare Critical Meter i V.A.T.S.!)",
                "where": "Ombord på den gröna bogserbåten på södra delen av ön (samma båt som har elgeneratorn för Mirelurk-sirenen) – på övervåningen i styrhytten, inne i ett öppet plåtskåp bredvid kartbordet."
            }
        ]
    },
    {
        "id": "atom_cats_garage",
        "name": "Atom Cats Garage",
        "aliases": ["Atom Cats Garage"],
        "region": "Southeastern Coast",
        "items": [
            {
                "id": "bbh_unarmed",
                "type": "bobblehead",
                "title": "Unarmed Bobblehead",
                "effect": "+25% kritisk skada med obeväpnade attacker",
                "where": "Inne i den stora verkstadslokalen – står som kylprydnad längst fram på motorhuven av den rostiga bilen mitt i lokalen!"
            },
            {
                "id": "mag_hotrod_2",
                "type": "magazine",
                "title": "Hot Rodder #2 (Shark Paint)",
                "effect": "Låser upp Shark-lackering till Power Armor",
                "where": "I Zekes husvagn bakom garaget – på nattduksbordet vid sängen."
            }
        ]
    },
    {
        "id": "gunners_plaza",
        "name": "Gunners Plaza",
        "aliases": ["Gunners Plaza", "GunnersPlaza01", "GunnersPlaza02"],
        "region": "Southern Commonwealth",
        "items": [
            {
                "id": "bbh_small_guns",
                "type": "bobblehead",
                "title": "Small Guns Bobblehead",
                "effect": "+25% kritisk skada med alla vanliga skjutvapen (pistoler, gevär, hagelgevär)!",
                "where": "På bottenvåningen i TV-studion: inne i det låsta sändningsrummet 'On-Air Room' (låses upp med nyckel från Captain Wes på övervåningen eller Master Lockpick) – på sändningsbordet."
            },
            {
                "id": "mag_guns_7",
                "type": "magazine",
                "title": "Guns and Bullets #7",
                "effect": "+5% kritisk skada med ballistiska vapen",
                "where": "På övervåningen (Mezzanine): i louncherummet på sydöstra sidan med soffor och biljardbord – på soffbordet."
            }
        ]
    },
    {
        "id": "milton_general_hospital",
        "name": "Milton General Hospital",
        "aliases": ["Milton General Hospital", "MiltonGeneral01", "Milton Parking Garage"],
        "region": "Southern Commonwealth (Silver Shroud-uppdraget)",
        "items": [
            {
                "id": "mag_unstoppables_2",
                "type": "magazine",
                "title": "Unstoppables #2",
                "effect": "+1% chans att helt undvika skada",
                "where": "Halvvägs genom sjukhuset på 2:a våningen, i ett rum med trasiga skyltdockor och bokhyllor – på den låga hyllan vid väggen."
            },
            {
                "id": "mag_hotrod_3",
                "type": "magazine",
                "title": "Hot Rodder #3 (Hot Pink)",
                "effect": "Låser upp knallrosa Power Armor-lackering!",
                "where": "I parkeringshuset mittemot sjukhuset (Milton Parking Garage, labyrinten med alla fällor) – allra högst upp i belöningsrummet med sängen."
            }
        ]
    },
    {
        "id": "fallons_department_store",
        "name": "Fallon's Department Store",
        "aliases": ["Fallon's Department Store", "FallonsDepartmentStore01"],
        "region": "Southern Commonwealth (nära Milton General)",
        "items": [
            {
                "id": "mag_la_coiffe_1",
                "type": "magazine",
                "title": "La Coiffe #1 (Megaton Hair)",
                "effect": "Låser upp frisyr hos frisören",
                "where": "På 3:e våningen (översta våningsplanet) på västra sidan, i ett omklädnings-/kontorsrum med åttkantigt bord."
            }
        ]
    },
    {
        "id": "shaw_high_school",
        "name": "Shaw High School",
        "aliases": ["Shaw High School", "ShawHighSchool01"],
        "region": "Southern Commonwealth",
        "items": [
            {
                "id": "mag_unstoppables_3",
                "type": "magazine",
                "title": "Unstoppables #3",
                "effect": "+1% chans att helt undvika skada",
                "where": "Inne i biblioteket (där Super Mutant-bossen och en Raider sitter i bur) – på det långa kontorsbordet i det lilla sidorummet."
            }
        ]
    },
    {
        "id": "suffolk_county_charter_school",
        "name": "Suffolk County Charter School",
        "aliases": ["Suffolk County Charter School", "SuffolkCountyCharterSchool01"],
        "region": "Southern Coast",
        "items": [
            {
                "id": "mag_unstoppables_4",
                "type": "magazine",
                "title": "Unstoppables #4",
                "effect": "+1% chans att helt undvika skada",
                "where": "På översta våningen (3:e våningen) i klassrummet/biblioteket längst bort – på ett skrivbord vid fönstret."
            }
        ]
    },
    {
        "id": "university_point",
        "name": "University Point: Sedgwick Hall",
        "aliases": ["University Point", "University Point: Sedgwick Hall", "UniversityPoint01", "UniversityPoint02"],
        "region": "Southeastern Commonwealth",
        "items": [
            {
                "id": "mag_tesla_5",
                "type": "magazine",
                "title": "Tesla Science Magazine #5",
                "effect": "+5% kritisk skada med energivapen",
                "where": "Inne i Sedgwick Hall (huvudbyggnaden med Synths): ta dig upp till översta våningen och gå över träplankorna till datorsalen i nordöstra hörnet – ligger på ett litet bord."
            },
            {
                "id": "uniq_prototype_up77",
                "type": "unique",
                "title": "Prototype UP77 'Limitless Potential' (Unikt Lasergevär)",
                "effect": "Oändlig magasinskapacitet – du behöver ALDRIG ladda om vapnet!",
                "where": "I bankvalvet under Credit Union-byggnaden vid University Point (tryck på den dolda knappen inne i det öppna kassaskåpet i hemliga rummet bakom Master-låset!)."
            }
        ]
    },
    {
        "id": "shamrock_taphouse",
        "name": "Shamrock Taphouse",
        "aliases": ["Shamrock Taphouse", "ShamrockTaphouse01"],
        "region": "Waterfront (Boston)",
        "items": [
            {
                "id": "mag_tumblers_2",
                "type": "magazine",
                "title": "Tumblers Today #2",
                "effect": "Lättare att dyrka lås",
                "where": "På bottenvåningen i baren: tittar du till höger om biljardbordet står en skyltdocka som håller tidningen i sina händer!"
            },
            {
                "id": "uniq_drinking_buddy",
                "type": "unique",
                "title": "Drinking Buddy (Öl-bryggande Protectron!)",
                "effect": "Ger dig iskall öl och Nuka-Cola varje dag samt drar skämt (kan skickas till ditt eget Settlement!)",
                "where": "I källaren under Shamrock Taphouse."
            }
        ]
    },
    {
        "id": "harbormaster_hotel",
        "name": "Harbormaster Hotel",
        "aliases": ["Harbormaster Hotel", "Waterfront12"],
        "region": "Waterfront (Boston)",
        "items": [
            {
                "id": "note_harbormaster",
                "type": "special",
                "title": "Raider-läger & utgång till takterrassen",
                "effect": "Tak-sniperläge och kista (Steamer Trunk) vid Raider-bossen",
                "where": "Högst upp via hissen till Penthouse/taket."
            }
        ]
    },
    {
        "id": "gwinnett_brewery",
        "name": "Gwinnett Brewery",
        "aliases": ["Gwinnett Brewery", "Gwinnett Restaurant", "GwinnettBrewery01", "GwinnettRestaurant01"],
        "region": "South Boston",
        "items": [
            {
                "id": "mag_junktown_5",
                "type": "magazine",
                "title": "Tales of a Junktown Jerky Vendor #5",
                "effect": "Bättre priser hos försäljare",
                "where": "Inne i själva bryggerifabriken (Gwinnett Brewery): klättra hela vägen upp längs rören och gångbroarna till det lilla kontoret som hänger i taket – ligger på metallskrivbordet."
            }
        ]
    },
    {
        "id": "south_boston_military_checkpoint",
        "name": "South Boston Military Checkpoint",
        "aliases": ["South Boston Military Checkpoint"],
        "region": "South Boston",
        "items": [
            {
                "id": "mag_guns_8",
                "type": "magazine",
                "title": "Guns and Bullets #8",
                "effect": "+5% kritisk skada med ballistiska vapen",
                "where": "Inne i vaktbyggnaden, på metallskrivbordet vid östra väggen (plus en Power Armor i buren utanför!)."
            }
        ]
    },
    {
        "id": "andrew_station",
        "name": "Andrew Station",
        "aliases": ["Andrew Station", "AndrewStation01", "Eddie Winter's Hideout"],
        "region": "South Boston",
        "items": [
            {
                "id": "uniq_eddie_peace",
                "type": "unique",
                "title": "Eddie's Peace (Unik .44 Pistol)",
                "effect": "+50% skada mot fienders kroppsdelar (Nick Valentines companion-uppdrag)",
                "where": "Längst ner i Andrew Station bakom den kodlåsta bunkerdörren."
            }
        ]
    },
    {
        "id": "the_castle",
        "name": "The Castle",
        "aliases": ["The Castle", "CastleTunnel01", "Fort Independence"],
        "region": "South Boston",
        "items": [
            {
                "id": "mag_guns_9",
                "type": "magazine",
                "title": "Guns and Bullets #9",
                "effect": "+5% kritisk skada med ballistiska vapen",
                "where": "Mitt på borggården i radiotältet – ligger på skrivbordet vid radiosändaren."
            },
            {
                "id": "uniq_last_minute",
                "type": "unique",
                "title": "The Last Minute (Unikt Gauss Rifle + Fat Man i källaren)",
                "effect": "+50% limb damage på spelets starkaste prickskyttevapen",
                "where": "Köps av Ronnie Shaw efter uppdraget 'Old Guns' (och en gratis Fat Man ligger nere i källarvalvet/Armory!)."
            }
        ]
    },
    {
        "id": "halluci_gen",
        "name": "HalluciGen, Inc.",
        "aliases": ["HalluciGen, Inc.", "HalluciGen01"],
        "region": "Back Bay (Boston)",
        "items": [
            {
                "id": "mag_tesla_6",
                "type": "magazine",
                "title": "Tesla Science Magazine #6",
                "effect": "+5% kritisk skada med energivapen",
                "where": "På övervåningen i nordöstra delen av byggnaden, i forskningslabbet med alla Tesla-spolar (Observation Lab) – på en metallbänk."
            }
        ]
    },
    {
        "id": "virgils_laboratory",
        "name": "Virgil's Laboratory",
        "aliases": ["Virgil's Laboratory", "VirgilsLab01", "Rocky Cave"],
        "region": "The Glowing Sea",
        "items": [
            {
                "id": "mag_tesla_7",
                "type": "magazine",
                "title": "Tesla Science Magazine #7",
                "effect": "+5% kritisk skada med energivapen",
                "where": "Inne i Virgils grotta – på det trasiga metallbordet direkt till vänster om den trasiga Protectron-roboten och kylskåpet."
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
                "title": "Astoundingly Awesome Tales #13",
                "effect": "AP-kostnad i V.A.T.S. minskar / +5% skada med Alien Blaster",
                "where": "I Holdrens privata bostad (nås från Concourse via trappan vid BioScience) – ute på den lilla trekantiga balkongen, på bordet."
            }
        ]
    },
    {
        "id": "vault_88",
        "name": "Vault 88",
        "aliases": ["Vault 88", "DLC06VaultWorkshop", "Quincy Quarries"],
        "region": "Vault-Tec Workshop DLC",
        "items": [
            {
                "id": "pa_vault88",
                "type": "power_armor",
                "title": "X-01 / Leveled Power Armor + 4+ Fusion Cores + 3 Mini Nukes",
                "effect": "Enorm mängd sällsynta resurser, uran och en hel Power Armor-rustning",
                "where": "När du gräver fram sektorerna (North-East Sector och Water Pump-rummet) i Vault 88."
            }
        ]
    },
    {
        "id": "acadia_far_harbor",
        "name": "Acadia",
        "aliases": ["Acadia", "DLC03Acadia"],
        "region": "Far Harbor (The Island)",
        "items": [
            {
                "id": "mag_islander_acadia",
                "type": "magazine",
                "title": "Islander's Almanac #4 (Precision Hunting)",
                "effect": "+5% träffsäkerhet i V.A.T.S. permanent!",
                "where": "På understa våningen i observatoriet (Acadia) – vid Dejens försäljningsdisk på den södra sidan."
            }
        ]
    },
    {
        "id": "libertalia",
        "name": "Libertalia",
        "aliases": ["Libertalia"],
        "region": "Northeastern Coast",
        "items": [
            {
                "id": "mag_covert_8",
                "type": "magazine",
                "title": "U.S. Covert Operations Manual #8",
                "effect": "Svårare att upptäckas när du smyger",
                "where": "På det stora huvudskeppet längst ut: halvvägs upp på utsidan, på ett litet rött bord med en röd stol under en metalltrappa."
            },
            {
                "id": "uniq_fusil_terribles",
                "type": "unique",
                "title": "Le Fusil Terribles (Unikt Combat Shotgun)",
                "effect": "+25% skada och limb damage – extremt kraftfullt hagelgevär!",
                "where": "Allra högst upp i kaptenshytten på det stora vraket längst ut i Libertalia, på en trälåda."
            }
        ]
    },
    {
        "id": "wreck_of_the_uss_riptide",
        "name": "Wreck of the USS Riptide",
        "aliases": ["Wreck of the USS Riptide"],
        "region": "Boston (floden mellan Cambridge och Back Bay)",
        "items": [
            {
                "id": "mag_wsg_4",
                "type": "magazine",
                "title": "Wasteland Survival Guide #4",
                "effect": "Låser upp nya dekorationsföremål i dina Settlements",
                "where": "Under bron inne i styrhytten på den kraschade bogserbåten – på bordet."
            }
        ]
    },
    {
        "id": "egret_tours_marina",
        "name": "Egret Tours Marina",
        "aliases": ["Egret Tours Marina"],
        "region": "Southern Commonwealth",
        "items": [
            {
                "id": "mag_wsg_5",
                "type": "magazine",
                "title": "Wasteland Survival Guide #5",
                "effect": "Du tar 50% mindre strålningsskada från mat och dryck",
                "where": "Inne i den lilla diner-restaurangen ute på piren – på bardisken vid kassaapparaten."
            }
        ]
    },
    {
        "id": "crater_house",
        "name": "Crater House",
        "aliases": ["Crater House"],
        "region": "Northeastern Coast (nära Salem)",
        "items": [
            {
                "id": "mag_wsg_6",
                "type": "magazine",
                "title": "Wasteland Survival Guide #6",
                "effect": "5% billigare mat och dryck",
                "where": "I skjulet på pålar nere i den radioaktiva kratern (Children of Atom) – på bordet under våningen med golvmadrassen."
            }
        ]
    },
    {
        "id": "nahant_oceanological_society",
        "name": "Nahant Oceanological Society",
        "aliases": ["Nahant Oceanological Society", "NahantOceanological01"],
        "region": "Nahant (nära Libertalia)",
        "items": [
            {
                "id": "mag_wsg_7",
                "type": "magazine",
                "title": "Wasteland Survival Guide #7",
                "effect": "+25% simhastighet permanent!",
                "where": "I huvudbyggnaden, i kontorsrummet på bottenvåningen – på metallskrivbordet."
            }
        ]
    },
    {
        "id": "old_gullet_sinkhole",
        "name": "Old Gullet Sinkhole",
        "aliases": ["Old Gullet Sinkhole", "OldGulletSinkhole01"],
        "region": "Malden",
        "items": [
            {
                "id": "mag_wsg_8",
                "type": "magazine",
                "title": "Wasteland Survival Guide #8",
                "effect": "Tar 5% mindre skada från närstridsattacker",
                "where": "Hoppa ner i slukhålet med vattnet (passa dig för Deathclawen först!) – inne i grottan på ett betongblock bredvid matlagningsstationen."
            }
        ]
    },
    {
        "id": "hardware_town",
        "name": "Hardware Town",
        "aliases": ["Hardware Town", "HardwareTown01"],
        "region": "Fenway (nära Diamond City)",
        "items": [
            {
                "id": "mag_picket_5",
                "type": "magazine",
                "title": "Picket Fences #5",
                "effect": "Låser upp Patio Furniture (utemöbler) i Settlement-byggläget",
                "where": "På övervåningen i kontorsdelen ovanför lagret (där Raider-bossen håller till) – på skrivbordet i mitten av rummet."
            }
        ]
    },
    {
        "id": "back_street_apparel",
        "name": "Back Street Apparel",
        "aliases": ["Back Street Apparel", "BackStreetApparel01"],
        "region": "Back Bay / Fenway",
        "items": [
            {
                "id": "mag_grognak_6",
                "type": "magazine",
                "title": "Grognak the Barbarian #6",
                "effect": "+5% kritisk skada med närstridsvapen",
                "where": "På övervåningen i den förstörda lägenheten där Raider-bossen Clutch håller till – på vardagsrumsbordet vid soffan och kassaskåpet."
            }
        ]
    },
    {
        "id": "db_technical_high_school",
        "name": "D.B. Technical High School",
        "aliases": ["D.B. Technical High School", "DBTechHighSchool01", "DBTech01"],
        "region": "Theater District / South Boston",
        "items": [
            {
                "id": "mag_unstoppables_5",
                "type": "magazine",
                "title": "Unstoppables #5",
                "effect": "+1% chans att helt undvika skada",
                "where": "Allra längst ner i källaren vid den översvämmade simbassängen där Raider-bossen Bosco (med björnmaskot-huvud!) håller till – på ett bord."
            },
            {
                "id": "uniq_mascot_head",
                "type": "unique",
                "title": "Mascot Head (Unik björnmaskot-hjälm)",
                "effect": "Unik hjälm som bärs av Raider-bossen Bosco",
                "where": "Plockas från Bosco nere vid poolen."
            }
        ]
    },
    {
        "id": "jamaica_plain",
        "name": "Jamaica Plain",
        "aliases": ["Jamaica Plain", "JamaicaPlain01", "Jamaica Plain Town Hall Basement"],
        "region": "Southern Commonwealth",
        "items": [
            {
                "id": "uniq_world_series_bat",
                "type": "unique",
                "title": "2076 World Series Baseball Bat",
                "effect": "Chans att skicka iväg fiender flygande genom luften vid träff!",
                "where": "Nere i skattkammaren under Jamaica Plain Town Hall (bakom laserkorridoren) – i den mellersta glasmontern."
            }
        ]
    },
    {
        "id": "ticonderoga",
        "name": "Ticonderoga",
        "aliases": ["Ticonderoga", "Ticonderoga01"],
        "region": "Cambridge / Monsignor Plaza (Railroad Safehouse)",
        "items": [
            {
                "id": "mag_guns_10",
                "type": "magazine",
                "title": "Guns and Bullets #10",
                "effect": "+5% kritisk skada med ballistiska vapen",
                "where": "Högst upp i nordvästra hörnet, inne i kontoret med skrivbord och panoramafönster."
            }
        ]
    },
    {
        "id": "easy_city_downs",
        "name": "Easy City Downs",
        "aliases": ["Easy City Downs"],
        "region": "East Boston",
        "items": [
            {
                "id": "mag_tumblers_3",
                "type": "magazine",
                "title": "Tumblers Today #3",
                "effect": "Lättare att dyrka lås",
                "where": "I kommentatorsbåset/kontrollrummet vid robot-kapplöpningsbanan (där Eager Ernie håller till) – på fotpallen vid den svarta soffan."
            }
        ]
    },
    {
        "id": "west_everett_estates",
        "name": "West Everett Estates",
        "aliases": ["West Everett Estates", "WestEverettEstates01"],
        "region": "Malden / Charlestown",
        "items": [
            {
                "id": "mag_tumblers_4",
                "type": "magazine",
                "title": "Tumblers Today #4",
                "effect": "Lättare att dyrka lås",
                "where": "Inne i Lance och Waynes hemliga bakgårdsbunker (under det blå skjulet i nordöstra hörnet av området) – på hyllan."
            }
        ]
    },
    {
        "id": "malden_center",
        "name": "Malden Center",
        "aliases": ["Malden Center", "MaldenCenter01"],
        "region": "Malden",
        "items": [
            {
                "id": "mag_total_hack_2",
                "type": "magazine",
                "title": "Total Hack #2 (Control Turrets)",
                "effect": "Ger dig källkod för att hacka och ta kontroll över vaktkanoner (Turrets)!",
                "where": "Allra längst ner i grottan där Synths och Raiders slåss: inne i en av de röda tågvagnarna vid lägret – på ett metallbord."
            }
        ]
    },
    {
        "id": "wattz_consumer_electronics",
        "name": "Wattz Consumer Electronics",
        "aliases": ["Wattz Consumer Electronics", "Wattz01"],
        "region": "Cambridge",
        "items": [
            {
                "id": "mag_total_hack_3",
                "type": "magazine",
                "title": "Total Hack #3 (Control Protectrons)",
                "effect": "Ger dig källkod för att hacka och programmera om Protectron-robotar!",
                "where": "Nere i källaren i server-/terminalrummet (bakom en låst dörr) – på skrivbordet."
            }
        ]
    },
    {
        "id": "irish_pride_industries",
        "name": "Irish Pride Industries Shipyard",
        "aliases": ["Irish Pride Industries Shipyard", "IrishPrideShipyard01"],
        "region": "Charlestown",
        "items": [
            {
                "id": "mag_taboo_4",
                "type": "magazine",
                "title": "Taboo Tattoos #4 (Anchor)",
                "effect": "Låser upp ankar-tatuering",
                "where": "Inne i skeppsskrovet som byggs i dockan – på metallbordet i fikarummet mitt i båten."
            }
        ]
    },
    {
        "id": "mass_pike_tunnel",
        "name": "Mass Pike Tunnel",
        "aliases": ["Mass Pike Tunnel West", "Mass Pike Tunnel East", "MassPikeTunnel01"],
        "region": "Boston",
        "items": [
            {
                "id": "mag_taboo_5",
                "type": "magazine",
                "title": "Taboo Tattoos #5 (Lucky Clover)",
                "effect": "Låser upp fyrklöver-tatuering",
                "where": "Nere i tunneln i ett litet förrådsrum söder om den stora barrikaden med Feral Ghouls – på marken vid ett skelett."
            }
        ]
    },
    {
        "id": "charlestown_laundromat",
        "name": "Charlestown Laundromat",
        "aliases": ["Charlestown Laundromat"],
        "region": "Charlestown",
        "items": [
            {
                "id": "mag_la_coiffe_2",
                "type": "magazine",
                "title": "La Coiffe #2 (The Hornet's Nest)",
                "effect": "Låser upp bikupa-frisyr hos frisören",
                "where": "I den lilla tvättomaten i Charlestown – ligger i en shoppingkorg ovanpå en av tvättmaskinerna."
            }
        ]
    },
    {
        "id": "sentinel_site",
        "name": "Sentinel Site",
        "aliases": ["Sentinel Site", "SentinelSite01", "Sentinel Site Prescott"],
        "region": "The Glowing Sea",
        "items": [
            {
                "id": "mag_awesome_sentinel",
                "type": "magazine",
                "title": "Astoundingly Awesome Tales #4",
                "effect": "+5% skada med Alien Blaster",
                "where": "I kontrollkabinen längst ner vid kärnvapensilorna – på metallskrivbordet."
            }
        ]
    },
    {
        "id": "federal_surveillance_center",
        "name": "Federal Surveillance Center K-21B",
        "aliases": ["Federal Surveillance Center K-21B", "Abandoned Shack", "SurveillanceCenter01"],
        "region": "The Glowing Sea",
        "items": [
            {
                "id": "mag_covert_9",
                "type": "magazine",
                "title": "U.S. Covert Operations Manual #9",
                "effect": "Svårare att bli upptäckt när du smyger",
                "where": "På näst nedersta våningen i den dolda bunkern under Abandoned Shack – på ett bord i fikarummet."
            },
            {
                "id": "pa_x01_k21b",
                "type": "power_armor",
                "title": "Power Armor (ofta X-01 vid hög level!)",
                "effect": "Power Armor-ram längst ner i bunkern",
                "where": "Längst ner på bottenvåningen i bunkern."
            }
        ]
    },
    {
        "id": "coast_guard_pier",
        "name": "Coast Guard Pier",
        "aliases": ["Coast Guard Pier", "CoastGuardPier01"],
        "region": "Western/Southern River",
        "items": [
            {
                "id": "mag_awesome_coastguard",
                "type": "magazine",
                "title": "Astoundingly Awesome Tales #9",
                "effect": "+5% skada med Cryolator",
                "where": "Inne i den låsta arrestcellen (låses upp via terminalen intill) – på toalettstolen."
            }
        ]
    },
    {
        "id": "skylanes_flight_1981",
        "name": "Skylanes Flight 1981",
        "aliases": ["Skylanes Flight 1981"],
        "region": "North-Central Commonwealth",
        "items": [
            {
                "id": "mag_awesome_skylanes",
                "type": "magazine",
                "title": "Astoundingly Awesome Tales #7",
                "effect": "+5% skada på natten!",
                "where": "Under cockpiten på det kraschade flygplanet – inne på den lilla flygplanstoaletten, ovanpå handfatet."
            }
        ]
    },
    {
        "id": "outpost_zimonja",
        "name": "Outpost Zimonja",
        "aliases": ["Outpost Zimonja"],
        "region": "Northern Edge of the Commonwealth",
        "items": [
            {
                "id": "mag_awesome_zimonja",
                "type": "magazine",
                "title": "Astoundingly Awesome Tales #5",
                "effect": "+5% Action Points på natten",
                "where": "På verkstadsbänken under radiotornet (passa dig för Raider-bossen Boomer som har Fat Man och Power Armor!)."
            }
        ]
    },
    {
        "id": "east_boston_preparatory_school",
        "name": "East Boston Preparatory School",
        "aliases": ["East Boston Preparatory School", "EastBostonPrepSchool01"],
        "region": "East Boston",
        "items": [
            {
                "id": "mag_awesome_ebprep",
                "type": "magazine",
                "title": "Astoundingly Awesome Tales #11",
                "effect": "Tar 5% mindre strålningsskada",
                "where": "På översta våningen (3:e våningen) i datasalen i sydöstra hörnet – på skrivbordet."
            }
        ]
    },
    {
        "id": "crater_of_atom",
        "name": "Crater of Atom",
        "aliases": ["Crater of Atom"],
        "region": "The Glowing Sea",
        "items": [
            {
                "id": "mag_awesome_crater",
                "type": "magazine",
                "title": "Astoundingly Awesome Tales #14",
                "effect": "Gör +5% mer skada mot Mirelurks",
                "where": "Högst upp i det stora centrala metallskjulet (där Mother Isolde bor) – på ett bord på övervåningen."
            }
        ]
    },
    {
        "id": "ranger_cabin",
        "name": "Ranger Cabin",
        "aliases": ["Ranger Cabin", "RangerCabinExt"],
        "region": "Northwestern Commonwealth (nära Sanctuary)",
        "items": [
            {
                "id": "mag_wsg_ranger",
                "type": "magazine",
                "title": "Wasteland Survival Guide (Ranger Cabin)",
                "effect": "Du tar 5% mindre skada från närstridsattacker",
                "where": "Inne i den lilla skogvaktarstugan söder om Sanctuary – på sidobordet."
            }
        ]
    },
    {
        "id": "wicked_shipping_fleet_lockup",
        "name": "Wicked Shipping Fleet Lockup",
        "aliases": ["Wicked Shipping Fleet Lockup", "WickedShipping"],
        "region": "Northwestern Commonwealth (nära Abernathy Farm)",
        "items": [
            {
                "id": "mag_grognak_wicked",
                "type": "magazine",
                "title": "Grognak the Barbarian (Wicked Shipping)",
                "effect": "+5% kritisk skada med närstridsvapen",
                "where": "På skrivbordet i kontorsdelen av den stora lagerlokalen (där nyckeln till lastbilssläpen också ligger)."
            }
        ]
    },
    {
        "id": "mystic_pines",
        "name": "Mystic Pines",
        "aliases": ["Mystic Pines", "MysticPinesExt", "MysticPines01"],
        "region": "Lexington (North)",
        "items": [
            {
                "id": "mag_junktown_mystic",
                "type": "magazine",
                "title": "Tales of a Junktown Jerky Vendor #5",
                "effect": "Permanenta rabatter hos alla försäljare i Commonwealth!",
                "where": "Inne i ålderdomshemmet: i sällskapsrummet precis norr om huvudentrén, på sideboard-bordet bredvid TV:n och oljelampan mot västra väggen."
            },
            {
                "id": "item_fusion_core_mystic",
                "type": "special",
                "title": "Fusion Core (i källargeneratorn)",
                "effect": "100% laddad Fusion Core för Power Armor / Gatling Laser",
                "where": "I källaren bakom den låsta blå dörren (Expert/Advanced) – sitter monterad i den stora gröna generatorn."
            }
        ]
    },
    {
        "id": "fort_strong",
        "name": "Fort Strong",
        "aliases": ["Fort Strong", "FortStrong01", "FortStrongExt"],
        "region": "Boston Harbor (Östra öarna)",
        "items": [
            {
                "id": "mag_covert_strong",
                "type": "magazine",
                "title": "U.S. Covert Operations Manual #5",
                "effect": "Svårare att upptäckas när du smyger",
                "where": "I generalens hörn-kontor på bottenvåningen – på det stora metallskrivbordet bredvid terminalen."
            }
        ]
    },
    {
        "id": "boston_common",
        "name": "Boston Common",
        "aliases": ["Boston Common", "Parkman Bandstand", "Vault114Ext"],
        "region": "Central Boston",
        "items": [
            {
                "id": "mag_grognak_boston_common",
                "type": "magazine",
                "title": "Grognak the Barbarian #6",
                "effect": "+5% kritisk skada med närstridsvapen",
                "where": "Inne i musikpaviljongen (Parkman Bandstand) mitt i parken – på golvet bredvid ett skelett."
            }
        ]
    },
    {
        "id": "mass_pike_interchange",
        "name": "Mass Pike Interchange",
        "aliases": ["Mass Pike Interchange", "MassPikeInterchangeExt04"],
        "region": "Western Commonwealth (Gunner-fäste på motorvägen)",
        "items": [
            {
                "id": "mag_grognak_masspike",
                "type": "magazine",
                "title": "Grognak the Barbarian #7",
                "effect": "+5% kritisk skada med närstridsvapen",
                "where": "Uppe i Gunner-lägret på den upphöjda motorvägen (ta den gula hissen upp) – inne i baracken på toalettstolen."
            }
        ]
    },
    {
        "id": "hyde_park",
        "name": "Hyde Park",
        "aliases": ["Hyde Park", "HydeParkExt"],
        "region": "Southern Commonwealth",
        "items": [
            {
                "id": "mag_grognak_hydepark",
                "type": "magazine",
                "title": "Grognak the Barbarian #9",
                "effect": "+5% kritisk skada med närstridsvapen",
                "where": "I det sydvästra trähuset på styltor som Raiderna byggt ovanför vattnet – på bordet bredvid sovsäcken."
            }
        ]
    },
    {
        "id": "greater_mass_blood_clinic",
        "name": "Greater Mass Blood Clinic",
        "aliases": ["Greater Mass Blood Clinic", "GreaterMassBloodClinicExt02"],
        "region": "Western Commonwealth",
        "items": [
            {
                "id": "mag_msj_bloodclinic",
                "type": "magazine",
                "title": "Massachusetts Surgical Journal #7",
                "effect": "+2% limb damage",
                "where": "På skrivbordet i kontoret på övervåningen (lås upp dörren via terminalen intill)."
            }
        ]
    },
    {
        "id": "big_johns_salvage",
        "name": "Big John's Salvage",
        "aliases": ["Big John's Salvage", "BigJohnsSalvageExt04"],
        "region": "South Boston / Dorchester",
        "items": [
            {
                "id": "mag_junktown_bigjohn",
                "type": "magazine",
                "title": "Tales of a Junktown Jerky Vendor #1",
                "effect": "Bättre priser hos alla försäljare permanent!",
                "where": "I det lilla träskjulet/kontoret på andra våningen ovanför bilskroten – på skrivbordet."
            }
        ]
    },
    {
        "id": "four_leaf_fishpacking",
        "name": "Four Leaf Fishpacking Plant",
        "aliases": ["Four Leaf Fishpacking Plant", "FourLeafFishpacking01"],
        "region": "South Boston",
        "items": [
            {
                "id": "mag_junktown_fourleaf",
                "type": "magazine",
                "title": "Tales of a Junktown Jerky Vendor #2",
                "effect": "Bättre priser hos alla försäljare permanent!",
                "where": "I källarens omklädningsrum i västra flygeln – på en bänk mellan plåtskåpen bredvid rullbandet."
            }
        ]
    },
    {
        "id": "west_roxbury_station",
        "name": "West Roxbury Station",
        "aliases": ["West Roxbury Station", "WestRoxburyStation01"],
        "region": "Southwestern Commonwealth",
        "items": [
            {
                "id": "mag_tumblers_westroxbury",
                "type": "magazine",
                "title": "Tumblers Today #3",
                "effect": "Lättare att dyrka lås",
                "where": "I underhållsrummet bakom den låsta säkerhetsdörren nere vid tunnelbaneperrongen – på en plåthylla."
            }
        ]
    },
    {
        "id": "poseidon_energy_turbine",
        "name": "Poseiden Energy Turbine #18-F",
        "aliases": ["Poseiden Energy Turbine #18-F", "PoseidonEnergyTurbineExt"],
        "region": "North-Central Commonwealth",
        "items": [
            {
                "id": "mag_tumblers_poseidon",
                "type": "magazine",
                "title": "Tumblers Today #5",
                "effect": "Lättare att dyrka lås",
                "where": "På metallhyllan i det upphöjda kontrollrummet ovanför turbinerna."
            }
        ]
    },
    {
        "id": "general_atomics_factory",
        "name": "General Atomics Factory",
        "aliases": ["General Atomics Factory", "Factory", "GeneralAtomicsFactory01"],
        "region": "South Boston",
        "items": [
            {
                "id": "mag_tesla_genatomics",
                "type": "magazine",
                "title": "Tesla Science Magazine #1",
                "effect": "+5% kritisk skada med energivapen",
                "where": "I det centrala kontorsrummet på övervåningen – på metallskrivbordet bredvid terminalen."
            }
        ]
    },
    {
        "id": "reeb_marina",
        "name": "Reeb Marina",
        "aliases": ["Reeb Marina", "ReebMarinaExt"],
        "region": "Eastern Waterfront / Fort Strong-bukten",
        "items": [
            {
                "id": "mag_tesla_reeb",
                "type": "magazine",
                "title": "Tesla Science Magazine #9",
                "effect": "+5% kritisk skada med energivapen",
                "where": "I den lilla lagerbyggnaden på arbetsbänken bredvid terminalen och Mister Handy-robotdelarna."
            }
        ]
    },
    {
        "id": "trinity_plaza",
        "name": "Trinity Plaza (Trinity Church)",
        "aliases": ["Trinity Plaza", "Trinity Church", "TrinityChurch01", "TrinityPlaza01"],
        "region": "Downtown Boston",
        "items": [
            {
                "id": "mag_awesome_trinity",
                "type": "magazine",
                "title": "Astoundingly Awesome Tales #2",
                "effect": "+5% skada mot Mirelurks och insekter",
                "where": "Inne i Trinity Church (öster om tornet) – på predikstolen längst fram i kyrksalen."
            }
        ]
    },
    {
        "id": "wrvr_broadcast_station",
        "name": "WRVR Broadcast Station",
        "aliases": ["WRVR Broadcast Station", "WRVRBroadcastCenter01"],
        "region": "Western River / Coast Guard",
        "items": [
            {
                "id": "mag_live_love_wrvr",
                "type": "magazine",
                "title": "Live & Love #3",
                "effect": "Companions har +10 bärkapacitet och gör mer skada",
                "where": "Inne i själva radiostudion vid mikrofonbordet där George Cooper sänder."
            }
        ]
    },
    {
        "id": "fiddlers_green",
        "name": "Fiddler's Green Trailer Estates",
        "aliases": ["Fiddler's Green Trailer Estates", "FiddlersGreenExt"],
        "region": "Western Commonwealth (nära Fort Hagen)",
        "items": [
            {
                "id": "mag_live_love_fiddlers",
                "type": "magazine",
                "title": "Live & Love #4",
                "effect": "+25% mer hälsa när du dricker alkohol",
                "where": "Inne i husvagnen längst norrut i parken (med ett kassaskåp och skelett i sängen) – på sidobordet."
            }
        ]
    }
]

# Exact Fallout4.esm FormIDs (book_fid = BOOK base record, refr_fid = placed REFR in cell)
# Extracted directly from Fallout4.esm binary records.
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
    "mag_wsg_2":              {"book_fid": 0x135F0A, "refr_fid": 0x184D9D},  # Crater House / Slocum's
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

    "mag_guns_1":             {"book_fid": 0x092A83, "refr_fid": 0x184D86},  # BADTFL / Cambridge PD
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
    "mag_msj_8":              {"book_fid": 0x1D1F53, "refr_fid": 0x1FB9FD},  # Mass Bay / Medford Memorial

    "mag_picket_1":           {"book_fid": 0x184D8B, "refr_fid": 0x184D8C},  # Beantown Brewery
    "mag_picket_2":           {"book_fid": 0x185CEE, "refr_fid": 0x185CEF},  # Weston Water Treatment Plant
    "mag_picket_3":           {"book_fid": 0x180A36, "refr_fid": 0x180A37},  # Saugus Ironworks
    "mag_picket_4":           {"book_fid": 0x185CDD, "refr_fid": 0x185CDE},  # Combat Zone / Fallon's
    "mag_picket_5":           {"book_fid": 0x184DB7, "refr_fid": 0x184DB8},  # Hardware Town

    "mag_awesome_1":          {"book_fid": 0x16969C, "refr_fid": 0x048B74},  # Dunwich Borers
    "mag_awesome_4":          {"book_fid": 0x16969E, "refr_fid": 0x180A31},  # Pickman Gallery
    "mag_awesome_5":          {"book_fid": 0x1696A2, "refr_fid": 0x185CA7},  # Old North Church (Railroad HQ)
    "mag_awesome_1_regen":    {"book_fid": 0x16969A, "refr_fid": 0x184D8F},  # Boston Mayoral Shelter
    "mag_awesome_6":          {"book_fid": 0x1696A1, "refr_fid": 0x180A3C},  # Vault 114
    "mag_awesome_7":          {"book_fid": 0x16969D, "refr_fid": 0x23B4FB},  # Hubris Comics
    "mag_awesome_8":          {"book_fid": 0x185CDD, "refr_fid": 0x185CDE},  # Combat Zone
    "mag_awesome_institute":  {"book_fid": 0x1696A5, "refr_fid": 0x245D04},  # The Institute
    "mag_awesome_sentinel":   {"book_fid": 0x1696A3, "refr_fid": 0x185CAA},  # Sentinel Site
    "mag_awesome_coastguard": {"book_fid": 0x16969B, "refr_fid": 0x184D9A},  # Coast Guard Pier
    "mag_awesome_skylanes":   {"book_fid": 0x16969F, "refr_fid": 0x185CD4},  # Skylanes Flight 1981
    "mag_awesome_zimonja":    {"book_fid": 0x1696A0, "refr_fid": 0x1955B5},  # Outpost Zimonja
    "mag_awesome_ebprep":     {"book_fid": 0x1696A4, "refr_fid": 0x249C7F},  # East Boston Preparatory School
    "mag_awesome_crater":     {"book_fid": 0x1696A6, "refr_fid": 0x23B4FC},  # Crater of Atom

    "mag_tumblers_1":         {"book_fid": 0x092A6F, "refr_fid": 0x184DAB},  # Fens Street Sewer
    "mag_tumblers_2":         {"book_fid": 0x094735, "refr_fid": 0x185CE1},  # Shamrock Taphouse
    "mag_tumblers_3":         {"book_fid": 0x092A6D, "refr_fid": 0x184DA3},  # Easy City Downs
    "mag_tumblers_4":         {"book_fid": 0x092A71, "refr_fid": 0x185CB5},  # Malden Center

    "mag_unstoppables_1":     {"book_fid": 0x135F07, "refr_fid": 0x185CA6},  # Hubris Comics
    "mag_unstoppables_2":     {"book_fid": 0x135F05, "refr_fid": 0x184DAC},  # Milton General / Westing
    "mag_unstoppables_3":     {"book_fid": 0x135F03, "refr_fid": 0x184D98},  # Shaw High School
    "mag_unstoppables_4":     {"book_fid": 0x135F06, "refr_fid": 0x184DBD},  # Suffolk County Charter School
    "mag_unstoppables_5":     {"book_fid": 0x135F04, "refr_fid": 0x184D9F},  # D.B. Technical High School

    "mag_total_hack_1":       {"book_fid": 0x094736, "refr_fid": 0x185CF1},  # Wildwood / Breakheart
    "mag_total_hack_2":       {"book_fid": 0x094735, "refr_fid": 0x185CE1},  # Shamrock / Malden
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
    "uniq_cryolator":         {"refr_fid": 0x198A16},                         # Cryolator in Vault 111
    "uniq_junkjet":           {"refr_fid": 0x1BBE35},                         # Junk Jet in ArcJet Systems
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

    for entry in COLLECTIBLES_LOCATIONS:
        for alias in entry["aliases"]:
            a_norm = alias.lower()
            # Direct match on location name
            if loc_norm and loc_norm not in generic_worldspaces:
                if loc_norm == a_norm or a_norm in loc_norm or loc_norm in a_norm:
                    return entry
            # Match on cell EditorID from save filename (e.g., ConcordMuseum01, DunwichBorers01)
            if cell_norm and cell_norm not in generic_worldspaces:
                if cell_norm == a_norm or cell_norm.startswith(a_norm) or a_norm in cell_norm:
                    return entry
    return None
