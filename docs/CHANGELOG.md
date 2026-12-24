# Changelog

Newest first. One entry for each session or change: what was done and why.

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
