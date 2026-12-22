"""Generate studio-grade 48kHz stereo SFX WAVs (stdlib only) for editing-clipper."""
import math
import os
import random
import struct
import sys
import wave

SR = 48000


def write_stereo_wav(path, samples_l, samples_r):
    with wave.open(path, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        buf = bytearray()
        for l, r in zip(samples_l, samples_r):
            il = max(-32767, min(32767, int(l * 32767.0)))
            ir = max(-32767, min(32767, int(r * 32767.0)))
            buf += struct.pack("<hh", il, ir)
        wf.writeframes(buf)


def pink_noise(n, seed=42):
    rng = random.Random(seed)
    b0 = b1 = b2 = b3 = b4 = b5 = b6 = 0.0
    out = []
    for _ in range(n):
        white = rng.uniform(-1.0, 1.0)
        b0 = 0.99886 * b0 + white * 0.0555179
        b1 = 0.99332 * b1 + white * 0.0750759
        b2 = 0.96900 * b2 + white * 0.1538520
        b3 = 0.86650 * b3 + white * 0.3104856
        b4 = 0.55000 * b4 + white * 0.5329522
        b5 = -0.7616 * b5 - white * 0.0168980
        pink = (b0 + b1 + b2 + b3 + b4 + b5 + b6 + white * 0.5362) * 0.11
        b6 = white * 0.115926
        out.append(max(-1.0, min(1.0, pink)))
    return out


def svf_bandpass(samples, freq_fn, q=1.6):
    lp = 0.0
    bp = 0.0
    out = []
    for i, x in enumerate(samples):
        f = freq_fn(i / SR)
        f_coeff = 2.0 * math.sin(math.pi * min(f, SR * 0.4) / SR)
        hp = x - lp - (1.0 / q) * bp
        bp += f_coeff * hp
        lp += f_coeff * bp
        out.append(bp)
    return out


def generate_all(out_dir):
    os.makedirs(out_dir, exist_ok=True)

    # 1. sfx_filmburn_whoosh.wav (0.42s warm air sweep)
    n1 = int(SR * 0.42)
    nl, nr = pink_noise(n1, 101), pink_noise(n1, 202)
    f_fn = lambda t: 300.0 + 950.0 * math.sin(math.pi * min(1.0, t / 0.42))
    fl, fr = svf_bandpass(nl, f_fn, q=1.3), svf_bandpass(nr, f_fn, q=1.3)
    sl, sr = [], []
    for i in range(n1):
        t = i / SR
        env = math.sin(math.pi * (t / 0.42)) ** 1.6
        body = 0.18 * math.sin(2 * math.pi * (95.0 - 35.0 * (t / 0.42)) * t) * env
        sl.append(max(-0.95, min(0.95, fl[i] * env * 1.4 + body)))
        sr.append(max(-0.95, min(0.95, fr[i] * env * 1.4 + body)))
    write_stereo_wav(os.path.join(out_dir, "sfx_filmburn_whoosh.wav"), sl, sr)

    # 2. sfx_intro_riser_impact.wav (0.50s swell -> impact)
    n2 = int(SR * 0.50)
    nl, nr = pink_noise(n2, 303), pink_noise(n2, 404)
    fn2 = lambda t: 250.0 + 1400.0 * min(1.0, t / 0.18) if t < 0.18 else 600.0 * math.exp(-(t - 0.18) * 5.0)
    fl, fr = svf_bandpass(nl, fn2, q=1.4), svf_bandpass(nr, fn2, q=1.4)
    sl, sr, phase = [], [], 0.0
    for i in range(n2):
        t = i / SR
        if t < 0.16:
            env_n, hit = (t / 0.16) ** 2.0, 0.0
        else:
            dt = t - 0.16
            env_n = math.exp(-dt * 8.5)
            phase += 2.0 * math.pi * (46.0 + 75.0 * math.exp(-dt * 18.0)) / SR
            hit = 0.68 * math.sin(phase) * math.exp(-dt * 7.0) * min(1.0, dt / 0.008)
        sl.append(max(-0.95, min(0.95, fl[i] * env_n * 0.9 + hit)))
        sr.append(max(-0.95, min(0.95, fr[i] * env_n * 0.9 + hit)))
    write_stereo_wav(os.path.join(out_dir, "sfx_intro_riser_impact.wav"), sl, sr)

    # 3. sfx_sub_boom.wav (0.65s deep sub drop)
    n3 = int(SR * 0.65)
    sl, sr, phase = [], [], 0.0
    for i in range(n3):
        t = i / SR
        phase += 2.0 * math.pi * (38.0 + 72.0 * math.exp(-t * 14.0)) / SR
        sig = (0.80 * math.sin(phase) + 0.18 * math.sin(2.0 * phase)) * min(1.0, t / 0.012) * math.exp(-t * 5.5)
        sl.append(sig); sr.append(sig)
    write_stereo_wav(os.path.join(out_dir, "sfx_sub_boom.wav"), sl, sr)

    # 4. sfx_ui_pop.wav (0.16s organic bubble pop)
    n4 = int(SR * 0.16)
    sl, sr, phase = [], [], 0.0
    for i in range(n4):
        t = i / SR
        phase += 2.0 * math.pi * (360.0 + 340.0 * min(1.0, t / 0.020)) / SR
        sig = (0.75 * math.sin(phase) + 0.15 * math.sin(2.0 * phase)) * min(1.0, t / 0.004) * math.exp(-t * 28.0)
        sl.append(sig); sr.append(sig)
    write_stereo_wav(os.path.join(out_dir, "sfx_ui_pop.wav"), sl, sr)

    # 5. sfx_micro_blip.wav (0.11s light micro-icon blip)
    n5 = int(SR * 0.11)
    sl, sr, phase = [], [], 0.0
    for i in range(n5):
        t = i / SR
        phase += 2.0 * math.pi * (520.0 + 360.0 * min(1.0, t / 0.016)) / SR
        sig = 0.70 * math.sin(phase) * min(1.0, t / 0.003) * math.exp(-t * 38.0)
        sl.append(sig); sr.append(sig)
    write_stereo_wav(os.path.join(out_dir, "sfx_micro_blip.wav"), sl, sr)

    # 6. sfx_whip_swoosh.wav (0.20s tight whip swoosh)
    n6 = int(SR * 0.20)
    nl, nr = pink_noise(n6, 505), pink_noise(n6, 606)
    fn6 = lambda t: 550.0 + 1900.0 * math.sin(math.pi * min(1.0, t / 0.20))
    fl, fr = svf_bandpass(nl, fn6, q=1.5), svf_bandpass(nr, fn6, q=1.5)
    sl, sr = [], []
    for i in range(n6):
        t = i / SR
        env = math.sin(math.pi * (t / 0.20)) ** 1.3
        sl.append(max(-0.95, min(0.95, fl[i] * env * 1.65)))
        sr.append(max(-0.95, min(0.95, fr[i] * env * 1.65)))
    write_stereo_wav(os.path.join(out_dir, "sfx_whip_swoosh.wav"), sl, sr)

    # 7. sfx_shutter_click.wav (0.12s mechanical camera shutter snap)
    n7 = int(SR * 0.12)
    nl, nr = pink_noise(n7, 707), pink_noise(n7, 808)
    fl = svf_bandpass(nl, lambda t: 2600.0, q=2.2)
    fr = svf_bandpass(nr, lambda t: 2600.0, q=2.2)
    sl, sr = [], []
    for i in range(n7):
        t = i / SR
        # Double transient (mirror up + shutter close at 32ms)
        e1 = math.exp(-t * 140.0)
        e2 = math.exp(-max(0.0, t - 0.032) * 120.0) if t >= 0.032 else 0.0
        click = (e1 + 0.75 * e2)
        sl.append(max(-0.95, min(0.95, fl[i] * click * 2.2)))
        sr.append(max(-0.95, min(0.95, fr[i] * click * 2.2)))
    write_stereo_wav(os.path.join(out_dir, "sfx_shutter_click.wav"), sl, sr)


if __name__ == "__main__":
    target = sys.argv[1] if len(sys.argv) > 1 else "."
    generate_all(target)
    print("Generated 7 studio SFX WAVs in:", target)
