# Changelog

Newest first. One entry for each session or change: what was done and why.

## 2026-12-30 · the Minto Pyramid Principle (row MP-1)

MP-1 · 2026-12-30 · 13:41 to 13:42 UTC · 1 min

`AGENTS.md` has one rule more: all text for Pedro follows the Minto Pyramid Principle.

## 2026-12-27 · the privacy page in Portuguese (board item 15)

Pedro, 27 December 2026: "Approve the Portuguese text with the email sentence".

- `privacy.html` stands in the Portuguese words of item 15, with the sentence that says what an email brings. The page is now in one language, that of the site.
- `tools/check.py` holds the new words in place of the English ones.
- Below 380 px the title is smaller: "Privacidade" was 36 px too wide for a phone of 320 px.

## 2026-12-27 · the promise on data and AI (row PV-11)

PV-11 · 2026-12-27 · 21:03 to 21:23 UTC · 20 min

Pedro, 27 December 2026: "add the privacy promise to the sites too".

- `privacy.html` is new: the words that he approved, in their order, with the date. It has the bar, the headings and the foot of the site, no script, and its fonts are the files in `assets/fonts/`.
- The foot of `index.html` leads to it: "Privacidade", the fifth link. From 768 to 1199 px the foot has two rows now, because five links do not fit beside the address, and from 720 to 767 px it is stacked as on a phone. On a phone the page is 44 px longer, on a tablet 74 px shorter.
- `<meta name="tdm-reservation" content="1">` stands in the head of both pages, and `sitemap.xml` names the new page.
- **What the site asks of others**: nothing. GitHub Pages serves it (`server: GitHub.com`; `www` is a name for `apcanario.github.io`). There is no form, account, analytics, cookie, storage or script of others. Instagram and the mail address are links: they do something only after a tap.
- `tools/check.py` holds the words, the link and the mark, reads the links of both pages, loads both at 320, 390, 1024, 1280 and 1440 px, looks if the words and the link are on the screen, and is red when one asks another server. Eight planted faults were found.
- `tools/front/record/meant.txt`: 1524 lines, sorted by kind and read. They are the new link, the new rows of the foot, and what follows from the height of the page.
- `tools/front/plants.py`: the plant "a word of the foot is broken" puts the old row of the foot back too. The narrow column in which the word broke, at 720 to 740 px, is gone, so the missing rule alone breaks nothing.
- Ruling: the words stand in English in a Portuguese site. Item 15 waits for his yes to the Portuguese text. Cost if wrong: one text.
- New items: 15, 16 (the `www` address goes on to the bare one), 17 (the three old variants are served without the mark).

## 2026-12-26 · The shared library is the newest one

`ui/take.py` of `apcanario/toolkit` at `1b80b05`, then `tools/inline-assets.py`. The six changes repair cases that a visitor meets rarely: a control shows its real value after Back, and Escape with an open drawer closes only the drawer. The page looks the same.

## 2026-12-25 · archive/ leaves main (row SPORT-4)

Board item 08. Pedro, 25 December 2026: "Take them offline". The way of `docs/plans/sport-1/archive.md`.

- The folder `archive/` (692 files, 234.2 MB) is out of `main`. After the merge its addresses on the site, `/archive/phase-1/` to `/archive/phase-4/`, answer "not found".
- **Each file is still there**: commit `55c596624c32a49a8d625bce559248855405baf2` of `main`. The test read all 692 back from a fresh clone and says WHOLE. It is now `tools/archive-check.py`.
- **The live site is the same to the byte**: `index.html`, `assets/`, `lib/`, `sitemap.xml`, `robots.txt`, `CNAME` and every other `.html` file have the git hash that they had. No page, script, sitemap or test points into the folder.
- `AGENTS.md`: a new phase notes a commit or a tag, and copies nothing. `README.md` and a comment in `tools/check.py` say the same.
- Items 01 and 05 are closed. 01: Pedro keeps the text of Compromisso ("Yes, keep it"). 05: he approved the list of Santiago word for word on 24 December, with FNK-P in its lines. Item 04 is parked ("Not now"). Item 03 stays open.
- Ruling: no branch `archive-2026-12-24`, which the plan wanted as a second name for the commit. This row may push to one branch only, and the commit is in the history of `main`. Cost if wrong: one `git push` of that commit to a branch.
- Ruling: the TODO comments of 01 and 05 stay in `index.html`, because no byte of the page may change here. Item 14 takes them out. Cost if wrong: two lines.

## 2026-12-25 · the record of the page is new (row SPORT-3)

- `tools/front.py write` from `8105fa5`, which is `main` after pull request 18: 145 states, 94 cases. `meant.txt` is empty. No case is drawn again from the old commit any more; before, ten were.
- `tools/front/still.js`: the proof waits until a smooth scroll that the page asked for has arrived. On a slow machine the scroll began late, the page was read before it moved, and the photo of the tile under the pointer was told as zoomed: three lines, and the first check of pull request 19 was red. With a scroll that begins 120 ms late, 40 lines of 39 cases differed, and now 3, all in the case "products: fast". The cause of those 3 is not proved: the test makes the calls late, and a browser only the motion.
- No change to the page.

## 2026-12-25 · the products and the gallery run on the shared library (row SPORT-3)

- `tiles` and `gallery` come from `apcanario/toolkit` at `82ddcaf`, with `choice` and `sheet` at the same commit. The site's own two parts are deleted. The look, the words and the CSS of the site did not change.
- **The proof** (`tools/front.py`, old page against new): no difference in 145 states and 94 cases at 360, 390, 768 and 1440 px, keys and focus too. `meant.txt` is empty.
- **Three things a visitor can meet, each the repair of a fault.** Escape held down in the whole gallery, or in the menu, closes that and not the product behind it too. The focus is not lost when a product takes the place of the one that held it. On a slow line, when the file of a small picture takes longer than 0.6 s, the old picture came back under the new words. Now the place is empty until the new one is there. Pictures and all numbers: `docs/plans/sport-3/README.md`.
- The page is 2.8 kB heavier (gzip, 1.8 %), because `core.js` of the library grew. No request more, and no difference in time that can be told on a slow line.
- `tools/front/still.js`: time stands still while a picture that the page changes is on its way. Before, the test gave its file no time, and only a timer of the old part hid that. The old page gives the same words with it.
- `tools/motion-test.py`: four new checks at each width: a slow line (two), Escape held down, the focus of another product. Three of them are red on the old page. `tools/parts-test.py` runs on the files of the library: the test of the 0.6 s timer is now three (late, there, never comes). `tools/front/plants.py`: five faults have the new text of the parts, one is new.
- Not taken: `drawer` for the menu, `contents` for the mark in the bar, `disclosure` for "Ler mais". The same README has the reason and the change that the library needs.
- Ruling: the empty place stays, and no sign of waiting is drawn: that is a new look. Cost if wrong: one line of CSS on `[data-changing]`.
- Ruling: no copy in `archive/`: no new phase.

## 2026-12-24 · the record of the page is new, and the hero case waits (row SPORT-3)

- `tools/front.py write` from `3534e09`, which is `main` after pull request 16: the new results and the new order of the athletes. `meant.txt` is empty.
- `tools/front/cases.py`: the case "hero: the picture follows the page and the mouse" waits for the event of its scroll to 0. Before, 13 of 60 runs on a busy machine told something else, and one such result in the list of pull request 15 made its first check red. Now 0 of 60.
- No change to the page.

## 2026-12-24 · the results of Leonor and Santiago, and the order of the athletes (row SPORT-3)

Board items 11 and 12. Pedro approved both lists word for word, and asked for the order, on 24 December 2026.

- Leonor Gonçalves has seven results in a new order. New: 3rd at the World Championship and 2nd at the European Championship. Youth League and national titles go from 7x to 8x. The line of the 5th place at the World Championship is out.
- Santiago Gonçalves has a new first line, `1x` Campeão Nacional FNK-P. The seven other lines stay, in their order.
- The order is Leonor 01, André 02, Santiago 03, Martim 04. The whole row moved. Red and blue still alternate: Santiago is red now, Martim blue. `AGENTS.md` says the same.
- The counters say 07 and 08. `tools/motion-test.py` and `AGENTS.md` expect 22 results and not 20.
- `tools/front/record/meant.txt` holds the differences: the words of the rows, their order, colour and height, and what follows from it. All that stands below moves down, and the progress line and the slow shapes stand at another point, because the page is longer.
- Looked at on 390 and 1366 px: no word leaves its box, and no line breaks badly.
- Not changed: the open question of the federation in Santiago's row (board item 05).

## 2026-12-24 · the record of the page is new (row SPORT-2)

- `tools/front.py write` from `c82f715`, the head of pull request 13, which is in `main`: 145 states, 94 cases. `meant.txt` is empty. The check takes about three minutes again and not five.
- No change to the page.

## 2026-12-24 · equal squares, and the buttons on the first screen of a laptop (row SPORT-2)

Board items 09 and 10, as Pedro chose: A and A.

- The small pictures of a product and of its whole gallery are equal squares. They show from a fifth of their height, so that an athlete keeps the head.
- On a low, wide screen the title of the hero is as large as lets the buttons stand on the first screen: 117 px and not 123 at 1366 by 657, 119 and not 130 at 1440 by 789, 98 and not 115 at 1280 by 600. At 1440 by 900, 1920 by 1080, on a tablet that stands and on a phone that stands it is as before. On a phone that is turned the hero is lower too; at 568 by 320 the buttons still come after a short scroll.
- `tools/front.py`: the size of a layer in an element that stands in a text line is not told, because Chromium 153 and 159 measure it in two ways; and a red check names each kind of difference with its count.
- Two new cases or lines of cases, three planted faults, pictures in `docs/screenshots/sport-2b/`. The record is of `main` after SPORT-2.
- `portfolio/notes.md` has its line of SPORT-2, which was missing.
- Ruling: an older browser that does not know `svh` keeps the large title. Cost if wrong: one more line of CSS.

## 2026-12-24 · the eleven faults of the page repaired (restructure run, row SPORT-2)

A worker session of the restructure run. Board items 06 and 07.

- **The record is new**, from `main` at `0c01634`. New cases and states show each fault on the old page first: the menu used by taps down the page, a phone that is turned, the links of the foot, the height of each control for a finger, the width of the page from 320 to 1280 px, the page down at the athletes. Each repair has a planted fault with its number.
- **What a visitor meets now**, fault by fault: the second table of `docs/plans/sport-1/faults.md`. The large ones: on a phone the menu opens over the page, and the top bar stays at the top at each width.
- Found on the way and repaired: on a tablet of 720 to 768 px the page was up to 39 px too wide, by the same line as fault 3; on a phone of 344 px and less some headings left their box; a phone that was turned with the menu open stood still with no button to close it.
- **A fresh reader used the whole page** on a phone and with the keyboard and found nine more, 12 to 20 of the same list, all repaired. The large one: on a laptop the hero cut off "Ver produtos", and nobody could scroll to it.
- `tiles.js` (the site's own part for the toolkit): the last panel stays until the fold of its place has ended. Contract, guide and three tests go with it.
- No word of the site changed. The first small picture of each product has the name that the large one had.
- `tools/front.py` says the same thing in each run on a busy machine too: it waits for the fonts and for the old place after Back, an ended animation is let go before a picture (before, the open menu was drawn half faded), and the page does not hear that the browser makes its window small for a picture. The case of Back and Reload no longer tells what came into view on the way: that is chance, and the cases of "start" tell it. It tells if the place is kept (within 12 px) and not the pixel: the browser itself puts it back some pixels off, each version at another moment. The plant runner counts a lost line of a picture state too.
- Ruling: the short glitch of the shapes when a scroll begins is repaired and not asked, because the motion table of `AGENTS.md` promises it. Cost if wrong: one rule, `.fx.is-scrolling`.
- Ruling: at 374 px and less, and from 720 to 899 px, the photo of the two statements is 64 px wide, so that the longest word stays in its box. Cost if wrong: two lines of CSS.
- Ruling: the hero grows when its words need more height. It was a fixed height that cut them. How the first screen of a laptop shall look is board item 10. Cost if wrong: one line of CSS.
- Ruling: no copy in `archive/`: no new phase.

## 2026-12-24 · the products and the pictures on shared parts (restructure run, row SPORT-1)

A worker session of the restructure run. No row of the backlog: the run's direct instruction.

- **The proof first**, before any change: `tools/front.py`, in Python because the repo has no npm. 139 states of the page at 360, 390, 768 and 1440 px (picture, words, the names for a screen reader, 465 computed values of each element) and 67 cases of what a visitor does (products, pictures, gallery, "Ler mais", menu, keys, Back, links to a product, less motion, no script; each file, font and link counted; no request to another host). Time stands still in it, so two runs are equal. The record is of `0722cd5`. 50 planted faults, all found (42 of them before any change). It takes about 160 s and runs in `tools/check.py`.
- It found eleven faults of today's page. They are named in `docs/plans/sport-1/faults.md` and not repaired. The large one: on a phone the menu opens behind the page.
- **The shared library** (`lib/`, from `apcanario/toolkit` at `9514fb4`, with its lock): the gallery is the part `sheet`, the small pictures are the part `choice`. The old code went in the same commit. The page stays one file: `tools/inline-assets.py` puts each part into it, and `--check` (in `tools/check.py`) is red when the page, a file or the lock differ. No new request.
- **The site's own parts**, in the form of the library, in `docs/plans/sport-1/lib/`: `tiles` (a tile opens its product in one place under all tiles) and `gallery` (a small picture comes into the large place), each with contract, markup, guide and two examples. The page runs on them. `tools/parts-test.py` holds what the contracts promise. The conductor of the run brings them into the toolkit; then they move to `lib/`.
- **What a visitor meets that is not as before.** Nothing in a picture, a box, a colour or a text. The rest is in `tools/front/record/meant.txt`, line by line:
  - Keys: the small pictures of a product are one group. Tab stops one time at it, and the arrow keys, Home and End choose a picture. Before, each was a stop of its own, and an arrow key did nothing.
  - Focus: Tab stays in the open gallery and goes round. Before, it left to the bar of the browser.
  - A screen reader hears which small picture is chosen, that they are one of several, and that "Ver galeria completa" opens a dialog.
  - A press of the mouse that begins in the gallery and ends beside it does not close it any more.
  - Two small pictures tapped within .8 s: the second one counts, and its fade has its whole length. Before, the timer of the first one cut it.
- **Not taken**, each with its reason: `disclosure` for "Ler mais": its button stands under the text, and a native `details` has it first; it would need `display` and `::details-content` on `details`, so in an older browser the button would jump. A trial in Chromium moved the button by 18 px. `pager`: the page has no control for the next product, and a new one would change the look. The address `#p-<id>`: four lines, and the library never changes the address. The menu, the reveals and the glitch: the look of this page.
- Ruling: the parts go into the page and are not loaded as files, because the page is one file by design and a slow network would leave dead tiles. Cost if wrong: one function of `tools/inline-assets.py`.
- Ruling: the products open from about 2021 on (Safari 15, Chrome 90, Firefox 90), and all of it, with the lit tile and the page that stands behind the gallery, needs Safari 15.6, Chrome 105, Firefox 121. Read from the features that the parts use, not tried. Before, an older browser opened the products too. Cost if wrong: the parts in an older form of JavaScript.
- Ruling: no copy in `archive/` for this change. The rule is for a new phase, and nothing here changes what the page shows. `main` at `0722cd5` is the page before. Cost if wrong: one `git archive`.

## 2026-12-23 · the shared pipeline kept in line: toolkit v0.27.0, v0.28.0 and v0.28.1

- Guard of `apcanario/toolkit` v0.27.0, v0.28.0 and v0.28.1, by `guard/update-all.sh`: only the files that the toolkit owns. v0.28.0 lets the check `gate` run on several machines; v0.28.1 gives each download a time limit and a second server.
- The newest project template, by `copier update`.
- No file of the product changed. Written after the merges, from the git history.

## 2026-12-22 · Corta Vento: "Ultra Leve"

- "Ultra Level" was a typing error of the old site; Pedro confirmed "Ultra Leve" on 22 Dec 2026. One word in `index.html`, and its TODO comment is gone.

## 2026-12-22 · the shared pipeline (restructure step P12)

- The shared pipeline of `apcanario/toolkit` v0.26.1, by `template/adopt.py`: template answers, guard (`scripts/guard/`, `gate.yml`, `guard.yml`), gate, board, profile. It replaces the SessionStart hook of step D4.
- New `tools/check.py` and `requirements.txt`: the old check needed a server started by hand. It starts its own, checks parse, links and a clean load, then runs `tools/motion-test.py`. It writes no file, so the screenshots are no longer rewritten by the check.
- Board: the five "Open TODOs" of `AGENTS.md` are items in `backlog/`, all waiting for Pedro. The list stays in `AGENTS.md` as their detail.
- No change to any page, image or served asset.
- Ruling: `archive/**` runs no check (frozen, no page reads it); no nightly run (the gate runs everything); no release (a site without versions).
- Not done: `guard/ruleset.sh` after the merge. The greps, the Nu validator and Lighthouse of `AGENTS.md` are still manual.
