import os
"""Builds the full soundtrack (48 kHz stereo) from renders/timeline.json:
VO (Kokoro) + original synthesized music + natural, physically-modelled SFX. No samples, no beeps.
Output: audio/mix.wav (+ stems in audio/stems/)."""
import json, os, math, random
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, resample_poly

R = '/home/user/project'
SR = 48000
TL = json.load(open(R + '/renders/timeline.json'))
FPS = TL['fps']
T = TL['frames'] / FPS + 0.5
N = int(T * SR)
rng = np.random.default_rng(3)
rnd = random.Random(3)
os.makedirs(R + '/audio/stems', exist_ok=True)


def bp(x, lo, hi, o=2):
    return sosfilt(butter(o, [lo, hi], 'bandpass', fs=SR, output='sos'), x)


def lp(x, f, o=2):
    return sosfilt(butter(o, f, 'lowpass', fs=SR, output='sos'), x)


def hp(x, f, o=2):
    return sosfilt(butter(o, f, 'highpass', fs=SR, output='sos'), x)


def noise(sec):
    return rng.standard_normal(int(sec * SR + 1e-6)).astype(np.float64)


def env(n, a, d, shape=4.0):
    t = np.arange(n) / SR
    e = np.minimum(1.0, t / max(a, 1e-4)) * np.exp(-shape * np.maximum(0, t - a) / max(d, 1e-4))
    return e


def brown(sec):
    w = noise(sec)
    b = np.cumsum(w)
    b = hp(b, 20)
    return b / (np.abs(b).max() + 1e-9)


def load(path, sr_target=SR):
    a, sr = sf.read(path, dtype='float64')
    if a.ndim > 1:
        a = a.mean(1)
    if sr != sr_target:
        g = math.gcd(sr, sr_target)
        a = resample_poly(a, sr_target // g, sr // g)
    return a


class Track:
    def __init__(self):
        self.L = np.zeros(N)
        self.R = np.zeros(N)

    def add(self, t, x, gain=1.0, pan=0.0):
        i = int(t * SR + 1e-6)
        if i >= N or len(x) == 0:
            return
        if i < 0:
            x = x[-i:]; i = 0
        e = min(N, i + len(x))
        gl = gain * math.cos((pan + 1) * math.pi / 4) * math.sqrt(2)
        gr = gain * math.sin((pan + 1) * math.pi / 4) * math.sqrt(2)
        self.L[i:e] += x[:e - i] * gl
        self.R[i:e] += x[:e - i] * gr

    def st(self):
        return np.stack([self.L, self.R], 1)


# ------------------------------------------------------------------ SFX generators (physical-ish models)
def footstep(hard=True, shoe='shoe'):
    n = int(0.16 * SR + 1e-6)
    heel = bp(noise(0.16), 120, 2500 if hard else 1200, 2) * env(n, 0.002, 0.03, 5)
    toe = np.zeros(n)
    off = int(0.045 * SR + 1e-6)
    toe[off:] = (bp(noise(0.16), 300, 4000, 2) * env(n, 0.002, 0.02, 6))[:n - off] * 0.5
    thump = np.sin(2 * np.pi * 90 * np.arange(n) / SR) * env(n, 0.001, 0.025, 5) * 0.6
    x = heel + toe + thump
    if shoe == 'slide':  # rubber slipper slap
        x = x * 0.6 + bp(noise(0.16), 800, 5000, 2) * env(n, 0.001, 0.012, 7) * 0.5
    return x / (np.abs(x).max() + 1e-9)


def steps(track, t0, t1, rate=1.9, gain=0.35, pan=0.0, shoe='shoe', hard=True):
    t = t0
    i = 0
    while t < t1:
        track.add(t + rnd.uniform(-0.02, 0.02), footstep(hard, shoe), gain * rnd.uniform(0.75, 1.0), pan + (0.05 if i % 2 else -0.05))
        t += 1.0 / rate
        i += 1


def whoosh(dur=0.5, lo=300, hi=3000):
    n = int(dur * SR + 1e-6)
    x = noise(dur)
    out = np.zeros(n)
    # sweep a bandpass by blocks
    blk = 512
    for s in range(0, n, blk):
        u = s / n
        c = lo + (hi - lo) * math.sin(math.pi * u)
        seg = x[max(0, s - 2048):s + blk]
        y = bp(seg, max(60, c * 0.6), min(20000, c * 1.6))
        out[s:s + blk] = y[-min(blk, n - s):]
    e = np.sin(np.pi * np.linspace(0, 1, n)) ** 2
    return out * e / (np.abs(out * e).max() + 1e-9)


def impact_low(f=48, dur=1.2):
    n = int(dur * SR + 1e-6)
    t = np.arange(n) / SR
    fr = f * (1 + 0.8 * np.exp(-t * 18))
    ph = 2 * np.pi * np.cumsum(fr) / SR
    x = np.sin(ph) * env(n, 0.003, dur * 0.35, 4) + lp(noise(dur), 400) * env(n, 0.001, 0.08, 5) * 0.6
    return x / np.abs(x).max()


def glass_shatter(dur=2.2):
    n = int(dur * SR + 1e-6)
    x = hp(noise(dur), 1500) * env(n, 0.001, 0.25, 5) * 0.8
    # crack transients
    for k in range(60):
        p = int(abs(rng.normal(0, 0.12)) * SR)
        if p < n - 2000:
            c = hp(noise(0.03), 2500) * env(int(0.03 * SR + 1e-6), 0.0005, 0.006, 6)
            x[p:p + len(c)] += c * rng.uniform(0.2, 1.0)
    # tinkles: decaying resonances of falling shards
    for k in range(45):
        p = int(rng.uniform(0.15, dur - 0.3) * SR)
        f = rng.uniform(2800, 8500)
        m = int(0.25 * SR + 1e-6)
        tt = np.arange(m) / SR
        c = np.sin(2 * np.pi * f * tt) * np.exp(-tt * rng.uniform(18, 40)) + np.sin(2 * np.pi * f * 1.51 * tt) * np.exp(-tt * 40) * 0.4
        x[p:p + m] += c[:n - p] * rng.uniform(0.05, 0.25) * (1 - p / n)
    return x / np.abs(x).max()


def elec_crackle(dur=1.5):
    n = int(dur * SR + 1e-6)
    x = np.zeros(n)
    t = 0.0
    while t < dur:
        m = int(rng.uniform(0.02, 0.12) * SR)
        p = int(t * SR + 1e-6)
        tt = np.arange(m) / SR
        hum = sum(np.sin(2 * np.pi * 50 * h * tt) / h for h in (1, 2, 3, 5, 7))
        c = (hum * 0.3 + hp(noise(m / SR), 3000) * 0.5) * np.hanning(m)
        x[p:p + m] += c[:n - p]
        t += rng.uniform(0.06, 0.3)
    x *= np.linspace(1, 0.2, n)
    return x / np.abs(x).max()


def cloth(dur=0.4, bright=2500):
    n = int(dur * SR + 1e-6)
    x = bp(noise(dur), 400, bright, 2)
    am = lp(np.abs(noise(dur)), 30)
    x = x * am * np.hanning(n)
    return x / (np.abs(x).max() + 1e-9)


def click_mech(f=2400):
    n = int(0.05 * SR + 1e-6)
    tt = np.arange(n) / SR
    x = (bp(noise(0.05), 1000, 6000) * env(n, 0.0003, 0.004, 6) + np.sin(2 * np.pi * f * tt) * np.exp(-tt * 300) * 0.3)
    return x / np.abs(x).max()


def card_slide():
    n = int(0.45 * SR + 1e-6)
    x = bp(noise(0.45), 1500, 7000) * np.hanning(n) * 0.6
    x[int(0.38 * SR + 1e-6):int(0.38 * SR + 1e-6) + 2400] += click_mech(1800)[:2400] * 0.8
    m = lp(noise(0.45), 180) * env(n, 0.2, 0.2, 3) * 0.3  # card reader motor
    return (x + m) / np.abs(x + m).max()


def atm_motor(dur=0.9):
    n = int(dur * SR + 1e-6)
    tt = np.arange(n) / SR
    x = np.sin(2 * np.pi * 140 * tt + 3 * np.sin(2 * np.pi * 9 * tt)) * 0.4 + bp(noise(dur), 200, 1200) * 0.5
    return x * np.hanning(n)


def engine(dur, rpm0, rpm1, gain_curve=None):
    n = int(dur * SR + 1e-6)
    tt = np.arange(n) / SR
    rpm = np.linspace(rpm0, rpm1, n)
    f = rpm / 60 * 2  # 4-cyl firing
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = sum(np.sin(ph * h + h) / h for h in (1, 2, 3, 4)) * 0.5
    x = x * (1 + 0.3 * lp(noise(dur), 20))
    x = lp(x, 900) + lp(bp(noise(dur), 100, 600), 600) * 0.4  # + tyre/road
    return x / np.abs(x).max()


def car_door():
    n = int(0.6 * SR + 1e-6)
    x = impact_low(70, 0.6) * 0.8 + bp(noise(0.6), 300, 3000) * env(n, 0.001, 0.05, 6) * 0.6
    x[int(0.02 * SR + 1e-6):int(0.02 * SR + 1e-6) + 2400] += click_mech(1200)[:2400] * 0.5
    return x / np.abs(x).max()


def siren_chirp():
    d = 0.75
    n = int(d * SR + 1e-6)
    tt = np.arange(n) / SR
    f = 650 + 700 * np.sin(np.pi * np.minimum(1, tt / 0.55)) ** 1.5
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = np.sign(np.sin(ph)) * 0.3 + np.sin(ph) * 0.7
    x = lp(x, 3500) * np.hanning(n)
    return x / np.abs(x).max()


def horn(dur=0.35, f=420):
    n = int(dur * SR + 1e-6)
    tt = np.arange(n) / SR
    x = np.sign(np.sin(2 * np.pi * f * tt)) * 0.5 + np.sign(np.sin(2 * np.pi * f * 1.26 * tt)) * 0.5
    x = bp(x, 300, 2500) * env(n, 0.01, dur, 0.5) * np.hanning(n) ** 0.2
    return x / np.abs(x).max()


def fan_hum(dur):
    n = int(dur * SR + 1e-6)
    tt = np.arange(n) / SR
    x = lp(noise(dur), 500) * (1 + 0.25 * np.sin(2 * np.pi * 4.2 * tt)) + np.sin(2 * np.pi * 50 * tt) * 0.05
    return x / np.abs(x).max()


def clock_tick(k):
    n = int(0.06 * SR + 1e-6)
    tt = np.arange(n) / SR
    f = 2100 if k % 2 else 1700
    x = np.sin(2 * np.pi * f * tt) * np.exp(-tt * 120) + bp(noise(0.06), 2000, 6000) * env(n, 0.0002, 0.003, 6) * 0.5
    return x / np.abs(x).max()


def pen_scratch(dur):
    n = int(dur * SR + 1e-6)
    x = bp(noise(dur), 2500, 9000, 2)
    am = np.clip(lp(noise(dur), 12) * 3 + 0.3, 0, None)
    return x * am * np.hanning(n) ** 0.2 / 4


def paper(dur=0.6):
    n = int(dur * SR + 1e-6)
    x = bp(noise(dur), 1200, 9000) * (lp(np.abs(noise(dur)), 40) ** 1.5) * np.hanning(n)
    return x / (np.abs(x).max() + 1e-9)


def chair_creak():
    d = 0.5
    n = int(d * SR + 1e-6)
    tt = np.arange(n) / SR
    f = 380 + 120 * np.sin(2 * np.pi * 2 * tt)
    pulses = (np.sin(2 * np.pi * np.cumsum(np.full(n, 45.0)) / SR) > 0.9).astype(float)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * lp(pulses, 2000) * 0.6 + bp(noise(d), 200, 1500) * 0.2
    return x * np.hanning(n) / (np.abs(x).max() + 1e-9)


def stamp_thud():
    return impact_low(85, 0.5) * 0.9 + np.concatenate([cloth(0.08, 3000), np.zeros(int(0.42 * SR + 1e-6))]) * 0.4


def ambience_street(dur):
    n = int(dur * SR + 1e-6)
    b = lp(brown(dur), 350) * 0.7 + bp(noise(dur), 300, 2500) * 0.04
    tt = np.arange(n) / SR
    b *= 1 + 0.35 * np.sin(2 * np.pi * tt / 7.3) + 0.2 * np.sin(2 * np.pi * tt / 3.1)  # passing traffic swells
    return b / np.abs(b).max()


def room_tone(dur, ac=True):
    n = int(dur * SR + 1e-6)
    tt = np.arange(n) / SR
    x = lp(brown(dur), 250) * 0.6 + lp(noise(dur), 1500) * 0.05
    if ac:
        x += np.sin(2 * np.pi * 100 * tt) * 0.02 + bp(noise(dur), 300, 900) * 0.06
    return x / np.abs(x).max()


# ------------------------------------------------------------------ timeline helpers
SC = {s['name']: s for s in TL['scenes']}


def clip_time(dirname, frame):
    """global seconds of local render frame `frame` of clip `dirname` (first seq occurrence)."""
    for s in TL['scenes']:
        f = s['f0']
        for c in s['clips']:
            if c[0] == 'seq' and c[1] == dirname and c[2] <= frame <= c[3]:
                return (f + frame - c[2]) / FPS
            f += (c[3] - c[2] + 1) if c[0] == 'seq' else (c[3] if c[0] == 'hold' else c[2])
    raise KeyError((dirname, frame))


def span(name):
    s = SC[name]
    return s['start'], s['start'] + s['dur']


amb = Track(); fx = Track(); vo = Track(); mus = Track()
walla = load(R + '/audio/sfx/walla_crowd.wav')
shout_f = load(R + '/audio/sfx/shout_f.wav')
shout_m = load(R + '/audio/sfx/shout_m.wav')


def fade(x, a=0.4, b=0.4):
    n = len(x)
    e = np.ones(n)
    na, nb = min(n, int(a * SR + 1e-6)), min(n, int(b * SR + 1e-6))
    e[:na] = np.linspace(0, 1, na)
    if nb:
        e[n - nb:] = np.minimum(e[n - nb:], np.linspace(1, 0, nb))
    return x * e


def bed(track, t0, t1, src, gain, offset=0.0, pan=0.0):
    n = int((t1 - t0) * SR)
    i0 = int(offset * SR + 1e-6) % max(1, len(src) - n - 1) if len(src) > n else 0
    x = src[i0:i0 + n] if len(src) > n else np.resize(src, n)
    track.add(t0, fade(x, 0.25, 0.25), gain, pan)


# ---- ambience beds per location
for nm in ('S01', 'S02', 'S06', 'S07', 'S10'):
    t0, t1 = span(nm)
    if nm == 'S02':
        t0 = clip_time('s02b', 1)
    if nm == 'S06':
        t0 = clip_time('s06b', 1)
    bed(amb, t0, t1, ambience_street(t1 - t0 + 0.1), 0.16)
for nm, ac in (('S03', True), ('S04', True), ('S05', True), ('S11', False), ('S12', False)):
    t0, t1 = span(nm)
    bed(amb, t0, t1, room_tone(t1 - t0 + 0.1, ac), 0.10)
t0, t1 = span('S06'); bed(amb, t0, clip_time('s06b', 1), room_tone(4, True), 0.10)
# crowd murmur (street, from police arrival onwards + hook)
for nm, g in (('S01', 0.16), ('S07', 0.13)):
    t0, t1 = span(nm); bed(amb, t0, t1, walla, g, offset=rnd.uniform(0, 20))
t0 = clip_time('s06b', 40); bed(amb, t0, span('S06')[1], walla, 0.07, offset=3)
# distant horns
for nm in ('S01', 'S02', 'S06', 'S07', 'S10'):
    t0, t1 = span(nm)
    t = t0 + rnd.uniform(0.8, 2.5)
    while t < t1 - 0.5:
        fx.add(t, lp(horn(rnd.uniform(0.18, 0.4), rnd.choice([380, 420, 470, 520])), 2000), 0.035, rnd.uniform(-0.8, 0.8))
        t += rnd.uniform(2.5, 5.5)

# ---- S01 hook: hair grab is non-graphic -> cloth scuffle + low impact + whoosh on the crane
g = clip_time('s01a', 33)
fx.add(g - 0.35, whoosh(0.4, 400, 2500), 0.18)
fx.add(g, cloth(0.5), 0.35); fx.add(g + 0.02, impact_low(45, 1.4), 0.5)
fx.add(clip_time('s01a', 110), cloth(0.4), 0.2)
steps(fx, clip_time('s01a', 60), clip_time('s01a', 120), 1.6, 0.14, 0.2, 'shoe')

# ---- S02 map + street walk
fx.add(clip_time('s02a', 38), impact_low(90, 0.5), 0.25)  # pin lands
steps(fx, clip_time('s02b', 6), clip_time('s02b', 108), 1.75, 0.22, 0.0, 'slide')

# ---- S03 ATM
fx.add(clip_time('s03a', 20), card_slide(), 0.35, 0.1)
for k, f in enumerate((46, 53, 60, 67, 78)):
    fx.add(clip_time('s03a', f), click_mech(2200 + k * 40), 0.16, 0.1)
fx.add(clip_time('s03a', 92), atm_motor(0.9), 0.14, 0.1)
fx.add(clip_time('s03b', 1), cloth(0.3), 0.12)

# ---- S04 staff walks over, argument
steps(fx, clip_time('s04a', 14), clip_time('s04a', 96), 1.8, 0.2, -0.2, 'shoe')
steps(fx, clip_time('s04a', 34), clip_time('s04a', 86), 1.9, 0.18, 0.2, 'slide')
fx.add(clip_time('s04b', 6), shout_f[:int(3.6 * SR + 1e-6)], 0.13, 0.1)
fx.add(clip_time('s04b', 70), shout_m[:int(1.4 * SR + 1e-6)], 0.10, -0.2)

# ---- S05 throw, board breaks
steps(fx, clip_time('s05a', 4), clip_time('s05a', 34), 1.9, 0.18, 0.0, 'slide')
rel = clip_time('s05a', 54)
fx.add(rel - 0.12, cloth(0.25), 0.25); fx.add(rel - 0.05, whoosh(0.35, 600, 4000), 0.35)
hit = clip_time('s05b', 7)
fx.add(hit, glass_shatter(2.4), 0.5); fx.add(hit, impact_low(42, 1.6), 0.6)
fx.add(hit + 0.1, elec_crackle(1.8), 0.12, 0.2)
fx.add(hit + 0.15, cloth(0.4), 0.18, -0.3)  # staff ducks

# ---- S06 phone call + SUV arrives
fx.add(clip_time('s06a', 3), cloth(0.3, 2000), 0.15)
a0 = clip_time('s06b', 1)
fx.add(a0, fade(engine(1.9, 1800, 800), 0.3, 0.5), 0.3, 0.6)
fx.add(a0 + 0.1, siren_chirp(), 0.12, 0.6)
fx.add(a0 + 1.7, fade(engine(1.2, 800, 750), 0.05, 0.9), 0.15, 0.4)
fx.add(clip_time('s06b', 52), car_door(), 0.3, 0.4); fx.add(clip_time('s06b', 57), car_door(), 0.22, 0.5)
steps(fx, clip_time('s06b', 54), clip_time('s06b', 98), 1.9, 0.2, 0.3, 'shoe')

# ---- S07 confrontation (no intelligible dialogue)
fx.add(clip_time('s07a', 5), shout_f[int(3.6 * SR + 1e-6):], 0.11, 0.0)
fx.add(clip_time('s07a', 70), shout_m[int(1.4 * SR + 1e-6):int(2.6 * SR + 1e-6)], 0.10, 0.1)
fx.add(clip_time('s07b', 15), cloth(0.35), 0.35)            # grabs arm
fx.add(clip_time('s07b', 25), cloth(0.25, 1500), 0.3)       # bite (cut-away, non-graphic)
fx.add(clip_time('s07b', 34), whoosh(0.3, 500, 3000), 0.25)  # jerks hand back
fx.add(clip_time('s07c', 20), cloth(0.3), 0.15)
fx.add(clip_time('s07c', 45), cloth(0.25, 1800), 0.12)       # constable takes phone out
fx.add(clip_time('s07c', 60), shout_m[int(2.6 * SR + 1e-6):], 0.10, 0.3)
steps(fx, clip_time('s07d', 1), clip_time('s07d', 20), 2.0, 0.16, 0.0, 'slide')
gd = clip_time('s07d', 37)
fx.add(gd - 0.2, whoosh(0.3, 500, 3500), 0.25); fx.add(gd, cloth(0.5), 0.4); fx.add(gd + 0.02, impact_low(40, 1.6), 0.55)
fx.add(clip_time('s07d', 141), cloth(0.4), 0.25)

# ---- S08 viral / suspended (2D): whoosh in, stamp
s8 = span('S08')[0]
fx.add(s8 + 3.6, stamp_thud(), 0.6)

# ---- S09 home
t0, t1 = span('S09')
bed(amb, t0, t1, fan_hum(t1 - t0 + 0.1), 0.09)
for k, t in enumerate(np.arange(t0 + 0.3, t1, 1.0)):
    fx.add(t, clock_tick(k), 0.05, -0.5)
fx.add(t0 + 0.2, paper(0.7), 0.12)
fx.add(clip_time('s09', 60), cloth(0.3), 0.12)
fx.add(clip_time('s09', 120), click_mech(1500), 0.18)     # phone side button
fx.add(clip_time('s09', 140), cloth(0.5), 0.14)

# ---- S10 arrest walk
steps(fx, span('S10')[0] + 0.1, span('S10')[1] - 0.6, 1.9, 0.22, 0.0, 'shoe')
steps(fx, span('S10')[0] + 0.35, span('S10')[1] - 0.6, 1.9, 0.12, 0.0, 'slide')
fx.add(span('S10')[1] - 0.5, car_door(), 0.22, -0.3)

# ---- S11 court
fx.add(span('S11')[0] + 0.3, paper(0.6), 0.1)
fx.add(clip_time('s11b', 1), pen_scratch(1.8), 0.25)

# ---- S12 station
steps(fx, clip_time('s12a', 4), clip_time('s12a', 116), 1.8, 0.2, 0.0, 'shoe')
fx.add(clip_time('s12b', 6), chair_creak(), 0.18); fx.add(clip_time('s12b', 20), chair_creak(), 0.12)
fx.add(clip_time('s12b', 37), paper(0.8), 0.18)
t0, t1 = span('S12'); bed(amb, t0, t1, fan_hum(t1 - t0 + 0.1), 0.06)

# ---- S13 logo sting (musical, built in music section); no synthetic transition whooshes
s13 = span('S13')[0]

# ------------------------------------------------------------------ VO
vo_mask = np.zeros(N)
for s in TL['scenes']:
    if 'vo' not in s:
        continue
    a = load(R + '/audio/vo/vo_%s.wav' % s['vo']['key'])
    vo.add(s['vo']['start'], a, 1.0)
    i = int(s['vo']['start'] * SR)
    vo_mask[i:i + len(a)] = 1

# ------------------------------------------------------------------ MUSIC (original: D minor, 84 bpm)
BPM = 84
beat = 60 / BPM


def tone(f, dur, kind='piano', amp=1.0):
    n = int(dur * SR + 1e-6)
    tt = np.arange(n) / SR
    if kind == 'piano':
        x = sum(np.sin(2 * np.pi * f * h * tt) * np.exp(-tt * (2.2 + h * 1.3)) / h ** 1.4 for h in (1, 2, 3, 4, 5))
        x *= np.minimum(1, tt / 0.004)
    elif kind == 'pad':
        x = sum(np.sin(2 * np.pi * f * d * tt + rng.uniform(0, 6)) for d in (0.997, 1.0, 1.004))
        x += 0.3 * sum(np.sin(2 * np.pi * 2 * f * d * tt) for d in (0.998, 1.003))
        x *= np.sin(np.pi * np.linspace(0, 1, n)) ** 1.5
    elif kind == 'sub':
        x = np.sin(2 * np.pi * f * tt) * np.minimum(1, tt / 0.05) * np.exp(-tt * 0.6)
    return x * amp


def note(name):
    names = {'C': -9, 'C#': -8, 'D': -7, 'D#': -6, 'E': -5, 'F': -4, 'F#': -3, 'G': -2, 'G#': -1, 'A': 0, 'A#': 1, 'B': 2}
    p, o = name[:-1], int(name[-1])
    return 440 * 2 ** ((names[p] + 12 * (o - 4)) / 12)


def pulse_kick():
    n = int(0.35 * SR + 1e-6)
    tt = np.arange(n) / SR
    f = 55 * (1 + 1.5 * np.exp(-tt * 30))
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 9)


chords = [('D3', 'F3', 'A3'), ('A#2', 'D3', 'F3'), ('F2', 'A2', 'C3'), ('C3', 'E3', 'G3')]
mel = ['A4', 'F4', 'D4', 'E4', 'F4', 'E4', 'C4', 'D4']
end_music = span('S13')[1]
turn = span('S09')[0]           # "lekin kahani yahan khatam nahi hoti" -> lift
bar = 4 * beat
t = 0.0
bi = 0
while t < end_music - 0.2:
    ch = chords[bi % 4]
    intensity = 1.0 if t < span('S08')[0] else 0.8
    for nn in ch:
        mus.add(t, tone(note(nn), bar + 0.6, 'pad', 0.05 * intensity), 1.0, rnd.uniform(-0.4, 0.4))
    mus.add(t, tone(note(ch[0]) / 2, bar, 'sub', 0.10), 1.0)
    # heartbeat pulse during tension (S04..S07)
    if span('S04')[0] - 0.5 < t < span('S08')[0]:
        for k in range(4):
            mus.add(t + k * beat, pulse_kick(), 0.16 if k % 2 == 0 else 0.10)
    # sparse piano motif
    if t > span('S02')[0] - 0.1:
        for k in range(2):
            mus.add(t + k * 2 * beat + beat * 0.5, tone(note(mel[(bi * 2 + k) % 8]), 2.5, 'piano', 0.06), 1.0, 0.2 if k else -0.2)
    t += bar
    bi += 1
# hook stinger on hair grab + logo sting
mus.add(g, tone(note('D2'), 3.0, 'sub', 0.25), 1.0)
mus.add(g, tone(note('A3'), 2.5, 'pad', 0.08), 1.0)
for nn, d in (('D4', 0.0), ('F4', 0.12), ('A4', 0.24), ('D5', 0.36)):
    mus.add(s13 + 0.2 + d, tone(note(nn), 2.4, 'piano', 0.12), 1.0, (d - 0.18) * 2)
mus.add(s13 + 0.2, tone(note('D3'), 2.6, 'pad', 0.10), 1.0)

# ------------------------------------------------------------------ MIX
def norm_rms(x, target):
    r = np.sqrt((x ** 2).mean()) + 1e-9
    return x * target / r


duck = lp(vo_mask, 4.0)
duck = 1.0 - 0.72 * np.clip(duck, 0, 1)
M = mus.st() * duck[:, None]
A = amb.st() * (1.0 - 0.5 * np.clip(lp(vo_mask, 4.0), 0, 1))[:, None]
mix = vo.st() * 0.95 + fx.st() * 1.0 + A * 0.8 + M * 0.85
# fade out at end
n_end = int(end_music * SR + 1e-6)
mix[n_end:] = 0
mix[n_end - int(0.6 * SR + 1e-6):n_end] *= np.linspace(1, 0, int(0.6 * SR + 1e-6))[:, None]
pk = np.abs(mix).max()
mix = mix / pk * 0.95 if pk > 0.95 else mix
for nm, tr in (('vo', vo.st()), ('fx', fx.st()), ('amb', A), ('music', M)):
    sf.write(R + '/audio/stems/%s.wav' % nm, (tr / max(1e-9, np.abs(tr).max()) * 0.9).astype(np.float32), SR)
_g = 0.95 / pk if pk > 0.95 else 1.0   # stems at their true mixed level (for level QC)
os.makedirs(R + '/audio/stems_mixed', exist_ok=True)
for nm, tr in (('vo', vo.st() * 0.95), ('fx', fx.st()), ('amb', A * 0.8), ('music', M * 0.85)):
    sf.write(R + '/audio/stems_mixed/%s.wav' % nm, (tr * _g).astype(np.float32), SR)
sf.write(R + '/audio/mix_raw.wav', mix.astype(np.float32), SR)
print('mix written', mix.shape[0] / SR, 's; peak before norm', pk)
