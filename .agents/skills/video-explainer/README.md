# video-explainer

Antigravity / coding-agent skill that turns any topic, article, codebase, or URL into an animated ~1-minute explainer video (`16:9`, `9:16`, or `1:1`, 30 fps) in **Motion**, **Illustrated** (including the vertical `9:16` **Storybook Short** VO-first preset), or **3D** style with synchronized captions, custom or built-in voiceover, video-tailored music & foley, 10-check QA, and a browser review page.

## Structure

- `SKILL.md` — Main skill workflow and mode selection rules
- `storybook-short.md` — Playbook for `9:16` vertical Illustrated kids/educational storybook shorts (VO-first, word-synced character lip-sync, viral `t = 0.00s` hook, zero-noise tonal foley, fast `-c:v copy` audio remux)
- `reference.md` — CLI commands, `script.md` syntax, stage/engine APIs, and `style.json` schema
- `eval.md` — Final delivery checklist
- `styles/` — Built-in visual presets (`default.json`, `paper.json`, `blueprint.json`, `storybook-short.json`)
- `scripts/` — Pipeline scripts (`build.py`, `narrate.py`, `render.py`, `qa.py`, `review.py`, `review_page.py`, `foley_kit.py`, `extract_sprites.py`, `common.py`, `sfx.py`, `media.py`, `capture.py`, `generate.py`, `blender_export.py`)
- `assets/` — Stage runtime engines (`stage.css`, `stage.js`, `illustrated.js`, `studio3d.js`)
- `fonts/` — Bundled typography assets

## Usage

Place this folder at `~/.gemini/config/skills/video-explainer` and invoke `/video-explainer <topic>` in chat.
