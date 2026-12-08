# AGENTS.md

Guidance for coding agents (Claude Code, Codex, Cursor and others) working in this repository.

## What is here

- `skills/<name>/SKILL.md` — the skills. Each folder is self-contained: `SKILL.md`, `scripts/`, `references/`.
- `examples/` — inputs and the exact expected outputs.
- `tests/` — `unittest` suites plus per-skill prompts, expected behaviour, trigger lists and eval cases.
- `.github/readme-layout.json`, `.github/community.json` — the source of README.md and the community files. Do not edit README.md by hand; change the JSON and rebuild.
- `.github/animation/` — the preview renderer and its scene.

## Checks before a pull request

```sh
python3 -m unittest discover -s tests -v
python3 .github/scripts/validate_repo.py
```

`validate_repo.py` checks manifests, skill frontmatter, local links, placeholders, the changelog version and runs every eval case under `tests/*/evals/cases/`.

## Using the skills without Claude

The scripts are plain Python 3.9+ with no dependencies. See the README Quick start for runnable examples.

## Rules

- Never log in to LinkedIn, scrape it, send messages or apply from this repository.
- Keep examples synthetic or clearly illustrative; never commit real CVs, contacts or tokens.
- When behaviour changes, regenerate `examples/*.md` and the eval `expected.md` files in the same commit.
