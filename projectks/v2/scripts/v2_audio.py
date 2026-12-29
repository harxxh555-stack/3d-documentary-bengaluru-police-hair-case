"""Khan Sir accident v2 soundtrack (48 kHz stereo): SFX ONLY, no music (the user adds an ElevenLabs VO).
All sounds are synthesized from physical models (engines, tyres, metal, glass, sand, steam, wind, footsteps, paper, a rubber
stamp, a mechanical camera shutter, birds, crickets, a siren). No samples, no electronic beeps/blips/typing/notification sounds.
Usage: python3 v2_audio.py [vo=path] [vo_offset=sec]"""
import os, sys, math, random
import numpy as np, soundfile as sf
from scipy.signal import resample_poly, butter, sosfilt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v2_edl import TOTAL, FPS, t_of, IMP_IDX

R = '/home/user/projectks/v2'
SR = 48000
T = TOTAL / FPS
N = int(T * SR)
rng = np.random.default_rng(31)
rnd = random.Random(31)
ARGS = dict(a.split('=', 1) if '=' in a else (a, True) for a in sys.argv[1:])
exec(open('/home/user/project13/scripts/audio_parts.py').read())
_src = open('/home/user/projectks/scripts/ksaudio.py').read()
exec(_src[_src.index('def n_(sec)'):_src.index('# ------------------------------------------------------------------ build tracks')])
os.makedirs(R + '/audio/stems', exist_ok=True)


def wind(dur, lo=60, hi=500):
    x = lp(bp(brown(dur), lo, hi), hi) * (0.7 + 0.3 * np.sin(2 * np.pi * 0.13 * np.arange(n_(dur)) / SR))
    return norm(x)


def wiper(dur=0.5):
    n = n_(dur); tt = np.arange(n) / SR
    sw = bp(noise(dur), 600, 3500) * np.sin(np.pi * np.clip(tt / dur, 0, 1)) ** 2
    thunk = bp(noise(0.04), 80, 400) * env(n_(0.04), 0.001, 0.02, 4)
    sw[-len(thunk):] += thunk * 2.0
    return norm(sw)


def screech(dur):
    n = n_(dur); tt = np.arange(n) / SR
    f = 1150 + 250 * np.sin(2 * np.pi * 7 * tt) + rng.normal(0, 40, n).cumsum() / np.sqrt(np.arange(1, n + 1))
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.5 + bp(noise(dur), 900, 4000) * 0.8
    return norm(x * env(n, 0.03, dur * 0.8, 1.5))


def shutter():
    a = click_mech(3200); b = click_mech(2100)
    x = np.zeros(n_(0.12)); x[:len(a)] += a; x[n_(0.06):n_(0.06) + len(b)] += b * 0.8
    return norm(x)


def heartbeat(dur, bpm=72):
    x = np.zeros(n_(dur)); per = 60 / bpm
    t = 0.0
    while t < dur - 0.4:
        for off, g in ((0, 1.0), (0.28, 0.6)):
            p = n_(t + off); b = impact_low(55, 0.25) * g
            x[p:p + len(b)] += b[:len(x) - p]
        t += per
    return norm(x)


amb, fx = Track(), Track()
# ---------------------------------------------------------------- 01 hook (slow motion, 0-2 s)
fx.add(0.0, lp(engine(0.62, 1200, 1100), 900), 0.10)
fx.add(0.10, whoosh(0.5, 80, 700), 0.18)
t_imp1 = t_of('01_hook', 18)
fx.add(t_imp1, impact_low(24, 3.0), 1.0)
fx.add(t_imp1 + 0.02, lp(resample_poly(metal_crunch(1.0), 5, 2), 4000), 0.45)
fx.add(t_imp1 + 0.08, lp(resample_poly(glass_shatter(1.2), 2, 1), 5000), 0.25)
fx.add(t_of('01_hook', 35), lp(resample_poly(sand_pour(1.2), 2, 1), 3000), 0.18)
# ---------------------------------------------------------------- 02 rewind: the crash, reversed
t2 = t_of('02_vhs')
rev = np.concatenate([impact_low(38, 1.0) * 0.8 + 0.4 * np.pad(metal_crunch(1.0), (0, 0))[:n_(1.0)], np.zeros(n_(0.5))])[::-1]
fx.add(t2, resample_poly(rev, 2, 3), 0.35)
fx.add(t2, whoosh(1.5, 300, 5000)[::-1], 0.12)
# ---------------------------------------------------------------- night drive 3.5-11 s
t3 = t_of('03_drone'); t_imp = t_of('07_impact', IMP_IDX)
amb.add(t3, crickets(t_of('16_police') - t3) * 0.7, 0.03, -0.3)
amb.add(t3, crickets(t_of('16_police') - t3) * 0.7, 0.03, 0.3)
amb.add(0, wind(t_of('16_police')), 0.10)
eng = engine(t_imp - t3, 2100, 2500)
g = np.interp(np.arange(len(eng)) / SR, [0, 3.0, 3.2, 5.0, 5.2, 8.0, 8.2, t_imp - t3], [0.10, 0.12, 0.08, 0.08, 0.18, 0.18, 0.22, 0.24])
fx.add(t3, eng * g, 0.55)
fx.add(t3, tyres(t_imp - t3) * g * 0.5, 0.55)
for j in range(int((t_of('06_tyre') - t_of('05_pov')) / 1.25) + 1):                      # wipers in the POV
    fx.add(t_of('05_pov') + 0.15 + j * 1.25, wiper(0.55), 0.10, -0.2 + 0.4 * (j % 2))
fx.add(t_of('05_pov') + 1.2, whoosh(0.4, 400, 3000), 0.08)
fx.add(t_of('06_tyre'), screech(1.6), 0.26, 0.1)                                         # brakes lock
# ---------------------------------------------------------------- 07 impact (3 angles) + 08 replay
fx.add(t_imp, impact_low(36, 2.0), 1.0)
fx.add(t_imp, metal_crunch(1.8), 0.7, 0.05)
fx.add(t_imp + 0.03, glass_shatter(2.2), 0.45, -0.1)
fx.add(t_imp + 0.06, debris(1.4, 40), 0.28, 0.2)
fx.add(t_imp + 0.12, sand_pour(2.4), 0.25, 0.25)
for loc in (t_of('07_impact', 37 + 8), t_of('07_impact', 37 + 24 + 7)):                       # 2nd / 3rd angles
    fx.add(loc, impact_low(42, 1.2), 0.55); fx.add(loc + 0.02, metal_crunch(1.0), 0.3)
    fx.add(loc + 0.03, glass_shatter(1.2), 0.2, 0.15)
t_rep = t_of('08_replay', 20)
fx.add(t_rep - 0.5, whoosh(0.6, 100, 1200), 0.22)
fx.add(t_rep, impact_low(20, 3.0), 0.28)
fx.add(t_rep + 0.1, lp(resample_poly(metal_crunch(1.0), 3, 1), 3000), 0.2)
# ---------------------------------------------------------------- 09-11 aftermath
t9 = t_of('09_after'); t12 = t_of('12_amb')
fx.add(t9, steam_hiss(t12 - t9), 0.06, 0.1)
for j in range(int((t12 - t9) / 0.75)):                                                  # hazard relay: soft mechanical tick
    c = click_mech(1400) * 0.5
    fx.add(t9 + 0.2 + j * 0.75, c, 0.05, -0.2)
for j in range(5):
    fx.add(t9 + rnd.uniform(0.1, 2.2), glass_shatter(0.5) * 0.3, 0.05, rnd.uniform(-0.5, 0.5))
t10 = t_of('10_people')
steps(fx, t10 + 0.1, t10 + 1.4, rate=3.3, gain=0.16, pan=-0.3)
steps(fx, t10 + 0.5, t10 + 2.2, rate=3.0, gain=0.12, pan=0.35)
fx.add(t_of('11_info'), heartbeat(1.5), 0.25)
fx.add(t_of('11_info'), whoosh(0.5, 200, 2000), 0.08)
# ---------------------------------------------------------------- 12 ambulance, 13 hospital
t13 = t_of('13_hosp'); t14 = t_of('14_map')
sir = siren_wail(t14 - t12 + 0.5)
sg = np.interp(np.arange(len(sir)) / SR, [0, 1.0, 2.6, 3.0, t13 - t12 + 2.0, t14 - t12], [0.01, 0.04, 0.08, 0.07, 0.05, 0.0])
fx.add(t12, sir * sg, 1.0, -0.1)
ea = engine(t14 - t12, 1900, 900)
fx.add(t12, ea * np.interp(np.arange(len(ea)) / SR, [0, 1.5, 2.8, 3.2, 5.5, 6.0], [0.0, 0.08, 0.12, 0.08, 0.06, 0.0]), 1.0)
fx.add(t13 + 2.2, car_door(), 0.25, 0.2)
# ---------------------------------------------------------------- 14 map: whoosh + pins land
fx.add(t14, whoosh(1.0, 150, 1800), 0.14)
for drop in (6, 42, 80):
    land = drop + int(math.sqrt(2 * 0.9 / 9.81) * 30)
    fx.add(t_of('14_map', int((land - 1) / 1.95)), impact_low(90, 0.4), 0.22)
    fx.add(t_of('14_map', int((land - 1) / 1.95)) + 0.2, impact_low(110, 0.25), 0.07)
fx.add(t_of('14_map', 12), whoosh(0.8, 800, 4000), 0.05); fx.add(t_of('14_map', 29), whoosh(0.8, 800, 4000), 0.05)
# ---------------------------------------------------------------- 15 flashback: room tone, rubber stamp, calendar pages
t15 = t_of('15_court'); t16 = t_of('16_police')
amb.add(t15, room_tone(t16 - t15, ac=False), 0.04)
amb.add(t15, fan_hum(t16 - t15), 0.03)
fx.add(t15 + (35 + 11) / FPS, stamp_thud(), 0.5)
for i in range(5):
    fx.add(t15 + (35 + 45 + i * 5) / FPS, paper(0.35), 0.25, 0.1 * i)
# ---------------------------------------------------------------- 16 dawn police, 17 sunrise, 18 outro
amb.add(t16, birds(T - t16), 0.10, 0.25)
amb.add(t16, ambience_street(T - t16), 0.07)
amb.add(t16, wind(T - t16, 80, 900), 0.05)
steps(fx, t16 + 0.4, t16 + 3.6, rate=1.6, gain=0.09, pan=0.25)
fx.add(t_of('16_police', 83), shutter(), 0.22, -0.2)
fx.add(t_of('18_outro'), impact_low(60, 1.2), 0.25)

# ---------------------------------------------------------------- VO (optional) + mix
vo = Track()
VOP = ARGS.get('vo', R + '/audio/vo/vo_v1.wav')
if VOP != 'none' and os.path.exists(VOP):
    v = load(VOP); off = float(ARGS.get('vo_offset', 0.0))
    vo.add(-off, v, 1.0)
    dk = np.zeros(N); a_ = lp(np.abs(v), 4)
    i0 = max(0, int(-off * SR)); src = a_[max(0, int(off * SR)):][:N - i0]; dk[i0:i0 + len(src)] = src
    dk = np.clip(dk / (dk.max() + 1e-9) * 3, 0, 1)
    for tr_ in (amb, fx):
        tr_.L *= 1 - 0.55 * dk; tr_.R *= 1 - 0.55 * dk
bed = np.full(N, 0.5); i0_, i1_ = int((t_imp - 0.05) * SR), int((t_imp + 0.9) * SR); bed[i0_:i1_] = 0.9
bed = lp(bed, 8)[:, None]
mix = (amb.st() + fx.st()) * bed + vo.st()
mix = mix[:N]
fade = np.minimum(1, np.minimum(np.arange(len(mix)) / (0.02 * SR), (len(mix) - np.arange(len(mix))) / (0.3 * SR)))[:, None]
mix *= fade
mix /= max(1e-9, np.abs(mix).max() / 0.89)
sf.write(R + '/audio/v2_mix_raw.wav', mix, SR)
for nm, tr_ in (('amb', amb), ('fx', fx), ('vo', vo)):
    sf.write(R + '/audio/stems/%s.wav' % nm, tr_.st(), SR)
print('mix %.2f s' % (len(mix) / SR))
