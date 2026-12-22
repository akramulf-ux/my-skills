# Hybrid 3D Cel-Shaded Playbook (2D Sprites + Toon 3D Worlds)

Production playbook for **Hybrid 3D Cel-Shaded** explainers (`9:16` Shorts or `16:9` widescreen): 2D illustrated character sprites grounded inside a toon-shaded, ink-outlined 3D Three.js world (`Studio3D` with `preset: "cel"`), combining true 3D orbital/crane/plunge cameras with motivated, invisible transitions.

## 1. Project Configuration

Use `Mode: hybrid` (alias for `Mode: 3d`) with `Style: hybrid-cel`. Supports both built-in TTS (`kokoro` / `gemini`) and custom VO-first `work/narration.wav` + `foley_kit.py` (see [storybook-short.md](storybook-short.md)).

```markdown
Mode: hybrid
Aspect: 9:16
Audience: general
Max duration: 90
Style: hybrid-cel
Voice: work/narration.wav
Captions: on
Music: none
Sound effects: off
Transition: motion
```

## 2. Pipeline Setup (`Studio3D` Cel Mode)

- **Initialize cel studio:** `Studio3D.create("world-comp", "#webgl", { preset: "cel", background: 0x87c5e8 })` enables warm daylight editorial lighting, low fog, and restrained bloom (`bloomStrength: 0.14`) so toon surfaces stay crisp without whiteout.
- **Toon surfaces & ink outlines:**
  - Use `studio.materials.toon(hex, { steps: 3 })` for cel-shaded buildings, terrain, vehicles, and props (`steps` supports `2`, `3`, or `4`).
  - Add architectural/structural comic edges with `studio.addEdgeInk(mesh, { color: 0x1c1917, threshold: 24 })`.
  - Add rounded silhouette outlines (helmets, pipes, spheres) with `studio.addHullOutline(mesh, { thickness: 0.035, color: 0x1c1917 })`.
- **Grounded 2D character sprites:**
  - Preload character PNGs synchronously via hidden `<img id="char-hero" src="../assets/media/char_front.png">` in the HTML template.
  - Build upright 3D cards with `const hero = studio.makeSpriteCard("#char-hero", { width: 1.6 })` (pivot defaults to feet `y = 0` so characters sit cleanly on floors/tables).
  - In `studio.onTick(...)`, call `studio.faceCameraY(hero)` so 2D sprites stay upright and face the camera through 3D orbits and crane moves.
  - For word-synced lip-sync, draw the character onto an offscreen canvas via `studio.createCanvasTexture(...)`, mask/draw the mouth from `window.__EXPLAINER_DATA__` / `stage`, and pass that canvas to `makeSpriteCard` (`tex.needsUpdate = true` each tick).

## 3. Cinematic Camera & Motivated Transition Playbook

Never leave a shot static for more than `1.5s` and avoid generic template wipes/dissolves. Drive every cut through spatial geometry, camera momentum, or lighting contrast:

1. **Vertical Axis Storytelling (9:16 Signature):** Contrast depth and height by pulling back through a cutaway cross-section, then shooting vertically up or plunging straight down a shaft/tunnel (`ease: "whip"`).
2. **3D Orbital / Arc Shots & Crane-Up:** Use `studio.orbitPose({ center, radius, angle, elevation, targetYOffset, fov })` in `setCameraPath` (or `onTick`) to reveal empty chairs, hidden details, or depth staging across foreground/background characters.
3. **Crash Zoom Match-Cut:** Drive a fast `ease: "whip"` push-in toward a character face or key object -> hard `ease: "cut"` at peak frame-filling scale to a matching silhouette/scale in the next scene -> `ease: "snap"` pull-out to reveal the new setting.
4. **Foreground Occlusion Wipe (Invisible Cut):** Move a 3D beam, helmet, door, or foreground character across the lens (`z` close to camera) to mask a location or time jump without any fade or flash.
5. **Leading-Line Whip-Track:** Glide the camera fast (`ease: "whip"`) along a continuous 3D rail, pipe, cable, or road to link cause and effect in one continuous motion.
6. **In-Camera Lighting & Mood Morph:** Use `studio.setSkyMood(mix, sunnyCfg, stormCfg)` inside one continuous shot (e.g., sunny desert -> dark storm or day -> night time-lapse) instead of cutting across disconnected slides.
7. **Pacing & Continuity:** Pair slow linear/smooth pushes with quiet emotional beats; pair `whip` / `snap` ramps with whoosh/impact foley. Carry the exit motion vector of shot A into the entry vector of shot B, and color-code acts (e.g., cold indigo underground vs warm terracotta surface vs golden payoff).

## 4. Minimal Starter Composition (`graphics/world.html`)

```html
<template id="world-tpl">
  <div data-composition-id="world-comp" data-width="1080" data-height="1920" data-duration="12.00">
    <img id="hero-img" src="../assets/media/char_front.png" alt="" style="display:none" />
    <canvas id="webgl" width="1080" height="1920" data-layout-allow-overflow style="position:absolute;inset:0;width:100%;height:100%"></canvas>
    <script>
      const studio = Studio3D.create("world-comp", "#webgl", { preset: "cel" });
      const ground = new THREE.Mesh(new THREE.BoxGeometry(24, 0.4, 24), studio.materials.toon(0xd97757));
      ground.position.y = -0.2;
      studio.addEdgeInk(ground);
      const tower = new THREE.Mesh(new THREE.BoxGeometry(1.6, 4.2, 1.6), studio.materials.toon(0xf59e0b));
      tower.position.set(0, 2.1, -2.5);
      studio.addEdgeInk(tower);
      const hero = studio.makeSpriteCard("#hero-img", { width: 1.7 });
      hero.position.set(0, 0, 0.8);
      const plaque = studio.makePlaque("HYBRID CEL 3D", { width: 2.8, bg: "#1C1917", fg: "#FFFDF8", border: "#F59E0B" });
      plaque.position.set(0, 3.2, 0.8);
      studio.scene.add(ground, tower, hero, plaque);

      studio.setCameraPath([
        Object.assign({ t: 0.0 }, studio.orbitPose({ center: [0, 1.4, 0], radius: 5.4, angle: -0.35, elevation: 0.2, fov: 44 })),
        Object.assign({ t: 4.0, ease: "smooth" }, studio.orbitPose({ center: [0, 1.6, 0], radius: 4.8, angle: 0.55, elevation: 1.1, fov: 42 })),
        Object.assign({ t: 6.0, ease: "whip" }, { pos: [0, 1.9, 1.9], target: [0, 1.8, 0.8], fov: 36 }),
        Object.assign({ t: 6.04, ease: "cut" }, { pos: [0, 6.2, 0.5], target: [0, 0.8, 0], fov: 50 }),
        Object.assign({ t: 12.0, ease: "snap" }, { pos: [2.2, 2.4, 6.4], target: [0, 1.4, 0], fov: 42 }),
      ]);

      const dayMood = { bg: 0x87c5e8, keyColor: 0xfffbeb, keyIntensity: 1.35, hemiSky: 0xfff7ed, hemiGround: 0x3b2f2f, hemiIntensity: 0.95 };
      const duskMood = { bg: 0x1e293b, keyColor: 0xf97316, keyIntensity: 0.95, hemiSky: 0x475569, hemiGround: 0x0f172a, hemiIntensity: 0.7 };
      studio.onTick((t) => {
        studio.faceCameraY(hero);
        studio.faceCamera(plaque);
        studio.clampAboveCaptions(plaque);
        studio.setSkyMood(studio.smoothstep(7.0, 11.5, t), dayMood, duskMood);
      }).finalize();
    </script>
  </div>
</template>
```
