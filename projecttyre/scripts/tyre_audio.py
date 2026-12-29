"""TYRE BURST reel soundtrack: licensed recordings (Epidemic Sound) plus own synthesised whoosh / low thud.
NO music, beeps, alarms, horns or electronic sounds.   python3 chain_audio.py [vo=path]"""
import os, sys, math, random
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
sys.path.insert(0, '/home/user/projecttyre/scripts'); sys.path.insert(0, '/home/user/projectcoal/scripts')
from tyre_edl import EDL, ST, EN, TOTAL_S, WT
def t_of(sh, f=1): return ST[sh] + (f - 1) / 30
R = '/home/user/projecttyre'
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
def cut(shot, g=0.07): fx.add(A_[shot] - 0.20, whoosh(0.26, 220, 3000), g)
def thud(t, g=0.24): fx.add(t, sub_boom(1.0, 80, 33), g)
def ped(t, g=0.5, which=2.28):
    fx.add(t - 0.03, es('pedal', which, 0.32, a=0.002, b=0.12), g); fx.add(t, impact_low(70, 0.35), g * 0.35)
W = WT
def road(s0, s1, at, g, rate=1.0, a=0.05, b=0.06):      # inside the car on the highway
    t0, t1 = A_[s0], B_[s1]; amb.add(t0 - 0.02, es('cabin', at, (t1 - t0 + 0.05) * rate, a=a, b=b, rate=rate), g)
def flat_(s0, s1, at, g, rate=1.0, a=0.03, b=0.06):      # torn tyre slapping the road
    t0, t1 = A_[s0], B_[s1]; amb.add(t0 - 0.02, es('flat', at, (t1 - t0 + 0.05) * rate, a=a, b=b, rate=rate), g)
def air(t, d, g, at=0.0, a=0.01, b=0.2): fx.add(t, es('air', at, d, a=a, b=b), g)
def bang(t, g=1.0):      # the tyre bursting: sharp crack + deep body + escaping air + bits landing
    fx.add(t - 0.055, es('popx', 0.0, 0.9, a=0.001, b=0.3), 0.95 * g); fx.add(t - 0.20 / 0.62, es('pop', 0.0, 0.55, a=0.001, b=0.15, rate=0.62), 0.55 * g)
    fx.add(t, sub_boom(1.5, 92, 30), 0.62 * g); fx.add(t - 0.05, es('burst', 0.0, 0.95, a=0.002, b=0.45), 0.42 * g); fx.add(t + 0.18, es('debris', 0.5, 1.0, a=0.02, b=0.4), 0.20 * g)
# hook: tyre screaming at 100, bang, brake, spin
amb.add(0, es('passby', 5.2, 1.0, a=0.02, b=0.10), 0.34); road('A1', 'A1', 30.0, 0.20); fx.add(0.10, es('balloon', 9.38, 0.75, a=0.05, b=0.08, rate=0.55), 0.20); fx.add(t_of('A2', 3) - 0.55, riser(0.55), 0.05)
bang(t_of('A2', 3), 1.0); flat_('A2', 'A2', 2.0, 0.40, 1.25, a=0.15)
road('A3', 'A3', 40.0, 0.16); fx.add(t_of('A3', 2), cloth(0.25, 1500), 0.07); k = W['brake']; k = A_['A3'] + (round((k - A_['A3']) * 30) - 4 + 1) / 30; ped(k, 0.66, 18.63); thud(k, 0.40); fx.add(k + 0.04, es('skid', 0.10, 0.60, a=0.02, b=0.10), 0.34)
fx.add(A_['A4'] - 0.05, es('drift', 1.0, 1.25, a=0.03, b=0.25), 0.56); fx.add(A_['A4'] + 0.05, es('skid', 0.2, 0.95, a=0.05, b=0.25), 0.26); fx.add(t_of('A4', 6), whoosh(0.6, 170, 2400), 0.11)
# Maybach, normal car, same mistake
amb.add(A_['C1'] - 0.05, es('passby', 4.6, 1.48, a=0.06, b=0.10), 0.42); cut('C1', 0.07); amb.add(A_['C2'] - 0.03, es('passby', 6.4, 0.80, a=0.05, b=0.08), 0.30); cut('C2', 0.06)
fx.add(A_['C3'] - 0.04, es('skid', 0.0, 1.05, a=0.04, b=0.22), 0.46); fx.add(A_['C3'], es('drift', 1.6, 0.95, a=0.05, b=0.2), 0.22); thud(W['same'], 0.34)
# why: the flat side drags, the wheel is torn round, brake on top, gone
cut('W1', 0.08); flat_('W1', 'W1', 6.0, 0.36, 0.85); thud(W['taraf'], 0.24); fx.add(W['taraf'] - 0.05, whoosh(0.55, 180, 1700), 0.11)
road('W2', 'W2', 50.0, 0.18); fx.add(A_['W2'] + 0.06, es('wheel', 0.28, 0.55, a=0.004, b=0.15), 0.40); fx.add(t_of('W2', 4), whoosh(0.35, 250, 2400), 0.10); fx.add(t_of('W2', 3), es('gasp', 0.0, 0.45, a=0.01, b=0.1), 0.10)
flat_('W3', 'W3', 11.0, 0.24, 0.85); k = W['brake2'] - 0.06; ped(k, 0.42, 19.93); thud(k, 0.38); fx.add(k, es('skid', 0.15, 0.55, a=0.01, b=0.1), 0.30)
road('W4', 'W4', 60.0, 0.20); fx.add(A_['W4'], es('drift', 1.1, 1.15, a=0.03, b=0.10), 0.42); fx.add(A_['W4'] + 0.15, whoosh(0.75, 170, 2400), 0.13)
# calm: hold it, straighten, ease off, roll down
road('Q1', 'Q1', 70.0, 0.11); fx.add(t_of('Q1', 6), cloth(0.35, 1400), 0.06); road('S1', 'S2', 76.0, 0.12)
k = W['kaske']; fx.add(k - 0.04, es('wheel', 22.58, 0.45, a=0.003, b=0.12), 0.44); thud(k, 0.28); fx.add(W['dono'], es('wheel', 4.92, 0.35, a=0.003, b=0.1), 0.20)
flat_('S3', 'S3', 1.0, 0.26, 1.0); fx.add(A_['S3'], es('skid', 1.5, 0.75, a=0.05, b=0.35), 0.12); thud(W['seedhi'], 0.20)
road('F1', 'F2', 84.0, 0.11); fx.add(t_of('F1', 4), cloth(0.4, 1300), 0.05); fx.add(W['hatao'], es('pedal', 0.22, 0.35, a=0.01, b=0.15), 0.20); road('F3', 'F3', 90.0, 0.17, 0.92, b=0.25)
flat_('B1', 'B1', 14.0, 0.42, 0.72, b=0.15); fx.add(A_['B1'] - 0.02, whoosh(0.35, 220, 1800), 0.05); road('B2', 'B2', 96.0, 0.08); ped(W['halka'] - 0.08, 0.24, 8.30)
t0, t1 = A_['B3'], B_['B3']; amb.add(t0 - 0.02, es('flatstop', 27.0, t1 - t0 + 0.05, a=0.04, b=0.30), 0.34); thud(t1 - 0.12, 0.12)
# inside the tyre: over-filled, soft, hot, bang
cut('T1', 0.06); fx.add(A_['T1'] + 0.1, es('debris', 1.2, 0.9, a=0.05, b=0.4), 0.10); amb.add(A_['T1'], rumble(B_['T2'] - A_['T1']), 0.05); cut('T2', 0.07); air(A_['T2'] + 0.08, 0.95, 0.09, 1.1); fx.add(W['zyada'] - 0.05, es('balloon', 10.5, 0.5, a=0.02, b=0.1, rate=0.55), 0.16)
cut('T3', 0.07); k = W['kam']; thud(k + 0.08, 0.32); fx.add(k, es('balloon', 5.53, 0.35, a=0.01, b=0.1, rate=0.45), 0.20); air(k, 0.55, 0.05, 4.82)
flat_('T4', 'T4', 4.0, 0.22, 0.60, a=0.08); amb.add(A_['T4'], rumble(W['boom'] - A_['T4']), 0.09); fx.add(W['garam'], whoosh(0.9, 150, 1300), 0.09); fx.add(W['phir'] - 0.35, es('balloon', 9.38, 0.70, a=0.10, b=0.05, rate=0.5), 0.22); fx.add(W['boom'] - 0.70, riser(0.68), 0.07)
amb.add(A_['T5'] - 0.05, es('flat', 9.0, (W['boom'] - A_['T5'] + 0.05) * 0.6, a=0.05, b=0.03, rate=0.6), 0.22)
bang(W['boom'] + 0.02, 1.15)
# question, gauge, save, back to the hook
road('E1', 'E1', 100.0, 0.10); fx.add(t_of('E1', 2), whoosh(0.22, 300, 2400), 0.07); fx.add(t_of('E1', 2), cloth(0.25, 1500), 0.06); air(t_of('E2', 3), 0.32, 0.17, 0.0, 0.004, 0.12); fx.add(t_of('E2', 5), impact_low(110, 0.2), 0.12); amb.add(A_['E2'], es('passby', 9.0, 1.3, a=0.1, b=0.1), 0.05)
road('E3', 'E3', 110.0, 0.09); amb.add(A_['E4'], es('passby', 2.6, B_['E4'] - A_['E4'], a=0.25, b=0.02), 0.40); road('E4', 'E4', 28.1, 0.18, b=0.02); fx.add(B_['E4'] - 0.75, riser(0.75), 0.05)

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
sf.write(R + '/audio/tyre_mix_raw.wav', mix, SR)
for nm, tr_ in (('amb', amb), ('fx', fx), ('vo', vo)):
    sf.write(R + '/audio/stems/%s.wav' % nm, tr_.st(), SR)
print('mix %.2f s' % (len(mix) / SR))
