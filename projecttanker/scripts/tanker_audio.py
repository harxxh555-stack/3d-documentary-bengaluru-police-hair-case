"""Tanker spill explainer soundtrack (48 kHz stereo). Original synthesized SFX only: night highway (crickets, wind),
tanker metal groan, fuel gurgle + drips, running footsteps + crowd murmur, vapour hiss, match strike, bike idle,
metal bucket clang/scrape, FOOOSH ignition + fireball roar, distant sirens. NO music, NO beeps/notification/electronic sounds.
python3 tanker_audio.py [vo=path] [vo_at=s]"""
import os, sys, math, random
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
sys.path.insert(0, '/home/user/projecttanker/scripts')
from tanker_edl import EDL, ST, TOTAL_S, t_of
R = '/home/user/projecttanker'
SR = 48000; FPS = 30
T = TOTAL_S; N = int(T * SR)
rng = np.random.default_rng(11); rnd = random.Random(11)
ARGS = dict(a.split('=', 1) if '=' in a else (a, True) for a in sys.argv[1:])
exec(open('/home/user/project13/scripts/audio_parts.py').read())
_src = open('/home/user/projectks/scripts/ksaudio.py').read()
exec(_src[_src.index('def n_(sec)'):_src.index('# ------------------------------------------------------------------ build tracks')])
_a = open('/home/user/projectatm/scripts/atm_audio.py').read()
exec(_a[_a.index('def latch('):_a.index('amb, fx = Track(), Track()')])
_k = open('/home/user/projectkbc/scripts/kbc_audio.py').read()
exec(_k[_k.index('def sub_boom('):_k.index('\namb, fx = Track(), Track()')])
FOOOSH_T = t_of('T7', 30)


def nrm(x):
    return x / (np.abs(x).max() + 1e-9)


def wind(dur):
    x = lp(brown(dur), 300) + 0.15 * bp(noise(dur), 300, 1200)
    tt = np.arange(len(x)) / SR
    return nrm(x * (0.7 + 0.3 * np.sin(2 * np.pi * 0.11 * tt + 1.0)))


def gurgle(dur):
    """Fuel glugging out of a ruptured tank + pouring stream."""
    n = n_(dur); x = 0.35 * bp(noise(dur), 300, 1600)
    t = 0.0
    while t < dur - 0.2:
        f = rnd.uniform(160, 420); d = rnd.uniform(0.05, 0.14)
        m = n_(d); tt = np.arange(m) / SR
        b = np.sin(2 * np.pi * (f + 900 * tt) * tt) * np.exp(-tt / (d * 0.4))
        i = int(t * SR); x[i:i + m] += b[:len(x[i:i + m])] * rnd.uniform(0.3, 0.8)
        t += rnd.uniform(0.04, 0.16)
    return nrm(x)


def drips(dur, rate=3.0):
    x = np.zeros(n_(dur)); t = 0.1
    while t < dur - 0.1:
        f = rnd.uniform(900, 1800); m = n_(0.06); tt = np.arange(m) / SR
        d = np.sin(2 * np.pi * (f + 2500 * tt) * tt) * np.exp(-tt / 0.012)
        i = int(t * SR); x[i:i + m] += d[:len(x[i:i + m])] * rnd.uniform(0.4, 1.0)
        t += rnd.expovariate(rate)
    return nrm(x)


def match_strike():
    a = hp(noise(0.16), 1800) * env(n_(0.16), 0.002, 0.12, 2)
    b = bp(noise(0.5), 500, 4000) * env(n_(0.5), 0.01, 0.45, 3) * 0.7
    c = lp(noise(1.0), 900) * env(n_(1.0), 0.05, 0.9, 1.5) * 0.25
    y = np.zeros(n_(1.2)); y[:len(a)] += a; i = n_(0.12); y[i:i + len(b)] += b; y[i:i + len(c)] += c
    return nrm(y)


def bike_idle(dur):
    return nrm(engine(dur, 1100, 1300) if 'engine' in globals() else diesel(dur, 1400))


def clang(f=520):
    y = np.zeros(n_(1.6)); tt = np.arange(len(y)) / SR
    for m, a_, d in ((1, 1, 6), (2.32, 0.6, 9), (4.1, 0.35, 12), (6.7, 0.2, 16)):
        y += a_ * np.sin(2 * np.pi * f * m * tt) * np.exp(-tt * d)
    y[:n_(0.01)] += hp(noise(0.01), 2000) * 2
    return nrm(y)


def scrape(dur):
    x = bp(noise(dur), 1800, 7000) * (0.6 + 0.4 * np.sin(2 * np.pi * 37 * np.arange(n_(dur)) / SR))
    return nrm(x * env(n_(dur), 0.01, dur * 0.9, 1.5))


def fire_roar(dur):
    """Turbulent roar: low rumble + crackle pops."""
    x = lp(brown(dur), 160) * 1.0 + 0.35 * bp(noise(dur), 200, 900)
    tt = np.arange(len(x)) / SR
    x *= 0.75 + 0.25 * np.sin(2 * np.pi * 0.7 * tt) * np.sin(2 * np.pi * 1.9 * tt + 1)
    t = 0.0
    while t < dur - 0.05:
        m = n_(0.02); c = hp(noise(0.02), 1500) * np.exp(-np.arange(m) / (0.003 * SR))
        i = int(t * SR); x[i:i + m] += c[:len(x[i:i + m])] * rnd.uniform(0.2, 0.9)
        t += rnd.expovariate(14)
    return nrm(x)


def ignition():
    """FOOOSH: fast pressure whoosh + deep sub thump + roar onset."""
    y = np.zeros(n_(3.0))
    w = whoosh(0.9, 120, 3500); y[:len(w)] += w * 1.0
    s = sub_boom(2.4, 80, 26); y[:len(s)] += s * 1.0
    r = fire_roar(3.0) * np.minimum(1, np.arange(n_(3.0)) / n_(0.25)); y += r * 0.6
    return nrm(y)


def murmur(dur):
    return nrm(crowd_ooh(dur) * 0.6 + bp(noise(dur), 200, 1200) * 0.15)


amb, fx = Track(), Track()
# ---------- night highway bed
amb.add(0, crickets(ST['T7'] + 0.4), 0.05)
amb.add(0, wind(T), 0.05)
amb.add(ST['T10'], crickets(T - ST['T10']), 0.06)
# ---------- T1 / T2: spill, crowd rushing in
fx.add(0.0, metal_crunch(1.6) * 0.5, 0.10)
fx.add(0.2, gurgle(ST['FRZ'] - 0.2), 0.16)
fx.add(0.5, drips(ST['T4'] - 0.5), 0.07)
fx.add(ST['T1B'] - 0.1, gurgle(ST['T2'] - ST['T1B'] + 0.3), 0.22)   # close-up pour
amb.add(0.8, murmur(ST['FRZ'] - 0.8), 0.07)
fx.add(ST['T2'] - 0.2, whoosh(0.4, 200, 3000), 0.07)
steps(fx, ST['T2'], ST['FRZ'] - 0.2, rate=3.4, gain=0.22, pan=-0.2)
steps(fx, ST['T2'] + 0.15, ST['FRZ'] - 0.1, rate=3.1, gain=0.18, pan=0.25)
for k in range(3):
    fx.add(ST['T2'] + 0.8 + 0.7 * k, clang(rnd.uniform(380, 520)) * 0.25, 0.06, rnd.uniform(-0.5, 0.5))
# ---------- freeze: GALTI
fx.add(ST['FRZ'] - 0.25, scratch(0.4), 0.16)
fx.add(6.7, sub_boom(1.4, 80, 34), 0.34); fx.add(6.7, hit_pop(), 0.09)
fx.add(ST['FRZ'] + 0.3, heartbeat(int((ST['T7'] - ST['FRZ']) * 84 / 60), 84), 0.22)
# ---------- T4: vapour (hiss), map
fx.add(ST['T4'] - 0.3, whoosh(0.7, 150, 4000), 0.12)
amb.add(ST['T4'], steam_hiss(ST['T6A'] - ST['T4']) * 0.6, 0.05)
amb.add(ST['T4'], drone(ST['T6A'] - ST['T4'] + 0.3), 0.06)
fx.add(ST['MAP1'], riser(ST['T6A'] - ST['MAP1']), 0.07)
for tt_ in (9.0, 15.6, 22.6):
    fx.add(tt_, hit_pop(), 0.08)
# ---------- T6: ignition sources
fx.add(t_of('T6A', 6), match_strike(), 0.32)
fx.add(ST['T6B'], bike_idle(ST['T6C'] - ST['T6B'] + 0.2), 0.14)
fx.add(ST['T6C'] + 0.30, clang(470), 0.24)
fx.add(t_of('T6C', 11), scrape(0.8), 0.20)
fx.add(ST['T7'] - 1.0, riser(1.0), 0.10)
# ---------- T7: FOOOSH + roar
fx.add(FOOOSH_T - 0.05, ignition(), 0.62)
amb.add(FOOOSH_T + 0.8, fire_roar(ST['T10'] - FOOOSH_T - 0.8) * np.linspace(1, 0.35, n_(ST['T10'] - FOOOSH_T - 0.8)), 0.55)
fx.add(FOOOSH_T + 0.6, sub_boom(2.2, 70, 24), 0.32)
fx.add(ST['MAP2'], whoosh(0.6, 150, 3500), 0.10)
# ---------- sad / Bahawalpur: roar fades under, low drone
amb.add(ST['SAD'], drone(ST['T10'] - ST['SAD']), 0.07)
fx.add(ST['BHW'], sub_boom(1.6, 60, 30), 0.20)
# ---------- T10/T11: safety (calm), distant sirens, footsteps
amb.add(ST['T10'], siren_wail(T - ST['T10']), 0.035)
steps(fx, ST['T10'] + 0.2, ST['T11'] - 0.2, rate=1.8, gain=0.14, pan=0.1)
for tt_ in (56.75, 59.02, 60.79, 63.83):
    fx.add(tt_, hit_pop(), 0.08)
fx.add(66.1, hit_pop(), 0.08); fx.add(69.0, hit_pop(), 0.09)

vo = Track()
VOP = ARGS.get('vo')
if VOP:
    v = load(VOP)
    if v.ndim > 1:
        v = v.mean(1)
    vo.add(float(ARGS.get('vo_at', 0.0)), v, 1.0)
    dk = np.zeros(N); a_ = lp(np.abs(vo.L), 4); dk[:len(a_)] = a_[:N]
    dk = np.clip(dk / (dk.max() + 1e-9) * 3, 0, 1)
    for tr_ in (amb, fx):
        tr_.L[:N] *= 1 - 0.5 * dk[:len(tr_.L[:N])]; tr_.R[:N] *= 1 - 0.5 * dk[:len(tr_.R[:N])]
mix = amb.st()[:N] * 1.3 + fx.st()[:N] * 0.75
if VOP:
    mix = mix + vo.st()[:N] * 1.5
fade = np.minimum(1, np.minimum(np.arange(len(mix)) / (0.01 * SR), (len(mix) - np.arange(len(mix))) / (0.3 * SR)))[:, None]
mix *= fade; mix /= max(1e-9, np.abs(mix).max() / 0.89)
os.makedirs(R + '/audio/stems', exist_ok=True)
sf.write(R + '/audio/tanker_mix_raw.wav', mix, SR)
for nm, tr_ in (('amb', amb), ('fx', fx), ('vo', vo)):
    sf.write(R + '/audio/stems/%s.wav' % nm, tr_.st(), SR)
print('mix %.2f s' % (len(mix) / SR))
