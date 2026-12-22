"""Reusable clean-audio storybook music + cartoon foley SFX + VO mastering toolkit for /video-explainer.

Design principles:
  - Always tailor music mood/tempo/key and SFX cues to each video's specific topic, tone, and on-screen action
    (never copy one static audio template across unrelated topics).
  - Avoid harsh white-noise wind/static hiss over narration: build from clean tonal/harmonic cartoon foley
    primitives below (or add custom topic-specific synths / sfx.py cues that match the video's props).
  - Music beds stay warm (low-passed around 1.45-1.75 kHz) and smoothly speech-ducked under VO.
  - Master normalized cleanly to -14.0 LUFS with -1.8 dBFS soft peak ceiling.
"""
import os, re, subprocess, tempfile, wave
import numpy as np
from sfx import SR, _fade_edges, _one_pole_lp, _stereo_pan, _stereo_wash


def mix_at(buf, sig, t_sec, gain=1.0):
    i0 = int(round(t_sec * SR))
    if i0 >= len(buf):
        return
    if i0 < 0:
        sig = sig[-i0:]
        i0 = 0
    e = min(len(buf), i0 + len(sig))
    if e > i0:
        buf[i0:e] += sig[: e - i0] * gain


def measure_lufs(pcm_stereo):
    p = subprocess.run(
        ["ffmpeg", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af", "ebur128=peak=true", "-f", "null", "-"],
        input=pcm_stereo.astype(np.float32).tobytes(),
        capture_output=True,
    )
    err = p.stderr.decode("utf-8", "replace")
    m_i = re.findall(r"I:\s+(-?[\d.]+)\s+LUFS", err)
    m_p = re.findall(r"Peak:\s+(-?[\d.]+)\s+dBFS", err)
    return (float(m_i[-1]) if m_i else -70.0), (float(m_p[-1]) if m_p else -70.0)


def load_clean_vo(raw_path):
    """Resample VO to 48 kHz mono with gentle high-pass, warm presence EQ, and soft leveling."""
    af = (
        "highpass=f=85,"
        "equalizer=f=240:width_type=o:width=1.2:g=1.2,"
        "equalizer=f=3400:width_type=o:width=1.4:g=2.0,"
        "acompressor=threshold=-24dB:ratio=2.4:attack=12:release=140:makeup=2.5"
    )
    with tempfile.TemporaryDirectory() as tmp:
        out_wav = os.path.join(tmp, "vo48k.wav")
        subprocess.run(
            ["ffmpeg", "-v", "error", "-y", "-i", raw_path, "-ac", "1", "-ar", str(SR), "-af", af, "-c:a", "pcm_s16le", out_wav],
            check=True,
        )
        with wave.open(out_wav, "rb") as wf:
            return np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).astype(np.float64) / 32768.0


def detect_speech_segments(pcm_mono, db_thresh=-42.0, merge_gap=0.28, hop_s=0.02):
    """Detect active speech spans (start_s, end_s) from mono 48 kHz PCM."""
    hop = int(SR * hop_s)
    nb = len(pcm_mono) // hop
    if nb == 0:
        return []
    rms = np.sqrt(np.mean(pcm_mono[: nb * hop].reshape(nb, hop) ** 2, axis=1) + 1e-12)
    active = (20.0 * np.log10(rms)) > db_thresh
    segs, in_s, s0 = [], False, 0.0
    for i, a in enumerate(active):
        if a and not in_s:
            s0, in_s = i * hop_s, True
        elif not a and in_s:
            segs.append((s0, i * hop_s))
            in_s = False
    if in_s:
        segs.append((s0, nb * hop_s))
    merged = []
    for a, b in segs:
        if merged and a - merged[-1][1] < merge_gap:
            merged[-1] = (merged[-1][0], b)
        else:
            merged.append((a, b))
    return merged


def trim_and_pad_vo(pcm_raw, cuts=(), whisper_ranges=(), lead_pad=0.25, tail_pad=1.15, end_trim=None):
    """Boost soft whispers, smoothly crossfade-trim oversized silence cuts, and snap to exact 30 fps."""
    pcm = pcm_raw.copy()
    for w0_s, w1_s, gain in whisper_ranges:
        w0, w1 = max(0, int(w0_s * SR)), min(len(pcm), int(w1_s * SR))
        if w1 > w0 + 10:
            ramp = min((w1 - w0) // 3, int(0.08 * SR))
            env = np.full(w1 - w0, float(gain), dtype=np.float64)
            if ramp > 0:
                env[:ramp] = np.linspace(1.0, gain, ramp)
                env[-ramp:] = np.linspace(gain, 1.0, ramp)
            pcm[w0:w1] *= env

    raw_dur = len(pcm) / SR
    limit = min(raw_dur, end_trim) if end_trim else raw_dur
    kept, cur = [], 0.0
    for a, b in sorted(cuts):
        if a > cur:
            kept.append((cur, min(a, limit)))
        cur = max(cur, b)
    if cur < limit:
        kept.append((cur, limit))

    xf = int(0.025 * SR)
    out = np.zeros(int(round(lead_pad * SR)), dtype=np.float64)
    for idx, (a, b) in enumerate(kept):
        seg = pcm[int(round(a * SR)): int(round(b * SR))].copy()
        if idx == 0 and len(seg) > 0:
            fi = min(len(seg), int(0.015 * SR))
            seg[:fi] *= np.linspace(0.0, 1.0, fi)
        if idx > 0 and len(out) > xf and len(seg) > xf:
            out[-xf:] = out[-xf:] * np.linspace(1.0, 0.0, xf) + seg[:xf] * np.linspace(0.0, 1.0, xf)
            out = np.concatenate([out, seg[xf:]])
        else:
            out = np.concatenate([out, seg])

    fo_end = min(len(out), int(0.08 * SR))
    if fo_end > 0:
        out[-fo_end:] *= np.linspace(1.0, 0.0, fo_end)
    out = np.concatenate([out, np.zeros(int(round(tail_pad * SR)), dtype=np.float64)])

    total_frames = int(round((len(out) / SR) * 30.0))
    total_samples = int(round((total_frames / 30.0) * SR))
    if len(out) < total_samples:
        out = np.concatenate([out, np.zeros(total_samples - len(out), dtype=np.float64)])
    else:
        out = out[:total_samples]
    return out, total_frames / 30.0


def speech_duck_curve(vo_mono, dip_db=4.8, hop=0.04):
    """Smooth sidechain ducking envelope: quick attack on speech, gentle release in pauses."""
    n = len(vo_mono)
    h = int(hop * SR)
    nf = max(1, n // h)
    blk = vo_mono[: nf * h].reshape(nf, h)
    db = 10.0 * np.log10(np.mean(blk ** 2, axis=1) + 1e-12)
    talk = (db > -38.0).astype(np.float64)
    g = np.empty(nf)
    lvl = 0.0
    for i, tk in enumerate(talk):
        lvl += (tk - lvl) * (0.55 if tk > lvl else 0.11)
        g[i] = lvl
    gain = 10.0 ** (-dip_db * g / 20.0)
    return np.interp(np.arange(n), np.arange(nf) * h + h * 0.5, gain)


# ---------- Acoustic Storybook Music Bed ----------

def synth_nylon_pluck(freq, dur=0.55, amp=0.08, pan=0.0):
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    x = (
        0.72 * np.sin(2 * np.pi * freq * t) * np.exp(-t * 5.2)
        + 0.21 * np.sin(2 * np.pi * freq * 2.0 * t + 0.3) * np.exp(-t * 9.5)
        + 0.07 * np.sin(2 * np.pi * freq * 3.0 * t + 0.6) * np.exp(-t * 16.0)
    )
    return _stereo_pan(_fade_edges(x, 0.004, 0.04, SR) * amp, pan)


def synth_pizz_bass(freq, dur=0.45, amp=0.11):
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    x = 0.84 * np.sin(2 * np.pi * freq * t) * np.exp(-t * 6.5) + 0.16 * np.sin(2 * np.pi * freq * 2.0 * t) * np.exp(-t * 14.0)
    return _stereo_pan(_fade_edges(x, 0.005, 0.03, SR) * amp, 0.0)


def synth_marimba_hit(freq, dur=0.38, amp=0.09, pan=0.0):
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    x = (
        0.78 * np.sin(2 * np.pi * freq * t) * np.exp(-t * 8.5)
        + 0.16 * np.sin(2 * np.pi * freq * 3.98 * t) * np.exp(-t * 26.0)
        + 0.06 * np.sin(2 * np.pi * freq * 2.0 * t) * np.exp(-t * 16.0)
    )
    return _stereo_pan(_fade_edges(x, 0.002, 0.03, SR) * amp, pan)


def synth_kalimba_pluck(freq, dur=0.62, amp=0.075, pan=0.0):
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    x = (
        0.74 * np.sin(2 * np.pi * freq * t) * np.exp(-t * 4.2)
        + 0.19 * np.sin(2 * np.pi * freq * 2.0 * t + 0.4) * np.exp(-t * 9.0)
        + 0.07 * np.sin(2 * np.pi * freq * 2.94 * t) * np.exp(-t * 18.0)
    )
    return _stereo_pan(_fade_edges(x, 0.003, 0.04, SR) * amp, pan)


MUSIC_MOODS = {
    "warm_acoustic": {
        "bpm": 104.0,
        "lp_hz": 1450.0,
        "pattern": (0, 1, 2, 3, 2, 1, 3, 2),
        "voice": "nylon",
        "prog": [
            (87.31,  (174.61, 220.00, 261.63, 349.23)),  # F
            (82.41,  (164.81, 196.00, 261.63, 329.63)),  # C/E
            (73.42,  (146.83, 220.00, 261.63, 293.66)),  # Dm7
            (116.54, (174.61, 233.08, 293.66, 349.23)),  # Bb
            (87.31,  (174.61, 220.00, 261.63, 349.23)),  # F
            (98.00,  (196.00, 233.08, 293.66, 349.23)),  # Gm7
            (65.41,  (130.81, 196.00, 261.63, 329.63)),  # C
            (65.41,  (130.81, 196.00, 233.08, 329.63)),  # C7
        ],
    },
    "playful_marimba": {
        "bpm": 112.0,
        "lp_hz": 1750.0,
        "pattern": (0, 2, 1, 3, 2, 3, 1, 2),
        "voice": "marimba",
        "prog": [
            (130.81, (261.63, 329.63, 392.00, 523.25)),  # C
            (110.00, (220.00, 261.63, 329.63, 440.00)),  # Am
            (87.31,  (261.63, 349.23, 440.00, 523.25)),  # F
            (98.00,  (246.94, 293.66, 392.00, 493.88)),  # G
            (130.81, (261.63, 329.63, 392.00, 523.25)),  # C
            (146.83, (261.63, 293.66, 349.23, 440.00)),  # Dm7
            (98.00,  (246.94, 293.66, 392.00, 493.88)),  # G
            (98.00,  (246.94, 349.23, 392.00, 493.88)),  # G7
        ],
    },
    "curious_plucks": {
        "bpm": 100.0,
        "lp_hz": 1650.0,
        "pattern": (0, 1, 3, 2, 1, 2, 3, 0),
        "voice": "kalimba",
        "prog": [
            (98.00,  (196.00, 246.94, 293.66, 392.00)),  # G
            (82.41,  (196.00, 246.94, 329.63, 392.00)),  # Em7
            (130.81, (261.63, 329.63, 392.00, 493.88)),  # Cmaj7
            (146.83, (220.00, 293.66, 369.99, 440.00)),  # D
            (98.00,  (196.00, 246.94, 293.66, 392.00)),  # G
            (110.00, (220.00, 261.63, 329.63, 392.00)),  # Am7
            (130.81, (261.63, 329.63, 392.00, 523.25)),  # C
            (146.83, (220.00, 293.66, 369.99, 440.00)),  # D
        ],
    },
    "dreamy_lullaby": {
        "bpm": 88.0,
        "lp_hz": 1400.0,
        "pattern": (0, 1, 2, 3, 2, 1, 0, 2),
        "voice": "kalimba",
        "prog": [
            (116.54, (233.08, 293.66, 349.23, 466.16)),  # Bb
            (98.00,  (196.00, 233.08, 293.66, 392.00)),  # Gm
            (77.78,  (196.00, 233.08, 311.13, 392.00)),  # Eb
            (87.31,  (174.61, 220.00, 261.63, 349.23)),  # F
            (116.54, (233.08, 293.66, 349.23, 466.16)),  # Bb
            (130.81, (196.00, 233.08, 311.13, 392.00)),  # Cm7
            (87.31,  (174.61, 220.00, 261.63, 349.23)),  # F
            (87.31,  (174.61, 233.08, 261.63, 349.23)),  # Fsus4
        ],
    },
}


def synth_music_for_vo(dur, bpm=None, mood="warm_acoustic", key_shift=0):
    """Synthesize a speech-friendly background bed tailored to the video's mood, tempo, and key."""
    cfg = MUSIC_MOODS.get(mood, MUSIC_MOODS["warm_acoustic"])
    bpm = float(bpm if bpm is not None else cfg["bpm"])
    ratio = 2.0 ** (float(key_shift) / 12.0)
    n = int(round(dur * SR))
    out = np.zeros((n, 2), dtype=np.float64)
    beat = 60.0 / bpm
    prog = cfg["prog"]
    pattern = cfg["pattern"]
    voice = cfg["voice"]
    bar_dur = beat * 4.0
    lead = np.zeros((n, 2), dtype=np.float64)

    def _pluck(f, dur_s, amp, pan):
        if voice == "marimba":
            return synth_marimba_hit(f, dur=dur_s, amp=amp, pan=pan)
        if voice == "kalimba":
            return synth_kalimba_pluck(f, dur=dur_s, amp=amp, pan=pan)
        return synth_nylon_pluck(f, dur=dur_s, amp=amp, pan=pan)

    for b in range(int(np.ceil((dur - 0.8) / bar_dur))):
        t_bar = 0.08 + b * bar_dur
        if t_bar >= dur - 0.9:
            break
        bass_f_raw, chord_raw = prog[b % len(prog)]
        bass_f = bass_f_raw * ratio
        chord = tuple(f * ratio for f in chord_raw)

        pad_d = min(bar_dur + 0.5, dur - t_bar)
        pm = int(pad_d * SR)
        tt = np.arange(pm, dtype=np.float64) / SR
        pad = sum(0.28 * np.sin(2 * np.pi * f * tt + i * 0.5) for i, f in enumerate(chord))
        pad *= np.sin(np.pi * np.clip(tt / pad_d, 0, 1)) ** 0.65
        mix_at(out, _stereo_pan(pad * 0.048, 0.0), t_bar)

        mix_at(lead, synth_pizz_bass(bass_f, dur=0.48, amp=0.095), t_bar)
        if t_bar + beat * 2.0 < dur - 1.0:
            mix_at(lead, synth_pizz_bass(bass_f * 1.5 if b % 2 == 0 else bass_f, dur=0.42, amp=0.075), t_bar + beat * 2.0)

        for st, ci in enumerate(pattern):
            ts = t_bar + st * (beat * 0.5)
            if ts >= dur - 1.0:
                break
            mix_at(lead, _pluck(chord[ci], 0.52, 0.068 if st % 2 == 0 else 0.048, -0.32 + 0.09 * st), ts)

    end_t = max(0.0, dur - 1.35)
    root_chord = tuple(f * ratio for f in prog[0][1])
    end_notes = root_chord + (root_chord[0] * 2.0,)
    for idx_n, f_end in enumerate(end_notes):
        mix_at(lead, _pluck(f_end, 1.25, 0.075, -0.35 + idx_n * 0.17), end_t + idx_n * 0.045)

    out += _stereo_wash(lead, SR) * 0.86
    out = _one_pole_lp(out, cfg["lp_hz"], SR)
    fi = min(n, int(0.35 * SR))
    if fi > 0:
        out[:fi] *= np.linspace(0.25, 1.0, fi)[:, None]
    tail = min(n, int(1.05 * SR))
    if tail > 0:
        out[-tail:] *= np.linspace(1.0, 0.0, tail)[:, None]
    return out


# ---------- Zero-Noise Cartoon Foley SFX ----------

def sfx_droplet(f0=460.0, ratio=1.75, dur=0.11, amp=0.14, pan=0.0):
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    freq = f0 * (1.0 + (ratio - 1.0) * (1.0 - np.exp(-t * 22.0)))
    ph = 2 * np.pi * np.cumsum(freq) / SR
    x = (0.88 * np.sin(ph) + 0.12 * np.sin(2.0 * ph)) * (np.sin(np.pi * (t / dur)) ** 0.85) * np.exp(-t * 14.0)
    x /= np.max(np.abs(x)) + 1e-9
    return _stereo_pan(_fade_edges(x * amp, 0.002, 0.015, SR), pan)


def sfx_liquid_flow(dur=5.0, intensity=1.0, seed=12):
    """Bubbly, zero-noise cartoon liquid/boiling stream."""
    n = int(dur * SR)
    out = np.zeros((n, 2), dtype=np.float64)
    rng = np.random.default_rng(seed)
    pitches = (349.2, 392.0, 440.0, 523.2, 587.3, 659.3, 698.5)
    cur, k = 0.06, 0
    while cur < dur - 0.16:
        f0 = float(pitches[rng.integers(0, len(pitches))]) * rng.uniform(0.95, 1.05)
        pan = float(np.clip(np.sin(2 * np.pi * 0.42 * cur + 0.5) * 0.55 + rng.uniform(-0.14, 0.14), -0.78, 0.78))
        mix_at(out, sfx_droplet(f0, float(rng.uniform(1.45, 1.90)), float(rng.uniform(0.075, 0.12)), float(rng.uniform(0.065, 0.115)) * intensity, pan), cur)
        cur += float(rng.uniform(0.11, 0.22)) if (k % 3 != 2) else float(rng.uniform(0.22, 0.34))
        k += 1
    return _fade_edges(_stereo_wash(out, SR) * 0.85, 0.15, 0.22, SR)


def sfx_wood_pop(f0=310.0, f1=540.0, dur=0.11, amp=0.14, pan=0.0):
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    freq = f0 + (f1 - f0) * (1.0 - np.exp(-t * 32.0))
    ph = 2 * np.pi * np.cumsum(freq) / SR
    x = (0.82 * np.sin(ph) + 0.18 * np.sin(2.0 * ph)) * np.exp(-t * 24.0)
    x /= np.max(np.abs(x)) + 1e-9
    return _stereo_pan(_fade_edges(x * amp, 0.002, 0.015, SR), pan)


def sfx_mechanical_click(amp=0.20, pan=0.0):
    """Crisp mechanical lever 'CETEK!' switch snap (dual woody/metallic transient, zero noise)."""
    dur = 0.14
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    click1 = (0.6 * np.sin(2 * np.pi * 1650 * t) + 0.4 * np.sin(2 * np.pi * 3100 * t)) * np.exp(-t * 140.0)
    thump = np.sin(2 * np.pi * (140 + 260 * np.exp(-t * 50)) * t) * np.exp(-t * 36.0)
    x = 0.72 * click1 + 0.55 * thump
    x /= np.max(np.abs(x)) + 1e-9
    return _stereo_pan(_fade_edges(x * amp, 0.001, 0.015, SR), pan)


def sfx_spring_boing(f0=220.0, f1=580.0, dur=0.38, amp=0.17, pan=0.0):
    """Playful cartoon spring launch 'sproing!' (rising tone with gentle spring vibrato)."""
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    u = t / dur
    freq = f0 + (f1 - f0) * (1.0 - np.exp(-u * 5.0)) + 42.0 * np.sin(2 * np.pi * 22.0 * t) * np.exp(-t * 6.0)
    ph = 2 * np.pi * np.cumsum(freq) / SR
    x = (0.80 * np.sin(ph) + 0.20 * np.sin(2.0 * ph)) * np.exp(-t * 6.5)
    x /= np.max(np.abs(x)) + 1e-9
    return _stereo_pan(_fade_edges(x * amp, 0.003, 0.03, SR), pan)


def sfx_question_chirp(amp=0.13, pan=-0.32):
    dur = 0.22
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    freq = 392.0 + 392.0 * (1.0 - np.exp(-t * 14.0))
    ph = 2 * np.pi * np.cumsum(freq) / SR
    x = (0.80 * np.sin(ph) + 0.20 * np.sin(2.0 * ph)) * np.exp(-t * 9.0)
    x /= np.max(np.abs(x)) + 1e-9
    return _stereo_pan(_fade_edges(x * amp, 0.004, 0.025, SR), pan)


def sfx_harp_glide(notes, step_s=0.045, amp=0.095, pan_start=-0.42, pan_end=0.42):
    dur = len(notes) * step_s + 0.48
    n = int(dur * SR)
    out = np.zeros((n, 2), dtype=np.float64)
    for i, f in enumerate(notes):
        m = int(0.42 * SR)
        tt = np.arange(m, dtype=np.float64) / SR
        w = 0.78 * np.sin(2 * np.pi * f * tt) * np.exp(-tt * 7.0) + 0.22 * np.sin(2 * np.pi * (f * 2.0) * tt) * np.exp(-tt * 14.0)
        pan = pan_start + (pan_end - pan_start) * (i / max(1, len(notes) - 1))
        mix_at(out, _stereo_pan(_fade_edges(w * amp, 0.003, 0.035, SR), pan), i * step_s)
    return _stereo_wash(out, SR) * 0.80


def sfx_piston_bounce(amp=0.15, pan=0.0):
    dur = 0.30
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    f_lo = 68.0 + 88.0 * np.exp(-t * 16.0)
    thump = np.sin(2 * np.pi * np.cumsum(f_lo) / SR) * np.exp(-t * 11.0)
    out = _stereo_pan(_fade_edges(thump * amp, 0.004, 0.03, SR), pan)
    mix_at(out, sfx_wood_pop(250.0, 410.0, dur=0.09, amp=amp * 0.45, pan=0.18), 0.10)
    return out


def sfx_wood_tick(pitch_hz=1280.0, amp=0.105, pan=0.38):
    dur = 0.05
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    x = (0.68 * np.sin(2 * np.pi * pitch_hz * t) + 0.32 * np.sin(2 * np.pi * pitch_hz * 2.18 * t)) * np.exp(-t * 98.0)
    x /= np.max(np.abs(x)) + 1e-9
    return _stereo_pan(_fade_edges(x * amp, 0.001, 0.007, SR), pan)


def sfx_slide_tone(f0, f1, dur=0.55, amp=0.11, pan=0.0):
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    freq = f0 * ((f1 / f0) ** ((t / dur) ** 1.35))
    ph = 2 * np.pi * np.cumsum(freq) / SR
    x = (0.86 * np.sin(ph) + 0.14 * np.sin(2.0 * ph)) * (np.sin(np.pi * (t / dur)) ** 0.85)
    x /= np.max(np.abs(x)) + 1e-9
    return _stereo_pan(_fade_edges(x * amp, 0.015, 0.035, SR), pan)


def sfx_sparkle(dur=1.8, amp=0.115):
    n = int(dur * SR)
    out = np.zeros((n, 2), dtype=np.float64)
    freqs = (1396.91, 1567.98, 1760.00, 2093.00, 2349.32, 2637.02, 2793.83, 3135.96)
    for k in range(12):
        t0 = k * (dur - 0.5) / 11.0
        f = freqs[k % len(freqs)]
        m = int(0.42 * SR)
        tt = np.arange(m, dtype=np.float64) / SR
        bell = (
            0.70 * np.sin(2 * np.pi * f * tt) * np.exp(-tt * 7.8)
            + 0.22 * np.sin(2 * np.pi * (f * 2.0) * tt) * np.exp(-tt * 14.0)
            + 0.08 * np.sin(2 * np.pi * (f * 2.76) * tt) * np.exp(-tt * 20.0)
        )
        mix_at(out, _stereo_pan(_fade_edges(bell * amp * (0.75 + 0.25 * (k % 2)), 0.002, 0.035, SR), -0.45 + 0.90 * (k / 11.0)), t0)
    return _stereo_wash(out, SR) * 0.84


def sfx_bell(freq_hz=1396.91, amp=0.145, pan=0.0):
    dur = 0.45
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    x = (
        0.60 * np.sin(2 * np.pi * freq_hz * t) * np.exp(-t * 7.2)
        + 0.26 * np.sin(2 * np.pi * freq_hz * 1.50 * t) * np.exp(-t * 11.0)
        + 0.14 * np.sin(2 * np.pi * freq_hz * 2.756 * t) * np.exp(-t * 18.0)
    )
    x /= np.max(np.abs(x)) + 1e-9
    return _stereo_wash(_fade_edges(_stereo_pan(x * amp, pan), 0.002, 0.035, SR), SR)


def sfx_clink(amp=0.14, pan=-0.30):
    dur = 0.30
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    x = (
        0.48 * np.sin(2 * np.pi * 2349.3 * t) * np.exp(-t * 21.0)
        + 0.34 * np.sin(2 * np.pi * 3520.0 * t) * np.exp(-t * 27.0)
        + 0.18 * np.sin(2 * np.pi * 4978.0 * t) * np.exp(-t * 35.0)
    )
    x /= np.max(np.abs(x)) + 1e-9
    return _stereo_wash(_fade_edges(_stereo_pan(x * amp, pan), 0.001, 0.025, SR), SR)


def master_vo_mix(vo_mono, music_stereo, sfx_stereo, out_wav, music_lufs=-21.2, music_duck_db=4.8, sfx_boost_db=4.0, sfx_duck_db=1.5):
    """Balance VO (-14.8 LUFS lead), speech-ducked music, and boosted SFX into a broadcast -14.0 LUFS master WAV."""
    vo_st = np.column_stack([vo_mono, vo_mono])
    vl, _ = measure_lufs(vo_st)
    if vl > -60:
        vo_st *= 10.0 ** ((-14.8 - vl) / 20.0)

    ml, _ = measure_lufs(music_stereo)
    music = music_stereo.copy()
    if ml > -60:
        music *= 10.0 ** ((music_lufs - ml) / 20.0)
    music *= speech_duck_curve(vo_mono, dip_db=music_duck_db)[:, None]

    sfx = sfx_stereo.copy() * (10.0 ** (sfx_boost_db / 20.0))
    sfx *= speech_duck_curve(vo_mono, dip_db=sfx_duck_db)[:, None]

    master = vo_st + music + sfx
    cur_l, _ = measure_lufs(master)
    if cur_l > -60:
        master *= 10.0 ** ((-14.0 - cur_l) / 20.0)
    ceiling = 10.0 ** (-1.8 / 20.0)
    if np.max(np.abs(master)) > ceiling:
        master = np.tanh(master / ceiling) * ceiling

    final_l, final_pk = measure_lufs(master)
    int16 = np.clip(master * 32767.0, -32767, 32767).astype(np.int16)
    os.makedirs(os.path.dirname(os.path.abspath(out_wav)), exist_ok=True)
    with wave.open(out_wav, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(int16.tobytes())
    return final_l, final_pk
