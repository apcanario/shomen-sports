---
id: 04-pending-athlete-row
type: data
size: S
state: waiting
blocked_by:
touches: index.html
needs_pedro:
place: C-cloud
model: sonnet
done_when: the row is in index.html with photo and results, and the athlete counters are updated
claim:
waits_for: shomen-sports: a word from Pedro that he wants the row, with the photo and the results
---

# Add the pending athlete row
The steps are in AGENTS.md, How to add or edit an athlete.

Pedro, 25 December 2026: "Not now". Parked: nobody asks him again.

## For Pedro
Device: phone
App: Claude, a new session on shomen-sports
Button: Send
Paste:
```
Here are the results for the pending athlete row: ... (attach the photo)
```
You see: a pull request on GitHub with the change
Minutes: 10
