"""cuts the four ElevenLabs recordings into 20 lines, lays them on the clock and writes tl.json (lines, words, mouth curves) and vo.wav.
Line 19 (second driver) is Chachu's own line 02 in a deeper voice, so the last line sounds like the first."""
import json, os, subprocess, tempfile, numpy as np, soundfile as sf
from lines import L
W = '/home/user/cabwork/v2/vo/'; HERE = os.path.dirname(os.path.abspath(__file__)); SR = 48000; FPS = 30
# word times from ElevenLabs, [start, end] per caption word
T = {
'01': ('golu', [(.152,.76),(.96,1.28),(1.32,1.6),(1.68,2.04)]), '04': ('golu', [(3.507,4.04),(4.24,4.52),(4.56,4.88),(4.92,4.96),(5.04,5.2),(5.28,5.56)]), '07': ('golu', [(6.867,7.48),(7.52,8.08),(8.16,8.32),(8.36,8.56),(8.64,9.0)]), '12': ('golu', [(10.307,11.0),(11.04,11.36),(11.44,11.8)]), '17': ('golu', [(13.973,14.04),(14.08,14.24),(14.32,14.84)]), '18': ('golu', [(16.16,16.84),(16.88,17.04),(17.12,17.28),(17.32,17.56),(17.6,17.68),(17.72,17.92),(18.0,18.48)]),
'02': ('chachu', [(.88,1.36),(1.44,1.72),(1.76,1.92),(1.96,2.24),(2.28,2.64),(2.68,2.88),(2.96,3.6)]), '05': ('chachu', [(4.933,5.32),(5.36,5.52),(5.56,5.68),(5.76,6.16)]), '10': ('chachu', [(7.333,7.52),(7.6,7.76),(7.84,8.24)]), '13': ('chachu', [(9.427,9.6),(9.76,10.0),(10.04,10.24),(10.32,10.96)]),
'03': ('riya', [(.08,.88),(.96,1.2),(1.28,1.44),(1.52,1.6),(1.68,2.08)]), '06': ('riya', [(3.424,3.6),(3.68,3.76),(3.84,4.04),(4.08,4.32),(4.36,4.56),(4.64,4.88),(4.92,5.2)]), '08': ('riya', [(6.08,6.4),(6.48,7.0),(7.12,7.28),(7.36,7.72),(7.92,8.12),(8.16,8.32),(8.4,9.28)]), '09': ('riya', [(9.76,10.48),(10.56,10.88),(10.96,11.6),(11.68,12.64)]), '11': ('riya', [(13.12,13.44),(13.52,14.08),(14.24,14.4),(14.48,14.56),(14.64,15.6)]), '14': ('riya', [(15.84,16.64),(16.68,17.36),(17.4,18.0)]),
'15': ('riya', [(19.64,20.24),(20.32,21.28),(21.32,21.76),(21.84,21.92),(21.96,22.24),(22.32,22.56),(22.6,22.76),(22.8,23.6)]), '20': ('riya', [(24.08,24.72)]), '16': ('police', [(.08,.24),(.32,.44),(.48,.56),(.6,1.28),(1.32,1.52),(1.56,1.8),(1.84,2.0),(2.08,2.64)]) }
GAP = {'01': .10, '02': .06, '03': 1.75, '04': .35, '05': .55, '06': .14, '07': .28, '08': .08, '09': .50, '10': .85, '11': .32, '12': 1.05, '13': .85, '14': 1.0, '15': 1.9, '16': .22, '17': .45, '18': 1.05, '19': .45, '20': .12}; TAIL = 2.0; RMS = {'15': .125, '17': .125, '20': .165, '11': .155}
def ff(x, af, n='v2_tmp.wav'): p = os.path.join(tempfile.gettempdir(), n); sf.write(p, x, SR); return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-af', af, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout, np.float32).copy()
A = {k: np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', W + k + '.mp3', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout, np.float32) for k in ('riya', 'golu', 'chachu', 'police')}; os.makedirs(W + 'lines', exist_ok=True)
def cut(i):
    """real start and end of a line: walk out from the first and last word while sound goes on (breath, laugh)"""
    k, w = T[i]; x = A[k]; nxt = [v[1][0][0] for v in T.values() if v[0] == k and v[1][0][0] > w[0][0] + .01]; prv = [v[1][-1][1] for v in T.values() if v[0] == k and v[1][-1][1] < w[0][0]]; lo, hi = max([0] + [p + .05 for p in prv]), (min(nxt) - .05 if nxt else len(x) / SR)
    e = np.sqrt(np.convolve(x ** 2, np.ones(960) / 960, 'same')); th = .035 * e[int(w[0][0] * SR):int(w[-1][1] * SR)].max(); a = int(w[0][0] * SR); b = int(w[-1][1] * SR)
    while a > lo * SR + 480 and e[a - 480:a].max() > th: a -= 480
    while b < hi * SR - 480 and e[b:b + 480].max() > th: b += 480
    a = max(int(lo * SR), a - 2400); b = min(int(hi * SR), b + 2400); y = x[a:b].copy(); y[:240] *= np.linspace(0, 1, 240); y[-1200:] *= np.linspace(1, 0, 1200); return y, [(round(s - a / SR, 3), round(t - a / SR, 3)) for s, t in w]
C = {i: cut(i) for i in T}; q = .82; C['19'] = (ff(C['02'][0], 'asetrate=%d,aresample=%d,atempo=%.4f,equalizer=f=180:t=q:w=1:g=3' % (SR * q, SR, 1 / q)), C['02'][1]); t = 0; out = {}; buf = []
for i, who, hi, ro in L:
    x, w = C[i]; r = ro.split(); assert len(w) == len(r), i; sf.write(W + 'lines/%s.wav' % i, x, SR); x = x * (RMS.get(i, .14) / np.sqrt(np.mean(x[np.abs(x) > .01] ** 2))); x = np.tanh(x * 1.15) / 1.15; t += GAP[i]; t0 = round(t * FPS) / FPS; d = len(x) / SR; env, br = [], []
    for k in range(int(d * FPS) + 2):
        s = x[max(0, int((k / FPS - .012) * SR)):int((k / FPS + .030) * SR)]; env.append(float(np.sqrt(np.mean(s ** 2))) if len(s) else 0); ok = len(s) > 200; sp = np.abs(np.fft.rfft(s * np.hanning(len(s)))) if ok else np.ones(4); fr = np.fft.rfftfreq(len(s), 1 / SR) if ok else np.ones(4); m = fr < 5000; br.append(float((sp[m] * fr[m]).sum() / (sp[m].sum() + 1e-9)) / 1600)
    env = np.array(env) / (np.percentile(env, 92) + 1e-9); out[i] = dict(who=who, t0=round(t0, 3), t1=round(t0 + d, 3), ro=ro, env=[round(float(min(1.15, v)), 2) for v in env], br=[round(min(2, v), 2) for v in br], words=[[round(t0 + a, 3), round(t0 + min(b, d), 3), z] for (a, b), z in zip(w, r)]); buf.append((t0, ff(x, 'highpass=f=340,lowpass=f=3300,acompressor=threshold=-22dB:ratio=5:makeup=5dB,volume=1.05') if who == 'cop' else x)); t = t0 + d - .06
TT = round((t + TAIL) * FPS) / FPS; out['T'] = TT; json.dump(out, open(HERE + '/tl.json', 'w')); y = np.zeros(int((TT + .3) * SR))
for t0, x in buf: a = int(t0 * SR); y[a:a + len(x)] += x
sf.write(W + 'vo.wav', y, SR); print('TOTAL', TT, ' '.join('%s %.2f-%.2f' % (k, v['t0'], v['t1']) for k, v in out.items() if k != 'T'))
