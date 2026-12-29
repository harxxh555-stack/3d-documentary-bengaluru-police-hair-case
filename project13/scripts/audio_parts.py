def bp(x, lo, hi, o=2):
    return sosfilt(butter(o, [lo, hi], 'bandpass', fs=SR, output='sos'), x)


def lp(x, f, o=2):
    return sosfilt(butter(o, f, 'lowpass', fs=SR, output='sos'), x)


def hp(x, f, o=2):
    return sosfilt(butter(o, f, 'highpass', fs=SR, output='sos'), x)


def noise(sec):
    return rng.standard_normal(int(sec * SR + 1e-6)).astype(np.float64)


def env(n, a, d, shape=4.0):
    t = np.arange(n) / SR
    e = np.minimum(1.0, t / max(a, 1e-4)) * np.exp(-shape * np.maximum(0, t - a) / max(d, 1e-4))
    return e


def brown(sec):
    w = noise(sec)
    b = np.cumsum(w)
    b = hp(b, 20)
    return b / (np.abs(b).max() + 1e-9)


def load(path, sr_target=SR):
    a, sr = sf.read(path, dtype='float64')
    if a.ndim > 1:
        a = a.mean(1)
    if sr != sr_target:
        g = math.gcd(sr, sr_target)
        a = resample_poly(a, sr_target // g, sr // g)
    return a


class Track:
    def __init__(self):
        self.L = np.zeros(N)
        self.R = np.zeros(N)

    def add(self, t, x, gain=1.0, pan=0.0):
        i = int(t * SR + 1e-6)
        if i >= N or len(x) == 0:
            return
        if i < 0:
            x = x[-i:]; i = 0
        e = min(N, i + len(x))
        gl = gain * math.cos((pan + 1) * math.pi / 4) * math.sqrt(2)
        gr = gain * math.sin((pan + 1) * math.pi / 4) * math.sqrt(2)
        self.L[i:e] += x[:e - i] * gl
        self.R[i:e] += x[:e - i] * gr

    def st(self):
        return np.stack([self.L, self.R], 1)


# ------------------------------------------------------------------ SFX generators (physical-ish models)
def footstep(hard=True, shoe='shoe'):
    n = int(0.16 * SR + 1e-6)
    heel = bp(noise(0.16), 120, 2500 if hard else 1200, 2) * env(n, 0.002, 0.03, 5)
    toe = np.zeros(n)
    off = int(0.045 * SR + 1e-6)
    toe[off:] = (bp(noise(0.16), 300, 4000, 2) * env(n, 0.002, 0.02, 6))[:n - off] * 0.5
    thump = np.sin(2 * np.pi * 90 * np.arange(n) / SR) * env(n, 0.001, 0.025, 5) * 0.6
    x = heel + toe + thump
    if shoe == 'slide':  # rubber slipper slap
        x = x * 0.6 + bp(noise(0.16), 800, 5000, 2) * env(n, 0.001, 0.012, 7) * 0.5
    return x / (np.abs(x).max() + 1e-9)


def steps(track, t0, t1, rate=1.9, gain=0.35, pan=0.0, shoe='shoe', hard=True):
    t = t0
    i = 0
    while t < t1:
        track.add(t + rnd.uniform(-0.02, 0.02), footstep(hard, shoe), gain * rnd.uniform(0.75, 1.0), pan + (0.05 if i % 2 else -0.05))
        t += 1.0 / rate
        i += 1


def whoosh(dur=0.5, lo=300, hi=3000):
    n = int(dur * SR + 1e-6)
    x = noise(dur)
    out = np.zeros(n)
    # sweep a bandpass by blocks
    blk = 512
    for s in range(0, n, blk):
        u = s / n
        c = lo + (hi - lo) * math.sin(math.pi * u)
        seg = x[max(0, s - 2048):s + blk]
        y = bp(seg, max(60, c * 0.6), min(20000, c * 1.6))
        out[s:s + blk] = y[-min(blk, n - s):]
    e = np.sin(np.pi * np.linspace(0, 1, n)) ** 2
    return out * e / (np.abs(out * e).max() + 1e-9)


def impact_low(f=48, dur=1.2):
    n = int(dur * SR + 1e-6)
    t = np.arange(n) / SR
    fr = f * (1 + 0.8 * np.exp(-t * 18))
    ph = 2 * np.pi * np.cumsum(fr) / SR
    x = np.sin(ph) * env(n, 0.003, dur * 0.35, 4) + lp(noise(dur), 400) * env(n, 0.001, 0.08, 5) * 0.6
    return x / np.abs(x).max()


def glass_shatter(dur=2.2):
    n = int(dur * SR + 1e-6)
    x = hp(noise(dur), 1500) * env(n, 0.001, 0.25, 5) * 0.8
    # crack transients
    for k in range(60):
        p = int(abs(rng.normal(0, 0.12)) * SR)
        if p < n - 2000:
            c = hp(noise(0.03), 2500) * env(int(0.03 * SR + 1e-6), 0.0005, 0.006, 6)
            x[p:p + len(c)] += c * rng.uniform(0.2, 1.0)
    # tinkles: decaying resonances of falling shards
    for k in range(45):
        p = int(rng.uniform(0.15, dur - 0.3) * SR)
        f = rng.uniform(2800, 8500)
        m = int(0.25 * SR + 1e-6)
        tt = np.arange(m) / SR
        c = np.sin(2 * np.pi * f * tt) * np.exp(-tt * rng.uniform(18, 40)) + np.sin(2 * np.pi * f * 1.51 * tt) * np.exp(-tt * 40) * 0.4
        x[p:p + m] += c[:n - p] * rng.uniform(0.05, 0.25) * (1 - p / n)
    return x / np.abs(x).max()


def elec_crackle(dur=1.5):
    n = int(dur * SR + 1e-6)
    x = np.zeros(n)
    t = 0.0
    while t < dur:
        m = int(rng.uniform(0.02, 0.12) * SR)
        p = int(t * SR + 1e-6)
        tt = np.arange(m) / SR
        hum = sum(np.sin(2 * np.pi * 50 * h * tt) / h for h in (1, 2, 3, 5, 7))
        c = (hum * 0.3 + hp(noise(m / SR), 3000) * 0.5) * np.hanning(m)
        x[p:p + m] += c[:n - p]
        t += rng.uniform(0.06, 0.3)
    x *= np.linspace(1, 0.2, n)
    return x / np.abs(x).max()


def cloth(dur=0.4, bright=2500):
    n = int(dur * SR + 1e-6)
    x = bp(noise(dur), 400, bright, 2)
    am = lp(np.abs(noise(dur)), 30)
    x = x * am * np.hanning(n)
    return x / (np.abs(x).max() + 1e-9)


def click_mech(f=2400):
    n = int(0.05 * SR + 1e-6)
    tt = np.arange(n) / SR
    x = (bp(noise(0.05), 1000, 6000) * env(n, 0.0003, 0.004, 6) + np.sin(2 * np.pi * f * tt) * np.exp(-tt * 300) * 0.3)
    return x / np.abs(x).max()


def card_slide():
    n = int(0.45 * SR + 1e-6)
    x = bp(noise(0.45), 1500, 7000) * np.hanning(n) * 0.6
    x[int(0.38 * SR + 1e-6):int(0.38 * SR + 1e-6) + 2400] += click_mech(1800)[:2400] * 0.8
    m = lp(noise(0.45), 180) * env(n, 0.2, 0.2, 3) * 0.3  # card reader motor
    return (x + m) / np.abs(x + m).max()


def atm_motor(dur=0.9):
    n = int(dur * SR + 1e-6)
    tt = np.arange(n) / SR
    x = np.sin(2 * np.pi * 140 * tt + 3 * np.sin(2 * np.pi * 9 * tt)) * 0.4 + bp(noise(dur), 200, 1200) * 0.5
    return x * np.hanning(n)


def engine(dur, rpm0, rpm1, gain_curve=None):
    n = int(dur * SR + 1e-6)
    tt = np.arange(n) / SR
    rpm = np.linspace(rpm0, rpm1, n)
    f = rpm / 60 * 2  # 4-cyl firing
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = sum(np.sin(ph * h + h) / h for h in (1, 2, 3, 4)) * 0.5
    x = x * (1 + 0.3 * lp(noise(dur), 20))
    x = lp(x, 900) + lp(bp(noise(dur), 100, 600), 600) * 0.4  # + tyre/road
    return x / np.abs(x).max()


def car_door():
    n = int(0.6 * SR + 1e-6)
    x = impact_low(70, 0.6) * 0.8 + bp(noise(0.6), 300, 3000) * env(n, 0.001, 0.05, 6) * 0.6
    x[int(0.02 * SR + 1e-6):int(0.02 * SR + 1e-6) + 2400] += click_mech(1200)[:2400] * 0.5
    return x / np.abs(x).max()


def siren_chirp():
    d = 0.75
    n = int(d * SR + 1e-6)
    tt = np.arange(n) / SR
    f = 650 + 700 * np.sin(np.pi * np.minimum(1, tt / 0.55)) ** 1.5
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = np.sign(np.sin(ph)) * 0.3 + np.sin(ph) * 0.7
    x = lp(x, 3500) * np.hanning(n)
    return x / np.abs(x).max()


def horn(dur=0.35, f=420):
    n = int(dur * SR + 1e-6)
    tt = np.arange(n) / SR
    x = np.sign(np.sin(2 * np.pi * f * tt)) * 0.5 + np.sign(np.sin(2 * np.pi * f * 1.26 * tt)) * 0.5
    x = bp(x, 300, 2500) * env(n, 0.01, dur, 0.5) * np.hanning(n) ** 0.2
    return x / np.abs(x).max()


def fan_hum(dur):
    n = int(dur * SR + 1e-6)
    tt = np.arange(n) / SR
    x = lp(noise(dur), 500) * (1 + 0.25 * np.sin(2 * np.pi * 4.2 * tt)) + np.sin(2 * np.pi * 50 * tt) * 0.05
    return x / np.abs(x).max()


def clock_tick(k):
    n = int(0.06 * SR + 1e-6)
    tt = np.arange(n) / SR
    f = 2100 if k % 2 else 1700
    x = np.sin(2 * np.pi * f * tt) * np.exp(-tt * 120) + bp(noise(0.06), 2000, 6000) * env(n, 0.0002, 0.003, 6) * 0.5
    return x / np.abs(x).max()


def pen_scratch(dur):
    n = int(dur * SR + 1e-6)
    x = bp(noise(dur), 2500, 9000, 2)
    am = np.clip(lp(noise(dur), 12) * 3 + 0.3, 0, None)
    return x * am * np.hanning(n) ** 0.2 / 4


def paper(dur=0.6):
    n = int(dur * SR + 1e-6)
    x = bp(noise(dur), 1200, 9000) * (lp(np.abs(noise(dur)), 40) ** 1.5) * np.hanning(n)
    return x / (np.abs(x).max() + 1e-9)


def chair_creak():
    d = 0.5
    n = int(d * SR + 1e-6)
    tt = np.arange(n) / SR
    f = 380 + 120 * np.sin(2 * np.pi * 2 * tt)
    pulses = (np.sin(2 * np.pi * np.cumsum(np.full(n, 45.0)) / SR) > 0.9).astype(float)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * lp(pulses, 2000) * 0.6 + bp(noise(d), 200, 1500) * 0.2
    return x * np.hanning(n) / (np.abs(x).max() + 1e-9)


def stamp_thud():
    return impact_low(85, 0.5) * 0.9 + np.concatenate([cloth(0.08, 3000), np.zeros(int(0.42 * SR + 1e-6))]) * 0.4


def ambience_street(dur):
    n = int(dur * SR + 1e-6)
    b = lp(brown(dur), 350) * 0.7 + bp(noise(dur), 300, 2500) * 0.04
    tt = np.arange(n) / SR
    b *= 1 + 0.35 * np.sin(2 * np.pi * tt / 7.3) + 0.2 * np.sin(2 * np.pi * tt / 3.1)  # passing traffic swells
    return b / np.abs(b).max()


def room_tone(dur, ac=True):
    n = int(dur * SR + 1e-6)
    tt = np.arange(n) / SR
    x = lp(brown(dur), 250) * 0.6 + lp(noise(dur), 1500) * 0.05
    if ac:
        x += np.sin(2 * np.pi * 100 * tt) * 0.02 + bp(noise(dur), 300, 900) * 0.06
    return x / np.abs(x).max()




def tone(f, dur, kind='piano', amp=1.0):
    n = int(dur * SR + 1e-6)
    tt = np.arange(n) / SR
    if kind == 'piano':
        x = sum(np.sin(2 * np.pi * f * h * tt) * np.exp(-tt * (2.2 + h * 1.3)) / h ** 1.4 for h in (1, 2, 3, 4, 5))
        x *= np.minimum(1, tt / 0.004)
    elif kind == 'pad':
        x = sum(np.sin(2 * np.pi * f * d * tt + rng.uniform(0, 6)) for d in (0.997, 1.0, 1.004))
        x += 0.3 * sum(np.sin(2 * np.pi * 2 * f * d * tt) for d in (0.998, 1.003))
        x *= np.sin(np.pi * np.linspace(0, 1, n)) ** 1.5
    elif kind == 'sub':
        x = np.sin(2 * np.pi * f * tt) * np.minimum(1, tt / 0.05) * np.exp(-tt * 0.6)
    return x * amp


def note(name):
    names = {'C': -9, 'C#': -8, 'D': -7, 'D#': -6, 'E': -5, 'F': -4, 'F#': -3, 'G': -2, 'G#': -1, 'A': 0, 'A#': 1, 'B': 2}
    p, o = name[:-1], int(name[-1])
    return 440 * 2 ** ((names[p] + 12 * (o - 4)) / 12)


def pulse_kick():
    n = int(0.35 * SR + 1e-6)
    tt = np.arange(n) / SR
    f = 55 * (1 + 1.5 * np.exp(-tt * 30))
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 9)


