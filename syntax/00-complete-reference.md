# iA Presenter Complete Syntax Reference

> **This is the master reference for creating presentations in iA Presenter using Markdown.**
>
> **This reference follows the conventions used by the `examples/` directory in this repository.**

---

## Core Syntax Rules

### Slide Structure

Use heading levels to control slide hierarchy:

```markdown
# Title          → Cover title on the first slide (always visible)
## Subtitle      → Cover subtitle on the first slide (always visible)
---             → New slide separator
## Slide Title   → Default content slide title in this corpus
# Big Heading    → Mid-deck: a large section/landing heading (use sparingly)
### / ####       → Sub-headings and heading stacks (always visible)
```

**Headings are always visible.** Every heading level (`#` through `####`) is shown to the audience automatically — it does NOT need a TAB. Only *body* text needs a TAB to appear on the slide. This is why heading stacks like `###` + `####` work as a visible slide surface with no list at all.

A standalone `#` heading is not reserved for the cover. On the first slide it is the cover title; later in the deck it reads as a large, standalone section or landing heading. Use it deliberately for resets, turning points, and closers — not as a routine content-slide title (use `##` for those).

### Cover Slide

```markdown
# Presentation Title
## Subtitle or date
```

### Multiple Slides

```markdown
# Title
## Subtitle

---
## Slide 1 Title

---
## Slide 2 Title

---
## Slide 3 Title
```

---

## Content Visibility

### Speech vs Text on Slide

The most important concept in iA Presenter:

**Speech (Speaker Notes):**
- Ordinary prose without a TAB prefix
- Only visible to presenter (not audience)
- This is what you actually say during presentation

**Text on Slide:**
- Text with TAB prefix (use actual `\t` character, not spaces)
- Visible to audience
- Keep short and impactful

### Example: Speech vs Slide

```markdown
## Key Points

This is speaker notes. Only I can see this while presenting.
The audience won't see this text at all.

	Point 1 - Visible to audience
	Point 2 - Also visible
	Point 3 - Visible content
```

**Rule:** Use TAB characters (`\t`) for slide content. Do NOT use spaces.

### What needs a TAB, and what does not

The TAB rule applies to **body text, lists, and quotes**. Some block constructs are shown on the slide *automatically* and must stay flush-left:

| Construct | On slide via | TAB? |
|-----------|--------------|------|
| Headings (`#`–`####`) | automatic | never |
| Images / content blocks | automatic | never |
| **Tables** | automatic | **never — a TAB makes them render as code** |
| **Fenced code blocks** | automatic | **never — a TAB breaks the fence** |
| Body paragraphs | the TAB | yes |
| Lists | the TAB | yes |
| Quotes | the TAB | yes |

Rule of thumb: if it's a recognized Markdown block (heading, image, table, code fence), let it sit flush-left. Only prose, lists, and quotes need the TAB.

---

## Text Formatting

### Basic Formatting

```markdown
**Bold text**
*Italic text*
[Link text](url)
`Inline code`
```

### Lists

```markdown
## Lists Example

	Bullet point 1
	Bullet point 2
	Bullet point 3
```

### Quotes

```markdown
## Quote Example

	> This is a quote
	> - Author
```

---

## Layout Control

### Cells drive layout

A slide is divided into **cells**: blocks of slide content separated by a **blank line**.
You never name a layout — the engine picks one from the cell count and content. Verified live:

- one image alone → fills the slide (full-bleed)
- two cells → side-by-side on wide screens (may stack on a phone in portrait)
- four or more cells → a grid (verified 2×2 with four images)

Keep a blank line between elements you want in separate cells. Keep related
elements together when they should share the width, such as a heading and a table.

### Stacked Layout (Default)

Content stacks vertically:

```markdown
## Vertical Stack

	Point 1
	Point 2
	Point 3
```

### Side-by-Side Layout

Create side-by-side layout by separating audience-visible content blocks with a blank line that has no TAB:

```markdown
## Comparison

	Left panel content visible to audience

	Right panel content visible to audience
```

**Critical:** The blank line between the two panels must NOT have a TAB. This creates the side-by-side layout.

### Three-Column Layout

```markdown
## Three Columns

	Column 1

	Column 2

	Column 3
```

---

## Images

### Basic Image Syntax

For a self-contained deck, put the file in the package’s `assets/` directory.
Write a **content block** at the left margin, without a TAB. This single line
displays the image when the file is at `<package>/assets/photo.png`.

```markdown
/assets/photo.png
```

Keep these two syntaxes separate.

- **Presenter content block.** Use `/assets/team photo.png` on its own line.
  Spaces are literal. Use `/Theme/photo.png` for a file supplied by the selected theme.
- **Standard Markdown image.** The [Markdown guide](https://ia.net/presenter/support/basics/markdown)
  describes relative destinations such as `![Team](team%20photo.png)`. For
  generated packages, use the content block above so every asset can be
  checked locally and used offline.

Putting a Presenter path inside a Markdown image can leave the slide blank.
In Presenter 2.1.7 on macOS, switching the four image references in candidate
06 to content blocks restored the images in a slide-only PDF.

### Image Attributes

Put metadata immediately below the path. Separate the block from the text
you want to place over the background with a blank line.

```markdown
/assets/cover.png
background: true
alt: A deep blue gradient

# The cost of a slow answer
```

For diagrams, `size: contain` keeps the whole image in view. For photos,
`size: cover` fills the available area and can crop the edges. Adjust
framing with `x:` and `y:`. Inspect contrast and cropping after export.
See the [Presenter image guide](https://ia.net/presenter/support/visuals/images)
for filters, opacity and alignment.

### Multiple Images

```markdown
## The queue before and after the pilot

/assets/before.jpg
alt: A queue with nine unassigned tickets

/assets/after.jpg
alt: A queue with one unassigned ticket
```

A blank line starts a new cell. Four image cells can form a grid. See
[Layout Engine](../skills/ia-presenter-deck/references/LAYOUT-ENGINE.md).

### Captions and Content Blocks

`alt:` provides an accessible description. For a visible caption, put a
fourth-level heading in the same cell as a foreground image. Keep the
caption adjacent to the block.

```markdown
/assets/diagram.jpg
size: contain
alt: Arrows connect intake, review and delivery
#### How a request reaches the support team
```

### Videos and YouTube

Put local video in the package and give the content block its own slide.

```markdown
/assets/demo.mov
```

For a YouTube link, use **Add YouTube Video** in the Media Manager and check
playback with a network connection. See the [video guide](https://ia.net/presenter/support/visuals/videos).

---

## Code Blocks

Use fenced code blocks, flush-left with **no TAB**:

````markdown
## Code Example

```python
def hello():
    print("Hello, world!")
```
````

> Like tables, code blocks must start at the beginning of the line. Indented code blocks are not supported in iA Presenter — a leading TAB breaks the fence. Fenced code is shown on the slide automatically, so it does not need a TAB.

---

## Tables

Write the table flush-left, with **no TAB** in front of any row:

```markdown
## Table Example
| Name | Age | City |
|------|-----|------|
| John | 25  | NYC  |
| Jane | 30  | LA   |
```

Keep the heading and table together for a full-width table. Inserting a blank
line between them creates separate cells and can put the table in a narrow
column. The header and divider must start at the left margin. A TAB can
make the table render as code.

---

## Reference-Style Links

Inline links work anywhere (`[text](url)`). For repeated or long URLs, use reference-style links and define the target once:

```markdown
## Sources

	See the [how-to][howto] and the [support site][support].

[howto]: https://ia.net/presenter/how-to
[support]: https://ia.net/presenter/support
```

Keep the link definitions flush-left; they are not shown on the slide.

---

## Math (KaTeX)

iA Presenter typesets LaTeX math with KaTeX.

```markdown
## The Cost Curve

	Inline math like $E = mc^2$ sits in a line of text.

	$$
	\frac{\partial L}{\partial w} = 0
	$$
```

- Inline: `$ ... $` or `\( ... \)`
- Display block: `$$ ... $$`

Remember the TAB: math you want the audience to see still needs to be on a visible (tabbed) line.

---

## Footnotes and Citations

Footnotes are grouped at the end of a slide and appear only if the layout leaves room for them. A citation key starts with `#`:

```markdown
## The Claim

	The result held across three cohorts [p. 23][#Doe:2006].

[#Doe:2006]: John Doe. *Some Big Fancy Book*. Vanity Press, 2006.
```

Any key works as long as it begins with `#`. Keep the definition flush-left.

---

## Local Images and the Media Manager

When authoring in Presenter, drag local files into the editor or use the
Media Manager. When generating a package, copy them directly to its
`assets/` directory and reference them with content blocks. Online images
depend on the network. The repository linter flags these for offline decks.

For a complete working example, see [candidate 06](../golden-candidates/06-image-first-reference.iapresenter/text.md).
The filenames in the other syntax snippets are illustrative.

---

## Advanced Features

### Slide Breaks

Create new slides in multiple ways:

**Option 1: Three dashes**
```markdown
---
```

**Option 2: Press Enter twice**

**Option 3: Use Text Inspector "Slide Break" option**

### Footers and Headers

Some themes support footers and headers. Add them in the Inspector panel.

### Theme Selection

iA Presenter comes with built-in themes named after cities:
- San Francisco (colorful and bold)
- Milano (restrained and stylish)
- Tokyo
- New York
- Berlin
- And more...

Change themes in the Theme and Style menu in Inspector.

### Export Formats

iA Presenter supports multiple export formats:
- PDF (with or without notes)
- HTML
- Markdown
- PowerPoint
- Images (various aspect ratios)

---

## Common Patterns

### Standard Presentation Structure

```markdown
# Title
## Subtitle

---
## Agenda

	Introduction
	Main content
	Q&A
	Conclusion

---
## 1. Introduction

Speaker notes about introduction...

	Key point 1
	Key point 2
```

### Comparison Slide

```markdown
## Comparison

	Feature A description

	Feature B description
```

### Quote Slide

```markdown
## Inspiration

	> "The only way to learn to speak... is to speak."
	> — Practice principle

This quote is about practice and dedication.
```

### Image with Caption

```markdown
## Visual Concept

/assets/concept.jpg
alt: A support request moving from intake to review
#### Who owns the next reply?

Explain the handoff while this caption stays visible.
```

---

## Best Practices

### DO:
- ✅ Use TAB characters for slide content (not spaces)
- ✅ Keep slide text minimal (3-5 points max)
- ✅ Use short, punchy headlines
- ✅ Let speech carry the detailed information
- ✅ Test your presentation in iA Presenter before sharing
- ✅ Use meaningful images that support your story

### DON'T:
- ❌ Use spaces instead of TABS
- ❌ Put walls of text on slides
- ❌ Read from your slides
- ❌ Use generic stock images without purpose
- ❌ Overuse bullet points
- ❌ Mix speech and slide content on same line

---

## Quick Reference

| Element | Syntax | Visibility |
|---------|--------|------------|
| Cover title | `# Title` (first slide) | Always |
| Subtitle | `## Subtitle` (first slide) | Always |
| Slide break | `---` | N/A |
| Content slide title | `## Slide Title` | Always |
| Section / landing heading | `# Big Heading` (mid-deck) | Always |
| Sub-heading / heading stack | `### Text` / `#### Text` | Always |
| Slide content | `⇥Text` | Audience |
| Speaker notes | `Text` (no tab) | Presenter only |
| Bold | `**text**` | As positioned |
| Italic | `*text*` | As positioned |
| Link | `[text](url)` | As positioned |
| Image | `/assets/file.png` on its own line, with the file bundled | Visible without a TAB |

---

## Troubleshooting

### Problem: Text not appearing on slide

**Solution:** Make sure you're using TAB characters (`\t`), not spaces.

### Problem: Content stacking instead of side-by-side

**Solution:** Ensure there's a blank line WITHOUT a TAB between the two content blocks.

### Problem: Headings not visible

**Solution:** Headings are always visible and never need a TAB. On the first slide, use `#` and `##` for the cover; for content slides use `##` after `---`; use `#` mid-deck only for large section or landing slides; use `###`/`####` for sub-headings and heading stacks.

### Problem: Speech notes visible to audience

**Solution:** Remove the TAB prefix from text you don't want the audience to see.

---

## Examples in This Repository

- `examples/01-basic.md` - Minimal working example
- `examples/02-complex.md` - Full-featured demo
- `examples/03-anti-patterns.md` - Common mistakes

---

**Source:** Compiled from iA Presenter official documentation
**Tags:** `syntax`, `reference`, `markdown`, `rules`, `comprehensive`
