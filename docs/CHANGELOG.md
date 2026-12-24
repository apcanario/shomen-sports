# Changelog

Newest first. One entry for each session or change: what was done and why.

## 2026-12-24 · the products and the pictures on shared parts (restructure run, row SPORT-1)

A worker session of the restructure run. No row of the backlog: the run's direct instruction.

- **The proof first**, before any change: `tools/front.py`, in Python because the repo has no npm. 139 states of the page at 360, 390, 768 and 1440 px (picture, words, the names for a screen reader, 465 computed values of each element) and 67 cases of what a visitor does (products, pictures, gallery, "Ler mais", menu, keys, Back, links to a product, less motion, no script; each file, font and link counted; no request to another host). Time stands still in it, so two runs are equal. The record is of `0722cd5`. 42 planted faults, all found. It takes 155 s and runs in `tools/check.py`.
- It found eleven faults of today's page. They are named in `docs/plans/sport-1/faults.md` and not repaired. The large one: on a phone the menu opens behind the page.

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
