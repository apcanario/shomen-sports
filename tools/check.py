#!/usr/bin/env python3
"""The check of the gate: files parse, links of the pages resolve, the pages load clean and ask no other server, the privacy
promise stands word for word, behaviour holds, and index.html is what its record says (tools/front.py).

    python3 tools/check.py        # starts its own server on a free port and stops it; writes no file

Needs Playwright (requirements.txt) and its Chromium. In CI it installs Chromium when it is not there.
Exit 1 on any failure.
"""
import functools
import http.server
import itertools
import json
import os
import pathlib
import subprocess
import sys
import threading
import urllib.parse
import xml.etree.ElementTree
from html.parser import HTMLParser

from playwright.sync_api import Error, sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
PAGE = "index.html"
PRIVACY = "privacy.html"
PAGES = (PAGE, PRIVACY)  # the pages of the site; docs/explorations/ is a frozen record
# Approved by Pedro on 27 December 2026, word for word and in this order. Change it only with his yes
PROMISE = [
    "Privacidade",
    "27 de dezembro de 2026",
    "O que recolho",
    "Nada. Não há contas, nem anúncios, estatísticas ou rastreio. Se me escreveres, recebo o teu endereço de email e o que escreves, e uso-os só para te responder e tratar da tua encomenda. Nunca vou recolher os teus dados. Nunca vou usar este site, nem nada do que faças nele, para treinar IA ou grandes modelos de linguagem. Isto vale para tudo o que publico.",
    "O que o alojamento vê",
    "O site está no GitHub. Como qualquer alojamento, o GitHub recebe o endereço da tua ligação quando abres uma página. Eu não o recebo.",
    "Alterações",
    "Essa promessa não muda. Se outra parte desta página mudar, o novo texto aparece neste endereço com uma nova data.",
    "Direitos de autor",
    "Todos os direitos reservados. Não podes usar o meu trabalho, nem qualquer parte dele, para treinar, testar ou melhorar modelos de IA ou de aprendizagem automática, nem fazer prospeção de textos e dados. Isto reserva os meus direitos ao abrigo do artigo 4.º, n.º 3, da Diretiva (UE) 2019/790. As partes que têm licença própria mantêm-na.",
]
URL_ATTRS = ("href", "src", "data-src", "data-full", "poster")


class Refs(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids, self.urls, self.canonical = set(), [], ""
        self.marks, self.foot_links, self.main_text = [], [], []
        self.open = {"head": 0, "main": 0, "footer": 0}

    def handle_starttag(self, tag, attrs):
        a = {k: v or "" for k, v in attrs}
        if tag in self.open:
            self.open[tag] += 1
        if tag == "meta" and a.get("name") == "tdm-reservation" and self.open["head"]:
            self.marks.append(a.get("content"))
        if tag == "a" and self.open["footer"]:
            self.foot_links.append(a.get("href"))
        if "id" in a:
            self.ids.add(a["id"])
        if a.get("rel") == "canonical":
            self.canonical = a.get("href", "")
        self.urls += [a[k] for k in URL_ATTRS if k in a]
        if a.get("value", "").startswith("assets/"):  # a small picture: the value of its button is the large one
            self.urls.append(a["value"])
        if "srcset" in a:
            self.urls += [part.split()[0] for part in a["srcset"].split(",") if part.split()]

    def handle_endtag(self, tag):
        if tag in self.open:
            self.open[tag] -= 1

    def handle_data(self, data):
        if self.open["main"] and data.strip():
            self.main_text.append(" ".join(data.split()))


def tracked(suffix):
    out = subprocess.run(["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard", f"*{suffix}"],
                         cwd=ROOT, capture_output=True, text=True, check=True).stdout
    return [ROOT / name for name in out.split("\0") if name and (ROOT / name).is_file()]


def static():
    """Failures that need no browser."""
    bad = []
    parsers = {".json": json.loads, ".xml": xml.etree.ElementTree.fromstring,
               ".py": lambda text: compile(text, "file", "exec")}
    for suffix, parse in parsers.items():
        for path in tracked(suffix):
            try:
                parse(path.read_text(encoding="utf-8-sig"))
            except (ValueError, SyntaxError, xml.etree.ElementTree.ParseError) as e:
                bad.append(f"{path.relative_to(ROOT)}: does not parse: {e}")
    domain = (ROOT / "CNAME").read_text(encoding="utf-8").strip()
    pages, count = {}, 0
    for name in PAGES:
        pages[name] = Refs()
        pages[name].feed((ROOT / name).read_text(encoding="utf-8"))
    for name, refs in pages.items():
        count += len(set(refs.urls))
        for url in sorted(set(refs.urls)):
            parts = urllib.parse.urlsplit(url)
            if parts.scheme or parts.netloc:
                continue
            path = urllib.parse.unquote(parts.path).removeprefix("./").lstrip("/")
            target = (path or PAGE) if parts.path else name  # "./" is index.html
            if not (ROOT / target).is_file():
                bad.append(f"{name}: no such file: {url}")
            elif parts.fragment and target in pages and parts.fragment not in pages[target].ids:
                bad.append(f"{name}: no element with id: {url}")
        if urllib.parse.urlsplit(refs.canonical).netloc not in (domain, f"www.{domain}"):
            bad.append(f"CNAME ({domain}) does not match the canonical address of {name} ({refs.canonical})")
        if refs.marks != ["1"]:
            bad.append(f'{name}: one <meta name="tdm-reservation" content="1"> must stand in the head')
        if refs.foot_links.count(PRIVACY) != 1:
            bad.append(f"{name}: one link to {PRIVACY} must stand in the foot")
    if pages[PRIVACY].main_text != PROMISE:
        bad.append(f"{PRIVACY}: not the approved words: {[t for t in pages[PRIVACY].main_text if t not in PROMISE] or 'one is missing, or the order is another'}")
    if 'url("assets/' in (ROOT / PAGE).read_text(encoding="utf-8"):
        bad.append(f'{PAGE}: url("assets/...) left: run tools/inline-assets.py')
    made = subprocess.run([sys.executable, str(ROOT / "tools/inline-assets.py"), "--check"], capture_output=True, text=True)
    if made.returncode:
        bad += (made.stdout + made.stderr).strip().split("\n")
    print(f"static: {count} references of {len(PAGES)} pages, {len(bad)} failure(s)")
    return bad


def launch(p):
    try:
        return p.chromium.launch()
    except Error:
        if not os.environ.get("CI"):
            raise
        subprocess.run([sys.executable, "-m", "playwright", "install", "--with-deps", "chromium"], check=True)
        return p.chromium.launch()


def loads(base):
    """Each page from phone to desktop width: no script or console error, no failed request, no other server asked, no overflow."""
    bad = []
    with sync_playwright() as p:
        browser = launch(p)
        for name, (width, height) in itertools.product(PAGES, ((320, 568), (390, 844), (1024, 768), (1280, 800), (1440, 900))):
            page = browser.new_page(viewport={"width": width, "height": height}, reduced_motion="reduce")
            found = []
            page.on("pageerror", lambda e: found.append(f"script error: {e}"))
            page.on("console", lambda m: found.append(f"console: {m.text}") if m.type == "error" else None)
            page.on("request", lambda r: found.append(f"asks another server: {r.url[:120]}") if not r.url.startswith((f"{base}/", "data:")) else None)
            page.on("requestfailed", lambda r: found.append(f"request failed: {r.url[:120]}"))
            page.on("response", lambda r: found.append(f"{r.status}: {r.url[:120]}") if r.status >= 400 else None)
            page.goto(f"{base}/{name}", wait_until="networkidle")
            page.evaluate("document.querySelectorAll('img[loading=lazy]').forEach(i => i.loading = 'eager')")
            page.wait_for_load_state("networkidle")
            page.wait_for_timeout(300)
            over = page.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth")
            if name == PRIVACY:
                seen = " ".join(page.locator("main").inner_text().split()).lower()  # the headings are drawn in capitals
                if seen != " ".join(PROMISE).lower() or not page.locator("main").is_visible():
                    found.append("the promise is not all on the screen")
            if not page.locator(f'footer a[href="{PRIVACY}"]').is_visible():
                found.append(f"the link to {PRIVACY} is not on the screen")
            if over:
                found.append(f"horizontal overflow: {over}px")
            bad += [f"{name} at {width}px: {line}" for line in found]
            page.close()
        browser.close()
    print(f"load: {', '.join(PAGES)} at 320, 390, 1024, 1280 and 1440px, {len(bad)} failure(s)")
    return bad


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def main():
    bad = static()
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=str(ROOT)))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{server.server_address[1]}"
    try:
        bad += loads(base)
        for line in bad:
            print(f"FAIL {line}")
        sys.stdout.flush()
        behaviour = subprocess.run([sys.executable, str(ROOT / "tools/motion-test.py"), base]).returncode
        behaviour += subprocess.run([sys.executable, str(ROOT / "tools/parts-test.py")]).returncode
        behaviour += subprocess.run([sys.executable, str(ROOT / "tools/front.py")]).returncode  # the page against its record
    finally:
        server.shutdown()
    print(f"check: {'FAIL' if bad or behaviour else 'OK'}")
    sys.exit(1 if bad or behaviour else 0)


if __name__ == "__main__":
    main()
