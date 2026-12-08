# Workflow preview

`render_preview.py` turns `scenes/skill-comparison.json` into `assets/features/skill-comparison.gif` (1280×640, about 9 s, final frame held 2.6 s) and `assets/social-preview.png`.

```sh
python3 render_preview.py --scenes scenes --id skill-comparison --out ../../assets/features
python3 render_preview.py --scenes scenes --id skill-comparison --social ../../assets/social-preview.png
```

Needs Pillow. Uses Inter if installed (set `TAU_FONT_DIR` to a folder with `Inter-*.otf`), otherwise DejaVu Sans or Arial.

- `scenes/skill-comparison.json` — text, jobs, follow-ups, brand theme (`theme.gradient`) and the evidence for every claim shown.
- `assets/mark.png` — brand mark; `assets/logos/<slug>.png` — company logo tiles.
- `preview-receipt.json` — hashes of scene, renderer and GIF written by the README builder; a mismatch means the GIF is stale.

The left side reproduces the real output of the skills on the examples. The right side is an illustration of the Tau product with invented jobs and scores, labelled as such in the GIF.
