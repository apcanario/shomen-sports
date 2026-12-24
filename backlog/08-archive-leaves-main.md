---
id: 08-archive-leaves-main
type: code
size: S
state: waiting
blocked_by:
touches: archive/, AGENTS.md, README.md
needs_pedro: Yes or no to the plan docs/plans/sport-1/archive.md?
place: C-cloud
model: sonnet
done_when: archive-check.py says WHOLE for the branch, and main has no archive/
claim:
---

# archive/ leaves main and stays whole on a branch
The plan with its test is docs/plans/sport-1/archive.md. It makes the folder and the deploy smaller, not a clone. Nothing breaks without it.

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
