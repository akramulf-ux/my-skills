---
name: editing-clipper
description: Use when turning raw vertical talking-head or podcast clips into retention-edited Shorts, TikToks, or Reels with jump-cuts, adaptive headroom captions, motion-graphic pattern interrupts, B-roll cutaways, transitions, and studio SFX (with or without BGM).
---

# Editing Clipper

Turn raw vertical (`9:16`) talking-head or podcast clips into high-retention, studio-polished short-form edits using FFmpeg + single-pass headless Chrome CDP (`1080×1920`, `30 fps`).

## Core Rules

1. **Never guess trimmed timestamps.** After jump-cutting dead air, **always listen** to the trimmed `.mp3` chunks and inspect the `0.1s` RMS energy profile via `read_file` before placing captions, motion graphics, B-roll, or SFX.
2. **Never cover the speaker's face, hair, or hijab.** Measure exact `head_top_y` pixels on the graded base video first, then route captions to `upper` / `upper_compact` (empty top headroom with `#scrim-top`), `ws_upper` (empty upper wall on wide shots), or `lower` (over dark chest/mic with `#scrim-bottom`).
3. **Never run multi-tab Chrome CDP or FFmpeg `trim+concat` with `image2pipe`.** Use ONE headless Chrome (`--headless=new --no-sandbox --disable-gpu`), ONE tab, ONE FFmpeg overlay pipe (`[0:v][1:v]overlay=0:0:shortest=1`). Multi-tab parallel CDP deadlocks the compositor and `trim+image2pipe` drops frames.
4. **Prefer GPU video encoding (`h264_nvenc`) when available.** Check `ffmpeg -encoders` for `h264_nvenc`; when supported, encode intermediate and final video passes (`base_trimmed.mp4`, `base_graded.mp4`, `video_noaudio.mp4`) with `-c:v h264_nvenc -preset p4 -cq 19 -pix_fmt yuv420p` (falling back to `libx264` if NVENC is unavailable). Keep `--disable-gpu` on headless Chrome for transparent CDP stability.
5. **Never write scratch/temp files into the user's project workspace.** Put all intermediates in the conversation scratch directory and write only the final `.mp4` (and requested assets) to the workspace.
6. **Respect audio preferences.** If the user asks for no BGM, mix mastered VO + SFX only.

---

## Workflow

### Phase 0: Confirm Preferences
Clarify any unspecified choices before rendering:
- **Pacing:** Jump-cut silences `≥ 0.65s` down to `~0.20s` breath (recommended) vs keep raw duration.
- **Audio:** Mastered VO + SFX only (for TikTok/Reels sound) vs VO + SFX + BGM (auto-ducked `-15` to `-20 dB`).
- **Scope:** `~24–25s` preview first (recommended for style/placement check) vs full clip render.
- **Style Preset:** See [references/styles.md](references/styles.md) (`Clean MG Editorial` vs `Editorial Rotoscope + B-Roll`).

### Phase 1: Inspect, Jump-Cut & Lock Audio Timing
1. Probe source (`ffprobe`) and detect camera cuts (`scdet=t=10`) + silences (`silencedetect=noise=-34dB:d=0.55`).
2. For silences `≥ 0.65s`, remove `[s_start + 0.10, s_end - 0.10]` (keeping `0.20s` natural breath, never cutting first `0.3s` or last `0.4s`).
3. Concat kept segments via FFmpeg `filter_complex` with `fps=30` CFR and `afade` `5ms` micro-fades at internal joints → `base_trimmed.mp4`.
4. Master VO (`48 kHz` stereo PCM) → `vo_master.wav`:
   `highpass=f=80,equalizer=f=3500:t=q:w=1.2:g=2.5,acompressor=threshold=-22dB:ratio=3:attack=8:release=120:makeup=7dB,loudnorm=I=-14:TP=-1.5:LRA=8`
5. Export `~25–30s` `.mp3` chunks + `0.1s` RMS energy JSON, then **listen via `read_file`** to lock every caption phrase, MG cue, B-roll window, and SFX timestamp to `±0.05s`.

### Phase 2: Measure Headroom & Apply Base Camera Motion + Grade
1. Apply color grade (`eq=contrast=1.06:brightness=0.02:saturation=1.03` on MCU; `contrast=1.09:brightness=-0.02:saturation=0.98` on Wide Shot).
2. Apply camera dynamics via `zoompan` (`d=1`, `s=1080x1920`, `fps=30`):
   - **Intro Hook (`0.00–0.43s`):** Fast `easeOutCubic` zoom-out (`1.65× → 1.04×`).
   - **Jump-Cut Punch-Ins:** Alternate subtle crops (`1.00× / 1.07× / 1.04×`) across jump-cuts so edits feel intentional.
   - **Wide Shot Scale Creep:** Slow continuous push-in (`1.00× → 1.08×`).
   - **6-Frame Zoom-Blur Cuts:** `gblur` pulse (`sigma=8 → 18 → 8`) + `+0.06×` zoom across camera cuts.
3. Sample raw RGB rows on `base_graded.mp4` at key frames to verify exact `head_top_y` pixels before finalizing `timeline.json` caption `top`/`bottom` offsets.

### Phase 3: Render Motion-Graphic & Caption Overlay (Single-Pass Chrome CDP)
1. Build `timeline.json` + `overlay.html` (`1080×1920`, `background: transparent`, deterministic `window.renderFrame(frameIdx) -> stateKey`).
2. Load local geometric/serif fonts via `@font-face` (`Raleway`, `Playfair Display`, or `Segoe UI` + `font-variant-numeric: lining-nums`).
3. Connect Node (`WebSocket` CDP) to Chrome (`--headless=new --no-sandbox --disable-gpu --remote-debugging-port=0 --window-size=1080,1920 --hide-scrollbars --allow-file-access-from-files`):
   - Set `Emulation.setDefaultBackgroundColorOverride` (`rgba(0,0,0,0)`).
   - Wait for `document.fonts.ready`.
   - Loop `0..totalFrames-1`: call `window.renderFrame(i)` (throw if `exceptionDetails`), reuse cached PNG buffer when `stateKey` is unchanged, and pipe PNGs into FFmpeg (`-f image2pipe -vcodec png -r 30 -i pipe:0` with `[0:v][1:v]overlay=0:0:shortest=1,format=yuv420p[v]`, encoded via `-c:v h264_nvenc -preset p4 -cq 19` when available, else `libx264`).
   - Verify exact `nb_frames` and `duration` of `video_noaudio.mp4` via `ffprobe`.

### Phase 4: Synthesize Studio SFX & Mux Audio
1. Run `python scripts/sfx_gen.py <out_dir>` to generate clean `48 kHz` stereo WAV SFX (`intro_riser_impact`, `filmburn_whoosh`, `sub_boom`, `ui_pop`, `micro_blip`, `whip_swoosh`, `shutter_click`).
2. Mix `vo_master.wav` + timestamped SFX cues (`adelay`, `-7` to `-14 dB` relative to VO, `amix=normalize=0`, `alimiter=limit=0.95`) — add ducked BGM only if requested.
3. Mux `video_noaudio.mp4` + `audio_mix.wav` (`-c:v copy -c:a aac -b:a 192k -movflags +faststart`).

### Phase 5: Mandatory Visual & Audio Verification
1. Run `ffprobe` and `volumedetect` (`mean_volume` ~`-15` to `-18 dB`, `max_volume <= -0.2 dB`).
2. Extract a contact sheet (`verify_frames.jpg`) covering intro, all caption layouts, all MG/B-roll scenes, and closing frame, plus audio check `.mp3`s.
3. Inspect both the contact sheet and audio via `read_file` to confirm zero face/hijab overlap, crisp rendering, clean SFX sync, and zero clicks before delivering the final file link.
