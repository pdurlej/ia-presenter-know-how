# Tools

## `ialint.py` — iA Presenter deck linter

Run the Python 3 standard-library linter on the **whole package**. It checks
a directory or ZIP named `.iapresenter` and reports each issue with a code
and source line where applicable. A bare Markdown file gets text checks only.
The tool never extracts a ZIP or downloads remote media.

### Usage

```bash
python3 tools/ialint.py path/to/deck.iapresenter
python3 tools/ialint.py path/to/text.md
python3 tools/ialint.py golden-candidates/*.iapresenter
```

Exit code is `1` when any ERROR is found, else `0`. Add `--strict` to also fail
on warnings. Invalid CLI arguments exit with code `2`.

### What it catches

**Errors affecting rendering or offline delivery**

| Code | Problem and fix |
|------|-----------------|
| E001 | TAB-indented table. Put the rows at the left margin. |
| E002 | TAB-indented or unclosed code fence. Use matching fences at the left margin. |
| E003 | Local media uses a different path format. For repository decks, use a flush-left `/assets/…` content block. |
| E004 | A remote image or video requires a connection. Bundle a local copy for offline use. |
| E005 | No matching file in the package. Check the exact filename, including spaces and capitalization. |
| E006 | A Markdown image wraps a Presenter path. Put the path on its own line and use `alt:` beneath it. |
| E010 | Missing or unreadable `text.md`. Place a UTF-8 file at the package root. |
| E011 | Missing or malformed `info.json`. Check the JSON object and its `net.ia.presenter` object. |
| E012 | Unreadable input or invalid archive. Keep one regular file per ZIP entry name. |
| E013 | Missing `assets/` directory in an unpacked deck. Create it even for text-only slides. |

E003 and E004 enforce this corpus's offline convention. Presenter also
supports [other image syntaxes and network sources](https://ia.net/presenter/support/visuals/images).
The linter cannot check the contents of an installed theme’s `/Theme/` folder,
decode media or predict the final layout. Verify these in the app. Copy actual
files into the deck. Symbolic links and special files do not count as bundled media.

**Warnings for editorial review**

| Code | Problem |
|------|---------|
| W101 | Markdown image has empty alt text. Use an accessible description where appropriate. |
| W102 | Image line is TAB-indented (keep images flush-left) |
| W103 | Line indented with spaces (use a real TAB for slide content) |
| W104 | Deck ends on "Thank you / Questions" (close on an action) |
| W105 | Generic slide title (Overview, Agenda, Conclusion …) |
| W106 | More than ~6 list items in one block |
| W110 | `info.json` has no template/preset (falls back to default theme) |

### Suppressing rules

Some files are *deliberately* wrong — an anti-pattern catalogue has to show the
broken form. Switch rules off with an HTML comment, which stays invisible both in
rendered Markdown and in iA Presenter:

```markdown
<!-- ialint-disable -->                   disable every rule in this file
<!-- ialint-disable E001,W106 -->         disable only these codes in this file
<!-- ialint-disable-next-line E003 -->    disable for the following line only
```

`examples/03-anti-patterns.md` uses the file-level form. Directives in fenced
code and inline code examples have no effect.

### Continuous integration

`.github/workflows/lint-decks.yml` runs on every pull request and on `master`:

1. unit-tests the linter (`python3 -m unittest discover -s tests`)
2. lints examples, golden candidates and theme probes
3. parses the theme JSON and smoke-tests `genbg.py`

The gate is **errors only** — warnings are advisory and do not fail the build.
Because the linter now decides whether the corpus is publishable, it has its own
test suite in `tests/test_ialint.py`; add a test there with any new rule.

### From linter to slide

For a file at `<package>/assets/cover.png`, use this in `text.md`.

```markdown
/assets/cover.png
background: true
alt: A deep blue gradient

# The cost of a slow answer
```

A Markdown wrapper around the path triggered a blank preview in Presenter
2.1.7 on macOS, even with the PNG present. Lint the complete package, open
it in Presenter and check a slide-only PDF before delivery.

---

## `genbg.py` — generate abstract background images

Generate a local PNG for an offline deck. The final output line is the
content block to paste into `text.md`.

```bash
# named palette into a package's assets/ folder
python3 tools/genbg.py mydeck.iapresenter/assets --palette indigo

# custom two-colour diagonal gradient
python3 tools/genbg.py mydeck.iapresenter/assets --name cover --from 16223D --to F9615F

# list palettes
python3 tools/genbg.py --list
```

For the first command, paste `/assets/indigo.png` on its own line. Use a simple
filename stem for `--name`, two six-digit hex colors for a custom gradient and
positive dimensions such as `--size 1920x1080`. Use a real output directory.
The generator rejects a symbolic link at the destination directory or PNG.
Reusing a filename replaces the existing PNG.

Palettes: `indigo`, `plum`, `ink`, `teal`, `ember`, `forest`, `slate`, `gold`.
Dependency-free (stdlib only). See the [visual guide](../skills/ia-presenter-deck/references/VISUAL-DESIGN.md) for how to use
backgrounds for rhythm and section breaks.
