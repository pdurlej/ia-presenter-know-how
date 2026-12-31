# iA Presenter LLM Corpus

> Structured Markdown corpus for generating iA Presenter presentations with LLMs and agents.

> Human-readable by design, but optimized first for retrieval, prompt assembly, and evaluation workflows.

---

## About

This repository packages curated iA Presenter material into a small, predictable corpus. It combines repo-authored reference material, worked examples, and source-linked notes derived from official iA Presenter documentation and videos.

Primary use cases:
- build a skill or retrieval corpus for Codex, Claude, GPT, or local models
- assemble prompt context for deck generation
- validate generated Markdown against a compact syntax reference
- study iA Presenter patterns manually without browsing multiple sources

This is not an official iA Presenter repository. iA Presenter is a commercial product by Information Architects Inc.

## Try a deck on macOS

From the repository root, run these commands with Python 3 and iA Presenter installed.

```sh
deck=golden-candidates/06-image-first-reference.iapresenter
python3 tools/ialint.py --strict "$deck" && open -a "iA Presenter" "$deck"
```

The [11-slide example](golden-candidates/06-image-first-reference.iapresenter/text.md)
opens on a blue background. Slide 6 has a full-width table and the last slide asks
which queue should go first. Use **File → Export → PDF** with one slide per page
to check the audience view. The pilot figures are illustrative.

To start a new deck, copy [the minimal package](examples/04-packaged-deck.iapresenter)
and edit `text.md`. Keep `info.json` and the `assets/` directory, even for text-only slides.
See the [package guide](docs/04-project/02-iapresenter-package-and-skill.md) and
[linter rules](tools/README.md).

---

## What Is Included

- `syntax/00-complete-reference.md`: master syntax reference for prompt context and validation
- `examples/01-basic.md`: minimal working example
- `examples/02-complex.md`: larger example covering more patterns
- `examples/03-anti-patterns.md`: common mistakes and corresponding fixes
- `examples/04-packaged-deck.iapresenter/`: a minimal package with `text.md`, `info.json` and `assets/`
- `skills/ia-presenter-deck/`: canonical repo-first skill for generating and improving `.iapresenter` decks
- `golden-candidates/`: first-pass decks for iterative feedback and future Golden Deck development
- `docs/01-course/`: six tutorial-style documents based on official how-to material
- `docs/02-tips/`: twelve articles on storytelling, delivery, visuals, and Markdown
- `docs/03-videos/`: five video-derived files with mixed completeness
- `docs/04-project/`: repo-specific project documentation, package format notes, and Golden Deck workflow
- `tools/`: `ialint.py` (render-correctness linter) and `genbg.py` (background generator)
- `tests/`: unit tests for the linter, run in CI

Video coverage in `docs/03-videos/` is intentionally uneven:
- `01-quick-tour.md`: transcript-based note with key points
- `02-write-your-story.md`: duplicate-transcript note pointing back to the quick tour capture
- `03-format-text.md`: duplicate-transcript note pointing back to the quick tour capture
- `04-design-slides.md`: summary note only, transcript unavailable in this repo snapshot
- `05-practice-and-present.md`: summary note only, transcript unavailable in this repo snapshot

---

## Important Limits

- `assets/` ships only a placeholder. Paths like `/assets/landscape.jpg` in prose examples have no file behind them — but in a real `.iapresenter` package the file MUST be bundled at that path or the image does not render. Generate one with `tools/genbg.py` if you have no photo.
- The video directory contains transcripts where available and notes where a transcript was not captured or appears duplicated.
- This cleanup does not introduce a community contribution workflow. Any future community layer should be added explicitly, not implied by README copy.
- The repository copy of `skills/ia-presenter-deck/` is canonical; a copy under `~/.codex/skills/` is only a deployment location.
- This repo stores editable `.iapresenter` directories. If you download the repository as a ZIP, unpack it first. Opening a compressed deck directly can change its appearance on macOS.

---

## Quick Syntax Rules

Use this repository's current example set as the working convention:

```markdown
# Presentation Title
## Subtitle

---
## Slide Title

Speaker notes stay flush-left.
	Slide text is prefixed with a TAB.
```

Core rules:
- On the first slide, `#` is the cover title and `##` is the cover subtitle.
- `---` starts a new slide.
- `##` is the default content-slide title convention in this corpus.
- Mid-deck, a standalone `#` heading is a large section/landing heading — use it sparingly for resets, turns, and closers.
- All headings (`#` through `####`) are automatically visible to the audience; they do not need a TAB.
- Ordinary prose without a TAB is speaker notes.
- Text with a TAB is audience-visible slide *body* content (paragraphs, lists, quotes).
- Tables, fenced code blocks, headings, and images appear on the slide automatically — keep them flush-left, never TAB-indented (a TAB makes a table or code fence render as raw code).
- For offline images, put `/assets/photo.png` on its own flush-left line and bundle `<package>/assets/photo.png`. Keep the path out of a Markdown image wrapper. [Image options and captions](syntax/00-complete-reference.md#images) go on the following lines.
- Side-by-side layouts depend on cell breaks; see the syntax reference and worked examples for the exact patterns used here.

---

## Recommended LLM Context Assembly

For most generation tasks, load context in this order:
1. `syntax/00-complete-reference.md`
2. one example from `examples/`
3. two or three relevant files from `docs/02-tips/`
4. a matching tutorial from `docs/01-course/` if the task is procedural
5. a project doc from `docs/04-project/` if the task involves repo conventions or package output
6. a video-derived note only when you need source overlap or phrasing clues

Run this retrieval example from the repository root. It uses only Python's standard library.

```python
from pathlib import Path


def build_presenter_context(topic, level="default"):
    example = ("examples/01-basic.md" if level == "simple" else
               "golden-candidates/06-image-first-reference.iapresenter/text.md")
    sources = [
        "syntax/00-complete-reference.md",
        example,
        "docs/04-project/02-iapresenter-package-and-skill.md",
        "docs/02-tips/07-good-image-tells-good-story.md",
    ]
    sections = [f"## {name}\n\n{Path(name).read_text(encoding='utf-8')}" for name in sources]
    return "\n\n".join([*sections, f"## User topic\n\n{topic}"])


context = build_presenter_context("A one-week pilot for a support team")
print(context)
```

Prompt starter:

```text
You are generating iA Presenter Markdown.

Rules:
1. Use # and ## for the cover slide.
2. Use --- for slide breaks.
3. Use ## for content slide titles in this corpus.
4. TAB-indent only audience prose, lists and quotes. Keep headings, tables, code fences and media flush-left.
5. Use plain prose for speaker notes. The audience should see the main point.
6. Put bundled media paths like /assets/cover.png on their own lines. Use actual filenames from this deck.
7. When asked for a package, include text.md, info.json and an assets/ directory even if it is empty.

Task:
[USER TOPIC]

Context:
{PRESENTER_CONTEXT}
```

---

## Canonical Skill

The repository now includes a repo-first skill at `skills/ia-presenter-deck/`.

Use it when an LLM should:
- create a new iA Presenter deck
- improve or restructure an existing `.iapresenter`
- generate 3-4 candidate directions before drafting a full deck

Design intent:
- stronger iA Presenter fit than generic PowerPoint or Marp skills
- text-first drafting with visible slide surfaces carrying real meaning and notes deepening the argument
- integrated use of this repo's syntax reference, anti-patterns, and Golden Deck candidate loop

Install note:
- the copy in this repository is the source of truth
- when using a copy under `~/.codex/skills/`, keep this repository available and run tools from its root. The [skill folder alone](skills/README.md) omits the examples, syntax guide and tools.

Deck packaging note:
- candidate decks in `golden-candidates/` are stored as `.iapresenter` package directories
- the Markdown body lives in `text.md`
- iA Presenter metadata lives in `info.json`
- local media lives in `assets/`. Keep `assets/.gitkeep` when a version-controlled deck has no media.

---

## Repository Structure

```text
ia-presenter-know-how/
├── README.md
├── LICENSE
├── DEPLOYMENT_CHECKLIST.md
├── GITHUB_SETUP.md
├── assets/
│   ├── .gitkeep
│   ├── placeholder-16x9.svg
│   └── README.md
├── docs/
│   ├── 01-course/
│   ├── 02-tips/
│   ├── 03-videos/
│   └── 04-project/
│       ├── 01-repository-overview.md
│       ├── 02-iapresenter-package-and-skill.md
│       ├── 03-llm-generation-workflow.md
│       └── 04-golden-deck-program.md
├── examples/
│   ├── 01-basic.md
│   ├── 02-complex.md
│   ├── 03-anti-patterns.md
│   └── 04-packaged-deck.iapresenter/
│       ├── assets/
│       ├── text.md
│       └── info.json
├── golden-candidates/
│   ├── README.md
│   ├── 06-image-first-reference.iapresenter/   ← reference for visual style
│   ├── 01-ai-support-copilot-pitch.iapresenter
│   ├── 02-q2-board-update.iapresenter
│   ├── 03-customer-interview-workshop.iapresenter
│   ├── 04-support-team-case-study.iapresenter
│   └── 05-jeden-workflow-pilot-ai.iapresenter
├── skills/
│   ├── README.md
│   └── ia-presenter-deck/
│       ├── SKILL.md
│       ├── agents/openai.yaml
│       └── references/
├── syntax/
│   └── 00-complete-reference.md
├── tests/
│   └── test_ialint.py
├── themes/
│   ├── README.md
│   ├── Broadsheet/
│   └── probes/
└── tools/
    ├── README.md
    ├── ialint.py
    └── genbg.py
```

---

## Recommended Reading Paths

For LLM builders:
1. start with `syntax/00-complete-reference.md`
2. add `examples/01-basic.md` or `examples/02-complex.md`
3. pull in the most relevant files from `docs/02-tips/`
4. use `skills/ia-presenter-deck/` when you want a reusable generation workflow
5. use `docs/04-project/` when you need repo or package conventions
6. use `docs/01-course/` when you need workflow or UI explanations

For human readers:
1. start with `examples/01-basic.md`
2. read `syntax/00-complete-reference.md`
3. follow `docs/01-course/` in order
4. use `examples/03-anti-patterns.md` as a final review pass
5. review `golden-candidates/` when iterating toward a Golden Deck pattern
6. use `docs/04-project/` when you need to understand how this repo is meant to be operated

---

## Status

- current positioning: LLM-first corpus, secondarily readable as human documentation
- canonical repo-first skill added under `skills/ia-presenter-deck/`
- syntax convention standardized: `##` is the default content-slide title; `#` is the cover title on slide 1 and a sparing section/landing heading mid-deck; all headings are auto-visible
- syntax reference covers the full feature set: layouts, images and content blocks, tables, code, reference-style links, math (KaTeX), footnotes and citations
- `examples/` now includes a packaged `.iapresenter` example so the full output contract is demonstrated, not just described
- `docs/03-videos/` is documented as transcripts and notes, not five full transcripts
- `assets/` ships one placeholder; per-deck images are generated with `tools/genbg.py` and bundled in the package
- CI runs `tools/ialint.py` for packaging, syntax and offline media checks. Preview layout and contrast in Presenter.
- the theme is set from the package (`info.json` → `net.ia.presenter.template`), verified to work
- Golden Deck work now has a dedicated candidate loop in `golden-candidates/`

Possible future work:
- fuller video transcript coverage
- a real asset pack or screenshot bundle
- local installer automation from repo skill to `~/.codex/skills/`
- a separate legal review of source-derivative packaging

---

## Attribution and License

This repository is a derivative packaging of iA Presenter-related material, based primarily on:
- [iA Presenter](https://ia.net/presenter)
- [iA Presenter How-To](https://ia.net/presenter/how-to)
- [iA Presenter Support](https://ia.net/presenter/support)
- [iA Presenter on YouTube](https://www.youtube.com/@iAInc101)

The repository is distributed with [CC0 1.0 Universal](LICENSE). Treat that as applying to the repository packaging, examples, and repo-authored editorial material. Referenced upstream source material remains attributable to Information Architects Inc.; if you plan broad redistribution of source-derived text, review the original source pages as well.

---

## Resources

- [iA Presenter Official Website](https://ia.net/presenter)
- [iA Presenter How-To](https://ia.net/presenter/how-to)
- [iA Presenter Support](https://ia.net/presenter/support)
- [iA Presenter on YouTube](https://www.youtube.com/@iAInc101)

---

Great presentations tell great stories. Use this corpus to keep syntax consistent, make the visible slide surface count, and use speaker notes to deepen rather than hide the argument.
