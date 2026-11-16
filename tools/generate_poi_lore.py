"""
Developer Offline Asset Generator (`all_poi_lore.json`)
=====================================================
Generates ``all_poi_lore.json`` containing categories, threat levels, enemy factions,
and rich English lore & historical field notes for all 314 map markers in Fallout 4.
Note: Only run during development when updating POI lore; runtime reads ``all_poi_lore.json``.
"""
import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
MARKERS_FILE = BASE_DIR / "all_map_markers.json"
COLLECTIBLES_FILE = BASE_DIR / "collectibles_db.py"
OUTPUT_FILE = BASE_DIR / "all_poi_lore.json"

# Detailed hand-crafted lore, anecdotes and tactical field notes for Commonwealth locations
SPECIFIC_LORE = {
    "35 Court": {
        "category": "Skyscraper / Corporate",
        "threat": "Very High",
        "enemies": "Assaultron & Sentry Bot",
        "lore": "A nondescript downtown office building. On the rooftop, a concealed security alarm triggers upon pressing both terminal buttons, deploying an Assaultron and a heavy Sentry Bot. Surviving the ambush unlocks a security pod containing a full set of X-01 Power Armor (at Level 28+)!"
    },
    "Abandoned Shack": {
        "category": "Secret Government Bunker",
        "threat": "Extreme",
        "enemies": "Synths & Automated Defense Turrets",
        "lore": "A dilapidated shack in the Glowing Sea that looks entirely deserted from the surface. In the cellar lies Federal Surveillance Center K-21B – a top-secret government intelligence installation packed with classified electronic eavesdropping gear and hostile synths."
    },
    "Abernathy Farm": {
        "category": "Settlement / Farm",
        "threat": "Low",
        "enemies": "Friendly Settlers (Blake, Connie & Lucy)",
        "lore": "A multi-story wooden farmhouse built around a massive high-voltage transmission tower. The Abernathy family is in mourning over their daughter Mary, who was murdered by raiders from USAF Satellite Station Olivia for her locket."
    },
    "Andrew Station": {
        "category": "Subway Station / Sewers",
        "threat": "High",
        "enemies": "Raiders (Eddie Winter gang)",
        "lore": "A flooded MBTA subway station occupied by raiders. Deep inside the utility tunnels, notorious pre-war mob boss Eddie Winter sealed himself inside a fallout bunker after undergoing experimental radiation therapy to become a ghoul prior to the Great War."
    },
    "ArcJet Systems": {
        "category": "Pre-War Aerospace Facility",
        "threat": "Moderate",
        "enemies": "Gen 1 & Gen 2 Synths",
        "lore": "An aerospace and defense contractor that developed deep-space propulsion systems. The facility houses the test chamber for the XMB booster rocket intended for the manned Mars mission. Paladin Danse of the Brotherhood assists you in retrieving the Deep Range Transmitter here."
    },
    "Atom Cats Garage": {
        "category": "Neutral Settlement / Garage",
        "threat": "Low (Friendly)",
        "enemies": "Atom Cats (Zeke, Rowdy, Bluejay)",
        "lore": "The coolest gang in the Commonwealth! A 1950s greaser subculture dedicated to beat poetry, slick sunglasses, and custom flame-painted Power Armor suits. Stationed at a fortified pre-war service station on the Warwick peninsula."
    },
    "BADTFL Regional Office": {
        "category": "Government / Law Enforcement",
        "threat": "Moderate",
        "enemies": "Raiders",
        "lore": "The regional field office for the Bureau of Alcohol, Drugs, Tobacco, Firearms and Lasers. Features lockup holding cells, contraband lockups, and terminal logs documenting federal attempts to maintain martial law in Boston during the food riots of October 2077."
    },
    "Back Street Apparel": {
        "category": "Apparel Store / Raider Stronghold",
        "threat": "Moderate",
        "enemies": "Raiders (led by Clutch)",
        "lore": "A trendy pre-war boutique converted into a raider safehouse. The upper floors feature a macabre collection of mannequins positioned in bizarre vignettes alongside dressing rooms turned into torture chambers."
    },
    "Beantown Brewery": {
        "category": "Industrial / Brewery",
        "threat": "Moderate",
        "enemies": "Raiders (led by Tower Tom)",
        "lore": "The historic Boston production facility for Gwinnett Beer. Raider chieftain Tower Tom struggles to keep the brewing vats operating while concealing the accidental death of his captive rival Vadim Bobrov to keep receiving food shipments from Red Tourette at Federal Food Cache."
    },
    "Bedford Station": {
        "category": "Railroad Station",
        "threat": "Moderate",
        "enemies": "Feral Ghouls",
        "lore": "An abandoned train depot along the northern rail line. Utilized as an escape junction and 'Dead Drop' by The Railroad for smuggling escaped synths northward before ghoul hordes overrun the tracks."
    },
    "Big John's Salvage": {
        "category": "Scrapyard / Industrial",
        "threat": "High",
        "enemies": "Super Mutants",
        "lore": "A sprawling automobile junkyard overrun by Super Mutants. Concealed beneath an overturned shipping container is Big John's buried family fallout shelter; restoring power from the breaker on the salvage office roof activates the intake ventilation system."
    },
    "Boston Airport": {
        "category": "Military Airbase / BOS Outpost",
        "threat": "Variable (Brotherhood / Feral Ghouls)",
        "enemies": "Brotherhood of Steel / Feral Ghouls in baggage basement",
        "lore": "The ruins of Logan International Airport, now repurposed as the primary Commonwealth staging ground for the Brotherhood of Steel where the giant dirigible Prydwen docks. The subterranean baggage terminal remains infested with irradiated feral ghouls."
    },
    "Boston Bugle Building": {
        "category": "News Media / High-Rise",
        "threat": "Moderate",
        "enemies": "Super Mutants / Ghouls",
        "lore": "The headquarters of Boston's premier pre-war newspaper. Terminals across the newsroom preserve the frantic, final news stories filed minutes before nuclear detonations shattered the city on October 23, 2077."
    },
    "Boston Common": {
        "category": "Public Park / Historic Landmark",
        "threat": "Very High (Swan!)",
        "enemies": "Swan (Super Mutant Behemoth)",
        "lore": "The oldest city park in America. The historic Freedom Trail begins at the fountain here. The central duck pond conceals Swan – an infamous Super Mutant Behemoth clad in swan boat debris who lies dormant beneath the surface until provoked."
    },
    "Boston Mayoral Shelter": {
        "category": "Executive Fallout Shelter",
        "threat": "High",
        "enemies": "Synths / Feral Ghouls",
        "lore": "Boston's Mayor embezzled city tax dollars to construct an opulent underground fallout bunker for his family beneath Natick Banks. During the Great War, enraged local citizens stormed the facility, leading to a tragic showdown preserved on holotape."
    },
    "Boston Public Library": {
        "category": "Public Library / Cultural",
        "threat": "Moderate",
        "enemies": "Super Mutants & Automated Security Turrets",
        "lore": "A majestic pre-war public library. Automated security Protectrons and turrets continue to defend the historic book collections against invading Super Mutants. You can return overdue pre-war books to the book return kiosk for reward tokens!"
    },
    "Boylston Club": {
        "category": "Exclusive Gentlemen's Club",
        "threat": "Low (Tragic History)",
        "enemies": "None (Skeletons & Poisoned Wine)",
        "lore": "An exclusive private society for Boston's highest political and financial elites. Days after the bombs fell, members gathered, toasted with poisoned vintage wine, and chose suicide rather than living in the ruined wasteland."
    },
    "Bunker Hill": {
        "category": "Caravan Trade Hub / Historic Monument",
        "threat": "Low (Neutral Ground)",
        "enemies": "Caravans, Guards, Traders",
        "lore": "The central caravan junction and trading hub of the Commonwealth, built around the historic Revolutionary War obelisk. The site of a pivotal three-way battle between the Institute, the Brotherhood of Steel, and the Railroad."
    },
    "C.I.T. Ruins": {
        "category": "University Ruins / Institute Above-Ground",
        "threat": "Moderate",
        "enemies": "Super Mutants & Synths",
        "lore": "The ruins of the Commonwealth Institute of Technology (Fallout's MIT). On the surface, a shattered rotunda held by Super Mutants – but directly beneath its foundation lies The Institute: the most advanced and feared underground scientific society in post-war America."
    },
    "Cabot House": {
        "category": "Historic Victorian Manor",
        "threat": "Variable",
        "enemies": "Cabot Family / Sentry Bots",
        "lore": "A pristine Victorian mansion that appears as if the war never occurred. Jack Cabot and his family have lived for over 400 years thanks to a mysterious alien artifact serum extracted from his father Lorenzo, imprisoned in Parsons State Insane Asylum."
    },
    "Cambridge Police Station": {
        "category": "BOS Outpost / Police Station",
        "threat": "Moderate",
        "enemies": "Feral Ghouls (Attackers) / Brotherhood of Steel (Defenders)",
        "lore": "The fortified initial field base of Brotherhood of Steel Recon Squad Gladius, commanded by Paladin Danse alongside Scribe Haylen and Knight Rhys."
    },
    "Cambridge Polymer Labs": {
        "category": "Pre-War Research Laboratory",
        "threat": "Moderate",
        "enemies": "Feral Ghouls & Security Robots",
        "lore": "A biochemical research lab where the research staff was sealed in by the automated Miss Nanny director Molly to complete defense research on piezonuclear polymers during the war. You can finish the experiment yourself to craft the Piezonucleic Power Armor Chest!"
    },
    "Charles View Amphitheater": {
        "category": "Cult Headquarters / Amphitheater",
        "threat": "Moderate",
        "enemies": "Pillars of the Community Cultists",
        "lore": "An outdoor amphitheater along the Charles River where the charismatic Brother Thomas cons naive travelers into surrendering all their possessions under the guise of 'initiation' into the Pillars of the Community cult."
    },
    "Chestnut Hillock Reservoir": {
        "category": "Water Reservoir",
        "threat": "Moderate",
        "enemies": "Bloodbugs & Radroaches",
        "lore": "A pre-war municipal drinking water reservoir surrounded by rustic cabins. The waters are heavily irradiated, and the surrounding shoreline swarms with mutated bloodbugs."
    },
    "Coastal Cottage": {
        "category": "Coastal Settlement",
        "threat": "Moderate",
        "enemies": "Raiders / Mirelurks",
        "lore": "A battered seaside cottage overlooking the northeastern cliffs. Features a large gaping crater in the ground that can be built over into a unique sunken bunker homestead."
    },
    "College Square": {
        "category": "Town Square / Subway Hub",
        "threat": "High",
        "enemies": "Large swarms of Feral Ghouls",
        "lore": "A picturesque university square and MBTA subway entrance in Cambridge that has become an inferno of ghoul swarms. Station terminals reveal how the hub became an infected quarantine zone during the initial fallout."
    },
    "Combat Zone": {
        "category": "Gladiator Arena / Underground Fight Club",
        "threat": "High",
        "enemies": "Raiders (Audience) & Cait (Cage Fighter)",
        "lore": "A former theater converted by raiders into a bloodsport cage-fighting ring. Ringmaster Tommy Lonegan hosts violent matches where you meet the fierce Irish brawler Cait, who can be recruited as a companion."
    },
    "Concord": {
        "category": "Historic Colonial Town",
        "threat": "Moderate",
        "enemies": "Raiders & Subterranean Deathclaw",
        "lore": "The birthplace of the American Revolution where the 'Shot Heard 'Round the World' was fired in 1775. Here you rescue Preston Garvey and the last surviving Minutemen inside the Museum of Freedom."
    },
    "Corvega Assembly Plant": {
        "category": "Automobile Assembly Plant / Raider Fortress",
        "threat": "High",
        "enemies": "Dozens of Raiders (led by Jared)",
        "lore": "A massive Chryslus manufacturing plant where Chryslus Corvega cars were built before the war. Raider leader Jared, obsessed with 'The Sight' (Mama Murphy's visions), has turned the elevated gantry walkways into a fortified redoubt."
    },
    "Covenant": {
        "category": "Fortified Settlement",
        "threat": "Variable",
        "enemies": "Residents / Safehouse Guards",
        "lore": "An uncanny, idyllic suburban community surrounded by high walls and armed guards. Entry requires taking the mysterious 'S.A.F.E. Test' – a modified psychological evaluation designed to identify escaped synths."
    },
    "Crater House": {
        "category": "Cult Enclave",
        "threat": "High",
        "enemies": "Children of Atom (Gamma Guns)",
        "lore": "A coastal settlement built directly inside an irradiated bomb crater. The Children of Atom worship the holy glow and defend their shrine with lethal Gamma Guns and radiation grenades."
    },
    "Crater of Atom": {
        "category": "Religious Shrine / Nuclear Ground Zero",
        "threat": "Extreme (Lethal Radiation)",
        "enemies": "Children of Atom (Mother Isolde)",
        "lore": "The primary detonation point of the nuclear warhead that devastated Boston on October 23, 2077. Situated in the heart of the Glowing Sea, it serves as the holiest pilgrimage site for the Children of Atom. Bring a Hazmat Suit or Power Armor!"
    },
    "Custom House Tower": {
        "category": "Historic Clocktower / Skyscraper",
        "threat": "Moderate",
        "enemies": "Super Mutants & Raiders",
        "lore": "A historic 496-foot skyscraper completed in 1915 featuring an iconic clock tower. The interior houses automated security turrets and sniper nests overlooking Boston Harbor."
    },
    "Dark Hollow Pond": {
        "category": "Forest Pond / Wilderness",
        "threat": "Moderate",
        "enemies": "Mirelurks & Molerats",
        "lore": "A murky, shadowed woodland pond near Sanctuary Hills. A popular pre-war fishing hole, now home to hostile marsh creatures."
    },
    "Dartmouth Professional Building": {
        "category": "Corporate Office Complex",
        "threat": "High",
        "enemies": "Super Mutants",
        "lore": "A modern multi-story office building in downtown Boston occupied by Super Mutants, who have adorned the elevator shafts and stairwells with bone totems and meat bags."
    },
    "Diamond City": {
        "category": "Capital Settlement / Mega-City",
        "threat": "None (Safe Zone)",
        "enemies": "Security Guards (Friendly)",
        "lore": "'The Great Green Jewel of the Commonwealth'. A thriving fortified city built entirely inside Fenway Park baseball stadium. Home to bustling markets, Valentine Detective Agency, Mayor McDonough's office, and Diamond City Radio."
    },
    "Dunwich Borers": {
        "category": "Quarry / Occult Excavation",
        "threat": "Very High",
        "enemies": "Raiders on surface, Feral Ghouls in the deep",
        "lore": "A deep marble quarry concealing a Lovecraftian occult secret. In the lowest unflooded mine shafts, players experience supernatural hallucinations of pre-war human sacrifices. At the bottom of a flooded pit lies the sacrificial blade Kremvh's Tooth."
    },
    "East Boston Preparatory School": {
        "category": "Prep School / Raider Fort",
        "threat": "Moderate",
        "enemies": "Raiders (Judge and crew)",
        "lore": "A prestigious pre-war private school where students were groomed for Ivy League admission. Now fortified by raiders who have rigged classrooms with tripwires and holding cells."
    },
    "Easy City Downs": {
        "category": "Derby Racetrack / Raider Den",
        "threat": "Moderate",
        "enemies": "Raiders & Robot Jockeys (Epperly and mob)",
        "lore": "A ruined thoroughbred racetrack where raiders wager on modified Protectron and Mr. Handy robot jockeys racing around the oval. Infiltrating the announcer's box allows you to hack the race terminal and turn the robots against their raider masters!"
    },
    "Echo Lake Lumber": {
        "category": "Coastal Lumber Mill",
        "threat": "High",
        "enemies": "Feral Ghouls",
        "lore": "An expansive historic lumber mill with rusted machinery, towering sawdust silos, and cavernous warehouses where feral ghouls lurk in the dark."
    },
    "Faneuil Hall": {
        "category": "Historic Meeting Hall / Marketplace",
        "threat": "Very High",
        "enemies": "Super Mutants (Warlords & Masters)",
        "lore": "'The Cradle of Liberty'. One of America's most historic buildings, dating back to 1742. Inside, high-level Super Mutants have established a gruesome stronghold complete with hanging meat sacks and explosive stair traps."
    },
    "Federal Surveillance Center K-21B": {
        "category": "Classified Surveillance Bunker",
        "threat": "Extreme",
        "enemies": "Synths & Laser Turrets",
        "lore": "Concealed beneath the Abandoned Shack in the Glowing Sea. A military intelligence command bunker designed to monitor intercontinental ballistic missile telemetry and nuclear communications."
    },
    "Fiddler's Green Trailer Estates": {
        "category": "Trailer Estates",
        "threat": "Moderate",
        "enemies": "Feral Ghouls",
        "lore": "A middle-class pre-war mobile home community. Inside a locked trailer lies the touching recorded children's story 'The New Squirrel' on holotape."
    },
    "Fort Hagen": {
        "category": "Military Stronghold / Fortress",
        "threat": "Very High",
        "enemies": "Synths & Kellogg's Mercenaries",
        "lore": "An army fortress equipped with rooftop anti-aircraft batteries and subterranean command bunkers. The stronghold where Institute operative Conrad Kellogg barricades himself – the site of your fateful confrontation regarding Shaun."
    },
    "Fort Strong": {
        "category": "Island Artillery Fortress",
        "threat": "High",
        "enemies": "Super Mutants (including Behemoth)",
        "lore": "A historic coastal artillery installation on a peninsula where experimental mini-nukes and the 'Fat Man' catapult launcher were developed. The Brotherhood cleanses the fortress in a dramatic Vertibird air assault."
    },
    "Four Leaf Fishpacking Plant": {
        "category": "Fishpacking Plant",
        "threat": "Moderate",
        "enemies": "Feral Ghouls",
        "lore": "A harbor cannery concealing a basement laboratory where pre-war management secretly manufactured chems and stashed smuggling contraband beneath the brine processing tanks."
    },
    "General Atomics Factory": {
        "category": "Robotics Manufacturing Plant",
        "threat": "Moderate",
        "enemies": "Malfunctioning Mr. Handys & Sentry Bots",
        "lore": "The assembly plant for General Atomics' Mr. Handy and Miss Nanny units. Traversing the showroom Quality Assurance demonstration requires solving three pre-war domestic household puzzles to unlock the executive safe!"
    },
    "General Atomics Galleria": {
        "category": "Robotic Commercial Center",
        "threat": "Variable",
        "enemies": "Erratic Retail Robots (Mr. Gutsy, Handy)",
        "lore": "A retro-futuristic open-air mall staffed 100% by automated robots awaiting the human Director's grand opening for 210 years. Resetting the administration terminal allows you to open all shops for peaceful commerce!"
    },
    "Goodneighbor": {
        "category": "Independent City / Gangster Haven",
        "threat": "Low (Settlement)",
        "enemies": "Trigermen & Neighborhood Watch (Friendly)",
        "lore": "'A town of the misfits, by the misfits, for the misfits'. Founded by ghouls exiled from Diamond City. Governed by charismatic ghoul mayor John Hancock. Features the Third Rail speakeasy and the Memory Den."
    },
    "Greater Mass Blood Clinic": {
        "category": "Medical Blood Clinic",
        "threat": "Moderate",
        "enemies": "Bloodbugs",
        "lore": "A private blood donation center. Medical terminal archives expose a massive pre-war healthcare scandal where management sold donated blood on the black market immediately before the war."
    },
    "Gunners Plaza": {
        "category": "Gunner Headquarters / Broadcast Plaza",
        "threat": "Extreme",
        "enemies": "Gunner Elite Forces (Captain Wes, Cruz, Ryder)",
        "lore": "Former broadcasting studio of KGOR-TV, now the heavily fortified primary military base of the Gunner mercenary army. Bristling with automated laser turrets, missile launchers, assaultrons, and rooftop snipers."
    },
    "Hangman's Alley": {
        "category": "Alleyway Settlement",
        "threat": "Moderate (Before liberation)",
        "enemies": "Raiders",
        "lore": "A narrow Boston back-alley converted into a vertical urban settlement. Highly coveted by wastelanders due to its prime central location adjacent to Diamond City and the Charles River."
    },
    "Hubris Comics": {
        "category": "Comic Publishing HQ / Store",
        "threat": "Moderate",
        "enemies": "Feral Ghouls (including Glowing One on top floor)",
        "lore": "The publishing headquarters of the Silver Shroud, Grognak the Barbarian, and Manta Man! Contains authentic TV studio props: the Silver Shroud costume and Grognak's Battleaxe locked in a display case."
    },
    "Hyde Park": {
        "category": "Flooded Suburb",
        "threat": "High",
        "enemies": "Raiders (led by Scarl)",
        "lore": "A submerged residential district where streets have become canals. Raiders have built an elaborate network of wooden catwalks across the roofs to navigate without stepping into irradiated waters."
    },
    "Irish Pride Industries Shipyard": {
        "category": "Shipyard & Boat Basin",
        "threat": "Moderate",
        "enemies": "Mirelurks",
        "lore": "A boatyard specialized in industrial trawlers. Owner Rory Rigwell attempted to construct a secure survival shelter inside a drydocked trawler hull, only to be trapped by nesting Mirelurks."
    },
    "Listening Post Bravo": {
        "category": "Military Listening Post",
        "threat": "Moderate",
        "enemies": "Security Turrets / Feral Ghouls",
        "lore": "A classified military signal intercept station disguised as a routine radio repeater in the northern woods. The sanctuary where Paladin Danse retreats when his true identity is uncovered."
    },
    "Mass Fusion Building": {
        "category": "Energy Conglomerate Skyscraper",
        "threat": "Very High",
        "enemies": "Brotherhood of Steel / The Institute",
        "lore": "The corporate headquarters of the Commonwealth's dominant energy provider. Its rooftop glass reactor houses the Beryllium Agitator – the critical energy source needed to power Liberty Prime or the Institute's reactor."
    },
    "Mass Pike Interchange": {
        "category": "Elevated Highway Outpost",
        "threat": "High",
        "enemies": "Gunners",
        "lore": "A tactical military outpost built upon the elevated highway overpass accessible via an industrial ground lift. Gunners garrison the overpass with missile launchers, sniper perches, and Power Armor suits."
    },
    "Med-Tek Research": {
        "category": "Pharmaceutical Research Facility",
        "threat": "High",
        "enemies": "Feral Ghouls & Security Grid",
        "lore": "A high-security biomedical research lab that developed cures for military biological warfare agents. You venture here alongside companion MacCready to find the Prevent cure for his sick son Duncan."
    },
    "Museum of Freedom": {
        "category": "Museum of History & Freedom",
        "threat": "Moderate",
        "enemies": "Raiders (Gristle and gang)",
        "lore": "The colonial history museum where you rescue Preston Garvey and Sturges early in your journey. The rooftop holds a downed Vertibird with a suit of T-45 Power Armor and a mounted Minigun."
    },
    "Museum of Witchcraft": {
        "category": "Museum of Witchcraft / Apex Predator Nest",
        "threat": "Extreme (Savage Deathclaw)",
        "enemies": "Savage Deathclaw",
        "lore": "A spooky historic museum in Salem where a squad of Gunner mercenaries was dispatched to retrieve Deathclaw eggs. The corpses of elite soldiers litter the ground as the monster roars on the floor above."
    },
    "Mystic Pines": {
        "category": "Retirement Home",
        "threat": "Low",
        "enemies": "Radroaches",
        "lore": "A peaceful pre-war senior living facility overlooking the lake. The interior remains remarkably preserved, housing a copy of 'Tales of a Junktown Jerky Vendor' and a basement Fusion Core."
    },
    "Nahant Oceanological Society": {
        "category": "Oceanological Research Center",
        "threat": "Moderate",
        "enemies": "Mirelurks",
        "lore": "A marine research laboratory situated on the rocky Nahant peninsula. Scientist logs detail anomalous ecological shifts and radiation spikes in the Atlantic waters immediately prior to 2077."
    },
    "National Guard Training Yard": {
        "category": "National Guard Armory & Training Yard",
        "threat": "High",
        "enemies": "Feral Ghouls (Glowing Ones) & Sentry Bot",
        "lore": "A military motor pool, barracks, and armory depot. Packed with military hardware. Breaching the armory bunker triggers an automated Sentry Bot guard on the central parade grounds."
    },
    "Old North Church": {
        "category": "Historic Church / Secret Railroad HQ",
        "threat": "Moderate",
        "enemies": "Feral Ghouls in the catacombs",
        "lore": "Boston's oldest standing church (1723), famous for Paul Revere's lantern signal 'One if by land, two if by sea'. The crypt beneath the altar conceals the secret headquarters of The Railroad behind a rotating dial door."
    },
    "Parsons State Insane Asylum": {
        "category": "State Insane Asylum / Fortress",
        "threat": "Very High",
        "enemies": "Mercenaries & Lorenzo Cabot",
        "lore": "A psychiatric facility surrounded by razor wire and heavy defenses. In a specialized containment chamber deep underground, Lorenzo Cabot is imprisoned by his son due to an alien crown granting telekinetic powers."
    },
    "Pickman Gallery": {
        "category": "Art Gallery / Horror House",
        "threat": "High",
        "enemies": "Raiders & Pickman himself",
        "lore": "A macabre private art gallery in Boston's North End. The reclusive artist Pickman hunts raiders and paints chilling portraits using their blood. Rescuing him yields the unique bleeding blade 'Pickman's Blade'."
    },
    "Poseidon Energy": {
        "category": "Power Plant / Heavy Industry",
        "threat": "Very High",
        "enemies": "Raiders (led by Cutthroat Jack) & Assaultrons",
        "lore": "A massive coastal power generating facility owned by Poseidon Energy – a corrupt pre-war conglomerate with deep ties to the US military and the pre-war Enclave shadow government."
    },
    "Prost Bar": {
        "category": "Underground Speakeasy / Tribute Bar",
        "threat": "None",
        "enemies": "None",
        "lore": "A subterranean tavern near Boston Common that is a meticulous homage to the classic TV series 'Cheers'! The floor plan, bar layout, and clothed skeletons closely replicate Norm, Cliff, and Frasier."
    },
    "Quincy Ruins": {
        "category": "Ruined Town / Fortified Gunner Stronghold",
        "threat": "Extreme",
        "enemies": "Gunner Commanders (Clint, Tessa, Baker)",
        "lore": "Site of the infamous 'Quincy Massacre', where Minuteman defector Clint betrayed his comrades to the Gunners. The multi-level ruins are fortified with snipers, Fat Man launchers, and heavy Power Armor troops."
    },
    "Red Rocket Truck Stop": {
        "category": "Truck Stop / Workshop Settlement",
        "threat": "Low",
        "enemies": "Molerats behind building",
        "lore": "A vintage retro-futuristic service station just outside Sanctuary Hills. This is where you first meet your loyal companion Dogmeat. A secret waste disposal cave lies beneath the hill behind the station."
    },
    "Revere Satellite Array": {
        "category": "Military Satellite Relay Array",
        "threat": "Very High",
        "enemies": "Super Mutants",
        "lore": "A military communications installation featuring gigantic satellite dish antennas towering over the landscape. Occupied by Super Mutants who have positioned snipers and missile gunners inside the dish bowls."
    },
    "Salem": {
        "category": "Historic Coastal Town",
        "threat": "High",
        "enemies": "Mirelurks (Barney Rook defending)",
        "lore": "The historic seaside witch-trial town. The streets are now prowled by Mirelurks, but eccentric coastal marksman Barney Rook holds down his home from the rooftop with his customized sniper rifle 'Reba II'."
    },
    "Sanctuary Hills": {
        "category": "Pre-War Sanctuary / Player Home",
        "threat": "None",
        "enemies": "None (Player Base)",
        "lore": "Your tranquil suburban home prior to the nuclear war of 2077, where you lived with your spouse and infant son Shaun. After emerging from Vault 111, you reunite here with your loyal robotic butler Codsworth."
    },
    "Saugus Ironworks": {
        "category": "Ironworks Foundry / Pyromaniac Fortress",
        "threat": "Very High",
        "enemies": "The Forged (Flamethrower raiders led by Slag)",
        "lore": "A blazing foundry seized by 'The Forged' – a ruthless raider cult obsessed with fire and molten metal. Recruits must prove their loyalty through intense trials by fire. Houses the flaming sword Shishkebab!"
    },
    "Spectacle Island": {
        "category": "Private Island Settlement",
        "threat": "High",
        "enemies": "Mirelurk Queen & Mirelurks",
        "lore": "The largest buildable workshop territory in the Commonwealth. A private resort estate before the war. Claiming the island requires activating an acoustic sonic emitter on a beached tugboat to drive off the sea beasts."
    },
    "Sunshine Tidings Co-op": {
        "category": "Co-op Farm / Commune Settlement",
        "threat": "Low",
        "enemies": "Feral Ghouls (Before clearing)",
        "lore": "A former rural farming commune. The tranquil hippie Protectron 'Professor Goodfeels' patrols the grounds, peacefully greeting wastelanders with 'Far out!' and 'Groovy, man!'"
    },
    "The Castle": {
        "category": "Star Fort / Minutemen Central HQ",
        "threat": "High (Mirelurk Queen)",
        "enemies": "Mirelurks (Before clearing)",
        "lore": "Fort Independence – a historic five-pointed granite bastion dating back to 1634. The legendary central headquarters of the Minutemen until a cataclysmic attack by a colossal sea beast broke the garrison in 2040."
    },
    "The Dig": {
        "category": "Underground Heist Tunnel",
        "threat": "Moderate",
        "enemies": "Molerats & Eyebots",
        "lore": "An illicit subterranean excavation organized by Bobbi No-Nose beneath the streets of Goodneighbor, aiming to drill directly into Mayor McDonough's secret vault in Diamond City."
    },
    "The Prydwen": {
        "category": "Brotherhood Command Airship",
        "threat": "Neutral / High",
        "enemies": "Brotherhood of Steel (Elder Maxson)",
        "lore": "A 40,000-ton nuclear-powered airship constructed by the Brotherhood of Steel from the remnants of the Enclave's Adams Air Force Base. Looms over Boston Airport as a flying flagship and military headquarters."
    },
    "Thicket Excavations": {
        "category": "Flooded Stone Quarry",
        "threat": "Variable",
        "enemies": "Mirelurks / Raiders (Sully Mathis)",
        "lore": "A massive flooded quarry. Entrepreneur Sully Mathis requests assistance repairing the water drainage pump. Returning after draining reveals Sully was a raider boss who fortified the drained basin as an armed camp!"
    },
    "Trinity Tower": {
        "category": "Broadcast Skyscraper",
        "threat": "Extreme",
        "enemies": "Super Mutants (Fist and gang)",
        "lore": "The tallest skyscraper in the Commonwealth. At the summit, Super Mutants hold radio actor Rex Goodman and the Shakespeare-reciting mutant Strong in a cage while broadcasting Macbeth monologues across Boston."
    },
    "USS Constitution": {
        "category": "Historic Naval Frigate",
        "threat": "Low (Friendly)",
        "enemies": "Robot Crew (Captain Ironsides)",
        "lore": "'Old Ironsides' – the world's oldest commissioned naval vessel afloat. Its crew of patriotic robots installed auxiliary rocket boosters on the wooden hull to fly to the Atlantic, only to crash atop a bank building!"
    },
    "Vault 111": {
        "category": "Vault-Tec Cryo Facility / Player Origin",
        "threat": "Low",
        "enemies": "Radroaches",
        "lore": "Your home shelter where Sanctuary residents were placed into suspended animation under the pretense of a routine drill. You awaken as the Sole Survivor after Conrad Kellogg assassinates your spouse and kidnaps Shaun."
    },
    "Vault 81": {
        "category": "Operational Vault Society",
        "threat": "Low (Civilized Society)",
        "enemies": "Infected Molerats in secret wing",
        "lore": "One of the few Vault-Tec facilities that succeeded without catastrophe. The first Overseer sabotaged the secret research wing to prevent residents from being infected with engineered pathogens. Home to Curie!"
    },
    "Vault 95": {
        "category": "Vault-Tec Social Experiment",
        "threat": "Very High",
        "enemies": "Gunners",
        "lore": "A rehabilitation vault for individuals struggling with chemical dependency. After five years of sobriety, an automated Vault-Tec mechanism unsealed a massive stockpile of chems to observe the relapse, ending in tragedy."
    },
    "Vault 114": {
        "category": "Unfinished Vault Facility",
        "threat": "Moderate",
        "enemies": "Trigermen (Skinny Malone)",
        "lore": "An incomplete vault hidden inside Park Street subway station. Designed to force Boston's wealthiest political elites to live in squalor under a completely incompetent Overseer. Where detective Nick Valentine is held captive."
    },
    "Walden Pond": {
        "category": "Nature Reserve / Historic Pond",
        "threat": "Moderate",
        "enemies": "Raiders (Whiplash & Walter)",
        "lore": "The famous pond where philosopher Henry David Thoreau lived and penned his masterpiece. The gift shop contains an audio tour holotape, while the drainage cave beneath conceals raiders and the unique wrench Big Jim."
    },
    "Warwick Homestead": {
        "category": "Water Treatment Plant / Synth Farm",
        "threat": "Low",
        "enemies": "Super Mutants nearby",
        "lore": "A pre-war sewage treatment plant converted into a fertile agricultural homestead. Family patriarch Roger Warwick was replaced by an Institute synth to conduct confidential bioscience crop experiments."
    },
    "Wicked Shipping Fleet Lockup": {
        "category": "Corporate Shipping Fleet Terminal",
        "threat": "Moderate",
        "enemies": "Feral Ghouls",
        "lore": "The primary operations depot for Wicked Shipping. The master cargo key found in the office opens locked Wicked Shipping trucks scattered across the entire Commonwealth, each containing arms and ammunition."
    },
    "Wreck of the USS Riptide": {
        "category": "Grounded Cargo Wreck / Bridge",
        "threat": "Moderate",
        "enemies": "Raiders",
        "lore": "A grounded cargo vessel wedged beneath a collapsed bridge over the Charles River. Raiders have constructed catwalks across the superstructure to control passage along the waterway."
    },
    "Mass Fusion Containment Shed": {
        "category": "Industrial / Radioactive Containment",
        "threat": "Moderate to High",
        "enemies": "Feral Ghouls & Glowing Ones",
        "lore": "A remote radioactive waste storage facility north of Medford Memorial Hospital. Mass Fusion terminals inside reveal secret illegal nuclear dumping prior to the Great War; packs of glowing feral ghouls now haunt the contaminated concrete shed."
    },
    "Taffington Boathouse": {
        "category": "Lakeside Boathouse / Settlement",
        "threat": "Low to Moderate",
        "enemies": "Bloodbugs (Before clearing)",
        "lore": "A storm-weathered boathouse and rustic waterside dwelling perched along the Mystic River. Claiming its workshop yields direct water access for purifying plants after clearing out the giant Bloodbug infestation."
    },
    "Parsons Creamery": {
        "category": "Industrial / Dairy Plant",
        "threat": "Moderate",
        "enemies": "Feral Ghouls & Radroaches",
        "lore": "A derelict pre-war dairy bottling facility tucked in the hills near Lynn Woods and Parsons State Insane Asylum. Corroded bottling lines and storage rooms hold salvageable aluminum, glassware, and abandoned supply crates."
    },
    "Electrical Hobbyist's Club": {
        "category": "Underground Workshop / Ruin",
        "threat": "Moderate",
        "enemies": "Protectrons, Radscorpions & Turrets",
        "lore": "Beneath a collapsed residential cottage lies the basement hideout of a pre-war robotics and electronics club, complete with improvised Tesla arc defenses, workbenches, and vintage spare parts."
    },
    "Cambridge Warehouse": {
        "category": "Urban Industrial Warehouse",
        "threat": "Moderate",
        "enemies": "Super Mutants or Raiders",
        "lore": "A fortified brick logistics depot in Cambridge filled with shipping crates, industrial shelving, and pre-war freight. Frequently contested by scavenger bands and Super Mutant patrols."
    },
    "O'Neill Family Manufacturing": {
        "category": "Industrial / Manufacturing Plant",
        "threat": "Moderate to High",
        "enemies": "Raiders & Guard Dogs",
        "lore": "A rugged family-owned manufacturing plant deep in the southern reaches of the Commonwealth. Inside the sheet-metal bays, heavy presses and catwalks offer scrap metal, tools, and fortified sniper positions."
    },
    "Capsized Factory": {
        "category": "Flooded Industrial Ruin",
        "threat": "High",
        "enemies": "Mirelurks & Feral Ghouls",
        "lore": "A sunken pre-war factory near the edge of the Glowing Sea whose foundations buckled into stagnant, irradiated marshwater. Hazardous pools surround its tilted assembly bays."
    },
    "Fort Hagen Filling Station": {
        "category": "Roadside Service Station",
        "threat": "Low",
        "enemies": "Radroaches & Mole Rats",
        "lore": "A weathered Red Rocket filling station standing beside the highway approach to Fort Hagen. Its service bay shelters basic crafting stations and pre-war road supplies."
    },
    "Fort Hagen Satellite Array": {
        "category": "Satellite Relay / Rust Devils Outpost",
        "threat": "High",
        "enemies": "Rust Devils & Modified Robots",
        "lore": "An array of parabolic radar dishes adjacent to the Fort Hagen bunker complex. Heavily fortified by the Rust Devils raider gang and their salvaged, razor-armed Automatron robots."
    },
    "Cave": {
        "category": "Natural Cavern / Glowing Sea",
        "threat": "High",
        "enemies": "Radscorpions / Deathclaws",
        "lore": "A deep limestone fissure sheltered beneath the blasted rock of the southwestern Commonwealth, offering brief cover from radiation storms—provided the local apex predators are cleared first."
    },
    "Rocky Cave": {
        "category": "Natural Cavern / Virgil's Refuge",
        "threat": "High (Glowing Sea)",
        "enemies": "Protected by Automated Turrets (Dr. Brian Virgil)",
        "lore": "An isolated cavern deep within the Glowing Sea guarded by laser tripwires and ceiling turrets. Serves as the secret laboratory where former Institute scientist Dr. Brian Virgil seeks to cure himself of FEV."
    },
    "Croup Manor": {
        "category": "Coastal Estate / Settlement",
        "threat": "Moderate",
        "enemies": "Feral Ghouls (Before clearing)",
        "lore": "An opulent pre-war cliffside mansion overlooking Nahant Bay. Terminal logs inside chronicle the tragic demise of the Croup family after one member succumbed to ghoulification and locked his relatives in the basement."
    },
    "Kingsport Lighthouse": {
        "category": "Coastal Lighthouse / Settlement",
        "threat": "Moderate to High",
        "enemies": "Children of Atom (Before clearing)",
        "lore": "A historic coastal beacon towering above the Atlantic surf, complete with a boathouse, pier, and Keeper's cottage. Seized by Children of Atom zealots worshipping the Glowing One trapped in the lantern room."
    },
    "Murkwater Construction Site": {
        "category": "Swamp Settlement / Ruin",
        "threat": "Very High (Mirelurk Queen)",
        "enemies": "Mirelurk Queen & Mirelurks (Before clearing)",
        "lore": "A waterlogged housing construction site in the southern marshes where abandoned diggers sink into black mud. Claiming this remote workshop requires surviving an ambush by an enraged Mirelurk Queen."
    },
    "Coastal Cottage": {
        "category": "Cliffside Homestead / Settlement",
        "threat": "Moderate",
        "enemies": "Mirelurks & Deathclaw nearby",
        "lore": "A wind-battered hillside cottage perched above the northeastern coastal road with a deep sinkhole cave beside the ruined house. Claimable for the Minutemen once cleared."
    },
    "West Everett Estates": {
        "category": "Ruined Suburb / Super Mutant Camp",
        "threat": "High",
        "enemies": "Super Mutants",
        "lore": "A fortified cul-de-sac of suburban homes turned into an armored Super Mutant stronghold under Hammer. Holotapes scattered around the neighborhood tell the heartbreaking story of the Tourtellotte family's survival after the bombs fell."
    },
    "Fairline Hill Estates": {
        "category": "Overrun Residential Cul-de-Sac",
        "threat": "High",
        "enemies": "Yao Guai",
        "lore": "An affluent pre-war cul-de-sac ringed by brick colonials and white picket fences, now eerily silent save for territorial Yao Guai bears prowling the overgrown lawns."
    },
    "Somerville Place": {
        "category": "Southern Settlement / Farm",
        "threat": "Low (Friendly)",
        "enemies": "Friendly Settlers",
        "lore": "One of the southernmost farmsteads in the Commonwealth, overlooking the misty border of the Glowing Sea. A lone father and his two children scratch out a living farming mutfruit among the pines."
    },
    "Tenpines Bluff": {
        "category": "Hilltop Settlement / Farm",
        "threat": "Low (Friendly)",
        "enemies": "Friendly Settlers",
        "lore": "A windswept ridge-top settlement overlooking the northern rail tracks. Often the very first fledgling farmstead requesting Minutemen protection from nearby raiders."
    },
    "Nordhagen Beach": {
        "category": "Beachfront Settlement / Farm",
        "threat": "Low (Friendly)",
        "enemies": "Friendly Settlers / Mirelurks nearby",
        "lore": "A sandy spit facing Boston Airport across the harbor channel. A resilient family tending tatos and razorgrain beside the surf makes it an ideal waterfront artillery outpost."
    },
    "Greentop Nursery": {
        "category": "Greenhouse Settlement / Farm",
        "threat": "Low (Friendly)",
        "enemies": "Friendly Settlers",
        "lore": "An agricultural settlement centered around a large glass conservatory filled with flourishing mutfruit trees, sheltering hardy farmers north of Medford."
    },
    "County Crossing": {
        "category": "Crossroads Settlement / Farm",
        "threat": "Low (Friendly)",
        "enemies": "Friendly Settlers",
        "lore": "A humble roadside shack and mutfruit patch standing at a busy northern caravan crossroads near the National Guard Training Yard."
    },
    "Outpost Zimonja": {
        "category": "Northern Relay Outpost / Settlement",
        "threat": "Moderate",
        "enemies": "Raiders (Boomer in Power Armor)",
        "lore": "A fortified radio mast perched at the northern edge of the Commonwealth. Raider commander Boomer patrols the perimeter in makeshift Power Armor armed with a Fat Man launcher."
    },
    "Jamaica Plain": {
        "category": "Town Ruins / Settlement & Vault",
        "threat": "Moderate to High",
        "enemies": "Feral Ghouls",
        "lore": "A historic Boston suburb swarming with feral ghouls. Beneath the fortified Town Hall, Mayor John's famously overhyped 'Treasures of Jamaica Plain' time capsule awaits behind a corridor of laser tripwires."
    },
    "University Point": {
        "category": "Destroyed Settlement / Synth Ruins",
        "threat": "High",
        "enemies": "Synths",
        "lore": "Once a thriving trading town built in pre-war university halls, wiped out completely by Institute Synths seeking lost reactor research data. The Credit Union basement hides the Mayor's secret laser vault."
    },
    "Hardware Town": {
        "category": "Hardware Store / Raider Ambush",
        "threat": "Moderate",
        "enemies": "Raiders",
        "lore": "A pre-war home-improvement store near Diamond City where raiders lure unsuspecting travelers indoors with false cries for help. Famous for storing cans of green paint needed for Diamond City's wall."
    },
    "Harbormaster Hotel": {
        "category": "Waterfront Hotel / Skybridge",
        "threat": "High",
        "enemies": "Super Mutants & Raiders",
        "lore": "A once-upscale boutique hotel overlooking Boston Harbor whose rear exterior lifts ascend to a fortified rooftop sniper terrace and steamer trunk."
    },
    "Federal Ration Stockpile": {
        "category": "Subterranean Bunker / Raider Stronghold",
        "threat": "High",
        "enemies": "Raiders (led by Red Tourette)",
        "lore": "A massive pre-war federal food reserve accessed through Lonely Chapel or a wooded loading yard. Red Tourette's raider gang hoards canned goods here while feuding over her kidnapped sister Lily."
    },
    "Federal Supply Cache 84NE": {
        "category": "Underground Military Bunker",
        "threat": "High",
        "enemies": "Protectrons / Assaultron",
        "lore": "A concealed emergency government cache tucked inside a fortified hillock near the Glowing Sea, guarded by pre-war security automatons protecting bottled water and combat gear."
    },
    "Recon Bunker Theta": {
        "category": "Brotherhood Recon Bunker",
        "threat": "Moderate (Friendly to BoS)",
        "enemies": "Automated Turrets / Paladin Brandis",
        "lore": "A secluded subterranean Brotherhood of Steel shelter at the northern frontier where lone survivor Paladin Brandis retreated after the ambush of Squad Artemis during 'The Lost Patrol'."
    },
    "Listening Post Bravo": {
        "category": "Classified Intelligence Bunker",
        "threat": "High",
        "enemies": "Automated Defense Turrets & Robots",
        "lore": "A covert pre-war U.S. military signals bunker etched into the snowy northern cliffs. Its lower elevator shafts become the final refuge during the Brotherhood quest 'Blind Betrayal'."
    },
    "Sentinel Site": {
        "category": "Nuclear Missile Silo / Glowing Sea",
        "threat": "Extreme",
        "enemies": "Children of Atom & Feral Ghouls",
        "lore": "A colossal concrete pyramid rising above the irradiated wastes of the Glowing Sea. Deep underground chambers still house pre-war Mark 28 tactical nuclear warheads sought in the endgame."
    },
    "Decayed Reactor Site": {
        "category": "Irradiated Nuclear Facility",
        "threat": "Extreme (Heavy Radiation)",
        "enemies": "Deathclaw & Glowing Ones",
        "lore": "A cracked, heavily irradiated concrete reactor dome in the Glowing Sea leaking lethal ambient radiation. Treasure hunters brave the rads for its Fusion Core stash and high-level chest."
    },
    "Skylanes Flight 1981": {
        "category": "Airliner Crash Site",
        "threat": "Moderate",
        "enemies": "Super Mutants / Radscorpions",
        "lore": "The torn fuselage of a pre-war commercial airliner strewn across a northern hillside. Beneath the fractured cockpit lies an illicit smuggling compartment packed with weapons, pre-war cash, and chems."
    },
    "Skylanes Flight 1665": {
        "category": "Airliner Crash Site / Glowing Sea",
        "threat": "Extreme",
        "enemies": "Stingwings & Radscorpions",
        "lore": "The shattered wreckage of a jumbo jet resting half-buried in the nuclear ash of the Glowing Sea. Its black box and hidden smugglers' hold lie buried amid toxic craters."
    },
    "Vertibird Wreckage": {
        "category": "Downed Military Aircraft",
        "threat": "High (Glowing Sea)",
        "enemies": "Deathclaws & Radscorpions",
        "lore": "A pre-war military Vertibird brought down by the Great War's electromagnetic pulse. A suit of leveled Power Armor often stands nearby beside the torn rotor blades."
    },
    "Mass Bay Medical Center": {
        "category": "High-Rise Hospital / Gunner Fortress",
        "threat": "Very High",
        "enemies": "Gunners & Security Robots",
        "lore": "A sprawling downtown Boston medical tower occupied by heavily armed Gunner mercenaries. Express elevators scale the atrium toward a rooftop helipad and operating suites."
    },
    "Sandy Coves Convalescent Home": {
        "category": "Coastal Retirement Home",
        "threat": "Low (Robots) / Synths later",
        "enemies": "Friendly Mr. Handys (or Synths)",
        "lore": "An orderly waterfront retirement home in Salem still tended by dutiful pre-war Mr. Handy nurses, unaware their elderly residents perished two centuries ago."
    },
    "D.B. Technical High School": {
        "category": "Technical School / Raider Arena",
        "threat": "High",
        "enemies": "Raiders (led by Bosco)",
        "lore": "A sprawling South Boston vocational high school ruled by the deranged raider leader Bosco, who wears a bear mascot head while losing his mind to rabies after hoarding the school's hallways."
    },
    "Shaw High School": {
        "category": "High School / Super Mutant Fort",
        "threat": "High",
        "enemies": "Super Mutants",
        "lore": "A pre-war high school southwest of Diamond City fortified by Super Mutants. Before the war, students and teachers traded Mentats inside an illicit locker-room drug ring."
    },
    "Suffolk County Charter School": {
        "category": "Charter School / Pink Ghoul Ruins",
        "threat": "Moderate to High",
        "enemies": "Feral Ghouls (Pink Paste)",
        "lore": "A pre-war public charter school tainted by the bizarre 'Food Paste' government nutrition experiment, leaving feral ghouls stained bright Pepto-pink across its flooded halls."
    },
    "East Boston Preparatory School": {
        "category": "Prep School / Raider Camp",
        "threat": "Moderate",
        "enemies": "Raiders",
        "lore": "An urban preparatory academy fortified by raiders overlooking East Boston. Terminal logs reveal how pre-war students tampered with academic grades and military recruitment quotas."
    },
    "Malden Middle School": {
        "category": "School / Vault 75 Surface Ruin",
        "threat": "High",
        "enemies": "Gunners",
        "lore": "A ruined suburban schoolhouse whose subterranean basement conceals the armored blast door leading directly into the eugenics experiment of Vault 75."
    },
    "South Boston High School": {
        "category": "Urban School / Raider Turf",
        "threat": "Moderate to High",
        "enemies": "Raiders",
        "lore": "A brick South Boston schoolhouse standing near the waterfront tunnels, offering chalkboard classrooms, trophies, and multi-story fire escapes."
    },
    "Forest Grove Marsh": {
        "category": "Flooded Town / Swamp Ruins",
        "threat": "Moderate",
        "enemies": "Feral Ghouls & Mirelurks",
        "lore": "A drowned suburban town south of Relay Tower 0BB-915 whose wooden roofs barely jut above the brackish water, hiding submerged interiors and feral ghouls."
    },
    "Cutler Bend": {
        "category": "Marsh Wreckage / Swamp Crossing",
        "threat": "High",
        "enemies": "Mirelurks & Bloodbugs",
        "lore": "A flooded bend along the western river lined with capsized barges and wooden boardwalks crawling with Mirelurks."
    },
    "Wreck of the FMS Northern Star": {
        "category": "Stranded Cargo Shipwreck",
        "threat": "High",
        "enemies": "Norwegian Ghoul Raiders",
        "lore": "A massive ocean freighter driven ashore in 2077 whose surviving Norwegian crew mutated into ghouls, still calling out plaintively in Norwegian to intruders boarding their hull."
    },
    "Yangtze": {
        "category": "Submarine / Glowing Reactor",
        "threat": "Moderate (Friendly Captain)",
        "enemies": "Feral Crew (Captain Zao is peaceful)",
        "lore": "A stranded Chinese ballistic missile submarine anchored silently in Boston Harbor under the solitary command of Captain Zao, a pre-war ghoul seeking to repair his leaky nuclear drive."
    },
    "Old Gullet Sinkhole": {
        "category": "Flooded Sinkhole / Subterranean Cavern",
        "threat": "Very High (Deathclaw)",
        "enemies": "Deathclaw & Radroaches",
        "lore": "A massive collapsed earth pit near Medford that plunges into a subterranean river tunnel—home to a territorial Deathclaw lurking beside submerged loot."
    },
    "Vault 75": {
        "category": "Vault-Tec Combat Experiment",
        "threat": "High",
        "enemies": "Gunners",
        "lore": "Built underneath Malden Middle School to harvest athletic 'superior genes' from schoolchildren through ruthless training simulations. Now heavily garrisoned by Gunner mercenaries."
    },
    "Vault 81 Atrium": {
        "category": "Operational Vault / Town Entrance",
        "threat": "Low (Friendly)",
        "enemies": "Vault Security & Residents",
        "lore": "The main subterranean entrance cavern and commercial atrium of Vault 81, bustling with merchants, technicians, and trading caravans."
    },
    "Diamond City Market": {
        "category": "Commonwealth Capital Marketplace",
        "threat": "Low (Safe Haven)",
        "enemies": "Diamond City Security (Friendly)",
        "lore": "The bustling commercial heart of Fenway Park—packed with armorers, weaponsmiths, Power Noodles, doctors, and informants surrounding the baseball diamond."
    },
    "Home Plate": {
        "category": "Player Home / Diamond City",
        "threat": "Low (Safe Haven)",
        "enemies": "Friendly Citizens",
        "lore": "A private customizable workshop residence located beside the Diamond City Market dugout, purchasable from Mayor McDonough's secretary Geneva."
    },
    "Railroad HQ": {
        "category": "Secret Underground Base",
        "threat": "Low (Friendly)",
        "enemies": "Railroad Agents (Desdemona, Tinker Tom, Deacon)",
        "lore": "The hidden subterranean operations center beneath Old North Church where The Railroad coordinates safe-passage networks for escaped Institute synths."
    },
    "The Institute": {
        "category": "Subterranean Scientific Enclave",
        "threat": "Variable (Story Faction)",
        "enemies": "Synth Troopers & Scientists",
        "lore": "Hidden deep beneath the ruins of the Commonwealth Institute of Technology, this gleaming underground utopia represents pre-war science isolated from the surface wasteland."
    },
    "Mass Pike Tunnel East": {
        "category": "Subterranean Highway Tunnel",
        "threat": "High",
        "enemies": "Feral Ghouls & Glowing Ones",
        "lore": "The eastern portal into a cavernous section of the Massachusetts Turnpike collapsed underground, haunted by dense packs of feral ghouls and rusted pre-war commuter wrecks."
    },
    "Mass Pike Tunnel West": {
        "category": "Subterranean Highway Tunnel",
        "threat": "High",
        "enemies": "Feral Ghouls & Glowing Ones",
        "lore": "The western portal of the ruined Mass Pike highway tunnel, linking underground passages filled with wrecked boxcars, toxic puddles, and ghoul nests."
    },
    "Mass Pike Interchange": {
        "category": "Elevated Highway / Gunner Bastion",
        "threat": "Extreme",
        "enemies": "Gunners & Assaultrons",
        "lore": "A towering elevated freeway intersection crowned by a fortified Gunner camp with Power Armor commanders, heavy turrets, and sweeping sniper sightlines."
    },
    "Weston Water Treatment Plant": {
        "category": "Municipal Waterworks",
        "threat": "High",
        "enemies": "Super Mutants & Mirelurks",
        "lore": "A pre-war pumping and filtration plant vital to restoring clean irrigation water to Graygarden's greenhouse robots once its flooded turbine halls are drained."
    },
    "The Gwinnett Restaurant": {
        "category": "Waterfront Pub / Brewery Access",
        "threat": "Moderate",
        "enemies": "Super Mutants / Mirelurks",
        "lore": "A cozy South Boston taproom and patio restaurant connected directly to the adjacent Gwinnett Brewery production vats."
    },
    "The Shamrock Taphouse": {
        "category": "Historic Waterfront Pub",
        "threat": "Moderate",
        "enemies": "Raiders",
        "lore": "An authentic Boston Irish tavern near the docks housing the quirky brewing Protectron 'Drinkin' Buddy' down in its basement fermentation cellar."
    },
    "Factory": {
        "category": "South Boston Industrial Ruin",
        "threat": "Moderate",
        "enemies": "Ghouls / Scavengers",
        "lore": "A weathered brick manufacturing building in South Boston packed with workbench salvage, chemical drums, and derelict machinery."
    },
    "Decrepit Factory": {
        "category": "Borderland Industrial Plant",
        "threat": "High (Glowing Sea Edge)",
        "enemies": "Feral Ghouls & Radscorpions",
        "lore": "A crumbling concrete industrial ruin near the edge of the Glowing Sea whose collapsed catwalks overlook pools of toxic sludge."
    },
    "Wilson Atomatoys Factory": {
        "category": "Toy Manufacturing Plant",
        "threat": "High",
        "enemies": "Super Mutants",
        "lore": "The primary production plant for Buttercup mechanical toy ponies—now occupied by Super Mutants surrounded by half-assembled Giddyup Buttercup torsos."
    },
    "Wilson Atomatoys Corporate HQ": {
        "category": "Corporate Toymakers' HQ",
        "threat": "High",
        "enemies": "Super Mutants",
        "lore": "The downtown administrative headquarters of Wilson Atomatoys, where internal memos from lead designer Arlen Glass are stored alongside pre-war prototypes."
    },
    "General Atomics Factory": {
        "category": "Robotics Manufacturing Plant",
        "threat": "High",
        "enemies": "Protectrons, Mr. Handys & Assaultrons",
        "lore": "The sprawling South Boston assembly plant where domestic Mr. Handy and military Gutsy units were manufactured, complete with live quality-assurance test rooms."
    },
    "Poseiden Energy Turbine #18-F": {
        "category": "Power Substation / Turbine Hall",
        "threat": "Moderate to High",
        "enemies": "Feral Ghouls & Mirelurks",
        "lore": "A pre-war hydroelectric substation along the northern waterways whose elevated catwalks house operational switches, turbines, and repair lockers."
    },
    "Poseidon Reservoir": {
        "category": "Municipal Reservoir / Utility",
        "threat": "Moderate",
        "enemies": "Mirelurks & Raiders",
        "lore": "A large pre-war water containment facility surrounded by chain-link fencing and pump houses patrolling the western valley."
    },
    "Hugo's Hole": {
        "category": "Trapped Quarry Shelter",
        "threat": "High",
        "enemies": "Irradiated Traps & Mines",
        "lore": "A perilous rocky pit and narrow cave hideout laced with improvised mines and pressure plates left behind by a paranoid pre-war scavenger named Hugo."
    },
    "Mass Fusion Disposal Site": {
        "category": "Radioactive Waste Dump",
        "threat": "Very High",
        "enemies": "Deathclaw & Glowing Ones",
        "lore": "A heavily contaminated open-air dumping ground covered in leaking yellow nuclear waste barrels, emitting fierce radiation spikes near the Glowing Sea."
    },
    "Mass Fusion Executive Suite": {
        "category": "Skyscraper Rooftop / Penthouse",
        "threat": "Very High",
        "enemies": "Gunners / Brotherhood / Synths",
        "lore": "The glass-walled corporate penthouse and rooftop Vertibird landing pad perched atop the towering Mass Fusion skyscraper in downtown Boston."
    },
    "Gorski Cabin": {
        "category": "Secluded Cabin / Underground Bunker",
        "threat": "Moderate",
        "enemies": "Feral Ghouls (Wayne Gorski)",
        "lore": "A modest timber cabin hiding a secret basement shelter beneath the floorboards, where paranoid survivalist Wayne Gorski assembled mini-nuke components."
    },
    "Ranger Cabin": {
        "category": "Forest Ranger Outpost",
        "threat": "Low",
        "enemies": "Bloatflies & Stingwings",
        "lore": "A quiet pre-war park ranger cabin nestled in the pines south of Sanctuary Hills, holding a heartbreaking farewell holotape on its shelf."
    },
    "Robotics Disposal Ground": {
        "category": "Military Scrapyard",
        "threat": "Low (Sentry Bot can be activated)",
        "enemies": "Molerats & Dormant Sentry Bot",
        "lore": "A fenced scrapyard east of Sanctuary where a dormant U.S. Army Prototype Sentry Bot sits beside old car hulks, a terminal, and an abandoned Fat Man."
    },
    "Lexington": {
        "category": "Ruined Suburban Town",
        "threat": "High",
        "enemies": "Feral Ghouls & Power-Armored Raiders",
        "lore": "A bombed-out commuter town anchored by the Corvega plant and Super Duper Mart, famously prowled by a Raider wielding a Fat Man on the elevated pedestrian skybridge."
    },
    "Concord": {
        "category": "Historic Colonial Town",
        "threat": "Moderate",
        "enemies": "Raiders & Deathclaw in early game",
        "lore": "A historic Revolutionary War town where Preston Garvey's stranded Minutemen make their stand inside the Museum of Freedom."
    },
    "Quincy Quarries": {
        "category": "Raider Quarry & Vault 88 Portal",
        "threat": "High",
        "enemies": "Raiders",
        "lore": "A deep rocky limestone quarry southeast of Quincy filled with Raider shacks. An excavated railway tunnel at the bottom leads straight into Vault 88."
    },
    "Swan's Pond": {
        "category": "Irradiated Park Pond",
        "threat": "Extreme (Swan!)",
        "enemies": "Swan (Super Mutant Behemoth)",
        "lore": "The serene-looking swan boat lagoon in Boston Common—actually the resting lair of Edgar Swann, an ancient Super Mutant Behemoth draped in swan-boat armor."
    },
    "Tucker Memorial Bridge": {
        "category": "Rigged Highway Bridge",
        "threat": "Moderate",
        "enemies": "Automated Mines & Propane Traps",
        "lore": "A pre-war river crossing packed with abandoned cars, tripwires, and chained gas canisters rigged by ingenious scavengers."
    },
    "Boston Police Rationing Site": {
        "category": "Quarantine Relief Checkpoint",
        "threat": "High",
        "enemies": "Feral Ghouls & Radroaches",
        "lore": "A pre-war martial-law food distribution yard lined with military trailers and barricades where desperate Boston residents once queued for emergency rations."
    },
    "Starlight Drive In": {
        "category": "Drive-In Theater / Settlement",
        "threat": "Low (Rad barrel hazard in puddle)",
        "enemies": "Molerats (Before clearing)",
        "lore": "An expansive concrete drive-in movie lot with a towering projection screen and central irradiated pool. One of the flattest, most versatile Minutemen settlements."
    }
}

# Creation Engine MapMarker type defaults verified against Fallout 4 ESM markers
TYPE_DEFAULTS = {
    0: ("Natural Cave / Cavern", "High", "Cave Creatures / Radscorpions", "A subterranean limestone cavern beneath the wasteland surface."),
    1: ("Town Ruins / Apartment Block", "Moderate", "Raiders & Feral Ghouls", "Multi-story residential ruins offering street-level cover and scavengeable interiors."),
    2: ("Major Walled Settlement", "Low", "Settlement Security", "A major fortified Commonwealth trading settlement."),
    3: ("Homestead / Outpost", "Low to Moderate", "Raiders / Wildlife", "A modest pre-war cabin or makeshift wasteland outpost."),
    4: ("Industrial / Warehouse Facility", "Moderate", "Raiders / Ghouls / Robots", "A pre-war industrial warehouse, utility shed, or commercial workshop."),
    5: ("Historic / Civic Landmark", "Moderate", "Super Mutants / Raiders", "A pre-war civic hall or historic Boston landmark bearing colonial heritage."),
    6: ("Metro / Subway Station", "High", "Feral Ghouls & Raiders", "An underground MBTA transit station whose platforms and service tunnels shelter salvage and ambushers."),
    7: ("Military Installation / Fort", "High", "Gunners / Super Mutants / Robots", "A fortified pre-war U.S. military outpost or checkpoint."),
    8: ("Park / Public Grounds", "Moderate", "Super Mutants & Wildlife", "Open parkland or recreational grounds amidst the Boston ruins."),
    9: ("Urban Ruins / Business District", "Moderate", "Super Mutants & Raiders", "A ruined city block lined with brick storefronts, offices, and rooftop sniper perches."),
    10: ("Town Ruins / Coastal Building", "Moderate", "Feral Ghouls & Raiders", "A pre-war neighborhood or waterside structure scarred by the Great War."),
    11: ("Urban Building / Commercial Block", "Moderate", "Raiders & Ghouls", "A weathered Boston commercial building or urban brownstone with scavengeable rooms."),
    12: ("Settlement / Town", "Low", "Settlers", "A habitable Commonwealth settlement site."),
    13: ("Ruins / Encampment", "Moderate", "Raiders / Local Fauna", "A strategic wasteland crossing or ruined complex claimed by local factions."),
    14: ("Sewer / Drainage System", "High", "Mirelurks & Feral Ghouls", "Dark underground storm drains and maintenance catwalks beneath Boston."),
    15: ("Vault Facility", "Moderate", "Security Robots / Residents", "A subterranean Vault-Tec bunker protected by heavy blast doors."),
    16: ("Airfield / Crash Site", "Moderate to High", "Scavengers / Wildlife", "Aircraft wreckage or aviation facilities dating back to the 2077 detonations."),
    17: ("Caravan Hub / Monument", "Low", "Caravans & Guards", "A historic monument serving as a crossroads for Commonwealth traders."),
    18: ("Park / Trailer Estate", "Moderate", "Feral Ghouls / Wildlife", "A suburban recreational park or mobile-home estate reclaimed by the wasteland."),
    19: ("Bridge / Highway Crossing", "Moderate", "Raiders / Wildlife", "A damaged concrete overpass or river bridge choked with rusted pre-war vehicles."),
    20: ("Church / Shrine", "Moderate", "Feral Ghouls", "A weathered house of worship where pews lie splintered amidst silent crypts."),
    22: ("Historic Clocktower / Skyscraper", "Moderate", "Raiders / Super Mutants", "A towering civic landmark rising above downtown Boston."),
    23: ("Drive-In Theater", "Low", "Wildlife", "An open pre-war outdoor cinema lot suitable for fortification."),
    24: ("Highway Overpass Outpost", "High", "Gunners / Raiders", "An elevated stretch of interstate highway fortified with scrap barricades."),
    25: ("Historic Meeting Hall", "High", "Super Mutants", "A colonial marketplace and meeting hall in old downtown Boston."),
    26: ("Farm / Agricultural Settlement", "Low", "Farmers", "Cultivated soil where settlers grow mutfruit, tatos, and corn."),
    27: ("Filling Station / Roadside Garage", "Low", "Mole Rats / Wildlife", "A pre-war Red Rocket or roadside service station with workshop salvage."),
    28: ("Memorial Park", "Moderate", "Robots / Wildlife", "A pre-war public park commemorating Massachusetts history."),
    29: ("Independent City / Haven", "Low", "Neighborhood Watch", "An independent urban haven built inside fortified Boston alleys."),
    30: ("Cemetery / Burial Ground", "Moderate", "Feral Ghouls", "An overgrown burial ground marked by weathered headstones and quiet crypts."),
    31: ("Hospital / Medical Facility", "High", "Super Mutants / Gunners / Ghouls", "A pre-war healthcare center or medical lab housing chems, surgical supplies, and terminals."),
    32: ("Municipal Utility / Facility", "High", "Super Mutants / Ghouls", "A pre-war waterworks, brewery, or energy facility packed with heavy piping and pumps."),
    33: ("Industrial Complex / Factory", "High", "Super Mutants / Raiders / Robots", "A heavy manufacturing plant lined with smokestacks, machinery halls, and loading bays."),
    34: ("Research Facility", "Variable", "Synths & Scientists", "An advanced scientific complex closed off from the surface wasteland."),
    35: ("Industrial / Waterfront Facility", "Moderate to High", "Mirelurks / Raiders", "A riverside or coastal industrial facility containing heavy machinery and shipping bays."),
    36: ("Salvage Yard / Auto Wreckers", "Moderate", "Super Mutants / Mole Rats", "A sprawling junkyard stacked with rusted cars, scrap steel, and pre-war mechanical parts."),
    38: ("Harbor / Marina / Waterfront", "Moderate", "Mirelurks & Raiders", "A coastal pier, marina, or seawall overlooking Massachusetts Bay."),
    39: ("Reservoir / Marsh / Lake", "Moderate", "Mirelurks & Bloodbugs", "An inland pond, marsh, or municipal reservoir frequented by amphibious wasteland wildlife."),
    40: ("Stone Quarry / Excavation", "High", "Raiders / Mirelurks", "A terraced rock quarry carved deep into the bedrock."),
    41: ("Radioactive Crater / Hazard", "Very High", "Feral Ghouls & Radscorpions", "An irradiated blast crater or hazardous waste site emitting dangerous radiation."),
    42: ("Radio Tower / Relay Station", "Moderate", "Wildlife / Raiders", "A communications mast capable of boosting distress beacons across the wasteland."),
    43: ("Historic Museum", "High", "Apex Predators", "A pre-war museum whose dusty exhibits conceal serious wasteland danger."),
    44: ("School / Educational Campus", "Moderate to High", "Raiders / Ghouls / Super Mutants", "A pre-war public school or campus hall whose classrooms yield books, terminals, and supplies."),
    45: ("Stranded Shipwreck", "Moderate", "Mirelurks & Raiders", "A battered vessel driven onto the rocks or riverbanks during the 2077 shockwaves."),
    46: ("Submarine Vessel", "Moderate", "Feral Ghouls", "A nuclear-powered submarine anchored silently in Boston Harbor."),
    47: ("Park Lagoon", "Extreme", "Super Mutant Behemoth", "An ornamental city park lagoon haunted by an oversized threat."),
    49: ("Rural Estate", "Moderate", "Local Wildlife", "A secluded pre-war country estate surrounded by wooded hills."),
    51: ("Commercial Boutique", "Moderate", "Raiders", "A pre-war retail storefront taken over as a wasteland hideout."),
    52: ("Military Bunker / Fallout Shelter", "High", "Robots / Raiders", "A reinforced subterranean shelter built to withstand atomic bombardment."),
    53: ("Star Fort / Bastion", "High", "Mirelurks", "A historic coastal artillery fort overlooking the harbor approaches."),
    54: ("High-Rise / Skyscraper", "High", "Super Mutants / Gunners / Raiders", "A towering downtown Boston high-rise with upper offices, lifts, and panoramic ledges."),
    55: ("Floating Flotilla", "High", "Raiders", "A sprawling shantytown lashed together atop half-sunken ship hulls."),
    56: ("Roadside Diner / Commercial Lot", "Low to Moderate", "Raiders / Wildlife", "A pre-war roadside business, diner, or parking complex along a Commonwealth route."),
    58: ("Police Precinct / Station", "Moderate", "Raiders / Ghouls", "A local police precinct containing holding cells, terminals, and an evidence lockup."),
    59: ("Command Airship", "High", "Brotherhood of Steel", "A towering military airship moored above Boston Harbor."),
    60: ("Secret Safehouse", "Low", "Railroad Agents", "A concealed safehouse operated by the Commonwealth underground."),
    61: ("Freight Depot / Checkpoint", "Moderate", "Feral Ghouls / Raiders", "A pre-war logistics yard, rail depot, or emergency checkpoint."),
    62: ("Satellite Array / Listening Post", "High", "Raiders / Super Mutants / Robots", "A high-gain military satellite installation built to track orbital communications."),
    63: ("Nuclear Silo Complex", "Extreme", "Ghouls / Children of Atom", "A hardened strategic missile complex buried beneath the wasteland."),
    64: ("Historic Naval Vessel", "Low", "Robot Crew", "A preserved timber-hulled warship resting improbably high above the city."),
}

def generate():
    """Merge hand-crafted SPECIFIC_LORE with keyword/type fallbacks and write all_poi_lore.json."""
    markers = json.loads(MARKERS_FILE.read_text(encoding="utf-8"))
    poi_data = {}

    for m in markers:
        name = m["name"].strip().replace("\ufffd", "'")
        m_type = m.get("type", 0)
        refr_fid = m["refr_fid"]

        # Check if we have specific hand-crafted lore
        if name in SPECIFIC_LORE:
            info = SPECIFIC_LORE[name]
            category = info["category"]
            threat = info["threat"]
            enemies = info["enemies"]
            lore = info["lore"]
        else:
            # Fall back to verified type defaults with contextual keyword refinement
            cat, threat, enemies, base_lore = TYPE_DEFAULTS.get(
                m_type,
                ("Landmark / Point of Interest", "Moderate", "Wasteland Creatures", "A pre-war Commonwealth location holding salvage and clues to 2077.")
            )
            category = cat

            # Order specific multi-word phrases before generic words (e.g., Filling Station before Station!)
            if "Relay Tower" in name or "Radio Tower" in name:
                category = "Radio & Distress Signals"
                threat = "Low"
                enemies = "Local wildlife nearby"
                lore = f"{name} is a pre-war signal relay station. Throwing its circuit breaker raises the antenna mast and tunes in nearby distress beacons on your Pip-Boy."
            elif "Filling Station" in name or "Truck Stop" in name:
                category = "Roadside Service Station"
                threat = "Low"
                enemies = "Mole Rats / Roadside Threats"
                lore = f"{name} is a pre-war Red Rocket filling station offering basic service bays, tools, and roadside salvage."
            elif "Church" in name or "Chapel" in name or "Congregation" in name:
                category = "Church / Shrine"
                threat = "Moderate"
                enemies = "Feral Ghouls"
                lore = f"{name} is a pre-war house of worship where splintered pews and silent crypts frequently shelter feral ghouls."
            elif "Graveyard" in name or "Cemetery" in name or "Burying Ground" in name:
                category = "Cemetery / Burial Ground"
                threat = "Moderate"
                enemies = "Feral Ghouls"
                lore = f"{name} is a historic burial ground whose crumbling crypts and headstones are often disturbed by wandering ghouls."
            elif "Hospital" in name or "Clinic" in name or "Medical" in name:
                category = "Healthcare / Hospital"
                threat = "High"
                enemies = "Super Mutants / Gunners / Ghouls"
                lore = f"{name} provided pre-war emergency medical care. Its triage wards and pharmacies still hold Stimpaks, RadAway, and surgical salvage."
            elif "Police" in name or "Precinct" in name or "Sheriff" in name or "Sherrif" in name:
                category = "Police Precinct / Station"
                threat = "Moderate"
                enemies = "Raiders / Feral Ghouls"
                lore = f"{name} is a former local law-enforcement precinct featuring holding cells, case-file terminals, and an evidence armory."
            elif "School" in name or "Academic" in name or "Collegiate" in name:
                category = "School / Campus Hall"
                threat = "Moderate to High"
                enemies = "Raiders / Super Mutants / Ghouls"
                lore = f"{name} is a pre-war educational building whose classrooms, lockers, and offices hold pre-war books and terminal logs."
            elif "Station" in name or "Metro" in name:
                category = "Rail / Subway Station"
                threat = "Moderate"
                enemies = "Raiders or Feral Ghouls"
                lore = f"{name} served as an MBTA transit hub beneath the streets of Boston. Dark ticket halls and rail tunnels hold salvage alongside subterranean ambushes."
            elif "Bunker" in name or "Shelter" in name or "Supply Cache" in name or "Listening Post" in name:
                category = "Military Bunker / Fallout Shelter"
                threat = "High"
                enemies = "Robots / Raiders / Wildlife"
                lore = f"{name} is a reinforced subterranean bunker engineered to endure atomic war and store emergency military supplies."
            elif "Camp" in name or "Outpost" in name:
                category = "Outpost / Camp"
                threat = "Moderate"
                enemies = "Raiders"
                lore = f"{name} is a fortified wasteland encampment rigged with lookout posts, tripwires, and salvaged barricades."
            elif "Factory" in name or "Manufacturing" in name or "Warehouse" in name or "Cannery" in name or "Foundry" in name:
                category = "Industrial / Manufacturing"
                threat = "Moderate to High"
                enemies = "Raiders / Super Mutants / Robots"
                lore = f"{name} is a pre-war industrial complex packed with heavy machinery, storage crates, and valuable mechanical scrap."
            elif "House" in name or "Apartments" in name or "Residences" in name or "Estates" in name or "Manor" in name:
                category = "Residential Area"
                threat = "Low to Moderate"
                enemies = "Insects / Raiders / Ghouls"
                lore = f"{name} offers a quiet snapshot of pre-war Boston domestic life right before the bombs fell in 2077, with dressers and safes often left intact."
            elif "Pier" in name or "Marina" in name or "Wharf" in name or "Harbor" in name:
                category = "Harbor / Coastal"
                threat = "Moderate"
                enemies = "Mirelurks"
                lore = f"{name} borders the waters of Massachusetts Bay. Watch the shoreline mudflats for concealed Mirelurk clutches."
            elif "Pond" in name or "Lake" in name or "Reservoir" in name or "Marsh" in name:
                category = "Pond / Reservoir / Marsh"
                threat = "Moderate"
                enemies = "Mirelurks & Bloodbugs"
                lore = f"{name} is an inland body of water surrounded by reed banks and half-sunken pre-war debris."
            elif "Park" in name or "Playground" in name or "Diamond" in name or "Common" in name or "Garden" in name:
                category = "Park / Public Grounds"
                threat = "Moderate"
                enemies = "Super Mutants & Local Fauna"
                lore = f"{name} is a pre-war public park and green space amidst the ruined neighborhoods of Greater Boston."
            elif "Bank" in name or "Trust" in name or "Savings" in name or "Theater" in name or "Pastries" in name or "Bar" in name or "Lounge" in name or "Bookstore" in name or "Oyster" in name or "Gym" in name or "Mall" in name:
                category = "Urban Business / District"
                threat = "Moderate"
                enemies = "Raiders / Super Mutants / Ghouls"
                lore = f"{name} is a pre-war Boston commercial storefront whose ruined interior preserves traces of 2077 city life alongside lootable counters and safes."
            else:
                lore = f"{name} — {base_lore}"

        poi_data[str(refr_fid)] = {
            "refr_fid": refr_fid,
            "name": name,
            "category": category,
            "threat": threat,
            "enemies": enemies,
            "lore": lore,
            "x": m["x"],
            "y": m["y"],
            "type": m_type
        }

    OUTPUT_FILE.write_text(json.dumps(poi_data, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Successfully generated {len(poi_data)} POI lore entries to {OUTPUT_FILE}")

if __name__ == "__main__":
    generate()
