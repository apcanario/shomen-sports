# A plan for `archive/`

2026-12-24, row SPORT-1. **Done on 2026-12-25 (row SPORT-4): Pedro answered "Take them offline".** One difference: no branch `archive-2026-12-24` was made (part 4, steps 1 and 3). The files are at commit `55c596624c32a49a8d625bce559248855405baf2` of `main`, and the test read them from there. The test is now `tools/archive-check.py`. The text below is the plan as it was. The numbers are of `main` at `0722cd5`.

## 1. What is in it

| Folder | Files | MB | It is |
|---|---|---|---|
| `archive/phase-1` | 156 | 35.6 | content and layout, three pages |
| `archive/phase-2` | 173 | 53.7 | the brand system, several pages |
| `archive/phase-3` | 172 | 62.1 | one page, products in dialogs |
| `archive/phase-4` | 191 | 82.9 | one page, products in their place |
| all | 692 | 234.2 | |

- Each folder is a whole copy of the repo of its day: page, pictures, screenshots, tools, notes.
- **It holds only 211 different files.** 653 of the 692 are byte for byte a file that `main` has today outside `archive/` (233.1 MB of the 234.2).
- **No byte is only there.** Each of the 211 was at some commit a file outside `archive/`: the git history of `main` holds all of them a second time.

## 2. What the live page needs from it

Nothing. `index.html` names no file of `archive/`, and no tool reads one. `tools/check.py` parses its `.json` and `.py` files, because it takes all tracked files. Two rules name it: `AGENTS.md` ("Phases and the archive rule") and `docs` in `.agent/gate.toml`.

One thing would change for the public: GitHub Pages serves the whole root, so `/archive/phase-1/` to `/archive/phase-4/` have addresses today. After the move they answer 404. No page links to them.

## 3. What the move gains, and what not

- The files of `main`: from 321 MB to 87 MB. So a fresh checkout and each deploy of the site are smaller.
- **A clone does not get smaller.** Git keeps equal files one time: the whole store is 96 MB with the archive, and it would be 96 MB without it. The gain is the working folder and the deploy, not the history.
- Of the 87 MB that stay, 58.5 are `docs/screenshots/`. That is the larger lever for the deploy, and it is another decision.

## 4. The way, if Pedro says yes

The way of `apcanario/wado-ryu`, branch `archive-2026-12-23`. One pull request, about half an hour.

1. A branch `archive-2026-12-24` at the newest commit of `main`. It is never merged and never deleted. It is a second name for a commit that is in the history of `main`, so two things would have to go wrong to lose a file.
2. The test, from a fresh clone:
   ```
   git fetch origin main archive-2026-12-24
   python3 docs/plans/sport-1/archive-check.py origin/archive-2026-12-24 origin/main
   ```
   It must say WHOLE. It compares each file by hash, reads each one back from the branch and works its hash out again, and looks that each file that the old pages name is beside them. Tried on this branch: 692 files, 211 different ones, all read back, 468 names lead to a file.
3. Pedro protects the branch on GitHub (Settings, Rules: no deletion, no force push). Before the next step.
4. The pull request takes `archive/` out of `main`. In the same one: `AGENTS.md` (the archive rule: "a branch or a tag for each phase" in place of "a copy in `archive/phase-N/`"; the file map), `README.md`, `tools/archive-check.py` out of this folder, a changelog entry that names the branch and its commit.
5. Before the merge, the test again, against the commit of `main` before the pull request. After the merge, `python3 tools/check.py`.
6. To look at an old phase: `git worktree add ../phase-2 origin/archive-2026-12-24`, then open `archive/phase-2/index.html` there.

**Back again:** `git revert` of the merge, or `git checkout origin/archive-2026-12-24 -- archive`.

## 5. What must not happen

- No rewrite of the history and no new repo: today it is the second place where the files are.
- `.agent/gate.toml` stays as it is: `archive/**` in `docs` does no harm when the folder is gone.
- The rule "copy everything before a new phase" ends in the same pull request. If it stays, the next phase brings the weight back.

## 6. Recommendation

Do it, but it is not urgent: nothing breaks today, and a clone does not get faster. Do it before Phase 6, because by the rule of today the next copy adds about 87 MB of files.
