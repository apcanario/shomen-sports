---
id: 06-menu-behind-page
type: code
size: S
state: done
blocked_by: []
touches: index.html
needs_pedro: May the menu and the top bar be repaired? The bar then stays at the top while the page scrolls, on each screen.
place: C-cloud
model: sonnet
done_when: at 390 px a tap on each link of the open menu goes there, and the bar stays at the top after a scroll
claim:
closed: 2026-12-24
---

# The phone menu opens behind the page
On a phone a tap on Menu stops the page and shows nothing: the menu lies behind it. The top bar scrolls away. One CSS line is the cause. Faults 1 and 2 of docs/plans/sport-1/faults.md.

## For Pedro
Device: phone
App: Claude, a new session on shomen-sports
Button: Send
Paste:
```
Repair faults 1 and 2 of docs/plans/sport-1/faults.md. The bar stays at the top.
```
You see: a pull request on GitHub with pictures of the open menu
Minutes: 2
