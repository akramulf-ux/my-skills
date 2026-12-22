# Vertical 9:16 Kids Storybook Short Playbook (VO-First)

Battle-tested workflow for `9:16` (`1080x1920`) `Mode: illustrated` educational shorts with a recurring 2D picture-book character, user-supplied or custom non-English voiceover (e.g., Indonesian AI/child VO), zero-noise cartoon foley, and viral-ready opening hooks.

## 1. Default Project Configuration

Use the built-in `storybook-short` preset (`styles/storybook-short.json`: `#FAF8F3` cream paper, `caption_y["9:16"] = 1310`, `40px` bold captions, `#241E1AE8` pill, `max_words: 4`, `max_chars: 28`, `#D95D39` terracotta emphasis).

```markdown
Mode: illustrated
Aspect: 9:16
Audience: eli5
Max duration: 95
Style: storybook-short
Voice: work/narration.wav
Captions: on
Music: none
Sound effects: off
Transition: motion
```

> **Why `Voice: work/narration.wav` + `Music: none`?** When using `foley_kit.py` to pre-master stereo VO + ducked music + cartoon SFX into `work/narration.wav`, setting `Voice: work/narration.wav` (instead of `Voice: none` + `Music: ...`) keeps the exact stereo mix at full volume from sample 0 — avoiding `build.py`'s automatic `0.8s` fade-in ramp on unvoiced `Music:` tracks while still keeping `Captions: on` from `work/words.json`.

## 2. Step-by-Step VO-First Pipeline

Skip double-rendering an unvoiced draft first. Lock the voice timing first so visuals, captions, music, and foley render cleanly in a single 1080p pass.

1. **Fact-check & structure (9 scenes, 105–125 spoken words -> ~65–85s voiced):**
   - Verify real physics/mechanics and concrete numbers (e.g., `0°C` freezing, `100°C` water boiling lock, `103°C` Curie magnet) before simplifying into child-friendly metaphors.
   - Structure 9 beats: `s01` curiosity hook question -> `s02` core secret twist -> `s03` cutaway/inside reveal -> `s04–s07` step-by-step mechanical chain -> `s08` complete loop / summary -> `s09` warm everyday payoff.
   - Save draft `script.md` and copy/extract character sprites into `$P/media/char_*.png`.
2. **Give the user a copy-paste VO script and pause for their audio:**
   - Format purely as `[intonasi] teks dialog` per scene so it pastes straight into any AI voice generator or recording app.
   - **Never include** pitch arrows (`↗`, `↘`), slash pauses (`/`), markdown bold (`**`), or extra stage prose inside the copy-paste block.
3. **Prepare VO, build exact captions, and master audio (`scripts/foley_kit.py`):**
   - **Do NOT run `narrate.py` on non-English VO** (local Parakeet is English-only and misaligns Indonesian/other languages).
   - Run a small project script importing `foley_kit`:
     1. `vo_raw = load_clean_vo(raw_vo_path)` (48 kHz mono, 85 Hz HPF, warm presence EQ, gentle compressor).
     2. `segs = detect_speech_segments(vo_raw)` — inspect silence gaps and speech spans.
     3. `vo_clean, total_dur = trim_and_pad_vo(vo_raw, cuts=..., whisper_ranges=..., lead_pad=0.25, tail_pad=1.15)` — trim dead gaps `> 1.1s` down to `~0.45–0.55s`, lift whispered words (`gain=1.35–1.55`), and snap exact length to `30 fps`.
     4. Update exact `start` / `end` timestamps in `script.md` (`## Scenes`) and write syllable-weighted phrase-aligned `work/words.json` matching every spoken segment so captions never drift.
     5. **Tailor the music bed to the video's topic, mood, and pacing** — never reuse the exact same track across different videos. Pick a fitting mood/tempo/key in `synth_music_for_vo(total_dur, mood=..., bpm=..., key_shift=...)` (`warm_acoustic`, `playful_marimba`, `curious_plucks`, `dreamy_lullaby`), compose a custom progression for the topic, or generate/import a matching track (`generate.py music` / `synth:<mood>`), keeping it warm and low-passed around `1.45–1.8 kHz` under VO.
     6. **Design SFX specifically for each scene's real objects and actions** (never copy a generic SFX cue sheet between videos):
        - Use clean tonal/harmonic foley helpers from `scripts/foley_kit.py` (`sfx_droplet`, `sfx_liquid_flow`, `sfx_wood_pop`, `sfx_mechanical_click`, `sfx_spring_boing`, `sfx_question_chirp`, `sfx_harp_glide`, `sfx_piston_bounce`, `sfx_wood_tick`, `sfx_slide_tone`, `sfx_sparkle`, `sfx_bell`, `sfx_clink`), write custom scene-specific foley functions for unique props (e.g., clock gears, magnet snap, kettle hum, rocket pulse), or pair with `sfx.py` cues whenever they fit the visual.
        - Avoid harsh filtered white-noise wind/hiss over narration — prefer crisp, pleasant, story-matched sound design.
     7. Mix & normalize with `master_vo_mix(vo_clean, music, sfx_buf, out_wav="$P/work/narration.wav")` (starting balance: VO `-14.8 LUFS`, music `-21.2 LUFS` with `-4.8 dB` speech ducking, SFX `+4.0 dB` with `-1.5 dB` ducking, master `-14.0 LUFS`, soft ceiling `-1.8 dBFS` — adjust levels to suit the video's energy and voice tone). Also save a backup copy at `$P/media/final_mix.wav`.
4. **Build `graphics/world.html`, preview, render, and QA (`10/10`):**
   - Run `render.py "$P" --preview` -> inspect `work/preview/contact.jpg`.
   - Run `render.py "$P" --draft` -> `qa.py "$P"` -> inspect `work/qa/contact.jpg`, `work/qa/opening.jpg`, and do a fresh-eyes visual check (subagent or cold look).
   - Run `render.py "$P"` and `qa.py "$P"` (`10/10` required), verify opening frame `t = 0.00s`, transitions, and audio levels.
5. **Fast audio-only iteration (skip re-rendering video frames):**
   - If the user asks only to tweak music/SFX/VO volume after a 1080p render, regenerate `work/narration.wav` and remux directly in ~5 seconds:
     ```bash
     ffmpeg -y -i "$P/renders/<slug>-vN.mp4" -i "$P/work/narration.wav" -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -b:a 256k -shortest "$P/renders/<slug>-vNEXT.mp4"
     ```
   - Re-verify loudness/sync with `qa.py` or `ffmpeg -af ebur128`.
6. **Post-delivery social pack:**
   - Provide **3 TikTok/Reels/Shorts caption options** (1. Curiosity/interactive hook, 2. Short punchy FYP, 3. Parenting save/share) with relevant hashtags, plus the recommended `0.5s` cover frame timestamp.

## 3. Character Sheet & Sprite Extraction

- Keep a consistent hand-drawn 2D picture-book character across episodes (`#FAF8F3` cream paper, matte gouache, colored pencil outlines, soft warm cheeks — never glossy 3D CGI).
- Extract transparent RGBA sprites with border BFS flood-fill so white/cream shirts stay 100% opaque:
  ```bash
  $PY $S/extract_sprites.py path/to/character_sheet.jpg "$P/media" --check "$P/work/sprites_check.png"
  ```
- Inspect `sprites_check.png` on its dark teal backdrop to verify zero background halo and zero holes inside clothing.
- Preload sprites synchronously in `graphics/world.html` via hidden `<img src="../assets/media/char_*.png">` tags (HyperFrames waits for `<img>` load before frame 0; never rely on unawaited `new Image()`).

## 4. Visual Craft & Pitfall Checklist (`Illustrated` `9:16`)

- **Thumbnail-ready 2-line opening hook at `t = 0.00s`:**
  - Visible from **frame 0** (`t = 0.00s`, no slow fade-in from blank), kept in the safe upper zone (`y = 80..255`).
  - Line 1: Bold dark sepia ink (`#2E2219`) with soft cream sticker outline (`#FFFBF2`, `lineJoin = "round"`).
  - Line 2: Highlighted inside a pre-baked 3-frame boiling swallowtail gouache ribbon with a high-contrast colored keyword accent (e.g., `#FF9E64` / `#FFE17D`) and twin hand-drawn frost/sparkle stars.
- **2-beat visual rhythm in the first 15 seconds:**
  - Split `s01` and `s02` into two distinct camera/staging beats every `2.5–3.5s` (e.g., Beat 1A wide kitchen reveal -> Beat 1B macro close-up; Beat 2A warm object -> Beat 2B mechanism close-up).
- **Clean editorial cuts, never whiteout wipes:**
  - Cut cleanly on exact scene boundaries with a crisp `0.22s` camera punch-in settle (`scale 1.035 -> 1.00`).
  - **Avoid** solid cream/white `stage.pageWipe()` slabs (causes blinding flashes) and avoid slow muddy cross-dissolves across contrasting dark/light palettes.
- **Ground characters with word-synced lip-sync; never float head stickers:**
  - Place full-body sprites grounded on floors/counters/mats in overview and room scenes (`s01`, `s02A`, `s05`, `s09`) with soft contact shadows and subtle breathing/head-bob motion.
  - Drive **word-synced mouth animation** on visible character sprites using `IllustratedStage`'s `speech` payload (`speech.speaking`, `speech.openness`, `speech.mouthWidth`, `speech.viseme` from `words.json`): softly blend a skin-toned cover over the static sprite mouth when speaking and draw a matching hand-drawn picture-book mouth (`#382C24` sepia outline + soft coral tongue) that opens/closes with every spoken word. Verified normalized mouth anchors for the standard baby sheet: `side` `(0.845, 0.342, patch 18x12)`, `wave` `(0.525, 0.352, patch 26x12)`, `front` `(0.500, 0.372, patch 34x19, alwaysMask: true)` because `char_front.png` has a wider open smile that must stay fully masked even during silent pauses (draw a closed smile curve when silent).
  - Let full-bleed painterly mechanical close-ups own 100% of macro scenes (`s03`, `s04`, `s06`, `s07`, `s08`) — never paste detached circular bust stickers over frame borders.
- **Zero blank canvas edges during camera sway:**
  - Paint background panels with `+160px` bleed beyond `(0..W, 0..H)` and extend pipes/counters to `-140..W+140`.
- **CRITICAL `illustrated.js` `drawLabel` gotcha (`y = 0` bug):**
  - `stage.drawLabel(ctx, text, x, y)` internally evaluates `Number(y || 140)`. Passing `y = 0` inside a `ctx.translate(cx, cy)` block silently shifts the badge `+140px` downward into the caption bar!
  - Always scale around `(x, y)` using `ctx.translate(x, y); ctx.scale(s, s); ctx.translate(-x, -y);` and pass real non-zero canvas coordinates `(x, y)`.
  - Keep all lower labels/callouts at `y <= 1160` so they stay well clear of the `y = 1310` caption band.
- **Hand-drawn painterly warmth, never flat clip art:**
  - Use `StoryBrush` (`fillPastel` with `tooth: 0.34–0.40`, `gouacheFill`, `crayonStroke` in warm sepia `#382C24`, `drawDryRibbon`, `drawBlush`) and pre-bake static props/backgrounds once via `bake` / `bakeBoil`.
- **Video-matched, clean SFX (no harsh static hiss):**
  - Always design sound effects specifically for the props and physics shown in each scene (not a fixed list copied from another episode). Avoid noisy white-noise wind/static (`rng.standard_normal()`) over child VO; use `scripts/foley_kit.py` tonal building blocks or custom topic-matched foley.

### Cinematic 2.5D Camera & Motivated Transitions

Bring the same dynamic visual storytelling into `Mode: illustrated` (or upgrade to `Mode: hybrid` + `Style: hybrid-cel` in [hybrid-cel-3d.md](hybrid-cel-3d.md) when true 3D orbital/crane cameras are needed):

- **Vertical axis dive & rise:** Pull back through a cutaway cross-section or plunge/ascend vertically across stacked layers with speed-ramped camera offsets and vertical streaks.
- **Multi-plane parallax depth:** Separate background, midground props, grounded characters, and foreground elements with distinct scroll multipliers during pans and push-ins.
- **Crash-zoom match-cut:** Fast push-in onto an expression or prop -> hard match-cut at identical scale to the next scene's matching silhouette -> fast pull-out settle.
- **Foreground object wipe:** Pass a foreground door, lid, bubble, or character shoulder across the lens to hide location or time jumps without white flashes.
- **Leading-line whip-track:** Track quickly along pipes, wires, water flow, or motion paths to connect cause and effect in one continuous move.
- **In-camera lighting & mood morph:** Shift sky/wall color temperature, lamp glow, or sun-flare bloom within a single continuous shot to mark time passing or emotional turns.
