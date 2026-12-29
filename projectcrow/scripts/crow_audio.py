"""KAUWA ATM reel soundtrack (48 kHz stereo). Licensed real recordings (Epidemic Sound: crow, wings, coins, peanuts, lid, paper, rooftop) plus own
synthesised whoosh / sub-boom punches.  NO music, beeps, alarms, horns or electronic sounds.
python3 crow_audio.py [vo=path] [vo_at=s]"""
import os, sys, math, random
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
sys.path.insert(0, '/home/user/projectcrow/scripts'); sys.path.insert(0, '/home/user/projectcoal/scripts')
from crow_edl import EDL, ST, EN, TOTAL_S, t_of, AT, W
R = '/home/user/projectcrow'
SR = 48000; FPS = 30
T = TOTAL_S; N = int(T * SR)
rng = np.random.default_rng(23); rnd = random.Random(23)
ARGS = dict(a.split('=', 1) if '=' in a else (a, True) for a in sys.argv[1:])
exec(open('/home/user/project13/scripts/audio_parts.py').read())
_src = open('/home/user/projectks/scripts/ksaudio.py').read()
exec(_src[_src.index('def n_(sec)'):_src.index('# ------------------------------------------------------------------ build tracks')])
_k = open('/home/user/projectkbc/scripts/kbc_audio.py').read()
exec(_k[_k.index('def sub_boom('):_k.index('\namb, fx = Track(), Track()')])
_t = open('/home/user/projecttanker/scripts/tanker_audio.py').read()
exec(_t[_t.index('def nrm(x)'):_t.index('def gurgle(')])
exec(_t[_t.index('def murmur('):_t.index('\namb, fx = Track(), Track()')])


def conveyor(dur, rate=7.0):
    """Belt motor rumble + soft roller rattle (mechanical, broadband; no pitched tone)."""
    n = n_(dur); tt = np.arange(n) / SR
    x = lp(brown(dur), 140) + 0.35 * bp(noise(dur), 180, 700)
    rat = (0.6 + 0.4 * np.abs(np.sin(np.pi * rate * tt))) ** 2
    x += 0.25 * bp(noise(dur), 800, 3000) * rat
    x *= np.minimum(1, np.minimum(tt / 0.3, (dur - tt) / 0.3))
    return nrm(x)


def bag_thud(heavy=1.0):
    y = impact_low(70 + 30 * (1 - heavy), 0.4) * heavy
    c = cloth(0.12, 1800); y[:len(c)] += c * 0.35
    return nrm(y)


def flap(k=4):
    """Rubber/lead curtain strips slapping past a bag."""
    y = np.zeros(n_(0.5))
    for i in range(k):
        m = n_(0.06); c = bp(noise(0.06), 250, 2200) * np.exp(-np.arange(m) / (0.012 * SR))
        j = n_(0.05 + 0.07 * i + rnd.uniform(0, 0.02)); y[j:j + m] += c * rnd.uniform(0.5, 1.0)
    return nrm(y)


def slam():
    """Fist on a mushroom button: thick desk thud + plastic knock (noise only)."""
    y = np.concatenate([impact_low(60, 0.6), np.zeros(n_(0.4))])
    k = bp(noise(0.05), 600, 4000) * env(n_(0.05), 0.0005, 0.01, 6); y[:len(k)] += k * 0.8
    s = sub_boom(0.9, 70, 30); y[:len(s)] += s * 0.7
    return nrm(y)


def shimmer(dur):
    """Airy hologram bed: slowly sweeping band noise (no tones)."""
    n = n_(dur); tt = np.arange(n) / SR
    nz = noise(dur); x = np.zeros(n); seg = n_(0.05)
    for i in range(0, n, seg):
        c = 2500 + 1500 * math.sin(2 * math.pi * 0.4 * i / SR)
        x[i:i + seg] = bp(nz[max(0, i - 3000):i + seg], c, c * 1.8)[-len(x[i:i + seg]):]
    x *= np.minimum(1, np.minimum(tt / 0.6, (dur - tt) / 0.6))
    return nrm(x)


def punch(t, g=1.0, whoosh_in=True):
    if whoosh_in:
        fx.add(t - 0.28, whoosh(0.32, 200, 4000), 0.10 * g)
    fx.add(t, sub_boom(1.1, 85, 34), 0.30 * g)
    fx.add(t, hit_pop(), 0.05 * g)


def env_t(x, a=0.15, b=0.15):
    n = len(x); t = np.arange(n) / SR
    return x * np.clip(np.minimum(t / max(a, 1e-3), (n / SR - t) / max(b, 1e-3)), 0, 1)


def rumble(dur):
    x = lp(brown(dur), 110) + 0.30 * bp(noise(dur), 120, 480) + 0.05 * bp(noise(dur), 1200, 3800)
    return nrm(x)


def clack(g=1.0):
    """One wheel over a rail joint: short dull iron knock."""
    y = impact_low(95, 0.22); m = n_(0.05)
    k = bp(noise(0.05), 350, 2300) * np.exp(-np.arange(m) / (0.007 * SR)); y[:m] += 0.7 * k
    return nrm(y) * g


def rolling(tr, t0, t1, v0, v1, g=0.2, pan=0.0, a=0.15, b=0.15, clg=1.0):
    """Moving train: rumble bed + two-axle clacks whose spacing follows the speed (m/s); fades in/out."""
    d = t1 - t0
    tr.add(t0, env_t(rumble(d), a, b), g, pan)
    x = 0.0; t = 0.0; nxt = 0.0
    while t < d:
        v = v0 + (v1 - v0) * t / d
        if x >= nxt:
            f = min(1, (t + 0.02) / max(a, 1e-3), (d - t) / max(b, 1e-3))
            tr.add(t0 + t, clack(), g * 0.75 * f * clg, pan); tr.add(t0 + t + 2.9 / max(4, v), clack(0.8), g * 0.6 * f * clg, pan); nxt += 11.0
        x += v * 0.01; t += 0.01


def windy(dur):
    n = n_(dur); t = np.arange(n) / SR
    return env_t(nrm(bp(noise(dur), 180, 900)) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.35 * t + 1)), 0.2, 0.2)


def clang(dur=1.6):
    """Heavy iron coupling giving way: dense inharmonic ring under a noisy crack (struck metal, not a tone)."""
    n = n_(dur); t = np.arange(n) / SR; y = np.zeros(n); r_ = random.Random(3)
    for _ in range(34):
        f = r_.uniform(240, 4200); y += r_.uniform(0.3, 1.0) * np.sin(2 * np.pi * f * t + r_.uniform(0, 6.28)) * np.exp(-t * r_.uniform(4, 16) * (0.6 + f / 2500))
    y = nrm(y); c = bp(noise(dur), 500, 7000) * np.exp(-t / 0.018); b_ = impact_low(48, 0.9)
    y = 0.55 * y + 0.8 * nrm(c); y[:len(b_)] += b_[:n]
    return nrm(y)


def chain_drop(k=9):
    y = np.zeros(n_(0.9))
    for i in range(k):
        m = n_(0.09); t = np.arange(m) / SR; f = rnd.uniform(1400, 3600)
        c = (np.sin(2 * np.pi * f * t) * 0.4 + bp(noise(0.09), 900, 6000)) * np.exp(-t / 0.012)
        j = n_(rnd.uniform(0, 0.75)); y[j:j + m] += c * rnd.uniform(0.3, 1)
    return nrm(y)


def flapping(dur, hz=1.5):
    y = np.zeros(n_(dur + 0.3)); t = 0.0
    while t < dur:
        c = cloth(0.16, 1500); j = n_(t); c = c[:len(y) - j]; y[j:j + len(c)] += c * rnd.uniform(0.6, 1); t += 1 / (2 * hz) * rnd.uniform(0.85, 1.15)
    return nrm(y)


def es(name, t0=0.0, d=None, a=0.004, b=0.04, rate=1.0):
    """slice of a licensed recording, mono, normalised; rate>1 = faster and higher"""
    x, sr = sf.read(R + '/audio/es/%s.wav' % name); x = x.mean(1) if x.ndim > 1 else x
    x = x[int(t0 * sr):int((t0 + d) * sr)] if d else x[int(t0 * sr):]
    if rate != 1.0:
        x = np.interp(np.arange(0, len(x) - 1, rate), np.arange(len(x)), x)
    return env_t(x / (np.abs(x).max() + 1e-9), a, b)


amb, fx = Track(), Track()
A_, B_ = ST, EN
CAW = [(2.28, 0.75), (3.25, 0.75), (6.53, 0.80), (7.39, 0.80)]
def caw(t, k=0, g=0.4, pan=0.0, rate=1.0):
    fx.add(t, es('caw', *CAW[k % 4], b=0.12, rate=rate), g, pan)
def coin_in(t, g=0.5, k=0):                                     # one coin falling inside a wooden box
    fx.add(t, es('coinbox', (15.02, 10.10, 7.02, 4.57)[k % 4], 0.55, b=0.15), g)
def nuts(t, g=0.35, d=0.7, at=3.92):
    fx.add(t, es('peanuts', at, d, b=0.15), g)
def pk(t, g=0.3, at=3.31):
    fx.add(t, es('peck', at, 0.13, b=0.05), g)
def wing(t, d, at=4.0, g=0.35, pan=0.0):
    fx.add(t, es('wings', at, d, a=0.05, b=0.15), g, pan)
# rooftop bed (not under the lab shot)
amb.add(0, es('roof', 30, A_['K14'] + 0.1, a=0.01, b=0.2), 0.16); amb.add(A_['K15'] - 0.1, es('roof', 60, B_['K15'] - A_['K15'] + 0.1, a=0.1, b=0.02), 0.16); amb.add(0, windy(T), 0.018)
# K1 hook: coin into the slot
caw(0.0, 2, 0.26); fx.add(0, sub_boom(1.0, 82, 34), 0.26); c0 = t_of('K1', 22); fx.add(c0, es('cointable', 0.02, 0.10, b=0.05), 0.28); coin_in(c0 + 0.10, 0.62, 0)
# K2 peanuts out, snatch
fx.add(A_['K2'] - 0.18, whoosh(0.24, 300, 3500), 0.07); nuts(A_['K2'], 0.42, 0.75); pk(t_of('K2', 25), 0.30); wing(t_of('K2', 38), 0.4, 2.05, 0.10)
# K3/K4 free peanuts, landing
fx.add(A_['K3'] - 0.2, whoosh(0.26, 250, 3000), 0.07); fx.add(A_['K3'], sub_boom(0.9, 80, 36), 0.18); nuts(A_['K3'] + 0.10, 0.40, 1.2, 3.12); wing(A_['K4'], 0.55, 4.0, 0.42, -0.2); pk(t_of('K4', 12), 0.20, 1.24); pk(t_of('K4', 24), 0.28); nuts(t_of('K4', 25), 0.12, 0.3, 4.62)
# K5 lid slams, coins rain
SHUT = t_of('K5', 16); fx.add(SHUT - 0.35, whoosh(0.36, 180, 2600), 0.10); fx.add(SHUT, es('lid', 0.0, 0.6), 0.60); fx.add(SHUT, impact_low(62, 0.7), 0.24)
for i in range(7):
    t = t_of('K5', 22 + i * 4.6) + 0.28; fx.add(t, es('cointable', (0.02, 1.96, 2.22, 4.36, 4.80)[i % 5], 0.22, b=0.10), 0.26 + 0.02 * (i % 3), rnd.uniform(-0.3, 0.3))
fx.add(t_of('K5', 34), es('coinswood', 0.25, 0.8, b=0.4), 0.14)
# K6 accidental push
pk(t_of('K6', 19), 0.34); fx.add(t_of('K6', 20), es('cointable', 5.10, 0.25, b=0.1), 0.18); fx.add(A_['K6B'] - 0.1, whoosh(0.18, 250, 2500), 0.06); fx.add(t_of('K6B', 11), es('cointable', 1.96, 0.25, b=0.1), 0.24); coin_in(t_of('K6B', 21), 0.62, 1); fx.add(t_of('K6B', 21), stamp_thud(), 0.14)
# K7 mechanism
fx.add(A_['K7'] - 0.2, whoosh(0.26, 200, 3000), 0.08); pk(t_of('K7', 12), 0.40, 0.95); coin_in(t_of('K7', 24), 0.42, 2); nuts(t_of('K7', 17), 0.48, 1.0)
# K8 it understands
fx.add(A_['K8'], sub_boom(1.2, 78, 32), 0.26); fx.add(t_of('K8', 31), whoosh(0.14, 500, 3500), 0.05); caw(t_of('K8', 55), 0, 0.24)
# quick replay: coin in, peanut out
fx.add(A_['K1B'] - 0.1, whoosh(0.16, 400, 4000), 0.06); fx.add(t_of('K1B', 22), es('cointable', 0.02, 0.10, b=0.05), 0.24); coin_in(t_of('K1B', 25), 0.55, 3)
fx.add(A_['K2B'] - 0.1, whoosh(0.16, 400, 4000), 0.06); pk(t_of('K2B', 25), 0.30); nuts(t_of('K2B', 26), 0.20, 0.35, 4.62)
# K9 street find
fx.add(A_['K9'] - 0.2, whoosh(0.26, 250, 3000), 0.08); pk(t_of('K9', 9), 0.12, 1.55); pk(t_of('K9', 20), 0.14, 1.24); pk(t_of('K9', 35), 0.28); fx.add(t_of('K9', 36), es('cointable', 1.96, 0.25, b=0.1), 0.34); fx.add(t_of('K9', 36), hit_pop(), 0.04)
# K10 flight
wing(A_['K10'] - 0.05, 1.55, 4.0, 0.46); amb.add(A_['K10'], windy(1.5), 0.10); fx.add(A_['K10'] - 0.15, whoosh(0.35, 150, 2500), 0.12)
# K11 gang
fx.add(A_['K11'], sub_boom(1.4, 72, 28), 0.32); fx.add(A_['K11'], es('flock', 17.0, B_['K11'] - A_['K11'], a=0.02, b=0.25), 0.46); fx.add(t_of('K11', 11), stamp_thud(), 0.18); wing(A_['K11'] + 0.2, 1.0, 6.2, 0.14, 0.4)
# K12 newspaper goes in
pt = t_of('K12', 17); fx.add(pt - 0.25, es('tear', 13.44, 0.25, b=0.1), 0.18); fx.add(pt, whoosh(0.22, 400, 4000), 0.07); fx.add(pt + 0.12, es('lid', 0.18, 0.3), 0.16)
# K13 lid opens, shock
fx.add(A_['K13'], whoosh(0.35, 200, 2800), 0.12); fx.add(A_['K13'] + 0.05, chair_creak(), 0.10); fx.add(t_of('K13', 11), es('tear', 14.45, 0.4, b=0.2), 0.24); S = t_of('K13', 16); fx.add(S, sub_boom(1.6, 70, 26), 0.42); fx.add(S, impact_low(46, 1.1), 0.26); caw(S + 0.55, 3, 0.26, 0.4)
# K14 study: quiet room, real paper tear in time with the pull, posting, reward
amb.add(A_['K14'], env_t(nrm(lp(brown(B_['K14'] - A_['K14'] + 0.1), 220)), 0.1, 0.2), 0.035); fx.add(A_['K14'], sub_boom(1.2, 76, 32), 0.24)
fx.add(t_of('K14', 12), es('tear', 7.95, 1.35, a=0.02, b=0.15), 0.46); [pk(t_of('K14', f), 0.12, 1.24) for f in (63, 70, 77)]
fx.add(t_of('K14', 88), es('tear', 13.44, 0.22, b=0.08), 0.20); fx.add(t_of('K14', 92), stamp_thud(), 0.16); nuts(t_of('K14', 100), 0.28, 0.45, 4.22)
# K14 tear replay under 'khud phaada'
fx.add(A_['K14B'], es('tear', 8.05, 0.85, a=0.01, b=0.15), 0.42); fx.add(A_['K14B'], sub_boom(0.8, 80, 36), 0.16)
# K15 face to face, back to the hook
fx.add(A_['K15'], sub_boom(1.2, 80, 32), 0.28); fx.add(t_of('K15', 15), whoosh(0.14, 500, 3500), 0.05); fx.add(t_of('K15', 38), whoosh(0.14, 500, 3500), 0.05); caw(AT[21] + 0.62, 1, 0.22); fx.add(B_['K15'] - 0.6, riser(0.6), 0.06)

vo = Track()
VOP = ARGS.get('vo')
if VOP:
    v = load(VOP)
    if v.ndim > 1:
        v = v.mean(1)
    vo.add(float(ARGS.get('vo_at', 0.0)), v, 1.0)
    dk = np.zeros(N); a_ = lp(np.abs(np.concatenate([vo.L[int(0.09 * SR):], np.zeros(int(0.09 * SR))])), 6)      # duck slightly ahead of the word
    a_ = np.maximum(a_, 0); dk[:len(a_)] = a_[:N]
    dk = np.clip(dk / (dk.max() + 1e-9) * 3, 0, 1)
    for tr_ in (amb, fx):
        tr_.L[:N] *= 1 - 0.6 * dk[:len(tr_.L[:N])]; tr_.R[:N] *= 1 - 0.6 * dk[:len(tr_.R[:N])]
mix = amb.st()[:N] * 1.3 + fx.st()[:N] * 0.8
if len(mix) < N:
    mix = np.concatenate([mix, np.zeros((N - len(mix), 2))])
if VOP:
    mix = mix + vo.st()[:N] * 2.4
fade = np.minimum(1, np.minimum(np.arange(len(mix)) / (0.005 * SR), (len(mix) - np.arange(len(mix))) / (0.04 * SR)))[:, None]
mix *= fade; mix /= max(1e-9, np.abs(mix).max() / 0.89)
os.makedirs(R + '/audio/stems', exist_ok=True)
sf.write(R + '/audio/crow_mix_raw.wav', mix, SR)
for nm, tr_ in (('amb', amb), ('fx', fx), ('vo', vo)):
    sf.write(R + '/audio/stems/%s.wav' % nm, tr_.st(), SR)
print('mix %.2f s' % (len(mix) / SR))
