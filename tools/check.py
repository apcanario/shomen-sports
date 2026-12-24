#!/usr/bin/env python3
"""The check of the gate: files parse, links of the page resolve, the page loads clean, behaviour holds,
and the page is what its record says (tools/front.py).

    python3 tools/check.py        # starts its own server on a free port and stops it; writes no file

Needs Playwright (requirements.txt) and its Chromium. In CI it installs Chromium when it is not there.
Exit 1 on any failure.
"""
import functools
import http.server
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
PAGE = "index.html"  # the one page of the site; archive/ and docs/explorations/ are frozen records
URL_ATTRS = ("href", "src", "data-src", "data-full", "poster")


class Refs(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids, self.urls, self.canonical = set(), [], ""

    def handle_starttag(self, tag, attrs):
        a = {k: v or "" for k, v in attrs}
        if "id" in a:
            self.ids.add(a["id"])
        if a.get("rel") == "canonical":
            self.canonical = a.get("href", "")
        self.urls += [a[k] for k in URL_ATTRS if k in a]
        if a.get("value", "").startswith("assets/"):  # a small picture: the value of its button is the large one
            self.urls.append(a["value"])
        if "srcset" in a:
            self.urls += [part.split()[0] for part in a["srcset"].split(",") if part.split()]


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
    html = (ROOT / PAGE).read_text(encoding="utf-8")
    refs = Refs()
    refs.feed(html)
    for url in sorted(set(refs.urls)):
        parts = urllib.parse.urlsplit(url)
        if parts.scheme or parts.netloc:
            continue
        if parts.path:
            if not (ROOT / urllib.parse.unquote(parts.path).lstrip("/")).is_file():
                bad.append(f"{PAGE}: no such file: {url}")
        elif parts.fragment and parts.fragment not in refs.ids:
            bad.append(f"{PAGE}: no element with id: {url}")
    if 'url("assets/' in html:
        bad.append(f'{PAGE}: url("assets/...) left: run tools/inline-assets.py')
    domain = (ROOT / "CNAME").read_text(encoding="utf-8").strip()
    if urllib.parse.urlsplit(refs.canonical).netloc not in (domain, f"www.{domain}"):
        bad.append(f"CNAME ({domain}) does not match the canonical address of {PAGE} ({refs.canonical})")
    made = subprocess.run([sys.executable, str(ROOT / "tools/inline-assets.py"), "--check"], capture_output=True, text=True)
    if made.returncode:
        bad += (made.stdout + made.stderr).strip().split("\n")
    print(f"static: {len(set(refs.urls))} references of {PAGE}, {len(bad)} failure(s)")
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
    """The page at phone and desktop width: no script or console error, no failed request, no overflow."""
    bad = []
    with sync_playwright() as p:
        browser = launch(p)
        for width, height in ((390, 844), (1280, 800)):
            page = browser.new_page(viewport={"width": width, "height": height}, reduced_motion="reduce")
            found = []
            page.on("pageerror", lambda e: found.append(f"script error: {e}"))
            page.on("console", lambda m: found.append(f"console: {m.text}") if m.type == "error" else None)
            page.on("requestfailed", lambda r: found.append(f"request failed: {r.url[:120]}"))
            page.on("response", lambda r: found.append(f"{r.status}: {r.url[:120]}") if r.status >= 400 else None)
            page.goto(f"{base}/{PAGE}", wait_until="networkidle")
            page.evaluate("document.querySelectorAll('img[loading=lazy]').forEach(i => i.loading = 'eager')")
            page.wait_for_load_state("networkidle")
            page.wait_for_timeout(300)
            over = page.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth")
            if over:
                found.append(f"horizontal overflow: {over}px")
            bad += [f"{PAGE} at {width}px: {line}" for line in found]
            page.close()
        browser.close()
    print(f"load: {PAGE} at 390px and 1280px, {len(bad)} failure(s)")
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
