"""Generate bespoke Gothic Cathedral WAV sound effects & seamless ambient drone (numpy + stdlib wave).

Usage:
    D:/python/python.exe tools/generate_audio.py
"""
import math
import os
import wave
import numpy as np

OUT_DIR = r"D:/GameDev/cathedral-demo/godot/assets/audio"
SR = 22050
os.makedirs(OUT_DIR, exist_ok=True)


def write_wav(name, samples):
    samples = np.clip(samples, -1.0, 1.0)
    pcm = (samples * 32767.0).astype(np.int16)
    path = os.path.join(OUT_DIR, name)
    with wave.open(path, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())
    print(f"[audio] wrote {name} ({len(samples) / SR:.2f}s)")


def lowpass(x, alpha=0.15):
    y = np.empty_like(x)
    acc = 0.0
    for i in range(len(x)):
        acc += alpha * (x[i] - acc)
        y[i] = acc
    return y


def main():
    rng = np.random.default_rng(42)

    # 1. Seamless 8s Gothic Sanctuary Drone (D Phrygian low organ fifth + cavernous air draft)
    dur = 8.0
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    # Frequencies chosen as integer multiples of 1/8 Hz for 100% seamless loop wrap!
    drone = (
        0.22 * np.sin(2 * math.pi * 73.5 * t)     # D2
        + 0.14 * np.sin(2 * math.pi * 110.25 * t) # A2
        + 0.08 * np.sin(2 * math.pi * 147.0 * t)  # D3
        + 0.04 * np.sin(2 * math.pi * 155.5 * t) * (0.5 + 0.5 * np.sin(2 * math.pi * 0.25 * t)) # Eb3 haunting Phrygian tension!
        + 0.03 * np.sin(2 * math.pi * 220.5 * t) * (0.5 + 0.5 * np.cos(2 * math.pi * 0.125 * t))
    )
    wind = lowpass(rng.uniform(-1, 1, len(t)), 0.025) * 0.14
    write_wav("ambience_sanctuary.wav", (drone + wind) * 0.42)

    # 2. Heavy boot footstep on stone
    n = int(SR * 0.12)
    t = np.linspace(0, 0.12, n)
    env = np.exp(-t * 38.0)
    step = (lowpass(rng.uniform(-1, 1, n), 0.28) * 0.65 + np.sin(2 * math.pi * (140 - 70 * t / 0.12) * t) * 0.35) * env
    write_wav("footstep_stone.wav", step * 0.55)

    # 3. Greatsword light swing whoosh
    n = int(SR * 0.26)
    t = np.linspace(0, 0.26, n)
    env = np.sin(math.pi * (t / 0.26)) ** 1.6
    noise = lowpass(rng.uniform(-1, 1, n), 0.16)
    ring = np.sin(2 * math.pi * (320 - 140 * t / 0.26) * t) * 0.14
    write_wav("sword_swing_light.wav", (noise * 0.9 + ring) * env * 0.65)

    # 4. Greatsword heavy cleave whoosh
    n = int(SR * 0.42)
    t = np.linspace(0, 0.42, n)
    env = np.sin(math.pi * (t / 0.42)) ** 1.35
    noise = lowpass(rng.uniform(-1, 1, n), 0.10)
    sub = np.sin(2 * math.pi * (165 - 85 * t / 0.42) * t) * 0.28
    write_wav("sword_swing_heavy.wav", (noise * 0.85 + sub) * env * 0.78)

    # 5. Visceral melee hit impact
    n = int(SR * 0.22)
    t = np.linspace(0, 0.22, n)
    thump = np.sin(2 * math.pi * (135 * np.exp(-t * 14.0)) * t) * np.exp(-t * 18.0) * 0.72
    crunch = lowpass(rng.uniform(-1, 1, n), 0.42) * np.exp(-t * 28.0) * 0.58
    write_wav("hit_impact.wav", (thump + crunch) * 0.85)

    # 6. Iconic Perfect Parry -> Combat Forging Anvil Bell Clang!
    n = int(SR * 1.15)
    t = np.linspace(0, 1.15, n)
    # Inharmonic bronze anvil + cathedral bell partials
    bell = (
        0.42 * np.sin(2 * math.pi * 587.3 * t) * np.exp(-t * 2.6)
        + 0.30 * np.sin(2 * math.pi * 1174.6 * t) * np.exp(-t * 3.8)
        + 0.24 * np.sin(2 * math.pi * 1582.0 * t) * np.exp(-t * 5.2)
        + 0.18 * np.sin(2 * math.pi * 2410.0 * t) * np.exp(-t * 7.5)
        + 0.14 * np.sin(2 * math.pi * 293.6 * t) * np.exp(-t * 1.9)
    )
    spark = rng.uniform(-1, 1, n) * np.exp(-t * 34.0) * 0.48
    sizzle = lowpass(rng.uniform(-1, 1, n), 0.55) * np.exp(-t * 4.5) * 0.12
    write_wav("parry_forge_clang.wav", (bell + spark + sizzle) * 0.82)

    # 7. Blood Rite metallic blade draw
    n = int(SR * 0.48)
    t = np.linspace(0, 0.48, n)
    env = np.sin(math.pi * t / 0.48) ** 0.8
    scrape = (np.sin(2 * math.pi * (920 + 380 * t) * t) * 0.2 + rng.uniform(-1, 1, n) * 0.35)
    pulse = np.sin(2 * math.pi * 95.0 * t) * np.exp(-((t - 0.24) ** 2) / 0.015) * 0.45
    write_wav("blood_rite_draw.wav", (lowpass(scrape, 0.35) * env * 0.45 + pulse) * 0.72)

    # 8. Stained glass crack ping
    n = int(SR * 0.35)
    t = np.linspace(0, 0.35, n)
    crack = (
        0.38 * np.sin(2 * math.pi * 2240 * t) * np.exp(-t * 14.0)
        + 0.28 * np.sin(2 * math.pi * 3410 * t) * np.exp(-t * 18.0)
        + 0.22 * rng.uniform(-1, 1, n) * np.exp(-t * 42.0)
    )
    write_wav("glass_crack.wav", crack * 0.65)

    # 9. Dramatic cathedral stained glass shatter
    n = int(SR * 1.4)
    t = np.linspace(0, 1.4, n)
    shatter = np.zeros(n)
    for k in range(28):
        start = int(rng.uniform(0.0, 0.65) * SR)
        seg_n = min(n - start, int(SR * rng.uniform(0.12, 0.45)))
        ts = np.linspace(0, seg_n / SR, seg_n)
        freq = rng.uniform(1600, 4800)
        shatter[start:start + seg_n] += np.sin(2 * math.pi * freq * ts) * np.exp(-ts * 12.0) * 0.08
    burst = rng.uniform(-1, 1, n) * np.exp(-t * 8.5) * 0.42
    boom = np.sin(2 * math.pi * 82.0 * t) * np.exp(-t * 3.5) * 0.38
    write_wav("glass_shatter.wav", (shatter + burst + boom) * 0.80)

    # 10. Candle extinguish hiss
    n = int(SR * 0.24)
    t = np.linspace(0, 0.24, n)
    hiss = lowpass(rng.uniform(-1, 1, n), 0.45) * np.exp(-t * 15.0) * 0.48
    write_wav("candle_snuff.wav", hiss)

    # 11. Boss astral cast chime
    n = int(SR * 0.72)
    t = np.linspace(0, 0.72, n)
    env = np.maximum(0.0, np.sin(math.pi * t / 0.72)) ** 1.4
    chime = (
        0.30 * np.sin(2 * math.pi * 440.0 * t)
        + 0.25 * np.sin(2 * math.pi * 622.25 * t)  # Tritone/Eb cosmic tension!
        + 0.18 * np.sin(2 * math.pi * 880.0 * t)
        + 0.15 * np.sin(2 * math.pi * 1318.5 * t)
    ) * env
    write_wav("boss_cast.wav", chime * 0.58)

    # 12. Dodge roll muffled tumble
    n = int(SR * 0.25)
    t = np.linspace(0, 0.25, n)
    env = np.sin(math.pi * t / 0.25)
    roll = lowpass(rng.uniform(-1, 1, n), 0.14) * env * 0.55
    write_wav("dodge_roll.wav", roll)

    print("[audio] ALL GOTHIC SFX GENERATED")


if __name__ == "__main__":
    main()
