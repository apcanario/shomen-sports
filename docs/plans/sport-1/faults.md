# Faults of today's page

Found by the proof (`tools/front.py`) on `main` at `0722cd5`, 2026-12-24. Row SPORT-1 names them and repairs none: a repair changes what a visitor sees, so it is a decision. The record holds each one as it is.

| | Fault | Where | Seen in |
|---|---|---|---|
| 1 | **On a phone the menu opens behind the page.** A tap on Menu stops the page and shows only the word Fechar. The four links are there for the keys, and nobody sees them. | `main, .footband, .nav { position: relative; z-index: 1; }`, in the block "ambient HUD shapes". It comes after `.nav { position: sticky; z-index: 50; }` and wins. Take `.nav` out of it. | `390 menu`, "shows, behind the page" |
| 2 | **The top bar does not stay at the top** when the page scrolls, on each screen. The same line is the cause. The dot that follows the section moves where nobody sees it. | the same | `start: down the page` |
| 3 | At 360 px the page is 6 px wider than the phone. | `.statement`: its second column cannot be narrower than its longest word. | the pictures of `360` are 366 px wide |
| 4 | A product closes at once and not in .55 s: the product is hidden in the same moment, so only the last 16 px move. | `initSheet`, `set()` | `products: Fechar, Escape`, "product box: 16 -> 0" |
| 5 | Escape with the menu open also closes the product behind it, and the focus goes to the tile and not to Menu. | two listeners for one key | `menu: Escape with a product open behind it` |
| 6 | The first small picture of each product, and the link round the large one, can have no name for a screen reader: `alt=""` in a button. | the first `<li>` of each `.thumbs`; the lazy picture before it came | the names of `open kit` |
| 7 | The text behind "Ler mais" is read by a screen reader while it is closed: `.more { display: grid }` wins over `hidden`. | `.more` | the names of `all` |
| 8 | With no script the four products do not open, and "Ler mais" and Menu do nothing. The page says nothing about it. | the tiles are buttons | `no script` |
| 9 | A link `#p-tshirt` that is written while the page is open does nothing, and a page that opens with one stays at its top: the open product is lower, out of sight. | `initSheet` reads the address one time | `address:` |
| 10 | The short glitch of the shapes while the page scrolls never shows: it waits 1 to 9 s (`--o2`), and its class goes after .6 s. | `.fx.is-scrolling .fx__s` | "fxBurst 500ms after 2000ms" |
| 11 | Eleven links and buttons are lower than 44 px (20 to 40 px). | `.handle`, `.link-btn`, `.btn--sm`, the links of the foot | measured at 360 px |
