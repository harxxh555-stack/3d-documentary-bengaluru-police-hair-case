"""GALAT PEDAL reel soundtrack: licensed recordings (Epidemic Sound) plus own synthesised whoosh / low thud.
NO music, beeps, alarms, horns or electronic sounds.   python3 chain_audio.py [vo=path]"""
import os, sys, math, random
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
sys.path.insert(0, '/home/user/projectpedal/scripts'); sys.path.insert(0, '/home/user/projectcoal/scripts')
from pedal_edl import EDL, ST, EN, TOTAL_S, t_of, AT, W
R = '/home/user/projectpedal'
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
def bed(name, shot0, shot1, at, g, a=0.05, b=0.06):
    t0, t1 = A_[shot0], B_[shot1]; amb.add(t0 - 0.03, es(name, at, t1 - t0 + 0.06, a=a, b=b), g)
def cut(shot, g=0.07): fx.add(A_[shot] - 0.20, whoosh(0.26, 220, 3000), g)
def thud(t, g=0.24): fx.add(t, sub_boom(1.0, 80, 33), g)
_c = es('cabin'); 
def eng(tr, shot0, shot1, at, g, rate=1.0, a=0.05, b=0.06):
    t0, t1 = A_[shot0], B_[shot1]; tr.add(t0 - 0.02, es('cabin', at, (t1 - t0 + 0.05) * rate, a=a, b=b, rate=rate), g)
def ped(t, g=0.5, which=8.0):
    fx.add(t - 0.03, es('pedal', which, 0.45, a=0.002, b=0.15), g); fx.add(t, impact_low(70, 0.35), g * 0.35)
# hook: stamp, engine leaps
eng(amb, 'P1', 'P1', 2.0, 0.10, a=0.01); k = t_of('P1', 7); fx.add(k - 0.22, whoosh(0.24, 250, 2600), 0.07); ped(k, 0.62); thud(k, 0.34); fx.add(k + 0.05, es('cabin', 9.0, 0.6, a=0.08, b=0.12, rate=1.15), 0.28)
fx.add(A_['P2'] - 0.05, es('pull', 3.9, 1.65, a=0.03, b=0.30), 0.62); fx.add(t_of('P2', 15), es('passby', 18.1, 1.1, a=0.15, b=0.5), 0.36); fx.add(t_of('P2', 14) - 0.1, whoosh(0.4, 200, 3200), 0.12); thud(t_of('P2', 17), 0.20)
# driver, drop to his feet, reveal
eng(amb, 'P3', 'P4', 11.5, 0.14); thud(A_['P3'], 0.26); cut('P3', 0.05); fx.add(A_['P4'] + 0.12, whoosh(0.62, 180, 3600), 0.15); k = W(5.55); thud(k, 0.36); fx.add(k, es('pedal', 4.4 / 2 - 0.02, 0.4, b=0.15), 0.22); eng(amb, 'P5', 'P5', 14.0, 0.13)
# the hurried foot
eng(amb, 'P6', 'P7', 4.0, 0.10); fx.add(t_of('P6', 4), cloth(0.35, 1500), 0.10); fx.add(t_of('P6', 12), whoosh(0.35, 250, 2000), 0.07); fx.add(t_of('P6', 38), cloth(0.40, 1700), 0.09); k = t_of('P7', 11); fx.add(k - 0.2, whoosh(0.2, 300, 2500), 0.06); ped(k, 0.58); thud(k, 0.30); fx.add(k + 0.03, es('cabin', 8.5, B_['P7'] - k, a=0.10, b=0.08, rate=1.1), 0.20)
# inside the body: heartbeat, rushing signal, press
amb.add(A_['P8'] - 0.05, es('heart', 1.0, B_['P8'] - A_['P8'] + 0.1, a=0.05, b=0.12), 0.30); cut('P8', 0.09); fx.add(t_of('P8', 26), whoosh(0.85, 160, 1900), 0.15); k = t_of('P8', 50); ped(k, 0.40); thud(k, 0.30)
# wheelspin, scream, floor it, needle, windscreen
fx.add(A_['P9'] - 0.02, es('pull', 4.1, 1.05, a=0.02, b=0.15), 0.62); cut('P9', 0.06); eng(fx, 'P10', 'P10', 13.0, 0.30, 1.12); thud(A_['P10'], 0.22); k = t_of('P11', 8); ped(k, 0.66); thud(k, 0.42); eng(fx, 'P11', 'P11', 14.0, 0.28, 1.12, b=0.02); eng(fx, 'P12', 'P13', 15.5, 0.24, 1.18, a=0.02, b=0.03); cut('P12', 0.08); amb.add(A_['P13'], windy(B_['P13'] - A_['P13']), 0.16); fx.add(t_of('P13', 8), whoosh(0.30, 200, 3000), 0.16); fx.add(t_of('P13', 17), whoosh(0.28, 200, 3000), 0.12)
# time slows
thud(A_['P14'], 0.34); amb.add(A_['P14'], es('heart', 1.0, B_['P14'] - A_['P14'] + 0.05, a=0.02, b=0.15), 0.28); eng(amb, 'P15', 'P15', 5.0, 0.11); fx.add(t_of('P15', 7), cloth(0.25, 1500), 0.05)
# the untouched brake
amb.add(A_['P16'] - 0.03, es('spin', 17.5, (B_['P16'] - A_['P16'] + 0.06) * 1.4, a=0.05, b=0.08, rate=1.4), 0.24); cut('P16', 0.08); fx.add(t_of('P16', 12), whoosh(0.7, 200, 2200), 0.08); thud(W(22.32), 0.30)
fx.add(A_['P17'] - 0.05, es('pull', 5.0, 1.5, a=0.05, b=0.25), 0.40); fx.add(t_of('P17', 8), es('skid', 0.9, 0.6, a=0.05, b=0.2), 0.10); fx.add(t_of('P17', 24), es('skid', 0.9, 0.6, a=0.05, b=0.2), 0.09)
# lift, find, press
k = W(25.90); eng(amb, 'P18', 'P18', 5.0, 0.08); fx.add(k, es('pedal', 0.0, 0.4, a=0.002, b=0.15), 0.40); fx.add(k + 0.02, whoosh(0.30, 300, 2400), 0.10); eng(amb, 'P19', 'P19', 3.0, 0.07); fx.add(t_of('P19', 4), cloth(0.45, 1600), 0.10); fx.add(W(27.35), es('pedal', 2.0, 0.35, b=0.15), 0.26); k = W(28.12) + 0.10; ped(k, 0.56, 4.5); thud(k, 0.30)
k = t_of('P20', 3); fx.add(k, impact_low(60, 0.6), 0.34); fx.add(k, es('squeak', 0.0, 0.42, a=0.01, b=0.12), 0.20); fx.add(k + 0.02, es('skid', 0.10, 1.05, a=0.03, b=0.35), 0.50); k = t_of('P21', 13); thud(k, 0.34); fx.add(k, cloth(0.25, 900), 0.10); amb.add(A_['P21'], es('street', 40, B_['P21'] - A_['P21'] + 0.05, a=0.15, b=0.1), 0.26)
# question, relief, back to the hook
amb.add(A_['P22'], es('street', 60, B_['P23'] - A_['P22'] + 0.05, a=0.08, b=0.1), 0.14); cut('P22', 0.06); k = W(31.25); fx.add(k, whoosh(0.24, 300, 2400), 0.08); fx.add(t_of('P23', 2), es('breath', 0.4, 1.0, a=0.05, b=0.3), 0.10); eng(amb, 'P24', 'P24', 1.0, 0.10); fx.add(t_of('P24', 8), cloth(0.40, 1500), 0.08); fx.add(B_['P24'] - 0.65, riser(0.65), 0.06)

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
sf.write(R + '/audio/pedal_mix_raw.wav', mix, SR)
for nm, tr_ in (('amb', amb), ('fx', fx), ('vo', vo)):
    sf.write(R + '/audio/stems/%s.wav' % nm, tr_.st(), SR)
print('mix %.2f s' % (len(mix) / SR))
