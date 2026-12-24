"""What a visitor does, and what the page answers: each change in words, what moves and for how long. name: (screens, how it is opened, the acts)."""
import json

from states import ALL, BOTH, DESK, FOCUS, GALLERY, IDS, MENU, MORE, PHONES, SHUT, close, thumb, tile

CASES = {}


def case(name, on, **how):
    def keep(act):
        CASES[name] = (on, how, act)
        return act
    return keep


async def act(p, what, do, ms=900, **more):
    """One act: what it changes at once, then what is there when all has come to rest."""
    await do
    await p.tell(what, **more)
    if ms:
        await p.wait(ms)
        await p.tell(f"after {ms} ms", **more)


async def ready(p, *first):
    await p.through()
    for f in first:
        await p.tap(f)
        await p.wait(900)
    await p.tell("ready", motion=False)


@case("start: what moves", ALL)
async def _(p):
    await p.tell("the page is open")
    for ms in (100, 300, 600, 2000):
        await p.wait(ms)
        await p.tell(f"after {ms} ms more")


@case("start: down the page", ALL)
async def _(p):
    await p.wait(1000)
    await p.tell("ready", motion=False)
    for s in ("#produtos", "#compromisso", "section[aria-label]", "#atletas", ".roster li:nth-child(3)", "#contacto"):
        await p.do("s => { const r = document.querySelector(s).getBoundingClientRect(); __still.to(scrollY + r.top - 100); }", s)
        await act(p, f"down to {s}", p.settle())


@case("products: each by its tile, then the same tile", BOTH)
async def _(p):
    await ready(p)
    for n, id in enumerate(IDS, 1):
        await act(p, f"tap {id}", p.tap(tile(n)))
        await act(p, f"tap {id} again", p.tap(tile(n)))


@case("products: from one to the next", ALL)
async def _(p):
    await ready(p)
    for n in (1, 2, 3, 4, 1):
        await act(p, f"tap {IDS[n - 1]}", p.tap(tile(n)))


@case("products: Fechar, Escape", BOTH)
async def _(p):
    await ready(p)
    for n, id in enumerate(IDS, 1):
        await act(p, f"tap {id}", p.tap(tile(n)), motion=False)
        await act(p, "tap Fechar", p.tap(close(id)))
        await act(p, f"tap {id}", p.tap(tile(n)), motion=False)
        await act(p, "Escape", p.key("Escape"))
    await act(p, "Escape, nothing is open", p.key("Escape"))


@case("products: fast", BOTH)
async def _(p):
    await ready(p)
    await act(p, "one, and in the same moment the next", p.quick(tile(1), tile(2)), 100)
    await act(p, "the same one two times", p.quick(tile(2), tile(2)), 100)
    await act(p, "after 100 ms close it", p.tap(tile(2)), 100)
    await act(p, "after 100 ms open another", p.tap(tile(4)))


@case("a finger", "390 768")
async def _(p):
    """Real touches. A finger leaves a hover behind on real time, so only what the page is in is told."""
    await ready(p)
    for what, where in ((f"tap {IDS[0]}", tile(1)), ("small picture 2", thumb("kit", 2)), ("Ver galeria completa", GALLERY), ("Fechar", SHUT), (f"tap {IDS[1]}", tile(2)),
                        ("Fechar", close("cintos")), ("Ler mais", MORE)):
        await act(p, what, p.tap(where, finger=True), motion=False, less=("lit panels", "tile words"))


@case("products: keys", BOTH)
async def _(p):
    await ready(p)
    for n, key in ((1, "Enter"), (2, "Space"), (2, "Space"), (3, "Enter")):
        await p.do(FOCUS, tile(n))
        await act(p, f"{key} on {IDS[n - 1]}", p.key(key))
    for key in ("ArrowRight", "ArrowDown", "Home", "End"):
        await act(p, f"{key} on a tile", p.key(key), 0, less=("page at", "progress", "section", "dot"))
    await p.do("s => document.querySelector(s).focus()", close("corta-vento"))
    await act(p, "Enter on Fechar", p.key("Enter"))


@case("Tab: over the page", BOTH)
async def _(p):
    await ready(p)
    await tabs(p, 40)


@case("Tab: with a product open", BOTH)
async def _(p):
    await ready(p, tile(1))
    await p.do("s => document.querySelector(s).focus()", tile(4))
    await tabs(p, 16)
    await tabs(p, 4, "Shift+Tab")


async def tabs(p, n, key="Tab"):
    out = []
    for _ in range(n):
        await p.page.keyboard.press(key)
        out.append(await p.do("(() => { const a = document.activeElement; return `${__still.name(a)}${a.matches(':focus-visible') ? '' : ' (no ring)'}`; })()"))
        if out[-1].startswith("body"):
            break
    p.lines.append(f"- {key}, {n} times")
    p.lines += [f"    {o}" for o in out]
    await p.settle()


@case("pictures: each small one", BOTH)
async def _(p):
    await ready(p)
    for n, (id, many) in enumerate(zip(IDS, (6, 6, 6, 3)), 1):
        await act(p, f"tap {id}", p.tap(tile(n)), motion=False)
        for k in [*range(2, many + 1), 1]:
            await act(p, f"small picture {k}", p.tap(thumb(id, k)))


@case("pictures: the small ones and the gallery, how large", "360 390 768 1440")
async def _(p):
    await ready(p, tile(1), GALLERY)
    how = "s => [...new Set([...document.querySelectorAll(s)].filter(i => i.checkVisibility()).map(i => { const r = i.getBoundingClientRect(); return `${Math.round(r.width)} by ${Math.round(r.height)}`; }))].join(', ')"
    p.lines += [f"- in the product: {await p.do(how, '#prod-kit .thumbs img')}", f"- in the gallery: {await p.do(how, 'dialog li img')}"]


@case("pictures: how one goes and the next comes", BOTH)
async def _(p):
    await ready(p, tile(1))
    await act(p, "small picture 2", p.tap(thumb("kit", 2)), 100)
    for _ in range(5):
        await p.wait(100)
        await p.tell("100 ms more")
    await act(p, "the chosen one again", p.tap(thumb("kit", 2)), 100)
    await p.wait(800)
    await p.tell("800 ms more")
    await act(p, "two in the same moment", p.quick(thumb("kit", 3), thumb("kit", 4)))
    await act(p, "the next product", p.tap(tile(2)))
    await act(p, "back to the first: its picture stayed", p.tap(tile(1)))


@case("pictures: keys", BOTH)
async def _(p):
    await ready(p, tile(1))
    await p.do(FOCUS, thumb("kit", 1))
    for key in ("ArrowRight", "ArrowRight", "ArrowLeft", "End", "ArrowRight", "Home"):
        await act(p, key, p.key(key), less=("page at", "progress", "section", "dot"))
    for key in ("Enter", "Space"):
        await p.do("s => document.querySelector(s).focus()", thumb("kit", 4))
        await act(p, f"{key} on small picture 4", p.key(key))
        await act(p, "small picture 1", p.tap(thumb("kit", 1)), motion=False)


@case("gallery: open, four ways out", BOTH)
async def _(p):
    await ready(p, tile(1))
    await act(p, "Ver galeria completa", p.tap(GALLERY))
    p.lines += ["- the pictures", *[f"    {x}" for x in await p.do("[...document.querySelectorAll('dialog li a')].map(a => `${a.getAttribute('href')} ${a.rel} ${a.querySelector('img').getAttribute('src')} \"${a.querySelector('img').alt}\"`)")]]
    await act(p, "Fechar", p.tap(SHUT))
    await act(p, "Ver galeria completa", p.tap(GALLERY), motion=False)
    await act(p, "Escape", p.key("Escape"))
    await act(p, "Ver galeria completa", p.tap(GALLERY), motion=False)
    await act(p, "a tap beside it", p.tap([3, 3]))
    await act(p, "Ver galeria completa", p.tap(GALLERY), motion=False)
    await act(p, "a tap in it, on no control", p.tap("dialog h2"))
    await act(p, "Escape, the product stays", p.key("Escape"))


@case("gallery: a mouse goes down inside and up beside it", DESK)
async def _(p):
    await ready(p, tile(1), GALLERY)
    x, y = await p.spot("dialog h2")
    p.away = 0
    await p.page.mouse.move(x, y)
    await p.page.mouse.down()
    await p.page.mouse.move(3, 3)
    await act(p, "down on the title, up beside it", p.page.mouse.up())


@case("gallery: keys", BOTH)
async def _(p):
    await ready(p, tile(1))
    await p.do("s => document.querySelector(s).focus()", GALLERY)
    await act(p, "Enter", p.key("Enter"))
    await tabs(p, 21)
    await tabs(p, 2, "Shift+Tab")
    await act(p, "Escape", p.key("Escape"))


@case("more: open and close", BOTH)
async def _(p):
    await ready(p)
    await act(p, "Ler mais", p.tap(MORE), 100)
    for ms in (200, 300, 600):
        await p.wait(ms)
        await p.tell(f"{ms} ms more")
    await act(p, "Ler menos", p.tap(MORE), 100)
    for ms in (200, 300, 600):
        await p.wait(ms)
        await p.tell(f"{ms} ms more")
    await act(p, "Ler mais", p.tap(MORE), 200)
    await act(p, "Ler menos", p.tap(MORE), 200)
    await act(p, "Ler mais, before it was closed", p.tap(MORE))
    await p.do("s => document.querySelector(s).focus()", MORE)
    await act(p, "Enter", p.key("Enter"))
    await act(p, "Escape", p.key("Escape"))


@case("menu: open, four ways out", "390")
async def _(p):
    await ready(p)
    await act(p, "Menu", p.tap(MENU))
    await tabs(p, 8)
    await act(p, "Escape", p.key("Escape"))
    await act(p, "Menu", p.tap(MENU), motion=False)
    await act(p, "Fechar", p.tap(MENU))
    for n in (2, 3, 4, 1):  # with the keys. The taps are in the next case
        await act(p, "Menu", p.tap(MENU), motion=False)
        await p.do("s => document.querySelector(s).focus()", f".nav__list li:nth-child({n}) a")
        await act(p, f"Enter on link {n}", p.key("Enter"))
    await act(p, "Menu", p.tap(MENU), motion=False)
    await act(p, "tap where link 3 is", p.tap(".nav__list li:nth-child(3) a"))


@case("menu: down the page, a tap on each link", PHONES)
async def _(p):
    """Every tap is on the screen as it stands: nothing is brought into view first."""
    await ready(p)
    for n in (2, 3, 4, 1):
        await p.do("__still.to(1500)")
        await p.settle()  # the page hears of a scroll on real time
        await p.wait(900)
        await p.tell("at 1500", motion=False)
        await act(p, "tap Menu", p.tap(await p.here(MENU)), motion=False)
        await act(p, f"tap link {n}", p.tap(await p.here(f".nav__list li:nth-child({n}) a")), motion=False)


@case("menu: the phone is turned", "390")
async def _(p):
    """A low screen reaches each link, and a wide one, which has no Menu button, is not left standing still."""
    await ready(p)
    await act(p, "Menu", p.tap(MENU), motion=False)
    await act(p, "a screen of 568 by 320", p.size(568, 320), motion=False)
    for s in (".nav__list li:nth-child(1) a", ".nav__menu-foot a"):
        await p.do("s => document.querySelector(s).focus()", s)
        await p.settle()
        p.lines.append(f"- {s}: " + await p.do("s => { const r = document.querySelector(s).getBoundingClientRect(); return `${Math.round(r.top)} to ${Math.round(r.bottom)} of ${innerHeight}`; }", s))
    await act(p, "a screen of 844 by 390", p.size(844, 390), motion=False)


@case("menu: Escape with a product open behind it", "390")
async def _(p):
    await ready(p, tile(1))
    await act(p, "Menu", p.tap(MENU))
    await act(p, "Escape", p.key("Escape"))


@case("links of the bar", "768 1440")
async def _(p):
    await ready(p)
    for n in (2, 3, 4, 1):
        await act(p, f"link {n}", p.tap(f".nav__list li:nth-child({n}) a"))


@case("links of the foot", BOTH)
async def _(p):
    await ready(p)
    for n in (2, 3, 4, 1):
        await act(p, f"link {n}", p.tap(f".footer__nav li:nth-child({n}) a"), motion=False)


@case("touch: how high each control is", "360 1440")
async def _(p):
    """For a finger, not for the eye: from the middle of a control up and down, as far as a tap still meets it."""
    await ready(p, tile(1))
    how = """async all => { const out = []; for (const a of document.querySelectorAll(all)) { if (!a.checkVisibility({ visibilityProperty: true }) || a.matches('.skip-link')) continue;
      __still.show(a); await __still.rest(); const r = a.getBoundingClientRect(), x = r.x + r.width / 2, y = r.y + r.height / 2, on = d => a.contains(document.elementFromPoint(x, y + d));
      let up = 0, down = 0; while (up < 40 && on(-up - 1)) up++; while (down < 40 && on(down + 1)) down++;
      const n = Math.max(Math.round(r.height), on(0) ? up + down + 1 : 0); if (n < 44) out.push(`${__still.name(a)} "${a.innerText.trim()}" ${n}`); } return out; }"""
    p.lines += ["- lower than 44 px", *[f"    {x}" for x in await p.do(how, "main a, main button")]]
    if p.narrow:
        await p.do("__still.to(0)")
        await p.tap(MENU)
        await p.wait(900)
        p.lines += ["- in the open menu", *[f"    {x}" for x in await p.do(how, ".nav a, .nav button")]]


@case("width: no part is wider than the screen", "390")
async def _(p):
    await ready(p)
    for w in (320, 344, 360, 375, 390, 412, 600, 719, 720, 744, 768, 820, 899, 900, 1024, 1280):
        await p.size(w, 740)
        size = (await p.cdp.send("Page.getLayoutMetrics"))["cssContentSize"]["width"]
        words = await p.do("""() => { const range = document.createRange(), out = []; for (const h of document.querySelectorAll('h1, h2, h3, .tile__name')) if (h.checkVisibility()) { range.selectNodeContents(h);
          const box = h.closest('.panel') ?? document.body, over = range.getBoundingClientRect().right - Math.min(innerWidth, box.getBoundingClientRect().right); if (over > 0) out.push(`${h.textContent.slice(0, 20)} ${Math.round(over)} px out of its box`); } return out.join('; ') || 'no heading leaves its box'; }""")
        p.lines.append(f"- {w}: the page is {round(size)}; {words}")


@case("width: before the page has come in", PHONES)
async def _(p):
    """What still waits at the side to slide in makes the page no wider."""
    size = (await p.cdp.send("Page.getLayoutMetrics"))["cssContentSize"]["width"]
    p.lines.append(f"- the page is {round(size)}, the screen {await p.do('innerWidth')}")


@case("words: none is broken in the middle", "390")
async def _(p):
    await ready(p, tile(1))
    how = """() => { const out = new Set(), range = document.createRange(), walk = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
      while (walk.nextNode()) { const n = walk.currentNode, e = n.parentElement; if (!e.checkVisibility({ visibilityProperty: true }) || e.closest('script, style, noscript')) continue;
        for (const m of n.data.matchAll(/[\\p{L}\\d]+/gu)) { range.setStart(n, m.index); range.setEnd(n, m.index + m[0].length); if (new Set([...range.getClientRects()].map(r => Math.round(r.top))).size > 1) out.add(m[0]); } }
      return [...out].join(', ') || 'none'; }"""
    for w in (320, 344, 360, 390, 720, 730, 744, 768, 820, 1024):
        await p.size(w, 740)
        line = f"- {w}: {await p.do(how)}"
        if w < 720:
            await p.tap(MENU)
            await p.wait(900)
            line += f"; in the menu: {await p.do(how)}"
            await p.key("Escape")
        p.lines.append(line)


@case("hero: its buttons and numbers are there on each screen", BOTH)
async def _(p):
    await p.wait(2000)
    for w, h in ((320, 568), (360, 640), (360, 740), (375, 667), (390, 664), (390, 844), (568, 320), (844, 390)) if p.narrow else ((1024, 600), (1280, 600), (1366, 625), (1366, 657), (1440, 789), (1440, 900), (1536, 730), (1920, 950), (1920, 1080)):
        await p.size(w, h)
        p.lines.append(f"- {w} by {h}: " + await p.do("""() => { const box = s => document.querySelector(s).getBoundingClientRect(), hero = box('.hero'), cut = ['.hero__title', '.hero .actions a:nth-child(1)', '.hero .actions a:nth-child(2)', '.hero__stats'].filter(s => box(s).bottom > hero.bottom + 1 || box(s).top < box('.nav').bottom);
          const end = Math.round(box('.hero .actions').bottom + scrollY), size = Math.round(parseFloat(getComputedStyle(document.querySelector('.hero__title')).fontSize));
          return `${Math.round(hero.height)} high, title ${size} px, ${cut.length ? 'cut: ' + cut.join(', ') : 'all there'}, the buttons ${end > innerHeight ? 'come after a scroll' : 'are on the first screen'}`; }"""))


@case("turn: a phone that is turned keeps its place", "390")
async def _(p):
    await ready(p)
    where = "document.elementFromPoint(innerWidth / 2, 130).closest('.roster > li')?.id ?? 'no athlete'"
    for n in (1, 3, 4):
        await p.size(390, 844)
        await p.do("s => __still.to(scrollY + document.querySelector(s).getBoundingClientRect().top - 100)", f".roster > li:nth-child({n})")
        await p.settle()
        await p.wait(100)  # the page notes in its next frame what is read
        line = f"- at {await p.do(where)}"
        for size in ((844, 390), (390, 844)):
            await p.size(*size)
            await p.wait(100)
            line += f", turned: {await p.do(where)}"
        p.lines.append(line)


@case("menu: down the page, Tab all round, Escape", "390")
async def _(p):
    await ready(p)
    await p.do("__still.to(1500)")
    await p.settle()
    await p.wait(900)
    await p.tell("at 1500", motion=False)
    await act(p, "tap Menu", p.tap(await p.here(MENU)), motion=False)
    await tabs(p, 8)
    await tabs(p, 2)  # and round again: not to what is behind the menu
    await act(p, "after Tab", p.settle(), motion=False)
    await p.do("s => document.querySelector(s).focus()", ".nav__list li:nth-child(2) a")
    await act(p, "Escape", p.key("Escape"), motion=False)


@case("products: on a phone that is turned", "390")
async def _(p):
    await ready(p)
    await p.size(844, 390)
    await act(p, "tap cintos", p.tap(tile(2)), motion=False)


@case("products: Escape far down in one", BOTH)
async def _(p):
    await ready(p, tile(1))
    await p.do("__still.to(scrollY + document.querySelector('#prod-kit').getBoundingClientRect().bottom - 300)")
    await p.settle()
    await act(p, "Escape", p.key("Escape"), motion=False)
    p.lines.append("- the tile is " + await p.do("s => { const r = document.querySelector(s).getBoundingClientRect(); return r.bottom > 60 && r.top < innerHeight ? 'in sight' : 'out of sight'; }", tile(1)))


@case("address: comes in at kit, then Tab", BOTH, at="#p-kit")
async def _(p):
    await p.wait(900)
    await p.tell("the page is open", motion=False)
    await tabs(p, 3)
    await act(p, "after Tab", p.settle(), motion=False)


@case("touch: the empty space beside a link is no link", BOTH)
async def _(p):
    await ready(p, tile(1))
    p.lines += await p.do("""() => { const range = document.createRange(); return [...document.querySelectorAll('.handle, .link-btn')].filter(a => a.checkVisibility()).map(a => { range.selectNodeContents(a);
      return `- ${__still.name(a)}: ${Math.round(a.getBoundingClientRect().width - range.getBoundingClientRect().width)} px more than its words`; }); }""")


@case("address: Back, forward, again", BOTH, before="/robots.txt")
async def _(p):
    # what came into view on the way of a real glide, or before the browser had put the old place back, is chance; "start: ..." tells it
    # the browser puts the page back some pixels off, and each version at another moment: so the place is told as kept or not, by the open product
    chance = ("numbers", "still to come", "page at", "product at", "bar at", "progress")
    where = "document.querySelector('article:not([hidden])')?.getBoundingClientRect().top ?? 1e6"
    await ready(p, tile(2))
    p.lines.append(f"- the address is {p.page.url}")
    await act(p, "the next product", p.tap(tile(3)), motion=False)
    was = await p.do(where)
    for what, go in (("Back", p.page.go_back), ("Forward", p.page.go_forward), ("Reload", p.page.reload)):
        await go(wait_until="load")
        there = await p.do("document.contentType")
        p.lines.append(f"- {what}: {there} {p.page.url}")
        if there == "text/html":
            await p.settle()
            p.was = None
            await p.tell("the page is", motion=False, less=chance)
            off = await p.do(where) - was
            p.lines.append(f"- its place: {'kept' if abs(off) <= 12 else f'{round(off)} px away'}")
    await act(p, "close the product", p.tap(close("corta-vento")), motion=False, less=chance)
    p.lines.append(f"- the address is {p.page.url}")


@case("address: a link inside the page, then Back", BOTH)
async def _(p):
    await ready(p, tile(1))
    await act(p, "Conhecer os atletas", p.tap(".hero .actions a:nth-child(2)"), motion=False)
    await p.page.go_back()
    await act(p, "Back", p.settle(), motion=False)


@case("address: written while the page is open", BOTH)
async def _(p):
    await ready(p)
    for to in ("#p-tshirt", "#p-kit", "#p-nada", "#atletas"):
        await p.do("to => { location.hash = to; }", to)
        await act(p, to, p.settle(), motion=False)
    await p.page.go_back()
    await act(p, "Back", p.settle(), motion=False)


for id in [*IDS, "nada"]:
    @case(f"address: comes in at {id}", BOTH if id == "kit" else "390", at=f"#p-{id}")
    async def _(p):
        await p.tell("the page is open", motion=False)
        await p.wait(900)
        await p.tell("after 900 ms", motion=False)
        await act(p, "Escape", p.key("Escape"), motion=False)


@case("links: each one of the page", "1440")
async def _(p):
    """Where it leads, that the page lets it go, and that a file of ours is there."""
    await ready(p, tile(1), GALLERY)
    got = await p.do("""async () => { const out = [], stop = e => { const a = e.target.closest('a'); if (a) { out.push(`${__still.name(a)} | ${a.innerText.trim() || a.querySelector('img')?.alt} | ${a.getAttribute('href')} | ${a.rel} | ${a.target} | ${e.defaultPrevented ? 'held back' : 'goes'}`); e.preventDefault(); } };
      addEventListener('click', stop); for (const a of document.querySelectorAll('a')) a.click(); removeEventListener('click', stop);
      const files = [...new Set([...document.querySelectorAll('a, [data-src], [data-full]')].flatMap(a => [a.getAttribute('href'), a.dataset.src, a.dataset.full, a.value]).filter(u => /^assets/.test(u ?? '')))].sort();
      for (const f of files) out.push(`${(await fetch(f, { method: 'HEAD' })).status} ${f}`); return out; }""")
    p.lines += ["- each link", *[f"    {g}" for g in got], f"- {sum('|' in g for g in got)} links, {sum('|' not in g for g in got)} files behind them"]


@case("loads: each picture, font and link of the head", ALL)
async def _(p):
    await p.through()
    first = sorted({u.split("/", 3)[3] for u in p.asked})
    p.lines += ["- the page, down to its end", *[f"    {u}" for u in first], f"    {len(first)} requests"]
    for n in range(1, 5):
        await p.tap(tile(n))
        await p.wait(900)
        await p.do("__still.pictures()")
    await p.tap(tile(1))
    await p.wait(900)
    await p.tap(GALLERY)
    await p.wait(900)
    await p.do("__still.pictures()")
    then = sorted({u.split("/", 3)[3] for u in p.asked} - set(first))
    p.lines += ["- all products and the gallery", *[f"    {u}" for u in then], f"    {len(then)} requests more"]
    got = await p.do("""async () => { const pics = [...document.images], bad = pics.filter(i => i.checkVisibility() && !i.naturalWidth).map(i => i.src);
      return { pics: pics.length, seen: pics.filter(i => i.checkVisibility()).length, bad, fonts: [...document.fonts].map(f => `${f.family} ${f.weight} ${f.status}`), head: [...document.querySelectorAll('link[href]')].map(l => [l.rel, l.getAttribute('href')]) }; }""")
    p.lines += [f"- {got['pics']} pictures in the page, {got['seen']} in view, broken: {json.dumps(got['bad'])}", *[f"    font {f}" for f in got["fonts"]], *[f"    {rel} {to} {'' if ':' in to else 'there' if p.site.there(to) else 'NOT THERE'}" for rel, to in got["head"]], f"- requests to another host: {len(p.outside)}"]


@case("less motion: all of it", BOTH, low=True)
async def _(p):
    await ready(p)
    await act(p, "tap kit", p.tap(tile(1)))
    await act(p, "small picture 3", p.tap(thumb("kit", 3)))
    await act(p, "the next product", p.tap(tile(2)))
    await act(p, "Fechar", p.tap(close("cintos")))
    await act(p, "tap kit", p.tap(tile(1)))
    await act(p, "Ver galeria completa", p.tap(GALLERY))
    await act(p, "Escape", p.key("Escape"))
    await act(p, "Escape", p.key("Escape"))
    await act(p, "Ler mais", p.tap(MORE))
    await act(p, "Ler menos", p.tap(MORE))
    if p.narrow:
        await act(p, "Menu", p.tap(MENU))
        await act(p, "Escape", p.key("Escape"))


@case("no script: what is there, what a tap does", BOTH, script=False)
async def _(p):
    """Nothing of the test runs in the page either: the browser is asked from outside."""
    names = [n for n in await p.names()]
    p.lines += ["- the names", *[f"    {n}" for n in names]]
    for s in (tile(1), thumb("kit", 2), MORE, *([MENU] if p.narrow else [])):
        if not await p.page.locator(s).is_visible():
            p.lines.append(f"- {s}: no button")
            continue
        await p.page.locator(s).click()
        p.lines.append(f"- tap {s}: {'the same' if await p.names() == names else 'ANOTHER PAGE'} {p.page.url}")
    await p.page.locator(".hero .actions a").first.click()
    p.lines.append(f"- tap Ver produtos: {p.page.url}")
    link = p.page.locator(".nav__list li:nth-child(3) a")
    if await link.is_visible():
        await link.press("Enter")  # the page still glides: a tap would wait for it to stand
    p.lines.append(f"- tap Atletas in the bar: {p.page.url}")


@case("older browser: the picture of the hero follows by script", BOTH, old=True)
async def _(p):
    await p.wait(1000)
    where = "[getComputedStyle(document.querySelector('.hero__photo img')).transform, getComputedStyle(document.querySelector('.statement img')).transform].join(' ')"
    for y in (0, 200, 600, 1500, 3000):
        await p.do("y => __still.to(y)", y)
        await p.settle()
        await p.wait(100)
        p.lines.append(f"- at {y}: {await p.do(where)}")


@case("hero: the picture follows the page and the mouse", BOTH)
async def _(p):
    await p.wait(1000)
    where = "[...['.hero__photo img', '.statement img', '.row__thumb img'].map(s => getComputedStyle(document.querySelector(s)).transform), document.querySelector('.fx').className].join(' ')"
    for y in (0, 200, 600, 1500, 3000):
        await p.do("y => __still.to(y)", y)
        await p.settle()
        await p.wait(100)
        p.lines.append(f"- at {y}: {await p.do(where)}")
    await p.do("__still.to(0)")
    await p.settle()  # the page hears of a scroll on real time
    await p.wait(1000)
    p.away = 0
    for x in (100, 1300):
        await p.page.mouse.move(min(x, 380 if p.narrow else x), 300)
        await p.settle()
        p.lines.append(f"- the mouse at {x}: {await p.do(where)}")
