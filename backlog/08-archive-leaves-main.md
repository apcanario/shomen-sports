---
id: 08-archive-leaves-main
type: code
size: S
state: done
blocked_by: []
touches: archive/, AGENTS.md, README.md
needs_pedro: Yes or no to the plan docs/plans/sport-1/archive.md?
place: C-cloud
model: sonnet
done_when: archive-check.py says WHOLE for commit 55c5966 of main, and main has no archive/
claim:
closed: 2026-12-25
---

# archive/ leaves main and stays whole in the history
The plan with its test is docs/plans/sport-1/archive.md. It makes the folder and the deploy smaller, not a clone. Nothing breaks without it.

Pedro, 25 December 2026: "Take them offline". The files stay at commit 55c5966 in the history of main; no extra branch was made.

## For Pedro
Device: phone
App: Claude, a new session on shomen-sports
Button: Send
Paste:
```
archive/: yes. Do docs/plans/sport-1/archive.md, part 4.
```
You see: a pull request on GitHub, and a branch archive-2026-12-24
Minutes: 5
