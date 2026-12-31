#!/usr/bin/env python3
"""ialint - a linter for iA Presenter decks.

Checks a directory or ZIP .iapresenter package (or a bare .md file) for
rendering problems, offline portability and presentation quality.

Usage:
    python3 tools/ialint.py DECK.iapresenter [MORE ...]
    python3 tools/ialint.py path/to/text.md
    python3 tools/ialint.py --help

Exit code: 1 if any ERROR-level finding, else 0. Use --strict to also fail on
warnings.

Suppressing rules (for files that are deliberately wrong, e.g. an anti-pattern
catalogue):

    <!-- ialint-disable -->               disable every rule in this file
    <!-- ialint-disable E001,W106 -->     disable only these codes in this file
    <!-- ialint-disable-next-line E001 -->  disable for the following line only

Put the comment anywhere in the file; it is an HTML comment, so it stays
invisible in rendered Markdown and in iA Presenter.

Rule reference:
  ERRORS (rendering or offline portability)
    E001  table row is TAB-indented  -> renders as a code block, not a grid
    E002  code fence is TAB-indented or has no matching closing fence
    E003  local media does not use a package or theme content block
    E004  remote media needs a network connection
    E005  media path "/assets/..." has no matching file in the package
    E006  Markdown image wraps a Presenter path -> use the path on its own line
  WARNINGS (renders, but weaker)
    W101  Markdown image has empty alt text
    W102  image line is TAB-indented -> keep images flush-left
    W103  line indented with spaces -> use a real TAB for slide content
    W104  deck ends on "Thank you" / "Questions" -> close on an action instead
    W105  generic slide title (Overview, Agenda, Conclusion ...) -> make it assert
    W106  more than 6 list items in one block -> too many bullets
  PACKAGE
    E010  text.md is missing or unreadable
    E011  info.json is missing, unreadable or malformed
    E012  unreadable input or invalid .iapresenter archive
    E013  directory package lacks the assets/ folder required on macOS
    W110  info.json has no template / preset
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import re
import stat
import sys
from urllib.parse import unquote
import zipfile
import zlib

IMG_RE = re.compile(
    r'!\[(?P<alt>[^\]]*)\]\((?P<path>(?:[^()"\n]|\([^()\n]*\))+?)(?:\s+"[^"]*")?\)')
MEDIA_EXT = r'\.(?:a?png|jpe?g|gif|webp|svg|tiff?|pdf|mov|mp4)'
BARE_IMG_RE = re.compile(
    rf'^[ \t]*(?P<path>(?:(?:/|\./)?(?:assets|Theme)/[^"\n]+|[\w./%-]+){MEDIA_EXT}'
    rf'|https?://[^\s"]+{MEDIA_EXT}(?:[?#][^\s"]*)?)(?:\s+"[^"]*")?\s*$', re.IGNORECASE)
TABLE_TAB_RE = re.compile(r'^\t+[ \t]*\|.*\|')
CODE_TAB_RE = re.compile(r'^\t+[ \t]*(```|~~~)')
FENCE_RE = re.compile(r'^(`{3,}|~{3,})')
INLINE_CODE_RE = re.compile(r'(?<!`)(`+)(?!`).+?(?<!`)\1(?!`)')
HEADING_RE = re.compile(r'^(#{1,6})\s+(?P<text>.+?)\s*$')
LIST_RE = re.compile(r'^\t+[ \t]*([-*+]|\d+\.)\s+\S')
SPACE_INDENT_RE = re.compile(r'^ {1,}\S')
CLOSING_RE = re.compile(
    r'^(?:thank you\b|thanks\b|(?:any )?questions[?!. ]*$|q\s*&\s*a\b)', re.IGNORECASE)
DISABLE_NEXT_RE = re.compile(r'<!--\s*ialint-disable-next-line(?:\s+([A-Za-z0-9,\s]+?))?\s*-->')
DISABLE_FILE_RE = re.compile(r'<!--\s*ialint-disable(?!-next-line)(?:\s+([A-Za-z0-9,\s]+?))?\s*-->')
GENERIC_TITLES = {
    "overview", "agenda", "introduction", "intro", "conclusion", "summary",
    "background", "key metrics", "next steps", "solution overview", "about us",
    "thank you", "questions",
}

LEVEL_ERROR = "ERROR"
LEVEL_WARN = "WARN"


def _codes(group: str | None) -> set[str]:
    """Parse the code list of an ialint-disable directive; bare directive = all."""
    if not group or not group.strip():
        return {"*"}
    return {c.strip().upper() for c in group.split(",") if c.strip()}


class Finding:
    __slots__ = ("line", "code", "level", "msg")

    def __init__(self, line, code, level, msg):
        self.line = line
        self.code = code
        self.level = level
        self.msg = msg


def lint_text(md: str, bundled: set[str] | None = None) -> list[Finding]:
    """Lint the Markdown body of a deck. `bundled` is the set of file paths
    present in the package (root-relative, e.g. "/assets/x.png"); pass None to
    skip the bundled-file existence check (E005)."""
    out: list[Finding] = []
    lines = md.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    fence = None
    fence_start = 0
    list_run = 0
    list_run_start = 0
    last_visible = None  # (lineno, text) of last heading or tabbed line

    # Apply suppressions after scanning so a file directive can appear anywhere.
    file_disabled: set[str] = set()
    line_disabled: dict[int, set[str]] = {}

    def flush_list():
        nonlocal list_run
        if list_run > 6:
            out.append(Finding(list_run_start, "W106", LEVEL_WARN,
                               f"{list_run} list items in one block; keep it to ~6 or fewer"))
        list_run = 0

    for i, raw in enumerate(lines, start=1):
        # A shorter or different marker inside a code sample is still code.
        marker = FENCE_RE.match(raw)
        if fence:
            if marker and marker[0].startswith(fence) and not raw[marker.end():].strip():
                fence = None
            continue
        if marker:
            flush_list()
            fence = marker[0]
            fence_start = i
            continue
        if raw.startswith("//"):
            continue
        prose = INLINE_CODE_RE.sub(" ", raw)
        for m in DISABLE_FILE_RE.finditer(prose):
            file_disabled |= _codes(m.group(1))
        for m in DISABLE_NEXT_RE.finditer(prose):
            line_disabled.setdefault(i + 1, set()).update(_codes(m.group(1)))

        if CODE_TAB_RE.match(raw):
            out.append(Finding(i, "E002", LEVEL_ERROR,
                               "fenced code block is TAB-indented; keep it flush-left or the fence breaks"))
        stripped = raw.strip()

        # list-run tracking
        if LIST_RE.match(raw):
            if list_run == 0:
                list_run_start = i
            list_run += 1
        elif stripped == "":
            pass  # blank lines don't break a list run for our purposes
        else:
            flush_list()

        # E001 tab-indented table
        if TABLE_TAB_RE.match(raw):
            out.append(Finding(i, "E001", LEVEL_ERROR,
                               "table row is TAB-indented; iA renders it as code, not a grid (keep tables flush-left)"))

        # images via markdown ![alt](path)
        for m in IMG_RE.finditer(prose):
            path = unquote(m.group("path").strip())
            _check_image_path(out, i, path, bundled, markdown=True)
            if not m.group("alt").strip():
                out.append(Finding(i, "W101", LEVEL_WARN,
                                   "image has empty alt text; describe meaningful images with alt:"))
            if raw.startswith("\t"):
                out.append(Finding(i, "W102", LEVEL_WARN,
                                   "image line is TAB-indented; keep images flush-left"))

        # bare content-block image line (path on its own line)
        bm = BARE_IMG_RE.match(raw)
        if bm and not stripped.startswith(("-", "*")):
            path = bm.group("path")
            if raw.startswith("\t"):
                out.append(Finding(i, "W102", LEVEL_WARN,
                                   "image line is TAB-indented; keep images flush-left"))
            _check_image_path(out, i, path, bundled)

        # W103 space indentation for would-be slide content
        if SPACE_INDENT_RE.match(raw) and not stripped.startswith(("-", "*", "+", ">", "[", "#", "|")):
            out.append(Finding(i, "W103", LEVEL_WARN,
                               "line is indented with spaces; use a real TAB for slide content"))

        # headings: generic-title check + track last visible
        hm = HEADING_RE.match(raw)
        if raw.rstrip() == "---":
            last_visible = None
        elif hm:
            text = hm.group("text")
            last_visible = (i, text)
            if text.strip().lower().rstrip("?.!") in GENERIC_TITLES:
                out.append(Finding(i, "W105", LEVEL_WARN,
                                   f'generic slide title "{text}"; make it assert something'))
        elif raw.startswith("\t") and stripped:
            last_visible = (i, stripped)

    flush_list()
    if fence:
        out.append(Finding(fence_start, "E002", LEVEL_ERROR,
                           f"unclosed code fence; add a matching {fence} at the left margin"))

    # W104 weak closing
    if last_visible and CLOSING_RE.search(last_visible[1]):
        out.append(Finding(last_visible[0], "W104", LEVEL_WARN,
                           'deck ends on "Thank you / Questions"; close on a concrete action or landing line'))

    def suppressed(f: Finding) -> bool:
        if "*" in file_disabled or f.code in file_disabled:
            return True
        here = line_disabled.get(f.line)
        return bool(here) and ("*" in here or f.code in here)

    return [f for f in out if not suppressed(f)]


def _check_image_path(out, line, path, bundled, *, markdown=False):
    low = path.lower()
    if low.startswith(("http://", "https://")):
        out.append(Finding(line, "E004", LEVEL_ERROR,
                           "remote media requires a connection; bundle it under /assets/ for offline use"))
        return
    if not path.startswith(("/assets/", "/Theme/")):
        relative = path[2:] if path.startswith("./") else path
        example = ("/" + relative if relative.startswith(("assets/", "Theme/"))
                   else "/assets/" + os.path.basename(path))
        out.append(Finding(line, "E003", LEVEL_ERROR,
                           f'for offline media, put {example} on its own line'))
        return
    if markdown:
        out.append(Finding(line, "E006", LEVEL_ERROR,
                           f'put {path} on its own line without ![](...); use alt: on the next line'))
    if path.startswith("/assets/") and bundled is not None and path not in bundled:
        out.append(Finding(line, "E005", LEVEL_ERROR,
                           f'media "{path}" is not bundled in the package'))


def collect_bundled(pkg_dir: str) -> set[str]:
    """Only regular files travel with a deck. Never read a linked file or a pipe."""
    found = set()
    for root, _dirs, files in os.walk(pkg_dir):
        for f in files:
            file = Path(root, f)
            if not file.is_symlink() and file.is_file():
                found.add("/" + file.relative_to(pkg_dir).as_posix())
    return found


def _archive_files(archive: zipfile.ZipFile) -> set[str]:
    """Read the ZIP index without choosing between duplicate package members."""
    found = set()
    for item in archive.infolist():
        if item.is_dir():
            continue
        path = "/" + item.filename
        if path in found:
            raise ValueError(f"duplicate archive entry: {item.filename}")
        if item.create_system == 3 and stat.S_IFMT(item.external_attr >> 16) not in (0, stat.S_IFREG):
            raise ValueError(f"expected a regular file: {item.filename}")
        found.add(path)
    return found


def _lint_package_files(path, bundled, read):
    """Apply identical checks to a directory and an archive without extracting media."""
    out: list[Finding] = []
    text_md = os.path.join(path, "text.md")
    if "/text.md" not in bundled:
        out.append(Finding(0, "E010", LEVEL_ERROR, "package is missing text.md"))
        return out, path
    if "/info.json" not in bundled:
        out.append(Finding(0, "E011", LEVEL_ERROR, "package is missing info.json"))
    else:
        try:
            info = json.loads(read("info.json").decode("utf-8-sig"))
            if not isinstance(info, dict):
                raise ValueError("expected a JSON object")
            block = info.get("net.ia.presenter", {})
            if not isinstance(block, dict):
                raise ValueError("net.ia.presenter must be an object")
            if not block.get("template") and not block.get("preset"):
                out.append(Finding(0, "W110", LEVEL_WARN,
                                   "info.json has no template/preset; the deck falls back to the default theme"))
        except (ValueError, OSError) as e:
            out.append(Finding(0, "E011", LEVEL_ERROR, f"invalid info.json: {e}"))
    try:
        body = read("text.md").decode("utf-8-sig")
    except (OSError, UnicodeError) as e:
        out.append(Finding(0, "E010", LEVEL_ERROR, f"cannot read text.md: {e}"))
        return out, path
    out.extend(lint_text(body, bundled=bundled))
    return out, text_md


def lint_package(path: str) -> tuple[list[Finding], str]:
    """Lint a .iapresenter directory or a ZIP with text.md and info.json at its root."""
    if os.path.isdir(path):
        findings, label = _lint_package_files(
            path, collect_bundled(path), lambda name: Path(path, name).read_bytes())
        assets = Path(path, "assets")
        if assets.is_symlink() or not assets.is_dir():
            findings.append(Finding(0, "E013", LEVEL_ERROR,
                                    "create an assets/ directory even for a text-only deck on macOS"))
        return findings, label
    if not os.path.isfile(path):
        return [Finding(0, "E012", LEVEL_ERROR, "expected a package folder or ZIP file")], path
    try:
        with zipfile.ZipFile(path) as archive:
            return _lint_package_files(path, _archive_files(archive), archive.read)
    except (OSError, zipfile.BadZipFile, RuntimeError, EOFError, ValueError, zlib.error) as e:
        return [Finding(0, "E012", LEVEL_ERROR, f"cannot read .iapresenter archive: {e}")], path


def lint_path(path: str) -> tuple[list[Finding], str]:
    if os.path.isdir(path) or Path(path).suffix.lower() == ".iapresenter":
        return lint_package(path)
    if not os.path.isfile(path):
        return [Finding(0, "E012", LEVEL_ERROR, "expected a Markdown file")], path
    try:
        return lint_text(Path(path).read_text(encoding="utf-8-sig")), path
    except (OSError, UnicodeError) as e:
        return [Finding(0, "E012", LEVEL_ERROR, f"cannot read Markdown: {e}")], path


def main(argv):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter,
                                     allow_abbrev=False)
    parser.add_argument("--strict", action="store_true", help="fail on warnings as well as errors")
    parser.add_argument("targets", nargs="+", metavar="DECK")
    args = parser.parse_intermixed_args(argv)

    total_err = total_warn = 0
    for target in args.targets:
        if not os.path.exists(target):
            print(f"{target}: not found", file=sys.stderr)
            total_err += 1
            continue
        findings, label = lint_path(target)
        findings.sort(key=lambda f: (f.line, f.code))
        if findings:
            print(f"\n{label}")
            for f in findings:
                loc = f"{f.line}" if f.line else "-"
                print(f"  {label}:{loc}: [{f.code}] {f.level}: {f.msg}")
        errs = sum(1 for f in findings if f.level == LEVEL_ERROR)
        warns = sum(1 for f in findings if f.level == LEVEL_WARN)
        total_err += errs
        total_warn += warns

    print(f"\nialint: {total_err} error(s), {total_warn} warning(s)")
    if total_err or (args.strict and total_warn):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
