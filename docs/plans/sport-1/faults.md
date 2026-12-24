# Faults of the page of 2026-12-24, found by rows SPORT-1 and SPORT-2

Found by the proof (`tools/front.py`) on `main` at `0722cd5`, 2026-12-24. Row SPORT-1 named them. Row SPORT-2 repaired all eleven: the second table says how.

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

## After SPORT-2

Each has a case that was red on `main` at `0c01634`, a planted fault with its number in `tools/front/plants.py`, and pictures before and after in `docs/screenshots/sport-2/`.

| | Now | The repair |
|---|---|---|
| 1 | The menu lies over the page, at each place of it. A tap on each link goes there. A phone that is turned to a wide screen closes it, and a low screen scrolls in it. | `.nav` is out of the line; only `html` stands still behind the menu, because with `body` the bar left the screen; `main` is `inert` |
| 2 | The bar stays at the top, at each width, and its dot shows. "Início" goes to the top. | the same; `id="top"` is on `body`, because a bar that is always there is no place to go to |
| 3 | The page is as wide as the phone, from 320 px on, and each heading stays in its box. | the column can be narrow; at 374 px and less that photo is 64 px and not 88; below 360 px the large headings are smaller |
| 4 | A product folds shut in .55 s. | `tiles.js`: the last panel is hidden when the fold has ended, and is `inert` until then |
| 5 | One Escape closes the menu. The next one closes the product. | `preventDefault()` |
| 6 | Each small picture and the link round the large one have a name. | the words that the large picture had already; the `figure` has no role |
| 7 | The closed text of "Ler mais" is silent. | `visibility` |
| 8 | With no script the four products and the text stand open, the links of the menu stand in the bar, and nothing that is dead is a button. | a `<noscript>` style |
| 9 | A link to a product opens it and goes to it, at the start and while the page is open. Reload and Back keep their place. | `hashchange`, `goToSheet()` |
| 10 | The shapes glitch for .5 s when a scroll begins, as the motion table of AGENTS.md says. | its delay is 0 |
| 11 | Each control takes a tap on 44 px. What is drawn is as before. | a `::before` that nobody sees. The mail address in the sentence over the tiles stays as high as its line |

## What a fresh reader found on the whole page, 2026-12-24

Also repaired, each with a case that was red before and a planted fault. 13, 14 and 17 came with the repairs above, or were hidden by the old faults.

| | Fault | Now |
|---|---|---|
| 12 | **The hero cut off its own buttons and numbers**, and nobody could scroll to them. On a laptop (1366 by 657, 1440 by 789, 1920 by 950) "Ver produtos" was not there; at 360 by 640 "Conhecer os atletas" was not. | The hero is as high as its words need. Where they fitted before it is as before |
| 13 | A phone that is turned lost its place when the bar stayed at the top: Chrome holds on to what is at the top of the screen. | The page keeps the place: `note()` |
| 14 | Tab went out of the open menu to "Saltar para o conteúdo", and the page behind went to its top. Escape moved the page. | Both stay |
| 15 | On a phone that is turned a product opened under the screen, and a tap seemed to do nothing. | The page goes to the product |
| 16 | Escape far down in a product left the focus out of sight. | The page goes back to the tile, as with Fechar |
| 17 | After a link to a product the first Tab threw the visitor to the top. | Tab goes on from the product |
| 18 | Broken words: "PRODU-TOS" in the foot at 720 to 744 px, "PRODUTO-S" in the menu and "ENTRONCAMEN-TO" at 320 px. | Whole |
| 19 | A phone's page was 12 to 34 px too wide until a part at the side had slid in. | As wide as the phone |
| 20 | The empty space beside an athlete's Instagram name was a link too, up to 801 px wide. | A link is as wide as its words |

Pedro chose, the same day (board items 09 and 10):

- The small pictures of a product and of its whole gallery are equal squares. They were ragged, with holes in the gallery: the CSS asked for squares, and a `span` takes none.
- On a low, wide screen the title is smaller, so that "Ver produtos" is on the first screen. Pictures of both: `docs/screenshots/sport-2b/`.

Not repaired:

- `#p-tshirt` typed again while that product is open does nothing: the browser tells the page nothing.
