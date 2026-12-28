# Android-Notify Docs (VitePress)

Markdown-first documentation for `android-notify`, living next to the Python source so API docs are generated from docstrings.

## Local dev

From `docs/`:

```bash
npm install
npm run dev
```

Or from the repo root:

```bash
npm --prefix docs install
npm --prefix docs run dev
```

## Build / preview

```bash
npm run build
npm run preview
```

The `generate` script runs automatically before dev/build:
- regenerates `reference/*.md` from the Python source/docstrings,
- regenerates `.vitepress/generated/version-highlights.json` for the home hero from the latest changelog version and the short highlight bullets in `.vitepress/version-highlights.json`.

Do not hand-edit generated files.

## Structure

- `getting-started/` — installation & quick start
- `guides/` — task-oriented guides
- `reference/` — generated API reference & changelog
- `support/` — troubleshooting
- `public/assets/` — screenshots & gifs
- `scripts/generate.py` — API & home highlights generator
- `.vitepress/config.mts` — nav/sidebar config (single source of nav)
