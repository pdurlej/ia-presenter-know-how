# Repo Skills

This repository can include canonical skills for Codex or other LLM environments.

## Included

- `ia-presenter-deck/`: repo-first skill for creating and improving `.iapresenter` decks using the corpus, anti-patterns, and Golden Deck candidates in this repository

## Installation Note

The repository copy is the source of truth.

To use the skill in Codex, keep a checkout of this repository and open it as
the working directory. If you also install `ia-presenter-deck/` under
`~/.codex/skills/`, its internal `references/` travel with it. The separate
`syntax/`, `examples/`, `golden-candidates/` and `tools/` directories stay
in the repository. Run the linter and background generator from the repo root.
