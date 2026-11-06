"""
Generates all_poi_lore.json containing categories, danger levels, enemy factions,
and rich Swedish lore & historical field notes for all 314 map markers in Fallout 4.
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
        "category": "Skyskrapa / Företag",
        "threat": "Mycket Hög",
        "enemies": "Assaultron & Sentry Bot",
        "lore": "En till synes anonym kontorsbyggnad i Boston. På taket finns dock ett hemligt försvarslarm: om du aktiverar terminalerna släpps en tung Assaultron och en Sentry Bot lös. Överlever du väntar en full uppsättning X-01 Power Armor i säkerhetsburen vid level 28+!"
    },
    "Abandoned Shack": {
        "category": "Hemlig Bunker",
        "threat": "Extrem",
        "enemies": "Synths & Försvarskanoner",
        "lore": "Ett förfallet skjul i Glowing Sea som ser helt öde ut på ytan. I källaren gömmer sig 'Federal Surveillance Center K-21B' – en topphemlig underjordisk regeringsbunker fullspäckad med övervakningsutrustning och fientliga synths."
    },
    "Abernathy Farm": {
        "category": "Bosättning / Gård",
        "threat": "Låg",
        "enemies": "Vänliga bönder (Blake, Connie & Lucy)",
        "lore": "En familjeägd gård byggd runt en gigantisk högspänningsstolpe. Familjen sörjer dottern Mary som mördades av raiders från USAF Satellite Station Olivia för att stjäla hennes medaljong."
    },
    "Andrew Station": {
        "category": "Tunnelbana / Avlopp",
        "threat": "Hög",
        "enemies": "Raiders (Eddie Winter-gänget)",
        "lore": "Översvämmad tunnelbanestation som ockuperats av raiders. I de djupaste tunnlarna har den förkrigstida maffiabossen Eddie Winter låst in sig i en förseglad skyddsbunker efter att ha blivit ghoul frivilligt före bomberna föll."
    },
    "ArcJet Systems": {
        "category": "Förkrigsföretag / Flyg- & rymd",
        "threat": "Måttlig",
        "enemies": "Gen 1 & Gen 2 Synths",
        "lore": "Ett rymd- och försvarsteknikföretag som utvecklade djuprymds-raketmotorer. Här testades XMB-raketmotorn för Mars-uppdraget. Platsen där Paladin Danse från Brotherhood of Steel hjälper dig hämta Deep Range Transmitter."
    },
    "Atom Cats Garage": {
        "category": "Neutral Bosättning / Verkstad",
        "threat": "Låg (Vänliga)",
        "enemies": "Atom Cats (Zeke, Rowdy m.fl.)",
        "lore": "Commonwealths coolaste gäng! En 1950-tals raggarkultur dedikerad till poesi, coola solglasögon och custom-målade Power Armors med flammor. Håller till på en gammal bensinstation på Warwick-halvön."
    },
    "BADTFL Regional Office": {
        "category": "Statlig / Polis & Juridik",
        "threat": "Måttlig",
        "enemies": "Raiders",
        "lore": "Federala byrån för alkohol, droger, tobak och skjutvapen. Innehåller arrestlokaler, beslagtaget smuggelgods och personliga loggar om hur lagens långa arm försökte hålla ordning dagarna före atomkriget."
    },
    "Back Street Apparel": {
        "category": "Klädesbutik / Raider-fäste",
        "threat": "Måttlig",
        "enemies": "Raiders (ledda av Clutch)",
        "lore": "En förkrigstida modebutik som förvandlats till raider-högkvarter. Övervåningen rymmer en makaber samling skyltdockor uppställda i bisarra poser och provhytter omgjorda till tortyrceller."
    },
    "Beantown Brewery": {
        "category": "Industri / Bryggeri",
        "threat": "Måttlig",
        "enemies": "Raiders (ledda av Tower Tom)",
        "lore": "Bostons anrika bryggeri för Gwinnett Beer. Raidarledaren Tower Tom försöker desperat hålla igång ölbryggningen samtidigt som han i hemlighet fejkar att hans kidnappade bror fortfarande lever för att kräva mer mat från Red Tourette på Federal Food Cache."
    },
    "Bedford Station": {
        "category": "Järnväg / Station",
        "threat": "Måttlig",
        "enemies": "Feral Ghouls",
        "lore": "En övergiven tågstation längs de norra spåren. Användes som hemlig flyktrutt och 'Dead Drop' av The Railroad för att smuggla undan synths till frihet innan stationen översvämmades av ghouls."
    },
    "Big John's Salvage": {
        "category": "Skrotupplag / Industri",
        "threat": "Hög",
        "enemies": "Super Mutants",
        "lore": "Ett enormt bilskrotupplag som ockuperats av Super Mutants. Djupt under en av de uppochnervända fraktcontainrarna finns Big Johns hemliga bombskydd där familjen stängde in sig 2077 – ventilationen kan startas från elcentralen på taket."
    },
    "Boston Airport": {
        "category": "Militärbas / Flygplats",
        "threat": "Varierande (BoS / Feral Ghouls)",
        "enemies": "Brotherhood of Steel / Feral Ghouls i bagagekällaren",
        "lore": "Logan International Airport, nu ombyggd till Brotherhood of Steels framskjutna bas i Commonwealth där det gigantiska luftskeppet Prydwen ankrar. I bagagehanteringen under marken lurar dussintals strålningsskadade ghouls."
    },
    "Boston Bugle Building": {
        "category": "Media / Skyskrapa",
        "threat": "Måttlig",
        "enemies": "Super Mutants / Ghouls",
        "lore": "Huvudkontoret för Commonwealths största förkrigstidning. På redaktionens terminaler kan du läsa de allra sista desperata nyhetsartiklarna som trycktes sekunder innan atombomberna detonerade den 23 oktober 2077."
    },
    "Boston Common": {
        "category": "Park / Landmärke",
        "threat": "Mycket Hög (Swan!)",
        "enemies": "Swan (Super Mutant Behemoth)",
        "lore": "Amerikas äldsta stadspark. Freedom Trail börjar här vid fontänen. Parkens damm döljer dock Swan – en förskräcklig och tragisk Behemoth iklädd båtdelar som sover under vattnet tills en intet ont anande vandrare närmar sig."
    },
    "Boston Mayoral Shelter": {
        "category": "Regeringsbunker",
        "threat": "Hög",
        "enemies": "Synths / Feral Ghouls",
        "lore": "Bostons borgmästare förskingrade skattemedel för att i hemlighet bygga en lyxbunker åt sin familj under Natick Banks. När bomberna föll samlades arga medborgare utanför och bröt sig in, vilket slutade i en tragedi som bevarats på hologram."
    },
    "Boston Public Library": {
        "category": "Kultur / Bibliotek",
        "threat": "Måttlig",
        "enemies": "Super Mutants & Automatiserade Sentry-system",
        "lore": "Ett storslaget förkrigsbibliotek. Borgmästarens vaktrobotar försvarar fortfarande boksamlingarna mot invaderande supermutanter. Du kan lämna in försenade förkrigsböcker i bokautomaten för att få belöningspolletter!"
    },
    "Boylston Club": {
        "category": "Sluten Societetsklubb",
        "threat": "Låg (Tragisk historia)",
        "enemies": "Inga (Skelett & Förgiftat vin)",
        "lore": "En exklusiv privatklubb för Bostons absoluta elitpolitiker och miljardärer. Några dagar efter bomberna föll samlades medlemmarna, skålade i förgiftat årgångsvin och tog sina egna liv snarare än att leva i den förstörda världen."
    },
    "Bunker Hill": {
        "category": "Handelsstad / Monument",
        "threat": "Låg (Neutral mark)",
        "enemies": "Karavaner, vakter och handlare",
        "lore": "Commonwealths centrala karavan- och handelsnav byggt runt det historiska revolutionsmonumentet. Platsen för det dramatiska tresidiga slaget mellan The Institute, Brotherhood of Steel och The Railroad."
    },
    "C.I.T. Ruins": {
        "category": "Universitet / Ruin",
        "threat": "Måttlig",
        "enemies": "Super Mutants & Synths",
        "lore": "Ruinerna av Commonwealth Institute of Technology (motsvarigheten till MIT). På ytan en sönderbombad ruinhall ockuperad av mutanter – men rakt under grunden döljer sig The Institute: civilisationens mest avancerade och fruktade underjordiska forskningsanläggning."
    },
    "Cabot House": {
        "category": "Historisk Herrgård",
        "threat": "Låg / Hög (Beroende på val)",
        "enemies": "Familjen Cabot / Sentry Bots",
        "lore": "Ett fullständigt intakt viktorianskt residens som ser ut som om kriget aldrig inträffat. Jack Cabot och hans familj har levt i över 400 år tack vare ett mystiskt utomjordiskt serum utvunnet från hans fader Lorenzo, som sitter fången i Parsons State Hospital."
    },
    "Cambridge Police Station": {
        "category": "Militär utpost / Polis",
        "threat": "Måttlig",
        "enemies": "Feral Ghouls (Anfaller) / Brotherhood of Steel (Försvarar)",
        "lore": "Den första operativa basen för Brotherhood of Steels spaningsstyrka 'Recon Squad Gladius' under befäl av Paladin Danse, Scribe Haylen och Knight Rhys."
    },
    "Cambridge Polymer Labs": {
        "category": "Förkrigslaboratorium",
        "threat": "Måttlig",
        "enemies": "Feral Ghouls & Säkerhetsrobotar",
        "lore": "En biokemisk forskningsanläggning där personalen låstes in under kriget av robotchefen Molly för att slutföra militärforskning på piezonukleär polymer. Du kan själv slutföra forskningen och tillverka Piezonucleic Power Armor Chest!"
    },
    "Charles View Amphitheater": {
        "category": "Sekthögkvarter / Teater",
        "threat": "Måttlig",
        "enemies": "Pillars of the Community (Sekten)",
        "lore": "En utomhusamfiteater vid floden där den karismatiske Brother Thomas lurar vandrare att ge upp alla sina ägodelar för att 'bli initierade' i sekten 'Pillars of the Community'."
    },
    "Chestnut Hillock Reservoir": {
        "category": "Vattenreservoar",
        "threat": "Måttlig",
        "enemies": "Bloodbugs & Radroaches",
        "lore": "En förkrigstida dricksvattenreservoar omgärdad av övergivna stugor. Vattnet är kraftigt bestrålat och skogarna runt omkring kryllar av muterade jätteinsekter."
    },
    "Coastal Cottage": {
        "category": "Bosättning / Kuststuga",
        "threat": "Måttlig",
        "enemies": "Raiders / Mirelurks",
        "lore": "En halvt raserad sommarstuga på klipporna i nordöstra hörnet av kartan. Rymmer ett gigantisk stenhål i marken som kan byggas över till ett unikt underjordiskt hem."
    },
    "College Square": {
        "category": "Torg / Tunnelbana",
        "threat": "Hög",
        "enemies": "Stora skaror Feral Ghouls",
        "lore": "Ett pittoreskt torg vid tunnelbaneuppgången i Cambridge som blivit ett inferno av ghoul-svärmar. Terminalerna i tunnelbanan visar hur stationen förvandlades till en karantänzon när smittan bröt ut."
    },
    "Combat Zone": {
        "category": "Gladiatorscen / Nöjeslokal",
        "threat": "Hög",
        "enemies": "Raiders (Publik) & Cait (Gladiator)",
        "lore": "En före detta teater som raiders gjort om till en illegal fighting-arena. Ägaren Tommy Lonegan arrangerar blodiga burmatcher där du möter den irländska slagskämpen Cait som kan rekryteras som följeslagare."
    },
    "Concord": {
        "category": "Historisk Stad",
        "threat": "Måttlig",
        "enemies": "Raiders & Deathclaw i kloakerna",
        "lore": "Amerikanska frihetskrigets vagga där 'The shot heard 'round the world' avfyrades 1775. Här träffar du Preston Garvey och de sista överlevande Minutemen i Museum of Freedom."
    },
    "Corvega Assembly Plant": {
        "category": "Bilfabrik / Raider-fort",
        "threat": "Hög",
        "enemies": "Dussintals Raiders (ledda av Jared)",
        "lore": "En massiv bilfabrik där Chryslus Corvega-bilar monterades före kriget. Raiderledaren Jared är besatt av 'The Sight' (Mama Murphys visioner) och har byggt ett invecklat fäste av catwalks högt upp i fabrikstaket."
    },
    "Covenant": {
        "category": "Befäst Bosättning",
        "threat": "Varierande",
        "enemies": "Invånare / Safehouse-vakter",
        "lore": "En idyllisk liten by omgiven av höga murar och beväpnade vakter. För att få komma in måste man genomgå det märkliga 'SAFE-testet' – ett personlighetstest konstruerat för att avslöja förrymda synths."
    },
    "Crater House": {
        "category": "Sektnäste",
        "threat": "Hög",
        "enemies": "Children of Atom (Gammavapen)",
        "lore": "En bosättning byggd i en radioaktiv bombkrater vid kusten. Children of Atom tillber den 'heliga atomglöden' och attackerar inkräktare med dödliga Gammakanoner och strålningsgranater."
    },
    "Crater of Atom": {
        "category": "Religiöst Centrum / Ground Zero",
        "threat": "Extrem (Massiv radioaktivitet)",
        "enemies": "Children of Atom (Mother Isolde)",
        "lore": "Själva nedslagsplatsen för atombomben som ödelade Boston den 23 oktober 2077. Ligger mitt i Glowing Sea och är det heligaste pilgrimsmålet för Children of Atom. Ta med Hazmat Suit eller Power Armor!"
    },
    "Custom House Tower": {
        "category": "Landmärke / Klocktorn",
        "threat": "Måttlig",
        "enemies": "Super Mutants & Raiders",
        "lore": "En historisk 150 meter hög skyskrapa från 1915 med ett berömt klocktorn. Tornets inre döljer en dödlig fällfylld trappa med vaktrobotar och prickskyttar som bevakar hamninloppet."
    },
    "Dark Hollow Pond": {
        "category": "Vattendrag / Vildmark",
        "threat": "Måttlig",
        "enemies": "Mirelurks & Molerats",
        "lore": "En dunkel skogstjärn nära Sanctuary. En populär jakt- och fiskeplats före kriget, nu hemvist för aggressiva träskvarelser."
    },
    "Dartmouth Professional Building": {
        "category": "Kontorskomplex",
        "threat": "Hög",
        "enemies": "Super Mutants",
        "lore": "Ett modernt kontorshus i centrala Boston som tagits över av mutanter som använder hisschakten och hängande nät fyllda med människoben som avskräckande dekoration."
    },
    "Diamond City": {
        "category": "Huvudstad / Megastad",
        "threat": "Ingen (Säker zon)",
        "enemies": "Säkerhetsvakter (Vänliga)",
        "lore": "'The Great Green Jewel of the Commonwealth'. En myllrande stad byggd helt inuti basebollstadion Fenway Park. Här finns marknader, detektiven Nick Valentines byrå, borgmästare McDonoughs kontor och stadens radiostation."
    },
    "Dunwich Borers": {
        "category": "Gruva / Kultplats",
        "threat": "Mycket Hög",
        "enemies": "Raiders på ytan, Förvildade Ghouls i djupet",
        "lore": "Ett stenbrott som döljer en mörk hemlighet med Lovecraft-influenser. I de djupaste gruvgångarna upplever du hallucinationer från förkrigsritualer. På botten av en underjordisk offerbrunn ligger den unika dolken Kremvh's Tooth."
    },
    "East Boston Preparatory School": {
        "category": "Skola / Fäste",
        "threat": "Måttlig",
        "enemies": "Raiders (Judge m.fl.)",
        "lore": "En förkrigsskola där eleverna tränades inför elitskolor. Ockuperas nu av raiders som har riggat fällor i klassrummen och spärrat in fångar i rektorns arkiv."
    },
    "Easy City Downs": {
        "category": "Kappsköpningsbana / Nöje",
        "threat": "Måttlig",
        "enemies": "Raiders & Robotjockeys (Epperly m.fl.)",
        "lore": "En raserad travbana där raiders ordnar vadslagning med modifierade robotar som tävlar runt banan. Om du smyger upp till kommentatorstornet kan du hacka terminalen och omprogrammera robotarna att attackera raidersen!"
    },
    "Echo Lake Lumber": {
        "category": "Sågverk / Kust",
        "threat": "Hög",
        "enemies": "Feral Ghouls",
        "lore": "Ett gammalt timmer- och sågverksområde med rostiga maskiner och övergivna lagerlokaler där ghouls flockas i dunklet."
    },
    "Faneuil Hall": {
        "category": "Historiskt Monument / Marknad",
        "threat": "Mycket Hög",
        "enemies": "Super Mutants (flera Warlords & Masters)",
        "lore": "'The Cradle of Liberty'. En av USA:s mest historiska byggnader från 1742. Inuti har Super Mutants byggt ett veritabelt slakthus med hängande köttkrokar och sprängfällor i trapporna."
    },
    "Federal Surveillance Center K-21B": {
        "category": "Hemlig Bunker / Militär",
        "threat": "Extrem",
        "enemies": "Synths & Automatiska Laser-turrets",
        "lore": "Dold under Abandoned Shack i Glowing Sea. En förkrigstida avlyssningscentral för militär underrättelsetjänst som övervakade radiotrafik från potentiella kärnvapenhot."
    },
    "Fiddler's Green Trailer Estates": {
        "category": "Husvagnspark",
        "threat": "Måttlig",
        "enemies": "Feral Ghouls",
        "lore": "En idyllisk husvagnspark för arbetarfamiljer före kriget. I en låst husvagn finns den rörande barnberättelsen om 'The New Squirrel' inspelad på holotape."
    },
    "Fort Hagen": {
        "category": "Militärbas / Fästning",
        "threat": "Mycket Hög",
        "enemies": "Synths & Kelloggs legoknektar",
        "lore": "En armébas med luftvärnskanoner och underjordiska kommandocentraler. Det var här lego-mördaren Kellogg barrikaderade sig med The Institutes synths – platsen för er ödesdigra uppgörelse om din son Shaun."
    },
    "Fort Strong": {
        "category": "Militärbas / Ö-fäste",
        "threat": "Hög",
        "enemies": "Super Mutants (inkl. Behemoth)",
        "lore": "En historisk kustartillerifästning på en halvö. Här utvecklades mini-nukes och 'Fat Man'-katapulten före kriget. Brotherhood of Steel rensar basen i en dramatisk Vertibird-luftlandsättning."
    },
    "Four Leaf Fishpacking Plant": {
        "category": "Konservfabrik / Kust",
        "threat": "Måttlig",
        "enemies": "Feral Ghouls",
        "lore": "En fiskkonservfabrik vid hamnen som döljer ett hemligt källarlabb där ägarna tillverkade droger och förvarade smuggelgods under fisktankarna."
    },
    "General Atomics Factory": {
        "category": "Robotfabrik",
        "threat": "Måttlig",
        "enemies": "Defekta Mr. Handy-robotar & Sentry Bots",
        "lore": "General Atomics tillverkningsfabrik för Mr. Handy och Miss Nanny. Om du går igenom deras 'Kvalitetskontroll-utställning' i showroom måste du lösa tre förkrigstida hushålls-pussel för att låsa upp kassavalvet!"
    },
    "General Atomics Galleria": {
        "category": "Köpcentrum / Robotutställning",
        "threat": "Varierande",
        "enemies": "Förvirrade säljrobotar (Gutsy, Handy)",
        "lore": "Ett retrofuturistiskt köpcentrum som drivs till 100% av robotar. De har väntat i 210 år på att den mänsklige chefen ska inviga centret. Genom att återställa systemet via chefens dator kan du öppna alla butiker för fredlig handel!"
    },
    "Goodneighbor": {
        "category": "Fristad / Gangsterstad",
        "threat": "Låg (Stad)",
        "enemies": "Trigermen & Vakter (Vänliga)",
        "lore": "'A town of the misfits, by the misfits, for the misfits'. Grundad av ghouls som förvisades från Diamond City. Styrs av den karismatiske ghoul-ledaren John Hancock. Rymmer baren The Third Rail och minneskliniken Memory Den."
    },
    "Greater Mass Blood Clinic": {
        "category": "Medicinsk Klinik",
        "threat": "Måttlig",
        "enemies": "Bloodbugs",
        "lore": "En privat blodgivningscentral. Personalens terminaler avslöjar en skandal där sjukhusledningen sålde donerat blod dyrt på svarta marknaden strax innan kriget."
    },
    "Gunners Plaza": {
        "category": "Militärt Högkvarter / TV-hus",
        "threat": "Extrem",
        "enemies": "Gunners elitstyrkor (Captain Wes, Cruz m.fl.)",
        "lore": "Tidigare huvudkontor för KGOR-TV. Nu det tungt befästa huvudsätet för legoknektsarmén Gunners. Byggnaden är riggad med laserturrets, missilramper, assaultrons och prickskyttar på taket."
    },
    "Hangman's Alley": {
        "category": "Bosättning / Gränd",
        "threat": "Måttlig (före befrielse)",
        "enemies": "Raiders",
        "lore": "En trång gränd mitt i Boston som omvandlats till en vertikal bosättning. Extremt populär bland överlevare på grund av sitt centrala läge precis bredvid Diamond City och Charles River."
    },
    "Hubris Comics": {
        "category": "Serietidningsförlag / Butik",
        "threat": "Måttlig",
        "enemies": "Feral Ghouls (inkl. Glowing One på taket)",
        "lore": "Förlaget bakom Silver Shroud, Grognak the Barbarian och Manta Man! Här finns rekvisitan från TV-studion: den äkta Silver Shroud-kostymen och Grognaks stridsyxa bakom en låst monter."
    },
    "Hyde Park": {
        "category": "Översvämmad Förort / Bysamhälle",
        "threat": "Hög",
        "enemies": "Raiders (ledda av Scarl)",
        "lore": "En delvis dränkt förort där gatorna blivit till kanaler och raiders byggt träbroar mellan villornas övervåningar för att navigera utan att röra det radioaktiva vattnet."
    },
    "Irish Pride Industries Shipyard": {
        "category": "Varv / Båttillverkning",
        "threat": "Måttlig",
        "enemies": "Mirelurks",
        "lore": "Ett anrikt varv för trålare och fritidsbåtar. Ägaren Rory Rigwell försökte bygga en säker bunker inuti en halvfärdig båtskrov men blev instängd av muterade kräftdjur."
    },
    "Listening Post Bravo": {
        "category": "Militär Bunker / Avlyssning",
        "threat": "Måttlig",
        "enemies": "Säkerhetsrobotar / Feral Ghouls",
        "lore": "En hemlig militär avlyssningspost kamouflerad som en anonym radiosändare i skogen. Det var hit Paladin Danse flydde när hans hemlighet avslöjades."
    },
    "Mass Fusion Building": {
        "category": "Energibolag / Skyskrapa",
        "threat": "Mycket Hög",
        "enemies": "Brotherhood of Steel / The Institute",
        "lore": "Huvudkontoret för Commonwealths största energikoncern. I reaktorn högst upp i tornet finns en Beryllium Agitator – nyckeln till att driva Liberty Prime eller The Institutes reaktor."
    },
    "Mass Pike Interchange": {
        "category": "Motorvägsbro / Utpost",
        "threat": "Hög",
        "enemies": "Gunners",
        "lore": "En motorvägskorsning högt uppe i luften på den raserade motorvägsbron. Gunners har byggt ett fäste med hiss från marken, beväpnat med missilgevär och Power Armor."
    },
    "Med-Tek Research": {
        "category": "Medicinskt Laboratorium",
        "threat": "Hög",
        "enemies": "Feral Ghouls & Säkerhetsdörrar",
        "lore": "Ett topphemligt läkemedelsföretag som experimenterade med botemedel mot biologiska stridsmedel. Hit reser du tillsammans med legoknekten MacCready för att finna medicinen som kan rädda hans sjuke son Duncan."
    },
    "Museum of Freedom": {
        "category": "Museum / Historiskt landmärke",
        "threat": "Måttlig",
        "enemies": "Raiders (Gristle m.fl.)",
        "lore": "Byggnaden där du räddar Preston Garvey och Sturges i början av äventyret. På taket står en kraschad Vertibird med en T-45 Power Armor och en Minigun redo att monteras loss!"
    },
    "Museum of Witchcraft": {
        "category": "Museum / Skräckfäste",
        "threat": "Extrem (Savage Deathclaw)",
        "enemies": "Savage Deathclaw",
        "lore": "Ett gammalt häxmuseum i Salem där Gunners skickades in för att hämta Deathclaw-ägg. Kropparna av elitknektar ligger utspridda över golvet medan monstret dundrar på övervåningen."
    },
    "Mystic Pines": {
        "category": "Äldreboende / Vårdhem",
        "threat": "Låg",
        "enemies": "Radroaches",
        "lore": "Ett förkrigstida äldreboende med vacker utsikt över sjön. Trots tidens tand är lokalerna förvånansvärt intakta och rymmer en tidning ('Tales of a Junktown Jerky Vendor') och en Fusion Core i källaren."
    },
    "Nahant Oceanological Society": {
        "category": "Marinbiologiskt Labb",
        "threat": "Måttlig",
        "enemies": "Mirelurks",
        "lore": "Ett oceanografiskt forskningscenter på halvön Nahant. Forskarnas anteckningar vittnar om att de studerade förändringar i havsekosystemet strax innan det globala kriget bröt ut."
    },
    "National Guard Training Yard": {
        "category": "Militärbas / Förråd",
        "threat": "Hög",
        "enemies": "Feral Ghouls (Glowing Ones) & Sentry Bot",
        "lore": "Nationalgardets övningsfält och vapenarsenal. Innehåller stora mängder militärt materiel. När du öppnar dörren till vapenförrådet aktiveras en fientlig vaktande Sentry Bot på gårdsplanen."
    },
    "Old North Church": {
        "category": "Historisk Kyrka / Hemlig Bas",
        "threat": "Måttlig",
        "enemies": "Feral Ghouls i katakomberna",
        "lore": "Bostons äldsta kyrkobyggnad (1723) där signalen 'One if by land, two if by sea' tändes under revolutionen. I kryptan under altaret finns hemliga högkvarteret för The Railroad bakom ett snurrande kodlås."
    },
    "Parsons State Insane Asylum": {
        "category": "Mentalsjukhus / Fästning",
        "threat": "Mycket Hög",
        "enemies": "Mercenaries & Lorenzo Cabot",
        "lore": "Ett mentalsjukhus omgivet av taggtråd och beväpnade vakter. I en specialbyggd fängelsecell i djupaste källaren sitter Lorenzo Cabot, hållen fången av sin egen son sedan 1898 på grund av en utomjordisk artefakt på hans huvud."
    },
    "Pickman Gallery": {
        "category": "Konstgalleri / Skräck",
        "threat": "Hög",
        "enemies": "Raiders & Pickman själv",
        "lore": "Ett privat konstgalleri i North End. Galleristen Pickman mördar raiders och målar makabra tavlor med deras blod. Räddar du honom ger han dig den unika blödande stiletten 'Pickman's Blade'."
    },
    "Poseidon Energy": {
        "category": "Kraftverk / Skyskrapa",
        "threat": "Mycket Hög",
        "enemies": "Raiders (ledda av Cutthroat Jack) & Assaultrons",
        "lore": "Ett gigantiskt förkrigskraftverk vid kusten. Ägdes av det ökända konglomeratet Poseidon Energy som hade djupa kopplingar till militären och Enclave före kriget."
    },
    "Prost Bar": {
        "category": "Hemlig Bar / Påskägg",
        "threat": "Ingen",
        "enemies": "Inga",
        "lore": "En underjordisk bar nära Boston Common som är en exakt hyllning till TV-serien 'Cheers'! Baren har samma planlösning, och skeletten på barstolarna bär kläder som matchar karaktärerna Norm, Cliff och Frasier."
    },
    "Quincy Ruins": {
        "category": "Raserad Stad / Fästning",
        "threat": "Extrem",
        "enemies": "Gunners elit (Clint, Tessa, Baker)",
        "lore": "Platsen för den beryktade 'Quincy Massacre' där förrädaren Clint sålde ut Minutemen till Gunners. Gatorna är späckade med prickskyttar, fat-man-avfyrare och power armor-trupper."
    },
    "Red Rocket Truck Stop": {
        "category": "Bensinstation / Bosättning",
        "threat": "Låg",
        "enemies": "Molerats bakom huset",
        "lore": "En klassisk retro-bensinstation strax utanför Sanctuary Hills. Det var här du mötte den lojale hunden Dogmeat för första gången. Under stationen finns en hemlig grotta fylld med radioaktivt avfall."
    },
    "Revere Satellite Array": {
        "category": "Militär Satellitbas",
        "threat": "Mycket Hög",
        "enemies": "Super Mutants",
        "lore": "En militär bas med gigantiska parabolantenner som reser sig över landskapet. Ockuperas av supermutanter som har placerat ut prickskyttar och missilskyttar i skålarna på antennerna."
    },
    "Salem": {
        "category": "Kuststad / Häxstad",
        "threat": "Hög",
        "enemies": "Mirelurks (Barney Rook försvarar)",
        "lore": "Den historiska häxstaden vid kusten. Gatorna är nu översvämmade av aggressiva Mirelurks, men prickskytten Barney Rook försvarar sitt hem från taket med sitt modifierade jaktgevär 'Reba II'."
    },
    "Sanctuary Hills": {
        "category": "Hemstad / Bosättning",
        "threat": "Ingen",
        "enemies": "Inga (Ditt hem)",
        "lore": "Ditt hem före det stora kriget 2077. Här bodde du med din partner och sonen Shaun. Efter att du tinats upp ur Vault 111 återvänder du hit och möter din trogne robotbutler Codsworth."
    },
    "Saugus Ironworks": {
        "category": "Stålverk / Fästning",
        "threat": "Mycket Hög",
        "enemies": "The Forged (Pyroman-raiders ledda av Slag)",
        "lore": "Ett brinnande stålverk ockuperat av raider-kulten 'The Forged'. De tillber eld och flytande slagg och kräver att nya rekryter bevisar sitt mod genom tortyr. Här finns svärdet Shishkebab!"
    },
    "Spectacle Island": {
        "category": "Privat Ö / Megabosättning",
        "threat": "Hög",
        "enemies": "Mirelurk Queen & Mirelurks",
        "lore": "Den största byggbara bosättningen i hela Commonwealth. Ön var ett lyxigt privat reträtt före kriget. För att säkra ön måste du aktivera en ljudsändare på en strandad båt som skrämmer bort monstren."
    },
    "Sunshine Tidings Co-op": {
        "category": "Hippiekollektiv / Bosättning",
        "threat": "Låg",
        "enemies": "Feral Ghouls (före befrielse)",
        "lore": "Ett före detta hippie- och jordbrukskollektiv. På gården rullar den fredlige Mr. Handy-roboten 'Professor Goodfeels' runt och upprepar 'Far out!' och 'Peace, man!' till alla besökare."
    },
    "The Castle": {
        "category": "Historiskt Fort / Minutemen HQ",
        "threat": "Hög (Mirelurk Queen)",
        "enemies": "Mirelurks (före befrielse)",
        "lore": "Fort Independence – en stjärnformad granitfästning från 1634. Det legendariska högkvarteret för Commonwealth Minutemen tills det föll 2040 efter ett anfall av ett gigantiskt havsvidunder."
    },
    "The Dig": {
        "category": "Underjordisk Utgrävning",
        "threat": "Måttlig",
        "enemies": "Molerats & Eyebots",
        "lore": "En illegal hemlig tunnel som grävs av Bobbi No-Nose under Goodneighbors gator för att spränga sig in i Diamond Citys hemliga borgmästarvalv."
    },
    "The Prydwen": {
        "category": "Militärt Luftskepp",
        "threat": "Neutral / Hög",
        "enemies": "Brotherhood of Steel (Elder Maxson)",
        "lore": "Brotherhood of Steels 40 000 ton tunga luftskepp, byggt ur resterna av Enclaves flygbas i Capital Wasteland. Skeppet svävar över Boston Airport och fungerar som flygande kommandobas."
    },
    "Thicket Excavations": {
        "category": "Stenbrott",
        "threat": "Varierande",
        "enemies": "Mirelurks / Raiders (Sully Mathis)",
        "lore": "Ett gigantiskt översvämmat dagbrott. Entreprenören Sully Mathis ber dig laga pumpstationen för att tömma brottet. Gör du det återvänder du senare för att upptäcka att han är en raiderboss som byggt ett massivt fort på botten!"
    },
    "Trinity Tower": {
        "category": "Skyskrapa / Radiomast",
        "threat": "Extrem",
        "enemies": "Super Mutants (Fist m.fl.)",
        "lore": "Commonwealths högsta skyskrapa. På toppen håller mutanterna radioprataren Rex Goodman och den filosofiske supermutanten Strong fångna i en bur medan de spelar Macbeth över radionätet."
    },
    "USS Constitution": {
        "category": "Historiskt Skepp / Fregatt",
        "threat": "Låg (Vänliga)",
        "enemies": "Robotbesättning (Captain Ironsides)",
        "lore": "'Old Ironsides' – världens äldsta sjögående örlogsfartyg. Dess besättning av patriotiska robotar har monterat raketmotorer på träskrovet i ett bisarrt försök att flyga till Atlanten, men kraschade på taket till en bank!"
    },
    "Vault 111": {
        "category": "Skyddsvalv / Ditt Ursprung",
        "threat": "Låg",
        "enemies": "Radroaches",
        "lore": "Ditt eget hemvalv där invånarna från Sanctuary frystes ner i kryosömn 2077 under sken av en vanlig skyddsövning. Du är den enda överlevande efter att Kellogg dödade din partner och kidnappade Shaun."
    },
    "Vault 81": {
        "category": "Fungerande Skyddsvalv",
        "threat": "Låg (Civiliserat samhälle)",
        "enemies": "Sjukdomssmittade Molerats i hemliga sektionen",
        "lore": "Ett av de ytterst få experimentvalv som inte förintades. Valvets förste tillsyningsman saboterade forskarnas plan att smitta invånarna med dödliga virus. Rymmer roboten Curie och en blomstrande förkrigskultur."
    },
    "Vault 95": {
        "category": "Experimentvalv",
        "threat": "Mycket Hög",
        "enemies": "Gunners",
        "lore": "Ett socialt experimentvalv för drogberoende. Efter fem års framgångsrik rehabilitering öppnade en gömd Vault-Tec-mekanism ett lönnfack fyllt med tonvis av droger för att se hur gruppen reagerade. Det slutade i massaker."
    },
    "Vault 114": {
        "category": "Halvfärdigt Skyddsvalv",
        "threat": "Måttlig",
        "enemies": "Trigermen (Skinny Malone)",
        "lore": "Ett oavslutat valv gömt i Park Street tunnelbanestation. Konstruerat för att tvinga Bostons rikaste politiker att leva under ledning av en komplett inkompetent tillsyningsman. Det är här Nick Valentine hålls fången."
    },
    "Walden Pond": {
        "category": "Naturreservat / Monument",
        "threat": "Måttlig",
        "enemies": "Raiders (Whiplash & Walter)",
        "lore": "Den berömda tjärnen där filosofen Henry David Thoreau levde i enkelhet och skrev sin odödliga bok. I turistskjulet finns en holotape-guide, och i grottan under dammen gömmer sig raiders och den unika skiftnyckeln Big Jim."
    },
    "Warwick Homestead": {
        "category": "Bosättning / Reningsverk",
        "threat": "Låg",
        "enemies": "Super Mutants i närheten",
        "lore": "Ett gammalt avloppsreningsverk som gjorts om till en blomstrande gård tack vare den näringsrika jorden. Familjefadern Roger Warwick har i hemlighet ersatts av en Synth från The Institute för att utföra jordbruksexperiment."
    },
    "Wicked Shipping Fleet Lockup": {
        "category": "Logistikcenter / Depå",
        "threat": "Måttlig",
        "enemies": "Feral Ghouls",
        "lore": "Huvuddepån för transportföretaget Wicked Shipping. Lastbilsnyckeln du hittar här kan användas för att öppna märkta lastbilar spridda över hela Commonwealth fyllda med vapen och ammunition."
    },
    "Wreck of the USS Riptide": {
        "category": "Förlist Skepp / Raider-bro",
        "threat": "Måttlig",
        "enemies": "Raiders",
        "lore": "Ett kraschat lastfartyg som kilats fast under en av broarna över Charles River. Raiders har byggt gångbroar över vraket och kontrollerar flodpassagen."
    }
}

# Type mappings based on Creation Engine MapMarker types
TYPE_DEFAULTS = {
    0: ("Landmärke / Commonwealth", "Måttlig", "Överlevare & Vildmarksdjur", "En markerad plats i ödemarken som vittnar om förkrigstidens Boston och de spår katastrofen lämnat efter sig."),
    1: ("Bosättning / Bebyggelse", "Låg", "Bofasta & Handlare", "En etablerad gemenskap eller stadsmiljö där människor försöker bygga upp civilisationen på nytt."),
    2: ("Verkstad / Bosättningsplats", "Låg", "Nybyggare", "Ett strategiskt område med byggbar verkstad för att etablera försvar, odlingar och bostäder."),
    3: ("Raider-läger / Utpost", "Måttlig", "Raiders", "Ett befäst läger upprättat av lokala plundrare för att överfalla handelskaravaner och resenärer."),
    4: ("Naturlig Grotta / Slukhål", "Hög", "Mirelurks / Radscorpions", "En djup bergsformation eller underjordisk hålighet skapad av explosioner och erosion."),
    5: ("Industri / Fabriksanläggning", "Hög", "Raiders & Försvarsrobotar", "En förkrigstida tillverkningsfabrik fylld med rostiga maskiner, farligt avfall och värdefullt skrot."),
    6: ("Historiskt Monument", "Låg", "Överlevare", "Ett bevarat minnesmärke från det amerikanska frihetskriget eller Bostons rika kolonialhistoria."),
    7: ("Militär Anläggning / Fort", "Hög", "Gunners & Sentry Bots", "En befäst militärbas eller radarstation byggd av USA:s försvarsmakt före atomkriget."),
    8: ("Företagskontor / Skyskrapa", "Måttlig", "Ghouls & Raiders", "Tidigare kontorslokaler för Bostons finans- och affärsvärld, nu plundrade och förfallna."),
    9: ("Stadsruin / Kvarter", "Måttlig", "Super Mutants & Raiders", "Ett bombat kvarter i centrala Boston där rasmassor blockerar gatorna och krypskyttar lurar."),
    10: ("Tunnelbana / Avlopp", "Hög", "Feral Ghouls & Mirelurks", "Ett mörkt tunnelsystem under staden där radioaktivt slam samlats och odöda ghouls flockas."),
    11: ("Bostadshus / Förort", "Låg", "Raiders & Insekter", "Resterna av ett förkrigstida villaområde eller flerfamiljshus."),
    12: ("Vault-Tec Skyddsvalv", "Varierande", "Valvinvånare eller Monster", "Ett underjordiskt skyddsvalv byggt av Vault-Tec för att genomföra sociala experiment på befolkningen."),
    13: ("Hamn / Skeppsvrak", "Måttlig", "Mirelurks & Plundrare", "Kustmiljö vid Massachusetts Bay med strandade lastfartyg och rostiga bryggor."),
    14: ("Sjukhus / Medicinsk Klinik", "Hög", "Super Mutants & Ghouls", "En medicinsk vårdinrättning med förkrigsmediciner och provtagningar."),
    15: ("Vault-anläggning", "Måttlig", "Säkerhetsrobotar", "Skyddat valvkomplex konstruerat av Vault-Tec."),
    16: ("Polisstation", "Måttlig", "Raiders / Ghouls", "En lokal polisstation med arrestlokaler och vapenförråd."),
    17: ("Kyrka / Begravningsplats", "Måttlig", "Feral Ghouls", "En helgad viloplats för Bostons invånare som nu hemsöks av strålningsmuterade ghouls."),
    18: ("Flygplats / Hangar", "Hög", "Militära styrkor", "Flygfält med kraschade passagerarflygplan och militära Vertibirds."),
    20: ("Kapell / Tempel", "Låg", "Religiösa sekter", "En stilla andlig plats för meditation eller sekterism mitt i ödemarken."),
    26: ("Jordbruk / Gård", "Låg", "Bönder", "En odlingsmark där tato, mutfruit och corn odlas för att mätta Commonwealths befolkning."),
    30: ("Kyrkogård / Gravplats", "Hög", "Feral Ghouls", "En gammal gravplats där marken rörts upp av nukleära tryckvågor."),
    31: ("Radiomast / Relätorn", "Låg", "Sändarutrustning", "Ett radiotorn som kan fällas ut manuellt för att snappa upp nödmeddelanden och koordinater till hemliga bunkrar."),
    33: ("Fabrikskomplex", "Hög", "Super Mutants", "En omfattande produktionsanläggning med höga skorstenar och tung maskinpark."),
    42: ("Radiolänktorn (Relay Tower)", "Låg", "Nödsignaler", "Ett relätorn med nödströmsbrytare som öppnar förkrigstida radiosändningar på Pip-Boy-frekvensen."),
    45: ("Strandat Fartygsvrak", "Måttlig", "Mirelurks & Raiders", "Ett havsgående skepp som spolats upp på land av tsunamin efter detonationerna 2077."),
    54: ("Höghus / Skyskrapa", "Hög", "Gunners & Raiders", "Ett tornande landmärke i Bostons skyline med hisskorgar och takterrasser.")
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
                ("Landmärke / Intressepunkt", "Måttlig", "Ödemarksmonster", "En historisk plats i Commonwealth som rymmer hemligheter från tiden före kriget.")
            )
            category = cat
            
            # Enrich lore with name specifics
            if "Relay Tower" in name:
                category = "Radio & Nödsignaler"
                threat = "Låg"
                enemies = "Okända varelser i närheten"
                lore = f"{name} är ett förkrigstida militärt relätorn. Genom att aktivera tornets strömbrytare på plats kan du fälla ut antennen och fånga upp dolda nödsignaler på din Pip-Boy som guidar dig till gömda bunkrar och förråd."
            elif "Church" in name or "Chapel" in name:
                category = "Kyrka / Helgedom"
                threat = "Måttlig"
                enemies = "Feral Ghouls"
                lore = f"{name} var en förkrigskyrka som erbjöd tröst åt Bostons troende. I dagens ödemark är bänkraderna krossade och kryptorna ofta översvämmade av strålningsskadade ghouls."
            elif "Hospital" in name or "Clinic" in name:
                category = "Sjukvård / Sjukhus"
                threat = "Hög"
                enemies = "Super Mutants / Ghouls"
                lore = f"{name} var ett modernt sjukhus före katastrofen. Vårdavdelningarna innehåller ofta värdefullt medicinskt material som stimpaks, RadAway och kirurgiskt stål."
            elif "Station" in name:
                category = "Tåg- eller Tunnelbanestation"
                threat = "Måttlig"
                enemies = "Raiders eller Ghouls"
                lore = f"{name} fungerade som en knutpunkt i Bostons kollektivtrafik. Tunnlarna under stationen kan användas för att undvika faror på markytan, men var beredd på lurande bakhåll i mörkret."
            elif "Camp" in name:
                category = "Utpost / Läger"
                threat = "Måttlig"
                enemies = "Raiders"
                lore = f"{name} är ett provisoriskt läger etablerat av vandrare eller plundrare. Håll utkik efter vakttorn, snubbeltrådar och hemmagjorda larm."
            elif "House" in name or "Apartments" in name:
                category = "Bostadskvarter"
                threat = "Låg till Måttlig"
                enemies = "Insekter / Raiders"
                lore = f"{name} ger en inblick i vardagslivet för vanliga medborgare strax före bomberna föll 2077. Skåp och kassaskrin kan rymma förkrigspengar och värdesaker."
            elif "Pier" in name or "Marina" in name:
                category = "Hamn / Kust"
                threat = "Måttlig"
                enemies = "Mirelurks"
                lore = f"{name} ligger längs vattnet i Massachusetts Bay. Se upp för äggsamlingar och vuxna Mirelurks som gräver ner sig i dyn vid strandkanten."
            else:
                lore = f"{name} är en intressant plats i Commonwealth. {base_lore}"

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

