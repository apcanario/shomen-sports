---
id: 03-athlete-handles
type: data
size: S
state: waiting
blocked_by:
touches: index.html
needs_pedro: What are the correct Instagram handles for the athletes marked TODO in index.html?
place: C-cloud
model: sonnet
done_when: each handle in index.html is confirmed or left out, and its TODO comment is gone
claim:
---

# Athlete Instagram handles
Two are missing and one differs between two sources. The detail is in AGENTS.md, Open TODOs.

## For Pedro
Device: phone
App: Claude, a new session on shomen-sports
Button: Send
Paste:
```
Handles (athlete row number and handle): ...
```
You see: a pull request on GitHub with the change
Minutes: 5
