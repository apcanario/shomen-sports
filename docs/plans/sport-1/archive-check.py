#!/usr/bin/env python3
"""Is archive/ whole on another branch? It reads every file from there; it changes nothing. The plan: archive.md beside it.

    git fetch origin main archive-2026-12-24
    python3 docs/plans/sport-1/archive-check.py origin/archive-2026-12-24 [origin/main]     exit 1 when one file is not whole

1. Each file of archive/ on the second commit is on the branch, the same by git hash (none gone, none changed).
2. Each file is read from the branch, and its hash is worked out again from its bytes: what is there can be read.
3. Each page of the four phases: each file that it names is beside it on the branch.
"""
import hashlib
import posixpath
import re
import subprocess
import sys
import urllib.parse


def git(*args, given=None):
    return subprocess.run(["git", *args], capture_output=True, check=True, input=given).stdout


def tree(ref):
    out = {}
    for row in git("ls-tree", "-r", "-l", "-z", ref, "--", "archive").decode().split("\0"):
        if row:
            head, path = row.split("\t")
            out[path] = (head.split()[2], int(head.split()[3]))
    return out


def read(blobs):
    """Every blob, from the store: {hash: bytes}."""
    body, at, out = git("cat-file", "--batch", given="\n".join(blobs).encode() + b"\n"), 0, {}
    while at < len(body):
        end = body.index(b"\n", at)
        name, _, size = body[at:end].decode().split()
        out[name] = body[end + 1:end + 1 + int(size)]
        at = end + 2 + int(size)
    return out


branch, main = (sys.argv[1:] + ["origin/main"])[:2]
kept, here, bad = tree(branch), tree(main), []
if not kept:
    sys.exit(f"{branch} has no archive/: that proves nothing")
bad += [f"gone or changed: {p}" for p, f in here.items() if kept.get(p) != f]
bytes_of = read(sorted({b for b, _ in kept.values()}))
bad += [f"does not read back: {p}" for p, (b, n) in kept.items() if len(bytes_of[b]) != n or hashlib.sha1(b"blob %d\0" % n + bytes_of[b]).hexdigest() != b]
named = 0
for page in (p for p in kept if re.fullmatch(r"archive/phase-\d/[\w-]+\.html", p)):
    text = re.sub(r"<!--.*?-->", "", bytes_of[kept[page][0]].decode("utf-8"), flags=re.S)  # a row that waits for its photo is in a comment
    refs = set(re.findall(r'(?:href|src|data-src|data-full|poster)="([^"#?]+)', text)) | {u.split()[0] for s in re.findall(r'srcset="([^"]+)"', text) for u in s.split(",") if u.split()}
    for ref in refs:
        if ":" in ref or ref.startswith("//"):
            continue
        named += 1
        file = posixpath.normpath(posixpath.join(posixpath.dirname(page), urllib.parse.unquote(ref)))
        if file not in kept and not (ref == "/" or file + "/index.html" in kept):
            bad.append(f"{page}: names {ref}, and it is not there")
print("\n".join(bad[:40]))
print(f"{'NOT WHOLE' if bad else 'WHOLE'}: {branch} at {git('rev-parse', '--short', branch).decode().strip()} has {len(kept)} files of archive/, {sum(n for _, n in kept.values()) / 1e6:.1f} MB, "
      f"{len(bytes_of)} different ones; all read back; {len(here)} of them on {main}; {named} names in the old pages lead to a file")
sys.exit(1 if bad else 0)
