"""cuts the five ElevenLabs recordings into 18 lines, lays them on the clock and writes tl.json (lines, words, mouth curves) and vo.wav."""
import json, os, subprocess, tempfile, numpy as np, soundfile as sf
from lines import L
W = '/home/user/cabwork/v3/vo/'; HERE = os.path.dirname(os.path.abspath(__file__)); SR = 48000; FPS = 30
# word times from ElevenLabs, [start, end] per caption word
T = {
'01': ('golu', [(.16,.80),(1.04,1.28),(1.32,1.40),(1.44,1.60),(1.68,1.92),(2.0,2.28)]), '07': ('golu', [(3.76,4.28),(4.48,5.24),(5.52,5.88),(5.92,6.08),(6.12,6.24),(6.28,6.64),(6.72,6.92),(6.96,7.16)]), '10': ('golu', [(8.40,9.0),(9.20,9.52),(9.56,9.84),(9.92,10.08),(10.16,10.42)]), '15': ('golu', [(11.52,12.48),(12.72,13.0),(13.04,13.2),(13.36,13.64),(13.68,13.84),(13.92,14.08),(14.16,14.47)]),
'03': ('chachu', [(.08,.28),(.32,.48),(.56,.96),(1.0,1.24),(1.28,1.64),(1.68,1.80),(1.84,2.0),(2.08,2.32)]), '04': ('chachu', [(3.68,3.92),(4.16,4.56),(4.64,4.88),(4.92,5.04),(5.08,5.32),(5.34,5.76)]), '14': ('chachu', [(7.24,7.48),(7.52,7.60),(7.64,7.80),(7.84,8.32),(8.40,8.52),(8.56,8.72),(8.80,8.85),(8.88,9.28)]), '16': ('chachu', [(10.62,11.52)]),
'02': ('riya', [(.08,.32),(.40,.64),(.72,1.12),(1.12,1.28),(1.36,1.52),(1.56,1.80)]), '05': ('riya', [(3.253,3.44),(3.52,4.08),(4.32,4.72),(4.88,5.12),(5.20,5.40),(5.44,5.64),(5.68,5.76),(5.80,6.0),(6.08,6.20)]), '06': ('riya', [(7.44,7.96),(8.08,8.40),(8.44,9.08),(9.28,9.72),(9.84,10.36),(10.40,10.76)]), '09': ('riya', [(11.92,12.48),(12.64,12.92),(12.96,13.12),(13.16,13.36),(13.44,13.493),(13.52,13.80),(13.84,14.267),(14.293,14.60),(14.64,15.0)]),
'11': ('riya', [(16.08,16.36),(16.40,16.92)]), '11b': ('riya', [(16.96,17.20),(17.36,17.56),(17.60,17.72),(17.76,18.12)]), '12': ('riya', [(19.20,19.88),(19.92,20.08),(20.12,20.32),(20.40,21.0),(21.04,21.48),(21.52,21.60),(21.64,21.84),(21.92,22.72)]), '17': ('riya', [(23.201,23.521),(23.561,24.481),(24.561,24.761),(24.801,24.921),(24.961,25.161),(25.201,25.70)]),
'08': ('bhai', [(.08,.40),(.56,.84),(.88,1.48),(1.68,1.96),(2.0,2.72)]), '13': ('para', [(.288,.48),(.64,.88),(.96,1.12),(1.14,1.36),(1.44,2.08),(2.16,2.32),(2.48,2.64),(2.72,2.88),(2.96,3.76)]) }
GAP = {'01': .14, '02': .12, '03': .70, '04': .10, '05': .80, '06': .16, '07': .75, '08': .30, '09': .02, '10': .40, '11': .22, '11b': .95, '12': .78, '13': 2.2, '14': .50, '15': 1.65, '16': 2.2, '17': .95}; TAIL = 2.3; RMS = {'12': .120, '16': .115, '17': .120, '15': .125, '01': .150, '09': .155}
def ff(x, af, n='v2_tmp.wav'): p = os.path.join(tempfile.gettempdir(), n); sf.write(p, x, SR); return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-af', af, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout, np.float32).copy()
A = {k: np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', W + k + '.mp3', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout, np.float32) for k in ('riya', 'golu', 'chachu', 'bhai', 'para')}; os.makedirs(W + 'lines', exist_ok=True)
def cut(i):
    """real start and end of a line: walk out from the first and last word while sound goes on (breath, laugh)"""
    k, w = T[i]; x = A[k]; nxt = [v[1][0][0] for v in T.values() if v[0] == k and v[1][0][0] > w[0][0] + .01]; prv = [v[1][-1][1] for v in T.values() if v[0] == k and v[1][-1][1] < w[0][0]]; lo, hi = max([0] + [p + .05 for p in prv]), (min(nxt) - .05 if nxt else len(x) / SR)
    e = np.sqrt(np.convolve(x ** 2, np.ones(960) / 960, 'same')); th = .035 * e[int(w[0][0] * SR):int(w[-1][1] * SR)].max(); a = int(w[0][0] * SR); b = int(w[-1][1] * SR)
    while a > lo * SR + 480 and e[a - 480:a].max() > th: a -= 480
    while b < hi * SR - 480 and e[b:b + 480].max() > th: b += 480
    a = max(int(lo * SR), a - 2400); b = min(int(hi * SR), b + 2400); y = x[a:b].copy(); y[:240] *= np.linspace(0, 1, 240); y[-1200:] *= np.linspace(1, 0, 1200); return y, [(round(s - a / SR, 3), round(t - a / SR, 3)) for s, t in w]
C = {i: cut(i) for i in T}; t = 0; out = {}; buf = []
for i, who, hi, ro in L:
    x, w = C[i]; r = ro.split(); assert len(w) == len(r), i; sf.write(W + 'lines/%s.wav' % i, x, SR); x = x * (RMS.get(i, .14) / np.sqrt(np.mean(x[np.abs(x) > .01] ** 2))); x = np.tanh(x * 1.15) / 1.15; t += GAP[i]; t0 = round(t * FPS) / FPS; d = len(x) / SR; env, br = [], []
    for k in range(int(d * FPS) + 2):
        s = x[max(0, int((k / FPS - .012) * SR)):int((k / FPS + .030) * SR)]; env.append(float(np.sqrt(np.mean(s ** 2))) if len(s) else 0); ok = len(s) > 200; sp = np.abs(np.fft.rfft(s * np.hanning(len(s)))) if ok else np.ones(4); fr = np.fft.rfftfreq(len(s), 1 / SR) if ok else np.ones(4); m = fr < 5000; br.append(float((sp[m] * fr[m]).sum() / (sp[m].sum() + 1e-9)) / 1600)
    env = np.array(env) / (np.percentile(env, 92) + 1e-9); out[i] = dict(who=who, t0=round(t0, 3), t1=round(t0 + d, 3), ro=ro, env=[round(float(min(1.15, v)), 2) for v in env], br=[round(min(2, v), 2) for v in br], words=[[round(t0 + a, 3), round(t0 + min(b, d), 3), z] for (a, b), z in zip(w, r)]); buf.append((t0, ff(x, 'highpass=f=340,lowpass=f=3300,acompressor=threshold=-22dB:ratio=5:makeup=5dB,volume=1.05') if who == 'cop' else x)); t = t0 + d - .06
TT = round((t + TAIL) * FPS) / FPS; out['T'] = TT; json.dump(out, open(HERE + '/tl.json', 'w')); y = np.zeros(int((TT + .3) * SR))
for t0, x in buf: a = int(t0 * SR); y[a:a + len(x)] += x
sf.write(W + 'vo.wav', y, SR); print('TOTAL', TT, ' '.join('%s %.2f-%.2f' % (k, v['t0'], v['t1']) for k, v in out.items() if k != 'T'))
