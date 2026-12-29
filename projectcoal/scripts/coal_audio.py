"""Chinakuri mine blast explainer soundtrack (48 kHz stereo). Original synthesized SFX only: night wind + winding-wheel creak,
shaft plunge wind, mine ambience (low rumble, water drips, distant air flow), paper/letter, calendar flips, molecule hiss,
pneumatic drill, heartbeat under the gas gauge, spark crackle, mechanical clock ticks, the blast (sub boom + roar + debris),
then 1 s of silence, fan motor winding down, gas hiss, breathing-apparatus breaths + boots, helicopter rotor, handcuff click,
lone drip at the end. NO music, NO beeps / notification / typing / electronic sounds.
python3 coal_audio.py [vo=path] [vo_at=s]"""
import os, sys, math, random
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
sys.path.insert(0, '/home/user/projectcoal/scripts')
from coal_edl import EDL, ST, EN, TOTAL_S, t_of, W
R = '/home/user/projectcoal'
SR = 48000; FPS = 30
T = TOTAL_S; N = int(T * SR)
rng = np.random.default_rng(17); rnd = random.Random(17)
ARGS = dict(a.split('=', 1) if '=' in a else (a, True) for a in sys.argv[1:])
exec(open('/home/user/project13/scripts/audio_parts.py').read())
_src = open('/home/user/projectks/scripts/ksaudio.py').read()
exec(_src[_src.index('def n_(sec)'):_src.index('# ------------------------------------------------------------------ build tracks')])
_k = open('/home/user/projectkbc/scripts/kbc_audio.py').read()
exec(_k[_k.index('def sub_boom('):_k.index('\namb, fx = Track(), Track()')])
_t = open('/home/user/projecttanker/scripts/tanker_audio.py').read()
exec(_t[_t.index('def nrm(x)'):_t.index('def gurgle(')])
exec(_t[_t.index('def drips('):_t.index('def match_strike(')])
exec(_t[_t.index('def fire_roar('):_t.index('def ignition(')])


def clock_tick(k):
    """Mechanical wall-clock escapement tick: noise transients only (no pitched tone)."""
    y = np.zeros(n_(0.08))
    for d, g in ((0.0, 1.0), (0.012, 0.45)):
        m = n_(0.03); c = bp(noise(0.03), 1200 if k % 2 else 900, 5000) * np.exp(-np.arange(m) / (0.0025 * SR))
        i = n_(d); y[i:i + m] += c * g
    return nrm(y + 0.3 * lp(np.concatenate([noise(0.02), np.zeros(n_(0.06))])[:len(y)], 400))


def mine_amb(dur):
    """Underground room tone: very low rumble + faint air movement."""
    x = lp(brown(dur), 90) + 0.25 * bp(noise(dur), 120, 500)
    tt = np.arange(len(x)) / SR
    return nrm(x * (0.8 + 0.2 * np.sin(2 * np.pi * 0.07 * tt)))


def creak(dur=1.2, f=180):
    """Slow wheel/rope creak: friction-modulated band noise."""
    n = n_(dur); tt = np.arange(n) / SR
    am = (0.5 + 0.5 * np.sin(2 * np.pi * (14 + 6 * np.sin(2 * np.pi * 0.8 * tt)) * tt)) ** 3
    x = bp(noise(dur), f, f * 4) * am * env(n, 0.15, dur * 0.8, 1.5)
    return nrm(x)


def drill(dur):
    """Pneumatic rock drill: ~25 Hz hammer pulses + rattle."""
    n = n_(dur); tt = np.arange(n) / SR
    puls = (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 26 * tt))) * np.exp(-((tt * 26) % 1) * 6)
    x = bp(noise(dur), 300, 3500) * puls + 0.3 * lp(noise(dur), 200) * puls + 0.15 * bp(noise(dur), 2000, 6000)
    return nrm(x * np.minimum(1, tt / 0.05) * np.minimum(1, (dur - tt) / 0.08))


def crackle(dur=0.5, rate=40):
    x = np.zeros(n_(dur)); t = 0.0
    while t < dur - 0.02:
        m = n_(0.012); c = hp(noise(0.012), 2500) * np.exp(-np.arange(m) / (0.002 * SR))
        i = int(t * SR); x[i:i + m] += c[:len(x[i:i + m])] * rnd.uniform(0.3, 1.0)
        t += rnd.expovariate(rate)
    return nrm(x)


def blast():
    y = np.zeros(n_(4.0))
    s = sub_boom(3.6, 70, 22); y[:len(s)] += s
    w = whoosh(0.7, 80, 2500); y[:len(w)] += w * 0.8
    r = fire_roar(2.6) * np.linspace(1, 0.0, n_(2.6)); y[n_(0.1):n_(0.1) + len(r)] += r * 0.7
    d = debris(2.0, 60); y[n_(0.4):n_(0.4) + len(d)] += d * 0.4
    return nrm(y)


def motor_down(dur):
    """Big fan motor spinning down (mechanical hum falling in pitch, no tones above 400 Hz)."""
    n = n_(dur); tt = np.arange(n) / SR
    f = 48 * np.maximum(0.05, 1 - tt / dur) ** 1.2
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = (np.sin(ph) + 0.4 * np.sin(2 * ph) + 0.2 * np.sin(3 * ph)) * (1 - tt / dur) ** 0.8
    x += 0.4 * lp(noise(dur), 300) * (1 - tt / dur) * (0.6 + 0.4 * np.sin(ph * 3 / 2))
    return nrm(x)


def breath_ba(dur, period=2.4):
    """Breathing-apparatus breaths: inhale hiss + regulator valve puff, exhale rush."""
    x = np.zeros(n_(dur)); t = 0.0
    while t < dur - 1.0:
        a = bp(noise(0.9), 600, 3000) * env(n_(0.9), 0.35, 0.5, 2)
        b = lp(noise(0.8), 1200) * env(n_(0.8), 0.05, 0.7, 2) * 0.8
        i = int(t * SR); x[i:i + len(a)] += a[:len(x[i:i + len(a)])]
        j = i + n_(1.05); x[j:j + len(b)] += b[:len(x[j:j + len(b)])]
        t += period
    return nrm(x)


def rotor(dur, bpf=18):
    n = n_(dur); tt = np.arange(n) / SR
    puls = np.exp(-((tt * bpf) % 1) * 7)
    x = lp(noise(dur), 400) * puls + 0.4 * lp(brown(dur), 120)
    return nrm(x)


def cuff_click():
    y = np.zeros(n_(0.4))
    for k, d in enumerate((0.0, 0.05, 0.09, 0.12)):
        m = n_(0.02); c = bp(noise(0.02), 2500, 8000) * np.exp(-np.arange(m) / (0.003 * SR))
        i = n_(d); y[i:i + m] += c * (1 - 0.15 * k)
    return nrm(y)


def page_flip():
    return nrm(bp(noise(0.18), 900, 6000) * env(n_(0.18), 0.02, 0.15, 2))


amb, fx = Track(), Track()
# ---------- S1: surface night + shaft plunge
amb.add(0, wind(ST['K1B'] + 0.3), 0.07)
for k in range(2):
    fx.add(W(0.2 + 1.1 * k), creak(1.1, 160 + 30 * k), 0.06, -0.3 + 0.5 * k)
fx.add(W(0.35), whoosh(0.35, 400, 5000), 0.08); fx.add(W(0.55), paper(0.4), 0.16)          # letter flies in + lands
fx.add(W(0.55), sub_boom(1.2, 90, 40), 0.18)
fx.add(ST['K1B'] - 0.2, whoosh(1.0, 100, 2500), 0.14)
amb.add(ST['K1B'], wind(EN['K1B'] - ST['K1B']) * np.linspace(0.4, 1.0, n_(EN['K1B'] - ST['K1B'])), 0.22)
fx.add(EN['K1B'] - 0.15, impact_low(44, 1.0), 0.22)
# ---------- S2: map + gate
fx.add(ST['MAP'], whoosh(0.5, 200, 3000), 0.10); fx.add(W(6.05), sub_boom(1.6, 70, 30), 0.30)
amb.add(ST['MAP'], wind(EN['K2'] - ST['MAP']), 0.05)
fx.add(ST['K2'], whoosh(0.4, 300, 3000), 0.07)
# ---------- underground bed (S3..S9)
amb.add(ST['K3'], mine_amb(ST['WHT'] - ST['K3']), 0.16)
amb.add(ST['K3'], drips(ST['WHT'] - ST['K3'], 1.2), 0.035)
# S3 1958 flashback: calendar flips, footsteps, dust boom
for k in range(5):
    fx.add(ST['K3'] + 0.22 * k, page_flip(), 0.09)
fx.add(ST['K3'] + 0.95, sub_boom(1.2, 80, 36), 0.20)
steps(fx, ST['K3'] + 0.5, ST['K3'] + 5.3, rate=1.6, gain=0.10, pan=-0.1)
fx.add(W(14.6), sub_boom(1.4, 70, 30), 0.24)
fx.add(t_of('K3', 166), blast() * 0.6, 0.30)
# S4 methane
fx.add(ST['K4'] - 0.2, whoosh(0.6, 150, 3000), 0.09)
amb.add(ST['K4'], steam_hiss(EN['K4'] - ST['K4']) * 0.5, 0.025)
amb.add(ST['K4'], drone(EN['K4'] - ST['K4']), 0.05)
fx.add(W(21.2), sub_boom(1.2, 80, 36), 0.18)
# S5 drill + gas seeping
fx.add(ST['K5'] + 0.2, drill(EN['K5'] - ST['K5'] - 0.4), 0.12, 0.15)
amb.add(ST['K5'] + 0.5, steam_hiss(EN['K5'] - ST['K5']) * np.linspace(0, 1, n_(EN['K5'] - ST['K5'])), 0.04)
fx.add(W(26.1), hit_pop(), 0.06); fx.add(W(26.8), hit_pop(), 0.06)
# S6 gauge (heartbeat, NOT beeps) + spark
fx.add(ST['K6A'], heartbeat(int((EN['K6B'] - ST['K6A']) * 96 / 60), 96), 0.24)
fx.add(ST['K6B'] + 0.05, crackle(0.6, 60), 0.18)
fx.add(W(33.75), sub_boom(1.2, 80, 34), 0.20)
# S7 / S8 voices are VO only; foley: boots shuffle, letter
steps(fx, ST['K7'] + 0.3, ST['K7'] + 2.0, rate=1.5, gain=0.07, pan=0.2)
fx.add(W(39.3), sub_boom(1.0, 80, 40), 0.14)
fx.add(ST['K8'] + 0.1, pen_scratch(1.5), 0.12)
fx.add(t_of('K8', 68), stamp_thud(), 0.30)
fx.add(t_of('K8', 92), paper(0.9), 0.14)
fx.add(t_of('K8', 128), paper(0.4), 0.10)
# S9 clock + blast + silence
for k in range(int((EN['K9A'] - ST['K9A']) / 0.5) + 1):
    fx.add(ST['K9A'] + 0.5 * k, clock_tick(k), 0.22)
amb.add(ST['K9B'], drone(EN['K9B'] - ST['K9B']), 0.06)
fx.add(t_of('K9B', 18), crackle(0.3, 30), 0.05)
fx.add(t_of('K9B', 50) - 0.1, blast(), 0.75)
fx.add(t_of('K9B', 52), sub_boom(2.0, 60, 22), 0.40)
amb.add(t_of('K9B', 55), fire_roar(EN['K9B'] - t_of('K9B', 55) + 0.1), 0.35)
# WHT 52.6-53.4: silence (nothing added); a ringing-ear is avoided on purpose (no electronic tones)
# ---------- S10 surface fan + CO + rescue
amb.add(ST['K10A'], wind(EN['K10A'] - ST['K10A']), 0.06)
fx.add(ST['K10A'], motor_down(EN['K10A'] - ST['K10A']), 0.30)
fx.add(t_of('K10A', 30), crackle(0.4, 80), 0.22); fx.add(t_of('K10A', 36), crackle(0.3, 70), 0.16)
fx.add(t_of('K10A', 30), metal_crunch(1.0) * 0.4, 0.10)
amb.add(ST['K10B'], mine_amb(EN['K10C'] - ST['K10B']), 0.14)
amb.add(ST['K10B'], steam_hiss(EN['K10C'] - ST['K10B']) * 0.7, 0.04)
fx.add(ST['K10B'] + 0.1, debris(1.0, 12), 0.05)
fx.add(ST['K10C'], breath_ba(EN['K10C'] - ST['K10C'], 1.9), 0.11)
steps(fx, ST['K10C'] + 0.1, EN['K10C'] - 0.5, rate=2.2, gain=0.14, pan=0.0)
fx.add(W(58.65), sub_boom(1.0, 80, 40), 0.14)
# ---------- S11 rescue ops + arrests
amb.add(ST['K11A'], wind(EN['K11B'] - ST['K11A']), 0.05)
fx.add(ST['K11A'], rotor(EN['K11A'] - ST['K11A'] + 0.3) * np.concatenate([np.linspace(0.3, 1, n_(2.2)), np.linspace(1, 0.4, n_(EN['K11A'] - ST['K11A'] + 0.3 - 2.2))]), 0.18)
amb.add(ST['K11A'], crowd_ooh(EN['K11A'] - ST['K11A']) * 0.3, 0.03)
steps(fx, ST['K11B'], EN['K11B'] - 0.2, rate=2.0, gain=0.15, pan=0.0)
fx.add(ST['K11B'] + 0.4, cuff_click(), 0.18)
fx.add(W(65.45), sub_boom(1.2, 70, 34), 0.18)
# ---------- S12 helmet, silence, single drips
amb.add(ST['K12'], mine_amb(T - ST['K12']) * np.linspace(1, 0.5, n_(T - ST['K12'])), 0.10)
for tt_ in [W(x) for x in (69.6, 71.4, 73.9, 76.0, 77.2) if W(x) < TOTAL_S - 0.3]:
    fx.add(tt_, drips(0.12, 30), 0.06, rnd.uniform(-0.3, 0.3))
fx.add(W(69.05), sub_boom(1.8, 60, 28), 0.30)
fx.add(t_of('K12', 150), crackle(0.15, 40), 0.04); fx.add(t_of('K12', 198), crackle(0.1, 40), 0.03)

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
mix = amb.st()[:N] * 1.3 + fx.st()[:N] * 0.75
if len(mix) < N:
    mix = np.concatenate([mix, np.zeros((N - len(mix), 2))])
if True:   # 1 s of true silence after the blast flash (SFX bed; the VO has its own gap there)
    i0, i1 = int(ST['WHT'] * SR), int(EN['WHT'] * SR)
    mix[i0:i1] *= np.linspace(1, 0, i1 - i0)[:, None] ** 8
if VOP:
    mix = mix + vo.st()[:N] * 1.5
fade = np.minimum(1, np.minimum(np.arange(len(mix)) / (0.01 * SR), (len(mix) - np.arange(len(mix))) / (0.3 * SR)))[:, None]
mix *= fade; mix /= max(1e-9, np.abs(mix).max() / 0.89)
os.makedirs(R + '/audio/stems', exist_ok=True)
sf.write(R + '/audio/coal_mix_raw.wav', mix, SR)
for nm, tr_ in (('amb', amb), ('fx', fx), ('vo', vo)):
    sf.write(R + '/audio/stems/%s.wav' % nm, tr_.st(), SR)
print('mix %.2f s' % (len(mix) / SR))
