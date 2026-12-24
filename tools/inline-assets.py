#!/usr/bin/env python3
"""Make index.html self-contained: the shared parts (lib/) go into it, and the woff2 fonts and the grain PNG as data URIs.

Usage:  python tools/inline-assets.py            # rewrites index.html in place
        python tools/inline-assets.py --check    # writes nothing; exit 1 when a part in the page is not the file, or a file is not the one of the lock
Idempotent: url("...") references that are already data: URIs are left alone, and the parts are made again from their files.
Photos stay as files under assets/img/ (they are content, not chrome).

The parts: lib/ is a copy from apcanario/toolkit (ui/take.py there, with lib/lock.json). Nobody edits them in the page or in lib/.
docs/plans/sport-1/lib/ has the two parts of this site, tiles and gallery. When the toolkit has them, take them into lib/ and delete OWN here.
In the page each file is as it is, less its import line and the word `export`, in a block of its own: one script, no request.
"""
import base64
import hashlib
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
HTML = ROOT / "index.html"
LIB = ROOT / "lib"
OWN = ROOT / "docs/plans/sport-1/lib"  # the parts of this site, in the form of the library, until the toolkit has them
MIME = {".woff2": "font/woff2", ".png": "image/png", ".svg": "image/svg+xml"}
SCRIPT = re.compile(r'<script data-made-from="lib">.*?</script>', re.S)
STYLE = re.compile(r"/\* made from lib/lib\.css \*/.*?/\* end of lib/lib\.css \*/", re.S)


def read(path: pathlib.Path) -> str:
    return path.read_bytes().decode("utf-8").replace("\r\n", "\n")


def parts() -> tuple[str, str]:
    """The script and the style that the page holds."""
    core = read(LIB / "core.js")
    calls, out = ["mount", "sync"], [re.sub(r"^export ", "", core, flags=re.M).rstrip()]
    for path in [*sorted(p for p in LIB.glob("*.js") if p.name != "core.js"), *sorted(OWN.glob("*.js"))]:
        body, n = re.subn(r"^import \{[^}]*\} from '\./core\.js';\n", "", read(path), flags=re.M)
        if n != 1:
            raise SystemExit(f"{path.name}: one import line of core.js was expected")
        own = re.findall(r"^export function (\w+)", body, re.M)  # a call that the page makes: it goes out of the block
        body, name = re.sub(r"^export function ", "function ", body, flags=re.M).rstrip(), path.relative_to(ROOT).as_posix()
        out.append(f"const {{ {', '.join(own)} }} = (() => {{ // {name}\n{body}\nreturn {{ {', '.join(own)} }};\n}})();" if own else f"{{ // {name}\n{body}\n}}")
        calls += own
    left = [line for line in "\n".join(out).split("\n") if re.match(r"(import|export)\b", line)]
    if left or "</script" in "\n".join(out):
        raise SystemExit(f"a part has what the page cannot hold: {left}")
    script = ('<script data-made-from="lib">\n/* The shared parts of apcanario/toolkit. Made by tools/inline-assets.py from its files: change nothing here. */\n'
              "var parts = (function () {\n'use strict';\n" + "\n".join(out) + f"\nreturn {{ {', '.join(calls)} }};\n}})();\n</script>")
    return script, "/* made from lib/lib.css */\n" + read(LIB / "lib.css").rstrip() + "\n/* end of lib/lib.css */"


def locked() -> list[str]:
    """What take.py --check of the toolkit says, with no clone of it."""
    lock = json.loads(read(LIB / "lock.json"))
    there = {p.relative_to(LIB).as_posix() for p in LIB.rglob("*") if p.is_file()} - {"lock.json"}
    bad = [] if lock.get("repo") == "apcanario/toolkit" and re.fullmatch(r"[0-9a-f]{40}", lock.get("commit", "")) and lock.get("files") else ["lib/lock.json: it does not name the repo, a whole commit and a file"]
    for name, want in lock["files"].items():
        if name not in there:
            bad.append(f"lib/{name}: missing")
        elif hashlib.sha256((LIB / name).read_bytes()).hexdigest() != want:
            bad.append(f"lib/{name}: edited by hand. Change it in apcanario/toolkit and take it again")
    return bad + [f"lib/{name}: not in the lock" for name in sorted(there - set(lock["files"]))]


def check() -> list[str]:
    page, (script, style) = read(HTML), parts()
    bad = locked()
    for what, find, want in (("script", SCRIPT, script), ("style", STYLE, style)):
        got = find.findall(page)
        if len(got) != 1:
            bad.append(f"index.html: {len(got)} times the {what} of the shared parts, and not one time")
        elif got[0] != want:
            bad.append(f"index.html: the {what} of the shared parts is not the one of the files. Run tools/inline-assets.py")
    return bad


def main() -> None:
    if sys.argv[1:] == ["--check"]:
        bad = check()
        print("\n".join(bad) or "the shared parts in index.html are the files, and lib/ is as it came")
        raise SystemExit(1 if bad else 0)
    raw = HTML.read_bytes().decode("utf-8")
    text = raw.replace("\r\n", "\n")

    def repl(m: re.Match) -> str:
        rel = m.group(1)
        path = ROOT / rel
        if not path.exists():
            raise SystemExit(f"missing asset: {rel}")
        data = base64.b64encode(path.read_bytes()).decode("ascii")
        print(f"inlined {rel} ({path.stat().st_size // 1024} KB)")
        return f'url("data:{MIME[path.suffix]};base64,{data}")'

    new = re.sub(r'url\("(assets/(?:fonts|img)/[^"]+\.(?:woff2|png|svg))"\)', repl, text)
    script, style = parts()
    new = STYLE.sub(lambda _: style, SCRIPT.sub(lambda _: script, new))
    if "\r\n" in raw:  # the page keeps its line ends
        new = new.replace("\n", "\r\n")
    HTML.write_bytes(new.encode("utf-8"))
    print(f"index.html: {HTML.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
