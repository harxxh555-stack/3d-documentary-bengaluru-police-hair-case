"""PM car video soundtrack (48 kHz stereo): SFX ONLY + the user's VO. Every sound is synthesized from physical models
(whistle, footsteps, V12 engine, AK-47 shots with outdoor echo, bullet impacts on armour, laminated-glass hits, blast,
debris, tyre burst, gas hiss, door-seal thunk, airflow, street ambience). No samples, no music, no electronic beeps/typing."""
import os, sys, math, random
import numpy as np, soundfile as sf
from scipy.signal import resample_poly, butter, sosfilt
R = '/home/user/projectpm'
SR = 48000; FPS = 30
EDL = [('S1', 0.0, 3.5), ('S2', 3.5, 7.1), ('S3', 7.1, 9.2), ('S4', 9.2, 11.4), ('S5', 11.4, 12.667), ('S6', 12.667, 17.9),
       ('S7', 17.9, 23.2), ('S8', 23.2, 28.4), ('S9', 28.4, 33.6), ('F3', 33.6, 34.5), ('F7', 34.5, 35.4), ('F9', 35.4, 36.2), ('S10', 36.2, 40.333)]
T = EDL[-1][2]; N = int(T * SR)
ST = {k: a for k, a, b in EDL}
def t_of(shot, f=1):
    return ST[shot] + (f - 1) / FPS
rng = np.random.default_rng(7); rnd = random.Random(7)
ARGS = dict(a.split('=', 1) if '=' in a else (a, True) for a in sys.argv[1:])
exec(open('/home/user/project13/scripts/audio_parts.py').read())
_src = open('/home/user/projectks/scripts/ksaudio.py').read()
exec(_src[_src.index('def n_(sec)'):_src.index('# ------------------------------------------------------------------ build tracks')])


# ---------------------------------------------------------------- new physical-model sounds
def whistle(notes, gap=0.03):
    """human lip whistle: narrow-band breathy tone with glides, vibrato and air noise. notes: [(hz, sec)]"""
    dur = sum(d for _, d in notes) + 0.2; n = n_(dur); tt = np.arange(n) / SR
    f = np.zeros(n); a = np.zeros(n); t = 0.0
    for i, (hz, d) in enumerate(notes):
        i0, i1 = n_(t), n_(t + d)
        f[i0:i1] = hz
        seg = np.ones(i1 - i0); k = min(len(seg) // 3, n_(0.035))
        seg[:k] = np.linspace(0.25, 1, k); seg[-k:] = np.linspace(1, 0.35, k)
        a[i0:i1] = seg * (0.85 + 0.15 * rnd.random())
        t += d
    f[n_(t):] = notes[-1][0]
    f = lp(f, 22)                                         # glides between notes (lips move, not steps)
    f *= 1 + 0.006 * np.sin(2 * np.pi * 5.3 * tt) + 0.002 * rng.standard_normal(n).cumsum() / np.sqrt(np.arange(1, n + 1))
    a = lp(a, 40)
    ph = 2 * np.pi * np.cumsum(f) / SR
    tone = np.sin(ph) + 0.08 * np.sin(2 * ph)
    # air: noise band-passed around the pitch, amplitude-locked to the tone
    air = np.zeros(n)
    for j in range(0, n, n_(0.05)):
        seg = noise(0.06)[:min(n_(0.06), n - j)]
        fc = max(400, f[j]); seg = bp(seg, fc * 0.85, fc * 1.18)
        w = np.hanning(len(seg)); air[j:j + len(seg)] += seg * w
    breath = bp(noise(dur), 2500, 9000) * 0.05
    x = (tone * 0.75 + norm(air) * 0.35 + breath) * a
    return norm(x)


def gunshot(dist=6.0, dry=1.0):
    """AK-47 round: supersonic crack + muzzle blast body + low thump + slap echoes off the buildings"""
    n = n_(1.4); x = np.zeros(n)
    crack = hp(noise(0.006), 1500) * env(n_(0.006), 0.0002, 0.004, 3) * 1.6
    body = bp(noise(0.25), 120, 4000) * env(n_(0.25), 0.0008, 0.06, 5)
    thump = lp(noise(0.18), 180) * env(n_(0.18), 0.002, 0.07, 3) * 2.2
    x[:len(crack)] += crack; x[:len(body)] += body; x[:len(thump)] += norm(thump) * 0.8
    tail = lp(noise(1.2), 2200) * env(n_(1.2), 0.01, 0.45, 2.5) * 0.18
    x[n_(0.02):n_(0.02) + len(tail)] += tail
    for d, g in ((0.11, 0.35), (0.19, 0.22), (0.33, 0.14), (0.52, 0.08)):
        e = lp(np.concatenate([np.zeros(n_(d)), x[:n - n_(d)]]), 2500)
        x = x + e * g
    return norm(x) * dry


def armour_hit():
    """bullet on armoured panel: hard clank + short inharmonic ring of thick steel + spray of grit (no whine/beep)"""
    n = n_(0.6); tt = np.arange(n) / SR; x = np.zeros(n)
    x[:n_(0.004)] += noise(0.004) * 2.0
    ring = np.zeros(n)
    for fr, g, dk in ((1870, 1.0, 0.035), (2930, 0.6, 0.025), (4410, 0.4, 0.018), (980, 0.5, 0.05)):
        ring += np.sin(2 * np.pi * fr * (1 + 0.02 * rnd.uniform(-1, 1)) * tt + rnd.random() * 6) * np.exp(-tt / dk) * g
    x += ring * 0.35 + bp(noise(0.6), 2000, 8000) * np.exp(-tt / 0.03) * 0.8
    x += impact_low(140, 0.6)[:n] * 0.6
    return norm(x)


def glass_hit():
    """round into laminated armour glass: sharp crack + crunchy fracture spreading (no shatter/fall)"""
    n = n_(0.9); tt = np.arange(n) / SR; x = np.zeros(n)
    x[:n_(0.003)] += noise(0.003) * 2.5
    cr = np.zeros(n)
    for k in range(60):
        p = n_(rnd.expovariate(1 / 0.07)); 
        if p >= n - 400: continue
        c = hp(noise(0.004), 2500) * rnd.uniform(0.2, 1.0) * math.exp(-p / SR / 0.15)
        cr[p:p + len(c)] += c
    x += cr * 0.9 + impact_low(90, 0.9)[:n] * 0.9 + bp(noise(0.9), 600, 3000) * np.exp(-tt / 0.05) * 0.5
    return norm(x)


def blast(dur=4.5):
    """large outdoor explosion: N-wave crack, huge low boom, rumble and roll-off echoes"""
    n = n_(dur); tt = np.arange(n) / SR; x = np.zeros(n)
    x[:n_(0.01)] += hp(noise(0.01), 800) * 3.0
    boom = lp(noise(dur), 120) * np.exp(-tt / 0.6) * 6
    rumble = lp(brown(dur), 300) * np.exp(-tt / 1.4) * 1.2
    mid = bp(noise(dur), 200, 2500) * np.exp(-tt / 0.25) * 1.5
    x += norm(boom) * 1.0 + norm(rumble) * 0.6 + norm(mid) * 0.5
    x += impact_low(28, dur)[:n] * 1.2
    for d, g in ((0.25, 0.3), (0.55, 0.2), (0.9, 0.12), (1.4, 0.07)):
        e = lp(np.concatenate([np.zeros(n_(d)), x[:n - n_(d)]]), 900); x = x + e * g
    return norm(np.tanh(x * 1.6))


def tyre_burst():
    n = n_(1.6); tt = np.arange(n) / SR; x = np.zeros(n)
    pop = bp(noise(0.12), 80, 5000) * env(n_(0.12), 0.0005, 0.03, 4)
    x[:len(pop)] += pop * 1.5; x += impact_low(70, 1.6)[:n] * 0.8
    hiss = bp(noise(1.6), 1500, 9000) * np.exp(-tt / 0.5) * 0.5
    x += hiss
    return norm(x)


def runflat_rumble(dur):
    """flat tyre slapping/rumbling on the run-flat insert"""
    n = n_(dur); tt = np.arange(n) / SR
    rate = 9.0
    slap = (0.5 + 0.5 * np.sin(2 * np.pi * rate * tt)) ** 6
    x = lp(noise(dur), 400) * (0.5 + slap) + bp(noise(dur), 300, 1200) * slap * 0.4
    return norm(x)


def clink(f=2600):
    n = n_(0.35); tt = np.arange(n) / SR
    x = sum(np.sin(2 * np.pi * f * k * tt) * np.exp(-tt / (0.06 / k)) / k for k in (1, 2.76, 5.4))
    x += noise(0.35) * np.exp(-tt / 0.004)
    return norm(x)


def gas_hiss(dur):
    n = n_(dur); tt = np.arange(n) / SR
    x = bp(noise(dur), 2500, 11000) * (0.7 + 0.3 * lp(rng.standard_normal(n), 3) * 4)
    return norm(x * np.minimum(1, tt / 0.08))


def seal_thunk():
    """door/vent seals pulling shut: soft rubber-damped thunk + short pneumatic exhale"""
    x = np.zeros(n_(1.0))
    th = impact_low(65, 0.5) * 1.0; x[:len(th)] += th
    ps = bp(noise(0.6), 800, 5000) * env(n_(0.6), 0.02, 0.3, 2) * 0.35
    x[n_(0.05):n_(0.05) + len(ps)] += ps
    return norm(x)


def airflow(dur):
    n = n_(dur); tt = np.arange(n) / SR
    return norm(bp(noise(dur), 300, 2500) * np.minimum(1, tt / 0.6) * (0.85 + 0.15 * np.sin(2 * np.pi * 0.4 * tt)))


# ---------------------------------------------------------------- build tracks
amb, fx = Track(), Track()
amb.add(0, ambience_street(T), 0.05); amb.add(0, birds(T), 0.03, 0.2)

# S1: casual stroll + whistling (stops before "toh kya hoga?")
# user-supplied humming clip (replaces the synthesized whistle); stops dead before "toh kya hoga?"
hm = load(R + '/assets/hum/hum_raw.wav')
if hm.ndim > 1:
    hm = hm.mean(1)
hm = hp(hm, 90)[n_(0.13):]
cut = n_(2.08 - 0.10); hm = hm[:cut]; hm[-n_(0.03):] *= np.linspace(1, 0, n_(0.03))
HUM = norm(hm)
steps(fx, 0.15, 3.45, rate=1.42, gain=0.16, pan=-0.05)
fx.add(2.15, cloth(0.3), 0.08)
# S2: V12 idle
e2 = engine(3.6, 700, 760); fx.add(t_of('S2'), e2 * np.interp(np.arange(len(e2)) / SR, [0, 0.4, 3.2, 3.6], [0, 1, 1, 0.6]), 0.07)
fx.add(t_of('S2') - 0.25, whoosh(0.6, 150, 2000), 0.10)
# S3: car rolls in + light brake, then gunfire
e3 = engine(1.2, 1400, 800); fx.add(t_of('S3'), e3 * np.linspace(1, 0.3, len(e3)), 0.10)
fx.add(t_of('S3', 22), tyres(0.5) * np.linspace(1, 0, n_(0.5)), 0.08)
shots = [(t_of('S3', f), -0.35, 'a1') for f in range(37, 65, 3)] + [(t_of('S3', f), 0.3, 'a2') for f in range(38, 65, 3)]
shots += [(t_of('S4', f) - 2 / FPS, -0.2, 'w') for f in (3, 14, 25)] + [(t_of('S4', f) - 3 / FPS, -0.2, 'b') for f in (8, 19, 31, 40, 50)]
for t, pan, kind in shots:
    fx.add(t, gunshot(), 0.55 if kind != 'b' else 0.35, pan)
for f in range(37, 65, 3):
    fx.add(t_of('S3', f + 3), armour_hit(), 0.22, 0.2)
for f in range(38, 65, 3):
    fx.add(t_of('S3', f + 3), armour_hit(), 0.18, 0.1)
for f in (3, 14, 25):
    fx.add(t_of('S4', f), glass_hit(), 0.65, 0.05)
for f in (8, 19, 31, 40, 50):
    fx.add(t_of('S4', f + 3), armour_hit(), 0.35, 0.1)
# S5: inside the cabin - the world goes muffled and quiet
for t in (t_of('S5', 6), t_of('S5', 20)):
    fx.add(t, lp(gunshot(), 350), 0.25)
amb.add(t_of('S5'), room_tone(1.3, ac=True), 0.05)
# S6: X-ray door - the round stops in the steel; layers slide apart
fx.add(t_of('S6', 4), whoosh(0.25, 1200, 6000), 0.12)
fx.add(t_of('S6', 9), armour_hit(), 0.6); fx.add(t_of('S6', 9), impact_low(55, 1.5), 0.4)
for f in (30, 44, 58, 72, 104):
    fx.add(t_of('S6', f), whoosh(0.6, 120, 1500), 0.14)
    fx.add(t_of('S6', f + 17), impact_low(120, 0.3), 0.12)
# S7: the blast
FB = t_of('S7', 39)
fx.add(FB - 0.3, whoosh(0.3, 200, 3000)[::-1], 0.05)
fx.add(FB, blast(4.5), 1.0)
fx.add(FB + 0.15, debris(2.0, 60), 0.35, 0.2)
fx.add(FB + 0.05, armour_hit(), 0.25); fx.add(FB + 0.3, chair_creak(), 0.15)     # suspension complaint as it rocks
fx.add(FB + 0.8, debris(1.5, 25), 0.18, -0.3)
# S8: driving, spikes, burst, run-flat
e8 = engine(5.2, 1800, 2100); fx.add(t_of('S8'), e8, 0.13)
fx.add(t_of('S8'), tyres(5.2), 0.10)
TB = t_of('S8', 48)
fx.add(TB, tyre_burst(), 0.75, 0.1)
rf = runflat_rumble(28.4 - TB); fx.add(TB + 0.1, rf * np.minimum(1, np.arange(len(rf)) / SR / 0.3), 0.10)
fx.add(TB + 0.05, debris(0.8, 14) * 0.6, 0.15)
# S9: gas
for k, f in enumerate((12, 13)):
    fx.add(t_of('S9', f), clink(2400 + 300 * k), 0.25, -0.3 + 0.6 * k)
    fx.add(t_of('S9', f) + 0.18, clink(2000 + 300 * k), 0.12, -0.3 + 0.6 * k)
gh = gas_hiss(5.0); fx.add(t_of('S9', 12), gh * np.interp(np.arange(len(gh)) / SR, [0, 0.2, 3.5, 5.0], [0, 1, 0.7, 0.3]), 0.14)
fx.add(t_of('S9', 78), seal_thunk(), 0.5)
fx.add(t_of('S9', 100), airflow(2.4), 0.06)
# flash recap: Goli / Bomb / Gas
for t, k in ((t_of('F3'), 'g'), (t_of('F7'), 'b'), (t_of('F9'), 's')):
    fx.add(t - 0.12, whoosh(0.25, 300, 5000), 0.12)
    if k == 'g':
        for j in range(4):
            fx.add(t + j * 0.1, gunshot(), 0.42, -0.2 + 0.13 * j)
    elif k == 'b':
        fx.add(t, blast(2.0), 0.6)
    else:
        fx.add(t, gas_hiss(0.8), 0.18)
# S10: "Sab fail" - V12 pulls away
e10 = engine(4.2, 900, 3200); fx.add(t_of('S10'), e10 * np.interp(np.arange(len(e10)) / SR, [0, 0.3, 2.5, 4.13], [0.3, 1.0, 0.8, 0.35]), 0.16)
fx.add(t_of('S10'), tyres(4.1) * np.linspace(1, 0.2, n_(4.1)), 0.08)
fx.add(t_of('S10') + 1.2, whoosh(1.4, 100, 1200), 0.12)

vo = Track()
VOP = ARGS.get('vo', R + '/audio/vo/vo_v1.wav')
v = load(VOP); vo.add(0.0, v, 1.0)
dk = np.zeros(N); a_ = lp(np.abs(v), 4)[:N]; dk[:len(a_)] = a_
dk = np.clip(dk / (dk.max() + 1e-9) * 3, 0, 1)
for tr_ in (amb, fx):
    tr_.L *= 1 - 0.45 * dk[:len(tr_.L)]; tr_.R *= 1 - 0.45 * dk[:len(tr_.R)]
hum = Track(); hum.add(0.10, HUM, 0.42, 0.0)
mix = amb.st()[:N] + fx.st()[:N] * 0.9 + hum.st()[:N] + vo.st()[:N] * 1.0
fade = np.minimum(1, np.minimum(np.arange(len(mix)) / (0.01 * SR), (len(mix) - np.arange(len(mix))) / (0.25 * SR)))[:, None]
mix *= fade; mix /= max(1e-9, np.abs(mix).max() / 0.89)
sf.write(R + '/audio/pm_mix_raw.wav', mix, SR)
for nm, tr_ in (('amb', amb), ('fx', fx), ('vo', vo)):
    sf.write(R + '/audio/stems/%s.wav' % nm, tr_.st(), SR)
print('mix %.2f s' % (len(mix) / SR))
