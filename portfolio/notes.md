# Notes for the case study

One dated line per thing worth telling, with a pointer to a commit or a file.

- 2026-12-24: before any change the page got a record: 139 states at four widths and 67 things that a visitor does, with time held still (`tools/front.py`, `tools/front/record/`). 50 planted faults, all found (`tools/front/plants.py`).
- 2026-12-24: the record found eleven faults that nobody had seen, one of them large: on a phone the menu opens behind the page. One CSS line of the ambient shapes had cancelled the bar (`docs/plans/sport-1/faults.md`).
- 2026-12-24: the gallery and the small pictures moved to the shared behaviour library, inside the one file of the page and with no new request. No picture, box, colour or text differs; arrow keys and a held focus are new (`docs/CHANGELOG.md`, `tools/front/record/meant.txt`).
- 2026-12-24: the page gave two parts back, each with contract, guide and tests: tiles that open in one place, and a gallery (`docs/plans/sport-1/lib/`).
- 2026-12-24: twenty faults repaired without one changed word, each first shown red on the old page, then planted again to test the test: 83 planted faults, all found. A fresh reader of the whole page found the largest one: on most laptops the first screen cut off "Ver produtos", and nobody could scroll to it (`docs/plans/sport-1/faults.md`, `docs/screenshots/sport-2/`).
- 2026-12-24: the 234 MB of `archive/` weigh nothing in git: 692 files, 211 different ones, and each one is in the history a second time (`docs/plans/sport-1/archive.md`).
- 2026-12-25: the two parts that the page gave to the shared library came back better, and the page dropped its own copies. 145 states and 94 cases equal; the three changes that a visitor can meet repair faults, the first a wrong picture on a slow line (`docs/plans/sport-3/README.md`).
- 2026-12-25: 692 files (234 MB) left the public site and no byte of the live page changed; a test reads each one back from the history (`tools/archive-check.py`, `docs/CHANGELOG.md`).
