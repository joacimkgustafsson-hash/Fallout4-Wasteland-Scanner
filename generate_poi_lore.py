"""
Generates all_poi_lore.json containing categories, threat levels, enemy factions,
and rich English lore & historical field notes for all 314 map markers in Fallout 4.
"""
import json
from pathlib import Path

BASE_DIR = Path("c:/Projekt/Fallout4AI")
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
    }
}

# Type mappings based on Creation Engine MapMarker types
TYPE_DEFAULTS = {
    0: ("Landmark / Commonwealth", "Moderate", "Wasteland Wildlife", "A notable Commonwealth landmark bearing historical significance from before the Great War."),
    1: ("Settlement / Town", "Low", "Settlers & Merchants", "An established community where wastelanders trade, farm, and rebuild society."),
    2: ("Workshop / Settlement Site", "Low", "Settlers", "A strategic territory equipped with an operational workshop for building fortifications, crops, and housing."),
    3: ("Raider Camp / Outpost", "Moderate", "Raiders", "A fortified camp erected by raiders to ambush trade caravans and travelers."),
    4: ("Natural Cave / Sinkhole", "High", "Mirelurks / Radscorpions", "A deep rock formation or subterranean cavern carved by blast waves and water erosion."),
    5: ("Industrial / Manufacturing", "High", "Raiders & Security Robots", "A pre-war factory packed with heavy machinery, hazardous chemicals, and valuable industrial scrap."),
    6: ("Historic Monument", "Low", "Travelers", "A preserved historical monument from the Revolutionary War or Boston's colonial heritage."),
    7: ("Military Installation / Fort", "High", "Gunners & Sentry Bots", "A fortified military installation or radar outpost constructed by the US Armed Forces before the war."),
    8: ("Corporate Office / Skyscraper", "Moderate", "Ghouls & Raiders", "Former commercial offices of Boston's financial district, now looted and decaying."),
    9: ("Urban Ruins / District", "Moderate", "Super Mutants & Raiders", "A bombed city block in downtown Boston where rubble chokes the streets and snipers perch overhead."),
    10: ("Subway / Underground Tunnel", "High", "Feral Ghouls & Mirelurks", "A dark transit tunnel system beneath the city where irradiated runoff collects and ghouls gather."),
    11: ("Residential / Neighborhood", "Low", "Raiders & Insects", "The remnants of a pre-war suburban neighborhood or residential apartment block."),
    12: ("Vault-Tec Fallout Shelter", "Variable", "Vault Dwellers or Mutants", "An underground fallout shelter engineered by Vault-Tec to conduct social experiments on its population."),
    13: ("Harbor / Shipwreck", "Moderate", "Mirelurks & Scavengers", "A coastal marine area on Massachusetts Bay with grounded cargo vessels and rusted piers."),
    14: ("Hospital / Medical Clinic", "High", "Super Mutants & Ghouls", "A healthcare facility containing pre-war medical supplies, chems, and research records."),
    15: ("Vault Facility", "Moderate", "Security Robots", "A secured underground bunker complex built by Vault-Tec."),
    16: ("Police Station", "Moderate", "Raiders / Ghouls", "A local precinct station equipped with holding cells and an evidence armory."),
    17: ("Church / Graveyard", "Moderate", "Feral Ghouls", "A sacred cemetery where colonial vaults and crypts are prowled by irradiated ghouls."),
    18: ("Airfield / Hangar", "High", "Military Forces", "An airfield containing wreckage of pre-war passenger jets and downed Vertibirds."),
    20: ("Chapel / Shrine", "Low", "Religious Enclaves", "A quiet spiritual sanctuary or cult chapel amidst the wasteland."),
    26: ("Farm / Plantation", "Low", "Farmers", "Agricultural fields where tato, mutfruit, and corn are cultivated to sustain Commonwealth survivors."),
    30: ("Cemetery / Burial Ground", "High", "Feral Ghouls", "An ancient burial ground where graves have been disturbed by nuclear shockwaves."),
    31: ("Radio Tower / Relay Mast", "Low", "Broadcast Systems", "A radio relay tower with manual breaker switches to extend antennae and triangulate distress frequencies."),
    33: ("Industrial Complex", "High", "Super Mutants", "A heavy industrial production facility featuring smokestacks and warehouse bays."),
    42: ("Relay Tower", "Low", "Distress Signals", "A signal repeater station capable of unlocking encrypted military and civilian distress beacons across the Pip-Boy radio."),
    45: ("Stranded Shipwreck", "Moderate", "Mirelurks & Raiders", "A cargo vessel washed ashore by the devastating tsunami following the 2077 detonations."),
    54: ("High-Rise / Skyscraper", "High", "Gunners & Raiders", "A towering landmark in the Boston skyline featuring operational express elevators and rooftop observation decks.")
}

def generate():
    markers = json.loads(MARKERS_FILE.read_text(encoding="utf-8"))
    poi_data = {}

    for m in markers:
        name = m["name"].strip()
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
            # Fall back to type defaults with contextual enrichment
            cat, threat, enemies, base_lore = TYPE_DEFAULTS.get(
                m_type,
                ("Landmark / Point of Interest", "Moderate", "Wasteland Creatures", "A notable location in the Commonwealth containing pre-war secrets and salvage.")
            )
            category = cat
            
            # Enrich lore with name specifics
            if "Relay Tower" in name:
                category = "Radio & Distress Signals"
                threat = "Low"
                enemies = "Local wildlife nearby"
                lore = f"{name} is a pre-war signal relay station. Flipping the circuit breaker on-site raises the antenna array, broadcasting encrypted radio distress signals to your Pip-Boy that guide you to hidden bunkers and emergency caches."
            elif "Church" in name or "Chapel" in name:
                category = "Church / Shrine"
                threat = "Moderate"
                enemies = "Feral Ghouls"
                lore = f"{name} was a pre-war house of worship. In the post-war ruins, pews lie splintered and the crypts below are frequently infested with radioactive ghouls."
            elif "Hospital" in name or "Clinic" in name:
                category = "Healthcare / Hospital"
                threat = "High"
                enemies = "Super Mutants / Ghouls"
                lore = f"{name} provided emergency medical services before the war. The triage wards frequently contain valuable medical supplies such as Stimpaks, RadAway, and surgical steel."
            elif "Station" in name:
                category = "Rail / Subway Station"
                threat = "Moderate"
                enemies = "Raiders or Ghouls"
                lore = f"{name} served as a key transit hub in Boston's public transportation network. Underground platforms offer sheltered travel across the ruins, but beware of ambushes in the dark."
            elif "Camp" in name:
                category = "Outpost / Camp"
                threat = "Moderate"
                enemies = "Raiders"
                lore = f"{name} is an improvised wasteland camp established by scavengers or raiders. Watch for watchtowers, tripwires, and makeshift alarms."
            elif "House" in name or "Apartments" in name:
                category = "Residential Area"
                threat = "Low to Moderate"
                enemies = "Insects / Raiders"
                lore = f"{name} provides a glimpse into the daily lives of Boston citizens right before the bombs fell in 2077. Dressers and wall safes often hold pre-war cash and valuables."
            elif "Pier" in name or "Marina" in name:
                category = "Harbor / Coastal"
                threat = "Moderate"
                enemies = "Mirelurks"
                lore = f"{name} borders the waters of Massachusetts Bay. Be vigilant for submerged egg clutches and adult Mirelurks burrowed in the mudflats along the waterline."
            else:
                lore = f"{name} is a notable point of interest in the Commonwealth. {base_lore}"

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
