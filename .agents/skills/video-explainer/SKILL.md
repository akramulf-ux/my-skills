---
name: video-explainer
description: "Turn any topic, article, codebase, or URL into a ~1-minute explainer video (60 to 75s target, 2-minute max) in Motion (default), Illustrated (including optional 9:16 vertical storybook shorts), 3D, or Hybrid 3D Cel-Shaded (2D sprites in toon-shaded 3D worlds) style with web media, optional or custom voiceover, synchronized captions, and a frame-pinned browser review page. Use when someone wants an animated explainer video or educational short."
---

# Video Explainer

Input: a topic, article, codebase, or rough notes. Output: a single `renders/<slug>-vN.mp4` at 1920x1080 (`16:9`) and 30 fps (or `9:16` / `1:1` when requested), plus the `script.md`, `media/`, and `graphics/` files that produced it (pass `--share` to `render.py` only when a smaller 720p copy in `renders/share/` is requested).

You write the script, narration, and scene code; the scripts fetch media, synthesize voice, align words, compile HyperFrames, render MP4, run 10-check QA, and serve the review page. Commands, `script.md` syntax, engine APIs, and `style.json` keys live in [reference.md](reference.md). When the user explicitly wants a **vertical `9:16` Illustrated storybook short** (or VO-first custom narration workflow), also consult the optional playbook in [storybook-short.md](storybook-short.md). When the user wants **Hybrid 3D Cel-Shaded** (2D illustrated sprites in a toon-shaded 3D world with orbital/crane/plunge cameras and motivated transitions), also consult [hybrid-cel-3d.md](hybrid-cel-3d.md).

On first use, run `setup.sh` (or `setup.sh --voice` when using spoken narration). On Windows, run Python scripts via `~/.cache/video-explainer/venv/Scripts/python.exe` (and run HyperFrames Chrome renders/QA outside the sandbox if headless Chrome hits `EPERM`). If tools are missing, list them and ask before installing. Put optional `GEMINI_API_KEY=...` in `~/.config/video-explainer/.env` rather than chat.

## 1. Pick a visual mode

Support four visual options (`Mode:` in `script.md`, default `motion`):

1. **Motion (default)** (`Mode: motion`): Full-frame 2D kinetic graphics, live SVG routes and charts, CSS 3D cards or devices, and documentary press clippings on `ExplainerStage`. Fastest and cheapest.
2. **Illustrated** (`Mode: illustrated`): Hand-drawn picture-book animation with gouache, pastel, paper grain, 10 fps line boil, and word-synced characters on `StoryBrush` and `IllustratedStage` (also supports the optional `9:16` `Style: storybook-short` VO-first preset in [storybook-short.md](storybook-short.md)). Uses about 6x the tokens of Motion.
3. **3D** (`Mode: 3d`): Single-take Three.js camera flythroughs with studio lighting, bloom, camera-facing labels, and optional Blender meshes on `Studio3D`. Uses about 7x the tokens of Motion.
4. **Hybrid 3D Cel-Shaded** (`Mode: hybrid` / `Mode: 3d` + `Style: hybrid-cel`): 2D illustrated character sprites grounded inside a toon-shaded, ink-outlined 3D world (`Studio3D` with `preset: "cel"`) featuring true 3D orbital/crane shots, vertical shaft dives, crash-zoom match-cuts, foreground occlusion wipes, and in-camera lighting morphs. Supports both `9:16` Shorts and `16:9`, plus VO-first `foley_kit.py` workflows (see [hybrid-cel-3d.md](hybrid-cel-3d.md)). Uses about 7x the tokens of Motion.

If the user already named a mode or asked to run with defaults, proceed immediately (`Mode: motion`, captions on). Otherwise, always show the numbered list above with its token costs, ask whether they want burned-in captions (on by default) — and if relevant, ask whether they want standard `16:9` or `9:16` storybook-short / custom VO — then wait for their reply before building.

## 2. Research, source media, and write `script.md`

Create one project folder named with a short slug (`graphics/`, `media/`, `captures/`) where the user asks, else `projects_dir` from `style.json`, else the current folder.

Verify every claim, number, quote, and step against the user's files or primary sources. Pull real photos, product visuals, clips, or page captures when they ground the story (`media.py image`, `media.py clip`, `capture.py`), or extract 2D character sprites via `extract_sprites.py` when working from a character sheet, and inspect each asset so broken or irrelevant images stay out of the render. Write `script.md`:

- **Keep runtime to 60 to 75 seconds (2-minute cap).** Target `135 to 185` spoken words across `5 to 8` scenes when voiced, or `8 to 12` beats when `Voice: none` (`45 to 60s` / `100 to 150` words for `Audience: eli5`; `~105 to 125` words across `9` scenes for `9:16` storybook shorts). Stay at or under `120s` (`~260` words). When the user asks for another length, write about 2.5 spoken words per second of it and set `Max duration: <seconds>`. Cut tangents rather than rushing speech.
- **Default to `Audience: general` (smart non-engineer).** Use plain English (or the user's requested language), concrete mental models, and everyday cause-and-effect without raw file paths, internal variable or function names, error codes, CLI flags, or unexplained acronyms in speech or visuals. Switch to `eli5` (physical metaphors, zero jargon) or `technical` (architecture names, protocols, tradeoffs) only when requested.
- **Land the hook in 3 seconds (visible from `t = 0.00s`) and follow one example end-to-end.** Open with a concrete question, tension, or number that reads with the sound off, trace one specific request, dollar, star, object, or user through every step, and close by answering the opening question.
- **Write clean spoken copy.** Apply the `antislop-copywriting` skill (`C:\Users\USER\.gemini\config\skills\antislop-copywriting\SKILL.md`) across narration, on-screen labels, and social captions—skip throat-clearing openers, binary contrasts, colon reveals, and hype adjectives; use short sentences and active verbs.
- **Match music and SFX to the video's topic and mood.** Choose `Mode: motion | illustrated | 3d | hybrid`, `Audience: general`, `Voice: kokoro:af_heart` (or `gemini:Kore`, an audio file / `work/narration.wav`, or `none`), `Music:` tailored to the story (`synth:cosmic`, `synth:warm`, `synth:minimal`, `generate.py music`, a custom-scored bed, or `none`), `Sound effects: on` with word-anchored `## Sound` cues (`- @s05:iron: rumble 0.8`) or bespoke per-scene foley synced to the actual on-screen action, `Captions: auto` (or `on`/`off`), and `Style: default | paper | blueprint | storybook-short | hybrid-cel`. Never reuse one static music track or generic SFX set across unrelated topics.

Go straight from `script.md` into narration, graphics, QA, and the browser review page unless the user asked to approve the script first, is supplying their own VO (VO-first workflow in [storybook-short.md](storybook-short.md)), or requested a paid Gemini API call without a configured key.

## 3. Narrate and align

- **Built-in TTS (`kokoro` / `gemini`):** Run `narrate.py` to synthesize cached per-scene audio, trim dead air, align words with Parakeet, sync `start` and `end` times back into `script.md`, and write `work/transcript.md`. Read `work/transcript.md` before coding graphics so animations and sound cues hit exact spoken words via `stage.cue("s03", "keyword", 1.2)`.
- **Custom / non-English VO (optional VO-first flow):** Give the user a clean copy-paste `[intonasi]` script (no pitch arrows, slashes, or bold formatting), wait for their audio file, then clean/trim pauses, build phrase-aligned `work/words.json`, compose video-specific music and scene-matched SFX (via `scripts/foley_kit.py` helpers, `sfx.py`, or custom synth/tracks), and master to `work/narration.wav` (`-14.0 LUFS`). See [storybook-short.md](storybook-short.md).

## 4. Build graphics efficiently

Point consecutive rows in `## Scenes` at `graphics/world.html` so `build.py` mounts one continuous composition and auto-injects `stage.css`, `stage.js`, `explainer-data.js`, plus `illustrated.js` (`Mode: illustrated`) or `three.min.js` and `studio3d.js` (`Mode: 3d`).

Build in one agent; the engines are designed for it. The engine APIs and a starter composition per mode are in [reference.md](reference.md).

- **Build on the engines.** Use `ExplainerStage`, `StoryBrush` / `IllustratedStage`, `Studio3D`, and `blender_export.py` instead of writing your own noise, shaders, or mesh packers. When authoring HTML/CSS/SVG graphics, follow `antislop-ui` (`C:\Users\USER\.gemini\config\skills\antislop-ui\SKILL.md`) and `antislop-human` (`C:\Users\USER\.gemini\config\skills\antislop-human\SKILL.md`) to avoid generic AI-slop styling and maintain WCAG AA contrast.
- **Make it a moving film, never slides.** One hero visual fills 60 to 85% of the frame and visibly transforms every 2 to 3 seconds: the camera dives, pans, or draws a live path, and objects morph rather than swap. Cards or text on a flat background with no moving hero visual read as a slide deck. Save the built-in single-beat visuals (`card:`, `flow:`, `number:`, and the rest) for one-off moments.
- **Keep labels readable.** Callouts are 1 to 4 words (`28px+` labels, `88px to 160px` hero numbers) with WCAG AA contrast, above the caption band (`y < 860` on `16:9`, `y < 1400` on default `9:16`, `y <= 1160` on `storybook-short` `9:16`). In `IllustratedStage`, never pass `y = 0` to `stage.drawLabel` (`y || 140` silently shifts labels down `+140px`).
- **Spend tokens where they show (Illustrated and 3D).** Pick one setting and move the camera through it instead of building a new world per scene. In Illustrated, bake each prop and character once and reuse it across scenes; prefer clean editorial cuts + `0.22s` punch-in settle over blinding white `pageWipe` flashes, oversize backgrounds `+160px` against camera sway, ground full-body characters, and keep macro scenes full-bleed without floating head stickers. In 3D, use procedural meshes and turn to Blender only when sculpted or fractured geometry clearly adds value.
- **Keep every frame deterministic on seek.** Bind updates to `stage.onTick` / `stage.onDraw` and end with `.finalize()`. Load sprites and 3D assets synchronously (hidden `<img>` tags in HTML for 2D sprites). Skip `Math.random()` and CSS `transform` rules on GSAP-animated elements, and put `data-layout-allow-overflow` on full-bleed `<canvas>` or offscreen art.

## 5. Preview, draft, QA, review, and final

1. **Token-light pre-flight:** Run `render.py "$P" --preview` (~3s) and inspect the single tiled `work/preview/contact.jpg` first to catch framing, contrast, or whiteout bugs. Open individual `work/preview/frame-*.png` files only when diagnosing a specific beat.
2. **Draft and QA:** Run `render.py "$P" --draft` and `qa.py "$P"`. Fix any failed check (`10/10` required) and inspect `work/qa/contact.jpg` and `work/qa/opening.jpg` (plus `work/qa/cuts/*.jpg` only around suspect transitions).
3. **Fresh-eyes check before the user sees it:** `qa.py` measures motion, not whether the video looks like slides. Give `work/qa/contact.jpg` and `work/qa/opening.jpg` to a fresh subagent with only the mode and the hook line (judge them yourself if your agent has no subagents), and ask: Does any frame read as a slide, meaning text or cards on a flat background with no moving hero visual? Do the first 15 seconds open on a striking visual that changes every 2 to 3 seconds? Does any art look like generic clip art? Fix every yes, re-render the draft, and check again.
4. **Browser review loop:** Start `review.py "$P"` in a background shell, share its URL, and run `review.py --poll "$P/work"` in the foreground. Apply feedback, re-run `narrate.py` only if spoken words changed, render `--draft`, refresh with `review.py "$P" --no-open`, run `review.py --ack "$P/work" BATCH_ID`, and poll again until approved.
5. **Final delivery:** Run `render.py "$P"` and `qa.py "$P"`, verify [eval.md](eval.md), ask the user to check voice pacing and mix balance, and report the final `.mp4` path, duration, and loudness (plus optional social captions when delivering `9:16` shorts). Offer to save custom theme/caption tweaks to `~/.config/video-explainer/style.json`. For post-render audio-only balance tweaks, regenerate the audio WAV and remux with `ffmpeg -c:v copy -c:a aac -b:a 256k` instead of re-rendering video frames.
