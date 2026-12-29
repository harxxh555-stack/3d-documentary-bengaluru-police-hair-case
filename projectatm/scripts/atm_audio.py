"""ATM explainer soundtrack (48 kHz stereo): the user's hum clip + physically-modelled SFX only (street, footsteps,
glass door, card slide, shutter, note riffle, cassette motor/rollers, latch clunks, whooshes, room tone, server fans).
NO music, NO beeps, NO typing/keypad sounds, NO notification or electronic sounds. VO slot left for the user's recording:
python3 atm_audio.py [vo=/path/vo.wav]"""
import os, sys, math, random
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
R = '/home/user/projectatm'
SR = 48000; FPS = 30
T = 49.7; N = int(T * SR)
rng = np.random.default_rng(11); rnd = random.Random(11)
ARGS = dict(a.split('=', 1) if '=' in a else (a, True) for a in sys.argv[1:])
exec(open('/home/user/project13/scripts/audio_parts.py').read())
_src = open('/home/user/projectks/scripts/ksaudio.py').read()
exec(_src[_src.index('def n_(sec)'):_src.index('# ------------------------------------------------------------------ build tracks')])
ST = {'H1': 0.0, 'H2': 3.0, 'H3': 4.9, 'FRZ': 5.8, 'X1': 9.1, 'X2': 13.3, 'X3': 16.5, 'X4': 21.85, 'X5': 26.5, 'X6': 30.5,
      'X7': 34.2, 'H5': 37.45 - 17 / FPS, 'H6': 39.95, 'H7': 44.45}
def t_of(shot, f=1):
    return ST[shot] + (f - 1) / FPS


# ---------------------------------------------------------------- extra physical sounds (noise-based, no tonal pings)
def latch(lo=300, hi=2500, dur=0.09):
    n = n_(dur)
    x = bp(noise(dur), lo, hi) * env(n, 0.0005, dur * 0.25, 5)
    return x / (np.abs(x).max() + 1e-9)


def riffle(dur=0.6, rate=22):
    """note stack flicking out: a burst of paper flicks"""
    out = np.zeros(n_(dur))
    t = 0.0
    while t < dur - 0.06:
        p = paper(0.05) * rnd.uniform(0.5, 1.0)
        i = n_(t); out[i:i + len(p)] += p[:len(out) - i]
        t += 1.0 / rate * rnd.uniform(0.7, 1.3)
    return out / (np.abs(out).max() + 1e-9)


def glass_door(dur=0.9):
    n = n_(dur); tt = np.arange(n) / SR
    roll = lp(noise(dur), 260) * (1 + 0.3 * np.sin(2 * np.pi * 23 * tt)) * np.hanning(n)
    x = roll / (np.abs(roll).max() + 1e-9) + 0.15 * bp(noise(dur), 2000, 6000) * np.hanning(n)
    return x / np.abs(x).max()


def shutter(dur=0.25):
    n = n_(dur)
    x = bp(noise(dur), 500, 4000) * np.hanning(n) * 0.6
    x[-n_(0.08):] += latch(200, 1800, 0.08) * 0.9
    return x / np.abs(x).max()


def rollers(dur):
    n = n_(dur); tt = np.arange(n) / SR
    x = lp(noise(dur), 900) * (1 + 0.4 * np.sin(2 * np.pi * 31 * tt)) + 0.4 * bp(noise(dur), 900, 2500)
    x *= np.minimum(1, np.minimum(tt / 0.08, (dur - tt) / 0.08))
    return x / np.abs(x).max()


def slurp(dur=0.45):
    """notes sucked back through the rollers: rising roll + paper drag"""
    n = n_(dur); tt = np.arange(n) / SR
    x = rollers(dur) * (tt / dur) ** 0.6 + 0.8 * riffle(dur, 40) + whoosh(dur, 300, 3000)[::-1] * 0.6
    return x / np.abs(x).max()


amb, fx = Track(), Track()
# ---------------- H1/H2 outside -> inside
amb.add(0, ambience_street(3.2) * np.interp(np.arange(n_(3.2)) / SR, [0, 2.4, 3.2], [1, 1, 0.25]), 0.07)
amb.add(0, birds(3.0), 0.025, 0.3)
amb.add(2.4, room_tone(T - 2.4, ac=True), 0.05)
steps(fx, 0.15, 2.85, rate=1.85, gain=0.15, pan=0.05)
fx.add(1.45, glass_door(0.9), 0.16, 0.25)
fx.add(1.2, cloth(0.35), 0.06)
hm = load('/home/user/projectpm/assets/hum/hum_raw.wav')
if hm.ndim > 1:
    hm = hm.mean(1)
hm = hp(hm, 90)[n_(0.13):]
cut = min(len(hm), n_(3.05)); hm = hm[:cut]; hm[-n_(0.04):] *= np.linspace(1, 0, n_(0.04))
HUM = norm(hm)
fx.add(t_of('H2', 10), latch(1500, 7000, 0.3) * np.hanning(n_(0.3)), 0.10)      # card into the slot
fx.add(t_of('H2', 10) + 0.28, latch(250, 2200), 0.12)
fx.add(t_of('H2', 22), cloth(0.5), 0.05)
# ---------------- H3 the bloom
fx.add(t_of('H3', 2), shutter(), 0.25)
fx.add(t_of('H3', 2), rollers(0.5), 0.10)
fx.add(t_of('H3', 3), riffle(0.75, 34), 0.22, 0.1)
fx.add(t_of('H3', 4), whoosh(0.9, 200, 2500), 0.08)
# ---------------- freeze
fx.add(t_of('FRZ') - 0.25, whoosh(0.25, 300, 6000)[::-1], 0.12)
fx.add(t_of('FRZ'), impact_low(60, 1.0), 0.35)
# ---------------- x-ray world
fx.add(t_of('X1') - 0.2, whoosh(0.7, 150, 4000), 0.16)
amb.add(t_of('X1'), fan_hum(t_of('H5') - t_of('X1')), 0.05)
for k, f in enumerate((9, 27, 45, 63, 78)):                 # parts light up: soft low thumps
    fx.add(t_of('X1', f), impact_low(90 + 10 * k, 0.25), 0.07)
fx.add(t_of('X2', 8), latch(1500, 7000, 0.35) * np.hanning(n_(0.35)), 0.10)  # card glides into the reader
fx.add(t_of('X2', 20), latch(250, 2000), 0.14)                               # pins clamp on the chip
fx.add(t_of('X2', 40), whoosh(0.5, 600, 5000), 0.06)
fx.add(t_of('X3', 75), latch(150, 1400, 0.12), 0.24)                         # padlock shackle closes
fx.add(t_of('X3', 75), impact_low(110, 0.3), 0.12)
fx.add(t_of('X3', 100), whoosh(0.8, 300, 4000), 0.12)                        # code flies to the computer
fx.add(t_of('X4', 18), whoosh(2.1, 120, 1800), 0.11)                        # message arcs across the map
fx.add(t_of('X4', 82), impact_low(80, 0.6), 0.18)
amb.add(t_of('X5'), fan_hum(4.0) * np.hanning(n_(4.0)) ** 0.3, 0.09)        # server aisle fans
fx.add(t_of('X5', 52), latch(300, 2400, 0.1), 0.10)
fx.add(t_of('X5', 56), whoosh(0.9, 200, 5000), 0.15)                         # approval flies back
for f in (18, 58, 98):                                                       # pick arm: motor + note flick
    fx.add(t_of('X6', f), rollers(0.6), 0.07)
    fx.add(t_of('X6', f + 14), paper(0.25), 0.16, 0.15)
fx.add(t_of('X7'), rollers(3.2), 0.07)
for f in (12, 34):
    fx.add(t_of('X7', f), paper(0.2), 0.10)
fx.add(t_of('X7', 62), latch(250, 2000, 0.12), 0.16)                          # reject flap
fx.add(t_of('X7', 66), paper(0.3), 0.14, 0.2)
# ---------------- back in the booth
fx.add(t_of('H5', 30), riffle(0.4, 30), 0.14)
fx.add(t_of('H5', 48), cloth(0.6), 0.08)
fx.add(t_of('H6', 45), slurp(0.5), 0.28)
fx.add(t_of('H6', 66), shutter(), 0.30)
fx.add(t_of('H6', 80), cloth(0.4), 0.07)
fx.add(t_of('H7', 10), latch(1500, 7000, 0.4) * np.hanning(n_(0.4)), 0.10)     # card ejects
fx.add(t_of('H7', 24), latch(300, 2500), 0.08)

vo = Track()
VOP = ARGS.get('vo', R + '/audio/vo/vo_v1.wav')
if VOP:
    v = load(VOP)
    if v.ndim > 1:
        v = v.mean(1)
    v = v.copy(); v[:n_(1.6)] = 0                      # drop the TTS hum at the head; the user's hum clip covers the walk-in
    vo.add(float(ARGS.get('vo_at', 1.38)), v, 1.0)
    dk = np.zeros(N); a_ = lp(np.abs(vo.L), 4); dk[:len(a_)] = a_
    dk = np.clip(dk / (dk.max() + 1e-9) * 3, 0, 1)
    for tr_ in (amb, fx):
        tr_.L *= 1 - 0.45 * dk; tr_.R *= 1 - 0.45 * dk
hum = Track(); hum.add(0.10, HUM, 0.40, 0.05)
mix = amb.st() * 1.3 + fx.st() * 1.5 + hum.st() + vo.st()
fade = np.minimum(1, np.minimum(np.arange(len(mix)) / (0.01 * SR), (len(mix) - np.arange(len(mix))) / (0.3 * SR)))[:, None]
mix *= fade; mix /= max(1e-9, np.abs(mix).max() / 0.89)
os.makedirs(R + '/audio/stems', exist_ok=True)
sf.write(R + '/audio/atm_mix_raw.wav', mix, SR)
for nm, tr_ in (('amb', amb), ('fx', fx), ('hum', hum), ('vo', vo)):
    sf.write(R + '/audio/stems/%s.wav' % nm, tr_.st(), SR)
print('mix %.2f s' % (len(mix) / SR))
