# Changelog

Newest first. One entry for each session or change: what was done and why.

## 2026-12-22 · Corta Vento: "Ultra Leve"

- "Ultra Level" was a typing error of the old site; Pedro confirmed "Ultra Leve" on 22 Dec 2026. One word in `index.html`, and its TODO comment is gone.

## 2026-12-22 · the shared pipeline (restructure step P12)

- The shared pipeline of `apcanario/toolkit` v0.26.1, by `template/adopt.py`: template answers, guard (`scripts/guard/`, `gate.yml`, `guard.yml`), gate, board, profile. It replaces the SessionStart hook of step D4.
- New `tools/check.py` and `requirements.txt`: the old check needed a server started by hand. It starts its own, checks parse, links and a clean load, then runs `tools/motion-test.py`. It writes no file, so the screenshots are no longer rewritten by the check.
- Board: the five "Open TODOs" of `AGENTS.md` are items in `backlog/`, all waiting for Pedro. The list stays in `AGENTS.md` as their detail.
- No change to any page, image or served asset.
- Ruling: `archive/**` runs no check (frozen, no page reads it); no nightly run (the gate runs everything); no release (a site without versions).
- Not done: `guard/ruleset.sh` after the merge. The greps, the Nu validator and Lighthouse of `AGENTS.md` are still manual.
