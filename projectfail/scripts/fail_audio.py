"""PAHAAD PAR BRAKE FAIL reel soundtrack: licensed recordings (Epidemic Sound) plus own synthesised whoosh / low thud.
NO music, beeps, alarms, horns or electronic sounds.   python3 chain_audio.py [vo=path]"""
import os, sys, math, random
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
sys.path.insert(0, '/home/user/projectfail/scripts'); sys.path.insert(0, '/home/user/projectcoal/scripts')
from fail_edl import EDL, ST, EN, TOTAL_S, WT
def t_of(sh, f=1): return ST[sh] + (f - 1) / 30
R = '/home/user/projectfail'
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
def ped(t, g=0.5, which=1.38):
    fx.add(t - 0.03, es('pedal', which, 0.40, a=0.002, b=0.15), g); fx.add(t, impact_low(70, 0.35), g * 0.35)
W = WT
def road(shot0, shot1, at, g, rate=1.0, a=0.05, b=0.06):      # inside the car, moving
    t0, t1 = A_[shot0], B_[shot1]; amb.add(t0 - 0.02, es('cabin', at, (t1 - t0 + 0.05) * rate, a=a, b=b, rate=rate), g)
def wind(shot0, shot1, at, g):
    t0, t1 = A_[shot0], B_[shot1]; amb.add(t0 - 0.03, es('wind', at, t1 - t0 + 0.06, a=0.04, b=0.08), g)
def click(t, g=0.3, at=1.40, d=0.16): fx.add(t, es('handbrake', at, d, a=0.002, b=0.05), g)
# hook: both cars plunge, dead pedal, handbrake, spin
wind('H1', 'H1', 14.0, 0.26); amb.add(A_['H1'], es('passby', 2.75, 0.85, a=0.01, b=0.15), 0.34); road('H2', 'H3', 20.0, 0.16); k = t_of('H2', 7.4); fx.add(k - 0.2, whoosh(0.22, 250, 2600), 0.07); ped(k, 0.55); thud(k, 0.36); k = t_of('H2', 20.5); ped(k, 0.60, 4.2); thud(k, 0.26)
fx.add(t_of('H3', 3), cloth(0.30, 1500), 0.08); k = t_of('H3', 20); fx.add(k - 0.04, es('handbrake', 1.35, 0.75, a=0.004, b=0.15), 0.66); thud(k + 0.08, 0.30)
fx.add(A_['H4'] - 0.06, es('skid', 0.75, 1.20, a=0.03, b=0.25), 0.52); fx.add(A_['H4'], es('spinout', 0.6, 1.10, a=0.05, b=0.25), 0.30); fx.add(t_of('H4', 10), whoosh(0.5, 180, 2600), 0.10)
# the GLS: calm pass, short clean stop
amb.add(A_['M1'] - 0.04, es('passby', 2.45, 1.55, a=0.08, b=0.12), 0.46); cut('M1', 0.07); wind('M1', 'M2', 30.0, 0.12); fx.add(A_['M2'] - 0.05, es('stop', 1.72, 1.0, a=0.05, b=0.35), 0.34); thud(t_of('M2', 17), 0.30)
# why: lever, cable, rear wheels lock
cut('R1', 0.08); amb.add(A_['R1'], rumble(B_['R1'] - A_['R1']), 0.07); k = W['hb2'] + 0.10; fx.add(k, es('handbrake', 1.35, 0.75, a=0.004, b=0.15), 0.55); fx.add(k + 0.25, whoosh(0.75, 200, 1900), 0.12); k = W['pichhle']; fx.add(k, es('gears', 2.70, 0.55, a=0.01, b=0.2), 0.34); thud(k, 0.34)
fx.add(A_['R2'] + 0.10, es('skid', 1.2, 0.62, a=0.02, b=0.10), 0.52); road('D2', 'D2', 60.0, 0.20); fx.add(A_['D2'], es('spinout', 2.0, 1.05, a=0.03, b=0.10), 0.34); fx.add(A_['D2'] + 0.15, whoosh(0.7, 180, 2400), 0.12); fx.add(t_of('D2', 3), es('gasp', 1.75, 0.6, a=0.02, b=0.2), 0.09)
fx.add(A_['R3'] - 0.03, es('skid', 2.4, 0.62, a=0.03, b=0.15), 0.40); k = t_of('R3', 16); thud(k, 0.36); fx.add(k - 0.1, es('rocks', 0.4, 0.95, a=0.04, b=0.30), 0.40); wind('R3', 'R3', 40.0, 0.14)
# Maybach cabin: quiet, one button, computer, four wheels
amb.add(A_['B1'], es('cabin', 90.0, B_['B2'] - A_['B1'], a=0.10, b=0.08), 0.07); fx.add(t_of('B1', 8), cloth(0.6, 1300), 0.06); fx.add(t_of('B1', 47), es('button', 0.0, 0.25, a=0.001, b=0.05), 0.24); k = t_of('B2', 4); fx.add(k, es('button', 0.0, 0.35, a=0.001, b=0.05), 0.55); thud(k, 0.24)
cut('B3', 0.09); fx.add(t_of('B3', 5), whoosh(0.5, 220, 2200), 0.12); amb.add(A_['B3'], rumble(B_['B3'] - A_['B3']), 0.07); k = W['chaaron']; [fx.add(k + 0.05 * i, impact_low(85 - 5 * i, 0.4), 0.17, p) for i, p in enumerate((-.4, .4, -.4, .4))]; thud(k, 0.36); fx.add(k, es('stop', 1.95, 0.85, a=0.05, b=0.3), 0.18)
# your car: pump, pressure, gears
road('D1', 'P1', 30.0, 0.15); thud(A_['D1'], 0.22); fx.add(W['toh'], es('gasp', 0.75, 0.5, a=0.02, b=0.15), 0.07)
for i in range(4):
    k = t_of('P1', 0.8 + 14.1 * (i + 0.36)); ped(k, 0.52 + 0.03 * i, (1.38, 4.30, 7.38, 10.02)[i])
cut('P2', 0.08); fx.add(t_of('P2', 3), whoosh(0.40, 200, 1500), 0.09); k = t_of('P2', 19); thud(k, 0.32); fx.add(k, es('leather', 0.2, 0.5, a=0.02, b=0.15), 0.13)
eng_ = lambda s0, s1, at, g: amb.add(A_[s0] - 0.02, es('downshift', at, B_[s1] - A_[s0] + 0.05, a=0.05, b=0.08), g)
eng_('G1', 'G1', 8.0, 0.18); fx.add(t_of('G1', 8), es('gear', 4.72, 0.5, a=0.004, b=0.1), 0.46); fx.add(t_of('G1', 22), es('gear', 1.42, 0.5, a=0.004, b=0.1), 0.50); fx.add(A_['G2'] - 0.02, es('gears', 2.60, 0.85, a=0.02, b=0.2), 0.36); thud(t_of('G2', 6), 0.22); eng_('G3', 'G3', 10.5, 0.30); cut('G3', 0.05)
# slowly: single ratchet clicks, a soft roll to a stop
road('S1', 'S1', 50.0, 0.11); [click(t_of('S1', 8.5 + i * 9), 0.46, (1.40, 4.10, 8.00)[i], 0.22) for i in range(3)]; amb.add(A_['S2'], rumble(B_['S2'] - A_['S2']), 0.07); [click(t_of('S2', f), 0.42, q, 0.22) for f, q in ((5, 5.90), (16, 10.60))]; fx.add(t_of('S2', 8), es('stop', 2.3, 0.75, a=0.15, b=0.35), 0.13)
# key off: engine dies; stone-heavy wheel
amb.add(A_['K1'] - 0.02, es('key', 15.2, 1.25, a=0.03, b=0.2), 0.36); fx.add(t_of('K1', 13), es('button', 0.0, 0.3, a=0.001, b=0.05), 0.40); thud(t_of('K1', 15), 0.22); wind('K2', 'K2', 20.0, 0.14); fx.add(A_['K2'] + 0.08, es('leather', 5.9, 1.25, a=0.03, b=0.2), 0.36); fx.add(t_of('K2', 6), es('leather', 9.0, 0.9, a=0.05, b=0.2), 0.20)
# question, save, back to the hook
road('E1', 'E4', 100.0, 0.10); fx.add(t_of('E1', 6), cloth(0.35, 1500), 0.08); fx.add(t_of('E1', 14), whoosh(0.24, 300, 2400), 0.08); fx.add(t_of('E2', 4), cloth(0.3, 1500), 0.06); thud(A_['E4'], 0.22); wind('E3', 'E3', 45.0, 0.24); amb.add(A_['E3'] + 0.3, es('passby', 1.3, B_['E3'] - A_['E3'] - 0.3, a=0.5, b=0.05), 0.24); fx.add(B_['E3'] - 0.60, riser(0.60), 0.05)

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
sf.write(R + '/audio/fail_mix_raw.wav', mix, SR)
for nm, tr_ in (('amb', amb), ('fx', fx), ('vo', vo)):
    sf.write(R + '/audio/stems/%s.wav' % nm, tr_.st(), SR)
print('mix %.2f s' % (len(mix) / SR))
