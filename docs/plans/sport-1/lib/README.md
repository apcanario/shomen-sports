# Two parts for `ui/lib/` of apcanario/toolkit

`tiles.js` and `gallery.js` go to `ui/lib/`, the files of `parts/` to `ui/lib/parts/`. The page of this repo runs on them: `tools/inline-assets.py` puts them in, and its `--check` finds a difference.

- `tiles`: one app and the WAI-ARIA pattern disclosure. `gallery`: one app; the toolkit's plan has "thumbnails" from a second one.
- `ui/guide-known.json` needs `shomen-sports` in `repos`. With it, `ui/guide-check.mjs` finds no fault in both guides (tried at `9514fb4`).
- `status.since` is `0000000`: the commit that brings them in is not known here.
- `core.js` looks at a part again when `aria-selected` or `aria-checked` changes, and not `aria-expanded` (`STATE`). So an app that writes the open tile calls `sync()`. The contract says so; one word in `STATE` would end it.
- The tests: `tools/parts-test.py` here, 35 checks, for a `lib-parts.spec.ts` there.
- Then here: `take.py choice sheet tiles gallery --into lib`, delete this folder and `OWN` in `tools/inline-assets.py`.
