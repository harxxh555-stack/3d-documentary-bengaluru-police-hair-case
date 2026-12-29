"""Airport X-ray TIP reel soundtrack (48 kHz stereo). Original synthesized SFX only:
terminal room tone + crowd murmur + footsteps, conveyor belt rumble and roller rattle, bag thuds, rubber curtain flaps,
the button SLAM (physical thud), whoosh / sub-boom punches on every cut-hit, air shimmer for the hologram,
heartbeat under the stats and the real-gun moment, stamp thuds on cards.
NO music, NO beeps, NO alarms/sirens, NO typing / notification / electronic sounds.
python3 xray_audio.py [vo=path] [vo_at=s]"""
import os, sys, math, random
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
sys.path.insert(0, '/home/user/projectxray/scripts'); sys.path.insert(0, '/home/user/projectcoal/scripts')
from xray_edl import EDL, ST, EN, TOTAL_S, t_of, W
R = '/home/user/projectxray'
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


amb, fx = Track(), Track()
# ---------- terminal bed
amb.add(0, room_tone(T, ac=False), 0.10)
amb.add(0, murmur(T) * 0.9, 0.035)
steps(amb, 0.3, T - 1.0, rate=1.3, gain=0.025, pan=-0.4)
# ---------- HOOK 0-4.7: gun on screen, SLAM, shock, wide
punch(0.0, 1.1, whoosh_in=False)
fx.add(0.05, riser(1.25), 0.06)
fx.add(t_of('X2', 12), slam(), 0.55)                       # X2 renders from scene frame 6; slam = scene f17
fx.add(t_of('X2', 12), sub_boom(1.6, 70, 26), 0.35)
fx.add(ST['X3'], whoosh(0.3, 300, 3500), 0.08)
fx.add(ST['X3'] + 0.25, heartbeat(5, 120), 0.20)
fx.add(ST['X4'], sub_boom(1.0, 80, 34), 0.25)
# ---------- 4.7 glitch nahi: reverse-whoosh into a punch
fx.add(W(4.7) - 0.5, riser(0.5), 0.08); punch(W(4.7), 1.0, whoosh_in=False)
fx.add(W(5.55), hit_pop(), 0.05)
# ---------- 6.9-10.1 bag on belt -> tunnel -> screen
amb.add(ST['X5'] - 0.1, conveyor(ST['X8'] - ST['X5'] + 0.2), 0.20)
fx.add(ST['X5'] + 0.05, bag_thud(0.8), 0.18)
fx.add(ST['X6'], whoosh(0.4, 150, 2500), 0.08)
fx.add(t_of('X6', 9), flap(5), 0.20)                        # X6 renders from scene frame 15; flap at scene f22
fx.add(ST['X7'], whoosh(0.3, 300, 3000), 0.06)
# ---------- 10.1-15.6 hologram + the red icon flies in
punch(W(10.1), 0.9)
amb.add(ST['X8'], shimmer(EN['X9'] - ST['X8']), 0.05)
for k in range(6):
    fx.add(ST['X8'] + 0.15 + 0.22 * k, hit_pop(0.12), 0.025, rnd.uniform(-0.5, 0.5))
fx.add(ST['X9'], whoosh(0.5, 200, 4000), 0.10)
fx.add(t_of('X9', 41) - 0.35, whoosh(0.45, 100, 2000), 0.12)    # X9 renders from scene f10; icon lands ~scene f51-62
fx.add(t_of('X9', 53), impact_low(55, 1.0), 0.32)
fx.add(t_of('X9', 53), sub_boom(1.2, 80, 30), 0.25)
# ---------- 15.6-18.5 TIP card
punch(W(15.6), 1.0)
fx.add(W(15.6) + 1.0, stamp_thud(), 0.22)
# ---------- 18.5-21 officer presses (physical button)
fx.add(ST['X11'], whoosh(0.3, 300, 3000), 0.06)
fx.add(ST['X11'] + 0.8, chair_creak(), 0.08)
fx.add(t_of('X11', 40), slam() * 0.7, 0.40)
# ---------- 21-23.6 TEST pass, 23.6-26.3 MISS logged, 26.3 training
punch(W(21.0), 0.7); fx.add(W(21.0), stamp_thud(), 0.25)
punch(W(23.6), 0.9); fx.add(W(23.6), stamp_thud(), 0.30)
fx.add(W(23.95), pen_scratch(1.2), 0.07)
fx.add(W(26.3) - 0.25, whoosh(0.3, 250, 3500), 0.08); fx.add(W(26.35), stamp_thud(), 0.24)
# ---------- 28.7 queue: crowd up
fx.add(ST['X15'] - 0.25, whoosh(0.35, 200, 3000), 0.09)
amb.add(ST['X15'], murmur(EN['X15'] - ST['X15']), 0.08)
steps(fx, ST['X15'], EN['X15'], rate=2.4, gain=0.07, pan=0.2)
fx.add(W(28.75), sub_boom(0.9, 80, 40), 0.18)
# ---------- 30.4-35.4 stats over bags racing
punch(W(30.4), 0.9)
amb.add(ST['X17'], conveyor(EN['X17'] - ST['X17'], rate=11), 0.22)
for k in range(12):
    tt_ = ST['X17'] + (1 + k * 7 - 10 + 3) / FPS
    if ST['X17'] < tt_ < EN['X17']:
        fx.add(tt_, bag_thud(rnd.uniform(0.5, 0.9)), 0.07, rnd.uniform(-0.3, 0.3))
for k in range(10):
    fx.add(ST['X17'] + (4 + k * 7) / FPS, flap(3), 0.05, 0.25)
fx.add(W(32.3), whoosh(0.35, 300, 4000), 0.08); fx.add(W(32.3), sub_boom(1.0, 80, 36), 0.22)
fx.add(W(33.9), whoosh(0.4, 200, 3500), 0.10); fx.add(W(33.9), impact_low(48, 1.4), 0.40)
fx.add(W(33.9), sub_boom(1.8, 70, 26), 0.32)
# ---------- 35.4 yawn (quiet beat)
fx.add(ST['X14'] + 0.3, chair_creak(), 0.07)
# ---------- 37.4-40.6 prevalence grid: heartbeat, reveal thud on the missed tile
punch(W(37.4), 0.8, whoosh_in=True)
fx.add(ST['GRID'] + 0.1, heartbeat(5, 90), 0.22)
fx.add(ST['GRID'] + (EN['GRID'] - ST['GRID']) * 0.62, impact_low(50, 1.2), 0.35)
fx.add(ST['GRID'] + (EN['GRID'] - ST['GRID']) * 0.62, stamp_thud(), 0.2)
# ---------- 40.6 alert, 43.1 the REAL gun
fx.add(ST['X20'] - 0.25, whoosh(0.35, 250, 3500), 0.08)
amb.add(ST['X20'], drone(EN['X21'] - ST['X20'] + 0.4), 0.10)
fx.add(ST['X21'] + 0.1, heartbeat(4, 100), 0.20)
punch(t_of('X21', 52), 1.25)
fx.add(t_of('X21', 52), impact_low(42, 1.8), 0.45)
# ---------- 45.8 relief, bag rolls to the passenger
fx.add(ST['X22'] - 0.25, whoosh(0.35, 300, 3000), 0.07)
fx.add(ST['X22'] + 0.05, conveyor(1.0, rate=14) * 0.6, 0.12)
fx.add(t_of('X22', 30), bag_thud(0.5), 0.10)
# ---------- END
punch(W(48.3), 1.0)
fx.add(W(48.3) + 0.6, hit_pop(), 0.05)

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
fade = np.minimum(1, np.minimum(np.arange(len(mix)) / (0.005 * SR), (len(mix) - np.arange(len(mix))) / (0.3 * SR)))[:, None]
mix *= fade; mix /= max(1e-9, np.abs(mix).max() / 0.89)
os.makedirs(R + '/audio/stems', exist_ok=True)
sf.write(R + '/audio/xray_mix_raw.wav', mix, SR)
for nm, tr_ in (('amb', amb), ('fx', fx), ('vo', vo)):
    sf.write(R + '/audio/stems/%s.wav' % nm, tr_.st(), SR)
print('mix %.2f s' % (len(mix) / SR))
