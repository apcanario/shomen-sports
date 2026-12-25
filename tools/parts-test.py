#!/usr/bin/env python3
"""The parts tiles and gallery of lib/, each on its bare markup and its examples, with no style.

    python3 tools/parts-test.py       # a few seconds; tools/check.py runs it

The site itself is held by tools/front.py. Here is what the contract (<part>.json) promises and the site does not use.
tools/parts/ has the markup: files of ui/lib/parts/ of apcanario/toolkit at the commit of lib/lock.json. A new commit there brings new ones.
"""
import json
import os
import pathlib
import subprocess
import sys

from playwright.sync_api import Error, sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
LIB, MARKUP = ROOT / "lib", ROOT / "tools/parts"
fails = []
LOG = "window.log = []; addEventListener('partchange', e => log.push(Object.entries(e.detail).filter(([k]) => k !== 'item').map(p => p.join('=')).join(' ')));"
OPEN = "(() => [...document.querySelectorAll('[data-el=tile]')].filter(t => t.getAttribute('aria-expanded') === 'true').map(t => t.value).join() + ' | ' + [...document.querySelectorAll('[data-el=panel]')].filter(p => !p.hidden).map(p => p.id).join() + ' | ' + document.querySelector('[data-el=place]').hasAttribute('data-open') + ' | ' + (document.activeElement.value || document.activeElement.localName))()"


def check(name, got, want=True):
    print(f"{'ok  ' if got == want else 'FAIL'} {name}" + ("" if got == want else f"\n     got  {got!r}\n     want {want!r}"))
    if got != want:
        fails.append(name)


def find(name):
    return LIB / name if (LIB / name).is_file() else None


def main():
    with sync_playwright() as p:
        try:
            browser = p.chromium.launch()
        except Error:
            if not os.environ.get("CI"):
                raise
            subprocess.run([sys.executable, "-m", "playwright", "install", "--with-deps", "chromium"], check=True)
            browser = p.chromium.launch()

        def page_of(markup, parts=(), before="", mount=True):
            """The markup alone on a page, with lib/ beside it as take.py writes it."""
            context = browser.new_context()
            page = context.new_page()
            page.errors = []
            page.on("pageerror", lambda e: page.errors.append(str(e)))
            start = "".join(f"import './lib/{x}.js';" for x in parts) + f"import * as core from './lib/core.js'; window.core = core; {before}; {'window.stop = core.mount(document);' if mount else ''}"

            def answer(route):
                path = route.request.url.split("copy.test/")[1]
                if path == "page.html":
                    script = f'<script>{LOG}</script>\n{markup}' + (f'<script type="module">{start}</script>' if parts else "")
                    return route.fulfill(content_type="text/html", body=f'<!doctype html><html lang="en"><meta charset="utf-8"><title>part</title>{script}</html>')
                file = path.startswith("lib/") and find(path[4:])
                return route.fulfill(content_type="text/css" if path.endswith("css") else "text/javascript", body=file.read_text("utf-8")) if file else route.fulfill(status=404, body="")
            context.route("http://copy.test/**", answer)
            page.goto("http://copy.test/page.html", wait_until="load")
            return page

        # ---- each file of a part is there and says the same; each example mounts with all elements of the contract ----
        for part in ("tiles", "gallery"):
            contract, guide = (json.loads((LIB / f"{part}{end}.json").read_text("utf-8")) for end in ("", ".guide"))
            check(f"{part}: the names in the contract and the guide", (contract["part"], guide["part"]), (part, part))
            need = [n for n, says in contract["elements"].items() if not says.startswith("optional")]
            for file, own in [(f"{part}.html", True), *[(e["markup"], False) for e in guide["examples"]]]:
                page = page_of((MARKUP / file).read_text("utf-8"), (part, "choice") if own else ())
                got = page.evaluate("need => need.filter(n => !document.querySelector(`[data-el=\"${n}\"]`)).join() + (globalThis[Symbol.for('toolkit.lib.roots')]?.size === 1)", need)
                check(f"{part}: {file} mounts, with each element", (got, page.errors), ("true", []))
                page.context.close()

        # ---- tiles ----
        bare = (MARKUP / "tiles.html").read_text("utf-8")
        page = page_of(bare, ["tiles"])
        check("tiles: at the start the markup is the state", page.evaluate(OPEN), "stove | tile-stove | true | body")
        page.click("[value=tent]")
        check("tiles: another tile takes its place", page.evaluate(OPEN), "tent | tile-tent | true | tent")
        page.click("[value=tent]")
        check("tiles: the same tile closes it", page.evaluate(OPEN), " |  | false | tent")
        page.focus("[value=lamp]")
        page.keyboard.press("Enter")
        page.click("#tile-lamp [data-el=close]")
        check("tiles: the close button, and the focus goes to the tile", page.evaluate(OPEN), " |  | false | lamp")
        page.keyboard.press("Space")
        page.evaluate("document.activeElement.blur()")
        page.keyboard.press("Escape")
        check("tiles: Escape from anywhere, and the focus goes to the tile", page.evaluate(OPEN), " |  | false | lamp")
        page.keyboard.press("Escape")
        check("tiles: one event for each change, before it", page.evaluate("log"),
              ["value=tent open=true by=tile", "value=tent open=false by=tile", "value=lamp open=true by=tile", "value=lamp open=false by=close", "value=lamp open=true by=tile", "value=lamp open=false by=key"])
        page.evaluate("document.querySelector('[data-part]').addEventListener('partchange', e => e.preventDefault())")
        page.click("[value=tent]")
        check("tiles: the app refuses", page.evaluate(OPEN), " |  | false | tent")
        page.context.close()

        page = page_of(bare + '<dialog id="d"><p>x</p></dialog>', ["tiles"])
        page.evaluate("document.querySelector('#d').showModal()")
        page.keyboard.press("Escape")
        check("tiles: Escape closes a dialog, and not what is behind it", page.evaluate(f"[document.querySelector('#d').open, {OPEN}.split(' |')[0]]"), [False, "stove"])
        page.evaluate("document.querySelector('[value=stove]').disabled = true")
        page.click("#tile-stove [data-el=close]")
        check("tiles: a tile that is off now can still close", page.evaluate(OPEN).split(" |")[0], "")
        page.click("[value=stove]", force=True)
        check("tiles: a tile that is off does not open", page.evaluate(OPEN).split(" |")[0], "")
        page.evaluate("(() => { const t = document.querySelector('[value=lamp]'); t.setAttribute('aria-expanded', 'true'); core.sync(document.querySelector('[data-part]')); })()")
        check("tiles: the app writes the state and calls sync", page.evaluate(OPEN)[:25], "lamp | tile-lamp | true |")
        page.context.close()

        page = page_of(bare.replace('data-part="tiles"', 'data-part="tiles" data-controlled'), ["tiles"])
        was = page.evaluate("document.body.innerHTML")
        page.click("[value=stove]")
        check("tiles, controlled: nothing is written, the event comes", (page.evaluate("document.body.innerHTML") == was, page.evaluate("log")), (True, ["value=stove open=false by=tile"]))
        page.context.close()

        sheet = '<dialog id="more" data-part="sheet"><h3 data-el="heading">More</h3><button type="button" data-el="close">Close</button></dialog><button type="button" data-opens="more">More</button>'
        page = page_of(bare.replace("in four minutes.</p>", f"in four minutes.</p>{sheet}"), ["tiles", "sheet"])
        page.click("[data-opens]")
        page.click("#more [data-el=close]")
        check("tiles: the close button of a sheet in a panel closes the sheet alone", page.evaluate(f"[document.querySelector('#more').open, {OPEN}.split(' |')[0]]"), [False, "stove"])
        page.evaluate("document.body.insertAdjacentHTML('beforeend', document.querySelector('[data-part=tiles]').outerHTML.replaceAll('tile-', 'two-').replaceAll('id=\"more\"', 'id=\"more2\"'))")
        page.locator("[value=tent]").nth(1).click()
        check("tiles: markup that comes later works, and is a part of its own", page.evaluate("[...document.querySelectorAll('[data-el=tile][aria-expanded=true]')].map(t => t.value)"), ["stove", "tent"])
        page.keyboard.press("Escape")
        check("tiles: of two, Escape closes the one with the focus", page.evaluate("[...document.querySelectorAll('[data-el=tile][aria-expanded=true]')].map(t => t.value)"), ["stove"])
        page.context.close()

        # an app that draws the part again in its listener: what it drew is the state, and the focus is not lost
        page = page_of(f'<div id="app">{bare}</div>', ["tiles"])
        page.evaluate("""document.addEventListener('partchange', e => { const el = e.target; el.id = 'mine'; const now = el.cloneNode(true);
          for (const t of now.querySelectorAll('[data-el=tile]')) t.setAttribute('aria-expanded', e.detail.open && t.value === e.detail.value); el.replaceWith(now); })""")
        page.evaluate("document.querySelector('[data-part]').id = 'mine'")
        page.click("[value=tent]")
        check("tiles: an app that draws the part again", page.evaluate(OPEN), "tent | tile-tent | true | tent")
        page.context.close()

        # a place that folds: the panel stays in it until the fold has ended, and nobody can use it any more
        page = page_of('<style>[data-el=place] { opacity: 1; transition: opacity .4s; } [data-el=place]:not([data-open]) { opacity: 0; }</style>' + bare, ["tiles"])
        there = "(p => `${p.checkVisibility()} ${p.inert}`)(document.querySelector('#tile-stove'))"
        fold = lambda *more: page.evaluate("async ([there, more]) => { const t = document.querySelector('[value=stove]'), out = []; t.click(); out.push(eval(there)); for (const m of more) { document.querySelector(`[value=${m}]`).click(); out.push(eval(there)); }"
                                           " await new Promise(done => setTimeout(done, 700)); return [...out, eval(there)]; }", [there, list(more)])
        check("tiles: a place that folds keeps its panel until the end", fold(), ["true true", "false false"])
        page.evaluate("document.querySelector('[value=stove]').click()")
        page.wait_for_timeout(500)
        check("tiles: opened again in the fold, it stays", fold("stove"), ["true true", "true false", "true false"])
        check("tiles: another one in the fold takes its place at once", fold("tent"), ["true true", "false false", "false false"])
        page.close()

        # ---- gallery ----
        bare = (MARKUP / "gallery.html").read_text("utf-8")
        seen = "(() => { const g = document.querySelector('[data-part=gallery]'), i = g.querySelector('[data-el=picture]'), f = g.querySelector('[data-el=full]'), n = [...g.querySelectorAll('[data-el=item]')].findIndex(b => b.value === i.getAttribute('src')); return `${n} ${i.alt} ${f.getAttribute('href') === i.getAttribute('src')} ${g.hasAttribute('data-changing')}`; })()"
        page = page_of(bare, ["choice", "gallery"])
        page.click("[data-el=item] >> nth=1")
        page.wait_for_function("!document.querySelector('[data-changing]')")
        check("gallery: a small one brings its file, its words and its link", page.evaluate(seen), "1 The tent with its door open true false")
        page.keyboard.press("ArrowRight")
        page.wait_for_function("!document.querySelector('[data-changing]')")
        check("gallery: an arrow key too", page.evaluate(seen), "2 The tent in its bag true false")
        page.evaluate("document.querySelector('[data-part=choice]').insertAdjacentHTML('afterend', '<div data-part=\"choice\" id=\"size\"><button data-el=\"item\" value=\"s\">S</button><button data-el=\"item\" value=\"m\">M</button></div>')")
        page.click("#size button")
        check("gallery: another choice in it is not its own", page.evaluate(seen), "2 The tent in its bag true false")
        page.evaluate("""window.end = {}; document.querySelector('[data-part=gallery]').addEventListener('partchange', e => { if (e.target === e.currentTarget) e.detail.until = new Promise((ok, no) => { end[[...document.querySelectorAll('[data-el=item]')].indexOf(e.detail.item)] = { ok, no }; }); })""")
        page.click("[data-el=item] >> nth=0")
        check("gallery: it waits for the promise", page.evaluate(seen), "2 The tent in its bag true true")
        page.click("[data-el=item] >> nth=1")
        page.evaluate("end[0].ok()")
        check("gallery: of two fast taps the first one does not come", page.evaluate("Promise.resolve().then(() => 0)") == 0 and page.evaluate(seen), "2 The tent in its bag true true")
        page.evaluate("end[1].no(new Error('the fold failed'))")
        page.wait_for_function("!document.querySelector('[data-changing]')")
        check("gallery: the second one comes, also when the promise fails", (page.evaluate(seen), page.errors), ("1 The tent with its door open true false", []))
        page.evaluate("(async () => { const { show } = await import('./lib/gallery.js'); const g = document.querySelector('[data-part=gallery]'); show(g, g.querySelectorAll('[data-el=item]')[1]); })()")
        page.wait_for_function("document.querySelector('[data-changing]')")
        check("gallery: show() brings the chosen one again", page.evaluate(seen), "1 The tent with its door open true true")
        page.context.close()

        page = page_of(bare, ["choice", "gallery"])
        page.evaluate("document.querySelector('[data-part=gallery]').addEventListener('partchange', e => { if (e.target === e.currentTarget) e.preventDefault(); })")
        page.click("[data-el=item] >> nth=2")
        check("gallery: the app refuses", page.evaluate(seen), "0 The tent on a field, closed true false")
        page.context.close()
        page = page_of(bare.replace('value="', 'data-full="whole.jpg" data-alt="Other words" value="'), ["choice", "gallery"])
        page.click("[data-el=item] >> nth=1")
        page.wait_for_function("!document.querySelector('[data-changing]')")
        check("gallery: its own words and link", page.evaluate("[document.querySelector('[data-el=picture]').alt, document.querySelector('[data-el=full]').getAttribute('href')]"), ["Other words", "whole.jpg"])
        held = []
        page.route("**/late.svg", lambda r: held.append(r))
        page.evaluate("document.querySelectorAll('[data-el=item]')[2].value = 'late.svg'")
        page.click("[data-el=item] >> nth=2")
        page.wait_for_timeout(1000)  # the timer of the site's old part gave up after .6 s, and the old picture came back under the new words
        check("gallery: a file that is late: it still says that it changes", (len(held), page.evaluate("document.querySelector('[data-part=gallery]').hasAttribute('data-changing')")), (1, True))
        held[0].fulfill(content_type="image/svg+xml", body='<svg xmlns="http://www.w3.org/2000/svg" width="8" height="6"/>')
        page.wait_for_function("!document.querySelector('[data-changing]')", timeout=2000)
        check("gallery: and stops when it is there", page.evaluate("document.querySelector('[data-el=picture]').naturalWidth"), 8)
        page.evaluate("document.querySelectorAll('[data-el=item]')[0].value = 'not-there.jpg'")
        page.click("[data-el=item] >> nth=0")
        page.wait_for_function("document.querySelector('[data-el=picture]').getAttribute('src') === 'not-there.jpg' && !document.querySelector('[data-changing]')", timeout=2000)
        check("gallery: a file that does not come: it stops too", page.errors, [])
        page.context.close()
        browser.close()
    print(f"\n{len(fails)} failure(s)")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
