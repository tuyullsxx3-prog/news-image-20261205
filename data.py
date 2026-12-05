
# ---------------------------------------------------------------- colours
NAVY = (13, 27, 62)
NAVY2 = (22, 45, 92)
NAVY3 = (30, 60, 120)
WHITE = (255, 255, 255)
INK = (18, 18, 18)
GREY = (88, 88, 88)
LGREY = (120, 120, 118)
PAPER = (248, 246, 238)
CARD = (255, 255, 255)
LINE = (205, 203, 192)
GOLD = (214, 164, 32)
RED = (198, 32, 32)
GREEN = (28, 110, 58)
TEAL = (14, 110, 110)
SKY = (168, 208, 236)
SEA = (186, 218, 240)
LAND = (198, 214, 168)
LAND2 = (178, 198, 150)
ORANGE = (224, 122, 32)
YELLOW = (240, 200, 60)

# ---------------------------------------------------------------- stories
# Every story happened on Saturday 5 December 2026. Source named per story.
MAIN = [
    dict(num=1, region="GAMBIA", topic="ELECTION",
         head="Gambians vote as Barrow seeks third term",
         body="Over 1.1m voters cast marbles into drums at 1,773 polling stations. Polls close 5pm; results due Sunday.",
         why="First test of Barrow's term-limit promise after a decade in power.",
         src="AllAfrica / Reuters", lon=-16.6, lat=13.45),
    dict(num=2, region="UKRAINE", topic="WAR",
         head="Russian strikes kill 4 as blackouts grip Ukraine",
         body="Missiles and drones hit Kyiv and Kaniv overnight; the dam road is shut. Ukrenergo runs all-day hourly cuts.",
         why="Fifth straight day of strikes on Kyiv; power cuts cover most regions.",
         src="Kyiv Independent / AP", lon=30, lat=50),
    dict(num=3, region="USA", topic="JUSTICE",
         head="Fort Hood carries out first military execution since 1961",
         body="Ex-Maj. Nidal Hasan dies by firing squad at 1pm CST for the 2009 shooting that killed 13.",
         why="First US military execution in 65 years, first by firing squad since WWII.",
         src="Reuters / AP", lon=-97.8, lat=31.1),
]

GRID = [
    dict(num=4, region="PAKISTAN", topic="ATTACK",
         head="Gunmen storm Reko Diq mine, 8 killed, dozens held",
         body="BLF attack at dawn; 950+ secured, 24 hostages remain.",
         src="CNN / Reuters", lon=62, lat=29),
    dict(num=5, region="SAUDI ARABIA", topic="SECURITY",
         head="Saudi defences destroy Houthi missile aimed at Riyadh",
         body="Coalition intercepts a ballistic missile early Saturday; alert, then all-clear.",
         src="Reuters", lon=47, lat=25),
    dict(num=6, region="MARKETS", topic="CRYPTO",
         head="Bitcoin crashes below $42,000 in a day",
         body="Down 13.8% to $41,399 at 8:05am ET; $3.8bn liquidated in 24 hours.",
         src="Reuters", lon=-74.0, lat=40.7),
    dict(num=7, region="INDIA", topic="AVIATION",
         head="SpiceJet halts scheduled flights for six days",
         body="Cash-strapped carrier suspends schedules 5-10 Dec as fuel and lease costs bite.",
         src="Reuters", lon=77, lat=28),
    dict(num=8, region="QATAR", topic="DIPLOMACY",
         head="24th Doha Forum opens on 'Global Trust'",
         body="Guterres, Banga, Steinmeier and Gulf leaders open two days of talks.",
         src="Gulf Times / Anadolu", lon=51, lat=25),
    dict(num=9, region="AUSTRALIA", topic="WEATHER",
         head="Total fire bans grip Sydney in 40°C heat",
         body="Extreme fire alerts across Greater Sydney and the Blue Mountains in El Nino heat.",
         src="Malay Mail", lon=151, lat=-34),
    dict(num=10, region="SOUTH AFRICA", topic="WEATHER",
         head="Gales and hail batter KwaZulu-Natal coast",
         body="Storms fell trees, ripped roofs and collapsed walls after SAWS alerts.",
         src="The Citizen", lon=31, lat=-30),
    dict(num=11, region="BOLIVIA", topic="UNREST",
         head="Diesel-subsidy strike hits day six",
         body="Transport unions hold blockades in Santa Cruz and Potosi after talks fail.",
         src="Rio Times", lon=-64, lat=-17),
    dict(num=12, region="VENEZUELA", topic="POLITICS",
         head="Gonzalez and Machado rally at Coromoto",
         body="Days after returning from exile, Gonzalez joins Machado at the patron-saint rally.",
         src="El Pais", lon=-66, lat=10),
    dict(num=13, region="ITALY", topic="POLITICS",
         head="Meloni gives keynote at Rome Atreju rally",
         body="PM speaks at Circus Maximus at 6pm CET with Le Pen and Abascal ahead of a US visit.",
         src="Wanted in Rome", lon=12, lat=42),
    dict(num=14, region="EUROPE", topic="FOOTBALL",
         head="16 UEFA sides play 2027 World Cup deciders",
         body="Round 2 second legs settle Europe's final direct Brazil 2027 berths.",
         src="FIFA", lon=10, lat=50),
    dict(num=15, region="ENGLAND", topic="FOOTBALL",
         head="Chelsea thrash Liverpool 3-0 at Stamford Bridge",
         body="Caicedo 17', Emegha 82', Estevao 87'; Barcola sent off. Chelsea up to 6th.",
         src="NBC Sports", lon=0, lat=51),
]

ALSO = [
    (16, "Modi and Shah lead 61st police summit at Tirupati", "PTI"),
    (17, "SpaceX targets Falcon 9 NROL-132 launch from Vandenberg", "SpaceX"),
    (18, "Abu Dhabi qualifying sets the final F1 grid", "Formula 1"),
    (19, "Tokyo Grand Slam opens two days of judo bouts", "IJF"),
    (20, "Jamaica face Canada in the Houston final", "Concacaf"),
    (21, "Orlando Pirates host RS Berkane in CAF Champions League", "CAF"),
    (22, "NBA Cup quarterfinals: Celtics-Pistons, Grizzlies-Blazers", "NBA"),
    (23, "Georgia-Texas in the SEC, Indiana-UCLA in the Big Ten", "NCAA"),
    (24, "Sindarov leads Gukesh 5.5-3.5 in the Geneva title match", "FIDE"),
    (25, "NZ fire risk rises as 35C heat meets west gales", "FENZ"),
    (26, "World Soil Day targets soil compaction to lift yields", "UN"),
    (27, "First full day of Hanukkah; candles at dusk", "Time and Date"),
    (28, "Saudi Arabia announces military response against Houthis", "Open Chronicle"),
    (29, "Tanker attacked near Fujairah as Red Sea fears grow", "Open Chronicle"),
    (30, "Trump renews call for a $1.5 trillion defence budget", "Reuters"),
    (31, "MI6 chief warns of AI risks to national security", "Reuters"),
    (32, "Al Sharaa speaks at Doha Forum on displaced Syrians", "TRT World"),
    (33, "Shijiazhuang and Russian Railways launch cross-border route", "CCTV / TASS"),
    (34, "Russia shoots down 17 drones flying toward Moscow", "TASS"),
    (35, "Ukrainian attack kills 3 in Russian-held Luhansk", "RIA"),
    (36, "Zelensky: soldier pay to reach 40,000 hryvnias from Jan 1", "Ukrinform"),
    (37, "Trump renames California forest after John Wayne", "White House"),
    (38, "Tianwen-2 samples asteroid Kamo'oalewa", "CNSA / Xinhua"),
    (39, "Thailand National Day honours late King Bhumibol", "Bangkok Post"),
    (40, "Belgium coalition under budget pressure; talks called", "Reuters"),
    (41, "AfD seeks its first state premier in Saxony-Anhalt", "Reuters"),
    (42, "Greece opens a new chapter in Abu Dhabi with MBZ", "ANA"),
]

LEFT_OUT = [
    "F-16 crash near Hormuz (4 Dec)",
    "US jobs -6,000, Nov report (4 Dec)",
    "Bolton jailed 6 months (4 Dec)",
    "Fujian tunnel fire, 26 dead (3 Dec)",
    "Papua unrest toll 62 (4 Dec)",
    "Sarov blast, 5 killed (4 Dec)",
    "Tunisia boat, 23 dead (4 Dec)",
    "Kyiv day of mourning, 13 (4 Dec)",
    "Nigeria Plateau attacks (3-4 Dec)",
    "KOSPI -5.0% (4 Dec)",
]

NUMBERS = [
    ("1.1M", "GAMBIA VOTERS"),
    ("4", "KILLED IN UKRAINE"),
    ("8", "KILLED, REKO DIQ"),
    ("950+", "SECURED, REKO DIQ"),
    ("$41,399", "BITCOIN LOW"),
    ("3-0", "CHELSEA WIN"),
    ("40\u00b0C", "SYDNEY HEAT"),
    ("17", "DRONES DOWN MOSCOW"),
]

# ---------------------------------------------------------------- map data
# Coarse continent outlines (lon, lat), hand-drawn.
CONTINENTS = [
    [(-168, 66), (-140, 70), (-125, 71), (-110, 68), (-95, 69), (-85, 66), (-75, 62), (-65, 60), (-55, 52), (-60, 47), (-70, 42), (-75, 35), (-80, 32), (-85, 29), (-90, 29), (-97, 26), (-105, 22), (-110, 23), (-115, 30), (-125, 40), (-125, 49), (-140, 60), (-155, 58), (-165, 60)],
    [(-80, 9), (-75, 11), (-62, 11), (-52, 5), (-50, 0), (-35, -8), (-40, -20), (-48, -28), (-58, -35), (-65, -41), (-70, -50), (-74, -54), (-73, -40), (-72, -20), (-77, -12), (-81, -5), (-80, 3)],
    [(-10, 36), (-9, 43), (-2, 48), (-4, 50), (0, 51), (5, 53), (8, 57), (10, 59), (18, 56), (21, 55), (28, 59), (30, 60), (23, 65), (18, 69), (25, 71), (30, 70), (40, 68), (45, 65), (40, 60), (48, 55), (40, 50), (35, 45), (28, 41), (23, 40), (19, 42), (12, 44), (8, 44), (3, 43), (-2, 37), (-6, 36)],
    [(-17, 15), (-16, 21), (-10, 31), (-5, 35), (0, 36), (10, 37), (11, 34), (20, 32), (30, 31), (32, 31), (35, 28), (37, 22), (40, 15), (43, 12), (48, 11), (51, 12), (46, 5), (41, -2), (40, -10), (36, -18), (32, -26), (31, -29), (30, -32), (28, -33), (20, -35), (17, -32), (15, -27), (12, -18), (13, -10), (12, 4), (-8, 5), (-13, 8), (-17, 12)],
    [(30, 70), (40, 68), (50, 69), (60, 70), (70, 72), (80, 73), (90, 75), (100, 77), (110, 74), (120, 73), (130, 72), (140, 72), (150, 70), (160, 69), (170, 67), (178, 65), (170, 60), (162, 56), (158, 52), (150, 60), (142, 55), (140, 50), (135, 43), (130, 40), (127, 38), (122, 38), (120, 32), (118, 25), (110, 20), (105, 10), (100, 8), (98, 15), (95, 16), (92, 22), (88, 22), (85, 19), (80, 15), (77, 8), (75, 20), (72, 22), (66, 25), (62, 25), (58, 26), (55, 26), (52, 28), (48, 30), (44, 29), (40, 31), (38, 35), (35, 36), (32, 36), (30, 42), (35, 44), (40, 45), (42, 48), (45, 50), (48, 52), (50, 55), (55, 58), (60, 60)],
    [(113, -22), (114, -30), (115, -35), (120, -34), (125, -32), (130, -32), (132, -12), (136, -15), (142, -11), (146, -19), (150, -23), (153, -27), (153, -32), (150, -37), (146, -39), (140, -38), (135, -35), (130, -32), (124, -33), (118, -35), (114, -30)],
    [(130, 31), (133, 34), (137, 35), (140, 38), (142, 42), (144, 44), (141, 40), (139, 37), (135, 33)],
    [(95, 5), (100, 0), (105, -5), (110, -7), (115, -8), (120, -10), (125, -9), (130, -3), (135, -4), (140, -8), (138, -2), (132, 0), (128, 2), (122, 0), (117, 0), (112, -2), (106, -6), (100, -2)],
    [(167, -45), (170, -42), (174, -39), (177, -38), (175, -41), (172, -43), (168, -46)],
    [(-20, 64), (-18, 66), (-14, 65), (-22, 64)],
]

# pin display offsets (dx, dy in px) to keep overlapping pins distinct
PIN_OFFSETS = {
    5: (0, 90),    # Riyadh: move down, away from Doha
    8: (0, -90),   # Doha: move up
    14: (70, -70), # central Europe: up-right, away from London
    15: (-70, 0),  # London: left
    10: (0, -40), # KwaZulu-Natal: up onto the coast, leader to true point
}
