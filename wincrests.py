"""The logo each team wears ON ITS OWN COLOUR, and in white.

    python wincrests.py          measure any team not in the file yet
    python wincrests.py --all    measure every team again

A winning card is filled with the winner's real colour (his call 2026-12-30),
and an ordinary crest vanishes there: a red O on Ohio State red. ESPN draws two
versions for exactly this -- `primary_logo_on_primary_color`, which keeps the
team's own colours, and an all-white one. He chose the first, so it is used
wherever it reads; where too little of it stands off the card (Notre Dame's gold
on gold) the white one steps in.

`choose` measures that rather than trusting a list: the share of the logo's
solid pixels with at least 2.2:1 against the card must reach 40%.

Written to output/wincrests.json, one short row a team:

    "194": {"g": "<guid>", "c": "p", "w": 1}

    g  the guid ESPN files the team's logos under
    c  which version goes on the team's colour: "p" its own colours, "w" white
    m  the same for the Michigan view, College's CFB and CBB and Rivals, only where
       MICH_VIEW changes the colour
    w  1 when a white version exists -- the LOSER's logo on a filled card...
    l  ...unless its own version reads there: the brightest card (relative luminance)
       it still does on, by the same 2.2:1 over 40%. College teams only.

    k  the ONE version a team wears on every card of the college tabs, a win or a loss;
       his rivals only
    e  1 when it gives way on Michigan's maize, where white vanishes, to ESPN's version for
       a light page
    r  1 when it takes a white edge on a dark card

HE PICKED A FEW BY EYE (`PICKS`), and those win over the measuring. There "c" or
"m" is the version's full ESPN name instead of a letter.

A team ESPN has none of this for is written as {} and keeps its ordinary crest.
The images come through ESPN's resizer at 96px: the originals are 4096px and
~170KB, the resized ones ~4KB.
"""
import json
import os
import sys
from concurrent.futures import ThreadPoolExecutor

import requests

import colors
import logos

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "output")
PATH = os.path.join(OUT, "wincrests.json")
API = "https://site.api.espn.com/apis/site/v2/sports/%s/teams/%s"
IMG = "https://a.espncdn.com/combiner/i?img=/guid/%s/logos/%s.png&w=96&h=96"
NAMES = {"p": "primary_logo_on_primary_color", "w": "primary_logo_white"}
PRO = {"nfl": "football/nfl", "nba": "basketball/nba",
       "nhl": "hockey/nhl", "mlb": "baseball/mlb"}
COLLEGE = ("basketball/mens-college-basketball", "football/college-football",
           "hockey/mens-college-hockey")

# HIS LOGOS (his picks from drawn options, 2026-12-31), not to be undone.
PICKS = {
    # Ohio State, white with an outlined O. `k`: the one logo it wears on every card
    "194": {"c": "primary_logo_on_black_color", "k": "primary_logo_on_black_color", "e": 1},
    # Michigan State's helmet is white everywhere, Michigan's maize included, and plain: an
    # edge there "looks weird" (2027-01-01)
    "127": {"k": "primary_logo_on_primary_color"},
    # Notre Dame: navy on every card, edged in white on a dark one (his pick 2027-01-01)
    "87": {"m": "primary_logo_on_secondary_color", "k": "primary_logo_on_secondary_color", "r": 1},
    "2294": {"c": "primary_logo_on_black_color"},    # Iowa, the gold Hawkeye on black
    # five with no win card on the Michigan tab, so he had never seen them: the measuring
    # settled for a bare white outline (his catch on Miami, 2026-12-31)
    "2390": {"c": "primary_logo_on_primary_color"},  # Miami
    "258": {"c": "primary_logo_on_black_color"},     # Virginia
    "68": {"c": "primary_logo_on_primary_color"},    # Boise State
    "198": {"c": "primary_logo_on_primary_color"},   # Oral Roberts
    "282": {"c": "primary_logo_on_primary_color"},   # Indiana State
    "145": {"c": "primary_logo_on_primary_color"},   # Ole Miss, red edged in white (his pick)
    "24": {"m": "primary_logo_on_primary_color"},  # Stanford
    "28": {"m": "primary_logo_on_primary_color"},  # UC San Diego
    "38": {"m": "primary_logo_on_black_color"},  # Colorado
    "47": {"m": "primary_logo_on_primary_color"},  # Howard
    "103": {"m": "primary_logo_on_black_color"},  # Boston College
    "113": {"m": "primary_logo_on_secondary_color"},  # Massachusetts
    "153": {"m": "primary_logo_on_secondary_color"},  # North Carolina
    "155": {"m": "primary_logo_white"},  # North Dakota
    "183": {"m": "primary_logo_on_white_color"},  # Syracuse
    "195": {"m": "primary_logo_on_primary_color"},  # Ohio
    "197": {"m": "primary_logo_on_black_color"},  # Oklahoma State
    "213": {"m": "primary_logo_on_primary_color"},  # Penn State
    "222": {"m": "primary_logo_on_primary_color"},  # Villanova
    "235": {"m": "primary_logo_on_primary_color"},  # Memphis
    "245": {"m": "primary_logo_white"},  # Texas A&M
    "259": {"m": "primary_logo_on_white_color"},  # Virginia Tech
    "275": {"m": "primary_logo_on_black_color"},  # Wisconsin
    "277": {"m": "primary_logo_on_secondary_color"},  # West Virginia
    "315": {"m": "primary_logo_on_primary_color"},  # Niagara
    "2084": {"m": "primary_logo_on_black_color"},  # Buffalo
    "2132": {"m": "primary_logo_on_secondary_color"},  # Cincinnati
    "2142": {"m": "primary_logo_white"},  # Colgate
    "2210": {"m": "primary_logo_on_secondary_color"},  # Elon
    "2349": {"m": "primary_logo_on_primary_color"},  # UMass Lowell
    "2364": {"m": "primary_logo_on_primary_color"},  # Minnesota State
    "2385": {"m": "primary_logo_on_primary_color"},  # Mercyhurst
    "2400": {"m": "primary_logo_on_primary_color"},  # Mississippi Valley State
    "2506": {"m": "primary_logo_on_primary_color"},  # Presbyterian
    "2569": {"m": "primary_logo_on_primary_color"},  # South Carolina State
    "2579": {"m": "primary_logo_on_primary_color"},  # South Carolina
    "2638": {"m": "primary_logo_on_white_color"},  # Utep
    "2729": {"m": "primary_logo_on_black_color"},  # William & Mary
    "2747": {"m": "primary_logo_on_primary_color"},  # Wofford
    "2752": {"m": "primary_logo_on_secondary_color"},  # Xavier
}

INK = (255, 255, 247)
PAGE = (18, 20, 20)


def _lum(c):
    v = [x / 255 for x in c]
    v = [x / 12.92 if x <= .03928 else ((x + .055) / 1.055) ** 2.4 for x in v]
    return .2126 * v[0] + .7152 * v[1] + .0722 * v[2]


def ratio(a, b):
    a, b = sorted((_lum(a), _lum(b)))
    return (b + .05) / (a + .05)


def fill(hexc):
    """The card colour app.js paints for a team colour -- `trueFill` there, and
    the two must stay in step."""
    c = [int(hexc[i:i + 2], 16) for i in (0, 2, 4)]
    t = 0
    while ratio(INK, [x * (1 - t) for x in c]) < 4.6 and t < .8:
        t += .01
    c = [x * (1 - t) for x in c]
    t = 0
    while ratio([x + (255 - x) * t for x in c], PAGE) < 1.75 and t < .5:
        t += .01
    return [x + (255 - x) * t for x in c]


def solid_pixels(url):
    r = requests.get(url, timeout=20)
    r.raise_for_status()
    got = logos.read_png(r.content)
    if not got:
        return None
    _, _, px, n = got
    return [tuple(px[i:i + 3]) for i in range(0, len(px), n * 5)
            if n == 3 or px[i + 3] > 128]


def reads(pixels, hexc):
    if not pixels:
        return False
    card = fill(hexc)
    return sum(ratio(p, card) >= 2.2 for p in pixels) / len(pixels) >= .4


def brightest(row):
    """-> `l` for one row, or None when the logo could not be fetched."""
    name = row.get("m") or row["c"]
    try:
        px = solid_pixels(IMG % (row["g"], NAMES.get(name, name)))
    except Exception:       # never worth failing a build: the white logo stands in
        return None
    if not px:
        return None
    lums = sorted((_lum(p) for p in px), reverse=True)
    return round((lums[int(len(lums) * .4)] + .05) / 2.2 - .05, 3)


def choose(tid, hexc, mich):
    """-> the row for one team, or None when ESPN could not be reached (so the
    next build asks again rather than settling for no logo)."""
    league, _, num = tid.rpartition("-")
    logo = {}
    answered = False
    for path in ([PRO[league]] if league in PRO else COLLEGE):
        try:
            r = requests.get(API % (path, num), timeout=20)
        except requests.RequestException:
            continue
        if r.status_code >= 500:
            continue
        answered = True
        if r.status_code != 200:
            continue
        team = r.json().get("team") or {}
        logo = {(l.get("rel") or [""])[-1]: l.get("href") or ""
                for l in team.get("logos") or []}
        if NAMES["p"] in logo or NAMES["w"] in logo:
            break
    has = {k: logo.get(n, "") for k, n in NAMES.items() if logo.get(n)}
    if not has:
        return {} if answered else None
    guid = next(iter(has.values())).split("/guid/")[1].split("/")[0]
    try:
        px = solid_pixels(IMG % (guid, NAMES["p"])) if "p" in has else None
    except requests.RequestException:
        return None

    def pick(h):
        return "p" if "p" in has and ("w" not in has or reads(px, h)) else "w"
    row = {"g": guid, "c": pick(hexc)}
    if mich and pick(mich) != row["c"]:
        row["m"] = pick(mich)
    if "w" in has:
        row["w"] = 1
    return row


def build(everyone=False):
    teams = json.load(open(os.path.join(OUT, "games.json"), encoding="utf-8"))["teams"]
    hexes = json.load(open(os.path.join(OUT, "colors.json"), encoding="utf-8"))
    have = {}
    if os.path.exists(PATH) and not everyone:
        have = json.load(open(PATH, encoding="utf-8"))
    todo = [t for t in teams if t not in have]
    with ThreadPoolExecutor(12) as pool:
        rows = pool.map(lambda t: (t, choose(t, hexes.get(t) or "6a6a70",
                                             colors.MICH_VIEW.get(t))), todo)
        for tid, row in rows:
            if row is not None:
                have[tid] = row
    for tid, his in PICKS.items():
        if have.get(tid):
            if any(have[tid].get(k) != v for k, v in his.items()):
                have[tid].pop("l", None)
            have[tid].update(his)
    unread = [t for t, r in have.items() if "-" not in t and r.get("g") and "l" not in r]
    with ThreadPoolExecutor(12) as pool:
        for tid, l in zip(unread, pool.map(lambda t: brightest(have[t]), unread)):
            if l is not None:
                have[tid]["l"] = l
    json.dump(have, open(PATH, "w", encoding="utf-8"),
              separators=(",", ":"), sort_keys=True)
    print("%d logos measured, %d teams on file, %d without one: %s" % (
        len(todo), len(have), sum(not r for r in have.values()),
        ", ".join(teams[t]["short"] for t, r in have.items() if not r and t in teams)))


if __name__ == "__main__":
    build("--all" in sys.argv)
