"""Soundtrack for the Khan Sir accident video (48 kHz stereo): original synthesized score + natural, physically-modelled
SFX (night crickets, engines, tyres, metal crunch, glass, sand, steam, footsteps, ambulance siren, dawn birds).
No samples, no beeps / notification / typing / electronic effects. The user's VO is mixed in when vo=path is given.
Usage: python3 ksaudio.py [vo=path] [vo_offset=sec]"""
import os, sys, math, random
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, resample_poly
sys.path.insert(0, '/home/user/projectks/scripts')
from ks_edl import EDL, STARTS, TOTAL, FPS, ts, IMPACT, IMPACT_SLOW

R = '/home/user/projectks'
SR = 48000
T = TOTAL / FPS
N = int(T * SR)
rng = np.random.default_rng(29)
rnd = random.Random(29)
ARGS = dict(a.split('=', 1) if '=' in a else (a, True) for a in sys.argv[1:])
exec(open('/home/user/project13/scripts/audio_parts.py').read())
os.makedirs(R + '/audio/stems', exist_ok=True)


def n_(sec):
    return int(sec * SR + 1e-6)


def norm(x):
    return x / (np.abs(x).max() + 1e-9)


# ------------------------------------------------------------------ natural SFX models
def crickets(dur, density=6):
    n = n_(dur); x = np.zeros(n); tt = np.arange(n) / SR
    for k_ in range(density):
        f = rng.uniform(3800, 5200); rate = rng.uniform(14, 22); ph = rng.uniform(0, 6)
        chirp_env = (np.sin(2 * np.pi * rate * tt + ph) > 0.2).astype(float)
        grp = (np.sin(2 * np.pi * rng.uniform(0.25, 0.5) * tt + rng.uniform(0, 6)) > -0.3).astype(float)
        x += np.sin(2 * np.pi * f * tt) * lp(chirp_env * grp, 300) * rng.uniform(0.3, 1.0)
    return norm(x)


def birds(dur, count=14):
    n = n_(dur); x = np.zeros(n)
    for k_ in range(count):
        p = n_(rng.uniform(0, dur - 0.6))
        for j in range(rng.integers(2, 5)):
            m = n_(rng.uniform(0.06, 0.14)); tt = np.arange(m) / SR
            f0 = rng.uniform(2500, 4200); f1 = f0 * rng.uniform(1.15, 1.6)
            f = np.linspace(f0, f1, m) if j % 2 == 0 else np.linspace(f1, f0, m)
            c = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * np.linspace(0, 1, m)) ** 2
            q = p + j * n_(0.13)
            if q + m < n:
                x[q:q + m] += c * rng.uniform(0.3, 1.0)
    return norm(x)


def diesel(dur, rpm=900):
    n = n_(dur); tt = np.arange(n) / SR
    f = rpm / 60 * 3
    ph = 2 * np.pi * np.cumsum(np.full(n, f) * (1 + 0.02 * np.sin(2 * np.pi * 0.7 * tt))) / SR
    x = sum(np.sin(ph * h + h) / h ** 0.8 for h in (1, 2, 3, 5, 7)) * (1 + 0.5 * lp(noise(dur), 30))
    x = lp(x, 700) + lp(bp(noise(dur), 60, 400), 400) * 0.5
    return norm(x)


def metal_crunch(dur=1.6):
    n = n_(dur); tt = np.arange(n) / SR
    x = bp(noise(dur), 150, 6000) * env(n, 0.001, 0.12, 5) * 0.9
    for k_ in range(40):                       # buckling panels: short resonant pings + groans
        p = n_(abs(rng.normal(0, 0.09)))
        f = rng.uniform(180, 2400); m = n_(rng.uniform(0.1, 0.6)); t2 = np.arange(m) / SR
        c = np.sin(2 * np.pi * f * t2 * (1 - 0.15 * t2)) * np.exp(-t2 * rng.uniform(6, 25))
        if p + m < n:
            x[p:p + m] += c * rng.uniform(0.1, 0.5)
    grind = bp(noise(dur), 300, 1800) * env(n, 0.02, 0.5, 3) * 0.4 * (1 + np.sin(2 * np.pi * 37 * tt))
    return norm(x + grind)


def sand_pour(dur=2.4):
    n = n_(dur)
    x = lp(hp(noise(dur), 400), 5000) * env(n, 0.05, dur * 0.5, 2.5)
    grains = np.zeros(n); idx = rng.integers(0, n, 3000)
    grains[idx] = rng.uniform(-1, 1, 3000)
    x += bp(grains, 1500, 8000) * env(n, 0.05, dur * 0.4, 2.5) * 0.8
    return norm(x)


def steam_hiss(dur):
    n = n_(dur); tt = np.arange(n) / SR
    x = hp(noise(dur), 2200) * (0.7 + 0.3 * lp(noise(dur), 3) * 8)
    return norm(lp(x, 9000)) * np.minimum(1, tt / 0.5)


def debris(dur=1.2, count=30):
    n = n_(dur); x = np.zeros(n)
    for k_ in range(count):
        p = n_(abs(rng.normal(0.1, 0.35)))
        m = n_(0.05); c = bp(noise(0.05), 1500, 7000) * env(m, 0.0005, 0.01, 6)
        if p + m < n:
            x[p:p + m] += c * rng.uniform(0.2, 1.0)
    return norm(x)


def siren_wail(dur, period=2.6):
    """mechanical-style wail (rising/falling), band-limited like a horn speaker"""
    n = n_(dur); tt = np.arange(n) / SR
    f = 750 + 550 * (0.5 - 0.5 * np.cos(2 * np.pi * tt / period))
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = np.sin(ph) * 0.7 + np.sin(2 * ph) * 0.2 + np.sign(np.sin(ph)) * 0.1
    return norm(bp(x, 400, 3500))


def tyres(dur):
    return norm(lp(bp(noise(dur), 200, 1800), 1500))


# ------------------------------------------------------------------ build tracks
amb, fx, mus = Track(), Track(), Track()
t_k06 = ts('k06', 1); t_k07 = ts('k07', 1); t_k08 = ts('k08', 1); t_k09 = ts('k09', 1); t_k10 = ts('k10', 1)
t_logo = STARTS['LOGO'] / FPS
# night ambience (crickets + distant highway) until the dawn scene; dawn birds in k10
amb.add(0, crickets(t_k09) * np.minimum(1, np.arange(n_(t_k09)) / SR / 0.8), 0.05, -0.2)
amb.add(0, crickets(t_k09) * 0.8, 0.04, 0.3)
amb.add(0, ambience_street(t_k09) * 0.5, 0.05)
amb.add(t_k09, room_tone(t_k10 - t_k09, ac=False), 0.02)
amb.add(t_k10, birds(t_logo - t_k10 + 0.5), 0.07, 0.25)
amb.add(t_k10, ambience_street(t_logo - t_k10 + 0.5), 0.05)
# SUV cruising (k01 distant, k02 close pass, k03 interior-ish) + tyres
e1 = engine(IMPACT, 2300, 2450); tr1 = tyres(IMPACT)
g = np.interp(np.arange(len(e1)) / SR, [0, 3.5, 4.1, 7.2, 7.4, IMPACT], [0.05, 0.08, 0.22, 0.22, 0.14, 0.16])
fx.add(0, e1 * g, 1.0, 0.0); fx.add(0, tr1 * g * 0.6, 1.0)
fx.add(ts('k02', 1) - 0.25, whoosh(1.0, 200, 1600), 0.12, 0.4)
# the slow tipper ahead: diesel rumble grows through k03
d1 = diesel(IMPACT - 5.0 + 3.0, 850)
fx.add(5.0, d1 * np.interp(np.arange(len(d1)) / SR, [0, IMPACT - 5.0 - 1.5, IMPACT - 5.0], [0.0, 0.10, 0.2]), 1.0, 0.1)
# real-time impact
fx.add(IMPACT, impact_low(38, 1.8), 0.9)
fx.add(IMPACT, metal_crunch(1.8), 0.6, 0.05)
fx.add(IMPACT + 0.03, glass_shatter(2.2), 0.42, -0.1)
fx.add(IMPACT + 0.06, debris(1.4, 40), 0.25, 0.2)
fx.add(IMPACT + 0.12, sand_pour(2.4), 0.22, 0.25)
fx.add(IMPACT + 0.25, tyres(1.2) * env(n_(1.2), 0.01, 0.6, 3), 0.15)
# slow-motion replay: pre-whoosh, pitched-down boom, stretched glass, sand
fx.add(IMPACT_SLOW - 0.45, whoosh(0.6, 120, 900), 0.2)
slow_boom = impact_low(22, 3.5)
fx.add(IMPACT_SLOW, slow_boom, 0.9)
slow_glass = resample_poly(glass_shatter(1.6), 5, 2)
fx.add(IMPACT_SLOW + 0.12, lp(slow_glass, 6000), 0.3)
fx.add(IMPACT_SLOW + 0.1, resample_poly(metal_crunch(1.2), 3, 1), 0.35)
fx.add(IMPACT_SLOW + 0.4, sand_pour(2.6), 0.18, 0.2)
# aftermath: steam hiss, glass settling, running footsteps, ambulance approach
fx.add(t_k06, steam_hiss(t_k08 - t_k06), 0.05, 0.1)
fx.add(ts('k06b', 1), steam_hiss(ts('k07', 1) - ts('k06b', 1)), 0.07, 0.0)
for j in range(6):
    fx.add(t_k06 + rnd.uniform(0.2, 3.5), glass_shatter(0.6) * 0.3, 0.05, rnd.uniform(-0.5, 0.5))
steps(fx, ts('k06', 14), ts('k06', 52), rate=3.2, gain=0.16, pan=-0.4)
steps(fx, ts('k06', 24), ts('k06', 64), rate=3.0, gain=0.11, pan=0.4)
sir = siren_wail(t_k09 - t_k07 + 0.2)
sg = np.interp(np.arange(len(sir)) / SR, [0, 1.0, 4.0, 5.0, (t_k08 - t_k07) + 4.6, (t_k08 - t_k07) + 5.2],
               [0.008, 0.02, 0.06, 0.07, 0.04, 0.0])
fx.add(t_k07, sir * sg, 1.0, -0.15)
ea = engine(t_k09 - t_k07, 1800, 900)
fx.add(t_k07, ea * np.interp(np.arange(len(ea)) / SR, [0, 3.0, 4.2, 5.2, 9.5, 11.0], [0.0, 0.06, 0.12, 0.08, 0.06, 0.0]), 1.0)
fx.add(ts('k08', 128), lp(bp(noise(0.8), 2500, 6000), 6000) * env(n_(0.8), 0.05, 0.4, 3), 0.03)   # soft brake squeal
# map: camera dive whoosh, pins land (thud + bounce), route swish
fx.add(t_k09 + 0.1, whoosh(1.2, 150, 1800), 0.16)
for drop, rest in ((44, 57), (112, 125), (158, 171)):
    fx.add(ts('k09', rest), impact_low(90, 0.4), 0.22)
    fx.add(ts('k09', rest) + 0.22, impact_low(110, 0.25), 0.07)
fx.add(ts('k09', 70), whoosh(1.3, 800, 4000), 0.05); fx.add(ts('k09', 124), whoosh(1.1, 800, 4000), 0.05)
# k10: police SUV idling, distant footsteps of the officer
fx.add(t_k10, diesel(t_logo - t_k10, 750) * 0.4, 0.05, -0.3)
steps(fx, ts('k10', 70), ts('k10', 100), rate=1.8, gain=0.08, pan=0.3)
fx.add(t_logo, impact_low(60, 1.0), 0.25)

# ------------------------------------------------------------------ original score: D minor
def pad(chord, dur, amp):
    x = sum(tone(note(nm), dur, 'pad') for nm in chord)
    return x * amp


tension_end = IMPACT - 0.05
mus.add(0.0, pad(['D3', 'A3', 'F4'], tension_end + 0.4, 0.05) * np.minimum(1, np.arange(n_(tension_end + 0.4)) / SR / 2.0), 1.0)
mus.add(0.0, tone(note('D2'), tension_end + 0.3, 'pad') * 0.06, 1.0)
t = 0.6; bpm = 62.0
while t < tension_end - 0.2:                   # heartbeat pulse accelerating into the impact
    fx_gain = 0.10 + 0.22 * (t / tension_end)
    mus.add(t, pulse_kick(), fx_gain); mus.add(t + 0.22, pulse_kick() * 0.6, fx_gain * 0.7)
    t += 60.0 / bpm; bpm = min(128, bpm + 6.5)
# silence at impact, then a low swell into the slow-motion replay
mus.add(IMPACT_SLOW - 1.3, tone(note('D1'), 4.0, 'sub') * 0.25, 1.0)
# aftermath: sparse piano over a soft pad
mus.add(t_k06, pad(['D3', 'F3', 'A3'], t_k08 - t_k06, 0.035), 1.0)
mel = [('A4', 0.0), ('F4', 1.0), ('E4', 2.0), ('D4', 3.2), ('F4', 5.0), ('A4', 6.0), ('C5', 7.0), ('A#4', 8.4),
       ('A4', 10.0), ('F4', 11.0), ('G4', 12.0), ('E4', 13.4)]
for nm, dt in mel:
    mus.add(t_k06 + 0.5 + dt, tone(note(nm), 2.4, 'piano'), 0.10)
    mus.add(t_k06 + 0.5 + dt, tone(note(nm) / 2, 2.4, 'piano'), 0.04)
mus.add(t_k08, pad(['A#2', 'F3', 'D4'], t_k09 - t_k08 + 0.5, 0.035), 1.0)
mus.add(t_k09, pad(['F3', 'A3', 'C4'], t_k10 - t_k09 + 0.5, 0.04), 1.0)
for i_, nm in enumerate(['C5', 'A4', 'F4', 'A4', 'C5', 'D5']):
    mus.add(t_k09 + 0.4 + i_ * 1.05, tone(note(nm), 1.6, 'piano'), 0.06)
mus.add(t_k10, pad(['D3', 'A3', 'E4'], t_logo - t_k10 + 2.3, 0.04), 1.0)
for nm, dt in (('D4', 0.3), ('E4', 1.6), ('F4', 2.9), ('A4', 4.2)):
    mus.add(t_k10 + dt, tone(note(nm), 2.0, 'piano'), 0.07)

# ------------------------------------------------------------------ VO (optional) + mix
vo = Track()
if 'vo' in ARGS:
    v = load(ARGS['vo']); off = float(ARGS.get('vo_offset', 0.0))
    vo.add(-off, v, 1.0)
    duck = np.abs(v)
    duck = lp(duck, 4) if len(duck) else duck
    dk = np.zeros(N); i0 = max(0, int(-off * SR)); dk_src = duck[max(0, int(off * SR)):][:N - i0]
    dk[i0:i0 + len(dk_src)] = dk_src
    dk = np.clip(dk / (dk.max() + 1e-9) * 3, 0, 1)
    for tr_ in (mus, amb):
        tr_.L *= 1 - 0.55 * dk; tr_.R *= 1 - 0.55 * dk
mix = amb.st() + fx.st() + mus.st() + vo.st()
fade = np.minimum(1, np.minimum(np.arange(N) / (0.05 * SR), (N - np.arange(N)) / (0.6 * SR)))[:, None]
mix *= fade
mix /= max(1e-9, np.abs(mix).max() / 0.89)
sf.write(R + '/audio/ks_mix_raw.wav', mix, SR)
for nm, tr_ in (('amb', amb), ('fx', fx), ('music', mus), ('vo', vo)):
    sf.write(R + '/audio/stems/%s.wav' % nm, tr_.st(), SR)
print('mix %.2f s' % T)
