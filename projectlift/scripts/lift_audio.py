"""Lift rope-snap explainer soundtrack (48 kHz stereo). Original synthesized SFX only: lift hum, cable creak, rope snap +
metal twang, falling wind rush + rail rattle, governor ratchet, KHATAK lock, wedge-on-rail screech, impact, heartbeat,
breath, 1854 crowd gasp/applause, door slide. NO music, NO beeps/chimes, NO electronic/notification/typing sounds.
python3 lift_audio.py [vo=path] [vo_at=s]"""
import os, sys, math, random
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
sys.path.insert(0, '/home/user/projectlift/scripts')
from lift_edl import EDL, ST, TOTAL_S, t_of
R = '/home/user/projectlift'
SR = 48000; FPS = 30
T = TOTAL_S; N = int(T * SR)
rng = np.random.default_rng(7); rnd = random.Random(7)
ARGS = dict(a.split('=', 1) if '=' in a else (a, True) for a in sys.argv[1:])
exec(open('/home/user/project13/scripts/audio_parts.py').read())
_src = open('/home/user/projectks/scripts/ksaudio.py').read()
exec(_src[_src.index('def n_(sec)'):_src.index('# ------------------------------------------------------------------ build tracks')])
_a = open('/home/user/projectatm/scripts/atm_audio.py').read()
exec(_a[_a.index('def latch('):_a.index('amb, fx = Track(), Track()')])
_k = open('/home/user/projectkbc/scripts/kbc_audio.py').read()
exec(_k[_k.index('def sub_boom('):_k.index('\namb, fx = Track(), Track()')])


def nrm(x):
    return x / (np.abs(x).max() + 1e-9)


def lift_hum(dur):
    n = n_(dur); tt = np.arange(n) / SR
    x = 0.6 * np.sin(2 * np.pi * 50 * tt) * 0.15 + lp(brown(dur), 90) + 0.25 * bp(noise(dur), 150, 500)
    x *= 1 + 0.08 * np.sin(2 * np.pi * 0.3 * tt)
    return nrm(x)


def creak(dur=0.9, f0=420, f1=260):
    n = n_(dur); tt = np.arange(n) / SR; out = np.zeros(n); seg = n_(0.012)
    nz = noise(dur)
    for i in range(0, n, seg):
        u = i / n; fc = f0 + (f1 - f0) * u
        g = (0.5 + 0.5 * math.sin(u * 37)) * (rnd.random() * 0.6 + 0.4)
        out[i:i + seg] = bp(nz[max(0, i - 1500):i + seg], fc * 0.9, fc * 1.12)[-len(out[i:i + seg]):] * g
    out *= np.sin(np.pi * tt / dur) ** 0.6
    return nrm(out)


def twang(dur=1.6, f=180):
    n = n_(dur); tt = np.arange(n) / SR; x = np.zeros(n)
    for k, (m, a, d) in enumerate(((1, 1, 2.2), (2.76, 0.6, 3.5), (5.4, 0.4, 5), (8.9, 0.25, 7), (13.3, 0.15, 9))):
        x += a * np.sin(2 * np.pi * f * m * tt * (1 + 0.004 * np.sin(2 * np.pi * 6 * tt))) * np.exp(-tt * d)
    return nrm(x)


def rope_snap():
    crack = hp(noise(0.08), 1500) * env(n_(0.08), 0.0002, 0.01, 7) * 3
    y = np.zeros(n_(2.0)); y[:len(crack)] += crack
    tw = twang(1.8, 140) * 0.5; y[:len(tw)] += tw
    th = impact_low(60, 0.6) * 0.7; y[:len(th)] += th
    wh = whoosh(0.35, 800, 6000) * 0.5; i = n_(0.02); y[i:i + len(wh)] += wh
    return nrm(y)


def rush(dur):
    n = n_(dur); tt = np.arange(n) / SR; u = tt / dur
    x = np.zeros(n); nz = noise(dur); seg = n_(0.03)
    for i in range(0, n, seg):
        uu = i / n; lo = 200 + 1400 * uu; x[i:i + seg] = bp(nz[max(0, i - 2000):i + seg], lo, lo * 2.5)[-len(x[i:i + seg]):]
    x = x * (0.2 + 0.8 * u ** 1.4) + lp(brown(dur), 120) * (0.3 + 0.9 * u)
    # rail rattle clicks, faster with speed
    t = 0.0
    while t < dur - 0.05:
        c = latch(400, 3000, 0.04) * rnd.uniform(0.15, 0.4) * (0.3 + u[int(t * SR)])
        i = int(t * SR); x[i:i + len(c)] += c
        t += max(0.03, 0.22 * (1 - t / dur) ** 1.5)
    return nrm(x)


def ratchet(dur, r0=6, r1=24):
    x = np.zeros(n_(dur)); t = 0.0
    while t < dur - 0.03:
        u = t / dur; c = latch(900, 5000, 0.025) * (0.5 + 0.5 * u)
        i = int(t * SR); x[i:i + len(c)] += c
        t += 1.0 / (r0 + (r1 - r0) * u)
    return nrm(x)


def khatak():
    y = np.zeros(n_(1.6))
    a = latch(200, 2500, 0.12) * 1.0; y[:len(a)] += a
    b = impact_low(75, 0.9) * 0.9; y[:len(b)] += b
    c = twang(1.2, 420) * 0.35; i = n_(0.01); y[i:i + len(c)] += c
    d = latch(300, 3500, 0.08) * 0.7; i = n_(0.09); y[i:i + len(d)] += d
    return nrm(y)


def screech(dur=2.4):
    n = n_(dur); tt = np.arange(n) / SR; u = tt / dur
    f = 2600 - 1300 * u
    ph = 2 * np.pi * np.cumsum(f * (1 + 0.02 * np.sin(2 * np.pi * 23 * tt))) / SR
    sq = np.sin(ph) + 0.4 * np.sin(2.01 * ph) + 0.2 * np.sin(3.03 * ph)
    grind = bp(noise(dur), 1500, 7000) * (0.6 + 0.4 * np.sin(2 * np.pi * 31 * tt))
    x = (0.35 * sq + grind) * np.minimum(1, tt / 0.05) * (1 - u) ** 0.8
    # spark crackle (tiny pops)
    for _ in range(int(dur * 60)):
        i = rnd.randint(0, n - 200); x[i:i + 120] += hp(noise(0.0025), 3000)[:120] * rnd.uniform(0.3, 1.0) * (1 - i / n)
    return nrm(x)


def breath_in(dur=0.7):
    n = n_(dur); tt = np.arange(n) / SR
    x = bp(noise(dur), 700, 2800) * np.sin(np.pi * tt / dur) ** 1.5
    return nrm(x)


def door_slide(dur=1.3):
    y = rollers(dur) * 0.6 if 'rollers' in globals() else bp(noise(dur), 100, 900)
    n = len(y); tt = np.arange(n) / SR; y = y * np.sin(np.pi * tt / dur) ** 0.5
    t_ = latch(150, 1200, 0.1) * 0.6; y[-len(t_):] += t_
    return nrm(y)


amb, fx = Track(), Track()
# ---------- L1: calm hum, light creak
amb.add(0, lift_hum(t_of('L5')), 0.10)
amb.add(t_of('L13'), lift_hum(T - t_of('L13')), 0.08)
fx.add(0.6, creak(1.2, 380, 300), 0.06)
# ---------- L2: rope strain then SNAP at the sheave
fx.add(t_of('L2') - 0.2, whoosh(0.4, 200, 3000), 0.08)
fx.add(t_of('L2', 2), creak(0.9, 520, 300), 0.14)
fx.add(t_of('L2', 28) - 0.02, rope_snap(), 0.42)
fx.add(t_of('L2', 28), sub_boom(1.6, 90, 32), 0.40)
# ---------- L3: jolt, flicker, breath, heartbeat
fx.add(t_of('L3'), impact_low(55, 1.0), 0.32)
fx.add(t_of('L3', 3), creak(1.2, 300, 180), 0.16)
fx.add(t_of('L3', 6), breath_in(0.6), 0.10)
fx.add(t_of('L3', 10), heartbeat(int((t_of('TZ') - t_of('L3', 10)) * 96 / 60), 96), 0.30)
# ---------- freeze: scratch + boom on NAHI
fx.add(t_of('FRZ') - 0.25, scratch(0.4), 0.18)
fx.add(9.65, sub_boom(1.4, 80, 34), 0.36); fx.add(9.65, hit_pop(), 0.10)
# ---------- TZ teaser: brake jaws grab
fx.add(t_of('TZ') - 0.25, whoosh(0.5, 200, 4000), 0.10)
fx.add(t_of('TZ', 30), khatak() * 0.5, 0.26)
fx.add(t_of('TZ', 30), screech(1.6), 0.16)
fx.add(t_of('TZ', 30), sub_boom(1.2, 80, 34), 0.22)
# ---------- L5 x-ray: whoosh in, soft drone, pops on cards
fx.add(t_of('L5') - 0.3, whoosh(0.7, 150, 4000), 0.14)
amb.add(t_of('L5'), drone(t_of('L6') - t_of('L5') + 0.5), 0.07)
for tt_ in (14.19, 17.49, 21.1):
    fx.add(tt_, hit_pop(), 0.09)
fx.add(t_of('L5', 125), sub_boom(1.0, 70, 36), 0.22)
# ---------- L6: all ropes snap, fall rush, alarm heartbeat
fx.add(t_of('L6') - 0.2, whoosh(0.5, 300, 5000), 0.10)
for i in range(6):
    fx.add(t_of('L6', 18 + i), rope_snap() * 0.7, 0.16, rnd.uniform(-0.6, 0.6))
fx.add(t_of('L6', 18), sub_boom(2.0, 100, 28), 0.45)
fx.add(t_of('L6', 20), rush(t_of('L8', 24) - t_of('L6', 20)), 0.22)
fx.add(t_of('L6', 30), heartbeat(int((t_of('L10', 30) - t_of('L6', 30)) * 118 / 60), 118), 0.20)
# ---------- L7: governor spinning faster (ratchet clicks)
fx.add(t_of('L7') - 0.2, whoosh(0.4, 300, 4000), 0.09)
fx.add(t_of('L7'), ratchet(t_of('L8') - t_of('L7'), 5, 26), 0.14)
fx.add(t_of('L7', 150), riser(1.2), 0.12)
# ---------- L8: KHATAK
fx.add(t_of('L8'), ratchet(t_of('L8', 24) - t_of('L8'), 26, 30), 0.14)
fx.add(t_of('L8', 24), khatak(), 0.55)
fx.add(t_of('L8', 24), sub_boom(1.4, 90, 34), 0.40)
# ---------- L9: lever pulled
fx.add(t_of('L9') - 0.2, whoosh(0.4, 300, 4000), 0.09)
fx.add(t_of('L9', 30), latch(250, 2200, 0.14), 0.30)
fx.add(t_of('L9', 30), creak(0.8, 600, 400), 0.12)
# ---------- L10/L10B: jaws bite rails -> screech, sparks, stop
fx.add(t_of('L10', 30), khatak() * 0.6, 0.30)
fx.add(t_of('L10', 30), screech(t_of('L10B', 60) - t_of('L10', 30)), 0.26)
fx.add(t_of('L10B', 58), impact_low(45, 1.6), 0.40)
fx.add(t_of('L10B', 58), sub_boom(1.8, 70, 28), 0.32)
fx.add(50.9, hit_pop(), 0.10)
fx.add(t_of('L10B', 64), creak(1.6, 260, 180), 0.08)
# ---------- L11: pit, quiet
fx.add(t_of('L11') - 0.25, whoosh(0.6, 120, 2500), 0.10)
amb.add(t_of('L11'), drone(t_of('L12') - t_of('L11')), 0.05)
# ---------- L12: 1854 crowd, rope cut, catch, gasp + applause
fx.add(t_of('L12') - 0.3, scratch(0.45), 0.12)
amb.add(t_of('L12'), crowd_ooh(t_of('L13') - t_of('L12')) * 0.25, 0.05)
fx.add(t_of('L12', 108), rope_snap() * 0.8, 0.22)
fx.add(t_of('L12', 110), crowd_ooh(1.6), 0.16)
fx.add(t_of('L12', 112), latch(200, 1500, 0.15), 0.32)
fx.add(t_of('L12', 112), impact_low(65, 0.8), 0.30)
fx.add(t_of('L12', 150), applause(t_of('L13') - t_of('L12', 150) + 0.6), 0.16)
# ---------- L13: relief, doors slide
fx.add(t_of('L13') - 0.2, whoosh(0.4, 300, 4000), 0.08)
fx.add(t_of('L13', 4), breath_in(0.9), 0.06)
fx.add(t_of('L13', 70), door_slide(1.4), 0.20)
fx.add(69.03, hit_pop(), 0.10)

vo = Track()
VOP = ARGS.get('vo')
if VOP:
    v = load(VOP)
    if v.ndim > 1:
        v = v.mean(1)
    vo.add(float(ARGS.get('vo_at', 0.05)), v, 1.0)
    dk = np.zeros(N); a_ = lp(np.abs(vo.L), 4); dk[:len(a_)] = a_[:N]
    dk = np.clip(dk / (dk.max() + 1e-9) * 3, 0, 1)
    for tr_ in (amb, fx):
        tr_.L[:N] *= 1 - 0.50 * dk[:len(tr_.L[:N])]; tr_.R[:N] *= 1 - 0.50 * dk[:len(tr_.R[:N])]
mix = amb.st()[:N] * 1.3 + fx.st()[:N] * 0.7
if VOP:
    mix = mix + vo.st()[:N] * 1.5
fade = np.minimum(1, np.minimum(np.arange(len(mix)) / (0.01 * SR), (len(mix) - np.arange(len(mix))) / (0.3 * SR)))[:, None]
mix *= fade; mix /= max(1e-9, np.abs(mix).max() / 0.89)
os.makedirs(R + '/audio/stems', exist_ok=True)
sf.write(R + '/audio/lift_mix_raw.wav', mix, SR)
for nm, tr_ in (('amb', amb), ('fx', fx), ('vo', vo)):
    sf.write(R + '/audio/stems/%s.wav' % nm, tr_.st(), SR)
print('mix %.2f s' % (len(mix) / SR))
