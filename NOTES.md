# The expansion plan (his spec, 2026-09-16)

Agreed before any of it was built. Soccer is NOT part of this app -- a separate
app if ever.

**TABS**, in his order: **Michigan** (Football, Basketball, Hockey) > **CFB**
(TV Windows, Key Games, Rivals) > **CBB** (TV Windows, Key Games, Rivals,
Cornell) > **Hockey** (Cornell, Rivals) > **Detroit** (Tigers, Lions, Red
Wings, Pistons, Cavaliers). Browse is gone. DONE: the Michigan / CFB / CBB
rows (`TOP` + `NAV` in app.js; TAB is still the sport, VIEW the view).

**BUILD ORDER**: make the Michigan card a GENERAL TEAM CARD (team, sport, first
year, inclusion rule, TV or not, colours, Sheet tab as settings) -> Michigan
hockey -> Cornell hockey + Cornell basketball -> hockey Rivals -> Lions -> Red
Wings / Pistons / Cavaliers -> Tigers.

| view | from | games | notes |
| --- | --- | --- | --- |
| Michigan hockey | 2013 | all | his Sheet: shade, borders, home & home |
| Cornell hockey | 2009 | all | same as Michigan |
| Cornell basketball | 2009 | all | same as Michigan |
| Hockey Rivals | | MSU, OSU, ND **NCAA Tournament losses only** | wants to see how teams' seasons ended, like CFB/CBB |
| Tigers | 2006 | walk-off wins, extra-inning wins, no-hitters THROWN BY the Tigers, all playoff games | |
| Lions | 2011 | all, with TV | filters: Primetime, Key Games, Playoffs |
| Red Wings | 1997 | playoffs | |
| Pistons | 2003 | NBA Cup + playoffs | |
| Cavaliers | 2017 | NBA Cup + playoffs | |

Filters on the team tabs are the familiar kinds (opponent, postseason). LIONS:
**Primetime** = every Sunday-night game plus every non-Sunday game; **Key
Games** = WINS decided in the final 2:00 or in overtime; **Playoffs**.

HOCKEY always shows RANKINGS; TV only for the postseason, where it exists.

**DATA, checked 2026-09-16:**
- ESPN team schedules reach every start year above (the 1997 Red Wings Cup run
  is there, 20 games). TV is listed on the 2011 Lions, almost never on old
  NHL/NBA/MLB games, and on recent college hockey postseason games only.
- ESPN has college hockey POLLS only from about 2021-22. Before that, rankings
  come from **USCHO** (his call): `uscho.com/rankings/d-i-mens-poll/YYYY-MM-DD/`
  embeds the whole poll as JSON (`PollDate`, `season` like "20132014", `rnk`,
  `shortname`, `SchoolID`) -- top 20 only. Names need mapping to ESPN's.
- NBA Cup games are labelled by ESPN itself: "NBA Cup - Group Play", "NBA Cup
  Championship".
- TIGERS: walk-offs and extra innings come from the inning-by-inning line
  (home side batted in the last inning; more than nine innings). NO-HITTERS
  CANNOT come from ESPN -- its summary lists 0 hits for BOTH teams in
  Verlander's 2007 no-hitter -- so they are a short list in his Sheet.

## Hockey, as built (2026-09-16)

DONE: Michigan hockey, 2013-14 on, under Michigan > Hockey (sport code `CHK`).
Traps found building it:

- **`hockey_games` is its own harvester**, one team schedule per season
  (`seasontype` 2 and 3; ESPN names a hockey season for the year it ENDS). It
  writes the same card records as Michigan basketball and never touches the
  CFB/CBB loop. Cornell and the Rivals teams go through the same function.
- **ESPN LABELS NO TOURNAMENT GAME BEFORE 2022-23** -- no note, no venue, the
  postseason filed as regular season, on the schedule, scoreboard AND summary.
  Those games are found by DATE: `B1G_HOCKEY_TOURNEY` (first day, and rounds a
  day or a week apart) and `NCAA_HOCKEY_START` (then Regional Semifinal,
  Regional Final, Frozen Four, Championship in order). Cities come from
  `B1G_HOCKEY_CITY`, `FROZEN_FOUR_CITY` and `NCAA_REGIONAL_CITY` (per team --
  Cornell's regionals need adding). 2021-22 has no notes either.
- **Rankings are USCHO's, every season**, top 20, the poll in force on the game
  date. Finished seasons are COMMITTED in `data/uscho/`, because the cloud
  build would otherwise have to reach USCHO from GitHub's servers.
  `USCHO_ALIAS` maps USCHO names to ESPN's (AIC, Lake Superior, Miami, Omaha).
- **Colours**: ESPN's hockey team record rarely has one; basketball's (same
  id) is tried next, and `#000000` is ESPN's PLACEHOLDER, not black. Schools
  with nothing anywhere are in colors.py.
- **A MISSING SHEET TAB IS NOT AN ERROR**: gviz answers an unknown tab name with
  the FIRST tab. `load_sheet` skips a body identical to one already read.
- **TEAM VIEWS HAVE A `focus`** (2026-09-16): the Michigan card serves any team.
  Every team-view record names the team it is about; a game in two views is two
  records, and the de-duplication signature includes `focus` so they never
  merge. app.js reads `teamView()` / `focusId()` wherever it used to test
  `VIEW === "michigan"`. His Sheet is keyed (focus, sport, season, date).
- **CORNELL**: hockey 2009-10 on (Hockey tab), basketball Ivy League and NCAA
  Tournament games only (CBB tab). ECAC Tournament rounds before 2022-23 come
  from the NCAA regional Friday: championship weekend 5-7 days before,
  quarterfinals 8-14, first round 15-21. ESPN's Ivy conference id is 12.
  Ivy Tournament games are always neutral (ESPN names a home team even when
  Cornell hosted in 2026). Cornell's regional cities for 2010, 2017 and 2018
  are unknown -- add them to `NCAA_REGIONAL_CITY` when he gives them.
- **`networks()` reads `media.shortName`** too: a team SCHEDULE lists TV that
  way, not as `names`.
- **A SHELL CHAIN MUST STOP ON A FAILED CHECK**: `node -e ... && harvest; site;
  git push` deployed a broken app.js on 2026-09-16, because `;` carried on
  past the failure. Use `|| exit 1` after the syntax check.
- **USCHO IS THE SOURCE OF HOCKEY DETAIL** (2026-09-16): its team season page,
  `uscho.com/scoreboard/{michigan|cornell}/mens-hockey/YYYY-YYYY/`, embeds every
  game with `arena_name`, `neutral`, `tourn_shortname`, `note` ("Big Ten
  Semifinal (St. Paul, MN)", "NCAA E Reg Champ (Providence, RI)", "Red Hot
  Hockey (...)") and `type` (b10/ec = conference, nc, ex). `uscho_match` pairs
  it to ESPN by date (or the day before) and opponent; `uscho_details` reads the
  stage, city, event, MTE round, GLI frame, Duel in the D and the Garden games.
  Finished seasons are committed in `data/uscho/sched-*.json`. The date
  heuristics above are now only the fallback for a game USCHO does not have.
- **SEEDS** come from each tournament's Wikipedia page (bracket template, or
  the NCAA's qualifying-teams table), kept in `data/hockey-seeds.json` by
  tournament year; a missing current year is fetched on the next harvest. Page
  titles changed in 2025-26 ("ECAC Hockey men's tournament"), so each has
  fallback titles in `SEED_TITLES`.
- **HOW OPPONENTS' SEASONS ENDED** (`mx.finish`: Rd 1, Rd 2, Frozen 4, Final,
  Champs), the champion for the `^`, and the final USCHO rank (`mx.final`).
  The NCAA results come from ESPN's scoreboard across the tournament dates and
  are kept in `data/hockey-ncaa.json` ONLY when all 15 games were read (14 in
  2020-21) -- ESPN's 502s once saved seven partial seasons.
- **HIS HOCKEY NUMBERS** (`hockey_numbers`): non-conference games number by
  week (games within two days share one), "NC" against Hockey East and NCHC
  (and the Big Ten, for Cornell); conference games are "w" -- Michigan's pair
  by opponent, the second game of a series reusing the first's number however
  the schedule splits them (max w10 2013-17, w12 after, w10 in 2020-21);
  Cornell's number by ECAC weekend.
- Ties exist (`g.tie`) and read as neither win nor loss. The hockey NCAA
  Tournament number is a RANKING, not a seed, so `playoffGame` excludes CHK.

# Traps

Each of these cost a debugging pass or would have. Do not rediscover them.

## The Michigan card

**WHERE A CARD PUTS ITS PIECES** (his call 2026-09-13). Most cards read
`[nc7] WEEK 1 | PEACOCK 12:00PM | 9/5/26` up top and the location, the event
and his tags down in the third row. TWO SHAPES INVERT THAT -- the round and
the place go UP, the date and the TV details come DOWN:

| shape | header | third row |
| --- | --- | --- |
| tournament | `2026 NCAA ELITE EIGHT \| CHICAGO` | `SUN 3/29/26 \| CBS 2:15pm` |
| MTE | `[nc7] PLAYERS ERA FESTIVAL \| LAS VEGAS \| FINAL` | `TNT 9:30pm \| 11/26/25` |

The MTE LOCATION sits in the header BESIDE ITS EVENT, with the round last
(2026-09-14) -- the opposite way round from a tournament card, where the round
belongs to the tournament's own name and the location closes the line. Moving
it up there is what leaves the third row able to spell the network, the time
and the date out in full -- no
MTE footer trims anything now. Only six events need a location at all: the NIT
Tip-Off, the Legends Classic, the 2K Classic, the Hall of Fame Tip-Off, the
Roman Main Event and the Players Era Festival. The rest say where they are in
their own names -- Maui, Battle 4 Atlantis, Puerto Rico, Fort Myers -- and show
none. The BIG TEN first and second rounds always drop the word "Tournament";
a semifinal keeps it and shortens to SEMIS instead.

Every tournament header leads with the YEAR (2026-09-14). ESPN does not count
the Big Ten Tournament as postseason, so `g.post` alone missed it and those
headers went bare; `bigStage` carries them now.

**On this view the tournament writes itself out in full** -- `NCAA TOURNAMENT`,
`COLLEGE FOOTBALL PLAYOFF`, and `FIRST ROUND` / `SECOND ROUND` rather than
Round 1 and 2 (2026-09-14). The BIG TEN TOURNAMENT stays short (`BIG TEN
QUARTERS`) because the conference name already carries it. Measured: the
longest header, `2023 COLLEGE FOOTBALL PLAYOFF CHAMPIONSHIP | HOUSTON`, fits on
one line at a 347px phone card, and `.sport` is `white-space: normal` with
visible overflow, so a header that did NOT fit would wrap rather than clip --
check the wrap, not an ellipsis.

**HIS PHONE IS ROUGHLY 410 CSS PIXELS WIDE -- MEASURE THERE, NOT ON A
DESKTOP.** First put at 402 from the two cards below; he then confirmed the
Players Era footer keeps its TIME on his screen with about one character to
spare, which needs 408, so 410 is the working figure. Audit at 402 for a safety
margin and at 410 for what he actually sees.
Calibrated 2026-09-14 from two cards he named as "essentially the max", and
both land exactly on the limit at 402, which is what makes it trustworthy:

  * the 2026 NCAA championship header needs 346px and has 346px -- slack ZERO
  * the 2025-26 Auburn footer needs 276px at full text and has 270 -- it MUST
    give something up, which is why he sees it contracted

A card is 374px at that width, the header gets 346 and the footer 270 (the
Michigan rank box takes the rest). Desktop measurements are useless for this:
at 1280 a card is 378px and almost nothing wraps. Note also that the wrap test
DIFFERS by element -- the footer compares its children's offsets, but the
header holds ONE span, so it has to be measured by HEIGHT against the line box.

**CONTRACT AS FEW PIECES AS POSSIBLE.** `trimMichChips` used to apply every
short form the moment a row wrapped, which left "LCA | N&N" on a card with room
for "Little Caesars Arena | N&N" (his catch 2026-09-14). It now shortens one
piece at a time, re-checking after each, IN HIS ORDER OF PREFERENCE
(`data-trim` on each piece, lowest first):

  1. the two shows      College GameDay -> GameDay
  2. the series tags    Home & Home -> H&H
  3. the location       Madison Square Garden -> MSG
  4. the TV time        ESPN2 9:30pm -> ESPN2

The DATE has no short form at all, so it can never be given up. The header
works the same way -- "NCAA TOURNAMENT" falls back to "NCAA" on the handful of
cards that need it and stays spelled out everywhere else.

Because the trim is measured on the DEVICE, a card sitting exactly on the limit
may contract on one screen and not on another: the 2026 NCAA championship
header has slack ZERO, so it stays spelled out on his phone and contracts in a
402px emulation. That is the mechanism working, not a bug -- do not "fix" it by
hardcoding either form.

**WHERE THE EVENT NAME ALREADY CARRIES THE CITY, the city goes** (2026-09-14):
the Cowboys Classic was always in Arlington and the Jumpman Invitational always
in Charlotte, so printing both wrapped the row for nothing. Those four games
carry `"city": ""` in game-overrides.json. After that the only Michigan card
that still wraps is 2025 Week 14, whose three tags (Big Noon, GameDay, B1G
Protect) are all already at their short forms -- and that one wraps ONLY on
a phone; at a 378px desktop card it sits on one line. Measure both widths
before calling a card broken.

The tournament shape covers the Big Ten Tournament, the NCAA Tournament, the
NIT, the CFP and the Big Ten Championship -- `bigStage` in `michCard`. The
ORDINARY BOWLS are deliberately out of it: a Citrus Bowl header already IS its
location, so lifting the place would print the name twice.

The MTE shape is `g.preseason`, the flag harvest sets on a November neutral-site
event Michigan played more than once.

**THE MTE ROUND IS DERIVED, NOT TYPED** (his question 2026-09-14: did he need to
supply them?). He does not -- an MTE bracket is fixed, so the round falls out of
the ORDER of Michigan's games and whether it won them. Three games means an
eight-team bracket, two means a four-team one:

| games | won so far | round |
| --- | --- | --- |
| 3 | game 1 | `Quarters`, then `Semis`, then `Final` / `3rd Place` |
| 3 | lost game 1 | `Quarters`, then `Consolation`, then `5th Place` / `7th Place` |
| 2 | -- | `Semis`, then `Final` / `3rd Place` |

The label names THE GAME, not the finish: Michigan lost the 2023 Battle 4
Atlantis fifth-place game, so that card reads `5TH PLACE` and the team came
sixth. The Players Era Festival is the one non-bracket -- pool play into a
single placement game -- and is special-cased to `Game 1`, `Game 2`, `Final`.
All 35 MTE games were checked against the real brackets.

There is no Round column: he had one and retired it (2026-09-14), so the
bracket is the ONLY source. To correct a round, correct the logic.

When one of those rows would wrap, the TIME is what goes and the network stays
(`bit(tvTxt, netTxt)`), which is why some MTE footers read `truTV` and others
`TNT 9:30pm`. Measured at a 378px card: every Michigan card fits on one line
except the 2012 Cowboys Classic.

**THE NCAA TOURNAMENT SHOWS THE CITY, NOT THE VENUE.** `rules.display_city`
swaps in the venue for the New York / LA / Chicago / Detroit metros, which made
a Sweet Sixteen read "United Center" when he wants "Chicago".
`rules.tourney_city` overrides it for the NCAA and Big Ten Tournaments
(2026-09-14). The 2020-21 NCAA tournament is the exception -- every round was played in Indiana, so only the
venue tells the rounds apart, and that season shows venues throughout.

ESPN carries NO venue at all for the 2013 Sweet Sixteen and Elite Eight; both
are pinned to Arlington in `game-overrides.json`.


**THE STRIPE RULE** (his Footer column = "Stripe"), written down because he
expects to change it again (2026-09-13). Blue is #003d7a, maize #ffcb05, and
the alternation always STARTS BLUE:

  * more than one footer piece -- alternate between the PIPES, piece by piece
  * one piece, several words -- alternate word by word
  * one piece, a spelled-out date ("Sep 21, 2024") -- the day blue, the YEAR
    maize
  * one piece, one unbroken run ("9/21/24") -- digits blue, separators maize

**SEPTEMBER 21 is his date.** A Michigan WIN on 21 September spells its date
out, in the header and the third row alike; every other date stays in slashes.
Three games in the archive fall on it, two of them wins. I first read "a win
on 9/21" as every win and spelled out all of them -- it means that DAY.

**HIS CASE COLUMN IS THE ONLY AUTHORITY ON CAPITALS** (2026-09-14). "UPPER"
means capitals; ANYTHING ELSE, blank included, means Proper Case with whatever
display name the acronym rules give (Ucla, Njit, Unlv, Utep). The "at " /
"vs. " prefix is a separate span and never takes them. 109 cards are marked
UPPER and 109 render that way.

The app used to hold his CHAMPIONSHIP SCOPES as well -- `CAPS_ALL` (CFB 2023),
`CAPS_ALL_NO_BTT` (CBB 2025), `CAPS_B1G_OPP` (CFB 2021-22), `CAPS_CONF_REG`
(CBB 2013), `CAPS_B1G_TOURN` (CBB 2016/17/24) -- encoding the same 109 cards.
Two sources for one fact meant his sheet could ADD a capital but never remove
one, so the scopes went, along with `michCaps` and `inList`. Removing them
changed NOTHING on the page, which is the proof the two agreed. If capitals
ever go missing, the answer is in the Case column, not in the code.

This RETIRED the inference described below, which had to guess from whether his
opponent cell was written in capitals and got it wrong twice. Keep the history:

**THE NEW YEAR'S SIX READ IN CFP GOLD** (2026-09-14; ended 2027-01-01, see GOLD IS THE CFP'S ALONE) -- Rose, Sugar, Orange,
Cotton, Fiesta, Peach. For Michigan that is exactly three cards: the 2011
Sugar, the 2016 Orange and the 2018 Peach. A CFP game PLAYED in one of them
already takes the gold through its own stage, so the two rules agree.

**A TOURNAMENT HEADER WEARS ITS TOURNAMENT'S COLOUR** (2026-09-14): Big Ten
blue for the Big Ten Championship Game and the Big Ten Tournament, CFP gold for
the CFP, NCAA blue for the NCAA -- the same three the championship rings and
the divider tiles use, with NCAA blue lightened to #4d9ae0 so it reads on the
card. It beats the window tint below, which those cards do not have anyway.

**ONLY ONE GAME IN THE ARCHIVE HAS NO NETWORK NOW.** He supplied the other 19
on 2026-09-14 -- mostly B1G+, the Big Ten's own stream, for early-season home
games against small schools. What is left is FERRIS STATE, 11 November 2011,
which he did not name; B1G+ did not exist yet that season, so it may genuinely
have had no broadcast. ESPN already had the right TIME on every one of the 19,
which was a useful check that they were the games he meant.

**NO NETWORK MEANS NO NETWORK.** ESPN lists no broadcast for 20 basketball
games -- early-season ones against small schools -- and the card used to print
an em dash where the network goes. It shows the TIME alone now (2026-09-14).
The footer's copy had the opposite bug: with no network it dropped the time as
well, so an MTE read "Bahamas | 11/26/15".

**ON THIS CARD A HEADER COLOUR IS ALL OR NOTHING** (2026-09-14). Elsewhere the
network cell carries the network's tint on its own; here that read as an
accident rather than a signal, so whatever colour the card earns paints the
WHOLE header -- and it no longer waits on a Big Ten team. Only the four
broadcast networks have a tint (ABC, CBS, FOX, NBC), which is why 75 of 530
basketball cards colour and the ESPN and BTN games do not.

**AND THE TIME ALWAYS SHOWS HERE -- IN BASKETBALL.** A window label names its
own network, so TV Windows leaves the time off as implied; this view appends it
to the back of the label instead, "FOX FRIDAY 8:00PM". FOOTBALL does not: that
header already carries a week, a window and a date (his call 2026-09-14).

**PEACOCK NAMES ITS DAY** (2026-09-14). He asked after ESPN's Big Monday and
Super Tuesday: those labels exist in `cbb_header_suffix` already, Michigan has
simply never played one. Its weeknight Big Ten package is Peacock, so those
cards read "PEACOCK TUESDAY" / "PEACOCK THURSDAY" on EXACTLY the bracket the
B1G Peacock window uses -- two Big Ten teams, Tuesday or Thursday, someone
ranked. Nine cards take it; a December game keeps "DECEMBER TUESDAY", and a
Peacock game outside the bracket keeps the plain day, which is why one or two
read "TUESDAY | PEACOCK" instead. Label and window agree on all 530 cards.

**THE GREY FRAME MARKS A TOURNAMENT WIN HE HAS NOT COLOURED** (2026-09-14; on a
Michigan-tab WIN it is a darker-shade or NCAA blue header band since 2026-12-31;
his Sheet's Header column, where filled, beats all of this on that tab, finals
included).
#8a8a92 goes on a preseason-tournament game and on ANY POSTSEASON GAME he has
not coloured himself -- an ordinary bowl, the CFP, the NCAA Tournament -- all
of them DASHED on a loss (his calls 2026-09-14). The Big Ten Championship Game
is the one exception, carrying his own blue -- 14 NCAA games
today, no CFP ones, since both CFP wins already carry a border of his. The
order is: "Opponent" first, then his own colour, then the championship rings
(Big Ten blue, NCAA blue, CFP gold), then this grey. A LOSS stays unframed.

**THE ^ IS DERIVED, NOT TYPED.** It marks an opponent that won the national
title the season before, worked out in harvest from the previous season's
playoff finish -- he does not need to supply it. Five games carry it: Alabama
2012, Ohio State 2015, North Carolina 2017-18, Villanova 2018-19, Ohio State
2025.

**THE ACRONYM TRAP RAN BOTH WAYS.** ALL CAPS is his marking for a win in a
capitalised season, so a school whose name IS an acronym is ambiguous, and
`sheet_case` has to tell a name from a case. It first asked only whether MY
display name was an acronym -- "UNLV" against my "Unlv" is a real instruction,
"UCLA" against my "UCLA" is not. Spelling VCU out as "Virginia Commonwealth"
(2026-09-14) made my side ordinary, at which point his "VCU" read as a demand
for capitals and the card came back VIRGINIA COMMONWEALTH. Both guards are now moot -- the Case
column states the answer outright -- and the two cards the guessing could never
get right, UNLV in 2023 and UCLA in 2025-26, are the two it now gets right.

His call on the five that were left: VCU spells out; Utep, Njit, Unlv and Ucla
stay in Proper case, and UCLA still goes up in capitals in the Big Ten years
like every other Big Ten team.

**THE "2021-ONWARD" TOGGLE** (2026-09-14) cuts football to 2021 and later and
basketball to the 2020-21 season and later -- SEASON 2020 in the file, a
basketball season being named for the year it starts in. That off-by-one is the
whole subtlety. It composes with everything else rather than replacing it, so
it narrows whatever is already on screen; 194 football cards become 72 and 530
basketball ones become 205. While it is on the Year list drops the seasons it
hides, since picking one could only return nothing, and it SURVIVES a view
switch -- only Clear Filters puts it back.

**THE NETWORK FILTER IS A REGULAR-SEASON QUESTION** (2026-09-14). Asking for
CBS is asking what he watched on CBS, not for the NCAA Tournament games CBS
happened to carry, so any game with a STAGE is out -- a bowl, the CFP, the Big
Ten or NCAA Tournament, the NIT. A preseason MTE has no stage and stays. The
dropdown drops a network whose only games are postseason, because choosing it
could return nothing: TBS is the one that goes, all 13 of its games being NCAA
Tournament. The counts it changes most are CBS basketball (93 to 53), BTN (154
to 141) and ESPN football (28 to 18).

**THE NETWORK FILTER MATCHES `primaryNet`**, the one network a card actually
names, not every net ESPN lists against a game (2026-09-14) -- so the filter and
the header can never disagree, and the long tail collapses: ESPN3 is primary on
7 basketball cards rather than appearing on 43. His order DIFFERS BY SPORT (`NET_GROUPS`):

  * CFB  FOX, CBS, NBC | ABC, ESPN, ESPN2, FS1, BTN, Peacock
  * CBB  FOX, CBS, NBC, ABC, ESPN, FS1, BTN, Peacock | then whatever else
    carried a game, alphabetically (ESPN2, TNT and truTV among them)

A group with nothing in it brings no bar with it, which is why football shows
two groups and basketball three.

**THE TEAM FILTER ON THE MICHIGAN VIEWS LISTS THE OPPONENTS**, not the teams
(2026-09-14). Michigan plays in every game there, so it is deleted from the
option list, and the rivals are passed to `teamOrder` as the pins. It carries
ONE MORE BAR than the other views: his order here is rivals, then the rest of
the Big Ten, then the other power leagues, then everyone else, where elsewhere
the rivals run straight into the Big Ten. `FILT.team` itself needed no change
-- it is applied before the per-view filter, so it already worked.

## ESPN's scoreboard stopped taking date ranges

**2026-09-16 the 6am build died on a 400** -- "Failed to get events endpoint"
for `dates=20260801-20261231`. ESPN had changed two things overnight, for both
sports: ANY date range is refused, and `limit=1000` is silently IGNORED (the
default 25 games come back with no error -- the worse of the two, since
nothing fails). A single day with `limit=500` still returns the whole slate.

`scoreboard()` now walks a range one day at a time and holds every limit to
500, underneath the old `fetch` signature, so no call site changed and the
cache keys are the same. Finished seasons are cached, so the cost is only the
live season: a local harvest went to about 2.5 minutes. Symptom he saw first:
sheet colours not appearing -- the build never got as far as reading the sheet.

## The stand-ins: games on TV Windows with no window

**TWO SETS OF FOOTBALL GAMES REACH TV WINDOWS WITHOUT A WINDOW** (his call
2026-09-15). They are flagged `standin` in games.json, the app admits them to
TV Windows on that flag alone, and NEITHER IS EVER MARQUEE -- Marquee is still
exactly the three football windows.

1. **The 3:30 CBS game of 2021 and 2022**, which reads `SEC on CBS` in the
   header. The CBS WINDOW does not exist in those seasons -- `cfb_slots` starts
   it in 2023, when CBS bought the Big Ten -- so these games carry no slot and
   `harvest.py` writes the header itself. An SEC team has to be in it:
   CBS put five non-SEC games in that slot over the two seasons (Army-Navy
   twice, two Air Force games, Arizona-San Diego State) and those are not the
   SEC package. 24 games, 12 a season.
2. **Every Big Ten HOME game on FOX, CBS, NBC or ABC from 2021 on**, any day
   and any kickoff, with NO header. Most of these already had a window (ABC
   Saturday takes every Saturday ABC game, and the three Marquee windows take
   the rest), so the flag only ADDS FOX's late-afternoon and late-night Big Ten
   games, the noon CBS and NBC games, and the odd weeknight.

239 games carry the flag; 47 of them are on TV Windows for no other reason.
The upcoming week is tested the same way, so a Big Ten home game on a broadcast
network is there before it is played.

This REPLACED the conference weekly-best waterfall of 2026-09-14 (ACC / Big 12
/ Pac-12, one game a week, picked by rank and withdrawn when the week turned
out to be covered). He erased it on 2026-09-15.

## Power Four/Five coverage

**EVERY TV WINDOW WEEK SHOWS EVERY POWER CONFERENCE** (his call 2026-09-15) --
ACC, Big 12, Big Ten and SEC from 2021, the Pac-12 2021-23 before it broke up.
Week 0 and Conference Championship Week are outside it; the covered range is
week 1 to the week before the title games, and `champ_week()` reads that week
off ESPN rather than assuming a number.

**WHAT COUNTS AS SHOWN.** A game covers its HOME team's conference -- but only
if it is ACTUALLY ON TV WINDOWS, which `_on_tv` decides with the same test the
page uses. A VISITOR covers its conference in exactly two packages
(`COVER_AWAY`): the ACC at an SEC home team on ABC, and the Big 12 at a Big Ten
home team on FOX.

**WHAT GETS ADDED.** Where a conference-week is empty, `cover_ids` picks one
HOME game of that conference. Saturday first; a Thursday or Friday game is
taken only when the week has no Saturday candidate at all (his call
2026-09-15), so a Friday #2 can lose to a Saturday #12. Then his waterfall:
FOX/CBS/NBC, exhausted before ESPN, exhausted before FS1/ESPN2 -- the TIER
ALWAYS WINS, so an ESPN2 game with a #2 team loses to an ESPN game with a #15
team. Within a tier: ranked v ranked by the better rank, then a single ranked
team by its rank, then kickoff -- 7-9pm, 12-3pm, 3-7pm, after 9pm, a morning
game last.

**PICKED FIRST, WITHDRAWN AFTERWARDS**, because nothing knows what a week holds
until every game in it has been decided. Each candidate is admitted in the main
loop and records whether it had any other TV WINDOWS claim (`coveronly`); the
pass after the loop drops the ones whose conference turned out to be shown.
Survivors become `standin`, which is what the page filters on. A withdrawn
candidate keeps whatever other place it had -- Key Games if it has a game type,
the Michigan view or Rivals as `rivals_only` -- and only a game with no other
claim at all is dropped.

**THREE BUGS HE CAUGHT THE SAME DAY**, each of which made an empty week look
full. Worth remembering, because all three were silent:

1. `covers()` never checked the VISITOR's conference, so the two away packages
   read as "any SEC home game on ABC covers the ACC" and "any Big Ten home game
   on FOX covers the Big 12". That alone hid 22 of the missing weeks.
2. Coverage counted every game the ARCHIVE kept, and a game kept for its game
   TYPE alone is on Key Games, not TV Windows. Those games now count as empty
   -- and, being window-less, they are usually the week's best cover.
3. `champ_week` read "FCS Championship - First Round" as Championship Week. The
   FCS playoffs open on rivalry weekend, so weeks 13 of 2021, 2022 and 2023
   were never checked at all. It now ignores any headline with FCS or Round in
   it: 2021-23 are week 14, 2024-25 week 15, 2026 week 14.

ONE CONFERENCE-WEEK HIS RULES CANNOT FILL: week 2 of 2021, the ACC, where no
ACC team hosted on any of the six networks. His fix is Pittsburgh at Tennessee
-- an ACC visitor on ESPN, not the ABC the away rule wants -- pinned by game id
in `COVER_FORCE`. It covers the SEC that week too, which is why Texas-Arkansas
is no longer added.

67 games added, 118 candidates withdrawn: ACC 26, Big 12 20, Pac-12 20, SEC 1,
Big Ten 0 -- the Big Ten never needs one, because every Big Ten home game on a
broadcast network is already a stand-in. `output/cover-added.txt` lists them
after every harvest.

## The name of a postseason game

**ONE LABEL FOR EVERY VIEW**, built by `stageLabel` / `stageYear` (2026-09-14):

    Big Ten Tournament | Championship  ->  2015 BIG TEN TOURNAMENT FINAL (SUN)
    SEC Championship                   ->  2025 SEC CHAMPIONSHIP GAME (SAT)
    CFP | Semis                        ->  2019 CFP SEMIFINALS (SAT)
    NCAA Tournament | Round 2          ->  2013 NCAA TOURNAMENT SECOND ROUND

The YEAR is the one the game was PLAYED in: football's season year,
basketball's season PLUS ONE, since a basketball season is named for the year
it starts. Then the bar goes, rounds 1 and 2 spell themselves out, Semis
becomes Semifinals, a CONFERENCE tournament crowns a FINAL (the NCAA and the
NIT keep their Championship), and a conference title GAME says so.

Two orderings matter. The "Game" test runs BEFORE the bar is removed, or "CFP |
Championship" would become a title game. The "Final" test runs AFTER, and
excludes NCAA and NIT by name.

Spelling the rounds out pushed four Rivals headers onto a second line, so those
views now abbreviate too: `trimStageHeads` drops the word TOURNAMENT from a
label that would wrap, the same way `trimMichChips` does on the Michigan card.
Measured across all eight view-and-sport combinations at 410px and at the fixed
378px desktop card: nothing wraps, and only those four abbreviate.

**EVERY VIEW SPELLS THE YEAR OUT** in a date now -- 9/6/2025, not 9/6/25 -- the
date sitting top right where the room is.

## tags.json

**A CARD IS A `<div>`, AND IT HAS TO CLOSE AS ONE.** Turning the row from a
button into a div (2026-09-14) changed the OPENING tag in both card builders
and left `"</div></button>"` at the end of each. Every card then shipped a
stray `</button>` and one unclosed `<div>`. The parser papered over it at forty
cards and gave way at 530: NINETEEN cards rendered completely empty, and a
header came out with its `[g10]` in the middle. `rowHtml` returned perfectly
good HTML the whole time -- the damage was done by the cards BEFORE it, which
is why checking one card in isolation proved nothing. When a card renders
blank, count the tags across the whole list, not within one card.

**THE SERIES TAG IS DERIVED** (his call 2026-09-14: "try to do it on your own
and me adjust it via chat when needed"). A series is two meetings in
CONSECUTIVE seasons that the two schools arranged between them: non-conference,
outside any tournament, outside a preseason MTE, and NOT under an event name --
the Big Ten/ACC Challenge and the Gavitt Games are the leagues' doing, and he
tags none of them. It must be a MATCHED PAIR: home+away is
`Home & Home` and neutral+neutral is `Neutral & Neutral`, while two homes, two
aways, or one home and one neutral is coincidence and gets nothing. The mixed
rule only ever produced Eastern Michigan 2022 at Crisler plus 2023 at Little
Caesars, which he rejected; he has never hand-tagged a Michigan game
`Home & Neutral` either, so the label now only reaches this view through
tags.json, where all six of his sit on OTHER teams' games. This reproduces 16 of the 17 he tagged by hand with no
disagreements. The 17th is Texas 2024, whose return leg is in 2027 and so is
not in the archive -- which is why a tag in tags.json still OVERRIDES the
derived one.

**THE TAG EDITOR IS GONE** (his call 2026-09-14). He no longer edits tags by
tapping a card, and everything downstream existed only to persist those edits,
so all of it came out: the bottom sheet, the GitHub token in Settings, the
unsaved-changes bar, the pending queue in localStorage, and `lsGet` / `lsSet` /
`token` with them. A card is a `<div>` now rather than a `<button>` -- a
control that does nothing is worse than no control.

**tags.json IS STILL READ, and still matters.** It supplies the footer chips
(B1G East, Home & Home, the show tags) and the handful of games that exist
ONLY there, folded back in by `visible()`. GIT IS NOW THE ONLY WAY IT CHANGES.
`STARTER_TAGS` in site.py is documentation of what it holds, nothing more.

**ESPN'S OLD GAME IDS ARE ONLY UNIQUE WITHIN A SPORT** (found and fixed
2026-12-20). Before about 2013 ESPN numbered a game by its DATE -- 290418005
is the fifth game of 18 April 2009 -- and it restarted that count for each
sport. So the Pistons' playoff game that day and the Red Wings' playoff game
that day carry the SAME id, and tags.json is keyed by id: one entry reached
BOTH cards, and `hide` on either would have taken both out of the Detroit tab.
That is the only cross-sport collision in the archive today.

The fix is `tagKey(g)` in app.js. A key grows a sport ONLY where an id is
genuinely shared across sports -- `NHL:290418005`, `NBA:290418005`. THE OTHER
ELEVEN REPEATED IDS MUST NOT BE TOUCHED: each is one game on two cards (a
Pistons game on the Pistons and Cavaliers tabs, a Michigan or Cornell hockey
game on its team tab and in the college views) and they share their state on
purpose. The set is computed from games.json at load (`crossSportIds`), so a
second collision needs no code.

Two things to know before editing the file by hand. A BARE key for a colliding
id now reaches NEITHER card -- it has to name a sport -- and the app logs a
console warning saying so, because a key that silently does nothing is the
worse failure. And the pro cards do not render hand tags at all, so a tag on a
Detroit game shows nowhere; `hide` and `add` do work there, through
`visible()`. All 174 keys in the file are college games and none of them is a
colliding id, so nothing needed migrating -- verified card by card: 174 tagged
cards before the change and the same 174 after, with no game reading
differently.

harvest.py reads tags.json twice, both times as a set of ids (the series tags
that reach Rivals, and the tagged id that wins ESPN's duplicate-event merge).
Both now strip a `SPORT:` prefix before testing, so either key form works.

## The Google Sheet

**COLUMNS ARE READ BY NAME, and a missing one is simply blank.** `load_sheet`
maps header text to an index and `cell()` answers "" for anything it cannot
find, so a NEW COLUMN costs no code -- he adds it, the next build picks it up.
That is how **Case** arrived (2026-09-14), and how **Round** came and went.

**A COLLAPSED ROW GROUP IS INVISIBLE TO gviz.** This is the worst trap in the
whole pipeline, because nothing looks wrong. His Locations tab holds 302
show-days; with the historical rows COLLAPSED in his browser the export
returned FOURTEEN, and the build quietly stripped 174 GameDay and Big Noon
chips out of the archive. The sheet was never edited -- the rows were merely
folded shut. I diagnosed it as deleted data and was about to offer to restore
it from git.

`LOCATIONS_FLOOR` and `SHEET_FLOOR` in harvest.py ABORT the build when a tab
comes back far short (150 show-days, 600 Michigan rows). A failed build leaves
the last good site up, which a quiet one does not.

**THE SHEET CACHE IS WHAT ACTUALLY FIXES IT (his call 2026-10-19).** The
floors only made the trap loud; he wanted to WORK with the historical seasons
folded away. So every tab is now remembered ROW BY ROW under
`data/sheet-cache/` -- michigan, results, seeds, ratings, locations -- and each
build merges the live read over the remembered one:

| the key | what wins |
| --- | --- |
| the live read returns it | **LIVE**, always -- an edit takes effect |
| only the cache has it | **the cache stands in** -- a collapsed row holds |

So: a collapsed row keeps whatever it last said; a row he wants to CHANGE has
to be open **through a build**, not merely while he types; and a new row in an
open group is live from the first build that sees it. Verified 2026-10-19 by
faking a collapse of 453 of the 560 Michigan CBB rows -- all 453 came back
byte-identical, an edit to an expanded row won, and a new expanded row landed.

**THE CACHE CANNOT FORGET.** A deleted row and a collapsed row are both simply
absent, so a deletion never takes. To retire a row, BLANK ITS CELLS (an edit,
which wins). To drop one for real, run `python harvest.py --resnap` with
everything expanded: that ignores the cache and writes it fresh. The floors
are the backstop for exactly that run, and for a cache that goes missing.

A failed tab fetch now falls to the cache too, instead of returning nothing.
The `N rows stood in from the cache` line says how many a build filled in --
expect it to be nonzero whenever he has rows folded shut, and WATCH IT, along
with the `locations:` and `sheet:` lines; the game count alone will not tell
you.

**gviz GUESSES the header row, and gets it wrong on year columns.** The KP tab
headers are "2025-26", "2024-25" and so on; gviz typed those columns as DATES
and returned every label EMPTY, except the single cell that happened to be
text. It looked exactly like a sheet with no headers. `headers=1` in the query
string settles it -- the first row is headers, no inference. Every sheet fetch
carries it now (2026-09-13).

**An unknown sheet name silently returns the FIRST tab.** Asking gviz for a
tab that does not exist does not error -- it answers with the first sheet in
the workbook, so a typo reads as real data from the wrong place. Check the
header row matches what that tab should have before trusting a fetch.

## Upcoming games and the daily build

**THE BUILD RUNS TWICE A DAY, 6am AND 6pm Eastern (his call 2026-10-12).** The
evening one is for the NETWORKS: ESPN announces a football kickoff and its
channel about twelve days out, usually on a Sunday night or a Monday, which is
exactly when the morning build has just run. Indiana at Michigan and USC at
Wisconsin sat on the tab all of 13 October with no window, having had none at
08:43 -- nothing was broken, the site was simply a build behind. Before the
season-ahead reach this was invisible, because nothing past the coming Sunday
was on the tab to be missing.

**THE SLOT IS READ BACK OUT OF THE COMMIT MESSAGES**, which already carry each
build's New York time, so nothing new is recorded and an older commit still
parses. At or after 6pm is the evening's build, 6am to 6pm the morning's --
which also means a badly delayed morning run counts as the MORNING build
rather than stealing the evening's turn. Both halves keep the same shape as
before: asked for hours early against GitHub's delay, with catch-up runs that
cost nothing on a normal day. Twelve cases were run against the gate before it
shipped, including yesterday's builds not counting for today and a morning
that failed entirely.

**AN UPCOMING GAME IS BUILT BY A SECOND, SEPARATE CODE PATH, and every flag it
does not set is a bug waiting to happen** (his catch 2026-09-14). `mq` was
hardcoded `False` there while the archive computed it through
`rules.is_marquee`, so the Marquee button hid every upcoming game -- he went
looking for this weekend's Big Noon, B1G Time and Saturday Night games and
found nothing. The fix computed `tourney` and `mq` exactly as the archive does.

`type` went the same way on 2026-09-14: an upcoming game can reach KEY GAMES,
but only through a category that does not depend on the result -- which means
BOTH TEAMS RANKED. Feeding the better rank in as the winner can never return an
upset label ("anyone beats #1" needs the loser to be #1), so nothing is ever
announced as an upset before it is played, and the daily rebuild re-files it
once it has been. **A SHOW IS ITS OWN ADMISSION TO TV WINDOWS, and the upcoming path has to work
that out for itself** (his catch 2026-09-14). The Locations matcher runs at the
very END of the harvest, long after the upcoming loop has already dropped every
game with no TV window -- so a game whose ONLY claim is hosting Big Noon
Kickoff or College GameDay never reached the file at all. Kansas-Arizona State
(FS1, noon, no window, Big Noon Kickoff) is the case that exposed it. The
upcoming loop now matches `locs` itself before deciding to drop a game, and
sets `show` from the same test the archive uses. I had told him the missing
Kansas game was expected; it was not.

The remaining hardcodes (`champ`, `title`, `show`, `bfri`, `opener`) really are
unknowable before kickoff, but CHECK against the archive branch before assuming
so -- the two `keep.append` calls should be read side by side whenever a field
is added.

`header` was the FOURTH (his catch 2026-10-12: "shouldn't a lot of the CBB
games you just add have different headers? FOX PRIMETIME, etc"). The upcoming
branch read `head_txt if code == "CFB" else None`, so basketball got no label
at all and every upcoming game read as a bare weekday. It had never shown,
because the window was one week and the basketball season had not started;
reaching to the end of the season put 74 of them on the tab at once. The fix
calls `rules.cbb_header_suffix` with the same arguments the archive uses,
including `espn_saturday_ids` computed over the upcoming events.

**CURRENT NAMES ITS WEEK (his call 2026-10-14):** "the Week filter should
also default to whatever week is current, not say All Weeks (which isn't even
true, since clearly it is filtered)". The dropdown now shows the week Current
settled on, READ OFF THE GAMES IT KEPT rather than worked out a second time --
the fallback to "the latest week there is" would otherwise have to be
duplicated to be got right, and the two would drift.

**IT IS READ AT THE VERY END of `visible()`, off what is actually shown.**
Asking in the middle of the pipeline, just after Current narrows, was wrong
for basketball: Current's fallback is a DATE -- "this Monday onward" -- and
the season filter has not run yet, so next season's games were still in the
list and the keys came back mixed. Three championship games in March and a
league's worth of November fixtures agree about nothing, so the dropdown went
on saying "All Weeks". Football hid it, its Current being a date RANGE that
only one season falls inside.

Three more things follow:
* `visible()` records the week in `CUR_WEEK`, so **the list is drawn BEFORE
  the filters** in `draw()`; the dropdown cannot name a week nobody has
  worked out yet.
* `visibleWithout` puts `CUR_WEEK` back as it found it. The dropdowns run the
  pipeline many times over, and only the one pass that draws the list gets to
  say what the week is.
* **Choosing a week LEAVES Current**, which matters here -- Current pins the
  list to one week and the two would otherwise fight, asking for Week 3 under
  it coming back empty and asking for "All Weeks" going on showing one. This
  needed no code: EVERY dropdown already releases Current, at the top of the
  change handler. A conditional was written for it first, sat below that line,
  and could never have run -- worth remembering before adding another.

**A window that straddles two weeks names neither** -- a Sunday or Monday game
can carry the week either side of it, and a label true of most of the list is
the same complaint again. Measured across every Monday-to-Sunday window of
every season on the tab: ONE case in football (Labor Day 2021, a Monday game
in Week 1 beside Week 2) and none at all in basketball. Current only ever
lands on the live week, so in practice it never meets one.

**AN UNPLAYED TABLE HAS NO LEADER (2026-10-15).** `_b1g_regular` reads the
Big Ten standings and keeps everyone tied for the best percentage. Before the
first conference game every team is 0-0, every percentage is 0, and all
EIGHTEEN tied -- so the 2026-27 basketball header read "B1G: Illinois/Indiana/
Iowa/Maryland/Michigan/..." all the way across. A 0-0 row is skipped now.

**AND A SEASON STILL BEING PLAYED SHOWS NO CHAMPIONS AT ALL (his call
2026-10-15)**, just the count of games on the page. `champLine` asks the GAMES
rather than the calendar -- a season with anything unplayed left in it is not
over -- which is belt and braces over the harvest fix above and covers any
other half-filled champion row.

**EVERY VIEW OPENS ON ITS OWN DEFAULTS (his call 2026-10-15):** "the filters
should all reset when switching from view to view". `switchView` used to clear
them one at a time -- type, windows, Marquee, Current, Highlights -- which
left the season, the team, the network, the week and the rest to follow him
across, so a team chosen on Rivals silently narrowed Combined. It calls
`clearFilters` now, which REPLACES the object so a key nobody names goes too,
then the per-view openings set what that view wants. SORT is reset with them,
or basketball's Key Games would keep whatever order the view before it was
read in. The branch that used to put the season back when LEAVING Rivals or a
team view is gone: it is every view's business now, not those three.

## The College tab

**SECOND AFTER MICHIGAN (his call 2026-10-15):** the two COMBINED views, which
are TV Windows and Key Games at once and are what he browses now, then the
three Rivals lists and Cornell's two.

    CFB | CBB | Cornell HKY | Cornell CBB

**THE THREE RIVALS LISTS LEFT AGAIN ON 2026-10-20**, for a tab of their own,
third and ahead of Detroit:

    RIVALS:  CFB | CBB | HKY

On their own they need no sport in the label, so "CFB Rivals" is simply CFB.
Nothing about the VIEW changed -- same `rivals` view, same `rivalsAllows`,
same filters (Rival, Year, Winner, Postseason) -- only where it is reached
from, so the whole change is NAV plus the `<nav>` row. The TOP key is
"rivals", which is also the view's name; the two never meet, TOP only ever
being looked up as `NAV[TOP]`. College is down to four views, so its viewbar
fits one row at 410px again -- seven used to overflow to 491px.

The views MOVED rather than being copied. HOCKEY had only the two views that
came here, so its tab went with them -- there was nothing left to put on it,
and he had not spotted that when he asked.

**AND THE OLD CFB AND CBB TABS ARE NOW GONE TOO (his call 2026-10-20)**, as he
said they would be when he asked for College: "that will leave the existing
CFB and CBB tabs with only a couple views; that's fine for now, will likely
delete soon". Each held TV Windows and Key Games, and Combined is both at
once. The nav is three tabs wide: **Michigan | College | Detroit**.

The two VIEWS were left behind unreachable for nine days and **swept out on
2026-10-29**: 24 `VIEW === "tv"` / `VIEW === "big"` tests, the Key Games ring
and week clamp, the CBB November-to-March cut, the TV Windows opening, and
`netClass` / `rankedBefore` / `WINDOW_NET` with them. `tvShows` and `keyShows`
STAY -- `combShows` is built from them -- as does `bigViewAllows`, which is
Combined's Game Type cut. Proof the sweep changed nothing: card counts for all
16 views across every season, 5,854 numbers, identical before and after.

`TOPS` is `Object.keys(NAV)`, so the swipe order follows the nav order with no
second list to keep in step; the only other place the tabs are written out is
the `<nav>` in site.py.

## Combined: TV Windows and Key Games at once

**A FOURTH CFB VIEW (his call 2026-10-14):** "add a view to the CFB tab that
combines the two. Keep all filter abilities when you smash together (so I
could highlight marquee games, or filter by upset type, etc)." A third of
football's Key Games are not on TV Windows -- 65 of 195 across 2021-25, which
is what prompted it -- so neither tab alone is the whole picture.

**IT ASKS `keyShows` FIRST, then `tvShows`.** Order matters: a game kept only
for the Michigan and Rivals views (`rivals_only`) belongs here through the Key
Games door and would be turned away at the other one, the TV test excluding
those outright. The TV test was lifted out of `visible` into `tvShows` so the
two views ask the same question rather than a copy of it.

**EVERY CONTROL BOTH SIDES HAVE.** The Game Type and TV Window dropdowns
already appear together, each being hidden only on the view it would cross
("VIEW !== tv", "VIEW !== big"), so Combined got them free. Current, Marquee
Windows and Upsets each had to be told about it, as did "Important Results" in
the Game Type list.

**IT OPENS PLAIN** -- the newest season, oldest first, no Current and no
Marquee. Neither parent's opening suits it: Current pins the list to one week
and hides everything Key Games brings, and Marquee hides most of it the other
way. It is a view for looking across a season, so it starts by showing one.

**IT REACHES BACK AS FAR AS KEY GAMES DOES**, 2014 for football, and he knows
the pre-2021 seasons have no TV Windows side to them ("just knowing there will
be no TV Windows impact for now"). 2018 shows 29 games, all of them Key.

**BASKETBALL HAS THE SAME VIEW (his call 2026-10-14, "duplicate all this for
CBB").** Almost nothing needed changing: `tvShows`, `keyShows`,
`rivalWonShows`, `combPaint` and `weekKeyOf` were already written per sport,
and `KEY_FROM` carries the 2011-12 floor. Two things differed.

* **The WEEK dropdown, not the months.** Basketball's two parents disagree:
  TV Windows buckets by week, Key Games by month, because its seasons run back
  to 2011-12 and it has "no conference-play line to draw". But `cbbWeekNo` is
  computed from January's first Saturday and works as well in 2011 as in 2026,
  and November, December and Postseason are buckets in that same list -- so
  Combined takes the finer of the two.
* **TV Windows' November-to-March gate is left to TV Windows.** It makes NO
  difference here, measured: every basketball game the TV door admits already
  passes it, a window or a showcase implying the months. 1,340 games either
  way.

1,340 cards, 54 to 166 a season, 0 to 18 of them dashed. **The 61 orphaned
basketball games are visible at last**, the same ones that prompted all this.

**A CONFERENCE COVER IS NOT A REASON TO BE ON COMBINED (his call
2026-10-15):** "remove the Big XII/ACC extra games that we add". Those are the
games added so every TV Windows week shows each power conference -- 73 of
them, 28 ACC, 23 Big 12, 20 Pac-12 and 2 SEC, and none at all for the Big Ten,
whose own windows and host stand-in always cover it. They STAY on TV Windows,
where filling the week is the point; Combined is what was ON and what
mattered, and a game put in to fill a gap is neither. 68 leave, the other 5
carrying a game TYPE and so coming back through the Key Games door -- which is
right, because there they earned it.

A surviving cover used to be indistinguishable from the NAMED stand-ins (SEC
on CBS, a Big Ten host on a broadcast network), both reading only `standin`.
Harvest now writes `cover` on the covers alone, so the view can keep the
packages and drop the gap-fillers.

**TWO RIVALS PLAYING EACH OTHER LEAVE COMBINED (his call 2026-10-14):** "drop
all Rival vs Rival unless marquee (no border) or included on Results
(shade/border as listed)". One of them had to win, so the result says nothing
he wants said -- but a marquee window is a reason to have watched it, and a
game on his Results sheet is there because he put it there. 27 such games
across both sports; 9 stay, 7 for the marquee and 2 from the sheet; 18 go.
A surviving pair wears NO border of its own, the sheet painting the two that
have one. Michigan is never a rival, so a Michigan game is never a pair.

The drop is a filter on the VIEW, not on one door: a rival pair can arrive
through `tvShows` as easily as through `rivalWonShows`, so `combShows` turns
it away before either is asked.

**HIS SHEET OVERRIDES THE DASH, not just the colour (his call 2026-10-14):**
"rival wins should probably always be dashed (unless specified on sheets)". A
Border column names a solid colour, so the dashed edge goes with the grey it
replaced -- 2012-03-04 Ohio State over Michigan State had been reading dashed
in Ohio State's red, which was the two rules each winning half the argument.
`mloss` is suppressed the same way, on COMBINED only; the other views keep it.

**UPSETS IS ON BOTH COMBINED VIEWS (his call 2026-10-14)**, football and
basketball. CBB Key Games still has no such button: that view is unchanged.

**EVERY MICHIGAN WIN AND EVERY RIVAL LOSS, on basketball's Combined (his call
2026-10-14).** Football's Key Games has admitted these since 2026-09-20 --
"any Ohio State / Michigan State / Notre Dame LOSS, and any Michigan WIN" --
and football's Combined inherits them through `keyShows`. Basketball's Key
Games is its CATEGORIES AND NOTHING ELSE (same date), so a Michigan win over
an unranked team reached neither view. `michRivalShows` is that football rule
written for basketball, on COMBINED ONLY; CBB Key Games is deliberately
unchanged, and the function returns false for football so that view does not
move either.

"Except to each other" needed no code: `bigViewAllows` already bars a game a
rival WON, so Michigan State losing to Ohio State is refused for Ohio State
having won it.

**The POSTSEASON is in**, unlike football's version of the rule, which stops
at `g.bowl || g.stage`. He asked for every Michigan win and a Big Ten
Tournament quarter-final is one; that choice is worth 34 of the games. The
view goes from 1,341 to 1,696 -- 267 Michigan wins and 88 rival losses added.

**NOTRE DAME IS A RIVAL IN THE APP IN BOTH SPORTS**, where harvest treats them
as a football rival only (`RIVALS_BY_SPORT`). `isRival` reads one flat list.
21 basketball games involving Notre Dame are in the file, all `rivals_only`,
so this has always been true of Key Games and now carries into Combined. Not
introduced here, not changed here.

**COMBINED HAS ITS OWN SHADING (his calls 2026-10-14)**, `combPaint`. The
shape is the same on both sides -- a BORDER says it was a marquee window, a
FILL says the result mattered -- and the fill takes the WINNER's colour for
free, `--winwash` already being set from whoever won.

| | border | fill |
| --- | --- | --- |
| Michigan loses | dashed grey, always | no |
| Michigan beats a ranked team or a rival | only if marquee | yes |
| Michigan wins in a marquee window | yes | only if ranked/rival |
| a rival loses while ranked, in a marquee | yes | yes |
| a rival is upset | only if marquee | yes |
| a rival loses in a marquee window | yes | only if ranked or upset |

Two rivals playing each other still cancel out: one of them had to win. A
CONFERENCE TITLE GAME is coloured by its winner instead, dashed grey when a
rival won it -- `.dsh`, because `mloss` cannot say it with Michigan not in the
game. The CFP keeps its gold (2026-10-02): he did not ask for it to go, and it
is the one colour that outranks a conference title. His Results columns
(`imx`) still override everything, which is why the 2023 Texas-Washington
semifinal wears Washington purple.

**92 GAMES WERE ON NO TAB AT ALL**, and Combined now has a third door for
them (his call 2026-10-14). Every one is a game a rival WON, every one carries
a category, and all three doors refused them: Rivals wants a rival LOSS, Key
Games bars a rival win by design, TV Windows bars `rivals_only`. The harvest
keeps them to fill Key Games' older seasons -- "carrying their category and
nothing else" -- so the app simply had nowhere to put them. 61 basketball, 31
football; 85 of them before 2021.

I had told him these games "reach the Rivals tab and nothing else". That was
WRONG and worth remembering: `rivalsAllows` needs `g.rivals` or
`g.rival_loss`, and a rival WIN has neither. He spotted it at once -- "why are
any sort of rivals wins living on Rival?" -- and the honest answer was that
they were living nowhere.

What he noticed first was the conference finals: the tab showed every other
one and silently dropped the six Ohio State and Michigan State won.
`rivalWonShows` admits a rival win that carries a type or a title, from Key
Games' own season floor, on COMBINED ONLY. It adds 38 football cards.

**A RIVAL WIN READS DASHED GREY, whatever else the game was** -- a conference
title they took, an ordinary ranked win, or a Michigan loss to one of them,
which is the same news said twice. That is 124 dashed cards across the
thirteen football seasons, 10 to 20 a year.

(The first build borrowed Key Games' `keyRing` wholesale; `combPaint`
replaced it on 2026-10-14. His Results `imx` still reads this view.)

**The clamp on unplayed games stays Key Games' alone.** Combined shows the
season ahead the way TV Windows does; what Key Games keeps out is Michigan's
fixture list, and Combined reaches those only through a game TYPE, which
needs both teams ranked.

**2021-ONWARD IS ON BOTH COMBINED VIEWS (his call 2026-10-14).** The filter
is old -- it is the Michigan views' button -- and the floor is the sport's
own: football from 2021, basketball from the 2020-21 season, which is season
2020 in the file. Combined is the one list that spans both eras, Key Games
reaching back to 2014 and 2011-12 while TV Windows begins in 2021, so it is
the one that needed a way to cut.

**ASKING FOR AN OPPONENT IS ASKING WHAT HAPPENED (his call 2026-10-14).** On a
TEAM view, choosing a team drops the games not yet played. Those tabs load the
season ahead whole, so "Michigan vs Ohio State" ended on a fixture with no
score sitting under a list of results. It applies only where he PICKED a team;
the unfiltered view still shows what is coming, which is the point of loading
it. Note the Combined tab on the Michigan view already dropped every unplayed
game (2026-09-24) -- this is the per-sport tabs.

**ESPN WROTE EVENT NAMES IN CAPITALS BEFORE ABOUT 2021, and carried the
sponsor** -- so loading the older basketball seasons brought a mess of footer
chips with them (his catch 2026-10-14: "some of the Big Ten/ACC Challenge
footers are way too wordy, the Crossroads Classic is inconsistent"). The event
name comes straight from ESPN's headline, so `event-overrides.json` is where
it is fixed; 24 entries were added and the rendered names went from 56
distinct to 41, with no ALL-CAPS and no sponsor left in either.

Three kinds of mess, and one decision each:
* **Capitals with a cased twin already in the file** -- CROSSROADS CLASSIC,
  BIG TEN/ACC CHALLENGE, JIMMY V CLASSIC, GAVITT TIPOFF GAMES. Folded on.
* **Sponsors**, which ESPN changes yearly, so one event wore five names:
  the Challenge was ACC/BIG TEN ... DICK'S SPORTING GOODS (2012, 2014),
  ... LG V20 (2016), ... Continental Tire (2018, 2020, 2022) and plain
  Big Ten/ACC Challenge (eleven seasons). All now Big Ten/ACC Challenge, 35
  games. Note TWO of those sponsor forms were in the 2021-26 era he was happy
  with, so this was not purely a pre-2021 problem.
* **Two names for one event** -- Gavitt Games and Gavitt Tipoff Games, both
  used in 2023. Unified on the shorter.

**The NCAA Tournament's three name variants were left alone** -- MEN'S
BASKETBALL CHAMPIONSHIP, Men's Basketball Championship and NCAA Men's
Basketball Championship, 68 games. Every one carries a STAGE, and `rowHtml`
shows the event chip only when there is none, so not one of them renders.
The other footer chips were checked too: city, offsite and the series tags
have no capitals problem.

**FIVE OF THE NAMES I CHOSE WERE NOT WANTED AT ALL (his call 2026-10-14):**
"give the city for all of those (except Germany) instead of the event name".
The Gotham Classic, the Armed Forces Classic, the Big Four Classic, the
Hoophall Invitational and the Jerry Colangelo Classic are each one or two
games nobody calls by name, so their overrides are `null`, which forces the
CITY. They now read Madison Square Garden, Germany and Honolulu, Des Moines,
Miami and Phoenix.

**RAMSTEIN NAMES A COUNTRY MORE USEFULLY THAN A TOWN.** The 2012 Armed Forces
Classic was played at Ramstein Air Force Base; `CITY_OVERRIDES` maps it to
Germany. And the Gotham Classic resolves to MADISON SQUARE GARDEN rather than
New York, which is his own venue-for-metro rule (2026-09-11) working as
intended, not a miss.

**INDIANA CLASSIC IS THE INDY CLASSIC** (his call 2026-10-14, answering
whether the 2016 Purdue Fort Wayne game at Indiana was the same event as the
2022-onward neutral-site one: "same"). I had guessed they were different and
named it Indiana Classic; they are not. Nine games now, 2016 and 2022-25.

## Basketball's four buckets

**NOVEMBER, FEAST WEEK, EARLY DECEMBER, LATE DECEMBER (his call 2026-10-14)**,
replacing the two that were simply November and December. Measured across
sixteen seasons the breaks are real, and they are THANKSGIVING-relative:

| bucket | games | conference | what defines it |
| --- | --- | --- | --- |
| November | 88 | 0 | Champions Classic (23), Gavitt |
| Feast Week | 144 | 2 | Maui (20), Battle 4 Atlantis (19) |
| Early December | 118 | 27 | Jimmy V, Big 12-Big East Battle |
| Late December | 120 | 29 | CBS Sports Classic (13), Jumpman |

The seams are where the numbers turn: the named-event share goes 50% to 69%
into Feast Week, conference games go 2 to 27 out of it, and the holiday
showcases mark the last. **A FIXED CALENDAR LINE CANNOT HOLD THEM.**
Thanksgiving moves between the 22nd and the 28th, so the Feast block starts
anywhere from 12 to 18 November, and in 2013, 2019 and 2024 it runs into
December -- Battle 4 Atlantis games played on 1 December would land in "early
December" under a mid-month cut. `cbbBucket` counts whole weeks from
Thanksgiving week, so -1 and 0 are the fortnight. He named the first bucket
NOVEMBER rather than Opening.

Marquee still clears when any of the four is chosen, as it did for the two:
Marquee is a January-onward idea and the bucket would open empty under it.

**A DECEMBER CONFERENCE GAME STOPS SAYING SO AFTER CHRISTMAS (his call
2026-10-14).** "December Saturday" exists to mark the handful of Big Ten games
played before the new year, which do not otherwise look like conference games.
By the 25th that has stopped being a surprise. 17 of the 53 December Big Ten
games lose the label -- nine of them from 2020-21's compressed season, the
rest from 2011, 2012, 2014 and 2015. Since 2017, outside that one season,
every December Big Ten game has been played before the 25th anyway.

## What CURRENT opens on

**THE SEASON THAT IS UNDERWAY, OR THE NEXT ONE TO START (his call 2026-10-20:
"Open on Nov 2026-27").** `enterCurrent` used to take the newest season with a
game PLAYED, which is right for ten months of the year and wrong for the other
two: in October the newest played basketball season is LAST season, so College
CBB opened on April's national championship -- one card, the end of a season he
had finished with. `currentSeason` asks instead whether today falls between a
season's first game and its last, and when none is underway takes the one
starting soonest. Football is unaffected: today sits inside its season.

**AND WITH NOTHING BEHIND US, CURRENT TAKES THE FIRST WEEK RATHER THAN THE
LAST.** Once an unstarted season is open, every game is ahead, and "the latest
week in the pool" would land on March 2027. The opening block is asked for by
its WEEK KEY rather than by seven days, so basketball answers with the whole
November bucket and the Week dropdown reads "November" through `CUR_WEEK`.

**THE TRAP THAT MADE THE FIRST ATTEMPT LOOK FIXED WHEN IT WAS NOT:** this
block runs BEFORE the season filter, so `list` still holds every season. With
the Year dropdown correctly reading 2026-27, "the latest week behind us" was
still last April's final, and what survived was everything from that Monday on
-- all 94 games of the new season, looking plausibly like a working Current.
`curPool` scopes the question to `FILT.season` first. The `CUR_WEEK` comment
further down was written about the same trap.

Opens today on **2026-27, November, 2 games** -- Notre Dame against Villanova
in Rome and UConn at Michigan in Boston, the only two November windows
announced so far. It fills in as the networks name more.

## Thanksgiving and Black Friday in a CBB header

**The two days of the year that have their own name (his call 2026-10-20),
on the College CBB view.** A basketball card with no window label reads its
WEEKDAY, so Feast Week's MTEs -- Battle 4 Atlantis, the NIT Tip-Off, Fort
Myers, Las Vegas -- all read a flat THURSDAY or FRIDAY on the two dates nobody
calls that. `holidayDay` names them instead: 15 games on Thanksgiving, 26 on
the Friday after (27 exist; one does not reach the view).

It is built on the SAME fourth-Thursday reckoning as the November buckets
(`thanksgiving`), so the two can never disagree about which Thursday it is.
It sits where the WEEKDAY sits, not in front of the label, so a window still
outranks it exactly as it outranks the day name -- which displaces nothing as
things stand, all 42 of those games carrying no header at all.

**SCOPED TO `VIEW === "both"` AND THE CBB TAB**, which is where he asked for
it. Michigan's own basketball view builds its header from `lead`/`tail`
rather than this branch, and the old CBB tab's two views still read the plain
day: 82 other Thursdays and 57 other Fridays on College CBB are untouched.

## Wins, and Positive

**Two buttons that cut by what the RESULT was (his calls 2026-10-20).** Both
sit among the ordinary filters in `visible`, so they stack with the season,
the opponent and the rest.

**WINS, on all four Michigan views** (Football, Basketball, Hockey, Combined;
`VIEW === "michigan"`, so Cornell's two do not have it). Football and
basketball are simply the games Michigan won. HOCKEY counts an overtime win
and a shootout win, and `michWon` needs two clauses to say so:

* an OVERTIME win is marked `win` like any other -- ESPN names the winner;
* a SHOOTOUT goes down as a TIE, so only `sho_win` says who took it, which
  harvest reads off USCHO's note and records RELATIVE TO THE FOCUS TEAM. A
  Big Ten tie settled in 3-on-3 (`rules.EXTRA_POINT`) is recorded the same way
  and counts the same.

A pure tie is out, a shootout LOST is out, and an unplayed game is out. Of
Michigan's 517 hockey games: 281 won in regulation or overtime, 15 more in a
shootout or the 3-on-3, 170 lost, 23 tied with nobody taking them, 28 to come.

**The 2018 GLI, settled 2027-01-01.** Michigan Tech won the semifinal shootout 2-1
(mgoblue.com recap, 12/30/2018) and USCHO carries no note of it, so it read as a
tie; it is in `SHOOTOUT_FIX` now and is a dashed loss. The next day's game with
Michigan State had overtime but NO shootout: a true tie, third place shared.

**A WEEKEND SPLITS UNDER THIS, deliberately.** Hockey cards are built AFTER
filtering (`hockeyUnits`), so a weekend Michigan split comes back as a
one-game card -- which is what "no losses" has to mean. That is the opposite
of the HIGHLIGHTS filter, which asks its question of the whole card on purpose
(his catch 2026-09-25) so a hand-picked weekend is not torn in half. The lone
card renders correctly: `series[1]` is undefined, so the rank box goes and
Michigan's rank reads in maize beside the footer, exactly as a single MTE game
already did.

**POSITIVE, on the College CFB and CBB views** (`VIEW === "both"`): everything
except a Michigan defeat and a win for Ohio State, Michigan State or Notre
Dame. It is WIDER than Wins on purpose -- these views carry games Michigan is
not in, and a game neither Michigan nor a rival plays in is neither good nor
bad, so it stays. An unplayed game stays too: not a bad result, not a result.
TWO RIVALS PLAYING EACH OTHER ALWAYS PRODUCE A RIVAL WIN, so the pair goes;
few reach these views anyway, Combined already dropping them unless the game
is marquee or one of his Results (2 such games in CFB 2023, 1 in CBB 2023-24).

Like every button but Sort, both RELEASE CURRENT when pressed, and `enterCurrent`
clears them by rebuilding `FILT` without them -- the same contract `upset` has.

## The Lions' two score boxes

**ONE BOX BECAME TWO (his call 2026-10-29).** The Lions card drew a single
bubble reading "31-30"; it now draws Detroit's figure and the opponent's in
boxes of their own, in that order -- the one the combined box already read.
A DEFEAT ITALICISES BOTH, as it italicised the one.

His Lions tab carries four colour columns in place of the old Score pair:

    Lions BG | Lions Font | Opp BG | Opp Font

**A TAB MAY NAME ITS OWN BOX AFTER ITS TEAM.** `load_sheet` reads
`cell("score bg") or cell(tab.lower() + " bg")`, so "Score BG" and "Lions BG"
both answer for the team's own box and the remaining four Detroit tabs keep
working untouched -- HIS CALL, 2026-10-29: "Leave the other teams as is". They
can convert one at a time, columns first, with no code change. `opp_bg` and
`opp_font` are new keys on the same box dict.

**A BOX HE HAS NOT COLOURED READS THE UNPLAYED GREY** (his call), `UNSET`
#4a4a52 with white ink -- not the team's PRO_BOX default and not the other
box's colours, so a blank cell looks the same as a game not yet played. The
eleven remaining 2026 games show two grey boxes, which is what he expects.

**OVERTIME UNDERLINES THE WINNER'S BOX AND ONLY THAT ONE (his call
2026-10-29).** The generic rule is `.row.ot .tl.won .sc`, written for a card
where each team owns its own score. On the Lions card `.tl.won` means DETROIT
won, and it reached every `.sc` inside -- one box until the split, two after,
so an overtime win underlined the opponent's losing figure as well. The mark
now goes on the WINNING TEAM's box, whichever side that is, which is what the
generic card has always meant by it. Three consequences:

* an overtime WIN underlines Detroit's box alone (7 games);
* an overtime LOSS underlines the OPPONENT's box, where nothing was
  underlined before -- the single box could not say it (4 games);
* a TIE underlines neither, nobody having won it (2 games: 2021-11-14 and
  2019-09-08).

`:not(.u)` keeps the blanket rule and the box's own mark off each other rather
than fighting on specificity. The other four Detroit tabs and the Michigan
views are untouched -- their one box still carries the blanket rule, so a Red
Wings overtime win reads exactly as it did.

**TWO TRAPS WORTH KEEPING:**

1. `.row.mich .tl` is a TWO-COLUMN GRID. A third child drops to a row of its
   own, so the pair travels inside one `.sc2` wrapper. At 410px the pair
   measures 71px against the single box's 68 -- no wider in practice.
2. A SHUTOUT IS A SCORE, NOT A BLANK. Scores arrive as numbers, so testing
   `t` for truthiness emptied the box on a 0. Three games in the archive would
   have been wrong: 2018-12-30 (31-0), 2020-11-22 (0-20), 2022-10-09 (0-29).
   It is tested against null instead.

Checked against the sheet row by row for 2023: twenty games, zero mismatches
on all four colours. The font colours still take the `readable` nudge his
sheet colours have had since 2026-09-18, so #b0b7bc on blue renders #ccd0d3.

## The Detroit tab's season line

**TWO LINES (his call 2026-10-12): what his team did, then who won the
league.** The first is the furthest playoff round it reached, or -- where it
missed the playoffs -- its place in its DIVISION, with the record either way.
The second names the champion of that season in their own colours.

    Wild Card Round (No. 3, 12-5)        4th NFC North (9-8)
    Super Bowl: Kansas City              Super Bowl: Philadelphia

**NONE of the first line can be counted from the games**, which is why this
needed a harvest and not just a template. The app holds 29 Tigers games a
season, not 162, so the record comes from the standings; a division table is
not a thing a schedule knows; and the champion is almost never a Detroit game
at all. `pro_division` and `pro_champ` write `data/pro-place.json` and
`data/pro-champs.json`, and nothing is cached until `pro_season_over`, so a
running season is asked again every day.

**ESPN DOES NOT ORDER A STANDINGS TABLE, whatever one season suggests.** The
2023 NFC North came back in order and the first build read the place straight
off the row. The 2024 one comes back Minnesota, Green Bay, Chicago, Detroit --
and the Lions went 15-2 and won it, so the tab said "4th NFC North (15-2)".
The place is COUNTED now, as the college table always did it: hockey orders on
POINTS (ESPN gives it no `winPercent` at all), everything else on win
percentage.

**Two name collisions, both caught before they shipped.**
* `pro_place` was already taken -- it reads a pro team's CITY off its ESPN
  record -- and defining the division one over it broke the team table before
  the first fetch. The new one is `pro_division`.
* A pro team must be keyed BY LEAGUE in `teams`. ESPN's bare "12" is the
  Kansas City Chiefs here and the Arizona Wildcats in the college tables, so
  registering a champion under the raw id would have painted a Super Bowl
  winner in Arizona's red. The key is `nfl-12`, as the game rows already use.

**Three more traps worth naming.** `level=3` is what returns DIVISIONS; the
default standings call gives conferences, so the NFL comes back as two tables
of sixteen. ESPN dates a winter season by the year it ENDS, so the NBA and NHL
ask for `season + 1` -- the fifth caller to meet this, after the college
standings, the final polls twice and `conf_map`. And the NBA CUP is played in
November and carries a stage like any knockout, so "the furthest round" would
have been a group game in every year the Pistons entered one; it is excluded
by name.

**EACH TAB READS ITS OWN WAY (his calls 2026-10-12).** The parenthetical is
seed, then the DIVISION TITLE where he won it outright, then the record:
"ALCS (No. 3, AL Central)", "Wild Card Round (No. 6, 9-8)". The Tigers go
without a record entirely; every other tab keeps it. Football's rounds are
renamed ("NFC Wild Card" to "Wild Card Round") and basketball's two
"Conference" rounds name the conference instead -- EASTERN, both teams on that
tab being Eastern; a Western one would have to read it off the game. Baseball
and hockey already read the way he says them.

**A "CONFERENCE" ROUND NAMES ITS CONFERENCE (his calls 2026-10-12), and
Semifinals shortens to Semis in basketball.** The abbreviation is for these
tabs ONLY -- he was asked and said so -- and Michigan's Big Ten Tournament
goes on spelling itself out (2026-09-14, with a `data-short` back to "Semis"
when the header is cramped). The Detroit replace runs AFTER that expansion and
is a no-op on a stage ESPN already spells out.

**THE CONFERENCE IS READ, NOT ASSUMED.** The first build hardcoded "Eastern",
both basketball teams on the tab being Eastern, and that would have been wrong
the moment hockey wanted the same treatment: the Red Wings played in the
WESTERN until 2012-13 and the Eastern since, so "Conference Final" is Western
on a 2008 card and would be Eastern on a 2026 one. `_pro_div` carries the
conference down the standings tree -- testing the node's OWN name too, since
for the older hockey seasons ESPN returns no division and the table found IS
the conference -- and `pro_division` stores it as `conf`.

**THREE PLACES NAME A ROUND, and the first build taught one.** The season
line, the shared `stageLabel`, and the pro playoff card, which builds its own
header off the raw `g.stage` because `stageHead` runs only for the tournaments
in `bigStage` and a conference round is not one of them. A Pistons 2005-06
headed "Eastern Finals" sat above six cards reading "2006 CONFERENCE FINALS"
until all three went through `proStage`. It takes the game's own `focus`, so
it works wherever the card is drawn rather than only on the open tab.

**A TITLE READS JUST "CHAMPIONS" (his call 2026-10-12)**, not "STANLEY CUP
CHAMPIONS": the line below already names the trophy and who lifted it --
"Stanley Cup: DETROIT" -- so spelling it out up here said it twice. He named
the Red Wings and the Pistons and "any other future Detroit"; it is applied to
the whole tab, the Cavaliers included, because the second line names the
trophy for them in exactly the same way.

**ESPN NAMES NO DIVISIONS FOR THE OLDER HOCKEY SEASONS**, only the
conferences, so the Red Wings come back "Western Conference" before 2013-14.
That reads as plain "Western" (his call 2026-10-12) -- " Conference" is
stripped alongside " Division". The 16 rows already cached were migrated in
place rather than refetched.

**A PHONE DROPS THE SEED AND THE RECORD OUT OF THE MIDDLE of that
parenthetical**, and comma surgery on what is left reads badly -- "(, AL
Central, )". So it is written out TWICE, `.sfull` and `.sshort`, and the
stylesheet swaps them. Where nothing survives the short form, nothing is
drawn.

**COLOUR SAYS HOW THE SEASON WENT, in each team's own (his call 2026-10-12).**
The Tigers and the Lions have two: one for going out in the first round they
played having NOT won the division (Tigers navy, Lions silver), the other for
anything deeper (Tigers orange, Lions blue) -- and a division title counts as
deeper whatever happened next. The Red Wings wear red, the Pistons teal, the
Cavaliers gold for any playoffs at all. A season that missed them is plain.
"One round and out" is measured as the whole postseason being a single stage
he lost, which is why it is counted from DISTINCT stages rather than games.
Every hex is the team's own from ESPN except the Pistons', whose teal is the
1996-2001 identity ESPN does not carry; `brighten(…, 150)` lifts them all to
the same strength on the dark ground, the way the champion line is lifted.

**The record is spelled per league.** ESPN gives basketball no `overall` at
all, so it is built from wins and losses, and hockey appends the points to it
("41-32-9, 91 PTS"), so everything from the comma on is cut.

**CORNELL'S IVY LINE** (his calls 2026-10-12). The six Ivies play each other
inside the ECAC and only Cornell's own games are in this app, so an Ivy title
cannot be read off a record the way the ECAC place can -- `rules.IVY_TITLES`
holds the seasons he won it, as "SPORT-season" with the season being the year
the campaign STARTED. His list, 2026-10-12: 2011-12, 2013-14, 2017-18, 2018-19, 2019-20, 2023-24 and
2025-26. A listed season reads
"IVY CHAMPIONS" in the Ivy's green; any other reads "Ivy" and its record.
On a phone the plain one DROPS (`.sdrop`), because a bare "Ivy" said nothing
once its record had gone -- but IVY CHAMPIONS stays, a title not being a
record.

**THE SHADING MIRRORS ONTO BASKETBALL ALMOST FOR FREE (his call
2026-10-14).** `combPaint` is keyed on the VIEW, not the sport, so the rival
pair, the dashed rival win, the conference title, the Michigan rules and the
rival-loss rules all crossed over the moment CBB Combined existed. ONE branch
did not: it knew only the CFP, so basketball's 58 postseason games with
Michigan or a losing rival in them fell through to the ordinary rules. The
national tournament is now read per sport -- football's CFP in gold, the NCAA
Tournament in blue -- which are the same two colours `keyStage` has used on
Key Games since 2026-10-02.

The NIT is deliberately NOT in it (4 games), matching football, where "a bowl
that is not a CFP game earns nothing extra". And the Big Ten Tournament's
quarters and semis stay plain: only the CHAMPIONSHIP carries `title`, which
mirrors football's "a conference final only".

**THE SEASON LINE DROPS ITS SEEDS ON A PHONE** (his call 2026-10-12), after
the records (2026-09-30). With the record already gone a seed is a lone
parenthetical that buys the width nothing: "NCAA Sweet Sixteen (No. 4)" says
no more than "NCAA Sweet Sixteen". `.sseed` wraps the WHOLE parenthetical with
`.srec` INSIDE it, so one rule under 700px drops both and the rounds, names
and conference finishes all stay. Two places write a seed into that line --
`rec()` for the finish and the conference-tournament block for "BTT CHAMPIONS
(No. 3)" / "ECACT CHAMPIONS (No. 2)" -- and the second escaped its head and
seed together, so that call had to become `esc(bttHead) + seed` before the
markup would survive. The seed CHIP on a card is untouched; this is the
header line only.

**BLACK FRIDAY NAMES ITS WEEK AND NOTHING ELSE** (his call 2026-10-12: "for
CFB FOX games on Black Friday, don't put FOX FRIDAY in the header but just
WEEK # (FRI)"). The Friday after Thanksgiving is its own occasion, not the FOX
Friday package -- the same reasoning that keeps Week 1's Friday game out of it.
`cfb_header` returns None on that date, so the card falls through to its week
and weekday. **The WINDOW stands**: the game still files and filters under FOX
Friday, exactly as an ABC Saturday game outside primetime keeps its window and
carries no label. THREE games change, not the one he was looking at: Central
Florida at Utah (2024) and Arizona at Arizona State (2025) were already reading
"FOX FRIDAY" in the archive, and Utah at West Virginia (27 November 2026) is
the one the season-ahead reach put in front of him. None of the three is
`bfri` -- that flag needs a Big Ten team on a FOX game -- so looking only at
Black Friday games the flag had caught would have missed all three. The date
is the test, not the flag.

**30 of those 74 are still bare, and that is his rule, not a miss.**
`cbb_header_suffix` labels January to March only, plus a December game with
Big Ten teams on BOTH sides ("December Saturday"). So a November FOX Saturday
night game -- Michigan at Villanova, 21 November 2026, 7pm -- carries a window
and no label. Worth revisiting now that November and December are weeks in the
dropdown rather than games nobody saw.

**AND EVERY VIEW FILTER HAS TO STEP AROUND AN UNPLAYED GAME TOO.**
`bigViewAllows` drops any game Michigan did not win, which silently excluded
every upcoming Michigan game from Key Games until it learned about `upcoming`
(2026-09-14). This is the same trap as the washes and the strikethrough: "did
not win" and "lost" are one test everywhere in this app.

**THE WASH IS HIS SHEET'S DECISION AND NOTHING ELSE** (2026-09-14). `bigWin`
used to fall back to rules of my own -- postseason, a conference title, a
rival, a Big Ten Tournament actually won -- and he has retired all of them in
favour of the Shade column. A season whose column is empty simply has no
washes, which is why BASKETBALL currently shows none: only the football tab is
filled in (194 games carry a value, 59 of them true). That is not a bug.
**Only a win fills, whatever the Sheet says** (his call 2026-12-30): two Red
Wings defeats were shaded, 2004 at Nashville (Game 4) and 2008 Dallas (Game 5),
while the Game 6 that won each series was not.
`CAPS_B1G_TOURN` still drives CAPITALISATION, so it is not dead code.

**NOTRE DAME IS GOLD ON THE MICHIGAN VIEW** (2026-09-14), #C99700, and navy
elsewhere. Since 2026-12-30 it has company there -- see TRUE COLOURS.

**THE GREY PLACEHOLDER BOX READS WHITE** (2026-09-14). A Michigan card he has
given no uniform or box colours paints both bubbles #4a4a52 with white text,
rather than picking maize or navy by contrast. BOTH bubbles always render --
an unplayed game shows an empty score bubble, not a missing one -- and
`min-width` on `.sc.mbox` is what keeps the empty one its full width.


**An unplayed game reads as a MICHIGAN LOSS unless every result rule guards
against it** (2026-09-12). Everywhere in the app "did not win" and "lost" are
the same test, so a game with no winner picked up the dimming, the
strikethrough, the unbolding and a score box of undefined-undefined. `upcoming`
in app.js is the guard, and dimmed / struck / flatWin / celebrated / isUpset /
michCaps all defer to it. Add a new result rule, add it there too.

**A missing score prints the WORD "null".** The score cell was
`'<span class="sc">' + t.score + "</span>"`, and JavaScript is happy to
concatenate null into markup -- so the first upcoming cards shipped reading
"null null" in both score cells. `scoreText()` guards it now, and michCard
renders an empty uncoloured box instead of "null-null". Anywhere a score is
interpolated needs the same guard; the tag sheet had it too.

**Upcoming games need no filtering out of Key Games or Rivals.** Key Games
requires a game TYPE -- an upset cannot be known before kickoff -- and Rivals
requires a rival LOSS. Both exclude an unplayed game for free.

**A game with no TV window is dropped from the upcoming set** unless Michigan
is playing: TV Windows has nothing to file it under. On a Saturday in
September that is most of the slate -- 34 of 36 unfinished games were ESPN+,
MW+ or similar.

**TV WINDOWS NOW REACHES PAST THE COMING WEEK, to the end of the REGULAR
season** (his call 2026-10-12). The coming-Sunday window is still what loads a
week WHOLE -- every Michigan game, window or not, plus the conference covers.
Past it, `season_reach` fetches to 15 December (football) or 15 March
(basketball) and a game is admitted only if it already meets the TV Windows
criteria on its own: a slot, a show, or a stand-in. Three things are
deliberately NOT extended with it:

* **The Michigan free pass**, because `michigan_rest_of_season` already loads
  his whole remaining schedule. The trap here is that the scoreboard now
  returns those same games, so subtracting them from the team-schedule list --
  which is what the old dedup did -- would have demoted every Michigan game
  past this week to "needs a TV window". `later_ids` is therefore built from
  the team schedule in full, and the dedup only decides what to APPEND.
* **The conference cover**, because a cover is picked from whatever has a
  network. Two months out that is 15 games in 70, so the pick would stand a
  game up on a half-announced slate and swap it for another the next morning.
  A real window out there speaks for itself.
* **The Key Games type**, because today's poll is a poor guess at December's.
  A game reached for its TV window does not get to announce itself as a Top 10
  matchup as well.

**The postseason is out of reach too**: the upcoming path cannot set `stage`,
so a bowl or an NCAA Tournament game fetched this far ahead would be filed as
an ordinary broadcast. Those still arrive through the coming-week window,
which is near enough to kickoff for the archive to have them right. The gate
is `season.type == 2`.

**A CANDIDATE IS NOT A GAME, and `teams` must not be written until one is
kept.** Registering a team the moment its competitor row was read used to be
free: the window was a single week and nearly everything in it was admitted.
Reaching to the end of the season walks about 6,000 basketball games to find
90, so writing on sight took `teams` from 378 to 889 and shipped a crest
apiece for teams that never appear. The rows are collected locally and merged
only once the game survives every test.

**THE EXCLUSION HE REMEMBERED WAS IN app.js, NOT THE HARVEST.** `visible()`
dropped any upcoming game past the coming Sunday from BOTH TV Windows and Key
Games (his call 2026-09-18), which is why widening the harvest alone changed
nothing on the page -- 81 football games in the file, 67 on the tab, weeks 9
to 14 missing. The clamp came off TV Windows on 2026-10-12, because Current is
the default now and holds the tab to this week by itself; the season ahead is
behind the button rather than in front of it. **Key Games keeps the clamp**:
what it shows of an unplayed game is Michigan's own schedule, and a list of
fixtures out to December is not what that tab is for.

**And CURRENT'S FALLBACK HAD TO LEARN TO LOOK BACKWARDS.** When this calendar
week holds nothing -- basketball in September -- Current falls back to "the
latest week there is". With the season now loaded ahead, that meant the
furthest FUTURE week, so the tab would have opened on March. The fallback
picks from games on or before today, and only uses the whole list when there
is nothing behind us at all.

**The cloud build lives or dies on cache/.** Finished seasons are written there
and never re-fetched (`season_over`), so with the Actions cache restored a
daily run pulls only the current season and the upcoming week. Without it every
run would re-download fifteen years from ESPN.

**output/ is gitignored but three files inside it are not.** `colors.json`,
`crests.json` and `wincrests.json` are copied into docs/ by site.py, so a runner starting with an
empty output/ would crash the build. `.gitignore` therefore ignores `output/*`
and re-includes those three -- a directory-level `output/` ignore CANNOT be
undone by a negation inside it.

**The daily job must never commit docs/tags.json.** It is the app's own shared
state, written from the page through the GitHub API, so a scheduled push could
overwrite a tag added from a phone minutes earlier. site.py already refuses to
rewrite it once it exists; the workflow simply leaves it out of `git add` and
rebases before pushing.

## ESPN data

**conf_map was asking ESPN for the wrong basketball year** (found 2026-10-07
while answering "what rule brings in Illinois-Oregon on 1/2/25?"). ESPN dates a
basketball season by the year it ENDS -- the trap that has now caught FOUR
callers: the standings, the final polls, and this. `seasons/%d` was given our
season number, so CBB 2024 fetched 2023-24 and every realignment landed a year
late. Oregon, Washington, USC and UCLA read Pac-12 through the whole of
2024-25, the season they joined the Big Ten; Maryland and Rutgers read ACC and
American through 2014-15; Nebraska read Big XII in 2011-12. Kentucky, Florida
and Vanderbilt carried conference id 37, which is not in the CBB label map at
all, so they had no conference in the filter.

Fixed with `season + 1` for basketball, and the stale CBB rows were dropped
from data/conf-map.json so they refetch. It corrected 70-odd team-seasons and
changed NO game type -- `has_big_ten` happened to be carried by the other side
every time -- but it decides the Conference filter and which names go up in
CAPITALS, so the 1/2/25 card now reads ILLINOIS and OREGON rather than only
Illinois.

Any new per-season ESPN lookup should be checked against this. Football is
dated by the year it starts; basketball, hockey polls and everything else
ESPN files under a single year are dated by the year they end.

**ESPN spells a network two ways, and every rule asks for one of them.** His
catch, 2026-10-06: "why don't you have the Indiana game for CFB Wk 6?" Nebraska
at Indiana was FOX's noon game, #7 in the country, and reached nothing at all
-- the scoreboard called it **"Fox"** where `cfb_slots`, `is_marquee`,
`NET_TINT`, `NET_PRIORITY` and the Network dropdown's groups all ask for
**"FOX"**. A game spelled the other way falls through every one of them without
a word. `networks()` now canonicalises the names the rules test, and only where
they differ by CASE, so "Peacock", "truTV" and "ESPN+" are left alone.

It was costing 30 games: two FOX Big Noon games this season (Nebraska-Indiana
and Ohio State-Kent State, both Marquee), four more football games, and
**twenty Tigers games back to 2013**, which had been dropping in and out of the
archive as ESPN's spelling varied from run to run -- the "two 2014 Tigers games
that oscillate" was this, not a flaky MLB fetch. Five Big 12 cover picks were
WITHDRAWN at the same time, correctly: with FOX recognised, better candidates
existed in those weeks.

The lesson generalises. Any new rule that tests a network by name should go
through the same canonical list rather than comparing a raw ESPN string.

**...and the audit that followed found the same bug in its other form.** ESPN
wrote event names in CAPITALS before about 2021 and in title case after, so the
archive holds both "GAVITT TIPOFF GAMES" and "Gavitt Tipoff Games", both
"BIG TEN/ACC CHALLENGE" and "Big Ten/ACC Challenge". `highlightOf`'s Details
test was `/ACC Challenge|Gavitt/` with no `i`, and missed them. Three more
tests on the same raw ESPN strings were clean only by luck and are now
case-blind too: `PLACE_TOO`, the Ice Breaker chip and `ny6Bowl` -- that last
one matters, because `stage` keeps ESPN's own casing and the archive already
holds "OUTBACK BOWL" and "REDBOX BOWL" in capitals.

What is SAFE, and why: `stage`, `champ` and `round` are strings WE generate,
and a sweep found no case variants among them, so the many `g.stage.indexOf(...)`
tests are sound. `cbb_showcase` lowercases both sides. `ev_overrides` is keyed
lower. Hockey's event names come from USCHO, which is consistent. The rule of
thumb: compare OUR strings literally, ESPN's never.

**And a numeric field has the mirror of this problem**: `conf` is the STRING
"7", not the number 7. An analysis that wrote `t.conf == 7` silently matched
nothing and under-reported the December marquee count until it was caught.


**Sponsor names are inside the championship headline, and the suffix moves
year to year.** `Subway ACC Championship Game` (2021) → `Subway ACC
Championship` (2022) → `ACC Championship` (2024); `New York Life ACC
Tournament` (2021) → `T. Rowe Price ACC Tournament` (2025); `Dr Pepper Big 12
Championship` every year. Matching on a prefix reported **zero** Power Five
championship games in 2021 and 2022 — a silent, plausible-looking wrong answer.
Substring on the conference name is the only thing that holds, and `FCS
Championship` has to be excluded explicitly. See `rules.power5_title`.

**`conferenceId` is historical, not current.** ESPN returns USC as Pac-12 (9)
in 2021 and Big Ten (5) in 2025. This is the *good* case and worth knowing:
the Big Ten rules do not retroactively credit USC, UCLA, Oregon and Washington
games from before 2024. Big Ten is **5 in football and 7 in basketball**.

**CBB 404s on a wide date range and silently caps at 1,000 events.** A whole
season returns 0 events; a single month returns exactly 1000, truncated with no
error. `harvest.py` walks CBB a week at a time and warns on the cap. CFB
accepts a four-month range fine. The Browse tab hits the same cap and says so.

**Broadcast coverage thins going back, badly.** CFB is ~90-100% from 2015 and
~50% in 2008-2010. CBB is **zero before 2011-12**, 31% in 2012, 50% in 2018,
100% by 2024. This is what bounded the project at 2021. Do not read a missing
network as a data error in the early seasons — 2021-22 CBB is 22% blank.

**Some old events carry no `competitions` block at all.** A 2001 CFB fetch
raised `KeyError: 'competitions'` on one event. Guard it.

**Before 2021, basketball headlines are in CAPITALS.** "BIG TEN MEN'S
TOURNAMENT - QUARTERFINAL", "MEN'S BASKETBALL CHAMPIONSHIP - EAST REGION -
SWEET 16", "STATE FARM CHAMPIONS CLASSIC"; from 2021 they are mixed case.
Every test that looked for "Tournament", "hampionship" or "- Final" missed the
old ones, so the pre-2021 Big Ten Tournament games on Rivals had no stage
header, no Big Ten border and the raw headline as their chip (found by him
2026-09-11). `is_championship`, `power5_title` and `is_title_game` are now
case-blind -- the conference matched as a whole word, since capitals would let
"SEC" hide inside other words -- and `event-overrides.json` is looked up
case-blind too, which is what finally matched the old Champions Classic and
the "Presented by" / "presented by" Jimmy V variants.

**Before 2021 an event name can't earn its place by size.** The chip keeps an
event name only when more than two teams played under it that season, but the
pre-2021 caches hold only Ohio State, Michigan State and Notre Dame games, so
the count almost never passes two and the city shows instead -- the 2014, 2016
and 2017 CBS Sports Classic games read United Center, Las Vegas and New
Orleans. An `event-overrides.json` entry forces the name whatever the count;
"CBS Sports Classic" is there now (which also names the 2021 edition, a single
game after the COVID cancellation).

**Most one-off event names read better as the city** (his review of every
basketball chip, 2026-09-11). `event-overrides.json` now forces the city for
PK80, Phil Knight Invitational and Legacy, the Basketball Hall of Fame London
Showcase, Milwaukee Hoops Showdown, Orlando Classic, Legends of Basketball
Showcase, Las Vegas Clash, Holiday Hoopsgiving, Hall of Fame Tip-Off and the
CBS Sports Thanksgiving Classic. Champions Classic, CBS Sports Classic and
the Coast to Coast Challenge keep their name AND name the place after a
hyphen in the SAME chip (`PLACE_TOO` in app.js), since all three move every
year. It was a SECOND blue chip until 2026-12-18, when he ruled that a card
never wants two of those side by side; the Coast to Coast Challenge joined
the list the same day, for 12/13/26 USC-Texas Tech in Fort Worth. The New
York / Los Angeles / Chicago arena rule has one exception,
`rules.CITY_NOT_VENUE`: Credit Union 1 Arena reads Chicago. A game with an
event forced to the city still shows the ARENA when that city is one of those
three metros -- the Thanksgiving Classic reads United Center.
Detroit joined those metros (his call 2026-09-11), so Little Caesars Arena
and Ford Field show by name, and Uncasville reads "Mohegan Sun"
(`rules.CITY_OVERRIDES`) -- nobody knows where that arena is by town. It read
"Connecticut" until 2026-11-09, when he asked for the building instead.

**NOTHING ELSE JOINS `PLACE_TOO`** (his call 2026-12-20). Every event in the
archive was checked season by season for a venue that moves, and only one more
genuinely wandered: the NIT Tip-Off, which reads New York (2012), Madison
Square Garden (2013) and Brooklyn (2018) -- 6 cards, nothing since, and the
first two are the same building under two labels. Two others moved exactly
once, each for a reason: Maui went to Honolulu in 2023 after the Lahaina fire,
and the Jimmy V Classic to Indianapolis in 2020. Adding either would print a
place on some 20 cards that already carry it in the event's own name so that
one card reads right, so he left all three alone. The rest are fixed to one
place -- Crossroads and Indy (Indianapolis), the Great Lakes Invitational
(Detroit), Fort Myers, the Legends Classic (Brooklyn), the Hall of Fame Tip-Off
(Mohegan Sun), Players Era (Las Vegas), the Jumpman (Charlotte). DO NOT
re-propose this list.

**ONE SPELLING FOR THE BAHAMAS** (his call 2026-12-20). The Battle 4 Atlantis
read "Nassau" in nine seasons and "Bahamas" in three (2015, 2019, 2023) -- the
same island under two labels. ESPN carries `Nassau` as the city and `Bahamas`
as the state on every one of those games; the three odd seasons came from nine
hand-written `"city": "Bahamas"` entries in game-overrides.json, now dropped so
ESPN's own value comes through. NOTHING VISIBLE CHANGED, and that was expected:
all nine are Michigan cards, every one carries a round (Quarters, Consolation),
so `mteCard` is false and the place is never lifted into the header -- header
and chip both show the event alone. The fix is for the DATA, so the place
reads one way the day something does print it.

**Rank 99 means unranked**, not 99th. `curatedRank.current` is 99 for everyone
outside the poll, and the ranks are the poll on the day of the game.

**Historical point spreads are gone.** `pickcenter` is empty on every finished
game, including recent ones; `odds` is `[]`; `againstTheSpread` is season ATS
records, not the game line. So "upset" has to mean a ranking gap. Win
probability curves *do* survive (154 points on 2024 Michigan-Ohio State) and
would support computed comeback/thriller tags — Kyle declined those, so nothing
fetches the summary endpoint today.

**Attendance is 0 before about 2010** even where the game exists.

## Rules

**Top-10 vs top-10 is not an upset.** Two of the four "upset" rules Kyle gave
are marquee-matchup rules. The tab is named Key Games for that reason.

**Peacock on its own is a firehose.** 246 games, including Alcorn State at
Minnesota 95-50 and Providence vs George Washington. It carries every Big Ten
home non-conference game. Narrowed to Big Ten vs Big Ten, Tue/Thu, one ranked
team: 39.

**Power Five finals were already in the archive.** Restricting the P5 rule to
finals only adds **9 net new games across five seasons**, because a conference
final is on CBS with ranked teams and the slot and big-game rules already catch
it. All-rounds adds 256. Kyle chose all rounds, so the addition is really the
early rounds.

## Colours and crests

**TRUE COLOURS (his calls 2026-12-30, not to be undone).** Every win wears the
winner's real colour instead of a lightened wash. He picked it from mockups: a
FADE for an ordinary win, the WHOLE CARD for a filled one, so the games he shades
still stand out. "Wash" in older notes and in class names (`rwash`, `mwash`,
`--winwash`) now means that colour. His calls inside it:

- **Team logos, not all-white ones**, except where the team's own would vanish.
  Three he then picked himself from drawn options (2026-12-31), `PICKS` in
  wincrests.py: Ohio State's white logo with an outlined O on every tab, a navy ND
  on the Michigan tab's gold, a gold Hawkeye on every tab. He passed on a
  plain Block O, Brutus and the leprechaun.
- **College's CFB and CBB, and Rivals, take the Michigan tab's card colours, corners
  (and their fade) and logos** (his calls 2026-12-31: "make sure the logos and primary
  colors match"), `hisPicks()` in app.js. It overrules "yellow belongs to Michigan"
  there; Missouri and Vanderbilt went gold with them. College's borders follow the
  Michigan rule too, so the ones he had picked for College by eye are retired. For every
  other tab `ringColor` asks `secondColor(t, true)`: a corner pick is never a border.
- **CORNELL JOINED THEM, AND A RANKED RIVAL'S LOSS FADES ITS CARD** (his calls later on
  2026-12-31). Cornell's two tabs: the Michigan tab's colours, corners, logos, borders and
  header bands, no box round a hockey score, and Cornell's own rank in WHITE (carnelian
  lifted to read on a coloured card came out pink). His Border value `Red` there is a
  carnelian band, not a border. On Rivals a ranked
  rival's loss is `.rfade`; an unranked one keeps the single stripe, and so does a rival
  beating a ranked rival (Ohio State over No. 7 Michigan State, 2021, "left plain").
  He was offered header bands on College's CFB and CBB and a white header for `Red`, and
  passed on both. He also caught Ohio State's logo "still wrong" on College: `loserCrest`
  drew every loser all white and never looked at his picks. Only a pick for EVERY tab is
  used there unasked, and it has to read on any colour; check a new one on maize, red and
  navy. Next he caught MIAMI, a bare white outline: 36 winners on College and Rivals have
  no win card on the Michigan tab, so "match the Michigan tab" had nothing to match and
  nobody had looked at them. The 40% measure sees pixels, not an outline, so a dark logo
  with a white edge fails it. Miami, Virginia, Boise State, Oral Roberts and Indiana State
  are now `PICKS`, mine to his pattern; Ole Miss in red is his own, and he kept
  Vanderbilt's gold V on its gold card. Michigan State's helmet is WHITE on a dark card
  on every tab (`CREST_OVERRIDES` in rules.py), its green one having sunk into it. A loser also wears its own
  logo wherever that reads (Oregon's yellow O); Notre Dame's navy never does, so it
  stays white there, except on RIVALS ("ND logo should be blue") and then
  College, to match. ESPN's navy has a gold
  edge at best, too dark on blue and purple cards, so the app draws a white one.
  A Michigan-tab trophy header is bold (`.trophy`).
- **The Michigan tab's corner is .74 to .84, its ordinary fade 8% to 64%** (his picks
  "C" and "B" from mockups, 2026-12-31, to show more second colour and more black). A
  corner starting at .66 or sooner shows more still, but one card in four then shrinks
  for its text, and he had already objected to corners of different sizes.
- **RIVALS FOLLOWS THE MICHIGAN TAB'S NEW LOOK** (2027-01-01, "make any updates given what
  we just changed on Michigan"): header bands name the event and the coloured borders are
  gone (`rivalsBand`). A darker shade of maize is olive, so a Michigan win in an early Big
  Ten Tournament round has a navy band.
- **ON RIVALS A RANKED RIVAL'S LOSS FILLS THE CARD AND ANY OTHER FADES IT** (his idea
  2027-01-01), in place of fade and stripe. The losses that always filled (`rivalsFill`) still
  do, ranked or not, and now carry a border in the winner's second colour to stay apart
  (his pick). Ohio State over No. 7 Michigan State (2021) is still the one stripe.
- **ON COLLEGE A RANKED RIVAL'S LOSS FILLS IF IT WAS AN UPSET AND FADES IF EXPECTED** (his
  call later that day, `half` in `combPaint`): "just do the half one (with black) when my
  rival was expected to lose", which is the winner being ranked higher. 139 fill and 40 fade;
  44 of them had been a stripe. A CFP or NCAA Tournament loss fills either way.
  Rivals still fills every ranked loss, on purpose ("different is ok"): do not match them up.
- **ONE LOGO A TEAM, WIN OR LOSE, WAS TRIED AND TURNED DOWN** (2027-01-01: "all worse"). Most
  schools wear their dark-page logo in a loss and the version for their own colour in a win.
  Using the winning one everywhere turned Nebraska, Maryland and the rest white on dark cards.
  Checked that day: in the same situation a school has the same logo on every college tab.
- **BLUE ON GREEN IS WHITE, AND NOTHING ELSE IS** (his call 2027-01-01, shown all 29 headers that
  are hard to read): CBS and NBC blue on Oregon's green, header, network and time
  (`blueOnGreen`). On Purdue's tan, Illinois's orange and the reds it stays exact.
- **GOLD IS THE CFP'S ALONE** (his call 2027-01-01). Any other bowl, the New Year's Six
  included, has a band in the darker shade of the card on the Michigan tab and Rivals. The
  one exception he kept: a New Year's Six game Michigan LOST still has its header in gold
  type. A New Year's Six season still reads maize in the season line.
- **THE NIT AND, ON RIVALS, ANOTHER LEAGUE'S TITLE GAME HAVE THE DARKER BAND** (his call
  2027-01-01; both were plain): Notre Dame's 2020 ACC final, Ohio State's 2016 and 2024 NIT
  losses. So does the Michigan tab's one NIT win (Toledo, 2023); its NIT loss is plain.
- **ONE LOGO A RIVAL** (his catch the same day: "sometimes MSU is white, sometimes green").
  The green helmet came from the light-page version every loser wears on maize. `k` in
  wincrests.py fixes Ohio State and Michigan State to one version on every college tab. A dark edge on the
  white helmet on maize "looks weird", and round Ohio State's O "odd", so neither has one: the
  helmet is plain white there and the O has its black name. Other
  schools still change with the card: most of their logos would vanish on one colour or another.
- **NOTRE DAME IS NAVY, WITH A WHITE EDGE ON A DARK CARD ONLY** (his calls 2027-01-01),
  Michigan's losses included, where it was gold. Plain navy is 1.05:1 on a dark card, all but
  invisible. On a coloured card it has no edge: once every Rivals card had a colour he asked
  whether it was still needed. It runs from 1.5:1 (Navy, Northwestern) to 3.4:1, and reads.
- **TRAP: a border and a margin do not round alike.** At a fractional pixel ratio (his
  Pixel's 2.625, 1.25, 1.5) a 1px border is drawn as whole screen pixels and a -1px margin is
  not, so a header band over the border stuck out past its card. A banded card without a
  border has `border-width:0` and a pixel more padding. Whole ratios never show it: check at
  2.625.
- **A TIE NOBODY WON HAS NO BORDER** on the college tabs (his pick 2027-01-01): an early-season
  tournament used to frame it in grey. Two cards, Michigan State 2018 and a 2014 Cornell tie.
- **A filled card runs into the team's SECOND colour** (his idea and call
  2026-12-31), TILTED so it arrives from the bottom right corner. He took the tilt
  over a straight fade once he saw both beside ordinary wins. Black second colours
  (Iowa, Purdue) fade to black; he was offered solid and white and said black is
  ok. Straight failed on the text: it left 194 of 1,041 filled cards with a line
  that read badly, long headers over white worst of all.
- **A game not played yet colours the opponent's LINE alone** on a one-team card
  (his call 2026-12-31), like the stripe Michigan's upcoming games wear on
  College. A whole card of colour looked like a win. Cornell hockey's stay plain:
  only a win wears its band.
- **He does not like the same thing written two ways** (2026-12-31), a kickoff
  time white on one Michigan win and navy on the next. So `fitFades` moves the
  FADE out of the way of the text, card by card, and recolours text only where
  that is not enough (10 of 1,041 cards on a desktop, none on a phone).
- **Michigan's wins are MAIZE** on College and Rivals, filled cards included
  (he saw navy cards with maize type and said "let's just go maize"). Solid,
  never faded: navy type needs maize behind all of it.
- **Black-and-gold schools are DARK GOLD on the Michigan view only**
  (`MICH_VIEW`), GREY everywhere else. Providence is grey on both. **Iowa is
  black on every tab** (his call 2026-12-31, "Iowa's yellow looks bad"): a bright
  gold darkened until white reads turns OLIVE. Its gold is the corner of a filled
  card. He passed on true gold with black type and on a browner gold.
- **Central Arkansas is purple**; ESPN only has its greys.
- **Borders are 2px** (his calls 2026-12-30: 3px from four mocked, then 2px here
  and on Soccer History), **except on a LOSS**, which keeps the original 1px:
  every dashed frame, and a solid one on a defeat.
- **A team's border is its SECOND colour** (his call 2026-12-30, after first
  passing on it): in its own colour a frame was lost against its own card.
  `ringColor` in app.js. His worry was a team colour passing for a SPECIAL
  border, so each tab has a list of its special colours (`SPECIAL`) and a second
  colour within 28 of one is refused: Minnesota, LSU and Iowa State's gold beside
  Michigan's maize, Villanova's blue beside the Big Ten's. Those wear their own
  colour, lifted. Detroit's list is empty, so gold is used there. A black or navy
  second colour cannot be seen on a black page and becomes WHITE; lifting the
  team's own instead made Chicago, Carolina and Georgia pink. Over half of them
  come out white, mostly because white IS the second colour.
- **HE THEN PICKED THE BORDER FOR EVERY OPPONENT SHOWING ONE** (2026-12-31, 148 of
  them, 59 changed from the rule's choice), on a review page. They are `BORDERS` in
  colors.py, shipped as "ring" in colors.json, and they beat the rule above, which is
  now only for a team that had no border that day. (Only Detroit's are left since that
  night; the college tabs all follow the Michigan rule.) Many are black or navy, which the
  rule would have refused: he was shown each on the dark page and warned. Not to be
  undone. A team bordered differently by tab has a "view:id" key (Arizona State is
  gold on Cornell alone). The corner of a shaded card did not follow the picks.
- **THEN TWO GROUPS OF THOSE PICKS WENT** (his calls later on 2026-12-31, before a full
  repick on the Opponent Colors page). WHITE borders on a team whose second colour is
  white, on every tab: `shadeOf` lightens the team's own colour in OKLCH until it is
  2.2:1 on the card (mixing in white had turned reds pink), and further where it would
  pass for a special border (Duke, Kentucky and Penn State on College). It took black off Maryland
  and Rutgers too. And the 15 GOLD ones he had overridden came back, Michigan tab only,
  since elsewhere gold beside maize would pass for a Michigan win. White stays where
  the second colour is not white (North Carolina, Providence, St. Cloud State). His
  black and navy picks were left alone, though a special win over Notre Dame, Purdue,
  Illinois and four more therefore looks as if it has no border.
- **THE FULL REPICK OF THE MICHIGAN TAB** (2026-12-31, team by team on the Opponent
  Colors page; 85 of the 178 are suggestions he left as shown). It replaces both
  bullets above ON THAT TAB ONLY. Borders: always a shade of the card, a quarter of the
  way to white, lifted to 3:1 on the page ("let's just always default to a border that's
  derivative of the primary color"). He had gold ones back for a few hours, then: "I don't
  want any yellow borders". Gold cards with black get a gold-ish border too, over the grey
  he had picked for nine of them (Army, Colorado, VCU and six more); Iowa, whose card is
  black, is the exception. Logos lean to the version filled with the team's colour and
  outlined in white. Asked about the odd ones out, he KEPT: Michigan State's white border,
  Ohio State's silver, the greenish gold of Appalachian State and Michigan Tech, Elon's
  black corner, Gonzaga's navy one and five faint logos (Virginia Tech, Hawai'i, Union,
  Maryland Eastern Shore, Slippery Rock). Do not raise them again. Detroit has
  NOT been repicked; the other tabs follow these picks.
- **NO TEXT WRAPS TO AN EXTRA ROW** (his call 2026-12-31, after Google Sans came in
  wider than the old font). Short forms are tried first, then letter spacing, then
  type size, on the one line that needs it: `fitNames`, `fitFooters`, `fitLines`
  (headers and College's chips) and `fitCount` (the season line beside the title,
  which was where a 412px phone showed it: 38 lines, against 10 in the old font). All
  16 views were measured at 360, 375, 393, 412, 950 and 1250px. Left on two lines: the
  three-way Big Ten titles of 2011 and 2019 (he will fix those himself later). At 380px and under the button reads
  "Clear" and the title is smaller. **Trap:** a height test for a wrap must leave out
  PADDING (`twoLines`). The header bands have some, so from 23d8439 on every banded win
  was taken for two lines and shortened: "NCAA Final Four" for "NCAA Tournament Final
  Four". To measure a phone, use an iframe of that width with the scrollbar hidden:
  headless Chrome will not go under 500px, and its scrollbar takes 15.
- **EVERY CARD ON THE MICHIGAN TAB IS THE SAME HEIGHT** (his catch 2026-12-31): 102.8px.
  A hockey card with no record box was 7px shorter, so the third row now holds the box's
  26px (`.row.mich.mv .tags.mdets`). Only under `.mv`: Cornell and Detroit use the same
  card with no box and were already even, and would all have grown 7px. Cards with a band
  on top only look smaller; they measure the same.
- **THE MICHIGAN TAB'S CORNERS ARE ONE SIZE** (his call 2026-12-31): `FADE.michigan`
  starts them at 80%. He asked why UCLA's was a sliver and Michigan State's huge.
- **SPECIAL WINS MOVED FROM THE BORDER TO THE HEADER on the Michigan tab** (his
  call 2026-12-31), so schools can wear yellow borders there. He chose the band over
  a side stripe, a second ring outside the border and a coloured corner. "Anything
  with a unique (non-opponent) border color", grey wins included; losses keep their
  dashed grey. **Michigan tab ONLY**: College keeps "its own shading rules", and the
  same games are shaded, bordered and dashed there as before 2026-12-30 (checked card
  by card). Headers on the whole tab moved up 3px (4 "looks a little too high") so
  banded and plain cards line up. `bandColours` in app.js, `.hb` and `.mv` in site.py;
  Cornell's tabs joined later that day, and the `SPECIAL` list went with its last user.
- **EVERY TOURNAMENT WIN HAS A BAND, BUT A BORDER ONLY WHERE HIS SHEET ASKS**
  (his calls 2026-12-31). An NCAA win is always blue and an early-season one always its
  own band. Three builds came first the same day: a grey band AND a border on the
  unmarked ones; a thin line in place of the band ("I actually hate the tournament
  line", do not bring it back); and the band alone, the border kept for the ones he had
  marked. That last read to him as borders LOST ("these can all have opponent borders
  now"), so every one had a border for a few hours, until he asked why the 2026 First
  Round win over Howard did: "there should be no border unless I specify on the sheet".
  That is the rule now, on Cornell's tabs too, finals included. The early-season
  band was grey ("jarring") until he picked a DARKER SHADE of the card's own colour,
  42% toward black, over charcoal, slate, teal and plum.
- **A win that is special twice splits its band 50/50** (his call, for the Alabama
  Rose Bowl): event colour first, fading to maize. Eight of them. The type switches
  colour mid-header with `background-clip:text`, because no one colour reads on both
  NCAA blue and maize; `fitSplits` puts the switch between letters. 3.6:1 is the lowest,
  on one letter beside it.
- **MARQUEE HEADERS KEEP THEIR EXACT COLOUR** (his call 2026-12-31, "put the original
  colors back for the Marquee games"). `fitText` had lifted CBS and NBC blue to
  near-white on bright cards; an `mqCol` colour is now marked `--mq:1` and `inlineOn`
  skips it. Some barely read (NBC blue on Oregon green 1.2:1): he was told, and wants
  them exact unless the card is NEARLY THE SAME COLOUR. Only CBS on UCLA is (34 apart,
  under 38; Penn State is next at 41): white there, Michigan tab only. `fitFades`
  then waited for text that could never read, leaving 17 cards a sliver of second
  colour (he spotted UCLA) and white dates; it now asks only for "no worse". Maize
  fills still turn it navy, and a header band still sets its own type colour.
- **NO TINTED HEADERS OR NETWORKS** (his call 2026-12-31, "I don't like how you sometimes
  change the color of things like ABC"). Until then only Marquee colours were exact and
  `fitText` lifted the rest, so ABC red came out pink even on a Rivals fade, where it
  stands on the dark half. Now networks are exact everywhere and a tournament header
  (ECAC, Big Ten, NCAA, CFP, Ivy) is white on EVERY coloured card: 32 of Cornell's 34 ECAC
  ones were under 2:1 in the true red. On a dark card they keep their colour. Michigan's
  maize rank beside a hockey card is exact too. Detroit still tints, his choice for now.
- **THE MICHIGAN TAB'S HEADER COLOURS** (his rule 2027-01-01): a plain win is ONE light
  gray, `#ced2d3`, footer too, whatever the card's colour (`QUIET` in app.js; College,
  Cornell and Rivals wear it too); a plain
  loss the page's gray; a Marquee game its network's exact colour and a tournament game
  its event's (white on a coloured card, or in its band). He was offered white for plain
  wins and gray for every loss, and passed on both.
- **A BIG TEN TOURNAMENT WIN BEFORE THE FINAL WEARS THE MTE BAND**, a darker shade of
  the card, and Cornell's ECAC Tournament wins the same (his pick 2027-01-01, over white
  type, blue type and a Big Ten blue band). Only a FINAL wears the event's own colour,
  so a blue band means a trophy. `confTourney` in app.js; a loss keeps its coloured type.
- **COLLEGE BORDERS ARE THE SECOND COLOUR AGAIN** (his call 2027-01-01: "the softer shade
  primary are not really popping"; most measured under 2:1 on their own card). This
  overrides "always a shade of the card" and "I don't want any yellow borders" above: he
  picked gold himself for twelve schools. He picked all 60 opponents with a border on the
  Border Colors page; the README's rule explains 56 and covers everyone else, and the other
  four are in `BORDERS`. A dark second colour on a gold, orange, tan or gray card keeps
  the shade: he chose that for all nine (Purdue, Illinois, Notre Dame, Army...). Cards he
  did not mark lost their slim line the same day.
- **RANKS AND SEEDS ARE WHITE, AN UPSET'S BEATEN TEAM YELLOW** (his pick of three,
  2027-01-01), never refitted to the card (`FIXED` in app.js). Lifted to be readable, 460
  blue numbers and 199 yellow ones had gone near-white and looked alike. Maize cards
  keep navy numbers: he was offered a yellow box for their upsets and said no.
- **ESPN's second colour is often missing or wrong** (black for green-and-white
  Dartmouth): `SECOND` in colors.py corrects it, shipped as "alt" in colors.json.
- He passed on brightening NCAA blue where the card is dark blue.

What it cost to get right:

- **The old crests looked terrible on their own colours** (Ohio State's most of
  all), and a glow made it worse. ESPN's team API carries versions drawn for the
  job: `primary_logo_on_primary_color` and `primary_logo_white`. The originals
  are 4096px, so they come through ESPN's `combiner` at 96px.
- **Type has to be set on the coloured element, not just in a variable.**
  `--ink` was refitted to navy on maize and the name stayed white, because an
  inherited `color` is already computed on `body`. Hence the
  `.tl.won,.row.rwash,.row.mwash,.row.wfade{color:var(--ink)}` rule.
- **`wincrests.py` repeats `trueFill`'s sum** (`fill`). Change one, change both,
  then run it with `--all`.
- Checked by reading the contrast of every piece of text on a coloured card, all
  16 views over all years: nothing under 4.4:1. Run that again after a change.
  A filled card's text has to be measured against the FADE under it, at both ends
  of each piece, and at several widths (343, 384 and 570px): the corner reaches
  further into a narrow card. After 2026-12-31 the lowest is 4.2:1, on eight
  desktop cards. `FADE` in app.js and the gradient in site.py must agree.

**The colours do not come from the shared `Colors` sheet tab**, which
sports-daily and standings read (his instruction when this project started).

**Nine schools return `#000000` as their primary** (Appalachian State, Army,
Bryant, Cincinnati, Davidson, Milwaukee, Providence, UCF, Vanderbilt) and would
all wash to the same grey. `colors.py` falls back to the ESPN alternate when a
primary is *both* dark and desaturated — which also correctly catches Iowa's
`#231f20` and yields the gold sports-daily already uses. Navy is dark but has
real hue, so it survives the test.

**Two ESPN colours are simply wrong**: Syracuse `#000e54` (navy; the school is
orange `#f76900`) and Texas `#af5c37` (a muddy tan, not burnt orange
`#bf5700`). Keep this list short — a rule needing many exceptions is the wrong
rule.

**The naive `/500/` → `/500-dark/` swap is wrong** for 25 of the 150 teams,
whose dark crest is a flat white silhouette. `logos.py` measures the actual
pixels of both variants. Ported from sports-daily; its two imports (`espn`,
`sports_daily`) are made optional here because this project takes its team list
from the harvest, not a config.

**Game types differ by sport and are not interchangeable.** CFB uses Top 10
Upsets / Ranked Upsets / Ranked Games; CBB uses Top 5 Upsets / Top 10 Games /
Ranked Big Ten. The two sets share no values, and neither do their TV windows.
So the app's dropdowns are rebuilt from the games the sport toggle leaves in
scope, and switching sport **clears** the game-type and TV-window filters —
without that, a CFB value left set while viewing CBB filters everything away
and the page looks broken rather than empty-by-choice.

**A LEVEL PAIR IS NOT AN UPSET** (his call 2026-09-15), football only. Three
bands in `rules.LEVEL_BANDS`: both teams 20-25 (any gap), both 11-19 within
four spots, both 6-10 within two. A game inside a band is a Ranked Game
whichever team won. The top five are deliberately left out -- an upset up there
is an upset -- and "anyone beats #1" is tested before any of this, so it still
reads Top 10 Upsets. Eight games moved: 35 CFB Ranked Upsets became 27.

**Every game in the archive must be REACHABLE from a view.** A game qualifies
by a TV window, a game type, a Black Friday flag or a manual override -- and
being a conference-tournament game is NOT one of them. It used to be, and it
held 265 early-round basketball games that Key Games showed but nobody wanted
and TV Windows could not reach at all. Check `not type and not slots and not
bfri` after any rule change: it should be zero.

**ESPN publishes NO RANKINGS for conference tournament games** in the early
seasons -- 0 of 600 in 2021-22, 0 of 302 in 2022-23, and only ~13% from
2023-24. Auburn reads unranked in the 2022 SEC tournament six weeks after being
#1. Any rule that judges a tournament game on rank is therefore unreliable,
which is part of why non-final tournament games are excluded outright.

**Non-final conference tournament and playoff games are OUT of the archive
entirely**, both tabs. Only Power SIX finals survive (basketball adds the Big
East; the AAC is deliberately excluded). That also drops mid-major conference
finals that held a real TV window -- the MVC final on CBS, the WCC final on
Super Tuesday, the Atlantic 10 final.

**"Championship" in an event name does NOT mean a conference tournament.**
The Baha Mar Championship is a November showcase, and excluding it cost a real
Purdue-Texas Tech game. Basketball conference tournaments are a MARCH thing, so
the exclusion is gated on the month -- and note `d.month >= 3` is WRONG, since
November is 11: it must be `in (3, 4)`.

**The Jan-Mar limit is on the TV WINDOWS only.** Key Games spans every month,
which is how the November showcases (Champions Classic, Players Era, Fort Myers
Tip-Off) stay in.

**The Big Ten Tournament is excluded from "Ranked Big Ten" before its Final.**
A ranked-v-ranked quarterfinal otherwise lands in a category meant for
regular-season meetings. Those games are NOT removed from the archive -- they
keep their conference-tournament billing and their blue chip, and stay
reachable under "All Game Types". 83 -> 75.

**The upset categories must be tested before the ranked-v-ranked ones.**
"Anyone beats #1" and "top-10 v top-10 with the worse rank winning" both match
a #2-over-#1 result; Kyle wants it read as an upset.

## The app

**The date comes before the time on a team card** (his calls 2026-10-07). The
header reads `lead | DATE | tail`: what the game IS, when it was, then how to
watch it. A week number, a bowl, a tournament or an MTE event is a LEAD and
keeps its place in front; a weekday is not, so in basketball and hockey the
date simply leads.

    CFB   WEEK 6 | 10/10/2026 | FOX BIG NOON
    CFB   OUTBACK BOWL | MON 1/1/2018 | ESPN 1:00PM
    CBB   11/14/2025 | FRIDAY | ESPN2 9:00PM
    CBB   1/4/2025 | FOX PRIMETIME 8:00PM
    HKY   11/7/2025 | FRIDAY 7:00PM
    HKY   OCTOBER 2019 | FRI 7:30PM | SAT 7:30PM
    MTE   PUERTO RICO TIP-OFF | FINAL  ->  footer: DATE then NET TIME

A HOCKEY MTE names its place in that footer too, and since 2026-10-12 the date
leads it: `12/29/2009 | Estero`, not `Estero | 12/29/2009`. It was the last
footer reading place-first, and his instruction was "make Cornell hockey match
Michigan hockey" -- Michigan's own hockey MTE, the Ice Breaker, is excluded
from the place line by name and so already led with the date.

**The Ice Breaker is excluded there because its place belongs in the HEADER**
-- it is in `MTE_PLACE`, the events whose location reads beside the event
name. It was not getting there: `HOCKEY_EVENTS` lists it with Duluth, but
that only applied where USCHO had no record of the game, USCHO had one, its
note carried no city, and so "ICE BREAKER | DULUTH | SEMIFINALS" lost its
middle and Duluth appeared nowhere on the card. Since 2026-10-12 the CITY
falls back to `HOCKEY_EVENTS` when the note names none; the event and the
round stay USCHO's. One Cornell hockey difference is still deliberate: its
cards show a network without a time (his call 2026-09-17).
    post  2023 CFP SEMIFINALS | ROSE BOWL  ->  footer: MON DATE then ESPN 5:00PM

The postseason card already read that way and is untouched; the window label
counts as the time ("Big Noon essentially is the time"), which is why it moves
behind the date. rowHtml now hands michCard the label in TWO pieces, `lead`
and `tail`, rather than one string -- splitting "WEEK 6 | FOX BIG NOON" back
apart downstream would have meant parsing HTML.

**WHERE ONE OF THEM HAS TO DROP, IT IS THE DATE** (his call, keeping the
2026-09-13 behaviour). The bottom row must not be blank, so a card with
nothing else to say down there takes the date -- and then reads time, then
date. He has accepted that. It is most hockey cards: 84% of Michigan's
non-postseason ones have a bare footer and 52% of Cornell's, against 16% and
48% carrying a venue, an event, Ivy League, a series tag or an Attended note.

**`tSeries` is dead code.** It tests `_series && stage`, and `_series` is only
ever set on the NON-stage weekend path -- a best-of-three tournament series
became one card per game on 2026-09-22. So the combined-tournament-series
branches never run. Left in place for now; removing them touches six sites for
no visible gain.

**Who leads a shared kickoff** (his calls 2026-10-07; `tieOrder`). Two games at
the same minute were ordered by network alone -- FOX, CBS, NBC, ABC, the rest.

* FOOTBALL is a hierarchy: "Marquee Spot > FOX/CBS/NBC > ABC/ESPN". Marquee
  was never consulted, so a plain FOX game led a marquee CBS or NBC one in
  twenty slots. It leads now.
* BASKETBALL takes his own order: PEACOCK over ESPN on a Tuesday, December
  Tuesdays included -- the one piece of ordering that reaches before January,
  everything else about Nov/Dec being left alone -- and FOX over ESPN on a
  Saturday night (which the old list already did).
* The SANDWICH: two games on the same network either side of a shared tip sit
  TOGETHER rather than being split by the other channel. Each slot is ordered
  by the baseline, then: if the slot BEFORE ends on a network this slot also
  has, that network leads here; failing that, if the slot AFTER begins on one,
  that network closes here. The slot before wins where both could speak,
  because it is already settled.

The slot AHEAD only counts when it is a SINGLE game. That asymmetry is the
rule's whole content, and it took two goes. The slot behind is already
settled, so it can simply be followed; a clash ahead is not, and chasing its
baseline order turns a RUN inside out. 1/27/26 -- Peacock and ESPN at 7, and
again at 9 -- came out ESPN, Peacock, Peacock, ESPN, which pairs the right
network but leads with the wrong one. His ruling: the preferred network leads
the run and the pairing happens in the middle.

    Tue   Peacock 7 | ESPN 7 | ESPN 9 | Peacock 9
    Sat   ESPN 6 | ESPN 8 | FOX 8

So a run takes its baseline at the front and each later slot follows what came
before. Every clash shape in five seasons, 25 in all: 8 Saturdays with a lone
ESPN game before an 8pm FOX/ESPN clash (the second line above); 4 Tuesdays
with a lone ESPN after (1/16/24, Peacock 7, ESPN 7, ESPN 9); 3 Tuesdays that
are two clash slots back to back (the first line); and ten one-off shapes with
one neighbour or none. Only those 3 Tuesdays are a true run -- the one Saturday
pair of consecutive clashes holds four DIFFERENT networks, so nothing can pair.

**The sandwich is deliberately NOT applied to football.** It would still fire
39 times with Marquee pinned first, but the results are wrong: thirty-odd of
them demote a window-labelled game ("SEC on CBS", "CBS B1G Time") below an
unlabelled ABC or ESPN one, purely because that network had a neighbouring
game. Football's clashes are one-off collisions between networks, not runs on
one channel, which is what the rule is for.

**A week or month can be a NAME now, so `+v` is no longer safe.**
"Postseason" sits at the end of both dropdowns (his call 2026-10-02); the
change handler coerced every week and month value with `+v`, which would have
turned "postseason" into NaN and emptied the page with no error. Only a run of
digits is coerced.

**Basketball has weeks on TV Windows now** (his call 2026-10-06), and they
replace the month list there -- November, December, Week 1 to 9 or 10, then
Postseason. Football takes its week from ESPN; basketball's means nothing to a
viewer, so `cbbWeekNo` counts Monday-to-Sunday from the week holding JANUARY'S
FIRST SATURDAY. That line is not arbitrary: it is where conference play is
fully under way, and the same line `is_marquee` already draws. The measurements
that settled it, over 2021-22 to 2025-26:

* a January start gives 9.8 weeks a season, 10.2 games and 2.7 marquee games a
  week, with 4 of 49 weeks holding no marquee game. Football is 15.4 weeks,
  6.8 and 1.5, with 26% of weeks empty of marquee.
* a November start gives 17.8 weeks at 7.2 games -- and **half of them hold no
  marquee game at all**, because of the gate below. Seven straight November
  and December weeks read zero.
* week 1's Monday falls in DECEMBER in four seasons of six (the 27th to the
  30th), because 1 January lands at a weekend. It costs nothing: no TV Windows
  game has ever been played on those days. The holiday break covers them, and
  it is why Christmas week is empty in three seasons of five.
* conference tournaments begin the week AFTER the last numbered week, every
  season. No week holds both.

**A GAME TYPE IS NOT A WAY ONTO TV WINDOWS** (his call 2026-10-07, in two
steps on the same day). First the route was held to games ranked before
tip-off in both sports, dropping 53 basketball upsets; then he retired it
outright: "I do not want those games (including Ranked B1G vs. other ranked)
included on TV Windows if they miss all of the other rules." A MATCH-UP is not
a broadcast. Illinois-Oregon on 1/2/25 was #22 at #9, and it was on FS1 at
10pm, a channel with no basketball window at all -- that game is what prompted
it.

The tab is now exactly the eight broadcast reasons: a window, a conference
final, Black Friday, a show from his Locations tab, Week 0 or a non-Saturday
opener, a neutral-site kickoff, a stand-in, a conference cover. 98 basketball
games and 4 football ones left, and every one keeps its place on Key Games,
which files a game by what it WAS rather than where it was. Basketball goes
701 -> 550 over 2021-22 to 2025-26, 8.8 games a numbered week; football 622 ->
618. Marquee does not move at all, at 2.7 a week.

One consequence worth knowing: 2021-22 now runs Week 2 to 10, because the only
games in its Week 1 were type-only. The numbering is anchored to January's
first weekend, so an empty week is simply not offered rather than renumbered.

**November and December turn Marquee OFF when picked.** `is_marquee` returns
false outright for any month but January to March -- his call, and he kept it
when asked (2026-10-06: "I actually like marquee Jan-onward, once conference
play is fully underway"). So a December game can hold a window and never be
Marquee, and since TV Windows OPENS on Marquee those two buckets would open
empty. Picking either clears the toggle. Worth knowing what the gate costs: 31
December games across the archive era, 6.2 a season, would be Marquee without
it -- Michigan State-Duke on FOX, Ohio State-North Carolina on CBS, Indiana-
Kansas on CBS. He has seen that list and still wants the line at January.

**Counting TV Windows games in a script? Do not filter out `focus` records.**
A team-view copy is usually `rivals_only` and so excluded anyway, but not
always: Michigan's two Players Era Festival games in 2025-26 exist ONLY as
focus records with `rivals_only` false, and the app shows them. An analysis
that drops every focus record undercounts by about 13% (it read 137 games for
2025-26 where the app shows 155), which is exactly the mistake the first pass
at the week numbers above made.

**A conference final leaves its week number behind** (his call 2026-10-02:
"remove all Conf Champ games from Week 14 and put them under Conf Champ, even
if other Week 14 games still do exist"). So it is a value of its own, not a
renamed week, and a numbered week means the regular season: 2016 is the case
that tests it, where Bedlam was played on championship Saturday and week 14
has to hold that one game and not the four titles. It began as two entries,
"Conf Champ" and "Bowls", and he merged them the same day -- football's list
now ends in one POSTSEASON entry, as basketball's month list does. Key Games'
opening default follows: it opens on Postseason once the conference finals are
the newest games of its season, which is the whole year between championship
Saturday and the next September.

**Those two lists come from `visible()`, with Current and Marquee lifted.**
They used to be read off GAMES, which offered weeks a view had nothing in and
could not tell whether "Bowls" existed for this view at all. Reading the
visible set instead needs two cuts turned off first: TV Windows opens on
CURRENT, which IS one week, so the list would have held a single entry, and it
opens on Marquee besides. `seasonBase` in `filterChips` does that.

**Two rinks is two cards, UNLESS the weekend is split between them.** The
rink test in `hockeyGroups` was written on 2026-10-02 for one game -- the
2026-27 Wisconsin weekend, whose Saturday leg is outdoors at Lambeau Field --
and it quietly split every home-and-away weekend as well, because those are at
two rinks by definition. Seven weekends: six against Western Michigan, back to
2018, Cornell's 2015 Niagara one, and the Bowling Green opener that he caught
it on (2026-10-04). The card has always known how to draw these -- "vs.
Bowling Green", with "Home & Away" or "Away & Home" underneath depending which
leg came first -- so the fix is in the grouping alone: a pair whose sides
DIFFER groups anyway. Lambeau still splits, because both of those are away
games. Note the footer is derived from the order of the two games and owes
nothing to `g.series`; a weekend home-and-away is deliberately not a series
tag (see the `FAMILY` list), so do not be tempted to add one in harvest.

**Key Games reads `keyRing` in every sport, and the postseason names its own
colour** (his call 2026-10-02). Before this only football called `keyRing`, so
a basketball card took the winner's colour where the Big Ten, CFP and NCAA
colours now belong -- `#0088ce`, `#c28c19`, `#0053b8`, the same three the
Rivals borders and the season line use. `keyStage` gates on Michigan's own
game or a rival's loss, because the colours mark HIS result, not the round:
Key Games already bars a Michigan loss and a rival win, so either side of that
test is the result he wants painted. A conference FINAL only -- the quarters
and semis are not a title -- and a bowl that is not a CFP game earns nothing.

**GitHub's REST API is CORS-open**, including `PUT` with an `Authorization`
header from any origin (`Access-Control-Allow-Origin: *`, `access-control-
allow-methods` lists PUT). Verified 2026-09-09. This is what makes tagging from
a static Pages site possible at all.

**ESPN's API is CORS-open too**, which is what lets Browse query it live rather
than shipping ~35,000 games.

**A save must re-read `tags.json` before writing it.** Otherwise a phone with
stale state clobbers what the laptop saved. `save()` GETs the file, merges
PENDING over the remote copy, and PUTs with the returned `sha`.

**`tags.json` must never be served from cache.** It is the shared state; the
service worker skips it and the fetch is `no-store`. GitHub Pages sends
`index.html` with `max-age=600`, so the service worker cache name carries the
build timestamp and navigations are `no-store` — the same fix standings needed.

**An explicit `<link rel="icon">` is required.** The manifest covers only the
*installed* icon; without the link the browser asks for `/favicon.ico`, 404s,
and the tab shows a blank globe. The `maskable` entries are what make the
installed icon crop to the launcher's own shape. Three rules since 2026-12-29:
`any` and `maskable` are separate entries, never `"any maskable"` on one; the
tab icon is its own file (`favicon-32.png`), because sharing one with the
manifest stopped Android shaping the Sports Daily icon; and the files shown
uncropped have rounded corners (his call: circles or rounded corners, never
pointy squares) while `maskable-*` and `icon-180` stay full squares for the phone
to crop.

**The daily build does not commit the icons.** Its `git add` list names the docs
files it owns and the PNGs are not among them, so a new icon has to be committed
in `docs/` by hand along with `art/`.

**Google Sans's digits run wider than Source Sans 3's did, and its default 1 is
much narrower than its 0** (hence `tabular-nums` on `body`), so the sizes in
`site.CSS` were cut by about 8% for numbers and 5% for names on 2026-12-29. The
fixed columns (20px for a ranking, the score boxes in `ch`) were measured to
still fit at 375, 412 and 1280px. Measure them again before raising a size.

**A TEAM NAME STAYS ON ONE LINE AND IS NEVER CUT** (his call 2026-12-31; a
second line was built first and he turned it down). Google Sans is wide enough
that SOUTHERN CALIFORNIA lost its end at 410px, though only when it WON (bold).
`fitNames` measures every name after a draw and, on the few that do not fit,
closes up the letter spacing and then shrinks the type, each only as far as it
has to. At 410px Southern California needs spacing alone, and the smallest name
on any card is 13.4px; a 375px phone goes down to about 10. It runs again when
the web font lands, because the first draw can be measured in the fallback.
`fitFooters` does the same for a Michigan card's third row, after the trims.

**THE GREAT LAKES INVITATIONAL NAMES DETROIT, NEVER THE ARENA** (his call
2026-12-31), replacing the 2026-09-17 rule for this event alone: "Detroit |
Great Lakes Invitational". The 2013 one, outdoors, reads "Comerica Park | Great
Lakes Invitational" instead. `michCard` does it; harvest still sends the arena.

**`localStorage` can throw**, not just return null — a locked-down browser
raises on the accessor itself. Every read and write is wrapped.

**`docs/` is both the build output AND the repo folder**, so `docs/tags.json`
is its own source. `site.py` seeds it once and must never copy over it — an
earlier version tried to, which raised `SameFileError` and would otherwise have
wiped every tag on the next build. Nothing else in `docs/` is hand-edited;
everything but `tags.json` is regenerated.

**The Key Games exclusions live in the APP, not the harvest.** Michigan losses
and rival wins stay in `games.json` because the TV Windows view still shows
them — filtering them at harvest time would lose them from both.

**TV window and game type names are HIS, and `rules.ORDER` owns both the names
and the sequence.** Renaming a window changes the values stored in
`games.json`, so a rename needs a re-harvest — cheap, since `cache/` holds
every response. Tag keys are game ids, so tags survive a rename untouched.

**Border colour is normalised by LUMINANCE, not by a lighten factor.** One
fixed factor cannot serve both: it left Penn State's navy muddy and turned
Indiana's red pink. `brighten()` solves for the blend that hits a target
luminance, which is exact because luminance is linear in the blend factor.
(Borders left it on 2026-12-30 for `ringColor`, a second colour; era tints in
the headers still use it.)

**`clearFilters` must be a function declaration, not a `const`.** `init()`
calls it well above its position in the file; as a `const` arrow it sat in the
temporal dead zone and threw.

**The celebrate border colour MUST come from a CSS variable.** The rule
originally hardcoded maize, so the per-team colours app.js computed were never
applied and every flagged row looked like a Michigan win -- and it looked
correct, because most flagged rows ARE Michigan wins. Verified by reading
`getComputedStyle(row).borderTopColor`, not by reading the function that
returns the colour: testing the helper proves nothing about what renders.

**The TV window filter holds a LIST, not a value.** Marquee Windows selects
three at once. The dropdown writes a one-element list and falls back to its
"All" label whenever the selection is not exactly one, so the marquee state is
shown by its own lit button rather than by the dropdown.

**ESPN's `broadcasts` lists simulcasts and streams, not just the broadcaster.**
"NBC, Peacock", "CBS, Paramount+", "ESPN, ESPN+", "ESPN, ESPN3". Only one is
wanted on the row, and picking the first alphabetically is wrong (BTN sorts
before FOX), so `primaryNet()` ranks the majors explicitly. The full list stays
in `games.json` -- this is display only, and the slot RULES still read every
network, which is what lets "NBC, Peacock" match the NBC window.

**A "home" game is not always at home, and ESPN will not tell you.** Michigan
at Northwestern 2025 was played at Wrigley Field; `neutralSite` is false,
because Northwestern really was the host. The only signal is the venue field,
so `offsite_games()` counts each home team's venues per season and flags the
rare one.

The cutoff is ABSOLUTE -- at most two games at that venue -- not a percentage,
and that is the whole difficulty. Several teams keep a genuine second home
floor: UConn splits Gampel and Hartford 8/9, Villanova plays 5 of 14 downtown,
St John's a quarter of its home games at Madison Square Garden, Kansas 4 of 20
in Kansas City. None of those deserve a chip. But Wrigley was 2 of
Northwestern's 7 home games -- 29% -- so any percentage loose enough to catch
it also catches every one of those second homes. The absolute cutoff splits
them cleanly: measured across the archive it keeps exactly six games (Wrigley,
Ford Field, MSG twice for Rutgers, Spokane Arena, Delta Center) and drops
every second home floor.

Counted per season, because "usual" moves -- Northwestern's usual venue was
the temporary lakefront stadium in 2025 and Ryan Field again in 2026, and the
rule follows without being told. Two guards protect an in-progress season,
where a team may not have played enough home games for "usual" to mean
anything: the usual venue must have strictly more games, and the team must
have at least four home games on record.

**Basketball's TV tab is January to March, ride-alongs included.**
`cbb_slots` already returns nothing outside those months, but a College
GameDay game is admitted to the TV tab on `show` with no window of its own,
and two November 2025 games were reaching Marquee that way. The filter is now
applied to the CBB TV list as a whole. Key Games still carries every month --
that split is his standing rule.

**`event.week.number` is on every CFB event** (weeks 1-16, zero missing across
all five seasons). Basketball has one too but it means nothing to a viewer, so
only football renders it.

**Three across needed padding, not content.** The desktop list went from two
columns to three at 1240px by taking width off the card's side padding, the
gutter to the meta column and the meta column's own floor -- 13px to 11px,
14px to 10px, 92px to 72px. Nothing about the team lines changed. Measured at
1400px: three 378px columns, no card overflowing its box and no horizontal
scroll on the page; mobile stays one column.

**A stretched card spreads its slack across every grid track.** Cards sit in
a two-column list and each is stretched to the height of its taller neighbour.
`.row` is itself a grid, and the default `align-content:stretch` hands that
extra height to ALL THREE tracks -- so the teams row grew about 10px taller
than the two team lines it contains, and `.meta`'s 1fr/1fr split silently
stopped matching them. Every card was off by an amount that depended on its
neighbour, which is why an earlier spot check measured 0px: that card happened
to be the tallest in its row. `align-content:start` sends the slack to the
bottom and every track keeps its content height. Verified at 0.00px across
280 cards on all four tabs.

**A grid item spanning two rows cannot align with either.** `.meta` originally
covered `"sport meta" "teams meta"`, so its first line sat against the header,
64px off the away team's line. Fixed by giving the header its own full-width
row (`"sport sport"`) and making `.meta` a two-row grid inside the teams row.
Verify alignment by comparing bounding-box centres, not by eye. The two-row
grid is gone as of 2026-09-10 -- the date joined the column, and three lines
against two team lines have no row to match -- but `"sport sport"` stays,
because the header still has to be full width.

**"Power Four/Five" scopes CHAMPIONSHIP GAMES, not TV windows.** A version
that gated every window on a power-conference team was wrong and he corrected
it: a TV window is a time slot on a network, whoever is playing. The real
problem was narrower -- non-Power-Five CHAMPIONSHIP games falling into windows
by accident of scheduling (Mountain West Championship -> FOX Friday, American
Athletic Championship -> ABC Saturday, FCS playoff quarterfinals -> ABC
Saturday). `rules.is_championship` catches any title/playoff headline and
harvest strips the window when the conference is not Power Five. 7 games.

Two things measured while getting this wrong, worth keeping:
* **Conference ids are per SPORT and they collide.** 4 is the Big 12 in
  football and the **Big East** in basketball; the ACC is 1 vs 2.
* **A power-conference test would drop Notre Dame**, an INDEPENDENT
  (conference 18) -- and NBC's entire college football package is Notre Dame
  home games. Any future conference rule must special-case it.
* On basketball the same test would have dropped **177 games** -- UConn 42,
  St. John's 28, Creighton 27, Villanova 23, Gonzaga 21, Marquette 19.

**Army-Navy is a FALSE CBS match, five years out of five.** December Saturday
afternoon on CBS hits the CBS window exactly, but the game belongs to no
package. Excluded by team id in `cfb_slots`. Removed 5 games (1659 -> 1654).

**17 of the 46 championship games have NO TV window** and would vanish from
that view: the Big Ten football title kicks at 8pm, the Pac-12 one was on a
Friday, and every basketball final is on ESPN either just outside the
Saturday-night cutoff or on a Sunday. They are admitted to the view by the
`title` flag AND exempted from the window filter, or Marquee Windows (now the
opening state) would hide them again.

**Every Power Five CFB championship game now carries a category.** They belong
in Key Games, but many match no ranking rule (an unranked pair, or a ranked
favourite winning), and Key Games DEFAULTS to the upset category -- so an
uncategorised title game was invisible. `rules.title_fallback` files them by
result: upset -> Ranked Upsets, anything else -> Ranked Games. **CBB conference
tournaments are deliberately NOT covered** -- 302 games, different category
names, and 269 remain uncategorised, visible only under "All Game Types".

**An IN-PROGRESS season must never be cached.** The cache is keyed on a date
RANGE, so a partial answer fetched in week one would be served for the rest of
the year. `season_over()` gates it: football is done after 1 Feb, basketball
after 1 May. 2026 football is live right now and refetches every run.

**FOOTBALL never shows an event name -- the city, every time** (his call).
The Aflac and Chick-fil-A Kickoffs read Atlanta and Charlotte. The rule below
therefore runs for basketball only. In the New York, Los Angeles and Chicago metros the
location shows the VENUE rather than the municipality -- nobody says "a Bronx
game" or "an Inglewood game" -- so `rules.VENUE_METROS` swaps in Madison Square
Garden, Yankee Stadium, MetLife Stadium, Barclays Center and Intuit Dome.

**"Is it an event or one neutral-site game?" is DERIVABLE, not a judgement.**
A tournament fields more than two teams under its name; a showcase game fields
exactly two. Counted per season from the raw events (`event_sizes`), that
separates all 37 names correctly: Maui runs 8 teams over 12 games, the Aer
Lingus College Football Classic is one game between two. **Count PER SEASON** --
there were two Duke's Mayo Classic games in 2021 and one every other year, so
the same name is an event in one season and a single game in the next.
`event-overrides.json` forces either answer where the rule is not what he wants.

**A show-broadcast game is its own admission reason.** He wants every College
GameDay and Big Noon Kickoff game in the archive, and 24 of the stragglers were
ESPN games that no window reaches. `harvest.show_games()` reads the tables out
of seed_tags.py -- one list, not two that drift -- and flags the game `show`,
which admits it to the TV Windows view and lets it ride Marquee. Postseason
still stays out: the 2024 Mountain West Championship is the case that tests it.

**Names must be compared through `rules.display_name` on BOTH sides.** The
seeder matched the table's "UConn" against the archive's "Connecticut" and
missed a game that was sitting right there. `norm()` routes everything through
display_name so UConn/Connecticut, BYU/Brigham Young and USC/Southern
California all
resolve.

**ESPN carries NOTHING about College GameDay or Big Noon Kickoff** -- not in
the scoreboard, not in the summary endpoint. Searching the payloads for
"gameday" finds only article prose. Those tags are supplied by hand.

`seed_tags.py` takes a table of (date, visitor, host) rows and MERGES the tag
into `docs/tags.json`, which is live shared state -- anything he tagged from a
device is preserved. It also looks a day either side of the given date, since
a late kickoff shifts the Eastern date. Of 73 Big Noon rows, 63 matched and the
10 that did not are all games the archive correctly excludes: the show
travelled to Thursday-night openers, 3:30 and 4pm kickoffs, an ESPN 10pm game
and the Mountain West Championship. A useful cross-check on the window rules.

**Superseded 2026-09-13: `seed_tags.py` and `show_games()` are gone.** The
three paragraphs above are history. Which games a show broadcast from now
comes from his Locations tab (`load_locations()`), matched a day either side
through `harvest.norm()` -- the name flattener lifted out of the retired
script, still routed through `rules.display_name`. The `show` flag that admits
a game to TV Windows is held to the archive era; older show games get the chip
only. The show tags seed_tags.py had written were removed from tags.json.

**ESPN can answer a whole week with NOTHING, and the cache believed it.**
Basketball is fetched a week at a time from 1 November. For the opening week
of 2023-24, 2024-25 and 2025-26 ESPN returned zero events -- 213, 289 and 360
games in reality -- and so did the week of 14 March 2022 (95 games, all
postseason). The empty answers were cached as if true. No error, no warning:
the archive simply lacked opening week. That is how James Madison's upset at
Michigan State (2023) and Baylor at Gonzaga (2024) went missing, and why the
series scan never saw Kansas at North Carolina (2025) and so never proposed
that home & home. It is not simply "the week starts before the first game" --
1-7 November 2022 came back fine -- so `harvest.cbb_range` does not guess: any
empty week is re-asked one day at a time, which also repairs the old cached
files without deleting them. An EMPTY week is detectable; a PARTIAL one would
not be, and nothing checks for that. Found by comparing every cached week with
live day-by-day counts (2026-09-11).

**A week that crosses into the postseason comes back half empty.** A CBB
range query answers with ONE season phase: a week starting in conference
tournament play returns only its regular-season days, so the week of 13 March
2016 ended at 13 March and lost Michigan State against Middle Tennessee, and
the week of 14 March 2021 lost Michigan State-UCLA and Ohio State-Oral
Roberts. The seasontype parameter does not change the answer; single-day
requests do return the games. Unlike an empty week this one is not empty, so
the empty-week fallback never fired. `cbb_range` now compares the newest game
returned with the last day asked for and fetches the rest one day at a time.
Checked on six boundary weeks, 2016 to 2026.

**Rivals history is fetched whole but cached filtered.** 2014 to 2020 exist
only for Rivals, so `harvest.rival_events` keeps just the games Ohio State,
Michigan State or Notre Dame played, as cache/rivals-SPORT-SEASON.json --
kilobytes, where full scoreboards for seven seasons would add hundreds of
megabytes to the Drive-synced cache. Two traps on the way: a whole football
season sits close to the 1,000-event cap, so it is fetched in three ranges, and
ESPN occasionally returns an event with no id at all, which crashed the first
run. Every game from those seasons is `rivals_only`, and the app keeps
`rivals_only` games out of TV Windows, Key Games, their Year lists and the
newest-season default.

**...but Key Games now reads the whole of those seasons** (his call
2026-10-02: "definitely backfill all historical CFB/CBB needed to fully
populate the Key Games tabs"). `harvest.KEY_SEASONS` -- football 2014-2020,
basketball 2011-2020 -- fetches the FULL scoreboard on top of the rival and
Michigan lists above, and a game with a category of its own is kept by
`key_type` even though `normal` is false for the whole of a pre-archive
season. So those seasons keep their Key Games categories and reach no other
view: `archive_era` is still SEASONS alone, which is what holds TV Windows at
2021. Three things to know:

* **The scoreboard copy is merged LAST.** A game the rival or Michigan list
  already holds keeps the payload it has always been built from -- those come
  off a team's schedule, and swapping the source would quietly change ranks,
  networks and venues on cards he has already approved. Only genuinely new
  games come off the scoreboard.
* **A ranking ESPN forgot now settles the CATEGORY too** (his call
  2026-10-02: "make sure there are rankings, even if ESPN misses"). `ap_before`
  was read AFTER `gtype` and fed the card only, so a game could print #5
  beating #12 and still be missing from Key Games -- about 190 of them across
  the whole archive, most in basketball, including 37 in 2020-21 and 2021-22,
  which are archive seasons. The block now sits ABOVE `gtype`, which is why
  `stage_txt` and `seeded` moved up with it: the poll choice depends on the
  stage (the CFP reads the committee, the NCAA Tournament and the NIT are left
  alone, their number being a seed).
* **The postseason is unchanged.** A bowl, a CFP game or an NCAA Tournament
  game is kept only when Michigan played it, a rival lost it, or his Results
  tab names it -- again exactly as from 2021. There is no season where Key
  Games holds a playoff game between two teams he does not follow.

**The backfill costs about 400MB of cache and roughly 2,900 ESPN requests
once.** `scoreboard` walks every date range one DAY at a time (ESPN ignores a
limit on a range), so a football season is ~184 requests and a basketball one
~160. The cloud build restores cache/ through actions/cache, so it pays this
on the first run after the change and nothing afterwards -- which is also why
these seasons must stay in cache/ rather than the system temp folder
series_scan.py uses.

**Stage labels read the headline from the END.** A CFP headline can carry a
suffix ("College Football Playoff Quarterfinal at the Allstate Sugar Bowl -
Rescheduled from Jan 1"), and an NCAA headline puts the round last ("Men's
Basketball Championship - South Region - 1st Round"), so the round is taken
from the last part that names one. Order matters inside a part: final four and
semifinal must be tried before final, or a Final Four reads as a Championship.
The CFP test runs before the bowl name, because CFP games are played in bowls.

**Bash heredocs choke on apostrophes here.** An inline Python script with an
odd number of apostrophes fails to parse before anything runs ("unexpected EOF
while looking for matching quote"), even inside a quoted heredoc. Scripts that
need apostrophes go into a file first.

**ESPN has no week 0.** Week 0 games are numbered week 1 -- and so are the
bowls -- so `week_zero_ids` finds them by date: the regular-season week-1 games
played before the main Week 1 weekend, whose Saturday carries the most week-1
games. 2021-2025 that is one early Saturday a year: 8/28, 8/27, 8/26, 8/24,
8/23.

**The series scan, and the five ways its first rule was wrong.** The Home &
Home, Neutral & Neutral and Home & Neutral tags came from a one-off scan of the 2019-2026 schedules -- 2019 and 2020 to
catch 2021's second legs, the published 2026 football and part of the
2026-27 basketball schedule to catch first legs -- followed by his review.
* "Has an ESPN note" is not "is an event": Iowa-Iowa State carries "Iowa Corn
  Cy-Hawk Series" in some years.
* "More than two teams under one note" is not an event either. Showcase
  doubleheaders (Indy Classic, West Coast Hoops Showdown) are exactly how
  neutral & neutral series get packaged. A larger event is a TOURNAMENT (a
  team plays twice within four days -- the Hall of Fame Series has a team play
  twice, but weeks apart), a CONFERENCE CHALLENGE, or a recurring event whose
  teams each play once (Champions Classic, CBS Sports Classic, Jimmy V).
* Conference ids break after realignment. ESPN's per-game
  `conferenceCompetition` flag is the better test, but it calls UNC-Wake Forest
  non-conference, so same-conference pairs are excluded outright.
* "Annual" cannot mean every season: Kentucky-Louisville skipped 2021-22 and
  Notre Dame-USC skipped 2020. The scan counted 5+ meetings in 2019-2025.
* ESPN can list the same HOST both years (Illinois-UConn at MSG, then at
  Gampel flagged neutral), so hosts are compared as well as venues.
* "Consecutive seasons" is too strict. Villanova-UCLA basketball stretched its
  home & home over 2021-22 and 2023-24, so the scan also flags meetings a
  season apart ("Home & Home?: a season apart") for review.
The per-game list is a record of his rulings, not a rule to re-run: a new
season needs a new scan and a new review. `series_scan.py` is that scan, kept
in the repo (his call 2026-09-11). It writes output/series_review.txt, marks
the pairs seed_series.py already covers so only new ones need a ruling, and
caches the seasons harvest never keeps (the two before the archive, and
unfinished schedules, re-fetched daily) in the system temp folder rather than
the Drive-synced cache/.

**A new archive game can complete a series nobody reviewed.** The Week 0/1
rule brought in Oregon State at San Jose State 2023, North Carolina at
Minnesota 2024 and the 2022 leg of Florida State-LSU, and each turned out to be
the missing leg of a clean Home & Home or of a pair he had already ruled
Neutral & Neutral -- so they were tagged without a new review. Re-run the scan
after any rule change that adds games, not just at season end. A pair he rules
OUT goes in `seed_series.NOT_SERIES` (Arizona-Kansas State, Virginia-Notre
Dame, Notre Dame-Navy): otherwise an untagged pair looks like an open question
forever, and a seeder run strips any series tag its games already carry --
which is how Notre Dame-Navy's four Annual tags came off.

**Notre Dame against an ACC team is never a series, from 2014 on** (his call
2026-09-11). Its scheduling agreement with the ACC sends it home and away
against the same schools, which reads exactly like a home & home to the scan.
Seven had been tagged -- Virginia Tech (2016), Miami (2017, 2025), North
Carolina (2022), Clemson (2022, 2023), Louisville (2023) -- and all came off;
Virginia Tech at Notre Dame (2016) left Rivals with its tag, since nothing else
qualified it. `seed_series.nd_acc` ignores such rows and strips Home & Home /
Neutral & Neutral / Home & Neutral from those games (Annual is untouched), and
`series_scan.py` no longer asks about them. It is a rule, not NOT_SERIES rows,
so a new ACC opponent needs no entry.

**series_scan records carry NO winner.** `load_all()` keeps teams, venue and
conference but not who won, so a check that picks rival LOSSES out of them
finds none from 2019 on -- only the 2013-2020 rival caches, which keep the raw
competitors, ever produced a loss. The fix is to read `winner` from the same
cached schedules via `load_season()`. Done right (2026-09-11), it turned up six
untagged rival-loss legs, now Home & Home in `seed_series.SERIES`: Pittsburgh
at Ohio State (2024-25) and Ohio State at Pittsburgh (2025-26) in basketball;
Notre Dame at Georgia, Notre Dame at Michigan and Arizona State at Michigan
State (all 2019) and Michigan State at Boston College (2024) in football. Three
of those were not in the archive at all; the series tag is what brought them
into Rivals.

**The scan reaches one season apart, no further.** A home & home stretched
wider reads as two one-offs: LSU at UCLA (2021) and UCLA at LSU (2024) is the
clearest case. The non-conference review list of 2026-09-11 prints every other
meeting of the pair beside each "one-off" so a longer gap can be spotted by
eye rather than widening the rule.

**Annual is by pair, and counts NON-CONFERENCE meetings only.** It maintains
itself: Washington-Washington State 2026 was tagged as soon as the pair was
listed (his call 2026-09-11, "as is Oregon-Oregon State"). But both pairs were
Pac-12 rivals until 2024, so their earlier meetings were league games rather
than a scheduled series -- and Oregon-Oregon State's only archive game, 2022,
is one of those, so that pair carries no tag yet. `ANNUAL_SINCE` makes the
start explicit: both pairs count from 2024 (his call).

**The tags are spelled out** -- Home & Home, Neutral & Neutral, Home & Neutral
(his call 2026-09-11) -- after starting life as H&H / N&N / H&N.
`seed_series.RENAMED` rewrites an abbreviation wherever one survives in
tags.json, since an old cached copy of the app could still write one.
**Buy Game** is by id, from him: Marshall and Northern Illinois at Notre Dame,
Appalachian State at Texas A&M. He placed the Northern Illinois game in 2025;
the only meeting in the archive is 2024-09-07, so that is the one tagged.

**A dropdown that hides empty choices must ask the view, not the data.** The
Team and Winner lists come from `visibleWithout(key)`: the list the current view
would show with THAT filter cleared and every other filter left alone. Building
them from the raw games instead would still offer a team that has nothing in
the chosen season or view. The current selection is always added back, or
changing another filter could make it vanish from its own dropdown.

**Rivals cannot sort by week blocks.** Newest First walks football week blocks,
and a bowl or CFP game has no week, so its block is its date -- and the string
"2025-15" sorts after "2025-12-31". The Big Ten title game landed ahead of the
CFP quarterfinal played three weeks later. Rivals orders by true date instead.

**ESPN drops some old rankings; the AP poll does not.** Oklahoma #5 at Ohio
State #2 (2017) and Michigan State #16 at Northwestern (2017) both read
unranked on ESPN's scoreboard (curatedRank 99 on both sides), so neither
reached Rivals. ESPN's core API serves the AP poll by season and week
(.../seasons/S/types/2/weeks/W/rankings/1, with basketball filed under the year
the season ends), and `harvest.ap_ranks` asks it when a rival loss has no
ranking at all. Measured across every rival loss since 2014 it matters for only
three games, so it is used for Rivals alone and never rewrites Key Games ranks.

**The series scan could not see Rivals history.** It judged only games already
in the archive, from 2019. A Rivals home and home before that, or a plain loss
that no other rule brought in, was invisible twice over: never scanned, and
never harvested. The fix works from both ends -- a scan of every rival loss
since 2014 against the full schedules plus the filtered rival caches back to
2013 (which found every pair he named: Michigan State-Arizona State, Ohio
State-Oklahoma, Notre Dame against Georgia, Miami and Texas, Ohio State-Virginia
Tech), and harvest keeping any rival loss whose id is in seed_series.SERIES or
carries a series tag in tags.json.

**A game kept only for Rivals must not leak into the other views.** Harvest
drops postseason games at the top of its loop and non-final conference
tournament rounds near the bottom. A rival's loss in either is now kept, and
that game's slots, type, Black Friday, show and opener flags are cleared
(`rivals_only`): a bowl played on a Saturday on ABC would otherwise land in ABC
Saturday, and a ranked upset in the NCAA tournament in Key Games. Its week is
cleared too, because ESPN numbers the bowls week 1 and the card would read
"WEEK 1" in January. The check after any change here: the TV Windows and Key
Games populations must come out identical before and after.

A tag can land on a game no tab shows: Arkansas-Michigan State 2025-26 is Home & Neutral,
but it is a November game (the basketball TV tab is January-March) and an MSU
win (Key Games hides rival wins).

**The WINDOW and the HEADER LABEL are not the same thing.** ABC is the case
that forces the distinction: the window holds EVERY Saturday ABC game (202 of
them), while the header reads "ABC Primetime" only for a 7-8pm kick (69) and
nothing at all otherwise. `rules.cfb_header` decides the label; `cfb_slots`
decides the window. Narrowing the window to 7-8pm instead cost 134 games and
was a misreading of what he asked for.

**Football's TV windows are ERA-DEPENDENT.** No CBS or NBC window before the
2023 season, and ABC is primetime-only (7pm+) in 2021-22. Without that, the
early seasons showed windows that did not exist yet -- the packages moved to
NBC in 2023 and CBS in 2024. `cfb_slots` therefore needs the SEASON, which is
why harvest passes it.

**Baseline alignment in flex needs matching line-heights.** The header's h1
(22px) and count (13.5px) both inherit line-height 1.45, which computes the
flex baseline off differently-sized boxes and drops the count. Setting both to
1.2 fixes it.

**A variable read one line before it is assigned reads the PREVIOUS loop
pass.** `heads` (an event's headline notes) was assigned just below the
CFB/CBB branch but used inside it, so every basketball game's
conference-tournament test ran against the game harvested before it. Python
raises nothing -- the name is bound from the last iteration -- so it looked
like it worked. It cost two labels: Duke-Wake Forest 2025-03-03 and Duke-North
Carolina 2026-03-07 were both suppressed as tournament games because the
event before each of them was one. Fixed by hoisting the assignment above the
branch.

**Marquee could not stay a list of windows.** It began as one -- the button
ticked three window names -- with Black Friday and show broadcasts admitted
alongside by a special case in `visible()`. Both halves broke. Football picked
up games he had not asked for through the ride-along, and basketball's
"FOX Weekend" window is any FOX game between January and March, weeknights
included, so a Tuesday game reached a filter meant for weekends. His call
2026-09-10 made it a rule: `rules.is_marquee` decides per game and harvest
freezes the answer as `mq`. Measured: 151 football games (exactly the three
windows, nothing riding along) and 142 basketball games (no weekday among
them; the 14 without a Big Ten team are all FOX Friday or FOX Primetime, as
specified). The only weekend Big Ten games on FOX/CBS/NBC left out are the
five Big Ten tournament finals, which is his standing rule.

**The broadcast-network header labels are Big Ten only.** His rules
2026-09-10: ABC and NBC get a label on any day, named for the day (`NBC
Saturday`); FOX gets `FOX Saturday` for the Saturday afternoon that
`FOX Primetime` does not cover; CBS gets `CBS Sunday`. All three need at least
one Big Ten team -- ABC will put any two teams on a Saturday -- and none apply
to a conference tournament. Measured, they label 64 games: 40 CBS Sunday, 21
FOX Saturday, 3 NBC Saturday, and ZERO ABC, because all 15 ABC basketball
games in the archive are non-Big-Ten. The rules still carry the January-March
gate every other CBB label has, which suppresses five Nov/Dec games.

**The ESPN brackets are one bracket now, and the label is what narrows it.**
All three -- ESPN Saturday, Big Monday, Super Tuesday -- take EVERY game
tipping between 6:00 and 9:30pm. Saturday used to take only the latest of
them; his call 2026-09-10 widened the WINDOW to the whole bracket (16 more
games) and left the "ESPN Primetime" LABEL on the latest game alone, which is
the first time a card's label and its window deliberately say different
things. Measured: 71 games in the window across 41 Saturdays, exactly one
Primetime label on each, none missing and none doubled.

**The app icon is the scoreboard** -- two team rows, winner washed maize (his
pick of six; the generator that drew the candidates went on 2026-10-29, and is
in git history if another set is ever wanted). It is declared
`purpose: "any maskable"`, so Android crops the square to the launcher shape:
the background must be FULL BLEED and every mark must sit inside the safe
circle of radius 0.40 about centre. **Measure it, do not eyeball it** -- the
first version put the card corners at 0.408 and would have been clipped. The
shipped card is 0.20-0.80 by 0.26-0.74, furthest mark 0.383.

**YELLOW BELONGS TO MICHIGAN** (on every tab but Michigan's own, since
2026-12-30 -- see TRUE COLOURS). Nine other schools washed yellow and were
moved to their other colour. Six of them are black-and-gold schools
(Appalachian State, Central Florida, Colorado, Iowa, Missouri, Vanderbilt), so
they now wash GREY and are not distinguishable from one another -- the honest
trade for keeping maize unique. Arizona State took its maroon and West Virginia
its navy. **Georgia Tech had no usable ESPN alternative** (old gold, then
WHITE), so its override is the school's real navy #003057 rather than an ESPN
value.

**Big Ten team names render in CAPS, keyed on conference AS OF THAT SEASON.**
USC is capitalised from 2024 and not before; so are Oregon and Washington.
The name itself comes from `rules.NAME_OVERRIDES`, which spells out the schools
ESPN abbreviates (BYU -> Brigham Young, LSU -> Louisiana State, TCU -> Texas
Christian and so on) and softens UNLV and UConn the other way.

**"The latest game" is chosen PER DATE, not by a clock rule.** It needs a
pre-pass over the season's events, like `fox_friday_dates`, because no clock
cutoff can express "the last one": the old 6:30pm attempt kept 11 games at
18:30 while dropping 27 at 18:00. Measured: 41 Saturdays, zero ties, so no
tiebreak is needed. Since 2026-09-10 this decides only which game is LABELLED
"ESPN Primetime" -- the window itself is the plain 6:00-9:30pm bracket -- and
the pre-pass bracket was widened to 9:30pm to match, so "the latest" means the
latest of the games actually in the window.

**The Week filter follows the SEASON.** Week 16 exists only in some years, so
the options are rebuilt from the games in the chosen season and the week is
cleared whenever the season changes -- otherwise a stale week empties the list.
Football only: basketball has no meaningful week. Week 0 is a real value, so
every test for a week must be `!= null`: `!g.week` silently dropped Week 0 from
the dropdown, the card header and the Newest First blocks.

**The newest season is per SPORT.** `SEASONS` covers both sports, and
basketball's newest one (2026-27) has no games until November, so opening a tab
on the overall max showed an empty basketball list. `latestSeason()` takes the
newest season with games in the tab's own sport.

**A team's latest ARCHIVE game can come from its old conference.** The Team
filter sorts by current membership. Taking that from each team's latest game
in the archive put Stanford football (latest archive game: 2023, Pac-12) and
Arizona State basketball below the divider, though both have since joined
power leagues. Harvest now records every team's conference from its latest
game of ANY kind in each sport (`teams[id].conf`) -- something the archive's
own games cannot tell you.

**Header tint contrast against the #1e1e23 card.** FOX #ffcb05 = 10.9:1,
NBC #0b85c8 = 4.11:1, CBS #005ae4 = 2.83:1. The WCAG floor is 4.5:1, so CBS and
NBC sit under it -- but #005ae4 replaced #1c4469, which measured **1.64:1** and
was genuinely invisible. Measure any new tint before shipping it; the card is
dark and dark blues vanish.

**The Michigan view (trial) keeps games no other view wants** (2026-09-11).
`rules.MICHIGAN_SEASONS` names the seasons; harvest keeps every Michigan game
in them and marks it `michigan` with an `mx` object (finish, final AP rank,
reigning champion, rating, his sheet columns, football game number). A game
kept only for this view is `rivals_only` -- the flag really means "not on TV
Windows or Key Games" -- and `rivalsAllows` still rejects it, so TV, Key and
Rivals are unchanged (checked: 27 games added, none visible there). TRAP: the
early `stype != 2` filter dropped every postseason game that was not a rival
loss before the Michigan test ran -- the CFP semifinal and final and all six
NCAA Tournament games went missing until `mich` joined that test. The final AP
poll is the LAST entry in the core API's season list (`final_poll`), not a
fixed week: football 2023 ends types/3/weeks/1, basketball 2025-26 types/3/
weeks/3. His sheet keeps uniforms, borders and caps as cell FORMATTING, so
they come from `michigan.csv`, not an import. Printing the emoji to the Windows
console raises UnicodeEncodeError -- set PYTHONIOENCODING=utf-8; the data is fine.

**Where the Michigan view puts the rating and Michigan rank** (measured on the
live site, 2026-09-11). After the opponent name, the name gave way on small
phones: 5 of 15 football and 16 of 40 basketball names cut at 375px, 2 and 4
at 390px, none at 430px. In the header beside the date, the long NCAA
Tournament headers wrapped to two lines under 430px. He moved both to the
bottom right of the card (`.mside`, pushed right inside the chip row), which
costs neither the name nor the header any width. Divider tiles: solid border,
team-name type size, and no "weeks off" (his calls). Then (same day) he moved
ALL the TV information into the header beside the date, which drops the card's
meta column entirely (`.row.mich` is one column: sport / teams / muni / tags)
and gives the team line the full width -- so the rating went back after the
name. Michigan's rank became a navy-on-maize box at the far right of the
uniform row (`.mrank`, margin-right 6px so it sits under the score, whose line
carries 6px of right padding). The Dense / Compact switch is gone: with the
rows fixed there was nothing left for it to move. A win he shades fills the
whole card (`.mwash`), into the second colour since 2026-12-31.
Then the uniform moved INTO the score and rank boxes (jersey behind the
score, pants behind Michigan's rank, accessories as the text), Michigan's
rank moved beside the score, the TV details went into the header only when
it names no window or stage, and the chips became one row in his order.
TRAP: an accessories colour can vanish into its box -- blue on blue, white on
maize -- and he wants those pairings anyway. `ink()` therefore keeps the HUE
and moves LIGHTNESS until the text reads 3:1 on its box: maize on maize is the
lightest gold that works (#8f7100, fine 0.01 steps so it stops as soon as it
crosses), blue on blue a lighter blue (#0076e5, coarser 0.05 steps -- he liked
that one). WHITE is exempt by his call 2026-09-11: the school palette shows
unshifted, so a white box takes maize or blue and a maize or blue box takes
white; white on white alone would vanish, so it reads blue. That leaves the
two maize-and-white pairings at 1.36:1, faint on purpose. The rank
column is 36px because "NO. 16" measures 35.4px in Source Sans 3; measure
again if the font or size changes.
RANKINGS line up on their VISUAL MIDDLE with the name: the shared baseline was
tried first (grid centring left the 12.5px digits 1.07px above the 15.5px
name's baseline) and he preferred the middle, so `.tl` simply centres every
cell. A postseason SEED now reads in FRONT of the name (`.rkin`, "vs. 2
WASHINGTON") rather than "NO. 2" in the column, so the rank column is 20px --
"#25" -- in every view, and the whole team line shifts left. ITALICS ARE GONE from every view (his call 2026-09-11): on a card `dimmed()`
marks -- a rival won, or Michigan lost -- the WINNER's name is struck through
instead (`.row.dimmed .tl.won .nm`, and `.row.mich.dimmed .mn` for the one-team
card). The seed box (`.rkin`) is the width of the rank column it replaces with
the digits right aligned, and `.row.rk-no` drops the column itself, so a
two-digit seed and a one-digit seed still start their names together and in
line with every non-postseason card. Michigan's own rank shows no "#", and both
Michigan boxes hold their widest reading. The box colours are the OFFICIAL
ones and never shift (maize #ffcb05, blue #00274c, white #ffffff); only the
text moves. The hash stays on Michigan rank except a CFP or NCAA seed, and the
inline seed takes the ranking size, not the name size (6.6ch for 121-108, 2ch for a rank)
via tabular figures (7.2ch, measured: 121-108 needs 50.5px of the 6.6ch box
at 50.5px, too close to trust). The rank box is 3ch: #25 measured 39px and
stretched the 2ch box, so every rank box now holds one width.

**Conference-tournament SEEDS come from him, not ESPN** (2026-09-11). ESPN's
ranking field is the SEED in the NCAA Tournament but the AP POLL in a
conference tournament -- checked in the scoreboard, the game summary, the core
API competitors, the tournament resource and its seasons; the bracket endpoint
404s. So `seeds.csv` (sport, season, team id, seed) feeds `load_seeds`, harvest
attaches a `seed` to each side of a Big Ten Tournament game, and the app shows
a seed wherever one exists (`seedOf`), with no hash, the way the CFP and NCAA
cards already read. 51 Big Ten Tournament games sit on the tabs and 74
team-seasons cover them. A conference-tournament card shows BOTH numbers (his
call 2026-09-11): his seed in front of the name and the poll ranking in the
column, so those cards keep the column and stay in line with every other card.
Only a CFP or NCAA card drops the column, because there ESPN's number is the
seed itself and no ranking is left to show.

**His BOX COLOURS are their own columns** (2026-09-11). The uniform gave a
first cut -- jersey behind the score, pants behind the rank -- but his real
cards do not follow it (Maryland 2023 is white on both boxes though its pants
were blue), so `michigan.csv` carries `score_bg`, `score_font`, `rank_bg` and
`rank_font`, and they win wherever they are filled. The readability rules still
run on top: the same colour on itself shifts in lightness, maize on white
darkens a touch, white on maize stays white, white on white reads a light grey (#b4b4ae, 2.3:1)
rather than navy. A Michigan card keeps its rank column on a seeded game, empty,
so the vs. starts where it starts on every other card, and in that view the
seed is plain inline text rather than the fixed box the other views use; the other views collapse
it instead, because their names have no vs. in front.

**A FINAL WON carries its own border** (his calls 2026-09-11): the Big Ten
Tournament final in Big Ten blue #0088ce, the NCAA final in NCAA blue #005eb8,
the CFP title game in CFP gold #c28c19. WINS ONLY -- the border marks winning a
final, not reaching one, so the four defeats (2013 and 2018 NCAA, 2014 and 2019
and 2026 Big Ten) go unframed. Five games carry it: Wisconsin 2017, Purdue
2018, Wisconsin 2025, Connecticut 2026, and Washington 2024 in gold. His
A FINAL OUTRANKS his border column (his call): the
2023 Washington row carries maize by hand and still renders gold. Everywhere
else the column is the last word. TRAP: the first build of the gold rule did
NOT show, because the column was read first and that row was already maize.

**A BIG TEN TOURNAMENT win washes the card only in a title year** (his call
2026-09-11), or against a rival. Every other postseason win still washes. The
point is that the wash should mark a CHAMPIONSHIP, not a quarterfinal: eleven
cards lose it -- runs that ended short of the title, like the 2018-19 win over
Minnesota or the 2025-26 semifinal over Wisconsin -- while the three title runs
(2016-17, 2017-18, 2024-25) keep every game washed. Rival wins are exempt and
keep the wash whatever the year: Ohio State 2014, Michigan State 2018, Ohio
State 2026. It reuses CAPS_B1G_TOURN, so the seasons stay in ONE list.

**CAPITALS MARK A CHAMPIONSHIP, and only on a win** (his list 2026-09-11).
Proper Case is now the DEFAULT in the Michigan view: the Big Ten rule that
capitalises conference opponents on every other view deliberately does NOT
reach this one, so `teamName` is called with a null sport here. The scopes are
the ones that actually won the title -- CFB 2021 and 2022 Big Ten opponents,
CFB 2023 every game, CBB 2013-14 conference regular season, CBB 2016-17 /
2017-18 / 2024-25 Big Ten Tournament, and CBB 2025-26 EVERY game except the
Big Ten Tournament it did not win (non-conference included, his call) --
and a LOSS never capitalises, so the 2014 tournament final and the CFP semis
read Proper Case. 85 games capitalise, 639 do not.

TRAP: 2013-14 won the Big Ten REGULAR SEASON but lost the tournament final, so
its tournament games stay Proper Case -- the scope is the title, not the year.

The manual `caps` column in michigan.csv was CLEARED (55 values) because it
contradicted the rule: it carried Y on 37 of the 40 2025-26 basketball rows,
non-conference games included. The column still overrides by hand when set.

**game-overrides.json reaches a game event-overrides cannot** (2026-09-11).
The 2012 Alabama game in Arlington carries NO city, venue or event from ESPN,
and the 2017 Florida game carries the city but no event -- and
`event-overrides.json` is keyed on the ESPN event NAME, which is null for both,
so it can never match them. The new file is keyed by GAME ID, like
`network-overrides.json`, and forces `city` and `event`.

**A non-conference game against a POWER team capitalises its number** (his
call 2026-09-11): NC3, not nc3 -- power four / five / six by season, plus Notre
Dame, which is independent in football. The pools are ESPN conference IDS and
they differ by sport: football 1/4/5/8/9, basketball 2/4/7/8/21/23. The Pac-12
(9 and 21) leaves the pool from 2024. TRAP: ESPN's per-game conference is not
always the one the team held that season -- San Diego State 2011 is stamped
Pac-12 though it was Mountain West -- so NC_CONF_WRONG excludes it by hand.

**The team line CENTRES, it does not sit on a baseline** (his call
2026-09-11). A baseline was tried first and looked wrong: the rank (12.5px),
the name (15px) and the finish (12px) are three type sizes, so a shared
baseline made them read as three different heights. Centring them settles it.

**Football finals are the CFP COMMITTEE RANKINGS from 2014** (his call
2026-09-11), the AP poll only through 2013. ESPN type 21 ("Playoff Committee
Rankings") runs 2014 onward; 2013 and earlier carry only AP (1), coaches (2)
and the BCS standings (3). The two differ on 48 of Michigan opponents since
2014 -- Ohio State 2024 is AP 1 but CFP 6 -- because the committee stops before
the bowls while the AP poll votes after them. The CFP cache is a separate file
per season so an AP final saved earlier is never served in its place.
Basketball stays on AP.

**One height for the stripe and both boxes** (his call 2026-09-11): 26px, set
on all three, with the stripe vertical padding dropped so border-box leaves the
whole 26px to content. Matching heights is what makes the score line up with
the highlight top and bottom -- the boxes were 24px against a 26.5px stripe.
The DATE stops at the box padding edge (8px), not the card edge: the numbers
below it are centred in their boxes and never reach the edge themselves.

**TRAP: an emptied grid track still takes its gap.** When the rank box left the
team line, `.row.mich .tl` kept three columns and the score stopped 7px short of
the card edge -- the 0px track plus its 6px gap -- while the rank box, alone in
its own row, reached the edge. Measure `gridTemplateColumns` when two things
that should share an edge do not.

**Michigan's rank moved to the THIRD ROW** (his call 2026-09-11): under the
score, the same width as it, the number centred, which gives a row that would
otherwise hold one lonely rating (five 2023 cards) a right edge. With the rank
gone from the team line, the opponent's finish went back after the name.

**The opponent finish moved OFF the name line** (his call 2026-09-11): it cut
long names short, so the finish or rating now leads the DETAIL ROW, which is
itself plain grey text in the header style -- no chip backgrounds -- with a
bar between items in the header's own colour, in proper case with no brackets
or parentheses (his calls). The row is indented 29px -- the crest plus its gap --
so it starts under the first letter of the team name (57px at 390px, measured), and a CFP or NCAA card leaves the
opponent finish out, the header already naming the round. TRAP: taking the finish out of the name line also took the stripe's
CLOSING tag with it, which dropped the score and rank boxes inside the stripe
and wrapped them onto a second line.

**The Michigan view reaches back to 2011** (loaded 2026-09-11). The archive
keeps whole seasons only from 2021, and the 2014-2020 Rivals caches hold only
Ohio State, Michigan State and Notre Dame games, so every season before 2021
is walked again: `michigan_events` fetches the whole scoreboard, keeps the
Michigan games as cache/michigan-SPORT-SEASON.json and every team's postseason
as cache/post-SPORT-SEASON.json (`postseason_events` fetches 2010's on its own,
for 2011's reigning champion). An opponent's CFP / NCAA finish needs those
postseason games -- a Michigan-only list would only know the rounds Michigan
played. Before the CFP the title game is the BCS National Championship, which
`stage_label` reads as a bowl, so `playoff_finish` treats any "national
championship" headline as the final. Rivals still starts in 2014: in an older
season `rival_loss` is forced False, or Michigan's wins over rivals in 2011-2013
would have reached that view. Neutral-site detection stays honest on these
partial seasons because `offsite_games` needs a team's four home games before
calling a venue unusual. Basketball networks are thin in ESPN's data before
2012-13, so early cards can show no network (accepted, his call).

**Ranking colours are a CARD class, not a team one** (2026-09-11): `rk-upset`
(orange, `--accent` #e0834f, 5.95:1 on the card) or `rk-grey` (grey, `--muted`
#9a9a95, 5.87:1), set in `rowHtml` for every view including Rivals. Grey is
exactly `dimmed()` -- a Michigan loss or a win by Ohio State, Michigan State or
Notre Dame (either sport) -- and is tested first, so such an upset reads grey.
`rk-no` (the CFP and NCAA Tournament, `playoffGame`) swaps the "#" for "NO." and gives the number (`.rn`) two digits of width, left-aligned inside a right-aligned cell, so "NO." holds still; every card now uses the 44px rank column, so names and final digits line up across cards --
and widens the rank column from 24px to 44px on that card only. The upset test
is by rank alone (`isUpset` in app.js: the loser ranked, the winner unranked or
worse-ranked) -- deliberately NOT the Key Games type, which files a game once
and would miss upsets it filed as Top 10 Games or Ranked Big Ten.

**ESPN sometimes records a network game with only its STREAMING feed.**
Texas A&M at Florida (2024-09-14) reads "ESPN+, ESPN3" and nothing else -- a
weather delay, and `geoBroadcasts` is empty too, so nothing in ESPN's data
recovers it. Of 73 power-vs-power games with no major network, the vast
majority are GENUINE streaming exclusives (Peacock's Big Ten package, BIG12|
ESPN+, ESPN3 for the ACC), so there is no rule that separates the real ones
from the degraded ones. `window-overrides.json` is the escape hatch: game id ->
window list, read by harvest.

**CBS B1G Time is the 3:30 window and ONLY that.** I once widened it to any
Saturday CBS game (or CBS + Big Ten/SEC) to explain a missing game, and he
rejected both -- they dragged in Washington-Washington State, UCLA-Hawai'i and
a dozen 2023 fixtures. **Both games he reported missing were WEATHER DELAYED**:
USC at Purdue read 6:45pm because of the delay, and Texas A&M at Florida lost
its network entirely. Read a missing game as a data problem before widening a
rule.

**...AND THE DELAY IS FIXED AT THE SOURCE NOW, not with a window (2026-10-15,
after his reminder "take broadcast time/network PRIOR to game start").**
`kickoff_remember` already writes every upcoming game's date, time, dow and
nets to `data/kickoff.json` and gives them back once it is played (his call
2026-09-25) -- 156 games, every one of the 27 played so far restored. But the
snapshot only reaches back to 19 September 2026, so the three older delayed
games were still wearing what ESPN recorded afterwards. They have hand-written
`kickoff.json` entries now:

| game | was | scheduled |
| --- | --- | --- |
| Texas A&M at Florida, 2024-09-14 | ESPN+, ESPN3 | ABC 3:30 |
| USC at Purdue, 2025-09-13 | 6:45pm | CBS 3:30 |
| LSU at Clemson, 2026-09-05 | 9:40pm | ABC 7:30 |

**A SEASON STILL BEING PLAYED HAS NO FINAL RANKING (his call 2026-10-18:
"they can't have a final ranking yet by definition").** `uscho_final_rank`
reads the LAST poll of a season, which while one is under way is simply the
most recent weekly one -- so a 2026-27 hockey card read "Denver #1" in the
slot kept for a finishing position. 23 of the season's games carried one; it
is 0 now, and the finished 2025-26 season keeps all 27 of its own.

Fixed in BOTH places, as the champion line was. Harvest no longer emits it,
and `rowHtml` suppresses the whole suffix -- `finish`, `final` and `rating`
alike, all three being how an opponent's year TURNED OUT -- for any sport
whose season still has an unplayed game in it. Hockey is merely where it
showed; football and basketball carry no mid-season rating today and would
have grown the same bug when they do.

**COMBINED OPENS ON CURRENT (his call 2026-10-18)**, not plain. It opened
plain for four days on my reading that Current pinned the list to one week and
hid everything Key Games brought. He wants the week. `enterCurrent` also puts
the current week in the dropdown by itself, CUR_WEEK being read off the games
Current keeps.

**THE HARVEST RETRY NOW ASKS WHAT KILLED IT (his call 2026-10-18).** It exists
for a flaky ESPN response and cannot fix a bug, so it reads the LAST exception
line and retries only a network one -- `requests.exceptions.*`, a timeout, an
SSL or protocol error, a truncated JSON body. Anything else prints the tail of
the log and gives up, which is both faster and louder: the four failed runs of
18 October each spent 90 seconds proving a retry could not mend a file.

**It reads the LAST exception line, not the log.** Harvest prints
"retry 1/3 after HTTPSConnectionPool..." when it recovers a request ITSELF, so
a run that stumbled on the network and then died on a bug would have looked
transient to a grep over the whole thing -- which is exactly the shape of the
18 October log.

**And the suffixes matter.** The first pattern wanted a name ending in `Error`
or `Exception`; `requests.exceptions.ReadTimeout` and `socket.timeout` end in
neither, so a genuine timeout read as "no exception found" and was given up on.
Nine log shapes were run through the classifier before it shipped.

**A KICKOFF NOBODY HAS SET YET IS NOT A KICKOFF (2026-10-18).** ESPN parks an
unannounced game at "TBD", `kickoff_remember` wrote that down as the time he
planned around, and when the game was played the restore fed
`"2026-10-17 TBD"` to `strptime` and the harvest died. **Every build of 18
October failed** -- four runs, the retry inside the Harvest step included,
because a cached bad answer is not the problem here: the file was.

**The season-ahead reach (2026-10-12) is what exposed it.** Before that the
upcoming window was ONE WEEK, by which point ESPN has nearly always set a
time; reaching to the end of the season loads games months out with no time at
all. 38 of the 173 entries were TBD, and the first of them was played on the
17th.

Three parts to the fix: nothing is RECORDED while the time is TBD (the entry
stays open, so the first build that sees a real time takes it); a TBD entry
already in the file is IGNORED on read, in both places that read one; and the
38 were deleted. Worth remembering that `kickoff.json` is COMMITTED, so a bad
entry outlives the build that wrote it.

**THE ARCHIVE WAS SWEPT FOR THE REST (his question 2026-10-16, "how far back
did you look?" -- the honest answer being not at all).** All 2,784 played
games, football 2011-2026 and basketball 2009-2025, against two signatures:

* **A degraded NETWORK record.** 7 football and 98 basketball games carry only
  a streaming feed; of those, 4 and 4 are power-vs-power, and every one is a
  GENUINE exclusive -- Peacock's Big Ten package, the Big 12 on ESPN+. Texas
  A&M at Florida was the only corrupted one.
* **A late TIME.** 15 football games kick on something other than :00, :15,
  :30 or :45. Most are not weather at all: three identical 3:41pm entries are
  ESPN recording the actual kick eleven minutes into a 3:30 window. **Not one
  of the fifteen loses its window either way**, checked against the rules at
  both times, so nothing was falling off a tab -- the cards simply read a few
  minutes late.

He confirmed the scheduled times and 14 now have `kickoff.json` entries. The
EXCEPTION is Illinois-Nebraska, 28 August 2021 at 1:20pm -- **Week 0 keeps its
odd time**, being a standalone game that answers to no window and so has no
standard slot to be rounded to.

BASKETBALL cannot be screened this way: an odd tip is routinely SCHEDULED
there (9:07pm second games of a doubleheader), so the minute proves nothing.
Those need naming by him.

**`window-overrides.json` IS NOW EMPTY, and that is the better answer.** All
three had lived there, and forcing a window also forces the HEADER: with the
time restored, Texas A&M at Florida read "ABC PRIMETIME" over a 3:30 kickoff.
Restore the kickoff and the ordinary rules place the game themselves -- all
three now derive their own window and header with nothing forced. Reach for
`kickoff.json` first.

**Seven tabbed games have NO network at all, and ESPN has none to give.**
Checked 2026-09-11: the scoreboard's `broadcasts`, `geoBroadcasts` and
`broadcast` are empty, and the per-game summary endpoint is empty too. Five are
Rivals-only basketball and football (Butler-Ohio State at the 2017 PK80,
Wisconsin-Ohio State 2019-03-10, Michigan State at Wisconsin football
2019-10-12, Florida-Ohio State at the 2021 Fort Myers Tip-Off, Iowa-Ohio State
2022-02-19); one is on TV Windows (Indiana State-Ball State, 2023 Indy Classic)
and one on Key Games (Ole Miss-Purdue, 2024-11-29). He supplied all seven
networks, which now live in `network-overrides.json` (game id -> networks),
read BEFORE the window rules -- so a network there can place a game in a
window. The file started as a fill-in for a blank, but since 2026-09-13 an
entry REPLACES whatever ESPN says, right or wrong (Oregon-Oklahoma State was
listed as Disney+/ESPNEWS and was on ESPN). It is also the place for a game
ESPN has not yet tagged at all: Iowa at Washington, 2026-10-09, was on FOX
with the scoreboard still blank hours before kickoff (his catch), and the entry
put it in FOX Friday -- a window, not Marquee, because football Marquee is only
the three `CFB_MARQUEE` windows. It did twice: Iowa at Ohio State
(2022-02-19, FOX) became FOX Saturday and Marquee and left Rivals-only for TV
Windows, and Ole Miss-Purdue (2024-11-29, FOX) joined FOX Weekend.
`window-overrides.json` could not have done this -- it sets windows, not
networks.

**A Buy Game is by id and on any tab, not only Key Games.** He named two from
the non-conference review (2026-09-11) that sit on Rivals and TV Windows:
Texas Southern at Michigan State (2014-15) and Notre Dame at Howard (2021-22).
`seed_series.BUY_GAMES` tags whatever id it is given; the "Key Games only" of
the first round was which games he was asked about, not a rule. Separately, 244 games carry
only networks outside `NET_PRIORITY`; they still display, because the primary
network falls back to the first one listed.

**An override re-files a game; an EXTRA only files it.** `window-overrides.json`
replaces a game's windows, and the header follows them. `window-extras.json`
(2026-09-11) adds a window the game is FILTERED under -- and counted toward
Marquee -- while the card is still drawn from the windows the rules gave it.
Penn State at Michigan State, Black Friday 2023 on NBC at 7:30pm, is the one
case: he wants it under NBC Saturday Night without it reading or colouring
like one. Harvest decides the header from `card_slots` BEFORE the extras join
`slots`; do it the other way round and the card changes.

**Conference membership is AS OF THE SEASON, which bites the Black Friday
rule.** Narrowing Black Friday to "FOX/CBS/NBC with a Big Ten team" drops the
2023 Oregon-Oregon State game, because Oregon was still Pac-12 that year and
only joined the Big Ten in 2024 -- and that is the very game he had asked about
a round earlier. Flagged to him rather than quietly exempted. 30 games -> 10.

**`HIDDEN_WINDOWS` hides a filter OPTION, not the games.** ABC Saturday
(football) and ABC Weekend, ESPN Saturday, Big Monday and Super Tuesday
(basketball) are out of the TV Window dropdown, but the games keep their
window and still appear under "All TV Windows" -- 202 football, and 71 / 59 /
77 for ESPN Saturday, Big Monday and Super Tuesday.

**A game with no window needs explicit admission to the TV Windows view.**
Championship AND Black Friday games carry no window, so both need
`|| g.title || g.bfri` in the view filter and in the Marquee exemption. Black
Friday games were harvested correctly but unreachable on the page until that
was added -- the data was right and the view was wrong, which is the hard kind
to spot.

**Two navigation axes, not one.** TAB is the sport, VIEW is the collection.
Switching sport must clear EVERY filter (CFB and CBB share no game types or TV
windows, so a leftover value empties the list and the page looks broken rather
than empty-by-choice); switching view clears only game type and TV window,
because year, team and tag still apply.

## Validation

There is no selftest yet — **worth writing before this is trusted.** What it
should cover, based on what actually broke: the sponsor-name matching across
all five seasons, the CBB week-walk not dropping games at boundaries, the
near-black colour rule, the conference-at-the-time assumption, and a structural
check of the built page (balanced tags, every `getElementById` present in the
HTML). The last one already runs ad hoc and catches real breakage; note that
`settings` and `sheet` look unused because they are reached through `show()`.

## The Detroit headers, and two more reasons to keep a Red Wings game

**2026-11-08**, from four notes of his.

**A DETROIT HEADER COLOURS ITSELF.** A playoff game reads white
(`var(--ink)`) and an NBA Cup game gold (`#d4af37`); everything else keeps the
muted grey. The two are deliberately unalike -- the Cup is played in November
and is not the playoffs, which is why the Playoffs filter steps around it.
`detTone` sits in FRONT of `stageColor`, whose golds and blues are the college
stages; a Detroit game never has one, so nothing is overruled. The Lions' date
is pinned to the muted grey by a rule of its own, which would have left a grey
date inside a white header -- but no Detroit card renders `.hdate` at all (the
date goes into the header text), so the override written for it was dropped
again the same day rather than left sitting unreachable.

**TWO MORE REASONS TO KEEP A REGULAR-SEASON GAME** (`pro_extra`), where
national TV used to be the only one:

- `rules.PRO_RIVALS` -- every Red Wings meeting with **Chicago or Colorado
  from 2013-14 on**, whatever network carried it. National TV was catching
  barely one a season out of the five or six played. 58 games now, two against
  each per season, except 2020-21: that was the realigned COVID division, so
  it reads 8 Chicago and 0 Colorado, which is what was played.
- `rules.PRO_EXPANSION` -- the **first win** over an expansion team. Two have
  arrived inside any of these archives, both the Red Wings': Vegas 2017-18 and
  Seattle 2021-22. Detroit beat Vegas 6-3 on 2017-10-13, their first ever
  meeting, and Seattle 4-3 on 2021-12-01, also their first. The `beaten` set
  is per TEAM, not per season, and the caller walks seasons in order and games
  by date -- that ordering is the whole mechanism, so do not reorder it. His
  call: no chip on these two, so the card says nothing about why it is there.
