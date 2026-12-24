"""Planted faults: a change that a visitor could see, hear or meet. `python3 tools/front.py plant` puts each one in the page that the
test serves (never on the disk) and looks if the proof finds it. A plant that changes nothing stops the run: the page has moved on."""
def swap(a, b, times=1):
    return lambda text: text.replace(a, b, times)


def rule(css):
    return lambda text: text.replace("\n  </style>\n", f"\n{css}\n  </style>\n", 1)


PLANTS = [
    # ---- the look ----
    ("the red has another step", swap("--red: #FF2A50", "--red: #FF2A51"), ["390 all"]),
    ("the tiles are 1 px nearer", rule(".tiles { gap: 15px }"), ["768 all"]),
    ("the page is wider than a phone of 360 px", rule(".section__head { min-width: 361px }"), ["360 all"]),
    ("the tile that is open is not lit", rule('.tile__btn[aria-expanded="true"] .tile__name { color: inherit }'), ["390 open kit"]),
    ("the chosen small picture has no line", rule(".thumbs button { border-color: transparent !important }"), ["1440 small picture 3"]),
    ("the ring of the focus is gone from the tiles", rule(".tile__btn:focus-visible { outline: 0 }"), ["1440 focus tile"]),
    ("a mouse over a size does nothing", rule(".chip:hover { border-color: var(--line); color: var(--white) }"), ["1440 over size"]),
    ("an athlete's results stand in two columns on a desk", rule(".palmares { grid-template-columns: repeat(2, 1fr) !important }"), ["1440 all"]),
    ("less motion: the ticker runs", rule("@media (prefers-reduced-motion: reduce) { .ticker__track { animation: ticker 48s linear infinite !important } }"), ["390 less: all"]),
    ("a face glitches", swap('<div class="photo row__thumb zoom">', '<div class="photo row__thumb zoom" data-glitch>'), ["390 all"]),
    # ---- words, names, links, files ----
    ("one letter of a product", swap("Corta Vento Ultra Leve", "Corta Vento Ultra Level"), ["390 open corta-vento"]),
    ("a picture has other words for a screen reader", swap(' alt="Cinto vermelho Shomen com etiqueta bordada"', ' alt="Cinto Shomen"'), ["390 open cintos"]),
    ("the large picture gets other words for a screen reader", swap('data-alt="Cinto vermelho Shomen com etiqueta bordada"', 'data-alt="Cinto Shomen"'), ["390 pictures: each small one"]),
    ("the order goes to another address", swap("mailto:info@shomen-sports.com?subject=Conjunto", "mailto:info@shomen-sport.com?subject=Conjunto"), ["1440 links: each one of the page"]),
    ("a small picture leads to a file that is not there", swap('data-full="assets/img/originals/img_5612.jpg"', 'data-full="assets/img/originals/img_5613.jpg"'), ["1440 links: each one of the page"]),
    ("a picture comes from another host", swap('src="assets/img/img_5811-800.webp"', 'src="https://images.example/img_5811-800.webp"'), ["390 loads: each picture, font and link of the head"]),
    ("a font of the page is broken", swap('font-weight: 900; font-style: normal; font-display: swap; }', 'font-weight: 901; font-style: normal; font-display: swap; }'), ["390 loads: each picture, font and link of the head"]),
    ("the icon of the site is lost", swap('<link rel="icon" href="favicon.ico"', '<link rel="icon" href="favicon.png"'), ["390 loads: each picture, font and link of the head"]),
    ("a link is held back", rule("</style><script>addEventListener('click', e => { if (e.target.closest('a[href^=mailto]')) e.preventDefault(); }, true)</script><style>"), ["1440 links: each one of the page"]),
    ("the page asks for a file more", rule("</style><script src=\"robots.txt\" type=\"text/x\"></script><img src=\"favicon.ico\" hidden><style>"), ["390 loads: each picture, font and link of the head"]),
    ("with no script the athletes are gone", rule("html:not(.js) .roster { display: none }"), ["390 no script", "390 no script: what is there, what a tap does"]),
    # ---- what moves ----
    ("a product opens in .6 s and not .55", swap("grid-template-rows .55s", "grid-template-rows .6s"), ["390 products: from one to the next"]),
    ("the title rises 20 ms later", swap("calc(140ms + var(--i, 0) * 60ms)", "calc(160ms + var(--i, 0) * 60ms)"), ["390 start: what moves"]),
    ("the numbers settle in .8 s", swap("var dur = 700;", "var dur = 800;"), ["390 start: what moves"]),
    ("the picture of the hero stands still", swap("html.sda .hero__photo img{animation:heroScroll linear both;", "html.sda .hero__photo img{"), ["390 hero: the picture follows the page and the mouse"]),
    ("less motion: a picture fades out before it goes", swap("gone(); }, reduce ? 0 : 200);", "gone(); }, 200);"), ["390 less motion: all of it"]),
    ("the page goes to the product at once and not smoothly", swap("window.innerHeight * 0.4), behavior: reduce ? 'auto' : 'smooth'", "window.innerHeight * 0.4), behavior: 'auto'"), ["390 products: from one to the next"]),
    # ---- what a visitor does ----
    ("Escape does not close a product", swap("if (e.key !== 'Escape' || e.defaultPrevented", "if (e.key !== 'Esc' || e.defaultPrevented"), ["390 products: Fechar, Escape"]),
    ("the focus is lost when a product closes", swap("if (!open && (go || isControlled(el))) tile.focus();", ""), ["390 products: Fechar, Escape"]),
    ("a second tap leaves the product open", swap("open = !isOpen(tile), id = el.id", "open = by === 'tile' || !isOpen(tile), id = el.id"), ["390 products: each by its tile, then the same tile"]),
    ("a tile that is not open is lit", swap('.tile:has([aria-expanded="true"]) { --tick', '.tile:has([aria-expanded]) { --tick'), ["390 products: from one to the next"]),
    ("each product is a step of Back", swap("history.replaceState(null, '', '#p-' + d.value)", "history.pushState(null, '', '#p-' + d.value)"), ["390 address: Back, forward, again"]),
    ("a link to a product opens nothing", swap("/^#p-(.+)$/", "/^#q-(.+)$/"), ["390 address: comes in at kit"]),
    ("the large picture keeps its old words", swap("picture.alt = item.dataset.alt ??", "picture.title = item.dataset.alt ??"), ["390 pictures: each small one"]),
    ("the large picture leads to the old file", swap("if (full) full.href = item.dataset.full ?? detail.value;", ""), ["390 pictures: each small one"]),
    ("a tap on the chosen small picture does nothing", swap("if (b && b.getAttribute('aria-checked') === 'true' && window.parts) { window.parts.show(g, b); }", ""), ["390 pictures: how one goes and the next comes"]),
    ("the gallery has one picture less", swap("p.querySelectorAll('.thumbs button').forEach(function (t) {", "p.querySelectorAll('.thumbs li + li button').forEach(function (t) {"), ["390 gallery: open, four ways out"]),
    ("a tap beside the gallery does not close it", swap(' data-part="sheet" data-key', ' data-key'), ["1440 gallery: open, four ways out"]),
    ("the page scrolls behind the gallery", swap(':where(html:has([data-part="sheet"]:modal)) { overflow: hidden; }', ""), ["390 gallery: open, four ways out"]),
    # ---- the repairs of docs/plans/sport-1/faults.md: each fault again ----
    ("1: the menu opens behind the page", swap("main, .footband { position: relative; z-index: 1; }", "main, .footband { position: relative; z-index: 1; } .nav { z-index: 1; }"), ["390 menu", "390 menu: down the page, a tap on each link"]),
    ("1: the open menu takes the bar out of the screen", swap("html.menu-open { overflow: hidden; }", "html.menu-open, html.menu-open body { overflow: hidden; }"), ["390 down the page, menu"]),
    ("1: the keys go behind the open menu", swap("document.getElementById('conteudo').inert = open;", ""), ["390 menu: open, four ways out"]),
    ("1: a phone that is turned keeps the menu and stands still", swap("if (e.matches) { setMenu(false); }", ""), ["390 menu: the phone is turned"]),
    ("1: a low screen does not reach the first link", swap("justify-content: safe center;", ""), ["390 menu: the phone is turned"]),
    ("2: the bar goes away with the page", rule(".nav { position: relative }"), ["1440 down the page"]),
    ("2: Início does not go up", lambda t: swap('<header class="nav">', '<header class="nav" id="top">')(swap(' id="top">', '>')(t)), ["1440 links of the bar"]),
    ("3: the page is wider than the phone", swap("grid-template-columns: 64px minmax(0, 1fr)", "grid-template-columns: 88px 1fr"), ["390 width: no part is wider than the screen"]),
    ("3: a word leaves its box", swap("grid-template-columns: 64px minmax(0, 1fr)", "grid-template-columns: 88px minmax(0, 1fr)"), ["390 width: no part is wider than the screen"]),
    ("3: a word leaves its box on a tablet", swap("(max-width: 899.98px) { .statement { grid-template-columns: 64px", "(max-width: 899.98px) { .statement { grid-template-columns: 120px"), ["390 width: no part is wider than the screen"]),
    ("4: a product closes at once", swap("const folds = panel.hidden || !place ? [] : place.getAnimations();", "const folds = [];"), ["390 products: Fechar, Escape"]),
    ("5: Escape closes the menu and the product", swap("e.preventDefault(); setMenu(false);", "setMenu(false);"), ["390 menu: Escape with a product open behind it"]),
    ("6: the first small picture has no name", swap('loading="lazy" alt="Cintos de kumite azul e vermelho Shomen sobre um kimono branco"></span></button>', 'loading="lazy" alt=""></span></button>'), ["390 open cintos"]),
    ("6: the link round the large picture has no name", swap('<figure class="photo product__main" role="none">', '<figure class="photo product__main">'), ["390 open kit"]),
    ("7: the closed text is read", swap("opacity: 0; visibility: hidden; }", "opacity: 0; }"), ["390 all"]),
    ("8: with no script no product is there", swap(".product[hidden] { display: block !important; }", ""), ["390 no script: what is there, what a tap does"]),
    ("8: with no script the menu of a phone has no link", swap(".nav__menu { position: static; display: block;", ".nav__menu { position: static;"), ["390 no script: what is there, what a tap does"]),
    ("9: a link that is written while the page is open does nothing", swap("addEventListener('hashchange'", "addEventListener('hashchanged'"), ["390 address: written while the page is open"]),
    ("9: a page with a link to a product stays at its top", swap("if (deep && !(came && came.type !== 'navigate')) {", "if (false) {"), ["390 address: comes in at kit"]),
    ("9: a page that is loaded again jumps to the product", swap("if (deep && !(came && came.type !== 'navigate')) {", "if (deep) {"), ["390 address: Back, forward, again"]),
    ("10: the glitch of a scroll waits too long", swap("animation-delay: var(--o, 0s), 0s;", ""), ["390 start: down the page"]),
    ("11: a control is too low for a finger", swap("top: 50%; height: 44px;", "top: 50%; height: 40px;"), ["360 touch: how high each control is"]),
    # ---- the parts of the library ----
    ("an arrow key reaches a small picture that is out of sight", swap("function (b) { b.hidden = true; }", "function (b) { }"), ["390 pictures: keys"]),
    ("an arrow key moves the focus and not the large picture", swap("if (!kind.many) pick(group, goal, root, kind);", ""), ["1440 pictures: keys"]),
    ("Tab leaves the gallery", swap("if (e.key !== 'Tab' ||", "if (e.key !== 'tab' ||"), ["1440 gallery: keys"]),
    ("the parts are not started", swap("if (window.parts) { window.parts.mount(document); }", ""), ["390 gallery: open, four ways out"]),
    ("the crop of a picture stays when the next one comes", swap("main.classList.toggle('pos-top', crop);", ""), ["390 pictures: each small one"]),
    ("Fechar does not bring the tile into view", swap("if (d.by === 'close')", "if (d.by === 'none')"), ["390 products: Fechar, Escape"]),
    ("the product box stays shut", swap("named(el, 'place')?.toggleAttribute('data-open', !!open);", ""), ["390 open kit"]),
    ("an open product is not taken away when the next one comes", swap("panel.hidden = panel !== shown;", "panel.hidden &&= panel !== shown;"), ["390 products: from one to the next"]),
    ("Ler mais keeps its word", swap("open ? labels[1] : labels[0]", "labels[0]"), ["390 more: open and close"]),
    ("the menu stays when a link is tapped", swap("a.addEventListener('click', function () { setMenu(false); });", ""), ["390 menu: open, four ways out"]),
    ("with less motion the page still glides", swap("0.4), behavior: reduce ? 'auto' : 'smooth'", "0.4), behavior: 'smooth'"), ["390 less motion: all of it"]),
]
