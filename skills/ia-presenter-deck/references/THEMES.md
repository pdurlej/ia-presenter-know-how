# iA Presenter Themes

## Choosing a theme in `info.json`

Use an identifier and appearance settings from a working directory package.
The [image-first example](../../../golden-candidates/06-image-first-reference.iapresenter/info.json)
uses the following settings, tested in Presenter 2.1.7 on macOS.

```json
{
  "type": "net.daringfireball.markdown",
  "net.ia.presenter": {
    "template": "helvetica",
    "appearance": "dark",
    "text-scale-intensity": "1.25"
  },
  "version": 2,
  "transient": false,
  "creatorIdentifier": "net.ia.presenter"
}
```

- `template` selects the theme. Use the actual identifier from a saved
  package. Check the selection in **Design** after opening it.
- `appearance` controls light or dark styling. Some themes also offer
  named presets. In a Helvetica directory package, `"preset": "Dark"` also
  selected the dark appearance.
- When the same files were opened directly as a ZIP with an `.iapresenter`
  extension, the inspector showed Light. Unpack to a directory before
  reviewing or presenting, and check contrast in a slide-only PDF.

## Choosing a theme for the room

| Goal | Starting point |
|------|----------------|
| High contrast over dark images | Helvetica with dark appearance |
| A serif face with a contrasting cover | Basel, Default preset (Noto Serif in macOS 2.1.7) |
| A book-like tone | Garamond |

Use the [visual guide](VISUAL-DESIGN.md) to plan image placement and pacing.

## Custom themes — the high-ceiling lever

The built-in themes are deliberately minimal, so big-type hero stats and strong
accent color are limited. iA's real visual ceiling lives in **custom themes**,
which are CSS-based and fully controllable:

- a theme is a folder installed in iA Presenter's theme directory (one-time,
  manual install by the user), then selected by name / referenced in `info.json`;
- `presets.json` defines fonts, appearance, and colors — `TitleFont`, `BodyFont`,
  `Appearance`, `Accent1`–`Accent6`, background and text colors, gradients;
- `template.json` defines `Css`, fonts, and a `Layouts` array where each layout
  can carry CSS `Classes` (e.g. the grid `grid-items-2/3/4`).

This is where a **signature "house style"** lives — the thing that makes every
generated deck look like *the user's* deck, presentable without shame.

### The format, verified

Checked byte-level against real published themes (iA's own Copenhagen and
Helvetica, plus third-party themes on GitHub):

- **There is no `.iatheme` archive.** A theme is a plain folder containing
  `template.json`, `presets.json`, one `.css` file, and a `template.png`
  thumbnail. Fonts, when used, are bundled inside the folder.
- **iA's own JSON has trailing commas** — their parser is lenient. Write strict
  JSON anyway.
- **The `Dark*` / `Light*` prefix names the colour, and the appearance it is used
  in matches that colour.** `DarkBodyTextColor` is dark-coloured ink, used in
  *light* mode. `DarkBackgroundColor` is a dark background, used in *dark* mode.
  Swapping the text pair yields invisible text.
- **Do not invent a `vw`/`vh` type system.** The engine already sizes type with
  container queries (`--font-size-scale: 3.7cqw`), clamps it, and hard-caps `h1`
  at `2.9em` below 480px. Drive the scale through `--scale-factor-h1..h6`
  instead; setting `font-size` on `h1..h6` directly does nothing, because the
  engine neutralises bare element selectors.
- Still unverified: whether `info.json`'s `template` resolves a custom theme by
  its lowercased `Name` or by its folder name (make them identical and it does
  not matter), and which appearance `DarkAccent1` drives.

### The repo's theme

`themes/Broadsheet/` is the corpus's signature theme — dark-first, editorial,
hero-scale display type, one accent, measured contrast. `themes/README.md` has
the install steps and four short experiments that settle the open questions
above. Two probe decks ship in `themes/probes/`.
