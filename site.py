"""Build the Games History app into docs/, which GitHub Pages serves.

A static GitHub Pages PWA. Four tabs -- Michigan, College, Rivals and Detroit
-- each with its own views; the games ride along in docs/games.json, which
harvest.py writes, so the page calls nothing at run time but tags.json.

His hand tags live in tags.json IN THE REPO. The app only READS it: the tag
sheet and the GitHub write-back behind it came out on 2026-09-14, so git is
the only way that file changes now. The REPO and TAGS_PATH settings the
write-back needed went with it on 2026-12-20, unused since.

The daily build (.github/workflows/daily.yml) runs harvest, colors and this
file twice a day and commits docs/ back.
"""
import json
import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "output")
# GitHub Pages serves this folder directly from the default branch, which is
# why the daily build's last step is a commit of docs/ rather than a deploy.
SITE = os.path.join(HERE, "docs")

# The manual tags tags.json carries: DETAILS shown on a row, deliberately not
# filter options (his call 2026-09-09). "Big Noon Kickoff" is FOX's pregame
# SHOW being on site, not the noon kickoff window itself (that is the TV window
# "FOX Big Noon"). The app no longer offers them for editing -- the tag sheet
# came out 2026-09-14 -- so git is the only way that file changes now.

CSS = """
:root{
  --slab:"Roboto Slab",Rockwell,Georgia,serif;
  --bg:#121414; --card:#1c1f20; --ink:#fffff7; --muted:#a3a9ab;
  --line:#343839; --rank:#6ab4e3; --accent:#f8ee58; --ok:#7fb98a;
  /* Michigan's official maize and blue, for the TABS only: a deliberate
     exception to the Deep Winter palette (his call 2026-12-29) */
  --maize:#ffcb05; --mblue:#00274c;
}
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--bg);color:var(--ink);
  font-family:"Google Sans",system-ui,-apple-system,"Segoe UI",sans-serif;
  font-size:14.2px;line-height:1.53;
  /* its default 1 is far narrower than its 0, so every figure is fixed-width */
  font-variant-numeric:tabular-nums;-webkit-font-smoothing:antialiased;
  overscroll-behavior-y:none}
.wrap{max-width:1180px;margin:0 auto;padding:0 14px 90px}

/* h1 and the count share a baseline, so both need the SAME line-height --
   otherwise flex computes the baseline off different boxes and the count
   rides low against the title. */
header{display:flex;align-items:baseline;gap:9px;padding:18px 0 10px}
h1{font-family:var(--slab);font-size:20.8px;margin:0;letter-spacing:-.2px;font-weight:700;line-height:1.2}
.count{color:var(--muted);font-size:12.8px;font-variant-numeric:tabular-nums;
  line-height:1.2;white-space:nowrap;min-width:0}
/* THE SEASON LINE STACKS ON A PHONE (his calls 2026-09-29, 2026-09-30): one
   part a line, the bars that separated them gone with the single line, and
   the RECORDS dropped -- they were what pushed the line over its width and
   the title onto a second row. The title never wraps now either.
   The SEEDS go with the records (his call 2026-10-12): .sseed wraps the whole
   parenthetical with .srec inside it, so this one rule drops both and the
   rounds and names stay. */
@media (max-width:700px){
  .count .spart{display:block}
  .count .ssep,.count .srec,.count .sseed,.count .sdrop{display:none}
}
/* THE DETROIT TAB IS TWO LINES AT EVERY WIDTH (his call 2026-10-12): what his
   team did, then who won the league. Its parenthetical is written out twice,
   long and short, because a phone drops the seed and the record out of the
   middle of it and the commas left behind read badly. */
.count .sline{display:block}
.count .sshort{display:none}
@media (max-width:700px){
  .count .sfull{display:none}
  .count .sshort{display:inline}
}
h1{white-space:nowrap}
.iconbtn,.spacer{flex-shrink:0}
@media (max-width:480px){header{gap:7px}}
.count .srole{opacity:.72}
.spacer{flex:1}
.iconbtn{background:none;border:1px solid var(--line);color:var(--muted);
  border-radius:7px;padding:4px 9px;font:inherit;font-size:12.3px;cursor:pointer;
  white-space:nowrap}
.iconbtn:hover{color:var(--ink);border-color:#4a5052}
.iconbtn:focus-visible{outline:2px solid var(--rank);outline-offset:2px}

nav{position:sticky;top:0;z-index:6;background:var(--bg);display:flex;gap:2px;
  border-bottom:1px solid var(--line);margin-bottom:10px}
nav button{flex:1;background:none;border:0;border-bottom:2px solid transparent;
  color:var(--muted);font:inherit;font-size:13.7px;font-weight:600;
  padding:9px 4px;cursor:pointer}
nav button[aria-selected="true"]{color:var(--ink);border-bottom-color:var(--maize)}
nav button:focus-visible{outline:2px solid var(--rank);outline-offset:-2px}

/* the two populations within a sport -- a segmented control, not more tabs,
   so the sport stays put while he switches which view of it he is reading */
.viewbar{display:inline-flex;gap:0;margin:0 0 12px;border:1px solid var(--line);
  border-radius:8px;overflow:hidden;background:var(--card)}
.viewbar button{background:none;border:0;color:var(--muted);font:inherit;
  font-size:12.8px;font-weight:600;padding:6px 16px;cursor:pointer}
.viewbar button[aria-selected="true"]{background:var(--mblue);color:#fffff7}
/* five views on Detroit (2026-09-18): no name breaks in two, and on a phone
   the buttons tighten up so the row fits */
.viewbar button{white-space:nowrap}
@media (max-width:480px){.viewbar button{padding:6px 10px;font-size:12.3px}}
/* ...and SEVEN on College (2026-10-15) do not fit on a phone however tight
   they are: 491px of buttons in a 410px window pushed the whole PAGE sideways,
   the bar being inline-flex with its overflow hidden. It wraps instead, which
   keeps every name readable -- "Cornell HKY" has nowhere to go if it cannot.
   Desktop is untouched: one row, as before. */
@media (max-width:620px){
  .viewbar{display:flex;flex-wrap:wrap}
  .viewbar button{flex:1 1 auto}
}
.viewbar button:focus-visible{outline:2px solid var(--rank);outline-offset:-2px}

.filters{display:flex;flex-wrap:wrap;gap:6px;margin:0 0 12px}
.f{border:1px solid var(--line);background:var(--card);color:var(--muted);
  border-radius:999px;padding:3px 11px;font:inherit;font-size:12.3px;
  cursor:pointer;white-space:nowrap}
.f[aria-pressed="true"]{background:#244798;border-color:#244798;color:#fffff7}
.f:focus-visible{outline:2px solid var(--rank);outline-offset:2px}
.fgroup{display:flex;flex-wrap:wrap;gap:6px;align-items:center}
.fsel{background:var(--card);border:1px solid var(--line);color:var(--ink);
  border-radius:999px;padding:5px 10px;font:inherit;font-size:12.3px;
  max-width:210px;cursor:pointer}
.fsel:focus-visible{outline:2px solid var(--rank);outline-offset:2px}
.flabel{font-size:10.4px;text-transform:uppercase;letter-spacing:.07em;
  color:var(--muted);font-weight:700;margin-right:2px}
/* the quick-action group carries no label, so it must not keep the gap */
.flabel:empty{margin-right:0}

/* one column on a phone, two from 900px -- the gap replaces the row margin */
#list{display:grid;grid-template-columns:1fr;gap:8px;align-content:start}
@media (min-width:900px){#list{grid-template-columns:1fr 1fr;gap:9px}}
/* Three across once there is room for it. The card gives up width in the
   places that were padding rather than content: the gutter to the meta
   column, the card's own side padding, and the meta column's floor. */
@media (min-width:1240px){
  #list{grid-template-columns:repeat(3,1fr);gap:9px}
  #list .row{--px:11px;column-gap:10px}
  #list .meta{min-width:72px;padding-left:10px}
}
#list .empty{grid-column:1/-1}

.row{display:grid;background:var(--card);border:1px solid var(--line);
  border-radius:9px;--px:13px;padding:10px var(--px);
  grid-template-columns:1fr auto;
  /* meta occupies ONLY the teams row, so its two rows can be made to match
     the two team lines exactly. Spanning the header row too put it 64px out. */
  grid-template-areas:"sport sport" "teams meta" "tags tags";
  /* align-content:start is what makes the meta column line up. A card is
     stretched to the height of the tallest card beside it, and the default
     align-content:stretch spreads that slack across ALL THREE tracks -- so
     the teams row grew ~10px taller than the team lines and meta's 1fr/1fr
     split no longer matched them. Sending the slack to the bottom instead
     keeps every track at its content height. */
  column-gap:14px;align-items:start;align-content:start}
/* week + date, where the sport label used to be */
/* The header row carries the slot label at the left and the DATE at the
   right, where it lines up with the network and time in the column below. */
.sport{grid-area:sport;display:flex;align-items:baseline;
  justify-content:space-between;gap:10px;
  font-size:12.3px;font-weight:400;letter-spacing:.015em;
  text-transform:uppercase;color:var(--muted);margin-bottom:5px}
.hdate{flex:none;font-size:12.3px;font-weight:400;letter-spacing:0;
  text-transform:none;color:var(--muted);font-variant-numeric:tabular-nums}
/* the week takes the header's colour, tinted or plain -- no orange of its own
   (his call: an untinted header should read entirely plain) */
.teams{grid-area:teams;display:flex;flex-direction:column;gap:3px}
.tl{display:grid;grid-template-columns:22px 20px 1fr auto;align-items:center;
  gap:8px;padding:2px 6px 2px 7px;margin-left:-7px;border-radius:5px}
/* THE WINNER'S REAL COLOUR (his calls 2026-12-30), fading out along the line;
   Michigan's maize runs the whole way, its navy type needing it behind it */
.tl.won{background:linear-gradient(90deg,var(--winwash) 30%,var(--card))}
.tl.won.flat{background:var(--winwash)}
/* restated on every coloured surface: inherited type keeps the BODY's white,
   and colourVars' navy never reaches it (found on Michigan's maize) */
.tl.won,.row.rwash,.row.mwash,.row.wfade{color:var(--ink)}
/* a Rivals loss that matters fills the whole card (his call 2026-09-17), as
   does a win he shades on a one-team card. It runs into the team's SECOND
   colour at the bottom right (his call 2026-12-31): tilted, so the header stays
   on the first, and so it is never taken for an ordinary win's straight fade.
   fitFades in app.js reads this same angle and start, and moves the start */
.row.rwash,.row.mich.mwash{background:linear-gradient(150deg,
  var(--winwash) var(--from,68%),var(--second,var(--winwash)) var(--to,100%))}
.row.rwash .tl.won,.row.rfade .tl.won{background:transparent}
/* a white edge round Notre Dame's navy where it did not win (his pick 2027-01-01) */
.crest.edged{filter:drop-shadow(.8px 0 0 #fffff7) drop-shadow(-.8px 0 0 #fffff7)
  drop-shadow(0 .8px 0 #fffff7) drop-shadow(0 -.8px 0 #fffff7)}
/* ...and a dark one round a rival's white logo on Michigan's maize (2027-01-01) */
.crest.inked{filter:drop-shadow(.7px 0 0 #101c18) drop-shadow(-.7px 0 0 #101c18)
  drop-shadow(0 .7px 0 #101c18) drop-shadow(0 -.7px 0 #101c18)}
/* a ranked rival's loss on Rivals: the Michigan tab's ordinary win, on a card of two
   teams (his call 2026-12-31) */
.row.rfade{background:linear-gradient(90deg,var(--winwash) 8%,var(--card) 64%);color:var(--ink)}
/* A coloured border marks a result he wants to see: Michigan won (maize), or a
   rival lost (the colour of whoever beat them). A full maize box was too loud,
   so the winner's line keeps its own colour and only the frame carries the flag.
   TWO PIXELS (his call 2026-12-30, down from three): one pixel vanished once
   cards were filled with real team colours. It is an OUTLINE drawn inward, so a framed card is the
   same size as its neighbour and nothing inside it moves. A LOSS keeps the
   original single pixel (his call the same night): its card is dark, so the
   thin line still shows, and a defeat should not shout.
   Both colours are computed per row in app.js -- do NOT hardcode maize here,
   which is exactly the bug that made every border look like a Michigan win. */
.row.celebrate{border-color:var(--celeb,#ffcb05)}
.row.celebrate:not(.mloss,.dsh,.mich.dimmed){border-color:transparent;
  background-origin:border-box;
  outline:2px solid var(--celeb,#ffcb05);outline-offset:-2px}
.row.celebrate:hover{filter:brightness(1.12)}
/* ONLY A WIN HE MARKED HAS AN EDGE on the college tabs (his call 2027-01-01): a filled
   or faded card without a border drops the slim line, so the borders stand out. The
   pixel stays, clear, and nothing moves. */
.row.mich.mv:is(.mwash,.wfade):not(.celebrate),.row:is(.rwash,.rfade):not(.celebrate){
  border-color:transparent;background-origin:border-box}
/* a Michigan loss on the other views: dashed, never mistaken for a grey
   winner. The Michigan view keeps a plain frame (his calls 2026-09-11) */
.row.celebrate.mloss{border-style:dashed}
/* ...and on COMBINED a rival winning a conference title reads the same way
   (his call 2026-10-14). `mloss` cannot say it: Michigan is not in the game */
.row.celebrate.dsh{border-style:dashed}
/* a rival won, or Michigan lost: both team lines go italic */
/* a rival won, or Michigan lost: the WINNER's name is struck through -- no
   italics anywhere any more (his call 2026-09-11) */
/* only a team that beat MICHIGAN is struck through (his call 2026-09-12) --
   a rival beating anyone else still greys the rankings, but is not struck */
.row.struck .tl.won .nm,.row.mich.dimmed .mn{font-style:normal;
  text-decoration:line-through;text-decoration-thickness:1.5px}
.crest{width:21px;height:21px;object-fit:contain;display:block}
/* the ranking is CENTRED in its column (his call 2026-09-11), so a one-digit
   ranking sits under the middle of a two-digit one rather than hard right */
/* a rank or a seed is WHITE on the college tabs (his call 2027-01-01), blue on Detroit's */
.row:not(.mich-nfl,.mich-nhl,.mich-nba,.mich-mlb){--rank:#fffff7}
.rk{color:var(--rank);font-size:11.4px;font-weight:600;
  font-variant-numeric:tabular-nums;text-align:center}
.rk:not(:empty)::before{content:"#"}
/* the ranking lines up on its VISUAL MIDDLE with the name (his call
   2026-09-11, after trying the shared baseline) -- .tl centres every cell */
/* rankings: yellow on an upset (Sports Daily's accent); grey when Michigan
   lost or Ohio State / Michigan State / Notre Dame won */
/* an upset marks the BEATEN team's number alone (his call 2027-01-01). A one-team card
   prints only the opponent's, and there an upset means Michigan or Cornell beat it */
.row.rk-upset .tl:not(.won) .rk,.row.mich.rk-upset .rk{color:var(--accent)}
.row.rk-grey .rk{color:var(--muted)}
/* the CFP and the NCAA Tournament say "NO. 3" (his calls 2026-09-11). Every
   card shares the 44px rank column, so names start in one place and the last
   digit of "#10" and "NO. 11" line up; a playoff seed holds two digits' width,
   so "NO." never moves and "NO. 2" just leaves room after the number */
/* A postseason seed reads in front of the name, in the ranking's colours. Its
   box is the width of the rank column it replaces, with the digits right
   aligned and the column itself dropped -- so both names on a card start
   together, and in the same place as on every non-postseason card. */
.rkin{color:var(--rank);font-size:11.4px;font-weight:600;
  font-variant-numeric:tabular-nums;
  display:inline-block;min-width:20px;text-align:right;margin-right:8px}
.row.rk-no .rk{display:none}
/* a conference-tournament card's poll ranking, after the name (2026-09-16) */
.rkaft{margin-left:6px;font-size:11px;font-weight:400;color:var(--muted);
  /* its own box, so a struck-through name does not strike the ranking after
     it (his call 2026-09-18) */
  display:inline-block;text-decoration:none}
.row.rk-no .tl{grid-template-columns:22px minmax(0,1fr) auto}
/* In the Michigan view the seed is just another character in the line (his
   call 2026-09-11): the name size, no box, no padding -- "vs. 4 ALABAMA". The
   other views keep the fixed, right-aligned box, which is what lines their two
   stacked names up. */
.row.mich .rkin{display:inline;min-width:0;margin-right:0;font-size:inherit;
  text-align:inherit}
.row.rk-upset .tl:not(.won) .rkin,.row.mich.rk-upset .rkin{color:var(--accent)}
.row.rk-grey .rkin{color:var(--muted)}
/* one line, always: a name too long for it is tightened by fitNames in app.js,
   and the ellipsis is only the last resort (his call 2026-12-31) */
.nm{font-size:14.6px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
/* fitNames pins the name's line height in px; the small type inside keeps its own */
.nm .rkin,.nm .rkaft{line-height:1.53}
.tl.won .nm{font-weight:600}
/* a rival win carries no bold (his calls 2026-09-12, widened to every CFB and
   CBB view 2026-10-02) -- these views are a record of what was on, not a
   scoreboard of their results. One that beat Michigan is struck through as
   well: line, no weight. */
.row.flatwin .tl.won .nm{font-weight:400}
/* ...and BOTH teams' scores lose their bold on the same cards (his call
   2026-09-12): every rival win and every Michigan loss, not just the losses. */
.row.flatwin .sc{font-weight:400}
/* CAVALIERS AGAINST PISTONS: not even the seeds bold (his call 2026-09-18) */
.row.nobold *{font-weight:400!important}
/* overtime: the winning score is underlined, instead of an OT chip */
.row.ot .tl.won .sc{text-decoration:underline;text-underline-offset:3px;
  text-decoration-thickness:2px}
.tl:not(.won) .nm,.tl:not(.won) .sc{color:var(--loser,#a9afb0)}
.sc{font-size:14.6px;font-variant-numeric:tabular-nums;font-weight:600;
  min-width:30px;text-align:right}
/* just the kickoff time now -- the network moved back to the bottom left */
/* Network on the away team's line, time on the home team's. Same row count
   and gap as .tl, so the two columns line up exactly. */
/* Two rows against the two team lines: network on the away line, time on the
   home line. The date is NOT here -- it sits in the header row above, which is
   the only way it can align with the header. */
.meta{grid-area:meta;padding-left:14px;border-left:1px solid var(--line);
  min-width:92px;align-self:stretch;display:grid;grid-template-rows:1fr 1fr;gap:3px}
.mrow{display:flex;align-items:center;justify-content:flex-end;
  font-size:12.3px;color:var(--ink);font-variant-numeric:tabular-nums}
.tags{grid-area:tags;display:flex;flex-wrap:wrap;gap:5px;margin-top:9px;
  align-items:center}
.tags:empty{display:none}
.tag{font-size:10.9px;border-radius:4px;padding:2px 7px;letter-spacing:.02em;
  border:1px solid transparent;white-space:nowrap}
/* TV window chips carry the network's own colour: FOX yellow, CBS a lighter
   blue, NBC grey, ABC a darker blue. Anything else (ESPN, Peacock) keeps the
   default slate. */
.t-slot{background:#232f3a;border-color:#31414f;color:#a9c6dd}
.t-slot.n-fox{background:#3a3218;border-color:#584a1d;color:#e8c766}
.t-slot.n-cbs{background:#1b3340;border-color:#2b4d61;color:#8fc9e4}
.t-slot.n-nbc{background:#282c2d;border-color:#3d4244;color:#c3c8c9}
.t-slot.n-abc{background:#1b2440;border-color:#2b3860;color:#93a9dc}
.t-slot.n-espn{background:#3a1d1f;border-color:#5a2c2f;color:#e69a9a}
/* conference championship / event name / neutral-site location -- BLUE,
   his call 2026-09-09 (it was purple) */
.t-champ{background:#1b2a40;border-color:#2c4265;color:#9dbde8}
.t-mine{background:#1f2e28;border-color:#2f4539;color:#9ecab0}
.t-mine.g-yellow{background:#3a3218;border-color:#584a1d;color:#e8c766}
.t-mine.g-red{background:#3a1d1f;border-color:#5a2c2f;color:#e69a9a}
.t-mine.g-grey{background:#282c2d;border-color:#3d4244;color:#c3c8c9}
.t-grey{background:#282c2d;border-color:#3d4244;color:#c3c8c9}
/* MICHIGAN view (trial, 2026-09-11): the header (TV details after a bar unless
   a window label fills it; stage cards put the day beside the date), one
   opponent line -- a colour stripe from the crest through the rating, then the
   score and Michigan's rank in uniform-coloured boxes -- and one chip row */
.row.mich{grid-template-columns:1fr;grid-template-areas:"sport" "teams" "tags"}
.row.mich .sport{flex-wrap:wrap;row-gap:2px;justify-content:flex-start}
/* THE HEADER BAND (his call 2026-12-31): a special win on the Michigan tab fills
   its header strip, inside the 2px border if it has one. Every header on that tab
   sits 3px higher, so a banded one lines up with its neighbours; the space comes
   back below it, and nothing under the header moves. The strip runs 1px UNDER the
   border, or a hairline of card colour shows between them on a scaled screen. */
.row.mich.mv .sport{margin-top:-3px;margin-bottom:8px}
.row.mich.hb .sport{margin:-10px calc(0px - var(--px)) 5px;
  padding:7px var(--px) 3px;border-radius:8px 8px 0 0;
  background:var(--band)}
/* with no edge the strip runs to the very side of the card, which has NO border line,
   clear or not: a browser rounds a border to whole screen pixels but not a margin, and on
   a phone the strip stuck out past the card by the difference (his catch 2027-01-01). The
   pixel is padding instead, so nothing moves. */
.row:is(.mv,.rv).hb:not(.celebrate){border-width:0;padding:11px calc(var(--px) + 1px)}
.row.rv.hb:not(.rwash,.rfade){box-shadow:inset 0 0 0 1px var(--line)}
.row.mich.mv.hb:not(.celebrate) .sport{margin:-11px calc(-1px - var(--px)) 5px;
  padding:8px calc(var(--px) + 1px) 3px;border-radius:9px 9px 0 0}
.row.mich.hb .sport,.row.mich.hb .sport *,.row.rv.hb .sport,.row.rv.hb .sport *{color:var(--bandink)!important}
/* RIVALS has the same band, where a border used to name the event (2027-01-01). No card
   there has a border, so the strip always runs to the very edge. */
.row.rv .sport{margin-top:-3px;margin-bottom:8px}
.row.rv.hb .sport{margin:-11px calc(-1px - var(--px)) 5px;
  padding:8px calc(var(--px) + 1px) 3px;border-radius:9px 9px 0 0;background:var(--band)}
.row.mich.trophy .sport,.row.mich.trophy .sport *{font-weight:700}
/* TWO COLOURS, HALF EACH, for a maize win that is also a CFP, NCAA or
   early-season tournament game. The type changes colour where the band does, so
   it is drawn as a second gradient clipped to the letters, at the point where
   white and navy read equally well on the blend. A browser without that keeps the
   event's band alone. fitSplits in app.js moves the change to a letter's edge. */
@supports (background-clip:text) or (-webkit-background-clip:text){
.row.mich.hb2 .sport{
  background:linear-gradient(90deg,var(--bandink) var(--sw,48.4%),var(--bandink2) var(--sw,48.4%)),
    linear-gradient(90deg,var(--band) 42%,var(--band2) 58%);
  -webkit-background-clip:text,border-box;background-clip:text,border-box}
.row.mich.hb2 .sport,.row.mich.hb2 .sport *{color:transparent!important}
}
/* the date is piped onto the end of the header rather than pinned to the right
   edge (his call 2026-09-11), so it takes the header style: same size, same
   colour, uppercase, same letter-spacing. Tabular figures stay. */
.row.mich .hdate{text-transform:uppercase;letter-spacing:.015em;padding-right:0;
  color:inherit}
.row.mich .mnum{text-transform:none}
/* THE LIONS' header is a TV Windows header (his call 2026-09-18): the date
   pinned to the far right in its own quieter style */
.row.mich.mich-nfl .sport{justify-content:space-between;flex-wrap:nowrap}
.row.mich.mich-nfl .hdate{text-transform:none;letter-spacing:0;color:var(--muted)}
/* an NFL playoff opponent's seed sits bare in the rank column -- no "#" */
.row.mich.mich-nfl .rk::before,.row.mich.mich-nhl .rk::before,
.row.mich.mich-nba .rk::before,.row.mich.mich-mlb .rk::before{content:none}
/* ...and an NFL playoff LOSS greys the opponent's seed (his call 2026-09-18) */
.row.mich.dimmed .nseed{color:var(--muted)}
.row.mich .mrk2{color:var(--ink)}
.row.mich.ncaaloss .mrk2,.row.mich.ncaaloss .rk,.row.mich.ncaaloss .rn,.row.mich.ncaaloss .rkin{color:var(--muted)}
/* THE BANDED CARD: the opponent's colour runs the whole line, through the
   score, which sits on it bare. The Tigers' regular season (his call
   2026-09-18) and, since 2026-09-27, every Cornell hockey card -- he colours
   no score box there, so a win is the band and nothing else carries one. */
.row.mich.band .tl.won{border-radius:5px;margin-left:-7px;
  padding-left:7px;padding-right:0}
/* THE SCORE KEEPS THE PLAYOFF BOX'S GEOMETRY (his catch 2026-09-27), only
   without its colour: the same width, the same padding, the same centred
   figures and the same weight. Shrinking the box to the text is what pushed
   these numbers right of the playoff ones -- a number now lands in exactly
   the spot it would land in on a playoff card. */
.row.mich.band .tl .sc.mbox{background:transparent!important;color:var(--ink)!important;
  box-shadow:none!important}
/* ...and a LOSS reads like a playoff loss too: grey rather than white */
.row.mich.band .tl:not(.won) .sc.mbox{color:var(--muted)!important}
/* NBC's chip stands out a little more on the Lions' cards */
.row.mich.mich-nfl .t-slot.n-nbc{background:#3b3b44;border-color:#63636e;color:#ecece6}
/* the day beside a stage card's date goes up in capitals (his call) */
.row.mich .hdow{text-transform:uppercase}
/* the champion caret never takes the strikethrough (his call): an
   inline-block is not decorated by its ancestor */
.row.mich .mcaret{margin-left:1px;font-style:normal;font-weight:600;
  display:inline-block;text-decoration:none}
.row.mich .tl{grid-template-columns:minmax(0,1fr) auto;column-gap:6px;
  padding:0;margin-left:0;background:none}
/* the stripe: crest, a rank column that holds exactly "NO. 16" (35.4px
   measured in the old Source Sans 3), then the name and rating. It stops before the
   boxes (his call). */
/* ONE HEIGHT, 26px, for the stripe and both boxes (his call 2026-09-11), so
   the score lines up with the highlight top and bottom. The stripe carries no
   vertical padding: with border-box the 26px is all content, and the tallest
   thing in it (the name line, 22.5px) still centres with room. */
/* The RANK and the RATING sit on the name's baseline (his call 2026-09-13),
   so the bottoms line up rather than the middles -- the smaller type then
   reads as sitting under the name rather than floating beside it. The crest
   has no baseline, so it keeps to the centre. */
.row.mich .mstripe{display:grid;grid-template-columns:22px 20px minmax(0,1fr);
  column-gap:7px;align-items:baseline;align-content:center;min-width:0;
  height:26px;padding:0 6px 0 7px;margin-left:-7px;border-radius:5px}
.row.mich .mstripe .crest{align-self:center}
/* a game not played yet: this line alone wears the colour (his call 2026-12-31) */
.row.mich .tl.bar .mstripe{background:linear-gradient(90deg,var(--winwash) 30%,var(--card))}
.row.mich .tl.bar.flat .mstripe{background:var(--winwash)}
/* ...and on a one-team card the fade is the CARD's, header and footer with it */
.row.mich.wfade{background:linear-gradient(90deg,var(--winwash) 12%,var(--card) 78%)}
/* the Michigan tab's goes dark sooner (his pick "B", 2026-12-31) */
.row.mich.mv.wfade{background:linear-gradient(90deg,var(--winwash) 8%,var(--card) 64%)}
/* a win OVER Michigan (Cornell's) keeps its maize to the edge, for the navy */
.row.mich.wfade.flat{background:var(--winwash)}
/* name then rating: the name shortens first, the rating stays whole */
/* every piece of the team line centres against the name (his call
   2026-09-11): the rating, the seed, the rank */
.row.mich .nm.mnm{display:flex;align-items:baseline;min-width:0}
.row.mich .mn{overflow:hidden;text-overflow:ellipsis;white-space:nowrap;min-width:0}
.row.mich .mfin{flex:none;margin-left:6px;font-size:11.3px;font-weight:400;
  color:var(--muted);font-style:normal}
/* the score (jersey) and Michigan's rank (pants): one height, one type size;
   the accessories colour is the text (inline styles) */
/* both boxes are sized for their widest reading (his call 2026-09-11): the
   score for 121-108, the rank for a hash and two digits (#25 measured 39px,
   which stretched a 2ch box). Tabular figures make 1ch a
   digit, so the widths hold whatever the numbers are. */
.row.mich .sc.mbox,.row.mich .mrank{display:inline-flex;align-items:center;
  justify-content:center;box-sizing:border-box;height:26px;padding:0 8px;
  border-radius:4px;font-size:13.3px;font-weight:400;
  font-variant-numeric:tabular-nums;white-space:nowrap}
.row.mich .sc.mbox{min-width:calc(7.2ch + 16px)}
/* THE LIONS' TWO SCORE BOXES (his call 2026-10-29): his team's figure and the
   opponent's, each taking its own pair of colours from his Lions tab. They
   travel as ONE grid child, `.tl` being a two-column grid -- a third child
   would drop to a row of its own. Each is sized for two digits, which covers
   every NFL score the archive holds, and the pair comes out no wider than the
   single box it replaces. */
.row.mich .sc2{display:inline-flex;align-items:center;gap:4px}
/* AN OVERTIME GAME UNDERLINES THE WINNER'S BOX ALONE (his call 2026-10-29).
   `.row.ot .tl.won .sc` above reaches every score inside the winning line,
   which on this pair is both of them; the box that won carries `u` instead,
   and every other box in the pair gives the decoration up. `:not(.u)` keeps
   the two rules off each other rather than fighting on specificity. */
.row.ot .tl.won .sc2 .sc:not(.u){text-decoration:none}
.row.mich.mich-nfl .sc.mbox.half{min-width:calc(2.4ch + 16px)}
/* an unplayed game: the box keeps its size so the card does not jump, but
   carries no colour and no number (his call 2026-09-12) */
/* football never reaches three digits, so its score box is narrower */
.row.mich.mich-cfb .sc.mbox{min-width:calc(5.4ch + 16px)}
/* hockey: overtime, a shootout or a tie underlines the score, and a shootout
   reads "2-2 (SO)" -- so its boxes are sized for that */
.row.mich .sc.mbox.u{text-decoration:underline;text-underline-offset:3px}
/* a loss score is italic (his call 2026-09-17) */
.row.mich .sc.mbox.l,.row.mich .mrank.l{font-style:italic}
/* a regular-season win as #1 UNDERLINES the number -- bold widened the box
   (his calls 2026-09-18) */
.row.mich .mrank.b{text-decoration:underline;text-underline-offset:3px}
.row.mich.mich-chk .sc.mbox,.row.mich.mich-chk .mrank{min-width:calc(8.4ch + 16px)}
/* no background here any more (his call 2026-09-13): an unfilled box is
   painted grey inline, so a game with no uniform cannot inherit maize */
.row.mich .mrank{min-width:calc(7.2ch + 16px)}
.row.mich.mich-cfb .mrank{min-width:calc(5.4ch + 16px)}
/* the detail row reads like the header -- plain grey text, no chips (his call
   2026-09-11): finish, location, event, series, shows, his Big Ten note */
/* the third row: his details at the left, Michigan's rank box at the right,
   under the score and the same width as it (his call 2026-09-11) */
.row.mich .tags.mdets{display:grid;grid-template-columns:minmax(0,1fr) auto;
  gap:6px;align-items:center;font-size:12.3px;font-weight:400;letter-spacing:.05em;
  text-transform:none;color:var(--muted);margin-top:5px}
/* HE WAS THERE (his call 2026-09-13): a maize asterisk under the crest, on
   the third row, grey when Michigan lost. Absolutely placed so it cannot
   disturb the detail text or the rank box beside it. */
.row.mich .tags.mdets{position:relative}
.row.mich .mstar{position:absolute;left:0;top:50%;transform:translateY(-50%);
  width:22px;text-align:center;color:var(--maize);font-weight:700;font-size:15.1px;
  line-height:1}
.row.mich.dimmed .mstar{color:#8a8a92}
/* a hockey series card: the team's own rank, under the opponent's rank column
   (22px crest + 7px gap = 29px in, 20px wide) */
/* ...ON the footer's baseline. A flat -50% leaves the digits a third of a
   pixel high and the pixel he once asked for overshot by more than one, which
   is what he saw on Cornell (his catch 2026-09-27); this lands them level. */
.row.mich .mrk2{position:absolute;left:29px;top:50%;
  transform:translateY(calc(-50% + 0.3px));
  width:20px;text-align:center;font-size:11.4px;font-weight:600;
  letter-spacing:normal;font-variant-numeric:tabular-nums;line-height:inherit}
/* ...the SAME TYPE as the opponent's rank above it (12.5px, none of the
   footer's letter-spacing), on the footer's line height so the two share a
   baseline (his catches 2026-09-17: it sat low, then read wide) */
.row.mich .mdl{display:flex;flex-wrap:wrap;gap:7px;align-items:center;
  min-width:0;padding-left:57px}
/* both boxes finish at the card content edge (his call 2026-09-11): the team
   line keeps the base padding, so it is zeroed here for the score to reach it */
.row.mich .tags.mdets{padding-right:0}
/* the height a record box gives it, held when there is no box: a hockey card
   without one was 7px shorter than the rest (his catch 2026-12-31). Michigan tab
   only: Cornell and Detroit are even without it */
.row.mich.mv:not(.cu) .tags.mdets{min-height:26px}
/* the separator reads like the header's own bar */
.row.mich .msep{color:var(--muted)}
/* ...and it reads in the footer's own grey, never maize (his call
   2026-09-23) */
/* a preseason tournament LOSS: the grey frame goes dashed (his call
   2026-09-13), so a win and a loss in the same tournament read apart */
.row.mich.predash{border-style:dashed}
/* a bye / postseason tile: one card slot, slim on a phone. It carries a FILL
   (his call 2026-09-14) -- outlined alone it read as a hole punched in a
   three-across desktop row. One step above the card, so the row reads as three
   solid blocks and the bye is still the quietest of them. */
.mgap{display:flex;align-items:center;justify-content:center;min-height:38px;
  padding:6px 10px;background:#25292a;
  border:1px solid var(--line);border-radius:9px;color:var(--ink);
  font-size:12.3px;font-weight:500;letter-spacing:.05em;text-transform:uppercase}
/* ...and its TEXT wears its tournament's colour, the border left alone (his
   call 2026-09-14). NCAA blue manages only 2.5:1 on #25292a, so that one is
   lightened until it reads; the other two clear 4:1 as they are. */
.mgap.g-b1g{color:#0088ce}
.mgap.g-ncaa{color:#4d9ae0}
.mgap.g-cfp{color:#c28c19}
.row.mich .mm .nm{font-size:11.8px;color:var(--muted);font-style:normal}
.row.mdense .meta{grid-template-rows:1fr;min-width:0}
/* Dense: network over time, small, inside one team line -- side by side they
   took 40px from the opponent name on a phone */
.t-uni{background:#282c2d;border-color:#3d4244;color:#d6d6d1}
.t-uni i{display:inline-block;width:9px;height:9px;border-radius:2px;
  margin-right:5px;vertical-align:-1px;box-shadow:0 0 0 1px #55555c}

.empty{color:var(--muted);text-align:center;padding:44px 10px;font-size:13.7px}
.daterow{display:flex;gap:8px;align-items:center;flex-wrap:wrap;margin:0 0 12px}
.daterow input{background:var(--card);border:1px solid var(--line);
  color:var(--ink);border-radius:7px;padding:5px 9px;font:inherit;font-size:13.2px}
.daterow input:focus-visible{outline:2px solid var(--rank);outline-offset:1px}
.go{background:#244798;border:1px solid #244798;color:#fffff7;border-radius:7px;
  padding:5px 14px;font:inherit;font-size:13.2px;font-weight:600;cursor:pointer}
.inarch{color:var(--ok);font-size:10.9px;font-weight:700;letter-spacing:.05em}

.toast{position:fixed;left:50%;transform:translateX(-50%);bottom:74px;z-index:30;
  background:#2b3a2e;border:1px solid #3d5442;color:#c8e6cf;padding:8px 16px;
  border-radius:8px;font-size:13.2px;display:none}
.toast.on{display:block}
.toast.bad{background:#3a2a28;border-color:#54413d;color:#e6cdc8}

@media (max-width:560px){
  /* the phone keeps the two columns -- the meta side is only ~90px wide and
     stacking it would lose the away/home alignment that is the point of it */
  .row{column-gap:10px}
  .meta{min-width:78px;padding-left:10px}
  h1{font-size:18.9px}
}
/* the narrowest phones only: room for the season line beside the title */
@media (max-width:380px){h1{font-size:16.4px}.clong{display:none}}
/* ...and keeps the long names whole */
@media (max-width:400px){.nm{letter-spacing:-.015em}}
@media (prefers-reduced-motion:reduce){*{transition:none!important}}
"""

BODY = """
<div class="wrap">
<header>
  <h1>Games History</h1>
  <span class="count" id="count"></span>
  <span class="spacer"></span>
  <button class="iconbtn" id="clearbtn">Clear<span class="clong"> Filters</span></button>
</header>

<nav>
  <button data-top="michigan" aria-selected="true">Michigan</button>
  <button data-top="college" aria-selected="false">College</button>
  <button data-top="rivals" aria-selected="false">Rivals</button>
  <button data-top="detroit" aria-selected="false">Detroit</button>
</nav>

<div class="viewbar" id="viewbar"></div>

<div class="filters" id="filters"></div>
<div id="list"></div>
</div>

<div class="toast" id="toast"></div>
"""

MANIFEST = {
    "name": "Games History", "short_name": "Games",
    "start_url": ".", "scope": ".", "display": "standalone",
    "background_color": "#121414", "theme_color": "#121414",
    # One entry per purpose, and different files: "any" is shown as it is, so it
    # has rounded corners (his call: no pointy squares), while "maskable" fills
    # the square for Android to crop to the launcher's own shape.
    "icons": [
        {"src": "%s-%d.png" % (stem, n), "sizes": "%dx%d" % (n, n),
         "type": "image/png", "purpose": purpose}
        for n in (192, 512)
        for stem, purpose in (("icon", "any"), ("maskable", "maskable"))
    ],
}

# Bump on every build so a redeploy cannot be served from the old cache --
# GitHub Pages sends index.html with max-age=600.
SW = """
const CACHE="games-history-__BUILD__";
// Only the shell is pre-cached. The data files carry ?v=<build> and are cached
// at runtime, so a rebuild always misses and refetches -- pre-caching them by
// bare name is what served a stale games.json after a rebuild.
const ASSETS=["./","./index.html","./manifest.webmanifest"];
self.addEventListener("install",e=>{
  self.skipWaiting();
  e.waitUntil(caches.open(CACHE).then(c=>c.addAll(
    ASSETS.map(u=>new Request(u,{cache:"reload"})))).catch(()=>{}));
});
self.addEventListener("activate",e=>{
  e.waitUntil(caches.keys().then(ks=>Promise.all(
    ks.filter(k=>k!==CACHE).map(k=>caches.delete(k)))).then(()=>
      self.clients.claim()));
});
self.addEventListener("fetch",e=>{
  const u=new URL(e.request.url);
  // tags.json is shared state and ESPN is live: never serve either from cache
  if(u.pathname.endsWith("tags.json")||u.host!==location.host) return;
  if(e.request.mode==="navigate"){
    e.respondWith(fetch(e.request,{cache:"no-store"})
      .catch(()=>caches.match("./index.html")));
    return;
  }
  e.respondWith(caches.match(e.request).then(r=>r||fetch(e.request)));
});
"""


ICON_FILES = ("favicon-32.png", "icon-180.png", "icon-192.png", "icon-512.png",
              "maskable-192.png", "maskable-512.png")


def crest_urls(teams):
    """Which of ESPN's two crest variants reads on a dark page, measured per
    team by logos.py -- the naive /500/ -> /500-dark/ swap turns some crests
    into flat white silhouettes."""
    import requests
    import logos
    session = requests.Session()
    out = {}
    for tid in teams:
        try:
            url, _why = logos.choose(
                "https://a.espncdn.com/i/teamlogos/ncaa/500-dark/%s.png" % tid,
                "https://a.espncdn.com/i/teamlogos/ncaa/500/%s.png" % tid,
                session)
            out[tid] = url
        except Exception:
            out[tid] = "https://a.espncdn.com/i/teamlogos/ncaa/500/%s.png" % tid
    return out


def build():
    import time
    data = json.load(open(os.path.join(OUT, "games.json"), encoding="utf-8"))
    os.makedirs(SITE, exist_ok=True)

    crests_path = os.path.join(OUT, "crests.json")
    if os.path.exists(crests_path):
        crests = json.load(open(crests_path, encoding="utf-8"))
    else:
        crests = {}
    missing = [t for t in data["teams"] if t not in crests]
    # ...and his own answer wins over anything measured, for a school ESPN has
    # no crest for at all (2026-09-28)
    import rules
    stale = {k: v for k, v in rules.CREST_OVERRIDES.items() if crests.get(k) != v}
    if missing or stale:
        if missing:
            print("measuring %d crests..." % len(missing))
            crests.update(crest_urls(missing))
        crests.update(rules.CREST_OVERRIDES)
        json.dump(crests, open(crests_path, "w", encoding="utf-8"),
                  separators=(",", ":"), sort_keys=True)

    stamp = time.strftime("%Y%m%d-%H%M%S")
    js = (open(os.path.join(HERE, "app.js"), encoding="utf-8").read()
          .replace("__BUILD__", stamp))
    html = ("<!doctype html>\n<html lang=\"en\">\n<head>\n"
            "<meta charset=\"utf-8\">\n"
            "<meta name=\"viewport\" content=\"width=device-width,"
            "initial-scale=1,viewport-fit=cover\">\n"
            "<title>Games History</title>\n"
            "<meta name=\"theme-color\" content=\"#121414\">\n"
            "<link rel=\"manifest\" href=\"manifest.webmanifest\">\n"
            # without an explicit icon link the browser asks for /favicon.ico,
            # 404s, and the tab shows a blank globe -- the manifest covers only
            # the INSTALLED icon
            # ...and its own file, never one the manifest names: sharing one is
            # what stopped Android shaping the Sports Daily icon
            "<link rel=\"icon\" type=\"image/png\" sizes=\"32x32\" "
            "href=\"favicon-32.png\">\n"
            "<link rel=\"apple-touch-icon\" href=\"icon-180.png\">\n"
            "<link rel=\"preconnect\" href=\"https://fonts.googleapis.com\">\n"
            "<link rel=\"preconnect\" href=\"https://fonts.gstatic.com\" "
            "crossorigin>\n"
            "<link rel=\"stylesheet\" href=\"https://fonts.googleapis.com/"
            "css2?family=Google+Sans:wght@400;500;600;700"
            "&family=Roboto+Slab:wght@700&display=swap\">\n"
            "<style>%s</style>\n</head>\n<body>%s\n"
            "<script src=\"app.js?v=%s\"></script>\n</body>\n</html>\n"
            % (CSS, BODY, stamp))

    open(os.path.join(SITE, "index.html"), "w", encoding="utf-8").write(html)
    open(os.path.join(SITE, "app.js"), "w", encoding="utf-8").write(js)
    open(os.path.join(SITE, "sw.js"), "w", encoding="utf-8").write(
        SW.replace("__BUILD__", stamp))
    json.dump(MANIFEST, open(os.path.join(SITE, "manifest.webmanifest"), "w",
                             encoding="utf-8"), indent=1)
    for name in ("games.json", "colors.json", "crests.json", "wincrests.json"):
        shutil.copyfile(os.path.join(OUT, name), os.path.join(SITE, name))
    # docs/tags.json is the shared state the APP writes, and docs/ is now the
    # repo folder itself -- so this file is its own source. Seed it once and
    # never touch it again, or a rebuild would wipe every tag.
    tags_out = os.path.join(SITE, "tags.json")
    if not os.path.exists(tags_out):
        open(tags_out, "w", encoding="utf-8").write("{}\n")
    # drawn once and committed: neither the build nor his machine has an image
    # library. art/icon.svg is the drawing the PNGs were made from
    for name in ICON_FILES:
        shutil.copyfile(os.path.join(HERE, "art", name), os.path.join(SITE, name))

    total = sum(os.path.getsize(os.path.join(SITE, f))
                for f in os.listdir(SITE))
    print("docs/  %d games, %d teams, %.0f KB total"
          % (len(data["games"]), len(data["teams"]), total / 1024))
    print("  build stamp %s" % stamp)


if __name__ == "__main__":
    build()
