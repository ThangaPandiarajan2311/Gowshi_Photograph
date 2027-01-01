"""
Synthesizes crisp, realistic mechanical DSLR camera audio cues (44.1 kHz, 16-bit mono WAV):
  - shutter_click.wav   : Pro DSLR dual-curtain mechanical shutter + mirror slap + damped body thud
  - shutter_soft.wav    : Subtle secondary shutter release for stacked photo reveals
  - focus_move.wav      : Quiet micro-servo lens ring focus sweep
  - flash_pop.wav       : Fast xenon strobe discharge pop + ultra-subtle capacitor shimmer
  - transition_air.wav  : Delicate low cinematic swell into the main homepage
"""
import math
import os
import random
import struct
import wave

OUT_DIR = r"C:\Users\thang\Client-1\public\audio"
os.makedirs(OUT_DIR, exist_ok=True)
SR = 44100


def write_wav(path, samples):
    peak = max(abs(x) for x in samples) or 1.0
    norm = min(1.0, 0.92 / peak)
    data = bytearray()
    for s in samples:
        v = int(max(-1.0, min(1.0, s * norm)) * 32767)
        data.extend(struct.pack("<h", v))
    with wave.open(path, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(data)


def lp_filter(samples, cutoff_hz):
    rc = 1.0 / (2.0 * math.pi * cutoff_hz)
    dt = 1.0 / SR
    alpha = dt / (rc + dt)
    out = [0.0] * len(samples)
    y = 0.0
    for i, x in enumerate(samples):
        y = y + alpha * (x - y)
        out[i] = y
    return out


def hp_filter(samples, cutoff_hz):
    lp = lp_filter(samples, cutoff_hz)
    return [x - l for x, l in zip(samples, lp)]


def add_burst(buf, start_s, dur_s, rng, amp, hp_hz=1200, lp_hz=9000, decay=42.0):
    i0 = int(start_s * SR)
    n = int(dur_s * SR)
    raw = [rng.uniform(-1.0, 1.0) for _ in range(n)]
    sig = hp_filter(lp_filter(raw, lp_hz), hp_hz)
    for k in range(n):
        idx = i0 + k
        if idx >= len(buf):
            break
        t = k / SR
        env = math.exp(-decay * t) * min(1.0, k / 18.0)
        buf[idx] += sig[k] * env * amp


def add_tone(buf, start_s, dur_s, f0, f1, amp, decay=28.0):
    i0 = int(start_s * SR)
    n = int(dur_s * SR)
    phase = 0.0
    for k in range(n):
        idx = i0 + k
        if idx >= len(buf):
            break
        t = k / SR
        u = k / max(1, n - 1)
        freq = f0 + (f1 - f0) * u
        phase += 2.0 * math.pi * freq / SR
        env = math.exp(-decay * t) * min(1.0, k / 20.0)
        buf[idx] += math.sin(phase) * env * amp


def make_shutter_click(rng):
    buf = [0.0] * int(0.42 * SR)
    # 1. Button switch tactile micro-click
    add_burst(buf, 0.000, 0.015, rng, 0.35, 3200, 11000, 180.0)
    # 2. Mirror flip up (crisp mechanical thwack + body resonance)
    add_tone(buf, 0.014, 0.065, 290, 95, 0.65, 58.0)
    add_burst(buf, 0.014, 0.032, rng, 0.85, 900, 7500, 95.0)
    # 3. First focal-plane curtain snap
    add_burst(buf, 0.022, 0.022, rng, 1.0, 2200, 13000, 130.0)
    add_tone(buf, 0.022, 0.020, 1850, 920, 0.25, 160.0)
    # 4. Second curtain snap (~75ms later, authentic DSLR feel)
    add_burst(buf, 0.095, 0.026, rng, 0.92, 1900, 11500, 115.0)
    add_tone(buf, 0.095, 0.025, 1480, 620, 0.22, 135.0)
    # 5. Mirror return damped clack + magnesium chassis ring
    add_tone(buf, 0.118, 0.095, 220, 72, 0.52, 42.0)
    add_burst(buf, 0.118, 0.045, rng, 0.58, 600, 5200, 68.0)
    # 6. Subtle spring settle tick
    add_burst(buf, 0.175, 0.018, rng, 0.18, 2800, 9500, 145.0)
    return buf


def make_shutter_soft(rng):
    buf = [0.0] * int(0.24 * SR)
    add_burst(buf, 0.004, 0.018, rng, 0.65, 2000, 9800, 140.0)
    add_tone(buf, 0.005, 0.042, 240, 100, 0.35, 72.0)
    add_burst(buf, 0.058, 0.020, rng, 0.48, 1600, 8200, 125.0)
    return buf


def make_focus_move(rng):
    buf = [0.0] * int(0.65 * SR)
    n = len(buf)
    raw = [rng.uniform(-1.0, 1.0) for _ in range(n)]
    filtered = hp_filter(lp_filter(raw, 2800), 650)
    for k in range(n):
        t = k / SR
        u = k / max(1, n - 1)
        env = math.sin(math.pi * u) ** 1.4
        mod = 0.65 + 0.35 * math.sin(2.0 * math.pi * 46.0 * t)
        buf[k] = filtered[k] * env * mod * 0.28 + math.sin(2.0 * math.pi * (170 + 35 * math.sin(u * math.pi)) * t) * env * 0.045
    return buf


def make_flash_pop(rng):
    buf = [0.0] * int(0.55 * SR)
    # Fast bright strobe crack
    add_burst(buf, 0.000, 0.045, rng, 1.0, 2600, 14500, 92.0)
    add_tone(buf, 0.000, 0.030, 3200, 900, 0.22, 120.0)
    # Very gentle high capacitor recharge whisper (soft, never harsh!)
    i0 = int(0.08 * SR)
    n = int(0.45 * SR)
    phase = 0.0
    for k in range(n):
        idx = i0 + k
        if idx >= len(buf):
            break
        u = k / max(1, n - 1)
        freq = 2800 + 2600 * (u ** 0.7)
        phase += 2.0 * math.pi * freq / SR
        env = math.sin(math.pi * u) * (1.0 - 0.6 * u)
        buf[idx] += math.sin(phase) * env * 0.035
    return buf


def make_transition_air(rng):
    buf = [0.0] * int(1.1 * SR)
    n = len(buf)
    raw = [rng.uniform(-1.0, 1.0) for _ in range(n)]
    low = lp_filter(raw, 480)
    for k in range(n):
        u = k / max(1, n - 1)
        env = (math.sin(math.pi * u) ** 1.8) * (1.0 - 0.25 * u)
        tone = math.sin(2.0 * math.pi * (78.0 + 34.0 * u) * (k / SR)) * 0.16
        buf[k] = (low[k] * 0.42 + tone) * env
    return buf


def main():
    rng = random.Random(2027)
    files = {
        "shutter_click.wav": make_shutter_click(rng),
        "shutter_soft.wav": make_shutter_soft(rng),
        "focus_move.wav": make_focus_move(rng),
        "flash_pop.wav": make_flash_pop(rng),
        "transition_air.wav": make_transition_air(rng),
    }
    for name, samples in files.items():
        p = os.path.join(OUT_DIR, name)
        write_wav(p, samples)
        print(f"wrote {p} ({os.path.getsize(p)} bytes)")


if __name__ == "__main__":
    main()
