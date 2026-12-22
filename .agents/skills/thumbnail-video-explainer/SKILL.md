---
name: thumbnail-video-explainer
description: >-
  Create, revise, or optimize consistent, high-retention 9:16 YouTube Shorts
  thumbnails for animated video-explainer projects in the 2D children's
  storybook editorial series style. Use when asked to generate, revise, or
  optimize a YT Shorts thumbnail from a video project folder (reading
  script.md, preview frames/plates, and character sheet to export 1080x1920
  .jpg and .png thumbnails). Triggers on thumbnail YT Shorts, video explainer,
  and revisi/optimasi thumbnail.
---

# Thumbnail Video Explainer (9:16 YouTube Shorts)

Produces clean, scroll-stopping 9:16 YouTube Shorts thumbnails that share a cohesive **2D hand-drawn children's storybook editorial** aesthetic across every episode in a channel series.

---

## Design System & Anti-Skip Visual Formula (3 Clean Focal Points)

1. **Top Editorial Headline (7%–22% from top)**
   - Background: airy, uncluttered warm cream paper (`#FAF8F3`).
   - Font: simple, elegant editorial **serif** in Title Case — **no** ribbon banners, **no** thick white cartoon sticker outlines, **no** comic burst lines, **no** `?` speech bubbles.
   - Copy: compress into a **short 3–5 word curiosity hook** (never the full 7+ word video title) so it reads in `< 0.5s` on mobile:
     - Line 1: medium-weight dark espresso-brown (`#241E1A`) — e.g. `Buat Apa`, `Kok 400 Ton`, `Minyak & Air`, `Cuma Isi Angin,`
     - Line 2: larger bold/semibold accented in the episode's signature color — `#2672B8` (cobalt blue), `#D95D39` / `#C84B31` (terracotta-coral), `#C97A0A` (honey amber), or `#2E8B6E` (seafoam teal) — with `?` in `#241E1A`.
2. **Single Complementary Pill Tag (23%–28% from top)**
   - One minimal rounded pill directly beneath Line 2: pale tinted fill, thin matching border, crisp bold tracked uppercase sans-serif hook (e.g. `AIR TERLEMPAR KELUAR!`, `SEBERAT 200 MOBIL!`, `AIR = MAGNET MINI!`, `BADAI PARTIKEL ANGIN!`).
   - **Never** stack a second badge or put text inside or stuck onto the zoom-in loupe.
3. **Hero Object + Magnifying Zoom-In Loupe (30%–76% vertically)**
   - **Hero object** (mid-left or soaring/mid-right): drawn from the video's opening frame or plate, completely **unobstructed** by the character's head.
   - **Circular zoom-in loupe** (mid-right or opposite side): clean cobalt-blue rimmed magnifying circle connected by a delicate dotted line straight to the key mechanism, showing pure visual storytelling of the hidden physics/science mechanism (e.g. water flinging through drum holes, airfoil lift arrows, H2O molecules holding hands, pressurized air particles bouncing inside a tire). **Zero text inside or attached to the loupe.**
4. **Close-Up Character Expression Anchor (50%–95% vertically)**
   - **Head-and-upper-shoulders close-up ONLY** — no full body, no hands/arms, no shorts/sandals.
   - Seamlessly hand-inked in the exact same 2D watercolor & colored-pencil storybook style (sharp `#241E1A` outlines, paper grain, rosy freckled cheeks, dark flat cap/beret, beige collar) — **never** composite blurry PNG cutouts over plates via HTML/SVG.
   - Alternate lower-left / lower-right placement across episodes for channel grid variety, with wide-eyed curious wonder (`"o"` mouth, slightly raised eyebrows) gazing directly toward the hero object / zoom-in loupe to guide the viewer's eye.

---

## Bundled Reference Templates

- `assets/template-right-face.jpg` — Mid-left hero object + mid-right zoom-in loupe + lower-right close-up face (cobalt-blue accent).
- `assets/template-left-face.jpg` — Climbing/left-to-center hero object + mid-right zoom-in loupe + lower-left close-up face (terracotta-coral accent).

---

## Step-by-Step Workflow

### Step 1: Inspect Video Project
Read the target video folder's assets before writing the image prompt:
- `script.md` — identify the core curiosity hook, climax mechanism, and emphasis keywords.
- Opening frame or plate (`work/preview/frame-00-at-0s.png` or `media/plates/s01_hd.jpg`) — match exact hero object design and color palette.
- `work/preview/contact-sheet.jpg` — find the clearest visual metaphor for the zoom-in loupe (molecules, airflow, internal mechanism).
- Character sheet (`baby_character_sheet_2d.jpg` in the parent folder if present).
- Check the previous episode's thumbnail so lower-left / lower-right face placement alternates on the channel grid.

### Step 2: Draft High-Retention Copy & Prompt
- Pick a 3–5 word curiosity hook + 1 short uppercase pill tag. Apply the `antislop-copywriting` skill (`C:\Users\USER\.gemini\config\skills\antislop-copywriting\SKILL.md`) so headlines and pill tags stay sharp, natural, and free of AI-slop clichés.
- **Limit reference images passed to `image-generator` to at most 3 images** (`generate_image` max limit): pick 1 bundled template (`assets/template-right-face.jpg` or `assets/template-left-face.jpg`), 1 hero object frame/plate, and 1 character sheet or contact sheet.
- Explicitly enforce:
  - 9:16 vertical aspect ratio.
  - Exact Indonesian letter-by-letter spelling for Line 1, Line 2, and the single Pill Tag (zero watermarks or extra labels).
  - Unobstructed hero object/mechanism (dotted line target is completely clear of the character's head).
  - Seamless hand-drawn 2D watercolor & ink character rendering matching the template.

### Step 3: Generate & Inspect
Invoke the `image-generator` subagent. Once it finishes, call `read_file` on the generated `.jpg` to verify:
1. All Indonesian text is spelled accurately with zero typos.
2. Only 1 pill tag exists and there is zero stray text inside or attached to the loupe.
3. The hero mechanism/object and dotted-line connection are completely unobstructed.
4. Art style, outlines, and paper texture match the series seamlessly.

If anything fails these checks, send a targeted revision message to the subagent before exporting.

### Step 4: Export 1080×1920 (`thumbnail-yt-short.jpg` & `.png`)
Run [`scripts/export_thumb.ps1`](scripts/export_thumb.ps1) to center-crop minimally to exact 9:16 (`1080×1920`) and save both YouTube-ready `.jpg` (quality 92, `< 500 KB`) and lossless `.png` into the target video folder:

```powershell
powershell -ExecutionPolicy Bypass -File "C:\Users\USER\.gemini\config\skills\thumbnail-video-explainer\scripts\export_thumb.ps1" -SourcePath "<generated_jpg>" -OutputDir "<video_project_folder>"
```

**Sandbox-safe fallback pattern:** If writing directly to a target drive/folder outside the current workspace is blocked by the sandbox, export first to `<ArtifactDir>\scratch\` inside the sandbox, then copy to `<video_project_folder>` with `BypassSandbox: true`, and verify the exported `.jpg` via `read_file`.
