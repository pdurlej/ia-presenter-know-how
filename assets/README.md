# Assets Notes

This directory documents the path convention used by the examples. It now ships one real placeholder so at least one bundled asset exists; it does not yet include a full media pack.

## Bundled assets

- `placeholder-16x9.svg` — a neutral 16:9 placeholder you can drop into a slide while drafting, then swap for a real image.

## Using images

Copy `placeholder-16x9.svg` into your presentation’s own `assets/` directory.
The repository-level folder is separate. Put the following in `text.md`.

```markdown
/assets/placeholder-16x9.svg
size: contain
alt: A placeholder for the pilot results chart
#### Pilot results
```

The first line is an iA Presenter content block. Leave it flush-left. Metadata
belongs directly underneath. The `####` heading displays the caption.
Use a blank line when you want a separate cell.

For a background, put `background: true` below the path. Add the headline
after a blank line. Preview the result in Presenter and check the exported
slides for contrast.

### Offline delivery

- Bundle local files. When working in the app, drag files into the editor
  or add them with Media Manager. Web images need a connection.
- Keep the deck’s `assets/` directory even without images. Add
  `assets/.gitkeep` to preserve an empty folder in Git.
- Run `python3 tools/ialint.py path/to/deck.iapresenter` from the repository root.
  Checking a standalone Markdown file skips the file-existence checks.

See [iA’s image guide](https://ia.net/presenter/support/visuals/images) for
supported formats, virtual folders and image options.

## Notes

- [Candidate 06](../golden-candidates/06-image-first-reference.iapresenter/) includes four real PNG backgrounds.
- Files like `/assets/landscape.jpg` are not shipped here unless explicitly added later.
- iA Presenter also supports drag-and-drop, Unsplash integration, and embedded video links.
