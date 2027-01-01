"""The rule set that decides which past games enter the archive.

Kyle's definitions, settled 2026-09-09. Two dimensions that may overlap:
TV SLOTS (a recurring broadcast window) and BIG GAMES (ranking-driven), plus
Power Five conference championships. Postseason (bowls, CFP, NCAA tournament)
is excluded everywhere -- that is ESPN season type 3.
"""

import re

DOW = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
DAY_FULL = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday",
            "Saturday", "Sunday"]

# ESPN conferenceId, verified historical: ESPN returns the conference the team
# was IN at the time of the game (USC reads Pac-12 in 2021, Big Ten in 2025).
# hockey has no ESPN conference id on its schedules; "B1GH" is harvest's own
BIG_TEN = {"CFB": "5", "CBB": "7", "CHK": "B1GH"}
# the view a team card belongs to, by its focus team (app.js reads this)
TEAM_VIEWS = {"130": "michigan", "172": "cornell"}
# Football has five power conferences; basketball has SIX -- the Big East is
# a major basketball conference with no football to speak of. His "Power
# Five/Six", 2026-09-09.
POWER5 = ["ACC", "Big Ten", "Big 12", "SEC", "Pac-12"]
POWER6 = POWER5 + ["Big East"]


# THE PAC-12 WAS A POWER CONFERENCE THROUGH 2023 AND IS NOT ONE NOW (his
# catch 2026-11-30, by way of championship weekend). The league wearing the
# name in 2026 is the rebuilt one -- Boise State, San Diego State, Utah State
# -- and it plays a title game ESPN labels "Pac-12 Championship" in exactly
# the words it used for the old one, so the name alone cannot tell them apart.
# The ten real Pac-12 title games, 2014 through 2023, are untouched. 2024 and
# 2025 have none to argue about: the conference was down to two members and
# played no championship at all. Only the season separates them.
PAC12_LAST_POWER = 2023


def power_conferences(sport, season=None):
    """The power conferences, as of `season` when one is given."""
    base = POWER6 if sport == "CBB" else POWER5
    if season is not None and season > PAC12_LAST_POWER:
        return [c for c in base if c != "Pac-12"]
    return base


def _mins(d):
    return d.hour * 60 + d.minute


# ESPN abbreviates these schools; he wants them spelled out. UNLV and UConn go
# the other way -- ESPN's all-caps forms become ordinary words.
NAME_OVERRIDES = {
    "BYU": "Brigham Young", "LSU": "Louisiana State",
    "SMU": "Southern Methodist", "TCU": "Texas Christian",
    "UCF": "Central Florida", "USF": "South Florida",
    "USC": "Southern California", "UNLV": "Unlv", "UConn": "Connecticut",
    "App State": "Appalachian State", "VCU": "Virginia Commonwealth",
    # ...and these join UNLV in Proper case (his call 2026-09-14). ALL CAPS is
    # his marking for a win in a capitalised season, so an acronym wearing them
    # is ambiguous -- these read as ordinary words instead.
    "UTEP": "Utep", "NJIT": "Njit",
}


# Names that depend on the SEASON. UCLA reads "Ucla" before 2023, in the same
# spirit as Unlv -- an all-caps acronym only earns its capitals once the team
# is Big Ten, where caps carry meaning. UCLA joined for 2024, so 2023 and
# earlier read "Ucla".
SEASON_NAMES = {"26": {"before": 2024, "name": "Ucla"}}


# Names changed ONLY ON THE PAGE, by team id, as the file is written (his call
# 2026-09-17). They cannot go in NAME_OVERRIDES: the harvest matches USCHO's
# schedules and polls by name, and "Rochester Institute Tech" matches nothing.
DISPLAY_BY_ID = {"2022": "American Intl", "178": "Rochester Institute Tech",
                 "nba-12": "LA Clippers"}          # "LA" alone (his call 2026-09-28)

# A FRANCHISE THAT MOVED (his call 2026-09-28). ESPN hands out TODAY'S crest
# and colours whatever season a game was played in, so the Nets wore Brooklyn
# black through the series the Pistons beat them in, in New Jersey. Each entry
# is the identity worn up to and including `last`, written onto those games'
# own team sides as they are harvested -- the team list itself still describes
# the club as it stands now.
TEAM_ERAS = {
    "nba-17": [{"last": 2011, "short": "New Jersey", "color": "ce1141",
                "logo": "https://a.espncdn.com/i/teamlogos/nba/500-dark/njn.png"}],
}

# ...and a club ESPN carries no colour for at all: the Coyotes' brick red,
# which left every Red Wings series against them washed grey (2026-09-28)
TEAM_COLORS = {"nhl-24": "862633"}


def display_name(location):
    return NAME_OVERRIDES.get(location, location)


# In the New York and Los Angeles metros the VENUE is what people say, not the
# municipality -- nobody calls it a Bronx game or an Inglewood game. ESPN files
# those under the borough or suburb, so a game in one of these cities shows its
# venue instead: Madison Square Garden, Yankee Stadium, MetLife Stadium,
# Barclays Center, Intuit Dome.
VENUE_METROS = {
    # New York
    "New York", "Bronx", "Brooklyn", "Queens", "East Rutherford", "Newark",
    "Uniondale", "Harrison", "Elmont",
    # Los Angeles
    "Los Angeles", "Inglewood", "Pasadena", "Carson", "Anaheim",
    # Chicago
    "Chicago", "Evanston", "Rosemont",
    # Detroit (his call 2026-09-11): Ford Field, Little Caesars Arena
    "Detroit",
}


# Cities ESPN names in a way he does not want read back.
# NATIONAL TV for the Detroit teams' regular seasons (his definition,
# 2026-09-22): broadcast and cable networks, plus Apple TV, Peacock and Prime
# Video. NOT the league channels (MLB Network, NBA TV, NHL Network), ESPN+,
# Hulu, HBO Max or Disney+, and nothing regional. The order is the order a
# header prefers when a game lists more than one.
# SHOOTOUTS USCHO LEAVES UNNAMED (his answers 2026-09-22): who won, by game
# id, from his own memory. False is a shootout lost; None means the game was
# no shootout at all -- 10/12/2024 at Arizona State ended in overtime.
# THE EXTRA SESSION, when it was not a shootout (his call 2026-09-22): every
# Big Ten game has a winner, and before 2025-26 the conference decided a tied
# game in 3-on-3 overtime for its extra point. True = Michigan won it.
EXTRA_POINT = {
    "381123130": True,    # 11/23/2018 vs Wisconsin  -- Michigan scores in 3x3 OT
    "381207130": True,    # 12/7/2018  vs Minnesota  -- Michigan scores in 3x3 OT
    "390223130": False,   # 2/23/2019  vs Ohio State -- Ohio State scores in 3x3 OT
    "400118213": True,    # 1/18/2020  at Penn State -- Michigan scores in 3x3 OT
    "391108130": False,   # 11/8/2019  vs Minnesota -- his answer, nothing in the data
    # 12/31/2018 vs Michigan State, the GLI third-place game, stays a TIE:
    # a consolation game decides nothing (his call 2026-09-22)
}

SHOOTOUT_FIX = {
    # True = shootout won, False = shootout lost, None = NO SHOOTOUT at all
    "331229311": True,    # 12/29/2013 Cornell at Maine (Florida College Classic)
    "501483702": True,    # 12/30/2022 Cornell vs American Intl
    "400118213": None,    # 1/18/2020  Michigan at Penn State -- 3x3 OT, not a shootout
    "381123130": None,    # 11/23/2018 Michigan vs Wisconsin -- 3x3 OT
    "381207130": None,    # 12/7/2018  Michigan vs Minnesota -- 3x3 OT
    "390223130": None,    # 2/23/2019  Michigan vs Ohio State -- 3x3 OT
    "381232392": False,   # 12/30/2018 Michigan vs Michigan Tech, GLI semifinal -- Tech 2-1
    "400106507": False,   # 1/4/2020   Cornell at Providence (Fortress Invitational)
    "501485894": False,   # 2/11/2023  Cornell at Colgate
    "501489293": False,   # 2/16/2023  Michigan at Ohio State
    "501489299": False,   # 2/24/2023  Michigan vs Notre Dame
    "401599000": False,   # 10/21/2023 Michigan vs Ohio State
    "401623980": False,   # 12/30/2023 Cornell at Arizona State
    "401712129": None,    # 10/12/2024 Michigan at Arizona State -- overtime, no shootout
    # double-overtime PLAYOFF games ESPN marked SO (his call 2026-09-22)
    "320309172": None,    # 3/9/2012   Cornell vs Dartmouth, ECAC quarterfinal
    "330319514": None,    # 3/17/2013  Cornell at Quinnipiac, ECAC quarterfinal
    "340320130": None,    # 3/20/2014  Michigan vs Penn State, Big Ten quarterfinal
}

# THE CONFERENCE FILTER (his call 2026-09-24). A game carries the conference
# each team was in THAT SEASON -- ESPN's own id for football and basketball,
# USCHO's code for hockey -- so these maps only have to name them. The app
# groups by NAME, which is what lets Combined mix the three sports.
CONF_LABEL = {
    "CFB": {"1": "ACC", "4": "Big XII", "5": "Big Ten", "8": "SEC", "9": "Pac-12",
            "12": "CUSA", "15": "MAC", "17": "Mountain West", "18": "Independent",
            "37": "SBC", "151": "American"},
    "CBB": {"2": "ACC", "3": "Atlantic 10", "4": "Big East", "7": "Big Ten", "8": "Big XII",
            "11": "CUSA", "12": "Ivy", "14": "MAC", "18": "MVC", "21": "Pac-12",
            "23": "SEC", "29": "WCC", "44": "Mountain West", "62": "American"},
    # USCHO's codes, mapped to the names he uses
    "CHK": {"B1GH": "Big Ten", "ECAC": "ECAC", "HEA": "Hockey East", "NCHC": "NCHC",
            "WCHA": "WCHA", "AHA": "Atlantic", "CCHA": "CCHA", "CHA": "CHA"},
}
# USCHO conference code -> the code kept on a game
USCHO_CONF = {"b10": "B1GH", "ec": "ECAC", "he": "HEA", "nt": "NCHC", "wc": "WCHA",
              "ah": "AHA", "cc": "CCHA", "cc2": "CCHA", "ch": "CHA"}

# A SCHOOL ESPN HAS NO CREST FOR (his call 2026-09-28). Alabama Huntsville
# dropped hockey in 2021 and ESPN never carried a logo for it -- both the dark
# and the plain variant 404 -- which left Cornell's four meetings with a broken
# image. The school's own athletics site serves one, hotlinked exactly as every
# ESPN crest is.
CREST_OVERRIDES = {
    # Michigan State: white. The green helmet sank into the dark card (his call 2026-12-31)
    "127": "https://a.espncdn.com/i/teamlogos/ncaa/500-dark/127.png",
    "2008": "https://uahchargers.com/images/logos/site/site.png",   # Alabama Huntsville
}

PRO_NATIONAL = ["FOX", "ABC", "NBC", "CBS", "ESPN", "TNT", "TBS", "FS1", "ESPN2",
                "NBCSN", "truTV", "CNBC", "USA Net", "USA", "Versus", "OLN",
                "Apple TV", "Apple TV+", "Peacock", "Prime Video", "Netflix",
                "YouTube", "Roku", "Facebook Watch"]
# from when (the season's starting year) each team's national games are kept
PRO_NATIONAL_FROM = {"mlb-6": 2011, "nba-8": 2013, "nhl-5": 2013}
# THE RED WINGS' TWO OLD RIVALS (his call 2026-11-08): every Chicago and every
# Colorado game from 2013-14 on, whatever network carried it. National TV is
# otherwise the only thing that keeps a regular-season game (the map above),
# and it was keeping barely one of these a season out of the five or six
# played -- the rivalry read as a scattering.
PRO_RIVALS = {"nhl-5": (2013, {"4", "17"})}        # Blackhawks, Avalanche
# ...AND THE FIRST WIN OVER AN EXPANSION TEAM (his call 2026-11-08). Two have
# arrived inside any of these archives, both in the Red Wings': Vegas in
# 2017-18 and Seattle in 2021-22. THE FIRST WIN ONLY -- every meeting after it
# needs a reason of its own, like any other game.
PRO_EXPANSION = {"nhl-5": {"37", "124292"}}        # Golden Knights, Kraken

CITY_OVERRIDES = {"Washington": "Washington DC",
                  # Uncasville read "Connecticut" until 2026-11-09; he wants
                  # the building, which is what anyone calls that arena
                  "Uncasville": "Mohegan Sun",
                  # ESPN spells it out; every other St. Paul here is short
                  "Saint Paul": "St. Paul",
                  # the 2024 hockey regional: he calls it St. Louis
                  "Maryland Heights": "St. Louis",
                  "Cincinatti": "Cincinnati",            # USCHO's spelling
                  # the 2012 Armed Forces Classic was played at Ramstein Air
                  # Force Base, which names a country more usefully than a town
                  # (his call 2026-10-14)
                  "Ramstein": "Germany"}


# MICHIGAN view (his call 2026-09-11): every Michigan game from 2011 on (the
# 2011-12 basketball season on) gets a view of its own -- one opponent per card,
# with his own details from michigan.csv and ratings.csv. It began as a trial
# on 2023 football and 2025-26 basketball.
MICHIGAN = "130"
# CORNELL (his plan, 2026-09-16): hockey from 2009-10, and basketball from
# 2009-10 for its Ivy League and NCAA Tournament games only
CORNELL = "172"
CORNELL_SEASONS = {"CHK": set(range(2009, 2027)), "CBB": set(range(2009, 2027))}
# the conference whose names Cornell's cards capitalise, as Michigan's do the
# Big Ten's -- harvest's own codes, since ESPN's schedules carry no conference
CORNELL_CONF = {"CHK": "ECAC", "CBB": "12"}      # 12 is ESPN's Ivy League
ECAC_HOCKEY = {"Brown", "Clarkson", "Colgate", "Cornell", "Dartmouth", "Harvard",
               "Princeton", "Quinnipiac", "Rensselaer", "St. Lawrence", "Union", "Yale"}
IVY = {"Brown", "Columbia", "Cornell", "Dartmouth", "Harvard", "Pennsylvania",
       "Penn", "Princeton", "Yale"}
# EVERY ONE OF THESE RANGES HAS TO REACH THE SEASON NOW BEING PLAYED. Football
# and hockey were carried forward to 2026-27 and basketball was not, which cost
# the Michigan Basketball view its first two results of 2026-27 (caught
# 2026-11-07). A Michigan game is only MARKED as one when its season is named
# here; the games still ahead come off the team schedule, which asks nothing of
# this map, so the view looked right until the opener was played -- then the
# Oakland win vanished (nothing else kept it) and the UConn loss stayed on the
# College view alone, with no focus team. The symptom is always the same: the
# schedule is there, the results are not.
MICHIGAN_SEASONS = {"CFB": set(range(2011, 2027)), "CBB": set(range(2011, 2027)),
                    # hockey from 2013-14 (his call 2026-09-16), through the
                    # season now starting
                    "CHK": set(range(2013, 2027))}

# How far an opponent went in the CFP or the NCAA Tournament, written the way
# his sheet writes it: [Qtrs], [Semis], [Champs].
FINISH_SHORT = {"First Four": "First Four", "Round 1": "Rd 1", "Round 2": "Rd 2",
                # spelled out (his call 2026-09-18); the card shortens them
                # to S16 / E8 only when the line would not fit
                "Round 3": "Rd 3", "Sweet Sixteen": "Sweet Sixteen",
                "Elite Eight": "Elite Eight", "Final Four": "Final Four",
                "Quarters": "Qtrs", "Semis": "Semis", "Championship": "Final"}


# ...except these arenas inside those metros, which read as the city (his
# call 2026-09-11)
# ...and BARCLAYS CENTER, which he wants read as Brooklyn wherever it turns up
# (2026-09-14) -- ESPN already calls the city Brooklyn, so dropping the venue
# substitution is the whole fix
# ...and Northwestern's lakefront ground, whose full name he never wants on a
# card at all (his call 2026-09-20): it names no city and no chip of its own.
# NOT_OFFSITE keeps it off the location chip as well -- Northwestern played
# few enough games there for the rare-venue rule to mistake it for a Wrigley.
NOT_OFFSITE = {"Northwestern Medicine Field at Martin Stadium"}
CITY_NOT_VENUE = {"Credit Union 1 Arena", "Barclays Center",
                  "Northwestern Medicine Field at Martin Stadium"}

# The 2021 NCAA Tournament was played entirely in Indiana, so those cards carry
# venues rather than cities -- in the short form he uses (his call 2026-09-14).
BUBBLE_VENUE = {"Mackey Arena": "Mackey",
                "Lucas Oil Stadium": "Lucas Oil",
                "Gainbridge Fieldhouse": "Gainbridge"}


def tourney_city(city, venue, stage, season):
    """The location on an NCAA Tournament card: the CITY, never the venue --
    a Sweet Sixteen belongs to Chicago, not to the United Center (his call
    2026-09-13), and the Big Ten Tournament goes the same way (2026-09-14).
    The 2020-21 NCAA tournament is the exception: every round was in Indiana,
    so only the venue separates them.
    """
    if stage and stage.startswith(("NCAA Tournament", "Big Ten Tournament")):
        if season == 2020 and stage.startswith("NCAA Tournament"):
            # the 2021 bubble: every round in Indiana, so the VENUE is what
            # separates them -- shortened to the name he uses (2026-09-14)
            return BUBBLE_VENUE.get(venue, venue) or CITY_OVERRIDES.get(city, city)
        return CITY_OVERRIDES.get(city, city)
    return display_city(city, venue)


def display_city(city, venue=None):
    if city in VENUE_METROS and venue and venue not in CITY_NOT_VENUE:
        return venue
    return CITY_OVERRIDES.get(city, city)


# The order the app lists these in -- his, 2026-09-09, and NOT alphabetical.
# These lists are the display order AND the full vocabulary; harvest.py copies
# them into games.json so the page has one source of truth.
CFB_WINDOWS = ["FOX Big Noon", "CBS B1G Time", "NBC Saturday Night",
               "ABC Saturday", "FOX Friday"]
CBB_WINDOWS = ["FOX Weekend", "CBS Weekend", "NBC Weekend", "ABC Weekend",
               "ESPN Saturday", "B1G Peacock", "Big Monday", "Super Tuesday"]
CFB_TYPES = ["Top 10 Upsets", "Ranked Upsets", "Ranked Games"]
# the last two are the shared championship fallbacks -- see title_fallback
CBB_TYPES = ["Top 5 Upsets", "Top 10 Games", "Ranked Big Ten"]

ORDER = {"CFB": {"types": CFB_TYPES, "windows": CFB_WINDOWS},
         "CBB": {"types": CBB_TYPES, "windows": CBB_WINDOWS}}

# The "Marquee Windows" shortcut -- the games he actually plans a weekend
# around. It used to be a LIST OF WINDOWS the button selected together, with
# Black Friday and show broadcasts riding along on the side; his call
# 2026-09-10 made it a set of rules of its own, so `is_marquee` below is now
# the single definition and the button is a plain on/off.
CFB_MARQUEE = ["FOX Big Noon", "CBS B1G Time", "NBC Saturday Night"]


def is_marquee(sport, nets, d, slots, big_ten=False, tourney=False):
    """Is this one of the games the Marquee button keeps?

    Football is exactly its three windows -- nothing rides along any more.

    Basketball is not a window list at all, because "FOX Weekend" admits any
    FOX game in the January-March stretch, weeknights included. His rule: a
    FOX, CBS or NBC game on a WEEKEND with a Big Ten team, plus FOX Friday and
    FOX Primetime whether or not a Big Ten team is in them.
    """
    if tourney:
        return False          # a conference tournament belongs to no package
    if sport == "CFB":
        return any(w in CFB_MARQUEE for w in slots)
    if d.month not in (1, 2, 3):
        return False          # basketball Marquee stays January-March (his call)
    day, t = DOW[d.weekday()], _mins(d)
    if "FOX" in nets and (day == "Fri" or (day == "Sat" and t >= 19 * 60)):
        return True           # FOX Friday and FOX Primetime, Big Ten or not
    return big_ten and day in ("Sat", "Sun")         and bool(nets & {"FOX", "CBS", "NBC"})

# Windows that stay OUT of the TV Window dropdown (his call 2026-09-10). The
# games keep the window and still appear under "All TV Windows" -- it is the
# filter option that goes, not the games.
HIDDEN_WINDOWS = {"CFB": ["ABC Saturday"],
                  "CBB": ["ABC Weekend", "ESPN Saturday",
                          "Big Monday", "Super Tuesday"]}

# The header line is tinted by the window it belongs to -- his hexes,
# 2026-09-09. Anything not listed keeps the muted default.
# FOOTBALL header tints. ABC Saturday and FOX Friday are deliberately absent:
# he wants those headers plain, and an untinted window keeps the muted default.
# Basketball does NOT tint its header -- it colours the NETWORK text instead,
# see NET_TINT.
HEADER_TINT = {
    "FOX Big Noon": "#ffcb05",
    "CBS B1G Time": "#4b8dff", "NBC Saturday Night": "#0b85c8",
}

# The network text in the meta column, coloured on basketball cards.
NET_TINT = {"FOX": "#ffcb05", "CBS": "#4b8dff", "NBC": "#0b85c8",
            "ABC": "#e52534"}

# Sorting a tie: when two games kick at the same minute, the bigger network
# leads. His order, and it differs by sport only in length.
NET_PRIORITY = {"CFB": ["FOX", "CBS", "NBC", "ABC"],
                "CBB": ["FOX", "CBS", "NBC", "ABC", "ESPN", "Peacock"]}

# CBS B1G Time is the 3:30 window and ONLY that. A wider "any Saturday CBS
# game" rule pulled in Washington-Washington State, UCLA-Hawai'i and a dozen
# 2023 fixtures, which he rejected. USC at Purdue reads 6:45pm in ESPN's data
# because it was WEATHER DELAYED -- that is an override, not a rule.


def thanksgiving(year):
    """US Thanksgiving: the fourth Thursday of November."""
    import datetime as _dt
    d = _dt.date(year, 11, 1)
    d += _dt.timedelta(days=(3 - d.weekday()) % 7)   # first Thursday
    return d + _dt.timedelta(days=21)


def is_black_friday(d):
    return d.date() == thanksgiving(d.year) + __import__("datetime").timedelta(days=1)

# The Army-Navy game is played on a December Saturday afternoon on CBS, which
# makes it a false match for the CBS window every single year (five for five).
# It is the last game of the season and belongs to neither package.
ARMY, NAVY = "349", "2426"
NOTRE_DAME = "87"

# The RIVALS view (his call 2026-09-11) shows games these teams LOST -- Notre
# Dame in football only.
RIVALS_BY_SPORT = {"CFB": {"194", "127", "87"},   # Ohio State, Michigan State, Notre Dame
                   "CBB": {"194", "127"}}         # Ohio State, Michigan State
# ...and a team that counts ONLY for its NCAA Tournament losses (his call
# 2026-09-11): Notre Dame in basketball. It is no rival in any other game, so an
# Ohio State loss to Notre Dame in December still counts as it always did.
RIVALS_NCAA_ONLY = {"CBB": {"87"}}


def is_ncaa_tournament(season_type, headlines):
    return (season_type == 3
            and "basketball championship" in " ".join(h or "" for h in headlines).lower())
# Two of them playing each other stays OUT of that view unless the ESPN game id
# is named here -- "I will have to tell you when to include".
RIVALS_INCLUDE = {
    "401282786",    # 2021 football: Ohio State 56, Michigan State 7 (his call 2026-09-11)
}

# NOTE: "Power Four/Five" scopes which CONFERENCE CHAMPIONSHIP games count
# (see POWER5 and power5_title). It is deliberately NOT a condition on TV
# windows -- a window is a time slot on a network, whoever is playing. An
# earlier version gated windows on it too and he corrected that on 2026-09-09.
# If a narrower rule is ever wanted, note that conference ids differ per sport
# (4 is the Big 12 in football and the BIG EAST in basketball) and that Notre
# Dame is an INDEPENDENT, conference 18, despite being NBC's entire package.


def cfb_slots(nets, d, season, team_ids=(), conf_ids=(), fox_friday_dates=()):
    """Football's windows. Several are era-dependent, because the packages
    moved: no CBS or NBC window before 2023, ABC is primetime-only in 2021-22,
    and FOX Friday does not start until 2024.
    """
    day, t = DOW[d.weekday()], _mins(d)
    out = set()
    if ARMY in team_ids and NAVY in team_ids:
        return out                       # see ARMY, NAVY above
    early = season < 2023
    b1g = "5" in conf_ids

    # FOX Friday is a 2024 package. FS1 deputises only when FOX itself has no
    # Friday game that night and a Big Ten team is playing.
    if season >= 2024 and day == "Fri" and t >= 18 * 60:
        if "FOX" in nets:
            out.add("FOX Friday")
        elif "FS1" in nets and b1g and d.date() not in fox_friday_dates:
            out.add("FOX Friday")

    if "FOX" in nets and day == "Sat" and abs(t - 12 * 60) <= 40:
        out.add("FOX Big Noon")
    if (not early and "CBS" in nets and day == "Sat"
            and abs(t - (15 * 60 + 30)) <= 45):
        out.add("CBS B1G Time")
    if (not early and "NBC" in nets and day == "Sat"
            and abs(t - (19 * 60 + 30)) <= 45):
        out.add("NBC Saturday Night")
    # EVERY Saturday ABC game is in the window. Restricting it to 7-8pm was a
    # misreading -- what he wanted narrowed was the header LABEL, not the
    # window. See cfb_header().
    if "ABC" in nets and day == "Sat":
        out.add("ABC Saturday")
    return out


# 2023 is the ONE season CBS held both packages: its last SEC year and its
# first Big Ten year. Weeks 1-2 are genuinely Big Ten (Ohio State, Michigan-
# UNLV) and weeks 3-13 are all SEC -- Georgia, Alabama, Tennessee, Auburn,
# Texas A&M, eleven games without a Big Ten team. So the 3:30 window reads
# "SEC on CBS" across those weeks (his call 2026-09-12). A one-off: no other
# season splits this way, which is why it is a literal season/week test and
# not a rule.
SEC_ON_CBS = {"season": 2023, "window": "CBS B1G Time", "weeks": (3, 13),
              "label": "SEC on CBS"}


def cfb_header(slots, d, forced=False, season=None, week=None, nets=()):
    """The label after the date on a football card.

    It is USUALLY the window's own name, but ABC is the exception: the window
    holds every Saturday ABC game while the label reads "ABC Primetime" only
    for a 7-9pm kick (his call 2026-09-13, widened from 7-8pm), and nothing at
    all otherwise. `forced` covers a game placed by hand in
    window-overrides.json -- the Clemson-LSU weather delay is recorded at its
    9:40pm restart but was scheduled in primetime.
    """
    # BLACK FRIDAY NAMES ITS WEEK AND NOTHING ELSE (his call 2026-10-12:
    # "for CFB FOX games on Black Friday, don't put FOX FRIDAY in the header
    # but just WEEK # (FRI)"). The Friday after Thanksgiving is its own
    # occasion, not the FOX Friday package -- the same reasoning that keeps
    # Week 1's Friday game out of it, see cfb_opener. The WINDOW stands, so
    # the game still files and filters under FOX Friday; it is the label that
    # goes, exactly as an ABC Saturday game outside primetime carries none.
    # FOX Friday is the only window that can fire on a Friday, so in practice
    # this is the FOX games he named.
    if is_black_friday(d):
        return None
    named = [w for w in CFB_WINDOWS if w in slots and w != "ABC Saturday"]
    if named:
        s = SEC_ON_CBS
        if (season == s["season"] and named[0] == s["window"]
                and week is not None and s["weeks"][0] <= week <= s["weeks"][1]):
            return s["label"]
        return named[0]
    # NBC PRIMETIME (his call 2026-09-25). NBC has no football window before
    # 2023 -- the package was Notre Dame's alone -- so a night game on it went
    # unlabelled. Prior to 2020 it now names itself the way ABC does: Michigan
    # at Notre Dame in 2012, 2014 and 2018.
    if (season is not None and season < 2020 and "NBC" in set(nets)
            and _mins(d) >= 19 * 60):
        return "NBC Primetime"
    if "ABC Saturday" not in slots:
        return None
    t = _mins(d)
    return "ABC Primetime" if (forced or 19 * 60 <= t <= 21 * 60) else None


BROADCAST = {"FOX", "CBS", "NBC", "ABC"}


# THE STAND-INS (his call 2026-09-15). Two sets of football games reach TV
# Windows without belonging to any window: they are never Marquee, and only the
# first of them writes a header.
#
# 1. CBS's 3:30 Saturday game in 2021-22 -- the SEC's game of the week. The
#    WINDOW does not exist in those seasons (CBS buys the Big Ten in 2023), so
#    these games carry no slot and read "SEC on CBS" on the card.
# 2. Every Big Ten HOME game on a broadcast network from 2021 on, whatever the
#    kickoff. This picks up the FOX and CBS games either side of Big Noon and
#    B1G Time, and the weeknight ABC games the Saturday window misses.
SEC_CBS_SEASONS = (2021, 2022)
SEC_CONF = "8"
B1G_HOST_FROM = 2021


def sec_on_cbs(season, nets, d, conf_ids=()):
    """The 3:30 CBS game of a season before the CBS window existed.

    An SEC team has to be in it. The 3:30 slot was the SEC's game of the week,
    but CBS put five other games there in those two seasons -- Army-Navy twice,
    two Air Force games and Arizona-San Diego State -- and none of those is
    "SEC on CBS".
    """
    return (season in SEC_CBS_SEASONS and "CBS" in nets
            and SEC_CONF in set(conf_ids)
            and DOW[d.weekday()] == "Sat"
            and abs(_mins(d) - (15 * 60 + 30)) <= 45)


def b1g_host(season, nets, home_conf, sport="CFB"):
    """A Big Ten team hosting on FOX, CBS, NBC or ABC, 2021 on."""
    return (season >= B1G_HOST_FROM and home_conf == BIG_TEN[sport]
            and bool(set(nets) & BROADCAST))


def cfb_opener(nets, d, week, week0=False, big_ten=False, ranked=False,
               notre_dame=False):
    """Week 0, and the non-Saturday games of Week 1, on a broadcast network.

    His call 2026-09-11. These go on the TV tab under their week alone --
    "WEEK 0" or "WEEK 1" -- and in NO window: a Week 0 noon kick on FOX is not
    FOX Big Noon, and the Week 1 Friday game is not FOX Friday. Harvest clears
    the slots of any game this returns True for, which also keeps it out of
    Marquee.

    Two recurring slots are in whoever plays: the Labor Day weekend Sunday
    night game on ABC, and FOX's Week 1 Thursday or Friday night game. Anything
    else needs a Big Ten team, a ranked team or Notre Dame -- which is what
    leaves out Fresno State-Kansas and Stanford-Hawai'i (both 2025 Week 0).
    """
    if not (week0 or (week == 1 and d.weekday() != 5)):
        return False
    hit = set(nets) & BROADCAST
    if not hit:
        return False
    day = DOW[d.weekday()]
    if day == "Sun" and "ABC" in hit:
        return True
    if day in ("Thu", "Fri") and "FOX" in hit:
        return True
    return big_ten or ranked or notre_dame


CFB_POWER = {"1", "4", "5", "8", "9"}    # ACC, Big 12, Big Ten, SEC, Pac-12
# The same pools by ESPN CONFERENCE ID, per sport, for the NC / nc test below.
# Basketball has six: ACC 2, Big East 4, Big Ten 7, Big 12 8, Pac-12 21, SEC 23.
POWER_CONF_IDS = {"CFB": CFB_POWER, "CBB": {"2", "4", "7", "8", "21", "23"}}
PAC12_ID = {"CFB": "9", "CBB": "21"}
# ESPN stamps a handful of old games with a conference the team did not hold
# that season. San Diego State was MOUNTAIN WEST in 2011, never Pac-12, so the
# id alone would capitalise that game wrongly (his call 2026-09-11).
NC_CONF_WRONG = {("CFB", 2011, "21")}


def nc_power(sport, season, opp_id, conf):
    """True when a NON-CONFERENCE opponent is a power-conference team, or Notre
    Dame, so the Michigan game number reads "NC3" rather than "nc3" (his call
    2026-09-11). The Pac-12 leaves the pool from 2024, when it broke up, which
    is what makes it Power Four in football and Power Five in basketball."""
    if opp_id == NOTRE_DAME:
        return True
    if (sport, season, opp_id) in NC_CONF_WRONG:
        return False
    pool = set(POWER_CONF_IDS[sport])
    if season >= 2024:
        pool.discard(PAC12_ID[sport])
    return conf in pool


def cfb_neutral_kickoff(d, season, neutral, teams):
    """An August or September neutral-site football game between two power
    teams, or with a Big Ten team against anyone (his call 2026-09-11).

    `teams` is [(team id, conference id), ...]. Power is the Power Five through
    2023 and the Power Four from 2024, when the Pac-12 stopped counting; Notre
    Dame counts as power. A conference game qualifies too -- Arkansas-Texas A&M
    in Arlington is exactly this kind of game.
    """
    if not neutral or d.month not in (8, 9):
        return False
    power = CFB_POWER if season <= 2023 else CFB_POWER - {"9"}
    return (all(tid == NOTRE_DAME or conf in power for tid, conf in teams)
            or any(conf == BIG_TEN["CFB"] for _tid, conf in teams))


# Basketball events he wants every year, whatever the network or tip time (his
# call 2026-09-11). Matched inside ESPN's note headline, so a sponsor around the
# name ("State Farm Champions Classic") does not matter. Diamond Cup is a future
# event, listed ahead of its first edition.
CBB_SHOWCASE_EVENTS = ("Champions Classic", "Jimmy V Classic", "CBS Sports Classic",
                       "Jumpman Invitational", "Indy Classic", "Diamond Cup")


def cbb_showcase(headlines):
    text = " ".join(headlines).lower()
    return any(e.lower() in text for e in CBB_SHOWCASE_EVENTS)


# ---------------------------------------------------------------- stage labels
# His header patterns for games that are an EVENT rather than a week
# (2026-09-11), names spelled out: "FIESTA BOWL (SAT)", "CFP | QUARTERS (WED)", "NCAA TOURNAMENT | ROUND 1 (THU)", "BIG TEN
# TOURNAMENT | QUARTERS (FRI)" -- and a football title game with no round to
# show, "BIG TEN CHAMPIONSHIP (SAT)". stage_label returns the part before the
# day; the app adds the day.

# checked in order: "final four" before "final", "semifinal" before "final"
ROUND_NAMES = (("first four", "First Four"), ("1st round", "Round 1"),
               ("first round", "Round 1"), ("2nd round", "Round 2"),
               ("second round", "Round 2"), ("3rd round", "Round 3"),
               ("sweet 16", "Sweet Sixteen"), ("elite 8", "Elite Eight"),
               ("final four", "Final Four"), ("quarterfinal", "Quarters"),
               ("semifinal", "Semis"), ("championship", "Championship"),
               ("final", "Championship"))

# Bowls whose own name survives the sponsor ("Vrbo Fiesta Bowl" -> "Fiesta
# Bowl"). A bowl NAMED for its sponsor ("Guaranteed Rate Bowl") is kept whole.
BOWL_NAMES = ("Rose", "Sugar", "Orange", "Cotton", "Fiesta", "Peach", "Citrus",
              "Gator", "Pinstripe", "Music City", "Las Vegas", "Sun", "Alamo",
              "LA", "Holiday", "Liberty", "Texas", "Armed Forces", "Birmingham",
              "Military", "Independence", "First Responder", "Hawaii",
              "Boca Raton", "New Mexico", "Frisco", "Camellia", "Myrtle Beach",
              "Fenway", "Arizona", "Gasparilla", "Potato", "Motor City",
              "Heart of Dallas", "Poinsettia", "Belk", "New Orleans", "Cure",
              "Celebration", "Bahamas", "St. Petersburg", "Russell Athletic",
              "Foster Farms")


def _round(text):
    for part in reversed([p.strip() for p in text.split(" - ")]):
        low = part.lower()
        for key, name in ROUND_NAMES:
            if key in low:
                return name
    return None


# His own short name for a bowl whose full title is unwieldy (his call
# 2026-09-11). Matched case-blind against the headline, so it holds whether
# ESPN shouts the name or not.
BOWL_SHORT = {"buffalo wild wings bowl": "BWW Bowl"}


def bowl_name(text):
    head = text.split(" - ")[0]
    low = head.lower()
    for key, short in BOWL_SHORT.items():
        if key in low:
            return short
    for b in sorted(BOWL_NAMES, key=len, reverse=True):
        if (b + " bowl").lower() in low:
            return b + " Bowl"
    i = head.find(" Bowl")
    return head[:i + 5] if i >= 0 else head


def _cbb_postseason_event(part):
    low = part.lower()
    if "basketball championship" in low:
        return "NCAA"
    if low.startswith("nit"):
        return "NIT"
    if "cbi" in low:
        return "CBI"
    if "crown" in low:
        return "Crown"
    if low == "cit" or low.startswith("cit "):
        return "CIT"
    if "basketball classic" in low:
        return "Basketball Classic"
    return part


# Before the 12-team CFP, a semifinal was played in a bowl and ESPN headlined
# it as that bowl alone ("Goodyear Cotton Bowl Classic"), so it would read as an
# ordinary bowl. The semifinal hosts rotated on a fixed schedule, by season.
CFP_SEMIFINAL_BOWLS = {2014: ("Rose", "Sugar"), 2015: ("Orange", "Cotton"),
                       2016: ("Fiesta", "Peach"), 2017: ("Rose", "Sugar"),
                       2018: ("Orange", "Cotton"), 2019: ("Fiesta", "Peach"),
                       2020: ("Rose", "Sugar"), 2021: ("Orange", "Cotton"),
                       2022: ("Fiesta", "Peach"), 2023: ("Rose", "Sugar")}

# Until 2016 the NCAA tournament called the First Four the 1st round, so the
# rounds read one higher than they do now. The 2014-15 season is the only one
# in the data that used those names.
NCAA_OLD_ROUNDS = {"Round 1": "First Four", "Round 2": "Round 1", "Round 3": "Round 2"}


def stage_label(sport, season_type, headlines, conf=None, month=None, season=None):
    """The event and round of a postseason, conference-championship or
    conference-tournament game: "Fiesta Bowl", "College Football Playoff |
    Quarters", "NCAA Tournament | Round 1", "Big Ten Tournament | Semis", "Big
    Ten Championship". None for any other game."""
    heads = [h for h in headlines if h]
    if not heads:
        return None
    text = heads[0]
    rnd = _round(text)
    if sport == "CFB":
        if season_type == 3:
            low = text.lower()
            if "college football playoff" in low or low.startswith("cfp"):
                return "CFP" + (" | " + rnd if rnd else "")
            bowl = bowl_name(text)
            if bowl in [b + " Bowl" for b in CFP_SEMIFINAL_BOWLS.get(season, ())]:
                return "CFP | Semis"
            return bowl
        if conf and is_championship(heads):
            return conf + " Championship"
        return None
    if season_type == 3:
        event = _cbb_postseason_event(text.split(" - ")[0])
        if event == "NCAA":
            # ...from 2010-11, when the First Four began: 2009-10's "1st
            # ROUND" is the round of 64 (Cornell's Temple game, 2026-09-16)
            if season is not None and 2010 <= season <= 2014:
                rnd = NCAA_OLD_ROUNDS.get(rnd, rnd)
            event = "NCAA Tournament"
        return event + (" | " + rnd if rnd else "")
    if conf and is_championship(heads) and month in (3, 4):
        return conf + " Tournament | " + (rnd or "Championship")
    return None


# The six bowls that host CFP games short of the final (his call 2026-09-11).
# Such a game names its bowl in the location chip rather than the city --
# Rose Bowl, not Arlington or Pasadena.
CFP_BOWLS = ("Rose Bowl", "Cotton Bowl", "Peach Bowl", "Fiesta Bowl",
             "Orange Bowl", "Sugar Bowl")


def cfp_bowl(season_type, headlines, season=None):
    label = stage_label("CFB", season_type, headlines, season=season)
    if not label or not label.startswith("CFP") or label.endswith("Championship"):
        return None
    bowl = bowl_name([h for h in headlines if h][0])
    return bowl if bowl in CFP_BOWLS else None


def cfb_black_friday(nets, d, season, big_ten=False):
    """Black Friday football -- in the archive and in Marquee, but with NO
    window label.

    Narrowed 2026-09-09 to **ABC in primetime, plus FOX/CBS/NBC games with a
    Big Ten team**; CBS and NBC still only from 2023. That takes the Friday
    slate from 30 games to 10 and drops the Group of Five and afternoon
    filler.
    """
    if not is_black_friday(d):
        return False
    if "ABC" in nets and _mins(d) >= 19 * 60:
        return True
    if not big_ten:
        return False
    if "FOX" in nets:
        return True
    return season >= 2023 and bool(nets & {"CBS", "NBC"})


# THE IVY LEAGUE TITLES CORNELL WON (his call 2026-10-12). The six Ivies play
# each other inside the ECAC and only Cornell's own games are in this app, so
# a title cannot be read off a record the way the ECAC's place can -- the
# seasons are his to give. Each entry is "SPORT-season", the season being the
# year the campaign STARTED: "CHK-2009" is 2009-10.
# His list, 2026-10-12: 2011-12, 2013-14, 2017-18, 2018-19, 2019-20, 2023-24,
# 2025-26.
IVY_TITLES = ["CHK-2011", "CHK-2013", "CHK-2017", "CHK-2018", "CHK-2019",
              "CHK-2023", "CHK-2025"]


def cbb_slots(nets, d, both_big_ten, any_ranked, any_big_ten=False):
    """Basketball's windows -- **November through March** (his call
    2026-09-11, widening January-March). Big Monday and Super Tuesday stay
    January to March: they are conference-season slots, and he left the
    November and December Tuesdays out.

    The four broadcast networks are "Weekend" windows. A FOX or CBS Saturday
    game before 7pm needs a Big Ten team, since those early slots are
    otherwise filler.
    """
    if d.month not in (11, 12, 1, 2, 3):
        return set()
    conference_season = d.month in (1, 2, 3)
    day, t = DOW[d.weekday()], _mins(d)
    out = set()
    # Big Monday and Super Tuesday may carry SEVERAL games a night, unlike
    # ESPN Saturday -- his call. The bracket is 6:00 to 9:30pm.
    if (conference_season and "ESPN" in nets and day in ("Mon", "Tue")
            and 18 * 60 <= t <= 21 * 60 + 30):
        out.add("Big Monday" if day == "Mon" else "Super Tuesday")
    # ESPN Saturday is every ESPN game tipping between 6:00 and 9:30pm (his
    # call 2026-09-10, widening it from the single latest game). Only the
    # latest still carries the "ESPN Primetime" label -- see
    # cbb_header_suffix -- so the window and the label part company here.
    if "ESPN" in nets and day == "Sat" and 18 * 60 <= t <= 21 * 60 + 30:
        out.add("ESPN Saturday")
    for n in ("FOX", "CBS", "NBC", "ABC"):
        if n not in nets:
            continue
        if (n in ("FOX", "CBS") and day == "Sat" and t < 19 * 60
                and not any_big_ten):
            continue
        out.add(n + " Weekend")
    # Peacock is a firehose on its own (it carries every Big Ten home
    # non-conference game), so it is narrowed to the conference weeknight
    # window with a ranked team. Nothing before 2023-24: the package is new.
    if (any("Peacock" in n for n in nets) and both_big_ten
            and day in ("Tue", "Thu") and any_ranked):
        out.add("B1G Peacock")
    return out


def cbb_header_suffix(nets, d, tourney=False, big_ten=False, espn_sat=False,
                      both_big_ten=False, ranked=False):
    """The label on a basketball card. Not a window -- the cards carry no
    window chips at all -- just a name for the slot.

    The FOX and ESPN labels are open to anyone. The broadcast-network labels
    added 2026-09-10 are NOT: they need a Big Ten team, because that is what
    he is browsing for and ABC will put any two teams on a Saturday.
    """
    if tourney:
        return None          # a conference tournament is not a TV slot
    # A DECEMBER CONFERENCE GAME says so (his call 2026-09-13): the Big Ten
    # plays a handful before the new year and they read as ordinary
    # non-conference filler otherwise -- "DECEMBER SATURDAY", not "SATURDAY".
    if d.month == 12:
        # ...BUT NOT AFTER CHRISTMAS (his call 2026-10-14). The label exists to
        # mark the handful of Big Ten games played before the new year as
        # conference games, which they do not otherwise look like. By the 25th
        # that has stopped being a surprise and the words say nothing. 17 of
        # the 53 December Big Ten games lose it, nine of them from 2020-21's
        # compressed season.
        if d.day >= 25:
            return None
        return ("December " + DAY_FULL[d.weekday()]) if both_big_ten else None
    if d.month not in (1, 2, 3):
        return None
    day, t = DOW[d.weekday()], _mins(d)
    if "FOX" in nets and day == "Fri":
        return "FOX Friday"
    if "FOX" in nets and day == "Sat" and t >= 19 * 60:
        return "FOX Primetime"
    # --- his additions 2026-09-10, all of them Big Ten only ---------------
    if big_ten:
        # FOX's Saturday afternoon game, the half of Saturday that Primetime
        # above does not cover.
        if "FOX" in nets and day == "Sat":
            return "FOX Saturday"
        if "CBS" in nets and day == "Sun":
            return "CBS Sunday"
        # ABC and NBC get a label on ANY day, named for the day itself.
        for n in ("NBC", "ABC"):
            if n in nets:
                return n + " " + DAY_FULL[d.weekday()]
    # PEACOCK names its day as well (his call 2026-09-14) -- the Big Ten's
    # weeknight package, and the one Michigan actually plays in, where ESPN's
    # Big Monday and Super Tuesday below have never caught it. The bracket is
    # the B1G Peacock window's own, so the two cannot disagree.
    # ...and it does NOT wait for a ranked team the way the window does (his
    # call 2026-09-14). Those games carry no window at all, so they never reach
    # TV Windows to disagree with one -- they are Michigan-view cards, and there
    # a bare "TUESDAY" said less than it could.
    if (any("Peacock" in n for n in nets) and both_big_ten
            and day in ("Tue", "Thu")):
        return "Peacock " + DAY_FULL[d.weekday()]
    # the same brackets the windows use, so a card's label and its window
    # can never disagree
    # The ESPN Saturday WINDOW takes every 6:00-9:30pm game; this LABEL goes
    # to the latest of them alone (espn_saturday_ids picks it), so the rest
    # fall through to the plain weekday.
    if espn_sat:
        return "ESPN Primetime"
    if "ESPN" in nets and day == "Mon" and 18 * 60 <= t <= 21 * 60 + 30:
        return "ESPN Big Monday"            # the network named (his call 2026-09-16)
    if "ESPN" in nets and day == "Tue" and 18 * 60 <= t <= 21 * 60 + 30:
        return "ESPN Super Tuesday"
    return None


# FOOTBALL ONLY: two teams close enough in the poll that the better-ranked one
# losing is not an upset (his call 2026-09-15). Each band is the range BOTH
# teams have to sit in, with the widest gap that still reads as level. The
# 20-25 band takes any pair inside it; 11-19 allows four spots; 6-10 allows
# two. The top five are deliberately absent -- an upset up there is an upset.
LEVEL_BANDS = [(20, 25, 5), (11, 19, 4), (6, 10, 2)]


def _level(a, b):
    """Are these two ranks level enough that neither can upset the other?"""
    lo, hi = min(a, b), max(a, b)
    # ONE SPOT APART is level wherever it happens (his call 2026-09-20) --
    # #17 over #16 is no upset -- except inside the top five, where every
    # place is worth something
    if hi - lo == 1 and hi > 5:
        return True
    return any(lo >= s and hi <= e and hi - lo <= g for s, e, g in LEVEL_BANDS)


def game_type(sport, rank_win, rank_lose, has_big_ten, p5_title=False,
              b1g_tourney_run=False, postseason=False):
    """The game's category, or None. Kyle's definitions, 2026-09-09 -- and
    they DIFFER by sport, which is why the app's dropdown follows the sport
    toggle. `rank_*` are None when unranked. A game gets at most one category,
    and membership of the Key Games tab is exactly "has one".

    CFB
      Top 10 Upsets   unranked beats a top-10 team, OR anyone beats #1
      Ranked Upsets   the worse-ranked team won, in top-10 v top-10
                      or in ranked v ranked with a Big Ten team -- unless the
                      two are LEVEL (see LEVEL_BANDS), which makes it a
                      Ranked Game whoever won
      Ranked Games    the same two scopes, better-ranked team won

    CBB (a tighter net -- college basketball is far the bigger slate)
      Top 5 Upsets    unranked beats a top-5 team, OR anyone beats #1
      Top 10 Games    top-10 v top-10, either winner
      Ranked Big Ten  any OTHER ranked v ranked with a Big Ten team, EXCEPT
                      the Big Ten Tournament before its Final -- those are
                      tournament games, not regular-season meetings, and he
                      does not want the quarters and semis in that category
                      (`b1g_tourney_run`). They stay in the archive on their
                      conference-tournament billing.

    The upset categories are tested first on purpose: "anyone beats #1" would
    otherwise be swallowed by the ranked-v-ranked cases, and beating #1 is the
    reading he wants.
    """
    top = 10 if sport == "CFB" else 5
    upset_label = "Top %d Upsets" % top
    if rank_lose == 1:                                  # anyone beats #1
        return upset_label
    if rank_lose and rank_lose <= top and rank_win is None:
        return upset_label

    both = rank_win and rank_lose
    if not both:
        if not p5_title:
            return None
        return (title_fallback(rank_win, rank_lose) if sport == "CFB"
                else "Top 10 Games")

    if sport == "CFB":
        top10 = rank_win <= 10 and rank_lose <= 10
        if not (top10 or has_big_ten):
            return title_fallback(rank_win, rank_lose) if p5_title else None
        # LEVEL IS A REGULAR-SEASON IDEA (his call 2026-09-20): in the
        # postseason the rankings are read literally, so a lower-ranked winner
        # is an upset however close the two were
        if rank_win > rank_lose and not (not postseason and
                                         _level(rank_win, rank_lose)):
            return "Ranked Upsets"
        return "Ranked Games"

    if rank_win <= 10 and rank_lose <= 10:
        return "Top 10 Games"
    if has_big_ten and not b1g_tourney_run:
        return "Ranked Big Ten"
    # a basketball final matching nothing is a Top 10 Game (his call)
    return "Top 10 Games" if p5_title else None


def is_title_game(sport, conf, headline):
    """A CHAMPIONSHIP game, as Kyle means it: a Power Five football title game,
    or a Power Five basketball conference tournament FINAL -- "finals only, not
    the rest of the tournaments" (2026-09-09). 23 of each, 46 in all.

    These get two privileges: a category even when no ranking rule fits, and a
    guaranteed place on the TV Windows view even with no broadcast window.
    """
    if not conf:
        return False
    if sport == "CFB":
        return True
    return (headline or "").lower().endswith("- final")


def title_fallback(rank_win, rank_lose):
    """A championship game belongs in Key Games, but plenty match none of the
    ranking rules -- an unranked pair, or a ranked favourite beating an
    unranked team. Those are filed by RESULT: an upset is a Ranked Upset,
    anything else a Ranked Game.

    FOOTBALL ONLY. A basketball final that matches nothing becomes a Top 10
    Game instead -- his call, rather than borrowing football's labels.
    """
    upset = ((rank_lose and not rank_win)
             or (rank_win and rank_lose and rank_win > rank_lose))
    return "Ranked Upsets" if upset else "Ranked Games"


def is_championship(headlines):
    """Any conference title game or playoff round, Power Five or not.

    The Power Four/Five restriction applies to CHAMPIONSHIP GAMES ONLY (his
    correction, 2026-09-09) -- not to TV windows generally. So this catches
    the ones that are NOT Power Five and lets harvest.py strip their window:
    the Mountain West Championship kicks off on a December Friday night and
    lands squarely in FOX Friday, the American Athletic Championship sits in
    ABC Saturday, and the FCS playoff quarterfinals do the same. None of them
    belong to those packages.

    Ordinary regular-season games between the same teams are untouched --
    Boise State at BYU on ABC in September is a real ABC Saturday game.
    """
    # case-blind: before 2021 ESPN wrote "BIG TEN MEN'S TOURNAMENT" in capitals
    for h in headlines:
        low = (h or "").split(" - ")[0].lower()
        if "championship" in low or "tournament" in low or "playoff" in low:
            return True
    return False


def power5_title(headlines, sport="CFB", season=None):
    """Conference championship / tournament game, Power Five only.

    TRAP: ESPN prefixes a sponsor and changes the suffix year to year --
    'Subway ACC Championship Game' -> 'Subway ACC Championship' -> 'ACC
    Championship'; 'New York Life ACC Tournament' -> 'T. Rowe Price ACC
    Tournament'. Matching on a prefix reports ZERO championship games for
    2021 and 2022. Substring on the conference name is the only thing that
    holds. 'FCS Championship' must be excluded explicitly.
    """
    # TRAP 2: before 2021 the headline is in CAPITALS ("BIG TEN MEN'S
    # TOURNAMENT - QUARTERFINAL"), so every test is case-blind -- and the
    # conference is matched as a whole word, since capitals would let "SEC"
    # hide inside other words.
    for h in headlines:
        base = h.split(" - ")[0].upper()
        if "TOURNAMENT" not in base and "CHAMPIONSHIP" not in base:
            continue
        if "FCS" in base:
            continue
        for p in power_conferences(sport, season):
            if re.search(r"(?<![A-Z])" + re.escape(p.upper()) + r"(?![A-Z])", base):
                return p, h
    return None, None
