"""Last-coach X reel soundtrack (48 kHz stereo). Original synthesized SFX only: rail rumble, wheel clacks, wind,
platform murmur, coupling clang, flag cloth, whoosh / sub-boom punches.  NO music, beeps, alarms, horns or electronic sounds.
python3 train_audio.py [vo=path] [vo_at=s]"""
import os, sys, math, random
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
sys.path.insert(0, '/home/user/projecttrain/scripts'); sys.path.insert(0, '/home/user/projectcoal/scripts')
from train_edl import EDL, ST, EN, TOTAL_S, t_of, W, SNAP, SEEN, GONE, SHOCK
R = '/home/user/projecttrain'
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


amb, fx = Track(), Track()
A_, B_ = ST, EN
# ---------- outdoors bed
amb.add(0, windy(T), 0.045)
# ---------- hook: train tearing away
rolling(amb, 0.0, B_['T1'] + 0.05, 9, 16, g=0.26, a=0.01, b=0.12)
fx.add(B_['T1'], impact_low(44, 1.3), 0.42); fx.add(B_['T1'], sub_boom(1.5, 72, 27), 0.34); fx.add(B_['T1'] + 0.15, flapping(1.0, 2.0), 0.13, -0.3)
punch(0.0, 1.15, whoosh_in=False); fx.add(0.0, impact_low(50, 0.9), 0.25)
fx.add(B_['T1'] - 0.5, riser(0.5), 0.07)
# ---------- X close
punch(A_['T2'], 0.9); fx.add(A_['T2B'] - 0.2, whoosh(0.28, 300, 4000), 0.09); fx.add(A_['T2B'], stamp_thud(), 0.24); rolling(amb, A_['T2'], B_['T2B'], 6, 6, g=0.09, a=0.3, b=0.3)
# ---------- station pass
punch(A_['T3'], 0.8); amb.add(A_['T3'], env_t(murmur(B_['T4'] - A_['T3']), 0.2, 0.4), 0.06)
rolling(amb, A_['T3'], SEEN, 15, 15, g=0.30, pan=0.2, a=0.05, b=0.25); fx.add(A_['T3'] + 0.1, flapping(1.0, 1.5), 0.09, -0.2); fx.add(A_['T3B'] - 0.18, whoosh(0.25, 300, 3500), 0.07)
rolling(amb, SEEN - 0.2, B_['T4'] + 0.1, 10, 6, g=0.16, pan=-0.1, a=0.05, b=0.9)
fx.add(SEEN - 0.15, whoosh(0.4, 150, 2500), 0.12); fx.add(SEEN, stamp_thud(), 0.30); fx.add(SEEN, sub_boom(1.0, 82, 36), 0.22); fx.add(SEEN + 0.25, stamp_thud(), 0.13)
# ---------- coupling strains, snaps
fx.add(A_['T5'] - 0.25, whoosh(0.3, 200, 3000), 0.08); rolling(amb, A_['T5'], SNAP, 14, 14, g=0.24, a=0.05, b=0.05); amb.add(A_['T5'], drone(SNAP - A_['T5'] + 0.1), 0.12)
fx.add(A_['T5'] + 0.15, chair_creak(), 0.13); fx.add(A_['T5'] + 0.6, chair_creak(), 0.16); fx.add(SNAP - 0.45, riser(0.45), 0.09)
fx.add(SNAP, clang(), 0.42); fx.add(SNAP, sub_boom(1.7, 72, 26), 0.40); fx.add(SNAP + 0.25, chain_drop(), 0.10); rolling(amb, SNAP + 0.1, B_['T5'], 5, 7, g=0.14, a=0.2, b=0.1)
# ---------- aerial split
punch(A_['T6'], 1.0); rolling(amb, A_['T6'], B_['T6'] + 0.2, 11, 18, g=0.18, pan=0.4, a=0.05, b=1.6); rolling(amb, A_['T6'], B_['T6'], 7, 1, g=0.13, pan=-0.45, a=0.05, b=1.2)
amb.add(A_['T6'], windy(B_['T6'] - A_['T6']), 0.12)
# ---------- no X
fx.add(A_['T7'] - 0.2, whoosh(0.3, 200, 3000), 0.07); rolling(amb, A_['T7'], GONE, 11, 11, g=0.28, pan=0.15, a=0.04, b=0.12); amb.add(A_['T7'], env_t(murmur(B_['T9'] - A_['T7']), 0.2, 0.3), 0.05)
fx.add(GONE, impact_low(42, 1.5), 0.45); fx.add(GONE, sub_boom(1.7, 68, 25), 0.38); fx.add(GONE, stamp_thud(), 0.25); rolling(amb, GONE + 0.15, B_['T7'], 8, 6, g=0.08, a=0.2, b=0.3)
fx.add(GONE + 0.3, heartbeat(2, 115), 0.22)
# ---------- red flag
fx.add(A_['T9'], heartbeat(1, 115), 0.18); punch(SHOCK, 1.1); fx.add(t_of('T9', 24), whoosh(0.35, 200, 2500), 0.12, -0.3); fx.add(t_of('T9', 27), flapping(B_['T9'] - t_of('T9', 27), 2.0), 0.14, -0.3)
# ---------- night, red lamp
punch(A_['T8'], 1.0); rolling(amb, A_['T8'], B_['T8'] + 0.1, 5, 7, g=0.13, a=0.05, b=0.2); amb.add(A_['T8'], env_t(drone(B_['T8B'] - A_['T8']), 0.3, 0.4), 0.08)
fx.add(A_['T8B'] - 0.2, whoosh(0.28, 200, 3000), 0.09); fx.add(A_['T8B'], impact_low(50, 0.9), 0.22); rolling(amb, A_['T8B'] + 0.3, B_['T8B'] + 0.1, 5, 14, g=0.18, a=0.6, b=0.5); fx.add(24.55, stamp_thud(), 0.18)
# ---------- closing look, straight back into the hook
punch(A_['T10'], 0.8); amb.add(A_['T10'], env_t(murmur(B_['T10'] - A_['T10']), 0.2, 0.05), 0.07); rolling(amb, A_['T10'], B_['T10'], 7, 12, g=0.20, a=0.1, b=0.03)
fx.add(B_['T10'] - 0.7, riser(0.7), 0.08)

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
mix = amb.st()[:N] * 1.3 + fx.st()[:N] * 0.8
if len(mix) < N:
    mix = np.concatenate([mix, np.zeros((N - len(mix), 2))])
if VOP:
    mix = mix + vo.st()[:N] * 1.5
fade = np.minimum(1, np.minimum(np.arange(len(mix)) / (0.005 * SR), (len(mix) - np.arange(len(mix))) / (0.04 * SR)))[:, None]
mix *= fade; mix /= max(1e-9, np.abs(mix).max() / 0.89)
os.makedirs(R + '/audio/stems', exist_ok=True)
sf.write(R + '/audio/train_mix_raw.wav', mix, SR)
for nm, tr_ in (('amb', amb), ('fx', fx), ('vo', vo)):
    sf.write(R + '/audio/stems/%s.wav' % nm, tr_.st(), SR)
print('mix %.2f s' % (len(mix) / SR))
