# ---------------------------------------------------------------- data
# All facts verified as Saturday 5 December 2026, carried over from v2's
# verified story set. Numbers/badges: CONFIRMED = 2+ outlets, OFFICIAL =
# government/institution source, REPORTED = single source, CLAIM = unverified.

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
PURPLE = (110, 60, 160)
BLUE = (30, 90, 180)

BADGE_FILL = {"CONFIRMED": GREEN, "OFFICIAL": BLUE, "REPORTED": ORANGE,
              "CLAIM": PURPLE}

# Heroes: 3 big cards, ordered by news importance.
HEROES = [
    dict(num=1, region="UKRAINE", topic="WAR", label="4 KILLED",
         scene="blast",
         head="Russian strikes kill 4 as blackouts grip Ukraine",
         body="Missiles and drones hit Kyiv and Kaniv overnight; the dam road is shut. Ukrenergo runs all-day hourly cuts.",
         why="Fifth straight day of strikes on Kyiv; power cuts cover most regions.",
         src="Kyiv Independent / AP", badge="CONFIRMED", lon=30, lat=50),
    dict(num=2, region="GAMBIA", topic="ELECTION", label="1.1M VOTERS",
         scene="vote",
         head="Gambians vote as Barrow seeks third term",
         body="Over 1.1m voters cast marbles into drums at 1,773 polling stations. Polls close 5pm; results due Sunday.",
         why="First test of Barrow's term-limit promise after a decade in power.",
         src="AllAfrica / Reuters", badge="CONFIRMED", lon=-16.6, lat=13.45),
    dict(num=3, region="USA", topic="JUSTICE", label="1ST SINCE 1961",
         scene="court",
         head="Fort Hood carries out first military execution since 1961",
         body="Ex-Maj. Nidal Hasan dies by firing squad at 1pm CST for the 2009 shooting that killed 13.",
         why="First US military execution in 65 years, first by firing squad since WWII.",
         src="Reuters / AP", badge="CONFIRMED", lon=-97.8, lat=31.1),
]

# Small cards: 10, ordered by news importance.
SMALL = [
    dict(num=4, region="PAKISTAN", topic="ATTACK", label="8 KILLED",
         scene="mine",
         head="Gunmen storm Reko Diq mine, 8 killed",
         body="BLF attack at dawn; 950+ secured, 24 hostages remain.",
         src="CNN / Reuters", badge="CONFIRMED", lon=62, lat=29),
    dict(num=5, region="SAUDI ARABIA", topic="SECURITY", label="INTERCEPTED",
         scene="missile",
         head="Saudi defences destroy Houthi missile",
         body="Coalition intercepts a ballistic missile early Saturday.",
         src="Reuters", badge="REPORTED", lon=47, lat=25),
    dict(num=6, region="MARKETS", topic="CRYPTO", label="$41,399",
         scene="coin",
         head="Bitcoin crashes below $42,000 in a day",
         body="Down 13.8% to $41,399; $3.8bn liquidated in 24 hours.",
         src="Reuters", badge="REPORTED", lon=-74.0, lat=40.7),
    dict(num=7, region="INDIA", topic="AVIATION", label="6 DAYS",
         scene="plane",
         head="SpiceJet halts scheduled flights for six days",
         body="Cash-strapped carrier suspends schedules 5-10 Dec.",
         src="Reuters", badge="REPORTED", lon=77, lat=28),
    dict(num=8, region="QATAR", topic="DIPLOMACY", label="DOHA",
         scene="forum",
         head="24th Doha Forum opens on 'Global Trust'",
         body="Guterres, Banga, Steinmeier and Gulf leaders open talks.",
         src="Gulf Times / Anadolu", badge="CONFIRMED", lon=51, lat=25),
    dict(num=9, region="AUSTRALIA", topic="WEATHER", label="40\u00b0C",
         scene="fire",
         head="Total fire bans grip Sydney in 40\u00b0C heat",
         body="Extreme fire alerts across Greater Sydney in El Nino heat.",
         src="Malay Mail", badge="REPORTED", lon=151, lat=-34),
    dict(num=10, region="SOUTH AFRICA", topic="WEATHER", label="GALES",
         scene="storm",
         head="Gales and hail batter KwaZulu-Natal coast",
         body="Storms fell trees and ripped roofs after SAWS alerts.",
         src="The Citizen", badge="REPORTED", lon=31, lat=-30),
    dict(num=11, region="BOLIVIA", topic="UNREST", label="DAY SIX",
         scene="blockade",
         head="Diesel-subsidy strike hits day six",
         body="Transport unions hold blockades in Santa Cruz and Potosi.",
         src="Rio Times", badge="REPORTED", lon=-64, lat=-17),
    dict(num=12, region="VENEZUELA", topic="POLITICS", label="COROMOTO",
         scene="rally",
         head="Gonzalez and Machado rally at Coromoto",
         body="Days after returning from exile, Gonzalez joins Machado.",
         src="El Pais", badge="REPORTED", lon=-66, lat=10),
    dict(num=13, region="ENGLAND", topic="FOOTBALL", label="3-0",
         scene="football",
         head="Chelsea thrash Liverpool 3-0 at Stamford Bridge",
         body="Caicedo 17', Emegha 82', Estevao 87'; Barcola sent off.",
         src="NBC Sports", badge="CONFIRMED", lon=0, lat=51),
]

# Also panel: 17 more, numbered 14-30. Total stories = 30.
ALSO = [
    (14, "Modi and Shah lead 61st police summit at Tirupati", "PTI", "OFFICIAL"),
    (15, "SpaceX targets Falcon 9 NROL-132 launch from Vandenberg", "SpaceX", "OFFICIAL"),
    (16, "Abu Dhabi qualifying sets the final F1 grid", "Formula 1", "OFFICIAL"),
    (17, "Tokyo Grand Slam opens two days of judo bouts", "IJF", "OFFICIAL"),
    (18, "Jamaica face Canada in the Houston final", "Concacaf", "OFFICIAL"),
    (19, "Orlando Pirates host RS Berkane in CAF Champions League", "CAF", "OFFICIAL"),
    (20, "NBA Cup quarterfinals: Celtics-Pistons, Grizzlies-Blazers", "NBA", "OFFICIAL"),
    (21, "Georgia-Texas in the SEC, Indiana-UCLA in the Big Ten", "NCAA", "OFFICIAL"),
    (22, "Tianwen-2 samples asteroid Kamo'oalewa", "CNSA / Xinhua", "CONFIRMED"),
    (23, "NZ fire risk rises as 35C heat meets west gales", "FENZ", "OFFICIAL"),
    (24, "World Soil Day targets soil compaction to lift yields", "UN", "OFFICIAL"),
    (25, "First full day of Hanukkah; candles at dusk", "Time and Date", "REPORTED"),
    (26, "Saudi Arabia announces military response against Houthis", "Open Chronicle", "CLAIM"),
    (27, "Tanker attacked near Fujairah as Red Sea fears grow", "Open Chronicle", "CLAIM"),
    (28, "Trump renews call for a $1.5 trillion defence budget", "Reuters", "REPORTED"),
    (29, "MI6 chief warns of AI risks to national security", "Reuters", "REPORTED"),
    (30, "Al Sharaa speaks at Doha Forum on displaced Syrians", "TRT World", "REPORTED"),
]

# Timeline: times grounded in the verified data (UTC).
# Reko Diq "at dawn" ~06:30 PKT = 01:30 UTC; Gambia polls 08:00-17:00 GMT;
# Chelsea 12:30 GMT kick-off; Bitcoin low 8:05am ET = 13:05 UTC;
# Hasan 1pm CST = 19:00 UTC.
TIMELINE = [
    ("01.30", "Reko Diq attack"),
    ("08.00", "Polls open"),
    ("12.30", "Chelsea v Liverpool"),
    ("13.05", "Bitcoin $41,399"),
    ("17.00", "Polls close"),
    ("19.00", "Hasan executed"),
]

# Numbers strip: (figure, label, story number)
NUMBERS = [
    ("1.1M", "GAMBIA VOTERS", 2),
    ("4", "KILLED IN UKRAINE", 1),
    ("8", "KILLED, REKO DIQ", 4),
    ("$41,399", "BITCOIN LOW", 6),
    ("3-0", "CHELSEA WIN", 13),
    ("40\u00b0C", "SYDNEY HEAT", 9),
]

# Events deliberately excluded because they are NOT 5 Dec 2026.
LEFT_OUT = [
    ("F-16 down near Hormuz", "4 Dec"),
    ("Sarov blast", "4 Dec"),
    ("Fujian tunnel fire", "3 Dec"),
    ("US jobs report", "4 Dec"),
    ("Germany service-law vote", "5 Dec 2025"),
]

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

# Pin display offsets (dx, dy in map px) to keep overlapping pins distinct.
# Riyadh (5) and Doha (8) share almost the same point.
PIN_OFFSETS = {
    1: (4, -10),  # Kyiv: disc up off the Black Sea coast, leader to true point
    5: (-14, -6),
    8: (-4, -16),
    7: (12, -8),
    10: (0, -8),
    13: (10, -8),
}
