# The parts of this site come from the shared library

2026-12-25, row SPORT-3. The library is `apcanario/toolkit`, `ui/lib/`, at `82ddcaf`. `lib/lock.json` names each file.

## Taken

| Part | On the page | Before |
|---|---|---|
| `tiles` | the four products | the site's own part, `docs/plans/sport-1/lib/`, deleted |
| `gallery` | the large picture and the small ones | the same |
| `choice` | the small pictures | the library at `9514fb4`; the file is the same |
| `sheet` | the whole gallery | the library at `9514fb4`; new: older browsers |

The look is the site's own: no `--look` was taken, and no line of the site's CSS changed.

## What a person can see

Three things. Each repairs a fault, so it is in. `tools/motion-test.py` has a check for each, and each is red on the old page.

On a slow line:

| | Old | New |
|---|---|---|
| A small picture is tapped, and its file takes longer than 0.6 s | The old picture comes back under the new words, and the new small picture is lit | The place is empty until the new picture is there |
| 360 px | ![](../../screenshots/sport-3/slow-line-360-old.webp) | ![](../../screenshots/sport-3/slow-line-360-new.webp) |
| 1366 by 657 | ![](../../screenshots/sport-3/slow-line-1366-old.webp) | ![](../../screenshots/sport-3/slow-line-1366-new.webp) |

With the keys. The end of each is a page that looks as before, so there is no picture:

| | Old | New |
|---|---|---|
| Escape is held down in the whole gallery | The gallery closes, then the product behind it, and the page jumps | Only the gallery closes. The same with the menu of a phone over a product |
| The focus is in a product, and another tile opens its own without taking the focus (Safari gives a tapped button none; tried with a click from a script, not in Safari) | The focus is lost | The focus is on the new tile, and the page can move to it |

## Weight and time

| | Old | New |
|---|---|---|
| `index.html` | 293 585 bytes | 301 438 bytes |
| the same, gzip | 155.5 kB | 158.3 kB (+1.8 %) |
| First paint, 360 px, slow line | 1060 ms (1004 to 1104) | 1072 ms (1032 to 1124) |
| Largest paint, 360 px | 1308 ms (1256 to 1464) | 1332 ms (1224 to 1376) |
| First paint, 1366 px, slow line | 880 ms (876 to 968) | 880 ms (872 to 964) |
| Largest paint, 1366 px | 3196 ms (3152 to 3212) | 3196 ms (3108 to 3308) |

Middle of 7 loads each, old and new in turn, 1.6 Mbit/s and 150 ms, the processor 4 times slower at 360 px. The ranges overlap: no difference can be told. No request more.

The reason for the 2.8 kB: `core.js` of the library grew by two things that this page does not use, and `tiles.js` has more cases. Change 1 below takes 1.8 kB of it back.

## Not taken, and the change that the library needs

The site keeps its own code for these three.

### 1. `core.js`: what few parts use, in files of their own

`noThrow()` with `isStuck()` is for parts that a finger draws on. `entry()` with `judge()` is for `field` and `select`. Each app carries both. Measured in this page: 158 302 bytes of gzip with them, 156 542 without.

- `ui/lib/strokes.js`: `drawnOn`, `noThrow`, `isStuck`. The parts that call `noThrow()` import it from there.
- `ui/lib/entry.js`: `judge`, `entry`. `field.js` and `select.js` import it from there.
- `ui/take.py` needs no change: it takes what a part imports.
- `core.js` keeps the `strokes` hook in `look()`: one call, no weight.

### 2. `drawer`, for the menu of a phone

Tried on bare markup with `tiles`, page scrolled to 1500 px, a product open, the menu open, Escape one time:

| Order of the imports | As it is | With the change |
|---|---|---|
| `drawer`, `tiles` | both close; the focus is on the tile, the page jumps to its top | the menu closes; the focus is on its button, the page stays |
| `tiles`, `drawer` | the product closes behind the menu, and the menu stays | the same as above |

This is fault 5 and fault 14 of `docs/plans/sport-1/faults.md` again. The change:

```diff
--- ui/lib/drawer.js, keydown
-for (const el of all(root, OPEN)) back(el, root);
+for (const el of all(root, OPEN)) { e.preventDefault(); back(el, root); }
--- ui/lib/drawer.js, back()
-?.focus(); };
+?.focus({ preventScroll: true }); };
--- ui/lib/tiles.js, keydown
-root.querySelector('dialog:modal') ||
+root.querySelector('dialog:modal, [data-part="drawer"][data-open]') ||
```

Also: the site makes the page behind its menu `inert`, and the drawer does not. An attribute can say it: `data-behind="<id>"` on the drawer, and `draw()` sets `inert` on that element while the drawer is open and not at the side. An app can do it in its own listener too.

### 3. `contents`, for the mark in the bar that follows the section

The part marks a place when its top is 40 px under the bar. The site marks it when it is near the middle of the screen (`rootMargin: -40% 0px -55%`). With the part the dot would move later, and a person can see that. The change: `data-line="40%"`, a part of the height of the screen, read in `read()`:

```diff
-line = Math.max(0, over?.getBoundingClientRect().bottom ?? 0) + SLACK;
+line = el.dataset.line ? innerHeight * parseFloat(el.dataset.line) / 100 : Math.max(0, over?.getBoundingClientRect().bottom ?? 0) + SLACK;
```

Written, not tried.

### 4. `disclosure`, for "Ler mais"

The part is a native `details`, and its `summary` stands first. The button of the site stands under the text that it opens, and its words change to "Ler menos". A trial in row SPORT-1 moved the button by 18 px. The change: a second form of the part, with a button at any place:

- Markup: `[data-part="disclosure"]` on a wrapper that is no `details`, a `button[data-el="head"]` with `aria-controls` and `aria-expanded`, and `[data-el="body"]`.
- A tap sends `partchange` with `{open}`, then writes `aria-expanded` and `data-open` on the part. The app changes the words of the button in its listener.
- The closed body gets `inert`, so that a look can fold it and no screen reader reads it.
