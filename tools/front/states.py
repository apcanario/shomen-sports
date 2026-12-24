"""What the page can look like. name: (screens, how it is opened, what a visitor does first). front.py takes the picture, the words,
the names for a screen reader, and each computed style of each element. `whole`: the whole page; else what the screen shows."""
IDS = ["kit", "cintos", "corta-vento", "tshirt"]
ALL, PHONES, TOUCH, DESK, BOTH = "360 390 768 1440", "360 390", "390 768", "1440", "390 1440"
tile = lambda n: f".tiles li:nth-child({n}) button"
thumb = lambda id, n: f"#prod-{id} .thumbs li:nth-child({n}) button"
close = lambda id: f"#prod-{id} .panel__head button"
GALLERY, SHUT, MORE, MENU = "#prod-kit .product__gallery > button", "dialog .modal__head button", "#compromisso .link-btn", ".nav__toggle"


# as a key does it: the ring shows
FOCUS = "async s => { const e = document.querySelector(s); __still.show(e); await __still.rest(); e.focus({ focusVisible: true, preventScroll: true }); await __still.rest(); }"


async def through(p):
    await p.through()


def does(*acts, wait=900):
    """Down the page and back, then each act: a place to tap, "key:<name>", "over:<place>", "down:<place>", "focus:<place>"."""
    async def go(p):
        await p.through()
        for a in acts:
            kind, _, where = a.partition(":") if a.startswith(("key:", "over:", "down:", "focus:")) else ("tap", "", a)
            if kind == "key":
                await p.key(where)
            elif kind == "tap":
                await p.tap(where)
            elif kind == "focus":
                await p.do(FOCUS, where)
            else:
                p.away = 0  # the mouse stays
                await p.page.mouse.move(*await p.spot(where))
                if kind == "down":
                    await p.page.mouse.down()
            await p.wait(wait)
    return go


def down(to, *acts):
    """Down the page and back, then to a place of it, then taps on what the screen shows there."""
    async def go(p):
        await p.through()
        await p.do("s => __still.to(scrollY + document.querySelector(s).getBoundingClientRect().top - 100)", to)
        await p.settle()  # the page hears of a scroll on real time
        await p.wait(900)
        for a in acts:
            await p.tap(await p.here(a))
            await p.wait(900)
    return go


part = {"whole": False}
STATES = {
    "first": (ALL, part, None),
    "after 3 s": (ALL, part, lambda p: p.wait(3000)),
    "all": (ALL, {}, through),
    **{f"open {id}": (ALL, {}, does(tile(n))) for n, id in enumerate(IDS, 1)},
    "open, then closed": (ALL, {}, does(tile(1), close("kit"))),
    "half open": (BOTH, {}, does(tile(1), wait=160)),
    "small picture 3": (ALL, {}, does(tile(1), thumb("kit", 3))),
    "small picture, windbreaker": (BOTH, {}, does(tile(3), thumb("corta-vento", 2))),
    "small picture, half": (BOTH, {}, does(tile(1), thumb("kit", 3), wait=100)),
    "gallery": (ALL, part, does(tile(1), GALLERY)),
    "gallery, its end": (BOTH, part, does(tile(1), GALLERY, "focus:dialog li:last-child a")),
    "more": (ALL, {}, does(MORE)),
    "more, half": (BOTH, {}, does(MORE, wait=200)),
    "more, then less": (BOTH, {}, does(MORE, MORE)),
    "menu": (PHONES, part, does(MENU)),
    "menu, half": ("390", part, does(MENU, wait=200)),
    "down the page": (ALL, part, down("#atletas")),
    "down the page, menu": (PHONES, part, down("#atletas", MENU)),
    # ---- the states of a control ----
    **{f"focus {k}": (on, part, does(*first, f"focus:{s}")) for k, on, first, s in [
        ("skip link", BOTH, [], ".skip-link"), ("logo", BOTH, [], ".nav__logo"), ("nav link", DESK, [], ".nav__list li:nth-child(2) a"), ("menu button", "390", [], MENU),
        ("menu link", "390", [MENU], ".nav__list li:nth-child(2) a"), ("button", BOTH, [], ".hero .actions a"), ("tile", BOTH, [], tile(2)), ("open tile", BOTH, [tile(2)], tile(2)),
        ("close", BOTH, [tile(1)], close("kit")), ("picture", BOTH, [tile(1)], "#prod-kit .product__gallery > a"), ("small picture", BOTH, [tile(1)], thumb("kit", 2)),
        ("chosen small picture", BOTH, [tile(1)], thumb("kit", 1)), ("whole gallery", BOTH, [tile(1)], GALLERY), ("gallery close", BOTH, [tile(1), GALLERY], SHUT),
        ("gallery picture", BOTH, [tile(1), GALLERY], "dialog li:nth-child(2) a"), ("more", BOTH, [], MORE), ("mail", BOTH, [], ".contact .actions a")]},
    **{f"over {k}": (DESK, part, does(*first, f"over:{s}")) for k, first, s in [
        ("nav link", [], ".nav__list li:nth-child(2) a"), ("button", [], ".hero .actions a"), ("tile", [], tile(2)), ("open tile", [tile(2)], tile(2)), ("close", [tile(1)], close("kit")),
        ("picture", [tile(1)], "#prod-kit .product__gallery > a"), ("small picture", [tile(1)], thumb("kit", 2)), ("chosen small picture", [tile(1)], thumb("kit", 1)),
        ("whole gallery", [tile(1)], GALLERY), ("size", [tile(1)], "#prod-kit .chips li:nth-child(3)"), ("gallery close", [tile(1), GALLERY], SHUT),
        ("gallery picture", [tile(1), GALLERY], "dialog li:nth-child(2) a"), ("more", [], MORE), ("athlete", [], ".roster li:nth-child(2) a"), ("mail", [], ".contact .actions a")]},
    **{f"down {k}": (DESK, part, does(*first, f"down:{s}")) for k, first, s in [
        ("tile", [], tile(2)), ("small picture", [tile(1)], thumb("kit", 2)), ("close", [tile(1)], close("kit")), ("more", [], MORE)]},
    # ---- a person who wants less motion ----
    "less: first": (ALL, {"low": True, "whole": False}, None),
    "less: all": (ALL, {"low": True}, through),
    "less: open": (ALL, {"low": True}, does(tile(1))),
    "less: small picture": (BOTH, {"low": True}, does(tile(1), thumb("kit", 3))),
    "less: gallery": (BOTH, {"low": True, "whole": False}, does(tile(1), GALLERY)),
    "less: more": (BOTH, {"low": True}, does(MORE)),
    "less: menu": ("390", {"low": True, "whole": False}, does(MENU)),
    # ---- other ways in ----
    "link to a product": (ALL, {"at": "#p-cintos"}, through),
    "link to a product that is not there": ("390", {"at": "#p-nada"}, through),
    "older browser": (BOTH, {"old": True}, through),
    "no script": (ALL, {"script": False}, None),
}
