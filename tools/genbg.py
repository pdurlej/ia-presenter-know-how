#!/usr/bin/env python3
"""genbg - generate abstract background images for iA Presenter decks.

Generate a local PNG that works offline. Run this with the assets directory
inside your package and paste the last output line into text.md.
Dependency-free (Python 3 stdlib only).

Usage:
    # a named palette into a package's assets/ folder
    python3 tools/genbg.py deck.iapresenter/assets --palette indigo

    # custom two-colour diagonal gradient
    python3 tools/genbg.py deck.iapresenter/assets --name cover --from 16223D --to 3A265C

    # list palettes
    python3 tools/genbg.py --list

Use a content block on its own line: /assets/<name>.png
"""
import argparse
import math
import os
import re
import struct
import sys
import zlib

PALETTES = {
    "indigo":  ("16223D", "3A265C"),
    "plum":    ("3A1C46", "F9615F"),
    "ink":     ("0A0C18", "283A5E"),
    "teal":    ("033A41", "02C39A"),
    "ember":   ("2B0B12", "F4774D"),
    "forest":  ("13241B", "5B8C5A"),
    "slate":   ("1B2430", "55657A"),
    "gold":    ("2A2008", "F4C95D"),
}


def _hex(c):
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))


def _png(path, w, h, fn):
    raw = bytearray()
    for y in range(h):
        raw.append(0)
        for x in range(w):
            raw += bytes(fn(x, y, w, h))

    def chunk(typ, data):
        return (struct.pack(">I", len(data)) + typ + data +
                struct.pack(">I", zlib.crc32(typ + data) & 0xffffffff))

    ihdr = struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)
    with open(path, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n" +
                chunk(b"IHDR", ihdr) +
                chunk(b"IDAT", zlib.compress(bytes(raw), 9)) +
                chunk(b"IEND", b""))


def _grad(c1, c2):
    def f(x, y, w, h):
        t = max(0.0, min(1.0, (x / w + y / h) / 2))
        # soft off-center radial glow for a less flat look
        g = 0.14 * math.exp(-(((x / w - 0.5) ** 2 + (y / h - 0.32) ** 2) * 6))
        return tuple(
            min(255, int(c1[i] + (c2[i] - c1[i]) * t) + int(g * (255, 200, 150)[i]))
            for i in range(3)
        )
    return f


def main(argv):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter,
                                     allow_abbrev=False)
    parser.add_argument("outdir", nargs="?")
    parser.add_argument("--list", action="store_true", help="show available palettes")
    parser.add_argument("--palette", choices=sorted(PALETTES))
    parser.add_argument("--from", dest="start", metavar="RRGGBB")
    parser.add_argument("--to", dest="end", metavar="RRGGBB")
    parser.add_argument("--name", help="filename stem inside the output directory")
    parser.add_argument("--size", default="1600x900", metavar="WIDTHxHEIGHT")
    args = parser.parse_args(argv)
    if args.list:
        print("palettes:", ", ".join(sorted(PALETTES)))
        return 0
    if not args.outdir:
        parser.error("provide a destination directory or use --list")
    if args.palette:
        if args.start is not None or args.end is not None:
            parser.error("choose either --palette or a pair of custom colors")
        colors = PALETTES[args.palette]
    else:
        colors = (args.start, args.end)
        if not all(re.fullmatch(r"[a-fA-F0-9]{6}", color or "") for color in colors):
            parser.error("provide --palette or both --from and --to as six hex digits")

    name = args.name if args.name is not None else (args.palette or "bg")
    if not name.strip() or name in (".", "..") or re.search(r'[/\\"\x00-\x1f]', name):
        parser.error("--name must be a filename stem without path separators or quotes")
    if not re.fullmatch(r"[1-9][0-9]*[xX][1-9][0-9]*", args.size):
        parser.error("--size needs positive dimensions, e.g. 1600x900")
    w, h = map(int, args.size.lower().split("x"))
    outdir = os.path.normpath(args.outdir)
    if os.path.islink(outdir):
        parser.error("use a real output directory instead of a symbolic link")
    path = os.path.join(outdir, f"{name}.png")
    if os.path.islink(path) or (os.path.lexists(path) and not os.path.isfile(path)):
        parser.error("output must be a regular PNG file inside the destination directory")
    try:
        os.makedirs(outdir, exist_ok=True)
        _png(path, w, h, _grad(*map(_hex, colors)))
    except OSError as error:
        parser.error(str(error))
    print(f"wrote {path}  ({w}x{h})")
    if os.path.basename(outdir) != "assets":
        print("Copy the PNG to the deck's assets/ directory first.")
    print("Paste this line into text.md:")
    print(f"/assets/{name}.png")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
