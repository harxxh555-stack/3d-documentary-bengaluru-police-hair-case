# finds the real start / end of each line in the sound and writes lines/ID.wav (48 kHz) + times.json
import json, os, subprocess, sys, numpy as np, soundfile as sf
sys.path.insert(0, '..'); from lines import L; from words import T
SR = 48000; A = {k: np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', k + '.mp3', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout, np.float32) for k in ('riya', 'golu', 'driver', 'police', 'real')}
os.makedirs('lines', exist_ok=True); J = {}
for i, who, hi, ro, ex in L:
    k, w = T[i]; assert len(w) == len(ro.split()), (i, len(w), len(ro.split())); x = A[k]; same = sorted(v[1][0][0] for v in T.values() if v[0] == k); nxt = [s for s in same if s > w[0][0] + .01]; prv = [v[1][-1][1] for v in T.values() if v[0] == k and v[1][-1][1] < w[0][0]]
    lo, hi_ = max([0] + [p + .05 for p in prv]), (nxt[0] - .05 if nxt else len(x) / SR); e = np.sqrt(np.convolve(x ** 2, np.ones(960) / 960, 'same')); th = .035 * e[int(w[0][0] * SR):int(w[-1][1] * SR)].max()
    a = int(w[0][0] * SR);                                                # walk back from the first word while sound goes on (breath, gasp), forward from the last
    while a > lo * SR and e[a - 480:a].max() > th: a -= 480
    b = int(w[-1][1] * SR)
    while b < hi_ * SR - 480 and e[b:b + 480].max() > th: b += 480
    a = max(int(lo * SR), a - 3360); b = min(int(hi_ * SR), b + 2880); y = x[a:b].copy(); y[:240] *= np.linspace(0, 1, 240); y[-1200:] *= np.linspace(1, 0, 1200); sf.write('lines/%s.wav' % i, y, SR); J[i] = dict(off=a / SR, words=[[round(s - a / SR, 3), round(t - a / SR, 3)] for s, t in w]); print(i, who, 'len %.2f  word1 %.2f  lastend %.2f  peak %.2f' % (len(y) / SR, J[i]['words'][0][0], J[i]['words'][-1][1], abs(y).max()))
json.dump(J, open('times.json', 'w'))
