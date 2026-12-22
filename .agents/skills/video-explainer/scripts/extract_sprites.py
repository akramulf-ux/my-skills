"""Extract transparent RGBA PNG character sprites from a uniform-paper 2D character sheet using border flood-fill
so white/cream clothing enclosed inside outlines stays 100% opaque.

usage: extract_sprites.py SHEET_IMAGE OUT_DIR [--check CHECK_PNG]
"""
import argparse, os
from collections import deque
import numpy as np
from PIL import Image, ImageFilter

DEFAULT_CROPS_1376x768 = {
    "char_front":   (60,  35,  330, 462),
    "char_wave":    (380, 35,  680, 462),
    "char_side":    (705, 35,  965, 462),
    "char_back":    (1020, 35, 1300, 462),
    "char_happy":   (55,  496, 285, 706),
    "char_curious": (290, 496, 510, 706),
    "char_gentle":  (515, 496, 735, 706),
    "char_sleepy":  (740, 496, 965, 706),
    "char_seated":  (985, 488, 1285, 748),
}


def extract_sprite(crop_rgb, keep_grass=False, is_bust=False):
    h, w, _ = crop_rgb.shape
    corners = np.vstack([
        crop_rgb[:8, :8].reshape(-1, 3),
        crop_rgb[:8, -8:].reshape(-1, 3),
        crop_rgb[-8:, :8].reshape(-1, 3),
        crop_rgb[-8:, -8:].reshape(-1, 3),
    ])
    bg = np.median(corners, axis=0)
    diff = np.linalg.norm(crop_rgb - bg[None, None, :], axis=2)
    thresh = 20.0 if keep_grass else 24.0

    bg_mask = np.zeros((h, w), dtype=bool)
    q = deque()
    for x in range(w):
        if diff[0, x] < thresh and not bg_mask[0, x]:
            bg_mask[0, x] = True
            q.append((0, x))
    if not is_bust:
        for x in range(w):
            if diff[h - 1, x] < thresh and not bg_mask[h - 1, x]:
                bg_mask[h - 1, x] = True
                q.append((h - 1, x))
    else:
        for x in list(range(0, int(w * 0.22))) + list(range(int(w * 0.78), w)):
            if diff[h - 1, x] < thresh and not bg_mask[h - 1, x]:
                bg_mask[h - 1, x] = True
                q.append((h - 1, x))
    for y in range(h):
        for x in (0, w - 1):
            if diff[y, x] < thresh and not bg_mask[y, x]:
                bg_mask[y, x] = True
                q.append((y, x))

    while q:
        y, x = q.popleft()
        for ny, nx in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)):
            if 0 <= ny < h and 0 <= nx < w and not bg_mask[ny, nx] and diff[ny, nx] < thresh:
                bg_mask[ny, nx] = True
                q.append((ny, nx))

    alpha = (~bg_mask).astype(np.uint8) * 255
    soft = np.array(Image.fromarray(alpha, mode="L").filter(ImageFilter.GaussianBlur(radius=0.8)), dtype=np.float32)
    alpha_final = np.where(bg_mask, np.minimum(soft * 0.5, 80.0), np.clip(soft * 1.25, 0, 255))
    alpha_final = np.where(bg_mask & (diff < thresh * 0.78), 0.0, alpha_final)
    if is_bust:
        for dy in range(14):
            alpha_final[h - 1 - dy, :] *= dy / 14.0

    alpha_u8 = np.clip(alpha_final, 0, 255).astype(np.uint8)
    out = Image.fromarray(np.dstack([crop_rgb.astype(np.uint8), alpha_u8]), mode="RGBA")
    ys, xs = np.where(alpha_u8 > 20)
    if len(xs) > 0:
        pad = 6
        out = out.crop((max(0, int(xs.min()) - pad), max(0, int(ys.min()) - pad), min(w, int(xs.max()) + pad + 1), min(h, int(ys.max()) + pad + 1)))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("sheet")
    ap.add_argument("out_dir")
    ap.add_argument("--check", help="Optional verification contact sheet PNG path")
    a = ap.parse_args()

    im = Image.open(a.sheet).convert("RGB")
    sx, sy = im.width / 1376.0, im.height / 768.0
    arr = np.array(im, dtype=np.float32)
    os.makedirs(a.out_dir, exist_ok=True)
    saved = []
    for name, (x0, y0, x1, y1) in DEFAULT_CROPS_1376x768.items():
        crop = arr[int(y0 * sy):int(y1 * sy), int(x0 * sx):int(x1 * sx)]
        sp = extract_sprite(crop, keep_grass=(name == "char_seated"), is_bust=name in ("char_happy", "char_curious", "char_gentle", "char_sleepy"))
        sp.save(os.path.join(a.out_dir, f"{name}.png"))
        saved.append((name, sp))
        print(f"Saved {name}.png -> {sp.size}")

    if a.check:
        cell = 340
        sheet = Image.new("RGBA", (3 * cell, 3 * cell), (42, 74, 92, 255))
        for idx, (_, sp) in enumerate(saved):
            r, c = divmod(idx, 3)
            sc = min((cell - 28) / sp.width, (cell - 28) / sp.height)
            sp_r = sp.resize((max(1, int(sp.width * sc)), max(1, int(sp.height * sc))), Image.LANCZOS)
            sheet.alpha_composite(sp_r, (c * cell + (cell - sp_r.width) // 2, r * cell + (cell - sp_r.height) // 2))
        os.makedirs(os.path.dirname(os.path.abspath(a.check)), exist_ok=True)
        sheet.convert("RGB").save(a.check)
        print(f"Wrote verification contact sheet -> {a.check}")


if __name__ == "__main__":
    main()
