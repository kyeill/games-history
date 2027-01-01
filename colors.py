"""The colour a win wears, for every team in the archive.

This file holds the team's REAL colour; app.js (`trueFill`) moves it only as far
as white type needs. Wins were a lightened WASH of it until 2026-12-30, which is
the word the older notes here use.

Kept apart from sports-daily's `Colors` sheet tab (Kyle's call 2026-09-09).
Michigan is maize, and app.js paints it undarkened (`winFill`).

Two sources of truth, in order:
  1. OVERRIDES below, for the handful ESPN gets wrong.
  2. ESPN's own `color`, except where it is a desaturated near-black -- nine
     schools return #000000, which every one of them would wash to the same
     grey, so those fall back to ESPN's `alternateColor`.

Regenerate colors.json with `python colors.py --write` after a harvest adds
teams.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "output")

# Only where ESPN is WRONG, not merely dark. Keep this list short: a rule that
# needs many exceptions is the wrong rule.
OVERRIDES = {
    # ESPN carries no colour at all for the Coyotes, so every Red Wings series
    # against them washed grey (his catch 2026-09-28)
    "nhl-24": ("862633", "Phoenix Coyotes: ESPN has no colour; this is the brick red"),
    "183": ("f76900", "Syracuse: ESPN returns navy #000e54; the school is orange"),
    "251": ("bf5700", "Texas: ESPN's #af5c37 is a muddy tan, not burnt orange"),
    # His call 2026-09-09, overruling the note above about washes wanting the
    # darker colour: a Michigan win should read MAIZE, not navy blue.
    "130": ("ffcb05", "Michigan: he wants the winning row yellow, not blue"),

    # YELLOW BELONGS TO MICHIGAN. Every other school whose wash came out yellow
    # is moved to its other colour (2026-09-09). Six of these are black-and-gold
    # schools, so they wash GREY and are not distinguishable from each other --
    # that is the honest trade for keeping maize unique.
    "2026": ("000000", "Appalachian State: black, not the gold"),
    "9": ("8c1d40", "Arizona State: maroon, not the gold"),
    "2116": ("000000", "Central Florida: black, not the gold"),
    "38": ("000000", "Colorado: black, not the gold"),
    "142": ("000000", "Missouri: black, not the gold"),
    "238": ("000000", "Vanderbilt: black, not the gold"),
    "277": ("002855", "West Virginia: navy, not the gold"),
    "2294": ("231f20", "Iowa: black, not the gold"),

    # More black-and-gold (and one navy-and-gold) schools, his list of
    # 2026-09-16. Black washes grey, the same trade as the six above.
    "119": ("000000", "Towson: black, not the gold"),
    "2029": ("000000", "Arkansas-Pine Bluff: black, not the gold"),
    "2670": ("000000", "VCU: black, not the gold"),
    "94": ("000000", "Northern Kentucky: black, not the gold"),
    "338": ("000000", "Kennesaw State: black, not the gold"),
    "2572": ("000000", "Southern Miss: black, not the gold"),
    "28": ("182b49", "UC San Diego: Triton navy, not the gold"),

    # NOTRE DAME IS NAVY everywhere but the Michigan view (his call
    # 2026-09-16), which keeps the antique gold #c99700 for its card wash --
    # that lives in app.js (MICH_WASH), not here. A border he marks "Opponent"
    # there takes this navy.
    "87": ("0c2340", "Notre Dame: navy; the Michigan view washes gold"),
    # his call 2026-09-16: ESPN's #061440 is so dark it washes grey
    "213": ("1e407c", "Penn State: Beaver Blue, bluer than ESPN's near-black navy"),

    # NO COLOUR FROM ESPN AT ALL -- a plain #000000 and no alternate, so these
    # washed the default grey. His colours, picked 2026-09-16 from each
    # school's own palette, never the gold.
    "2124": ("0033a0", "Chaminade: royal blue"),
    "2837": ("002d72", "East Texas A&M: blue"),
    "2222": ("ba0c2f", "Ferris State: crimson"),
    "2273": ("003087", "Hillsdale: blue"),
    "128": ("005a3c", "Northern Michigan: green"),
    "215": ("00653a", "Slippery Rock: green"),
    "284": ("3b2a7a", "Stonehill: purple"),
    "2627": ("4f2d7f", "Tarleton State: purple"),
    # hockey (2026-09-16): ESPN has no colour for Clarkson in any sport
    "2137": ("004f42", "Clarkson: green, not the gold"),
    # ...and these hockey schools ESPN gives only its #000000 placeholder, in
    # every sport. School colours, never the gold; the black-and-gold ones go
    # black, like the rest.
    "2779": ("a6192e", "St. Lawrence: scarlet"),
    "2392": ("000000", "Michigan Tech: black, not the gold"),
    "134": ("7a0019", "Minnesota Duluth: maroon"),
    "2385": ("00573f", "Mercyhurst: green"),
    "2022": ("000000", "American International: black, not the gold"),
    "2364": ("582c83", "Minnesota State: purple"),
    "2528": ("d6001c", "Rensselaer: cherry red"),
    "2594": ("c8102e", "St. Cloud State: red"),
    "2060": ("1b365d", "Bentley: navy"),
    "2815": ("000000", "Lindenwood: black, not the gold"),
    "285": ("003f87", "Lake Superior State: blue, not the gold"),
    "2008": ("0077c8", "Alabama Huntsville: blue"),
    "298": ("236192", "Alaska: blue, not the gold"),
    "2144": ("000000", "Colorado College: black, not the gold"),
    # ESPN gives only their two greys (his call 2026-12-30: purple)
    "2110": ("582c83", "Central Arkansas: the university's own purple"),
    # ESPN offers Georgia Tech only old gold and WHITE, neither usable, so this
    # is the school's real navy rather than an ESPN value.
    "59": ("003057", "Georgia Tech: Tech navy; ESPN's only alternative is white"),
    # The last two hockey schools ESPN has nothing for, taken off their own
    # athletics sites rather than guessed (2026-10-09). sports-daily lightens
    # the Augustana navy for its stripe, where this one would be the page's own
    # background; a wash wants the dark original.
    "1": ("00583d", "Alaska Anchorage: Seawolf green"),
    "2043": ("081e3f", "Augustana (SD): Viking navy"),
    # PRO TEAMS in their other colour (his calls 2026-09-21) -- each is ESPN's
    # own alternateColor for the team
    "mlb-5": ("e31937", "Guardians: red, not the navy"),
    "mlb-2": ("bd3039", "Red Sox: red, not the navy"),
    "mlb-18": ("eb6e1f", "Astros: orange, not the navy"),
    "nfl-14": ("ffd100", "Rams: yellow, not the blue"),
    "nfl-26": ("69be28", "Seahawks: green, not the navy"),
    "nfl-7": ("fc4c02", "Broncos: orange, not the navy"),
    "nba-11": ("ffd520", "Pacers: yellow, not the navy"),
    "nba-18": ("f58426", "Knicks: orange, not the blue"),
}

# THE MICHIGAN VIEW ALONE (his calls 2026-12-30). A black school's card came out
# grey beside every other win, so there the black-and-gold ones wear their gold;
# app.js darkens it until white reads, which leaves it nearer bronze than maize.
# COLLEGE'S CFB AND CBB AND THE RIVALS TAB USE THIS LIST TOO since 2026-12-31 (his
# calls, overruling the one before it). Cornell keeps the black above. Providence is grey on
# both -- black, white and silver is what they are. IOWA LEFT THIS LIST the next
# day ("Iowa's yellow looks bad": darkened, that bright gold turns olive) and is
# black on every tab, its gold in the corner of a filled card. Shipped as "mich"
# in colors.json.
MICH_VIEW = {
    "87": "c99700",      # Notre Dame, antique gold (his call 2026-09-16)
    "2392": "ffcd00",    # Michigan Tech, from its brand guide
    "2815": "b5a36a",    # Lindenwood (PMS 4515)
    "2022": "ffb60f",    # American International (PMS 1235)
    "2670": "ffaf00",    # VCU
    "2026": "ffcd00",    # Appalachian State
    "2116": "b4a169",    # Central Florida
    "119": "ffc229",     # Towson
    "2029": "e0aa0f",    # Arkansas-Pine Bluff
    "299": "eba91b",     # Long Beach State (PMS 124)
    "94": "ffc82e",      # Northern Kentucky
    "38": "cfb87c",      # Colorado
    "338": "fdbb30",     # Kennesaw State
    "2572": "ffc72c",    # Southern Miss
    "142": "f1b82d",     # Missouri (his call 2026-12-31, for College)
    "238": "cfae70",     # Vanderbilt (the same)
    "222": "13b5ea",    # Villanova (his pick, 2026-12-31)
    "2083": "00316e",    # Bucknell (his pick, 2026-12-31)
    "2174": "d31733",    # Detroit Mercy (his pick, 2026-12-31)
}

# SECOND COLOURS, where ESPN has none or has the wrong one. app.js's ringColor
# frames a card in the second colour (his call 2026-12-30) and reads ESPN's
# `alt` for everybody else. The PAIRING is the school's own (Clarkson is green
# and gold); the shades of gold are close, not from a brand guide. Shipped as
# "alt" in colors.json.
SECOND = {
    "2137": "ffcd00",    # Clarkson, green and gold
    "2144": "ffcd00",    # Colorado College, black and gold
    "2514": "e8c34a",    # Quinnipiac, navy and gold (his ring, 2026-09-28)
    "128": "ffc425",     # Northern Michigan, green and gold
    "134": "ffb71b",     # Minnesota Duluth, maroon and gold
    "2222": "ffd043",    # Ferris State, crimson and gold
    "2350": "eaaa00",    # Loyola Chicago, maroon and gold
    "2528": "ffffff",    # Rensselaer, cherry and white
    "43": "ffffff",      # Yale, blue and white; ESPN has a second blue
    "159": "ffffff",     # Dartmouth, green and white; ESPN has black
    "311": "ffffff",     # Maine, blue and white
    "46": "a7a9ac",      # Georgetown, blue and grey; ESPN has a second navy
    "nhl-24": "e2d6b5",  # Coyotes, brick and sand
    # black second colours, which cannot show on a black page: the third one
    "nhl-3": "f1be48",   # Flames, yellow
    "nhl-25": "b9975b",  # Ducks, gold
    "nhl-18": "ea7200",  # Sharks, orange
    "nba-14": "f9a01b",  # Heat, yellow
    "nfl-21": "a5acaf",  # Eagles, silver
    "nfl-33": "9e7c0c",  # Ravens, gold
}

# THE SAME FOR THE MICHIGAN TAB ALONE: the corner of a filled card, his picks of
# 2026-12-31 on the review page (or my suggestion, where he left it). Shipped as
# "michalt" in colors.json.
MICH_SECOND = {
    "1": "ffffff",    # Alaska Anchorage
    "27": "ffb81b",    # UC Riverside
    "97": "000000",    # Louisville
    "98": "000000",    # Western Kentucky
    "111": "000000",    # Northeastern
    "113": "000000",    # Massachusetts
    "119": "000000",    # Towson
    "120": "fcd116",    # Maryland
    "152": "000000",    # NC State
    "155": "000000",    # North Dakota
    "156": "ffffff",    # Creighton
    "159": "000000",    # Dartmouth
    "160": "000000",    # New Hampshire
    "164": "000000",    # Rutgers
    "167": "000000",    # New Mexico
    "178": "000000",    # Rochester Institute Tech
    "193": "000000",    # Miami (OH)
    "194": "ffffff",    # Ohio State
    "222": "00205b",    # Villanova
    "252": "ffffff",    # Brigham Young
    "284": "d0d3d6",    # Stonehill
    "285": "ffc61e",    # Lake Superior State
    "294": "ffffff",    # Jacksonville
    "299": "000000",    # Long Beach State
    "2022": "000000",    # American Intl
    "2029": "000000",    # Arkansas-Pine Bluff
    "2050": "000000",    # Ball State
    "2060": "ffffff",    # Bentley
    "2083": "ee7722",    # Bucknell
    "2174": "165b9e",    # Detroit Mercy
    "2199": "000000",    # Eastern Michigan
    "2250": "041e42",    # Gonzaga
    "2277": "ffffff",    # Houston Christian
    "2364": "f7e400",    # Minnesota State
    "2385": "000000",    # Mercyhurst
    "2392": "000000",    # Michigan Tech
    "2393": "000000",    # Middle Tennessee
    "2439": "000000",    # Unlv
    "2528": "000000",    # Rensselaer
    "2594": "ffffff",    # St. Cloud State
    "2640": "000000",    # Texas Southern
    "2754": "d0d3d6",    # Youngstown State
    "2779": "ffffff",    # St. Lawrence
    "2815": "000000",    # Lindenwood
}

# HIS BORDER FOR EVERY OPPONENT (his picks, 2026-12-31), made team by team on a
# review page: every team whose border was showing that day. app.js's ringColor
# takes these before its own rule, which still picks for everybody else. They are
# his even where they break that rule -- black and navy he chose knowing they are
# faint on the dark page. The WHITE ones are gone since that evening: a team whose
# second colour is white wears a shade of its own (ringColor). A key is a team id, or "view:id" for a team bordered
# differently from tab to tab. COLLEGE LEFT THIS LIST the same night: its CFB and CBB
# take the Michigan tab's rule and its "michigan:" keys. Shipped as "ring" in
# colors.json.
BORDERS = {
    "2": "f26522",     # Auburn
    "cornell:9": "ffc627", # Arizona State, Cornell
    "rivals:9": "b77187", # Arizona State, Rivals
    "12": "003366",    # Arizona
    "26": "93bad7",    # UCLA
    "30": "000000",    # Southern California
    "41": "d0d3d6",    # Connecticut
    "46": "a7a9ac",    # Georgetown
    "52": "ceb888",    # Florida State
    "57": "fa4616",    # Florida
    "59": "b39051",    # Georgia Tech
    "61": "2c2a29",    # Georgia
    "66": "000000",    # Iowa State
    "99": "896ea7",    # Louisiana State
    "103": "dbcca6",   # Boston College
    "108": "d0d3d6",   # Harvard
    "111": "d0d3d6",   # Northeastern
    "cornell:128": "ffc425", # Northern Michigan, Cornell
    "cornell:134": "ffb71b", # Minnesota Duluth, Cornell
    "rivals:134": "ae6373", # Minnesota Duluth, Rivals
    "135": "a59d91",   # Minnesota
    "142": "7b7b7b",   # Missouri
    "145": "cf142b",   # Ole Miss
    "153": "f4f5f0",   # North Carolina
    "154": "c0b9aa",   # Wake Forest
    "155": "000000",   # North Dakota
    "160": "d0d3d6",   # New Hampshire
    "163": "000000",   # Princeton
    "183": "000e54",   # Syracuse
    "194": "a8adb4",   # Ohio State
    "204": "000000",   # Oregon State
    "221": "587ab9",   # Pittsburgh
    "222": "13b5ea",   # Villanova
    "228": "552d80",   # Clemson
    "235": "d0d3d6",   # Memphis
    "238": "cfae70",   # Vanderbilt
    "239": "608275",   # Baylor
    "258": "f84c1e",   # Virginia
    "259": "cf4520",   # Virginia Tech
    "264": "e8d3a2",   # Washington
    "269": "5e7e9e",   # Marquette
    "311": "003263",   # Maine
    "349": "000000",   # Army
    "356": "13294b",   # Illinois
    "2099": "dda50f",  # Canisius
    "cornell:2137": "ffcd00", # Clarkson, Cornell
    "2144": "ffcd00",  # Colorado College
    "2172": "a8996e",  # Denver
    "cornell:2222": "ffd043", # Ferris State, Cornell
    "2250": "6d7d91",  # Gonzaga
    "rivals:2294": "7b7879", # Iowa, Rivals
    "2305": "e8000d",  # Kansas
    "2349": "cf1f2f",  # UMass Lowell
    "2350": "d0d3d6",  # Loyola Chicago
    "2390": "2e6f54",  # Miami
    "2392": "c8bb85",  # Michigan Tech
    "2483": "004d30",  # Oregon
    "2507": "f4f5f0",  # Providence
    "2509": "000000",  # Purdue
    "cornell:2514": "e8c34a", # Quinnipiac, Cornell
    "rivals:2514": "6d7b92", # Quinnipiac, Rivals
    "2550": "d0d3d6",  # Seton Hall
    "2567": "0033a1",  # Southern Methodist
    "2594": "f4f5f0",  # St. Cloud State
    "2599": "101010",  # St. John's
    "2641": "000000",  # Texas Tech
    "2711": "8d756b",  # Western Michigan
    "2752": "727c8f",  # Xavier
    "2779": "cc7c88",  # St. Lawrence
    "2785": "000000",  # Union
    "mlb-5": "002b5c", # Cleveland
    "mlb-10": "d0d3d6", # NY Yankees
    "mlb-11": "efb21e", # Oakland
    "mlb-18": "002d62", # Houston
    "nba-4": "000000", # Chicago
    "nba-5": "bc945c", # Cleveland
    "nba-11": "0c2340", # Indiana
    "nba-13": "fdb927", # LA Lakers
    "nba-14": "f9a01b", # Miami
    "nba-15": "eee1c6", # Milwaukee
    "nba-17": "f4f5f0", # Brooklyn
    "nba-19": "d0d3d6", # Orlando
    "nba-20": "e01234", # Philadelphia
    "nba-28": "000000", # Toronto
    "nfl-3": "e64100", # Chicago
    "nfl-6": "b0b7bc", # Dallas
    "nfl-7": "0a2343", # Denver
    "nfl-13": "000000", # Las Vegas
    "nfl-14": "3861ac", # LA Rams
    "nfl-16": "ffc62f", # Minnesota
    "nfl-18": "000000", # New Orleans
    "nfl-19": "c9243f", # NY Giants
    "nfl-21": "a5acaf", # Philadelphia
    "nfl-24": "ffc20e", # LA Chargers
    "nfl-27": "65615d", # Tampa Bay
    "nfl-33": "9e7c0c", # Baltimore
    "nhl-3": "f1be48", # Calgary
    "nhl-4": "000000", # Chicago
    "nhl-7": "000000", # Carolina
    "nhl-8": "f4f5f0", # LA Kings
    "nhl-9": "000000", # Dallas
    "nhl-15": "000000", # Philadelphia
    "nhl-16": "000000", # Pittsburgh
    "nhl-17": "0a64a7", # Colorado
    "nhl-18": "000000", # San Jose
    "nhl-19": "fdb71a", # St. Louis
    "nhl-22": "008752", # Vancouver
    "nhl-23": "0b1f41", # Washington
    "nhl-24": "e2d6b5", # Phoenix
    "nhl-25": "b9975b", # Anaheim
    "nhl-27": "002d62", # Nashville
    "nhl-29": "5f7b9c", # Columbus
    # THE MICHIGAN TAB has a rule of its own (a lighter shade of the card, app.js
    # ringColor), so only the ones he set by eye are here
    "michigan:127": "ffffff", # Michigan State
    "michigan:194": "a8adb4", # Ohio State
    "michigan:2250": "52647d", # Gonzaga
    "michigan:2385": "599282", # Mercyhurst
    "michigan:2752": "727c8f", # Xavier
}

NEAR_BLACK = 36      # luminance below this reads as black on a light wash
FLAT = 26            # channel spread below this is a grey/black, not a hue


def _rgb(h):
    h = (h or "").lstrip("#")
    if len(h) != 6:
        return None
    try:
        return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
    except ValueError:
        return None


def luminance(rgb):
    r, g, b = rgb
    return .299 * r + .587 * g + .114 * b


def is_flat_dark(h):
    """True for a colour that is both dark and colourless -- pure black, or
    Iowa's #231f20. Navy (#00274c) is dark but has real hue, so it stays."""
    rgb = _rgb(h)
    if not rgb:
        return True
    return luminance(rgb) < NEAR_BLACK and (max(rgb) - min(rgb)) < FLAT


def wash_color(tid, team):
    """The hex (no #) this team's winning rows are washed with, plus why."""
    if tid in OVERRIDES:
        return OVERRIDES[tid][0], OVERRIDES[tid][1]
    primary = (team.get("color") or "").lstrip("#")
    if not is_flat_dark(primary):
        return primary, "ESPN primary"
    alt = (team.get("alt") or "").lstrip("#")
    if alt and not is_flat_dark(alt):
        return alt, "primary is a flat near-black; using ESPN alternate"
    return "6a6a70", "no usable colour from ESPN"


def build(verbose=True):
    data = json.load(open(os.path.join(OUT, "games.json"), encoding="utf-8"))
    teams = data["teams"]
    out, notes = {}, []
    for tid, t in teams.items():
        hexc, why = wash_color(tid, t)
        out[tid] = hexc
        if why != "ESPN primary":
            notes.append((t["short"], hexc, why))
    json.dump(dict(out, mich=MICH_VIEW, alt=SECOND, michalt=MICH_SECOND,
                   ring=BORDERS), open(os.path.join(OUT, "colors.json"), "w",
                        encoding="utf-8"), separators=(",", ":"), sort_keys=True)
    if verbose:
        print("%d teams -> output/colors.json" % len(out))
        print("%d not taken straight from ESPN's primary:" % len(notes))
        for name, hexc, why in sorted(notes):
            print("   %-22s #%s  %s" % (name, hexc, why))
    return out


if __name__ == "__main__":
    build(verbose="--quiet" not in sys.argv)
