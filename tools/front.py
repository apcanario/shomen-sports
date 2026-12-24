#!/usr/bin/env python3
"""The proof that a change of the page changes nothing that a visitor sees or does.

    python3 tools/front.py                   the check: looks and behaviour against the record. tools/check.py runs it
    python3 tools/front.py plant             planted faults: each one must be found
    python3 tools/front.py twice             the same page two times: 0 differences
    python3 tools/front.py write <commit>    make the record again, from a commit of main (never to make a red check green)
    python3 tools/front.py meant             write tools/front/record/meant.txt: the differences that are meant. Read each line of it
    --only a,b   states, cases or plants whose name begins with a or b      --shots <dir>   keep every picture

The record is of one commit of main. What differs from it is drawn again from that commit, on this machine, and compared with that:
another machine can draw another edge pixel. meant.txt is the exact list of what may differ since that commit; one line more or less is red.
Written on the way of apcanario/rdr tests/front/ (its clock and its idea of a record), in Python, because this repo has no npm.
"""
import asyncio
import base64
import collections
import difflib
import gzip
import hashlib
import itertools
import json
import os
import pathlib
import re
import subprocess
import sys
import threading
import time
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE / "front"))

from playwright.async_api import Error, async_playwright  # noqa: E402

RECORD = HERE / "front/record"
LOOKS, SAID, MEANT = RECORD / "looks.json.gz", RECORD / "said.txt", RECORD / "meant.txt"
STILL = (HERE / "front/still.js").read_text("utf-8")
SPECKS = range(9)
WORKERS = 2 * (os.cpu_count() or 2)
TYPES = {".html": "text/html", ".js": "text/javascript", ".css": "text/css", ".webp": "image/webp", ".png": "image/png", ".jpg": "image/jpeg",
         ".jpeg": "image/jpeg", ".ico": "image/x-icon", ".json": "application/json", ".xml": "application/xml", ".txt": "text/plain"}
# one raster thread and no partial tiles: else a picture of the same page differs by some edge pixels
ARGS = ["--disable-partial-raster", "--num-raster-threads=1", "--disable-gpu", "--disable-lcd-text", "--disable-skia-runtime-opts", "--font-render-hinting=none", "--disable-checker-imaging"]
phone = {"is_mobile": True, "has_touch": True}
SCREENS = {"360": {"viewport": {"width": 360, "height": 740}, **phone}, "390": {"viewport": {"width": 390, "height": 844}, **phone},
           "768": {"viewport": {"width": 768, "height": 1024}, **phone}, "1440": {"viewport": {"width": 1440, "height": 900}}}


class Site:
    """Serves the page of a folder or of a commit ("git:<commit>"), as GitHub Pages does. plant: text of index.html -> text."""

    def __init__(self, source=None, plant=None):
        self.commit, self.kept, self.asked = (source[4:] if source else None), {}, []
        if self.commit:
            names = subprocess.run(["git", "ls-tree", "-r", "--name-only", "-z", self.commit], cwd=ROOT, capture_output=True, check=True).stdout.decode()
            self.names = set(names.split("\0"))
        self.kept["index.html"] = self.read("index.html")
        if plant:
            was = self.kept["index.html"].decode().replace("\r\n", "\n")
            now = plant(was)
            if now == was:
                raise ValueError("the plant changes nothing")
            self.kept["index.html"] = now.encode()
        site = self

        class Handler(BaseHTTPRequestHandler):
            protocol_version = "HTTP/1.1"

            def do_GET(self):
                name = urllib.parse.unquote(urllib.parse.urlsplit(self.path).path).lstrip("/") or "index.html"
                there = site.there(name)
                body = b"" if not there or self.command == "HEAD" else site.read(name)
                self.send_response(200 if there else 404)
                self.send_header("content-type", TYPES.get(pathlib.Path(name).suffix.lower(), "application/octet-stream"))
                self.send_header("content-length", str(len(body)))
                self.send_header("cache-control", "max-age=600")
                self.end_headers()
                self.wfile.write(body)

            do_HEAD = do_GET

            def log_message(self, *args):
                pass

        class Server(ThreadingHTTPServer):
            daemon_threads = True
            request_queue_size = 128

            def handle_error(self, *args):  # a page that closes in the middle of a picture
                pass

        self.server = Server(("127.0.0.1", 0), Handler)
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        self.host = f"http://127.0.0.1:{self.server.server_address[1]}"

    def there(self, name):
        return name in self.names if self.commit else (ROOT / name).is_file() and ROOT in (ROOT / name).resolve().parents

    def read(self, name):
        if name not in self.kept:
            self.kept[name] = subprocess.run(["git", "show", f"{self.commit}:{name}"], cwd=ROOT, capture_output=True, check=True).stdout if self.commit else (ROOT / name).read_bytes()
        return self.kept[name]

    def close(self):
        self.server.shutdown()


class Page:
    """The page on one screen, with time held still. A visitor's hand: tap, key, mouse, wait."""

    def __init__(self, site, screen):
        self.site, self.screen, self.lines, self.asked, self.outside, self.was, self.away = site, screen, [], [], [], None, 1
        self.narrow = SCREENS[screen]["viewport"]["width"] < 720

    async def open(self, browser, low=False, script=True, old=False, at="", before=None):
        self.context = await browser.new_context(**SCREENS[self.screen], reduced_motion="reduce" if low else "no-preference", color_scheme="dark", java_script_enabled=script)
        self.page = page = await self.context.new_page()
        self.script = script

        async def route(r):  # nothing leaves this machine
            self.outside.append(r.request.url)
            await r.abort()
        await self.context.route(lambda url: not url.startswith((self.site.host, "data:", "about:")), route)
        page.on("request", lambda r: r.url.startswith("data:") or self.asked.append(r.url))
        page.on("console", lambda m: m.type == "error" and self.lines.append(f"    ERROR {m.text}"))
        page.on("pageerror", lambda e: self.lines.append(f"    ERROR {e}"))
        self.cdp = await self.context.new_cdp_session(page)
        await self.cdp.send("Animation.enable")
        await self.cdp.send("Animation.setPlaybackRate", {"playbackRate": 0})
        if script:
            await page.add_init_script(STILL)
            if old:  # a browser with no animations that follow the scroll
                await page.add_init_script("CSS.supports = () => false")
        if before:
            await page.goto(self.site.host + before)
        await page.goto(f"{self.site.host}/index.html{at}", wait_until="load")
        if script:
            await page.evaluate("document.fonts.ready.then(() => 0)")
            await self.settle()
        return self

    async def do(self, what, arg=None):
        return await self.page.evaluate(what, arg)

    async def settle(self):
        """What came of the last act is there; its effects stand at time 0."""
        await self.do("__still.rest()")
        # What the pointer is over is found again on real time after each scroll, so after an act it goes to the corner, where nothing answers.
        # Another place each time: the browser leaves out a move to the same one.
        if self.away:
            self.away = 3 - self.away
            await self.page.mouse.move(self.away, 1)
            await self.do("__still.rest()")

    async def wait(self, ms):
        await self.do("ms => __still.run(ms)", ms)
        await self.settle()

    async def spot(self, where):
        if not isinstance(where, str):
            return where
        box = await self.do("async s => { const e = document.querySelector(s); __still.show(e); await __still.rest(); const r = e.getBoundingClientRect(); return [r.x + r.width / 2, r.y + r.height / 2]; }", where)
        return box

    async def here(self, where):
        """Where it is on the screen now. Nothing scrolls to it: it can be out of sight."""
        return await self.do("s => { const r = document.querySelector(s).getBoundingClientRect(); return [r.x + r.width / 2, r.y + r.height / 2]; }", where)

    async def size(self, width, height):
        await self.page.set_viewport_size({"width": width, "height": height})
        await self.settle()

    async def quick(self, *where):
        """Taps with no time between them, where a finger would meet a page that scrolls."""
        await self.do("all => { for (const s of all) document.querySelector(s).click(); }", where)
        await self.settle()

    async def tap(self, where, finger=False):
        """With the mouse, on a phone too: a finger leaves a hover that comes and goes on real time. The case `a finger` has the real one."""
        x, y = await self.spot(where)
        await (self.page.touchscreen.tap(x, y) if finger else self.page.mouse.click(x, y))
        await self.settle()

    async def key(self, key):
        await self.page.keyboard.press(key)
        await self.settle()

    async def through(self):
        """Down the whole page and back: every part has come, every picture is there."""
        tall, step = await self.do("[document.documentElement.scrollHeight, innerHeight * .6]")
        y = 0
        while y < tall:
            await self.do("async y => { __still.to(y); await __still.frames(); await __still.run(20); }", y)
            y += step
        await self.do("__still.to(0)")
        await self.do("__still.pictures()")
        await self.wait(1500)

    # ---- for the cases: what an act changes, in lines ----
    async def tell(self, act, motion=True, less=()):
        now = await self.do("__still.state()")
        log = await self.do("__still.log()")
        self.lines.append(f"- {act}")
        moves = sorted({w for k, w in log if k == "motion"})
        self.lines += [f"    {k}: {w}" for k, w in log if k != "motion"]
        if self.was:
            self.lines += [f"    {k}: {self.was.get(k, 'none')} -> {now.get(k, 'none')}" for k in dict.fromkeys([*self.was, *now]) if self.was.get(k) != now.get(k) and k not in less]
        else:
            self.lines += [f"    {k}: {v}" for k, v in now.items() if k not in less]
        if motion:
            self.lines += [f"    moves {m}" for m in moves]
        self.was = now

    async def names(self):
        """The names that a screen reader gets."""
        nodes = (await self.cdp.send("Accessibility.getFullAXTree"))["nodes"]
        by, out = {n["nodeId"]: n for n in nodes}, []

        def walk(n, deep):
            role = n.get("role", {}).get("value", "")
            if not n.get("ignored") and role not in ("InlineTextBox", "none", "generic"):
                more = " ".join(f"{p['name']}={p['value'].get('value')}" for p in n.get("properties", []) if p["name"] not in ("focused", "url") and p["value"].get("value") not in (None, ""))
                out.append(f"{'  ' * deep}{role} {json.dumps(n.get('name', {}).get('value', ''), ensure_ascii=False)}{' ' + more if more else ''}")
                deep += 1
            for c in n.get("childIds", []):
                if c in by:
                    walk(by[c], deep)
        walk(nodes[0], 0)
        return out

    async def look(self, whole=True):
        await self.do("__still.pictures()")
        await self.settle()
        got = await self.do("__still.look()")
        bad = [f"{k} {w}" for k, w in await self.do("__still.log()") if k == "error"] + [line for line in self.lines if "ERROR" in line] + [f"outside: {u}" for u in self.outside]
        if bad:
            raise RuntimeError(f"{self.screen}: {bad[:3]}")
        return {"list": got["list"], "values": got["values"], "styles": got["styles"], "out": got["out"], "names": await self.names(),
                "png": await self.picture(whole)}

    async def picture(self, whole):
        """As page.screenshot(), with a quick PNG: it is compared, and seldom kept."""
        if self.script:  # all is drawn new: a layer that grew keeps the pixels of its old size. The whole page is taken from its top, so what is fixed stands there
            await self.do("""async whole => { const e = document.documentElement, y = scrollY; for (const z of ['1.01', '']) { e.style.zoom = z; await __still.frames(); }
              __still.to(whole ? 0 : y); await __still.frames(); await __still.frames(); }""", whole)
        how = {"format": "png", "optimizeForSpeed": True}
        if whole:
            size = (await self.cdp.send("Page.getLayoutMetrics"))["cssContentSize"]
            how |= {"captureBeyondViewport": True, "clip": {"x": 0, "y": 0, "width": size["width"], "height": size["height"], "scale": 1}}
        if self.script:
            await self.do("__still.photo(true)")
        png = base64.b64decode((await self.cdp.send("Page.captureScreenshot", how))["data"])
        if self.script:
            await self.do("async () => { await __still.frames(); __still.photo(false); }")
        return png


TIMES, TURN = [], None


GATE = []


async def pool(jobs, work):
    gate = GATE[0] if GATE else GATE.append(asyncio.Semaphore(WORKERS)) or GATE[0]  # one for the looks and the cases together

    async def one(job):
        async with gate:
            t = time.time()
            try:
                return await work(job)
            finally:
                TIMES.append((time.time() - t, job))
    return await asyncio.gather(*[one(j) for j in jobs])


from cases import CASES  # noqa: E402
from plants import PLANTS  # noqa: E402
from states import STATES  # noqa: E402

KEEP = {"shots": None}


async def look_all(site, ids):
    async def one(id):
        browser = next(TURN)
        screen, name = id.split(" ", 1)
        how, act = STATES[name][1:]
        whole = how.get("whole", True)
        p = await Page(site, screen).open(browser, **{k: v for k, v in how.items() if k != "whole"})
        try:
            if act:
                await act(p)
            if how.get("script", True):
                got = await p.look(whole)
            else:  # no script in the page, so none of the test either: the picture and the names
                await p.page.wait_for_timeout(300)
                got = {"list": [], "values": [], "styles": [], "out": {}, "names": await p.names(), "png": await p.picture(True)}
        except Exception as e:
            raise RuntimeError(f"{id}: {e}") from e
        finally:
            await p.context.close()
        if KEEP["shots"]:
            pathlib.Path(KEEP["shots"]).mkdir(parents=True, exist_ok=True)
            (pathlib.Path(KEEP["shots"]) / f"{id.replace(' ', '-')}{'-was' if site.commit else ''}.png").write_bytes(got["png"])
        return got
    return dict(zip(ids, await pool(ids, one)))


async def say_all(site, ids):
    async def one(id):
        browser = next(TURN)
        screen, name = id.split(" ", 1)
        how, act = CASES[name][1:]
        p = await Page(site, screen).open(browser, **how)
        try:
            await act(p)
        except Exception as e:
            raise RuntimeError(f"{id}: {e}") from e
        finally:
            await p.context.close()
        return "\n".join([f"## {id}", *p.lines, *[f"    OUTSIDE {u}" for u in p.outside]]).replace(site.host, "")
    return dict(zip(ids, await pool(ids, one)))


# ---- the record: values and styles are numbered one time ----
sha = lambda b: hashlib.sha256(b).hexdigest()[:16]


def pack(all, commit, version):
    values, styles, states = {}, {}, {}
    at = lambda m, v: m.setdefault(v, len(m))
    lists = {}
    for id, g in all.items():
        own = [at(styles, ",".join(str(at(values, g["values"][int(i)])) for i in row.split(","))) for row in g["styles"]]
        states[id] = {"png": sha(g["png"]), "names": [at(values, n) for n in g["names"]], "list": at(lists, "|".join(g["list"])),
                      "out": [[at(values, k), at(values, o[0]), at(values, o[1]), at(values, o[2]), own[o[3]]] for k, o in g["out"].items()]}
    text = json.dumps({"commit": commit, "chromium": version, "lists": list(lists), "values": list(values), "styles": list(styles), "states": states}, ensure_ascii=False, separators=(",", ":"))
    return gzip.compress(text.encode(), 9, mtime=0)


def unpack(body):
    r = json.loads(gzip.decompress(body))
    v = r["values"]
    return r["commit"], {id: {"sha": s["png"], "names": [v[n] for n in s["names"]], "list": r["lists"][s["list"]].split("|"), "values": v, "styles": r["styles"],
                              "out": {v[k]: [v[a], v[b], v[c], d] for k, a, b, c, d in s["out"]}} for id, s in r["states"].items()}


def differ(was, now):
    """[place, what, was, now] of one state, without the picture."""
    out = []
    a, b = was["out"], now["out"]
    rows = {}

    def style(g, i):
        key = (id(g["styles"]), i)
        if key not in rows:
            rows[key] = [g["values"][int(n)] for n in g["styles"][i].split(",")] if g["styles"][i] else []
        return rows[key]
    for k in dict.fromkeys([*a, *b]):
        if k not in a or k not in b:
            out.append((k, "place", "there" if k in a else "none", "there" if k in b else "none"))
            continue
        out += [(k, f, a[k][i], b[k][i]) for i, f in enumerate(("tag", "box", "words")) if a[k][i] != b[k][i]]
        x, y = style(was, a[k][3]), style(now, b[k][3])
        if x != y or was["list"] != now["list"]:
            x, y = dict(zip(was["list"], x)), dict(zip(now["list"], y))
            out += [(k, p, x.get(p, "none"), y.get(p, "none")) for p in dict.fromkeys([*x, *y]) if x.get(p) != y.get(p)]
    if was["names"] != now["names"]:
        d = [line for line in difflib.unified_diff(was["names"], now["names"], lineterm="", n=0) if line[0] in "+-" and line[:3] not in ("+++", "---")]
        out += [("names", "said", line[1:].strip(), "") if line[0] == "-" else ("names", "said", "", line[1:].strip()) for line in d]
    return out


async def same_picture(browser, a, b):
    """How many pixels differ by more than 16 of 255 in one colour. The edge of a layer is rounded another way from run to run: up to 67
    pixels by 13, and 2 by 76, were seen on one page drawn 8 times. So more than SPECKS of them is another picture. What is smaller is in the styles and boxes."""
    context = await browser.new_context()
    page = await context.new_page()
    try:
        return await page.evaluate("""async ([a, b]) => { const px = async s => { const i = await createImageBitmap(await (await fetch('data:image/png;base64,' + s)).blob()), c = new OffscreenCanvas(i.width, i.height).getContext('2d');
          c.drawImage(i, 0, 0); return [i.width, i.height, c.getImageData(0, 0, i.width, i.height).data]; }; const [x, y] = [await px(a), await px(b)];
          if (x[0] !== y[0] || x[1] !== y[1]) return -1; let n = 0; for (let i = 0; i < x[2].length; i += 4) if ([0, 1, 2].some(k => Math.abs(x[2][i + k] - y[2][i + k]) > 16)) n++; return n; }""",
                                   [base64.b64encode(a).decode(), base64.b64encode(b).decode()])
    finally:
        await context.close()


def lines_of(found):
    """found: {id: [(place, what, was, now)]}. One line for each kind of difference, with the states that have it."""
    by = {}
    for id, all in found.items():
        for place, what, a, b in all:
            by.setdefault(f"{place} | {what} | {a} -> {b}", []).append(id)
    return sorted(f"look {k}   ({len(ids)} states: {'; '.join(sorted(set(ids)))})" for k, ids in by.items())


def kind(line):
    """A line without the list of its states."""
    return line.split("   (")[0]


def said_lines(id, was, now):
    return [f"said {id} | {line}" for line in difflib.unified_diff(was.split("\n"), now.split("\n"), lineterm="", n=0) if not line.startswith(("+++", "---", "@@"))]


def meant():
    return [line for line in MEANT.read_text("utf-8").split("\n") if line]


async def against(browser, site, states, cases, may=()):
    """The page of `site` against the record; what differs, against the page of the record drawn here. Gives back lines.
    may: lines that are meant. A state or a case with no other difference than those is not drawn again."""
    commit, was = unpack(LOOKS.read_bytes())
    said = {c.split("\n")[0][3:]: c for c in SAID.read_text("utf-8").rstrip("\n").split("\n\n")}
    got, told = await asyncio.gather(look_all(site, states), say_all(site, cases))
    fine = {kind(m): m.split(" states: ")[-1][:-1].split("; ") for m in may if m.startswith("look ")}
    found, far, odd, lines = {}, [], [], []
    for i in states:
        d = differ(was[i], got[i]) if i in was and sha(got[i]["png"]) == was[i]["sha"] else None
        if d is None or any(i not in fine.get(kind(line), ()) for line in lines_of({i: d})):
            far.append(i)
        elif d:
            found[i] = d
    for i in cases:
        d = said_lines(i, said.get(i, ""), told[i])
        if any(line not in may for line in d) or i not in said:
            odd.append(i)
        else:
            lines += d
    if not far and not odd:
        return lines_of(found) + lines, got, told, (0, 0)
    old = Site(f"git:{commit}")
    here, heard = await asyncio.gather(look_all(old, far), say_all(old, odd))
    old.close()
    for i in far:
        d = differ(here[i], got[i])
        if here[i]["png"] != got[i]["png"] and (n := await same_picture(browser, here[i]["png"], got[i]["png"])) not in SPECKS:
            d.append(("picture", "pixels", "the picture", "another picture" if n > 0 else "a picture of another size"))
        if d:
            found[i] = d
    for i in odd:
        lines += said_lines(i, heard[i], told[i])
    return lines_of(found) + lines, got, told, (len(far), len(odd))


async def main(args):
    def opt(name):
        if name in args:
            i = args.index(name)
            return args.pop(i) and args.pop(i)
    only, KEEP["shots"] = opt("--only"), opt("--shots")
    command = args[0] if args else "check"
    wanted = lambda name: not only or any(name.startswith(o) or name.split(" ", 1)[-1].startswith(o) for o in only.split(","))
    states = [f"{s} {n}" for n, (on, *_) in STATES.items() for s in on.split()]
    cases = [f"{s} {n}" for n, (on, *_) in CASES.items() for s in on.split()]
    some_states, some_cases = [i for i in states if wanted(i)], [i for i in cases if wanted(i)]
    t0 = time.time()
    async with async_playwright() as p:
        try:
            browser = await p.chromium.launch(args=ARGS)
        except Error:
            if not os.environ.get("CI"):
                raise
            subprocess.run([sys.executable, "-m", "playwright", "install", "--with-deps", "chromium"], check=True)
            browser = await p.chromium.launch(args=ARGS)
        # one browser draws all its pages in one process: some of them side by side use the machine
        more = [browser, *[await p.chromium.launch(args=ARGS) for _ in range(min(4, os.cpu_count() or 1) - 1)]]
        global TURN
        TURN = itertools.cycle(more)
        took = lambda: f"{time.time() - t0:.0f} s"
        bad = 0
        if command == "write":
            commit = subprocess.run(["git", "rev-parse", "--verify", f"{args[1]}^{{commit}}"], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()
            site = Site(f"git:{commit}")
            got, told = await asyncio.gather(look_all(site, states), say_all(site, cases))
            RECORD.mkdir(exist_ok=True)
            LOOKS.write_bytes(pack(got, commit, browser.version))
            SAID.write_text("\n\n".join(told[i] for i in cases) + "\n", "utf-8")
            MEANT.write_text("", "utf-8")
            print(f"the record: {len(states)} states, {len(cases)} cases, from {commit}; {took()}")
        elif command == "twice":
            site = Site()
            one, x = await asyncio.gather(look_all(site, some_states), say_all(site, some_cases))
            two, y = await asyncio.gather(look_all(site, some_states), say_all(site, some_cases))
            found = {}
            for i in some_states:
                d = differ(one[i], two[i])
                if one[i]["png"] != two[i]["png"] and (n := await same_picture(browser, one[i]["png"], two[i]["png"])) not in SPECKS:
                    d.append(("picture", "pixels", "one", f"two, {n} pixels"))
                    if KEEP["shots"]:
                        (pathlib.Path(KEEP["shots"]) / f"{i.replace(' ', '-')}-one.png").write_bytes(one[i]["png"])
                if d:
                    found[i] = d
            lines = lines_of(found)
            lines += [line for i in some_cases for line in said_lines(i, x[i], y[i])]
            print("\n".join(line[:400] for line in lines[:60]))
            bad = len(lines)
            print(f"{len(some_states)} states and {len(some_cases)} cases two times: {bad} differences; {took()}")
        elif command == "plant":
            told = {c.split("\n")[0][3:] for c in SAID.read_text("utf-8").rstrip("\n").split("\n\n")}
            may = {kind(line) for line in meant()}
            chosen = [x for x in PLANTS if wanted(x[0])]
            sites = []
            for name, plant, see in chosen:
                if lost := [i for i in see if i not in states and i not in told] or not see:
                    raise SystemExit(f"{name}: no such state or case: {lost}")
                try:
                    sites.append(Site(None, plant))
                except ValueError as e:
                    raise SystemExit(f"{name}: {e}") from e

            async def look_for(job):
                site, (name, _, see) = job
                try:
                    lines, *_ = await against(browser, site, [i for i in see if i in states], [i for i in see if i in cases], meant())
                    got = {kind(line) for line in lines}
                    lines = [line for line in lines if kind(line) not in may]
                    # a repair that is lost again: a line that is meant for this case, and not there
                    lines += [f"lost: {m}" for m in meant() if m not in got and any(m.startswith(f"said {i} |") or m.startswith("look ") and i in m.split(" states: ")[-1][:-1].split("; ") for i in see)]
                except RuntimeError as e:
                    lines = [str(e)]
                site.close()
                print(f"{'found' if lines else 'NOT FOUND'}: {name}" + (f"\n    {lines[0][:220]}" if lines else ""), flush=True)
                return bool(lines)
            some = asyncio.Semaphore(4)

            async def one_of(job):
                async with some:
                    return await look_for(job)
            n = sum(await asyncio.gather(*[one_of(j) for j in zip(sites, chosen)]))
            bad = len(chosen) - n
            print(f"{n} of {len(chosen)} planted faults found; {took()}")
        elif command in ("check", "meant"):
            site = Site()
            may = meant()
            lines, _, _, again = await against(browser, site, some_states, some_cases, may if command == "check" else ())
            if command == "meant":
                MEANT.write_text("".join(f"{line}\n" for line in lines), "utf-8")
                print(f"{len(lines)} lines in {MEANT.relative_to(ROOT)}: read each one")
            else:
                kinds = {kind(x) for x in may}  # with --only the list of the states is a shorter one
                new, gone = [x for x in lines if x not in may and not (only and kind(x) in kinds)], [x for x in may if x not in lines] if not only else []
                bad = len(new) + len(gone)
                if len(new) + len(gone) > 60:  # what the list below does not show
                    kinds = collections.Counter(re.sub(r"[\d.]+", "0", " | ".join(x.split(" | ")[:2]))[:120] for x in new + gone)
                    print("\n".join(f"KIND, {n} times: {k}" for k, n in kinds.most_common(40)))
                print("\n".join([f"DIFFERENT {x[:600]}" for x in new[:int(os.environ.get("FRONT_LINES", 60))]] + [f"MEANT, AND NOT THERE {x[:300]}" for x in gone[:20]]))
                print(f"front: {'DIFFERENT, ' + str(bad) + ' lines' if bad else 'EQUAL'}: {len(some_states)} states with picture, words, names and styles, {len(some_cases)} cases of behaviour; "
                      f"{again[0]} states and {again[1]} cases drawn again from the commit of the record; {len(may)} differences are meant; {took()}; Chromium {browser.version}")
                if not some_states and not some_cases:
                    bad = 1
        else:
            raise SystemExit(f"no command {command}")
        for b in more:
            await b.close()
    if "FRONT_TIMES" in os.environ:  # the slowest
        print("\n".join(f"{t:5.1f} s {job}" for t, job in sorted(TIMES, reverse=True)[:25]), f"\n{sum(t for t, _ in TIMES):.0f} s in all")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(asyncio.run(main(sys.argv[1:])))
