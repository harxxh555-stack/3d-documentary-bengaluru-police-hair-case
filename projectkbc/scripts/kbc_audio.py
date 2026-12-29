"""KBC tax reality soundtrack (48 kHz stereo). Original synthesized SFX only, styled after the reference's sound design:
sub-bass BOOM on every number reveal, whooshes on cuts, cheer/applause on the win, low tension drone + heartbeat under
the tax maths. NO music, NO beeps, NO typing/notification/electronic sounds. VO slot: python3 kbc_audio.py [vo=path] [vo_at=s]"""
import os, sys, math, random
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
sys.path.insert(0, '/home/user/projectkbc/scripts')
from kbc_edl import EDL, ST, TOTAL_S, t_of
R = '/home/user/projectkbc'
SR = 48000; FPS = 30
T = TOTAL_S; N = int(T * SR)
rng = np.random.default_rng(21); rnd = random.Random(21)
ARGS = dict(a.split('=', 1) if '=' in a else (a, True) for a in sys.argv[1:])
exec(open('/home/user/project13/scripts/audio_parts.py').read())
_src = open('/home/user/projectks/scripts/ksaudio.py').read()
exec(_src[_src.index('def n_(sec)'):_src.index('# ------------------------------------------------------------------ build tracks')])
_a = open('/home/user/projectatm/scripts/atm_audio.py').read()
exec(_a[_a.index('def latch('):_a.index('amb, fx = Track(), Track()')])


def sub_boom(dur=1.6, f0=90, f1=34):
    """cinematic sub drop: pitch-falling sine + body thump + soft noise tail"""
    n = n_(dur); tt = np.arange(n) / SR
    f = f1 + (f0 - f1) * np.exp(-tt * 7)
    ph = 2 * np.pi * np.cumsum(f) / SR
    body = np.sin(ph) * np.exp(-tt * 2.2)
    thump = lp(noise(dur), 160) * np.exp(-tt * 30) * 3
    tail = lp(noise(dur), 400) * np.exp(-tt * 4) * 0.25
    x = body + thump + tail
    x = np.tanh(x * 1.6)
    return x / np.abs(x).max()


def hit_pop(dur=0.18):
    """bright transient on text pop-ups: filtered noise snap (no tone)"""
    n = n_(dur); x = bp(noise(dur), 1500, 9000) * env(n, 0.0005, 0.03, 6)
    return x / np.abs(x).max()


def riser(dur=1.2):
    n = n_(dur); tt = np.arange(n) / SR
    x = np.zeros(n); seg = n_(0.02)
    nz = noise(dur)
    for i in range(0, n, seg):
        u = i / n; lo = 300 + 4000 * u ** 2
        x[i:i + seg] = bp(nz[max(0, i - 2000):i + seg], lo, lo * 2.2)[-len(x[i:i + seg]):]
    x *= (tt / dur) ** 2
    return x / np.abs(x).max()


def clap():
    d = 0.06; n = n_(d)
    x = bp(noise(d), 900 + rnd.uniform(-300, 500), 3500) * env(n, 0.0004, 0.012, 5)
    return x


def applause(dur, density=55):
    out = np.zeros(n_(dur)); n = len(out)
    for _ in range(int(dur * density * 10)):
        i = rnd.randint(0, n - n_(0.07)); c = clap() * rnd.uniform(0.2, 1.0)
        out[i:i + len(c)] += c
    tt = np.arange(n) / SR
    out *= np.minimum(1, np.minimum(tt / 0.25, (dur - tt) / 0.9))
    return out / np.abs(out).max()


def crowd_cheer(dur):
    """crowd 'yeah/woo': many band-passed noise voices with slow vowel glides"""
    n = n_(dur); tt = np.arange(n) / SR; out = np.zeros(n)
    for v in range(26):
        f = rnd.uniform(350, 1100); w = rnd.uniform(0.5, 0.9)
        nz = noise(dur)
        y = bp(nz, f * w, f * (1.6 + 0.3 * rnd.random()))
        am = 0.5 + 0.5 * np.sin(2 * np.pi * rnd.uniform(0.4, 1.4) * tt + rnd.random() * 6)
        out += y * am
    out *= np.minimum(1, np.minimum(tt / 0.15, (dur - tt) / 1.0))
    return out / np.abs(out).max()


def popper():
    d = 0.5; n = n_(d)
    x = lp(noise(d), 2500) * env(n, 0.0003, 0.02, 6) * 2 + paper(0.5)[:n] * 0.5 * np.linspace(1, 0, n)
    return x / np.abs(x).max()


def scratch(dur=0.45):
    """tape-stop / record-scratch style: noise through a falling resonant band"""
    n = n_(dur); tt = np.arange(n) / SR
    x = np.zeros(n); nz = noise(dur); seg = n_(0.01)
    for i in range(0, n, seg):
        u = i / n; fc = 2600 * (1 - u) ** 1.5 + 150
        x[i:i + seg] = bp(nz[max(0, i - 1500):i + seg], fc * 0.7, fc * 1.3)[-len(x[i:i + seg]):]
    x *= np.sin(np.pi * tt / dur) ** 0.5
    return x / np.abs(x).max()


def heartbeat(beats, bpm=70):
    per = 60 / bpm; out = np.zeros(n_(beats * per + 0.5))
    for k in range(beats):
        for off, g in ((0, 1.0), (0.22, 0.7)):
            b = sub_boom(0.35, 70, 40) * g
            i = n_(k * per + off); out[i:i + len(b)] += b
    return out / np.abs(out).max()


def drone(dur):
    n = n_(dur); tt = np.arange(n) / SR
    x = lp(brown(dur), 120) * (1 + 0.2 * np.sin(2 * np.pi * 0.15 * tt))
    x += 0.4 * bp(noise(dur), 200, 600) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.07 * tt))
    x *= np.minimum(1, np.minimum(tt / 1.5, (dur - tt) / 1.5))
    return x / np.abs(x).max()


def bundle_thud():
    y = impact_low(110, 0.25); p = paper(0.15)
    y[:len(p)] += p * 0.5
    return y / np.abs(y).max()


def crowd_ooh(dur=1.4):
    n = n_(dur); tt = np.arange(n) / SR; out = np.zeros(n)
    for v in range(18):
        f = rnd.uniform(250, 520)
        y = bp(noise(dur), f, f * 1.5)
        out += y * (0.6 + 0.4 * np.sin(2 * np.pi * rnd.uniform(0.3, 0.8) * tt))
    out *= np.sin(np.pi * np.clip(tt / dur, 0, 1)) ** 0.7
    return out / np.abs(out).max()


def crowd_laugh(dur=1.8):
    n = n_(dur); tt = np.arange(n) / SR; out = np.zeros(n)
    for v in range(20):
        f = rnd.uniform(400, 900); rate = rnd.uniform(4.5, 6.5)
        y = bp(noise(dur), f, f * 1.7) * np.clip(np.sin(2 * np.pi * rate * tt + rnd.random() * 6), 0, 1) ** 2
        out += y * rnd.uniform(0.4, 1.0)
    out *= np.minimum(1, np.minimum(tt / 0.1, (dur - tt) / 0.8))
    return out / np.abs(out).max()


amb, fx = Track(), Track()
BOOM_G = 0.55
# ---- K1 win
amb.add(0, room_tone(T, ac=True), 0.035)
fx.add(0.0, riser(0.6)[n_(0.2):], 0.10)
fx.add(0.12, sub_boom(1.8), BOOM_G)
fx.add(0.15, crowd_cheer(4.8), 0.20)
fx.add(0.3, applause(4.7), 0.22, 0.1)
for t in (0.18, 0.32, 0.55):
    fx.add(t, popper(), 0.16, rnd.uniform(-0.5, 0.5))
# ---- freeze "par ruko"
fx.add(3.1, sub_boom(1.4, 80, 32), BOOM_G * 0.8)
fx.add(t_of('FRZ') - 0.3, scratch(0.45), 0.24)
fx.add(t_of('FRZ'), sub_boom(1.2, 70, 32), BOOM_G * 0.7)
fx.add(t_of('K2') - 0.2, whoosh(0.4, 300, 5000), 0.10)
# ---- K3 cash + 30% tax
fx.add(t_of('K3') - 0.25, whoosh(0.6, 200, 4000), 0.14)
fx.add(t_of('K3', 8), sub_boom(1.4), BOOM_G); fx.add(t_of('K3', 8), hit_pop(), 0.10)
fx.add(10.95, sub_boom(1.4, 80, 30), BOOM_G); fx.add(t_of('K3', 66), hit_pop(), 0.10)
amb.add(t_of('K3', 40), drone(t_of('K7') - t_of('K3', 40)), 0.10)
# ---- K4 TDS slides to the vault
for i in range(3):
    fx.add(t_of('K4', 18 + 4 * i), whoosh(1.4, 150, 2500), 0.10)
    fx.add(t_of('K4', 64 + 4 * i), bundle_thud(), 0.16)
fx.add(15.55, sub_boom(1.6), BOOM_G); fx.add(t_of('K4', 18), hit_pop(), 0.09)
fx.add(t_of('K4', 70), latch(150, 1400, 0.12), 0.20)
fx.add(19.4, sub_boom(1.2, 75, 34), BOOM_G * 0.8); fx.add(t_of('K4', 96), hit_pop(), 0.09)
# ---- K5 worried
fx.add(t_of('K5'), heartbeat(4, 72), 0.30)
fx.add(t_of('K5'), cloth(0.4), 0.06)
# ---- K6 surcharge + cess (shot at 24.0 s; VO: surcharge 24.15, 3 lakh 25.9, cess 27.08, 1.32 L 28.86, total 30.89, 34 L 31.92)
fx.add(t_of('K6', 6), sub_boom(1.2), BOOM_G); fx.add(t_of('K6', 8), hit_pop(), 0.09)
for i in range(3):
    fx.add(t_of('K6', 22 + 5 * i), whoosh(1.2, 200, 3000), 0.09); fx.add(t_of('K6', 62 + 5 * i), bundle_thud(), 0.14)
fx.add(t_of('K6', 92), sub_boom(1.2, 85, 34), BOOM_G); fx.add(t_of('K6', 92), hit_pop(), 0.09)
for i in range(2):
    fx.add(t_of('K6', 96 + 4 * i), whoosh(1.2, 200, 3000), 0.09); fx.add(t_of('K6', 136 + 4 * i), bundle_thud(), 0.14)
fx.add(t_of('K6', 200), heartbeat(3, 80), 0.22)
fx.add(t_of('K6', 230), riser(0.25), 0.08)
fx.add(t_of('K6', 237), sub_boom(2.0, 95, 30), BOOM_G * 1.1); fx.add(t_of('K6', 237), hit_pop(), 0.10)
# ---- K7 cheque -> credit (swap at f132 = "65 lakh 68 hazaar")
fx.add(t_of('K7') - 0.2, whoosh(0.5, 300, 5000), 0.12)
fx.add(t_of('K7', 4), sub_boom(1.0, 70, 36), BOOM_G * 0.6)
fx.add(t_of('K7', 124), riser(0.3), 0.08)
fx.add(t_of('K7', 132), sub_boom(1.8, 90, 30), BOOM_G); fx.add(t_of('K7', 132), hit_pop(), 0.10)
fx.add(t_of('K7', 140), crowd_ooh(1.6), 0.14)
# ---- K8 lakhpati ("65 lakh-pati" at 42.63)
fx.add(t_of('K8') - 0.2, whoosh(0.4, 300, 5000), 0.10)
fx.add(t_of('K8', 70), crowd_laugh(1.8), 0.13)
fx.add(t_of('K8', 70), sub_boom(0.9, 70, 40), BOOM_G * 0.5)
# ---- K9 seven crore (shot 44.3; "do crore sattar lakh" 50.23 = f178)
fx.add(t_of('K9') - 0.25, whoosh(0.6, 150, 4000), 0.14)
fx.add(t_of('K9', 6), sub_boom(1.6), BOOM_G); fx.add(t_of('K9', 6), hit_pop(), 0.10)
amb.add(t_of('K9', 60), drone(t_of('K10') - t_of('K9', 60) + 1), 0.10)
fx.add(t_of('K9', 96), heartbeat(4, 76), 0.20)
for i in range(9):
    fx.add(t_of('K9', 140 + 5 * i), whoosh(1.3, 150, 2500), 0.07); fx.add(t_of('K9', 180 + 5 * i), bundle_thud(), 0.11)
fx.add(t_of('K9', 178), sub_boom(2.0, 95, 28), BOOM_G * 1.1); fx.add(t_of('K9', 178), hit_pop(), 0.10)
# ---- K10 vault / "SARKAR!" at 56.31
fx.add(t_of('K10'), whoosh(2.2, 120, 2000), 0.12)
fx.add(56.25, sub_boom(2.0, 100, 28), BOOM_G * 1.2)
fx.add(56.5, crowd_laugh(2.4), 0.16)
fx.add(56.5, applause(2.5), 0.10)
# ---- K11 outro
fx.add(t_of('K11') - 0.2, whoosh(0.5, 300, 4000), 0.10)
amb.add(t_of('K11'), crowd_cheer(T - t_of('K11')) * 0.3, 0.06)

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
        tr_.L[:N] *= 1 - 0.40 * dk[:len(tr_.L[:N])]; tr_.R[:N] *= 1 - 0.40 * dk[:len(tr_.R[:N])]
mix = amb.st()[:N] * 1.3 + fx.st()[:N] * 0.75
if VOP:
    mix = mix + vo.st()[:N] * 1.5
if len(mix) < N:
    mix = np.vstack([mix, np.zeros((N - len(mix), 2))])
fade = np.minimum(1, np.minimum(np.arange(len(mix)) / (0.01 * SR), (len(mix) - np.arange(len(mix))) / (0.3 * SR)))[:, None]
mix *= fade; mix /= max(1e-9, np.abs(mix).max() / 0.89)
os.makedirs(R + '/audio/stems', exist_ok=True)
sf.write(R + '/audio/kbc_mix_raw.wav', mix, SR)
for nm, tr_ in (('amb', amb), ('fx', fx), ('vo', vo)):
    sf.write(R + '/audio/stems/%s.wav' % nm, tr_.st(), SR)
print('mix %.2f s' % (len(mix) / SR))
