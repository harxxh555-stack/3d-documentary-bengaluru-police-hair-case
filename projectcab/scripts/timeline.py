"""picks the takes, lays them on the clock, writes tl.json (lines, words, mouth curves) and vo.wav"""
import json, os, re, sys, subprocess, tempfile, numpy as np, soundfile as sf
W = '/home/user/cabwork/vo/'; from lines import L
SR = 48000; FPS = 30; TMP = os.path.join(tempfile.gettempdir(), 'cab_phone.wav')
TAKE = json.load(open(W + 'take.json')) if os.path.exists(W + 'take.json') else {}
GAP = {'01': .22, '02': .34, '03': .34, '04': .95, '05': .25, '06': .50, '07': .55, '08': .12, '09': 1.25, '10': .35, '11': .45, '12': .30, '13': 1.15, '14': .30, '15': 1.55, '16': 1.45, '17': 2.00, '18': .55, '19': .55}; TAIL = 4.2
PH = lambda c: c in ('cop', 'real')
def load(i):
    f = W + 'takes/%s_%d.wav' % (i, TAKE.get(i, 0)); x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout, np.float32).copy(); e = np.sqrt(np.convolve(x ** 2, np.ones(960) / 960, 'same')); on = np.where(e > .035 * e.max() + .002)[0]; a = max(0, on[0] - 1200); b = on[-1]
    # a long silence near the end = invented tail of the model
    q = np.where(np.diff(on) > .75 * SR)[0]; lim = TAKE.get('end' + i); b = int(lim * SR) if lim else (on[q[0]] if len(q) and on[q[0]] > .4 * SR and i not in ('17', '09') else b); x = x[a:b + 2400]; n = 400; x[:n] *= np.linspace(0, 1, n); x[-2400:] *= np.linspace(1, 0, 2400) ** 1.5; return x, a / SR, f
def words(ro, x, W_=None):
    w = ro.split(); e = np.sqrt(np.convolve(x ** 2, np.ones(960) / 960, 'same')); act = np.cumsum(e > .06 * e.max()).astype(float); act /= act[-1]; num = {'112?': 9, '4,': 4, '5,': 4, '2,': 3, '7!': 4}; l = np.array([num.get(q, len(re.sub(r'[^a-zA-Z]', '', q)) * .9 + 1.3) for q in w], float); c = np.r_[0, np.cumsum(l)] / l.sum(); t = [int(np.searchsorted(act, v)) / SR for v in c]; return [[round(t[k], 3), round(t[k + 1], 3), w[k]] for k in range(len(w))]
def main():
    t = 0; out = {}; total = 0; buf = []
    for i, who, hi, ro, ex in L:
        x, off, f = load(i); rms = np.sqrt(np.mean(x[np.abs(x) > .01] ** 2)); x = x * (.145 / rms); x = np.tanh(x * 1.15) / 1.15; t += GAP[i]; t0 = round(t * FPS) / FPS; d = len(x) / SR
        ne = int(d * FPS) + 2; env, br = [], []
        for k in range(ne):
            s = x[max(0, int((k / FPS - .012) * SR)):int((k / FPS + .030) * SR)]; r = float(np.sqrt(np.mean(s ** 2))) if len(s) else 0; env.append(r); sp = np.abs(np.fft.rfft(s * np.hanning(len(s)))) if len(s) > 200 else np.ones(4); fr = np.fft.rfftfreq(len(s), 1 / SR) if len(s) > 200 else np.ones(4); m = fr < 5000; br.append(float((sp[m] * fr[m]).sum() / (sp[m].sum() + 1e-9)) / 1600)
        env = np.array(env) / (np.percentile(env, 92) + 1e-9); out[i] = dict(who=who, t0=round(t0, 3), t1=round(t0 + d, 3), env=[round(float(min(1.15, v)), 2) for v in env], br=[round(min(2, v), 2) for v in br], words=[[round(a + t0, 3), round(b + t0, 3), w] for a, b, w in words(ro, x)], ro=ro); buf.append((t0, x, who)); t = t0 + d - .04
    T = round((t + TAIL) * FPS) / FPS; out['T'] = T; S = os.path.dirname(os.path.abspath(__file__)); json.dump(out, open(S + '/tl.json', 'w')); y = np.zeros(int((T + .5) * SR))
    for t0, x, who in buf:
        if PH(who): sf.write(TMP, x, SR); x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', TMP, '-af', 'highpass=f=340,lowpass=f=3300,acompressor=threshold=-22dB:ratio=5:makeup=5dB,volume=1.05', '-f', 'f32le', '-'], capture_output=True).stdout, np.float32).copy()
        a = int(t0 * SR); y[a:a + len(x)] += x
    sf.write(W + 'vo.wav', y, SR); print('TOTAL', T); print('  '.join('%s %.2f-%.2f' % (k, v['t0'], v['t1']) for k, v in out.items() if k != 'T'))
main()
