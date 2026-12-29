"""Soundtrack for 3dhub '13th floor' (48 kHz stereo): the user's Bunty VO + original synthesized music +
natural, physically-modelled SFX (doors, footsteps, card slides, wood taps, paper, fire, wind, coin, claps).
No samples, no beeps, no notification/electronic/typing sounds. Output: audio/mix13.wav (+ stems)."""
import os, math, random
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, resample_poly

R = '/home/user/project13'
SR = 48000
FPS = 30
EDL = [('h01a', 62), ('h01b', 36), ('h02', 98), ('h03', 140), ('h04', 80), ('h05', 135), ('h06', 231), ('h07', 210),
       ('h08a', 66), ('h08b', 96), ('h09', 219), ('h10', 119), ('LOGO', 69)]
ST = {}
_f = 0
for d, n in EDL:
    ST[d] = _f / FPS; _f += n
T = _f / FPS
N = int(T * SR)
rng = np.random.default_rng(13)
rnd = random.Random(13)
VO_OFFSET = 1.06
os.makedirs(R + '/audio/stems', exist_ok=True)
exec(open(R + '/scripts/audio_parts.py').read())   # shared synthesis helpers (from the earlier 3dhub project)


def ts(shot, local):
    """video seconds of 1-based local render frame `local` in `shot`"""
    return ST[shot] + (local - 1) / FPS


def n_(sec):
    return int(sec * SR + 1e-6)


# ------------------------------------------------------------------ extra natural SFX
def door_creak(dur=0.7):
    n = n_(dur); tt = np.arange(n) / SR
    f = 160 + 90 * np.sin(2 * np.pi * 1.3 * tt) + 40 * tt
    pul = (np.sin(2 * np.pi * np.cumsum(np.full(n, 38.0)) / SR) > 0.85).astype(float)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * lp(pul, 1800) * 0.5 + bp(noise(dur), 150, 900) * 0.15
    return x * np.hanning(n) / (np.abs(x).max() + 1e-9)


def door_slam():
    x = impact_low(70, 0.9) * 0.9
    k = np.zeros(len(x)); c = click_mech(900); k[:len(c)] += c * 0.6
    rattle = bp(noise(0.9), 1500, 5000) * env(len(x), 0.001, 0.05, 6) * 0.25
    return x + k + rattle


def wood_tap(f=1100):
    n = n_(0.09); tt = np.arange(n) / SR
    x = sum(np.sin(2 * np.pi * f * h * tt) * np.exp(-tt * (60 + 30 * h)) / h for h in (1, 2.7, 5.1))
    x += bp(noise(0.09), 1500, 6000) * env(n, 0.0003, 0.004, 6) * 0.4
    return x / np.abs(x).max()


def coin_ring(dur=1.6):
    n = n_(dur); tt = np.arange(n) / SR
    x = sum(np.sin(2 * np.pi * f * tt + rng.uniform(0, 6)) * np.exp(-tt * dmp) * a
            for f, dmp, a in ((3150, 2.2, 1.0), (5320, 3.0, 0.6), (7900, 4.5, 0.35), (2240, 3.5, 0.4)))
    x *= np.minimum(1, tt / 0.001)
    return x / np.abs(x).max()


def clap():
    n = n_(0.12)
    x = bp(noise(0.12), 700, 6000) * env(n, 0.0005, 0.018, 6)
    return x / np.abs(x).max()


def fire(dur):
    n = n_(dur)
    b = lp(brown(dur), 500) * 0.6
    cr = np.zeros(n)
    for _ in range(int(dur * 9)):
        i = rnd.randrange(0, n - 2000)
        cr[i:i + 1200] += bp(noise(0.025), 1500, 7000)[:1200] * env(1200, 0.0002, 0.003, 6) * rnd.uniform(0.2, 1.0)
    x = b + cr * 0.5
    return x / np.abs(x).max()


def wind_gust(dur=1.6):
    n = n_(dur)
    x = bp(noise(dur), 200, 1400) * (np.sin(np.pi * np.linspace(0, 1, n)) ** 2)
    x *= 1 + 0.4 * np.sin(2 * np.pi * 3.0 * np.arange(n) / SR)
    return x / np.abs(x).max()


def candle_puff():
    n = n_(0.25)
    x = lp(noise(0.25), 1200) * env(n, 0.005, 0.06, 4)
    return x / np.abs(x).max()


def sign_buzz(dur):
    """fluorescent-tube flicker: mains hum with irregular cut-outs (a real-world lamp sound, not a beep)."""
    n = n_(dur); tt = np.arange(n) / SR
    hum = np.sin(2 * np.pi * 100 * tt) * 0.5 + np.sin(2 * np.pi * 200 * tt) * 0.2 + bp(noise(dur), 800, 3000) * 0.15
    gate = np.ones(n)
    for _ in range(int(dur * 12)):
        i = rnd.randrange(0, n - 3000); gate[i:i + rnd.randrange(600, 3000)] = 0.1
    return hum * lp(gate, 200) * np.hanning(n) ** 0.3


def lift_doors(dur=1.2):
    n = n_(dur)
    x = lp(noise(dur), 600) * 0.6 + bp(noise(dur), 300, 1500) * 0.2
    x *= np.sin(np.pi * np.linspace(0, 1, n)) ** 1.2
    return x / np.abs(x).max()


def metal_flip():
    w = whoosh(0.4, 400, 2200) * 0.6
    c = np.zeros(n_(0.6)); c[:len(w)] += w
    k = click_mech(700); c[n_(0.38):n_(0.38) + len(k)] += k * 0.7
    return c


def tremble(dur):
    n = n_(dur)
    x = np.zeros(n)
    for i in range(0, n - 800, n_(0.066)):
        x[i:i + 800] += bp(noise(800 / SR), 1500, 5000)[:800] * env(800, 0.0002, 0.003, 6) * rnd.uniform(0.3, 1.0)
    return x


vo = Track(); fx = Track(); amb = Track(); mus = Track()
# ------------------------------------------------------------------ VO (user's ElevenLabs take, trimmed so the first word lands at 0.20 s)
v = load(R + '/audio/vo/vo_user.wav')
v = v[n_(VO_OFFSET):]
vo.add(0.0, v, 1.0)
vo_mask = np.zeros(N)
vm = np.abs(v[:N]) > 0.02
vo_mask[:len(vm)] = vm.astype(float)
# ------------------------------------------------------------------ ambiences
def bed(track, t0, t1, x, gain, pan=0.0):
    d = t1 - t0
    x = x[:n_(d)]
    fa = min(len(x) // 3, n_(0.25))
    e = np.ones(len(x)); e[:fa] = np.linspace(0, 1, fa); e[-fa:] = np.linspace(1, 0, fa)
    track.add(t0, x * e, gain, pan)


bed(amb, ST['h01a'], ST['h02'], room_tone(3.4, ac=True), 0.10)
bed(amb, ST['h02'], ST['h03'], lp(brown(3.4), 180) * 0.8 + room_tone(3.4, False) * 0.3, 0.12)    # lift car rumble
bed(amb, ST['h03'], ST['h04'], room_tone(4.8, True), 0.09)
bed(amb, ST['h04'], ST['h05'], room_tone(2.8, True), 0.10)
bed(amb, ST['h05'], ST['h06'], room_tone(4.6, True), 0.09)
bed(amb, ST['h06'], ST['h07'], room_tone(7.8, True), 0.07)
bed(amb, ST['h07'], ST['h08a'], fire(7.1), 0.16, 0.3)
bed(amb, ST['h08b'], ST['h09'], room_tone(3.3, True), 0.09)
bed(amb, ST['h09'], ST['h10'], room_tone(7.4, False), 0.07)
bed(amb, ST['h10'], ST['LOGO'], ambience_street(4.1), 0.10)
# ------------------------------------------------------------------ SFX
# h01a: door handle + creak, slipper steps, sign flicker, shock
fx.add(ts('h01a', 3), click_mech(1300), 0.35, 0.3)
fx.add(ts('h01a', 4), door_creak(0.7), 0.28, 0.3)
steps(fx, ts('h01a', 12), ts('h01a', 50), rate=2.2, gain=0.22, pan=0.1, shoe='slide', hard=False)
fx.add(ts('h01a', 55), sign_buzz(0.9), 0.10, -0.1)
fx.add(ts('h01b', 6), whoosh(0.45, 300, 2600), 0.25)
fx.add(ts('h01b', 8), impact_low(55, 1.0), 0.35)
# h02: button presses (mechanical)
fx.add(ts('h02', 44), click_mech(1900), 0.25, 0.2)
fx.add(ts('h02', 66), click_mech(2100), 0.45, 0.2)
fx.add(ts('h02', 66), cloth(0.25, 2000), 0.12, 0.2)
# h03: lift doors, footsteps, sign coin-spin, shock
fx.add(ts('h03', 1), lift_doors(1.1), 0.22)
steps(fx, ts('h03', 18), ts('h03', 60), rate=1.9, gain=0.25, shoe='shoe', hard=True)
fx.add(ts('h03', 76), whoosh(1.0, 500, 3500), 0.28, -0.1)
fx.add(ts('h03', 105), click_mech(800), 0.35)
fx.add(ts('h03', 107), impact_low(60, 0.9), 0.25)
# h04: plate spin, shock, bare-foot dash, door slam
fx.add(ts('h04', 18), whoosh(0.8, 600, 4000), 0.25, 0.2)
fx.add(ts('h04', 42), click_mech(1000), 0.35, 0.2)
fx.add(ts('h04', 43), impact_low(55, 0.8), 0.3)
steps(fx, ts('h04', 46), ts('h04', 66), rate=5.0, gain=0.25, pan=0.3, shoe='slide', hard=False)
fx.add(ts('h04', 68), door_slam(), 0.6, 0.35)
fx.add(ts('h04', 73), wood_tap(500), 0.12, 0.35)   # rebound knock on the frame
# h05: card slides on marble, tray drop
for a, b, g in ((10, 24, 0.22), (62, 72, 0.25), (96, 110, 0.22)):
    x = bp(noise((b - a) / FPS), 2000, 8000) * np.hanning(n_((b - a) / FPS))
    fx.add(ts('h05', a), x / np.abs(x).max(), g)
fx.add(ts('h05', 88), wood_tap(1400), 0.2)
fx.add(ts('h05', 38), cloth(0.35, 2200), 0.15)
# h06: 13 wooden figurines 'tok' as they turn red, trembling rattle, march taps, the fall
for nn in range(13):
    fx.add(ts('h06', 30 + nn * 4), wood_tap(900 + (nn % 5) * 120), 0.22, rnd.uniform(-0.4, 0.4))
fx.add(ts('h06', 40), tremble(68 / FPS), 0.07)
for m in range(9):
    for j in range(0, 40, 4):
        fx.add(ts('h06', 114 + m * 5 + j), wood_tap(2400 + m * 80), 0.05, rnd.uniform(-0.3, 0.5))
fx.add(ts('h06', 213), wood_tap(700), 0.25, 0.6)
fx.add(ts('h06', 216), wood_tap(760), 0.2, 0.6)
fx.add(ts('h06', 223), wood_tap(1300), 0.35, 0.7); fx.add(ts('h06', 224), impact_low(140, 0.3), 0.15, 0.7)
fx.add(ts('h06', 227), wood_tap(1500), 0.12, 0.7)   # bounce on the carpet
# h07: calendar page flips, draught, candles going out
for f in (118, 127, 136):
    fx.add(ts('h07', f), paper(0.4), 0.3, 0.4)
fx.add(ts('h07', 140), wind_gust(2.2), 0.25, -0.3)
for i in range(5):
    fx.add(ts('h07', 150 + i * 8), candle_puff(), 0.18, -0.3 + i * 0.15)
fx.add(ts('h07', 140), impact_low(45, 1.4), 0.2)
# h08: whoosh into the map, pin thud; lobby heels
fx.add(ts('h08a', 1), whoosh(0.9, 200, 2500), 0.25)
fx.add(ts('h08a', 31), impact_low(90, 0.5), 0.35)
fx.add(ts('h08a', 31), wood_tap(600), 0.2)
fx.add(ts('h08a', 36), wood_tap(700), 0.07)   # small physical bounce
steps(fx, ts('h08b', 5), ts('h08b', 90), rate=2.0, gain=0.2, pan=0.4, shoe='shoe', hard=True)
# h09: coin slide on velvet, coin ring + flip, claps
x = bp(noise(0.6), 600, 3000) * np.hanning(n_(0.6)); fx.add(ts('h09', 66), x / np.abs(x).max(), 0.12)
fx.add(ts('h09', 84), coin_ring(1.2), 0.08)
fx.add(ts('h09', 104), coin_ring(1.8), 0.2)
fx.add(ts('h09', 116), coin_ring(1.0), 0.10)
fx.add(ts('h09', 168), coin_ring(0.6), 0.06)   # last wobble as it settles flat
for i in range(14):
    fx.add(ts('h09', 142) + i * 0.32 + rnd.uniform(-0.02, 0.02), clap(), 0.18, -0.2)
# h10: four sign boards turn on their poles
for i in range(4):
    fx.add(ts('h10', 22 + i * 9), metal_flip(), 0.22, -0.2 + i * 0.12)
# ------------------------------------------------------------------ MUSIC (original): playful-mysterious, A minor, 100 bpm
BPM = 100
beat = 60 / BPM
bar = 4 * beat
chords = [('A2', 'C3', 'E3'), ('F2', 'A2', 'C3'), ('D3', 'F3', 'A3'), ('E2', 'G#2', 'B2')]
pluck = ['A4', 'C5', 'E5', 'C5', 'B4', 'G#4', 'E4', 'G#4', 'F4', 'A4', 'C5', 'A4', 'D5', 'C5', 'B4', 'E4']
end_music = ST['LOGO'] + 2.2
t = 0.0; bi = 0
while t < ST['LOGO'] - 0.1:
    ch = chords[bi % 4]
    spooky = ST['h07'] <= t < ST['h08a']
    festive = ST['h09'] <= t < ST['h10']
    for nn in ch:
        mus.add(t, tone(note(nn), bar + 0.5, 'pad', 0.045 if not spooky else 0.06), 1.0, rnd.uniform(-0.4, 0.4))
    mus.add(t, tone(note(ch[0]) / (2 if not spooky else 4), bar, 'sub', 0.10), 1.0)
    for k8 in range(8):
        tt = t + k8 * beat / 2
        if spooky and k8 % 2:
            continue
        nm = pluck[(bi * 8 + k8) % 16]
        f = note(nm) * (2 if festive else 1)
        mus.add(tt, tone(f, 0.5, 'piano', 0.05 if k8 % 2 else 0.065), 1.0, 0.25 if k8 % 2 else -0.25)
    if not spooky:
        for k in range(4):
            mus.add(t + k * beat, pulse_kick(), 0.10 if k % 2 == 0 else 0.05)
    t += bar; bi += 1
# end sting
for nn, d in (('A4', 0.0), ('C5', 0.12), ('E5', 0.24), ('A5', 0.36)):
    mus.add(ST['LOGO'] + 0.15 + d, tone(note(nn), 2.0, 'piano', 0.11), 1.0, (d - 0.18) * 2)
mus.add(ST['LOGO'] + 0.15, tone(note('A2'), 2.2, 'pad', 0.09), 1.0)
# ------------------------------------------------------------------ MIX
duckc = lp(vo_mask, 4.0)
duck = 1.0 - 0.70 * np.clip(duckc, 0, 1)
M = mus.st() * duck[:, None]
A = amb.st() * (1.0 - 0.4 * np.clip(duckc, 0, 1))[:, None]
F = fx.st() * (1.0 - 0.25 * np.clip(duckc, 0, 1))[:, None]
mix = vo.st() * 1.0 + F * 1.0 + A * 0.8 + M * 0.8
ne = min(N, n_(end_music))
mix[ne:] = 0
fo = n_(0.5)
mix[ne - fo:ne] *= np.linspace(1, 0, fo)[:, None]
pk = np.abs(mix).max()
if pk > 0.95:
    mix *= 0.95 / pk
for nm, tr in (('vo', vo.st()), ('fx', F), ('amb', A * 0.8), ('music', M * 0.8)):
    sf.write(R + '/audio/stems/%s.wav' % nm, tr.astype(np.float32), SR)
sf.write(R + '/audio/mix13_raw.wav', mix.astype(np.float32), SR)
print('mix', round(mix.shape[0] / SR, 2), 's, peak', round(pk, 3))
