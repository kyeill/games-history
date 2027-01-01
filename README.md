# Games History

A browsable archive of past games that meet Kyle's criteria, across SEVEN
sports. It began as college football and basketball and grew twice: college
HOCKEY in September 2026, and the five pro teams he follows that October.

Two populations sit side by side. The **college archive is a selection**,
built on two dimensions that may overlap -- *TV windows* (a recurring
broadcast slot) and *game types* (ranking-driven) -- plus Power Four/Five
conference championships. The **team archives are complete**: every Michigan
game, every Cornell game, and every game the Lions, Tigers, Red Wings,
Pistons and Cavaliers played.

**5,532 cards across 372 teams** -- CBB 1,890 - CFB 1,100 - CHK 1,097 -
MLB 468 - NHL 428 - NBA 281 - NFL 268. College seasons run from 2009-10,
football from 2011; the pro archives reach back to 1996. (A dozen games
carry two cards, a Pistons-Cavaliers game sitting on both teams' tabs and a
Michigan or Cornell hockey game on its own tab and in the college views.)

Every game can also carry his own tags, editable from the app on any device.

Read `NOTES.md` before changing anything — it records each trap that already
cost a debugging pass.

Live at **https://kyeill.github.io/games-history/**

## The shape of the thing

Past games never change, so the archive itself is close to a freeze:
`cache/` holds the raw ESPN responses and a re-harvest costs nothing. But the
EDGES move -- last night's finals, the game types that only a result settles,
the kickoff times and networks announced since, and the rows Kyle fills in on
his Sheet. So `.github/workflows/daily.yml` rebuilds the site **twice a day,
6am and 6pm Eastern**; see "Upcoming games and the daily build" below. GitHub
Pages serves `docs/` straight off `main`.

By hand, in this order:

```
python harvest.py    ESPN + his Google Sheet -> output/games.json  (applies rules.py)
python colors.py --write   the colour per team -> output/colors.json
python wincrests.py  the logo each team wears on its own colour -> output/wincrests.json
python seed_series.py  series + Buy Game tags -> docs/tags.json (merges)
python series_scan.py  new series candidates -> output/series_review.txt (review first)
python site.py       build the app -> docs/  (GitHub Pages serves this)
```

**`output/` is gitignored, and that is a trap.** The daily build harvests
into its own `output/` and commits what it produces; a local `site.py` run
reads whatever `output/games.json` this machine happens to hold. So if a
build has run since the last local harvest -- and two run every day --
**re-harvest before building**, or the rebuild silently reverts every game
the build added.

Python is not on PATH:
`C:\Users\kyleh\AppData\Local\Programs\Python\Python312-arm64\python.exe`

**No pandas or numpy** — Windows Smart App Control blocks numpy's ARM64
binaries on this machine. Standard library plus `requests`, same as the other
two projects.

## The rules (`rules.py`)

Postseason is excluded everywhere — bowls, the CFP and the NCAA tournament are
all ESPN season type 3. Conference championships and conference tournaments are
type 2 and **are** included, all rounds.

### TV windows

Named and ordered as Kyle names them, 2026-09-09. `rules.ORDER` is the single
source of truth for both the vocabulary and the display sequence, and
`harvest.py` copies it into `games.json` so the page never re-derives it.

**CFB** — FOX Big Noon · CBS B1G Time · NBC Saturday Night · ABC Saturday · FOX Friday.

**The football windows did not all exist for the whole archive.** There is **no
CBS or NBC window before the 2023 season**, and in **2021-22 the ABC window is
primetime only** (7pm or later). That tracks how the packages actually moved —
Big Ten Saturday Night began on NBC in 2023, CBS picked the Big Ten up in 2024
— so the first two seasons are FOX Big Noon plus ABC at night and nothing else:
13 and 13 a season, against ~120 from 2023 on.

**CBB** — FOX Weekend · CBS Weekend · NBC Weekend · ABC Weekend · ESPN
Saturday · B1G Peacock · Big Monday · Super Tuesday.

ESPN Saturday was in his original slot list but not in the order he later
gave; he confirmed keeping it.

`B1G Peacock` is narrowed to **Big Ten vs Big Ten, Tue/Thu, at least one ranked
team**. Peacock alone carries every Big Ten home non-conference game and
returned 246 games including Alcorn State at Minnesota; the narrowed rule
returns 39.

### Game types — and they differ by sport

Kyle's definitions, 2026-09-09. A game gets **at most one**, and membership of
the Key Games tab is exactly "has one, or is a conference title game". The
upset categories are tested first on purpose, so "anyone beats #1" is not
swallowed by the ranked-vs-ranked cases.

| CFB | means | count |
|---|---|---|
| Top 10 Upsets | unranked beats a top-10 team, **or anyone beats #1** | 136 |
| Ranked Upsets | worse-ranked team won, in top-10 v top-10 **or** ranked v ranked with a Big Ten team | 77 |
| Ranked Games | the same two scopes, better-ranked team won | 179 |

| CBB | means | count |
|---|---|---|
| Top 5 Upsets | unranked beats a top-**5** team, **or anyone beats #1** | 266 |
| Top 10 Games | top-10 v top-10, either winner | 321 |
| Ranked Big Ten | any *other* ranked v ranked with a Big Ten team, **excluding the Big Ten Tournament before its Final** | 289 |

CBB casts a tighter net on purpose — college basketball is far the bigger
slate. An unranked win over a CBB #7 is deliberately *not* a category.

**Power Five titles** — ACC, Big Ten, Big 12, SEC, Pac-12 championship games
(CFB) and conference tournaments (CBB), every round.

**Key Games requires a game TYPE.** Being a conference-tournament game is not
itself a qualification -- that admitted 265 early-round basketball games (ACC
first-rounders between unranked teams and the like) that no view could
usefully surface. Every championship game carries a type anyway, so nothing
real is lost. Those 265 left the archive entirely, since they were not on a TV
window either.

**A "championship game"** in the app's sense is narrower: a football title game
or a basketball tournament **final** — "finals only, not the rest of the
tournaments". 23 of each, 46 in all (`rules.is_title_game`). Those 46 get two
privileges: a category even when no ranking rule fits, and a guaranteed place
on TV Windows even with no broadcast window. Both matter — **17 of the 46 have
no window**, because the Big Ten title game kicks at 8pm, the Pac-12 one was on
a Friday, and every basketball final is on ESPN just outside the Saturday-night
cutoff or on a Sunday.

Football's fallback (`rules.title_fallback`) files by result: an upset becomes
**Ranked Upsets**, anything else **Ranked Games**. A basketball final matching
nothing becomes a **Top 10 Games** instead — his call, rather than borrowing
football's labels.

They also carry **no TV window chip**. A championship game is not part of a
broadcast package, so the card shows none; the `title` flag is what admits it
to the TV Windows view. It is **not** Marquee — a package it belongs to none
of cannot be one of the games he plans a weekend around.

**Power Four/Five scopes CHAMPIONSHIP GAMES ONLY** — not TV windows. A window
is a time slot on a network, whoever is playing, so Boise State at BYU on ABC
in September is a real ABC Saturday game.

What it does exclude is a **non-Power-Five championship or playoff** that lands
in a window by accident of scheduling: the Mountain West Championship kicks off
on a December Friday night and falls squarely into FOX Friday, the American
Athletic Championship into ABC Saturday, and the FCS playoff quarterfinals do
the same. Seven games, all football. Basketball is untouched — a Big East
tournament game on FOX genuinely is a FOX basketball game.

**Army–Navy is excluded from the CBS window.** It is played on a December
Saturday afternoon on CBS, which made it a false match every year, five for
five. It is the last game of the season and belongs to neither package.

### What the rules return

**2,165 games qualify on the rules — CFB 796, CBB 1,369 — across 130
teams.** That is the population this section describes: a game with a TV
window, a game type, or a title-game flag. The rest of the archive arrives
another way and is not judged by these rules at all -- the team tabs take
every game their team played, and a rival's loss is kept for the Rivals tab.

Several TV windows have **no history before 2023-24**, and this is real rather
than missing data: NBC 7:30 began with Big Ten Saturday Night in 2023, FOX
Friday in 2024, and Peacock's Big Ten package in 2023-24. Early seasons lean on
ABC/CBS/FOX.

## The app (`docs/`)

A static GitHub Pages PWA, installable, dark only, Sports Daily's visual
language throughout: his Deep Winter palette, the Charcoal theme (his call
2026-12-29) — `#121414` ground, `#1c1f20` cards, `--rank` blue `#6ab4e3` for
Detroit's seeds and the focus ring (college rankings are white), yellow `#f8ee58` for upsets, Google Sans with
Roboto Slab for the title, and `logos.py`'s measured crest variants. The selected tab is the one
exception to the palette (his call 2026-12-29): Michigan's official maize
`#ffcb05` for the bar and blue `#00274c` for the view button. One column on a
phone, **two from 900px**.

The icon is a rewind arrow around a football, maize on Michigan blue (his pick of
two). `art/icon.svg` is the drawing and the six PNGs beside it are what the build
copies out; nothing here can draw them again, so a new drawing means exporting
all six.

**Tabs are WHOSE GAMES THEY ARE**, and a second row under them picks the
view. The shape settled on 2026-10-20, after the original sport tabs (College
Football, College Basketball, Browse) were retired:

| tab | views |
|---|---|
| **Michigan** | Football - Basketball - Hockey - Combined |
| **College** | CFB - CBB - Cornell HKY - Cornell CBB |
| **Rivals** | CFB - CBB - HKY |
| **Detroit** | Tigers - Lions - Red Wings - Pistons - Cavaliers |

College's CFB and CBB are the two **Combined** views -- TV Windows and Key
Games at once, which is what he actually browses now -- and they keep every
control either side had: Current and Marquee Windows from TV Windows, Upsets
and Positive from Key Games, 2021-Onward, and the Game Type and TV Window
dropdowns together further up. The old sport tabs each held TV Windows and
Key Games separately; Combined is both at once, so they went, and their two
views were swept out of the code on 2026-10-29. `tvShows` and `keyShows`
remain, because `combShows` is built from them.

Switching sport clears every filter (a CFB game type would empty a CBB list);
switching view clears only game type and TV window, since the rest still apply.

*Browse* -- a date range queried against ESPN live from the browser, so the
site never shipped all ~35,000 games -- **went with the old tabs**. Nothing in
the nav reaches it. (`rowHtml`'s `browse` parameter and the `IN ARCHIVE`
marker are what is left of it; every caller passes `false`.)

**Key Games hides what he does not want to relive:** no Michigan losses, and no
Ohio State, Michigan State or Notre Dame wins. Both still appear under TV
Windows, which is a record of what was *on*, not a highlight reel. Enforced in
the app rather than the harvest, precisely so TV Windows keeps them.

**Every filter is a dropdown** (his call 2026-09-09; the Tag filter is gone),
with toggle buttons on the end of the row. Which ones appear depends on the
view, because the three kinds of view cut by different things:

| view | dropdowns | buttons |
|---|---|---|
| **College CFB / CBB** (Combined) | Year - Week (CFB) or Month (CBB) - Game type - TV window - Team | Current - Marquee Windows - Upsets - Positive - 2021-Onward - Sort |
| **Michigan / Cornell / Detroit** (team views) | Year - Team - Network - Highlights - Uniforms | Wins - Postseason (Playoffs in the NBA) - Current - All Games/Completed/Upcoming - Sort |
| **Rivals** | Rival - Year - Winner | Postseason - Sort |

Sources: Year is the season; Game type is `rules.game_type` and TV window is
whichever slot rule matched, both listed in `rules.ORDER` sequence rather
than alphabetically and scoped to the sport, because CFB and CBB share none
of their values; Week is 0-16 following the chosen season; Month is in SEASON
order (November first); Team is in **his** order -- his teams and the rest of
the Big Ten, a divider, the other power leagues, a divider, everyone else.
Marquee Windows is `rules.is_marquee`, a rule rather than a window list. Sort
toggles Newest First (default) and Oldest First.

**Marquee Windows** is the games he plans a weekend around, and as of
2026-09-10 it is a **rule of its own** rather than a set of windows the button
ticks:

* **Football** — exactly FOX Big Noon, CBS B1G Time and NBC Saturday Night.
  Nothing else. Black Friday and College GameDay games used to ride along on
  the side; they no longer do.
* **Basketball** — a FOX, CBS or NBC game on a **weekend** with at least one
  **Big Ten** team, plus **FOX Friday** and **FOX Primetime** whether or not a
  Big Ten team is in them.

The basketball half could not be expressed as windows at all, which is what
went wrong before: "FOX Weekend" admits any FOX game in the January-March
stretch, weeknights included. Conference tournaments are never Marquee in
either sport. Because it is now its own flag (`mq` on each game) it **stacks**
with the TV window dropdown instead of pretending to be it.

**More games reach TV Windows** (his calls 2026-09-11). Basketball windows
run November to March, except Big Monday and Super Tuesday, which stay
conference-season slots; basketball Marquee stays January to March. Five
basketball events are in every year whatever the network or time: Champions
Classic, Jimmy V Classic, CBS Sports Classic, Jumpman Invitational and Indy
Classic, with Diamond Cup listed for when it starts. In football, any August or
September neutral-site game between two power teams (Power Five through 2023,
Power Four from 2024, Notre Dame counted) or with a Big Ten team.

**Week 0 and the non-Saturday Week 1 games sit on the TV tab under their week
alone** (his call 2026-09-11). The card reads `WEEK 0` or `WEEK 1` and nothing
else, because they belong to no window: a Week 0 noon kick on FOX is not FOX
Big Noon, and the Week 1 Friday game is not FOX Friday. So `rules.cfb_opener`
games carry no window, no header label and no Marquee flag. Two recurring
slots are in whoever plays -- the Labor Day weekend Sunday night game on ABC,
and FOX's Week 1 Thursday or Friday night game -- and anything else on FOX,
CBS, NBC or ABC needs a Big Ten team, a ranked team or Notre Dame. That rule
reproduces his reviewed list for 2021-2025 exactly (15 games, leaving out
Fresno State-Kansas and Stanford-Hawai'i). ESPN has no week 0 -- it numbers
those games week 1 -- so harvest finds them by date.

**Rivals is a TAB of its own** (his call 2026-10-20; it began on
2026-09-11 as a third view on each sport tab, and moved to College on
2026-10-15 before getting its own). Nothing about the view changed in the
move -- it is the same `rivals` view, read by `rivalsAllows`, `rivalPair` and
the rest. On its own tab the labels need no sport, so they read CFB, CBB and
HKY. It holds games
Ohio State or Michigan State (both sports) or Notre Dame (football) LOST, when
the loss meant something -- postseason or a conference tournament (any round),
a ranked team on the field, a neutral site, a Marquee window, or a Home & Home
/ Neutral & Neutral / Home & Neutral tag. Two of them playing each other stays
out until he names the game in `rules.RIVALS_INCLUDE`. Bowls, the CFP, NCAA
tournament games and early conference-tournament rounds are otherwise not in
the archive at all, so harvest keeps a rival's loss in one ONLY for this view:
such a game carries no window and no game type, which keeps it off TV Windows
and Key Games. Harvest decides every criterion except the series tags, which
the app checks because they live in tags.json.
Rivals reaches back to 2014 (2014-15 in basketball) for those three teams
alone, and opens on All Years, Newest First, with Ohio State chosen in football
and Michigan State in basketball; leaving it restores the season and team a
normal view opens on. The Year dropdown lists only the seasons the current view
can show.

**What else reaches Rivals** (his calls 2026-09-11): every loss to Michigan,
in both sports and whatever else is true of the game -- Notre Dame basketball
included, though its other games count only in the NCAA Tournament -- and any
rival loss in a series he has tagged (Home & Home, Neutral & Neutral, Home &
Neutral), which is how plain losses such as Oklahoma at Ohio State (2017) and
Northeastern at Michigan State (2016-17) arrive. The series tags now reach back
to 2014 for rival losses. Where ESPN forgot a ranking on an old game, that
week's AP poll supplies it. Rounds are spelled out: Sweet Sixteen, Elite Eight.

**Rivals has its own filters** (his call 2026-09-11): Rival (far left), Year
and Winner, plus a Postseason button -- off shows every game, pressed shows only
the CFP and the NCAA Tournament. No week, month, game type, TV window, team or
Marquee. The event is a header BAND, as on the Michigan
tab (2027-01-01; it was a border): gold for the CFP, blue for the NCAA Tournament, Big Ten
blue for that conference's final, and a darker shade of the winner's colour for its earlier
rounds (navy on a Michigan win), every bowl outside the CFP, the NIT and any other
conference title game. Only the BIGGEST LOSSES have a border, in the
winner's second colour (`rivalsBig`): a CFP game, a Big Ten final, a Final Four or title game,
a single-digit seed beaten by a double-digit one, a hockey Frozen Four or final, and Cornell
winning in the hockey NCAA Tournament. Never a Michigan win, which is solid maize. Notre Dame basketball counts too, for its NCAA Tournament losses only
(`rules.RIVALS_NCAA_ONLY`). Rival is whose loss it was,
opening on Ohio State in football and Michigan State in basketball. Winner lists
Michigan, the Big Ten, the power leagues and everyone else, divided like the
Team filter. Rivals orders by TRUE date, so the CFP loss to Miami sorts ahead of
the Big Ten title game loss to Indiana. Two rivals meeting counts only when
named in `rules.RIVALS_INCLUDE` -- so far just the 2021 Ohio State-Michigan
State football game.

**Team and Winner list only teams that would return games** under the other
filters as they stand, on every tab; the current choice always stays listed.

**A Michigan loss has a DASHED muted border** (his call 2026-09-11). A solid
grey one looked like a rival loss to a black-and-gold winner such as Iowa.

**Week and Month are the same idea for the two sports** — the coarse cut
through a season. Football thinks in numbered weeks and basketball does not,
so basketball gets the month instead, listed in SEASON order (November,
December, January...) rather than calendar order. Both lists are rebuilt from
the games actually available: week 16 exists only in some years, and the
basketball TV tab runs January to March, so offering November there would be
offering an empty list. Both are cleared when the season changes, and a month
outside January-March is cleared when you switch from Key Games to TV Windows,
for the same reason.

Years read **2025** on football and **2025-26** on basketball — football is one
calendar year, basketball straddles two.

**Opening state is not an empty state.** A view opens on its **default** --
the newest season that has games *in that sport*, **Marquee Windows** on,
sorted **Newest First** -- and clicking back to a view returns it there (his
call 2026-09-11). "In that sport" matters: basketball's newest season is
empty from spring until November. The two Combined views additionally open
on **Current**, which is the slice of the season happening now. **Newest First walks the blocks backwards but
reads each one forwards** — week 14, then 13, then 12, and inside a week the
Thursday game before the Saturday one. A football block is its week;
basketball has no week, so its block is the date. TV Windows opens with **Marquee Windows** on;
Key Games opens on **All Game Types**, so the whole year's shortlist is there
before any narrowing.

**Game type and TV window are built from the active SPORT**, because CFB
and CBB share none of their values — CFB offers 3 types and 5 windows, CBB 3
and 8.

**The Team filter is in his order** (2026-09-11), per sport. Football:
Michigan, Ohio State, Michigan State, Notre Dame, the rest of the Big Ten; a
divider; the ACC, SEC and Big 12 together, alphabetically; a divider; everyone
else. Basketball: Michigan, Michigan State, Ohio State, the rest of the Big
Ten; a divider; the ACC, SEC, Big 12 and Big East together; a divider;
everyone else. A team's
conference is its CURRENT one -- from its latest game of any kind in that
sport, which harvest records -- so USC
sorts with the Big Ten and Texas with the SEC, and only teams that play the
sport are listed (the list used to mix both sports).

His own tags (**College GameDay**, **Big Noon Kickoff**) are **details on the
row, not filter options**. Note that Big Noon Kickoff is FOX's pregame *show*
being on site — not the noon kickoff window, which is the TV window "FOX Big
Noon".

The **scheduling tags** are details too (his call 2026-09-11), spelled out in
full: **Home & Home**; **Neutral & Neutral**, where each school's "home" leg is
in a neutral city (Michigan-Wake Forest basketball: Greensboro, then Detroit);
**Home & Neutral**, one of each; **Annual**, a perpetual non-conference series
like Notre Dame-USC; and **Buy Game**, a one-way paid visit like Marshall at
Notre Dame in 2022. `seed_series.py` writes them into `docs/tags.json`: the
series by game id from a scan he reviewed game by game, Annual by team pair so
later meetings pick it up on their own, and Buy Game by id. `series_scan.py`
finds next season's candidates for review. Pairs he ruled out, Notre Dame-Navy
among them, live in `seed_series.NOT_SERIES`: the scan stops re-asking, and a
seeder run strips any series tag from their games.
The scan only looks a season either side, so a home & home stretched over
three or more years (LSU-UCLA, 2021 and 2024) needs a human eye.
Notre Dame football against an ACC team from 2014 on is never tagged Home &
Home, Neutral & Neutral or Home & Neutral (his call 2026-09-11): the ACC
scheduling agreement makes those return trips a rotation, not a series.

**Rankings change colour** (his call 2026-09-11), on every tab. On an upset --
a ranked team beaten by an unranked or worse-ranked one -- the BEATEN team's
number (both until 2027-01-01) turns the yellow Sports Daily uses for an upset in progress (#f8ee58; orange until
2026-12-29, his call, over an aqua that sat too close to the usual blue). On any game
Michigan lost, or Ohio State, Michigan State or Notre Dame won, they turn grey
instead, even when it was also an upset. Every other ranking or seed is white (his
call 2027-01-01; blue until then, as Detroit's still is). Neither the white nor the
yellow shifts with a card's colour, except that a maize card, a Michigan win, prints
every number navy and so shows no upset. In the CFP and the NCAA Tournament a ranking reads "NO. 3" rather than
"#3". Every card shares one ranking column, so team names start in the same place and the last digit of "#10" lines up with "NO. 11". A football header that is only its week names the day when the game is
not on a Saturday: "WEEK 1 (THU)".

**Michigan is the FIRST TAB, and the one the app opens on** -- Football,
Basketball, Hockey and Combined. It began on 2026-09-11 as the first view of
each sport tab and became a tab of its own when the nav was reshaped on
2026-10-20. Newest first, and every Michigan game from 2011 on (2011-12 in
basketball; hockey joined in September 2026). It began as a trial
on 2023 football and 2025-26 basketball. One card per Michigan game,
every game that season, in three rows. The HEADER: his emoji, the game number
in brackets ([nc1] non-conference, [NC1] when that opponent is a power-four /
five / six team or Notre Dame, [g1] conference) and the week or stage; the TV details follow
a bar -- "[nc1] WEEK 1 | PEACOCK 12:00PM" -- unless a window label already
fills the header. A stage card drops its own bar and the word "Tournament",
takes the TV details after the bar, and puts its day beside the date: "2026
NCAA ROUND 1 | CBS 7:30PM | THU 3/19/26". The DATE is piped onto the end of
the header in the header style (his call 2026-09-11), not pinned to the right
edge, on both sports. The TEAM LINE: the opponent's rank at the time (a narrow column, "#25" wide), "at" / "vs.", the name, in Proper Case unless it is a WIN inside one of his
championship scopes, which capitalises it -- football 2021 and 2022 Big Ten
opponents, football 2023 every game, basketball 2013-14 conference
regular season, basketball 2016-17 / 2017-18 / 2024-25 Big Ten Tournament, and
basketball 2025-26 every game except the Big Ten Tournament ("^" marks last season's
national champion), how it finished -- [Semis] in the CFP or NCAA Tournament,
[#13] for a final ranking -- the CFP committee rankings
from 2014, the AP poll through 2013, basketball always AP, or his SP+ / KenPom as (73+) -- then the score
from Michigan's side. Michigan's own rank sits on the THIRD row, under the
score and the same width as it, centred: "No. 1" in the CFP or the NCAA
Tournament, a bare seed in a conference tournament, "#3" otherwise, a dash when
Michigan was unranked. A postseason SEED reads in front of the opponent's name -- "vs. 2 WASHINGTON" -- in
the ranking's colours, in a right-aligned box the width of the rank column it
replaces, so names start in one place on every card. Michigan's rank keeps its hash except on a
seeded game, where it shows the seed alone, and reads a dash when Michigan was
unranked; its box is always there and always coloured, empty when Michigan
is unranked, and the score box is sized for its widest reading (narrower in
football). A colour stripe runs
from the crest through the rating and stops before those two boxes, which
share one height and type size -- 26px, which is the stripe height too, so
the score lines up with the highlight top and bottom, and the date above them
stops at the box padding edge rather than the card edge so the numbers read as
one column -- and are Michigan's uniform: the score in the jersey colour, the rank in the pants
colour, the accessories colour as the text (navy or maize instead when it would
vanish into its box). ONE DETAIL ROW in the header style -- plain grey text,
no chips -- in his order: the finish or rating (left out on a CFP or
NCAA card, whose header already names the round), location, event, the home &
home family, Big Noon, GameDay, anything else, his Big Ten note -- "Big Noon
Kickoff" and "College GameDay" shorten to "Big Noon" and "GameDay" when the row
would run onto a second line. A win fades across the card from the opponent's
real colour; a win with the Sheet's Shade column set fills the whole card with
it, running into the team's second colour at the bottom right; a loss is muted; a
game not played yet colours the opponent's line alone. His details come from HIS GOOGLE SHEET, read by `harvest.py` -- one tab per
team archive (`SHEET_TABS`: Michigan CFB / CBB / HKY, Cornell HKY / CBB,
Lions, Tigers, Red Wings, Pistons, Cavaliers) plus the ratings, locations,
results and seeds tabs. Per game it carries his emoji, border colour, caps
Y/N as a manual OVERRIDE of the championship rule below, jersey / pants /
accessories or one basketball uniform, a note, and the box colours themselves
-- score background and font, rank background and font -- which win over the
uniform when he gives them; per opponent per season, his SP+ or KenPom
rating. Every tab is cached row by row in `data/sheet-cache/` so he can keep
rows COLLAPSED and still have the build see them: a live row always wins, a
missing one falls back to the cache. The cache cannot forget, so a row is
retired by BLANKING its cells, not deleting it (`harvest.py --resnap`, with
everything expanded, rewrites the cache from scratch). With one season picked, tiles mark each
football BYE and the start of the POSTSEASON, solid-bordered in team-name type;
each takes one card slot, so the desktop's three-across stays in step. All
Years hides them.

**Hockey** joined in September 2026 and is a team archive on both sides:
Michigan HKY on the Michigan tab, Cornell HKY on College, and HKY on Rivals.
Its one structural difference is that **a weekend is usually one card**. College
hockey plays the same opponent on Friday and Saturday, so `hockeyGroups`
collapses a run into a single unit -- with two exceptions he asked for by
name: Michigan State is never combined (2026-09-22) and Cornell is never
combined (2026-09-27), each game of the weekend getting its own card. A
conference-tournament best-of-three groups the same way, which is what lets
an ECAC series read "Game 2 (1-0)". The tournaments have their own stage
colours, ECAC `#c0053c` and Ivy Madness `#0f6a37`. Rankings come from
**USCHO** (`data/uscho`): ESPN carries college hockey polls only from about
2021-22, so everything earlier has to come from somewhere else. (Sorting is
not a hockey rule -- every Michigan sport view and Cornell hockey open
Oldest First, Michigan's Combined view excepted; see `defaultSort`.)

**Detroit** arrived in October 2026: Tigers, Lions, Red Wings, Pistons and
Cavaliers, each its own view, each a complete archive of that team's games.
Playoff rounds are named HIS way (`proStage`, his calls 2026-10-12) -- a
"Conference" round names the conference instead, and in basketball
Semifinals shortens to Semis, an abbreviation for these tabs only. **The
conference is READ, never assumed**: the Red Wings played in the Western
until 2012-13 and the Eastern since, so the same round is a different word
on a 2008 card and a 2026 one. `pro_division` carries it down from the
standings tree. NBA Cup knockout losses take a dashed border. The supporting
data lives in `data/`: `pro-seeds.json`, `pro-place.json`, `pro-champs.json`,
`nfl-key.json`, `nfl-seeds.json`, `mlb-walkoff.json` and `mlb-lines.json`.

**The row** is variant C of the three mocked, minus the left rail: the winning
team's line takes its REAL colour, fading out to the right (his calls
2026-12-30; a lightened wash before that), and the loser's line stays plain.
Kyle chose the line over the whole row, which turns a long list into a colour
chart. A result that mattered fills the whole card, running into the winner's
second colour at the bottom right. Michigan's own wins are maize with navy type. See "Colours" below.

**Row borders and italics, in one table.** Michigan's presence decides first,
and two rivals playing each other cancel out -- one of them had to win, so
colouring the winner would celebrate a rival.

| the game | border | teams |
|---|---|---|
| Michigan won | maize `#ffcb05` | upright |
| Michigan lost | grey `#5a5a62` | *italic* |

(On the **Michigan view** a loss carries NO border at all -- his call
2026-09-11. Only a border colour he gives in `michigan.csv` lights the frame
there.)
| a rival lost to anyone else | the winner's border colour | upright |
| two rivals played each other | none | *italic* |
| a rival won | none | *italic* |
| nobody's team | none | upright |

**On the Michigan tab a special win is marked by a HEADER BAND, not its border**
(his call 2026-12-31), so a border there always means the opponent and a school can
wear yellow. The header strip fills with the special colour: maize where
`michigan.csv` says so, Big Ten blue, NCAA blue `#005eb8`, CFP gold `#c28c19`, or,
for an early-season tournament, the NIT, or a Big Ten Tournament win before the final, a darker
shade of the card's own colour.
Navy type on maize, white on the blues (Big Ten blue deepens to `#0076b3` for it)
and the darker shades, near-black on gold. Losses keep their dashed grey border.

| a win in an early-season tournament (or the GLI), the NIT, the Big Ten or NCAA Tournament | header |
|---|---|
| he gave it no border, or marked it "Opponent" | darker band, or NCAA blue |
| its Border says Maize (the older way) | the event's colour fading to maize, half each (a Big Ten Tournament win: all maize) |

**The Sheet's HEADER column sets the band** (his call 2026-12-31; Michigan CFB, CBB
and HKY tabs, wins only). It takes `Maize`, `B1G`, `NCAA`, `CFP` or `MTE`, or two
joined by `+` for a half-and-half band with maize always on the right
(`B1G + Maize`). What he types is what he gets: `Maize` alone is all maize even on
an NCAA win. Blank leaves the automatic bands above. The opponent's border comes with
any header typed there, so **Border** there only needs `Opponent`, for a border with no header. A
`Maize` or `B1G` in the Border column still works. `headerOf` in `app.js` reads it.

**A win has the opponent's border only where the Sheet asks for one** (his call
2026-12-31): anything in **Border** or **Header**. A win with both blank keeps its
automatic band and has no border. A CFP win marked Maize splits the same way, gold to maize. Every header
on that tab sits 3px higher than elsewhere so the two kinds of card line up.

**A trophy won sets its header in bold** (his call 2026-12-31): the Big Ten title game
and tournament final, the NCAA final and the CFP title game.

**Cornell's two tabs take the same bands** (his call 2026-12-31): NCAA blue, the darker
shade for an early-season or ECAC Tournament win, the ECAC's `#c0053c` and Ivy green for a final won
(both bold), and Cornell's carnelian where his Sheet's Border says `Red`, which joins an
event's colour half and half as maize does. Those tabs have no Header column. College's
CFB and CBB and Detroit have no bands; Rivals has its own (see "Rivals has its own filters").

A **final won** picks its own colour: the Big Ten Tournament final, the NCAA final
and the CFP title game. Wins only -- reaching a final is not winning one -- and a
final outranks the `border` column in `michigan.csv`.

(On the one-team views -- **Michigan, Cornell, Detroit** -- the whole card fills
with the opponent's colour where the Sheet's **Shade** column says so, and only
on a win. Every other win is the same colour as a fade, and a game not played yet
is that fade on the opponent's line alone.)

A border is 2px, drawn inward so a framed card is the same size as a plain one.
On the college tabs a filled or faded card without one has no edge at all (his call
2027-01-01), so the borders stand out; a dark card keeps its slim line.
On a loss (every dashed border, and a solid one on a defeat) it is 1px.

**A coloured border flags a result he wants to see: Michigan won, or a rival
lost.** A full maize box was tried first and was too loud, so the frame carries
the flag and the winner's line keeps its own colour. A Michigan win is maize; a
rival losing takes **the border colour of whoever beat them** — Florida State
over a rival reads gold. So an Oregon win over Ohio State is
marked with Michigan nowhere near it (17 such games in CFB alone), and a
Michigan loss is never flagged, including when a rival does it.

`ringColor()` picks a team's border. **On every college tab
it is the school's second colour** (his call 2027-01-01), by a rule drawn from his picks
for the 60 opponents with a border, so a new one needs no picking:

| the second colour | border |
|---|---|
| shows on the dark page | that colour exactly, gold and red included; white is `#fffff7` |
| black or navy | the school's white or silver if ESPN lists one, else white |
| black or navy, on a gold, orange, tan or gray card | a lighter shade of the card |

The four picks that break it are the `michigan:` keys in `BORDERS`
(`colors.py`); his corner colours for that tab are `MICH_SECOND`, his cards `MICH_VIEW`
and his logos the `"m"` rows of `PICKS` in `wincrests.py`.

On the Detroit tabs **he chose one himself for every opponent whose
border was showing on 2026-12-31**: `BORDERS` in `colors.py`. Anybody else gets the
rule: the second colour (ESPN's alternate, corrected by `SECOND` in `colors.py`), or
white if the second is too dark to see. **A white second colour makes no border** (his call that evening): the
team wears a lighter shade of its own (`shadeOf`).
The corner of a shaded card is always the second colour, whatever the
border is.

**The row** heads with what the game WAS, not when it was. Football reads
**`WEEK 1`**, or **`WEEK 1 | ABC PRIMETIME`** when the slot has a name — ESPN
carries `week.number` on every football event. Basketball has no week a viewer
thinks in, so it reads the window (**`SUPER TUESDAY`**) or, failing that, the
day (**`THURSDAY`**).

Down the right edge, three lines at one size, each level with something on
the left (his call 2026-09-10): the **date** against the header, the
**network** against the away team, the **time** against the home team. The
date carries no weekday. It also lives in the header row rather than the meta
column -- that is the only way it can line up with the header -- so `.meta`
stays the two-row grid that matches the two team lines exactly. Measured at
0.00px across the cards when it was built; see NOTES for the `align-content`
trap that broke this silently.

Only **one network** is shown. ESPN lists simulcasts alongside the broadcaster
— "NBC, Peacock", "CBS, Paramount+", "ESPN, ESPN+" — so `primaryNet()` ranks
the majors explicitly; alphabetical order would not do it (BTN would beat FOX).
The full list stays in the data, and the slot rules still read all of it, which
is what lets a "NBC, Peacock" game match the NBC window.
A TV channel always beats a streaming service, so a TNT game carried on HBO
Max reads TNT.

**A game that is an EVENT reads its stage in the header** (his call
2026-09-11): `FIESTA BOWL (SAT)`, `CFP | QUARTERS (WED)`, `NCAA TOURNAMENT | ROUND 1 (THU)`,
`BIG TEN TOURNAMENT | QUARTERS (FRI)`, and for a football title game, which has
no round to show, `BIG TEN CHAMPIONSHIP (SAT)`. Names are spelled out except the
CFP, which stays CFP. A postseason game also carries its YEAR: the season for
football (`2020 CFP | SEMIS (FRI)`), the March for basketball (`2016 NCAA
TOURNAMENT | ROUND 1 (FRI)`). The chip then shows
the location instead of the event name -- except a CFP game short of the
final, whose chip names its bowl (Rose, Cotton, Peach, Fiesta, Orange or Sugar)
rather than the city. `rules.stage_label` builds it from the
ESPN note headline: the sponsor comes off a bowl name (Vrbo Fiesta Bowl becomes
Fiesta Bowl) unless the bowl is named for its sponsor (Guaranteed Rate Bowl),
and rounds are normalised -- 1st Round to Round 1, Quarterfinal to Quarters,
Semifinal to Semis, Final to Championship.

**Card colour follows the broadcast.** On football the three marquee windows
each have a colour (`rules.HEADER_TINT`), and it paints the header, the
network and the kickoff time. On basketball the colour is the NETWORK's
(`rules.NET_TINT`): the network cell always carries it, and on a **Marquee**
game the header and tip time do too. The date stays muted in both. Football
games outside those three windows, and basketball games outside Marquee, are
plain. The HEADER keeps its colour only when a Big Ten team is playing (his call
2026-09-11): Texas-Alabama in FOX Big Noon reads a plain header over a yellow
FOX and kickoff time. Big Ten Tournament and NCAA Tournament cards carry no network colour at all (his call 2026-09-11): the tournament is the story, not the broadcaster.

**Basketball card labels.** A basketball card's header names its slot. FOX
Friday, FOX Primetime and the three ESPN labels are open to anyone; the
broadcast-network labels added 2026-09-10 need **at least one Big Ten team**
and never apply to a conference tournament — `ABC`/`NBC` plus the day on any
day of the week, `FOX Saturday` for the Saturday afternoon `FOX Primetime`
does not cover, and `CBS Sunday`. Everything else falls back to the weekday.

No **game type** is drawn on any card, either view — the field survives only
to drive the Game Type filter.

**The blue chip is the conference championship OR the location, never both.**
A title game is played somewhere, but the title is the story; otherwise a
neutral-site game shows its city, which is also what tells you it was neutral
now that there is no neutral marker. An **OT** note follows where it applies.
Most one-off event names read as the city instead -- see
`event-overrides.json`.

**A card never carries two blue chips** (his call 2026-12-18). The travelling
showcases in `app.PLACE_TOO` -- Champions Classic, CBS Sports Classic and the
Coast to Coast Challenge -- move venue every year, so their cards name the
event AND the place; those used to be two chips side by side and are now one,
joined by a hyphen: `Champions Classic - Madison Square Garden`. An edition
played on a home floor rather than a neutral site (the 2020 Champions
Classic, at Duke) has no place to append and reads as the event alone.

Between those two sits a fourth case: a **home game played somewhere other
than the home team's own building**, which shows the VENUE rather than a city
— Michigan at Northwestern in **Wrigley Field**, Penn State at Michigan State
in **Ford Field**. ESPN calls neither neutral, because there is a home team,
so nothing in the payload says the venue is remarkable; `offsite_games()`
derives it by counting each home team's venues per season and flagging any it
used at most twice. See NOTES for why that is an absolute cutoff and not a
percentage.

**His own tags.** `docs/tags.json` holds the tags he put on games by hand --
174 of them, all on college football and basketball games, and the file is
never rebuilt. The app READS it and nothing more: the tag sheet the page used
to carry, and the GitHub write-back behind it, came out on 2026-09-14, so git
is now the only way that file changes. `seed_series.py` writes the series and
Buy Game tags into it; everything else is typed.

Each entry is keyed by the ESPN game id -- except where two SPORTS share one
id, which ESPN's pre-2013 date-based numbering allows: `290418005` is a 2009
Pistons playoff game AND a 2009 Red Wings playoff game. Those keys carry the
sport, `NHL:290418005`, so one entry can no longer reach both cards; a bare
key for such an id reaches neither and says so in the console. Every id the
archive repeats WITHIN a sport is one game on two cards and keeps sharing its
state, which is why the sport is added only across sports. See NOTES.

## Colours (`colors.py`)

**A win wears the winner's real colour, on every tab** (his calls 2026-12-30).

| card | an ordinary win | a win that is filled |
|---|---|---|
| one team (Michigan, Cornell, Detroit) | the card fades from the opponent's colour, straight across, to the dark card | the whole card, into the second colour at the bottom right corner |
| two teams (College) | the winner's line fades | the same |
| two teams (Rivals): a RANKED rival's loss is filled, any other fades | the whole card fades, as on the Michigan tab | the same |

On College CFB and CBB a ranked rival's loss fills the card when the rival was ranked above
the winner, and fades it to black when the winner was ranked higher (2027-01-01); the CFP and
the NCAA Tournament always fill.
Which other games fill, frame or dash did not change. Three things keep it readable,
all in `app.js`: `trueFill` darkens a colour only until white reads on it,
`inlineOn` never tints a coloured header or network on the college tabs (a network's
colour is exact; a tournament header is white on any coloured card; only maize turns
type navy, and a card of nearly the same colour white), plain type on a coloured
card there is one gray, `QUIET`, and
`winCrest` puts on the logo ESPN draws for that colour. `wincrests.py` picks that
logo, falling back to the all-white one where the team's own would vanish; the
daily build runs it for new teams, and a miss never fails the build. The few logos
he chose himself (Ohio State, Notre Dame, Iowa) are `PICKS` in that file and win.

- **The corner of a filled card** (his call 2026-12-31) is a 150-degree fade in
  `site.py` (`.row.rwash,.row.mich.mwash`), in the colour `secondColor()` gives.
  On every college tab it starts 74% of the way across
  and is wholly the second colour 10% later (his pick 2026-12-31). That holds on nine
  Michigan cards in ten; a two-team card often starts later, its network and time
  sitting in that corner. An ordinary win on those tabs reaches the dark card at 64%. On Detroit's
  the corner starts at 68% and the ordinary fade ends at 78%. `fitFades()` in `app.js` then starts it later on any
  card whose text would run into it (on the Michigan tab, a few at phone width). A team with no second colour stays solid.
- **Michigan's wins are maize** with navy type; an ordinary one does not fade.
- **On every college tab** (his calls 2026-12-31), Notre Dame and the black-and-gold schools
  (Colorado, VCU and eleven more) wear a dark gold: `MICH_VIEW` in `colors.py`. Three
  more cards there are his picks: Villanova light blue, Detroit Mercy red, Bucknell navy.
  Missouri and Vanderbilt are gold for College's sake. Corners (`MICH_SECOND`) and logos
  (the `"m"` picks) hold on all of those tabs too: `hisPicks()` in `app.js`. The
  losing team on a filled card wears his pick too (Ohio State's red O), where he made one
  for every tab; otherwise its own logo if that reads on the card (`l` in
  `wincrests.json`), or the all-white one. Three rivals
  wear ONE logo on every college tab, win or lose (`k`): Ohio State's O with a white name and
  (a black one on maize, `e`), Michigan State's plain white helmet,
  and Notre Dame's navy, edged in white (`r`, `.crest.edged`) on a dark card only. Iowa is
  black on every tab, with its gold in the corner of a filled card.
- An older Detroit opponent keeps the colour and crest of its own era.

The colours do not come from sports-daily's `Colors` sheet tab.

Two overrides where ESPN is wrong (Syracuse returns navy for an orange school;
Texas returns a muddy tan for burnt orange) plus one rule: a **desaturated
near-black primary falls back to ESPN's alternate**, because nine schools
return `#000000` and every one of them would come out the same grey. The rule
alone would give Iowa its gold, so the schools he wants grey are in `OVERRIDES`.

## Upcoming games and the daily build

Games that have NOT been played are harvested for a window running **today
through the coming Sunday**, in Eastern time, and marked `upcoming`. They show
on **TV Windows and the Michigan view only**, carry no score and take none of
the result styling -- no wash, no border, no capitals, no strikethrough. A game
with no TV window is skipped unless Michigan is playing it.

`.github/workflows/daily.yml` rebuilds the site **twice a day, 6am and 6pm
Eastern** (his calls 2026-09-12 and 2026-10-12). That is what keeps the
upcoming window moving, and what brings in last night's finals, the game
types that only a result settles, and the kickoff times and networks
announced since. **The evening build is for the networks**: ESPN names a
football kickoff and its channel about twelve days out, usually on a Sunday
night or Monday -- exactly when the morning build has just run.

cron-job.org starts both builds, at 6:05am and 6:05pm Eastern (Kyle's own jobs,
"Games History" and "Games History PM"). GitHub's own schedule, below, is the
backup.

GitHub schedules in UTC only, so each build is ASKED FOR at several hours and
the job decides which run is the one. The rule is "the first run of the New
York day at or after 6am (or 6pm) that has not already built" -- not "the
hour must be exactly 6", which is what broke it on 2026-09-27: GitHub was
handing these out three and four hours late, every run failed the hour test
and skipped, and three days passed with no build and nobody to say so. Each
half of the day now gets FIVE chances; because a run builds only if that
slot has not been built yet, the extras cost nothing on a normal day and
quietly catch up on a bad one. The site carries a build stamp, so a build
always leaves a commit behind and the check can never mistake a silent
failure for work already done.

**A build that cannot change the published result must not fail the run.**
Saving the ESPN cache is `continue-on-error`, and the push step reckons with
another build landing first: it fetches, resets onto what is published,
re-stages only its own files and tries again, up to three times. A
`git pull --rebase` cannot work here -- every generated file carries a build
stamp, so two builds minutes apart differ on the same line and conflict every
time (2026-12-11).

It restores `cache/` from the Actions cache first, so it re-fetches only the
current season and the upcoming week rather than the whole archive.

## Files

| file | what it does |
|---|---|
| `rules.py` | the rule set, and only that |
| `harvest.py` | ESPN + his Google Sheet -> `output/games.json` |
| `site.py` | builds `docs/` -- HTML, CSS, icons, manifest, service worker |
| `app.js` | the whole client app; `site.py` fills its `__PLACEHOLDERS__` |
| `art/` | the app icon: `icon.svg` and the PNGs `site.py` copies into `docs/` |
| `colors.py` | the colour a win wears, per team (`--write` refreshes new teams) |
| `wincrests.py` | which of ESPN's logos goes on that colour (`--all` measures every team again) |
| `logos.py` | ported from sports-daily; measures both crest variants |
| `seed_series.py` | Home & Home / Neutral & Neutral / Annual / Buy Game tags |
| `series_scan.py` | review tool, not part of the build: finds series candidates for `seed_series.py` |
| `game-overrides.json` | per-game city or event where ESPN has none, by game id |
| `event-overrides.json` | a clean name for a basketball event chip, or null for the city; matched case-blind |
| `network-overrides.json` | networks for the games ESPN lists with none; the window rules then judge them |
| `window-extras.json` | adds a window a game is only FILTERED under (and Marquee) |
| `window-overrides.json` | re-files a game into a window, header and all. Empty since 2026-10-15 -- delayed kickoffs are fixed at the source in `data/kickoff.json` |
| `data/sheet-cache/` | the last good read of each Google Sheet tab, row by row, so he can keep rows collapsed (`--resnap` rewrites it) |
| `data/kickoff.json` | the date, time and networks each game was SCHEDULED for, before any delay |
| `data/` (the rest) | what harvest works out once and keeps: champions, conference maps, final ranks, USCHO, pro seeds and places |
| `docs/tags.json` | **his hand tags, read-only to the app.** Never rebuilt; keyed by game id, or `SPORT:id` where two sports share one |
| `cache/` | raw ESPN responses (gitignored, ~600 MB) |
| `output/` | harvest's own output (gitignored) -- **re-harvest before building locally** |
| `NOTES.md` | every trap that already cost a debugging pass. Read it first |
| `.github/workflows/daily.yml` | the twice-daily build |
