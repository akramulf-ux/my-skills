# Editing Clipper Style Presets

## Style 1: Clean Motion-Graphic Editorial (`@andy_feb`)
- **Best for:** Solo or dual-mic reflective/advice podcast clips without external B-roll footage.
- **Typography:** Clean geometric sans-serif (`Raleway` / `Montserrat`), 3-tier mixed scale (`40px` / `60px` / `80–92px`), `4-frame` (`0.133s`) entrance (`opacity 0→1`, `blur 10px→0`, `translateY 14px→0`).
- **Palette:**
  - Base: `#FFFFFF`
  - Positive / Protagonist Accent: `#08B8F8` (cyan)
  - Negative / Confrontational Accent: `#FF3B30` with soft red outer glow (`0 0 28px rgba(255,45,45,0.75)`)
  - MG Canvas: `#FFFFFF` with diagonal light sheen + dark radial vignette
- **Scrims & Safe Zones:**
  - `upper_compact`: `top: 220px` (1-line above Host hair)
  - `upper`: `top: 235px` (above Guest head/hijab + `#scrim-top` `33%`)
  - `ws_upper`: `top: 330px` (upper wall on Wide Shot + `dual` scrim)
  - `lower` / `mg_lower`: `bottom: 390px` (`#scrim-bottom` `52%`)
- **4 Core MG Patterns (insert every `2.5–3.5s`):**
  1. `crowd_dof`: `#FFFFFF` + radial dark vignette + crisp central red outlined figure + 10 grey/black silhouettes with `blur(7px)` foreground DOF.
  2. `trim_ring`: White diagonal sheen + `#08B8F8` line-art celebratory figure + SVG `stroke-dashoffset` Trim-Path circle with up/down arrows.
  3. `chromatic_icon`: White card → radial vignette + `1.9×` rack-focus zoom + 3-layer RGB chromatic aberration (`#00E5FF` `-5px`, `#FF2A2A` `+5px`).
  4. `scale_bars`: Vertical comparison bars (`100% KITA` cyan vs `200% MEREKA` red+glow, or `100% MEREKA` vs `40% KITA` with chromatic edge).
- **Floating Micro-Icons:** `76×76` SVG callouts placed cleanly at `y: 185px` above `upper` captions (`relate_nodes`, `down_crowd`, `shield_check`, `arrow_out`).
- **Transitions:** `10-frame` (`0.33s`) Warm 16mm Film Burn (`amber/orange/gold/white` `<canvas>`), `10-frame` Clean White Cross-Dissolve, `6-frame` (`0.20s`) Directional Zoom-Blur Cut.

---

## Style 2: Editorial Rotoscope + B-Roll Storytelling (`@penyihir.video`)
- **Reference Assets:** `d:\Gemini project\clipper\style_assets\style_after_penyihir_broll.md` & `.json`
- **Best for:** Storytelling clips with stock B-roll cutaways, quotes, and fast-paced visual metaphors (`ASL ≈ 2.64s`).
- **Typography:** Dual-font pairing — **Editorial Serif Italic** (connectors, English phrases, inner thoughts) + **Bold Geometric Sans** (anchor nouns, numbers, highlighted box words), `3–4 frame` blur-to-sharp entrance, NO heavy bottom scrim (text sits over dark chest/mic or clean B-roll mid-frame).
- **Palette:**
  - Base: `#FFFFFF`
  - Highlighter Box Sweep: `#FFA600` (`left-to-right` wipe in `6–8 frames`)
  - Gold Accent Text: `#F0C702`
  - PIP Rotoscope Border: `#BBAF32`
  - Black MG Canvas: `#000000` with white-glow (`blur 12–18px`) line-art icons
- **3 B-Roll Modes (`1.4–4.0s` per cutaway):**
  1. **Rotoscope BG / Dual-PIP (`0 ms` offset):** Segmented speaker in foreground over blurred cutout collage, glowing silhouette/`?` marks, or 2 `#BBAF32`-bordered rounded PIP cards (reused as callback across speakers).
  2. **Full-Bleed Stock B-Roll (`-50` to `+150 ms`):** Cool/filmic graded stock clips for literal nouns/metaphors with slow `1.00× → 1.06×` push-in.
  3. **Letterbox 4:3 on Black (`0 ms`):** Sudden `4:3` centered crop on `#000000` synced with `sfx_shutter_click` for speaker handoff or quote commentary.
- **Transitions & MG:** `75%` Hard Cuts + SFX (`shutter_click`, `ui_pop`, `sub_thud`), `2D camera pan/slide` inside black-canvas MG, `rack-focus` blur over talking-head, and sparse `10-frame` Warm Film Burn into emotional B-roll.
