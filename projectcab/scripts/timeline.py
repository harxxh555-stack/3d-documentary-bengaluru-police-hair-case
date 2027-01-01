"""lays the 19 voice lines on the clock, writes tl.json (lines, words, mouth curves) and vo.wav (phone effect on the two phone voices)"""
import json, os, subprocess, tempfile, numpy as np, soundfile as sf
from lines import L
W = '/home/user/cabwork/vo/el/'; HERE = os.path.dirname(os.path.abspath(__file__)); SR = 48000; FPS = 30; TMP = os.path.join(tempfile.gettempdir(), 'cab_phone.wav'); J = json.load(open(W + 'times.json'))
# silence before each line: the long ones carry a silent picture beat (lock, dialling, mirror, brakes, ringing)
GAP = {'01': .12, '02': .26, '03': .28, '04': .88, '05': .20, '06': .40, '07': .42, '08': .08, '09': 1.15, '10': .26, '11': .34, '12': .22, '13': 1.05, '14': .22, '15': 1.45, '16': 1.25, '17': 1.85, '18': .45, '19': .45}; TAIL = 4.1; PHONE = ('cop', 'real'); RMS = {'09': .115, '15': .165, '14': .155, '16': .125}
def phone(x):
    sf.write(TMP, x, SR); return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', TMP, '-af', 'highpass=f=340,lowpass=f=3300,acompressor=threshold=-22dB:ratio=5:makeup=5dB,volume=1.05', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout, np.float32).copy()
t = 0; out = {}; buf = []
for i, who, hi, ro, ex in L:
    x, sr = sf.read(W + 'lines/%s.wav' % i); assert sr == SR; x = x * (RMS.get(i, .14) / np.sqrt(np.mean(x[np.abs(x) > .01] ** 2))); x = np.tanh(x * 1.15) / 1.15; t += GAP[i]; t0 = round(t * FPS) / FPS; d = len(x) / SR; env, br = [], []
    for k in range(int(d * FPS) + 2):
        s = x[max(0, int((k / FPS - .012) * SR)):int((k / FPS + .030) * SR)]; env.append(float(np.sqrt(np.mean(s ** 2))) if len(s) else 0); ok = len(s) > 200; sp = np.abs(np.fft.rfft(s * np.hanning(len(s)))) if ok else np.ones(4); fr = np.fft.rfftfreq(len(s), 1 / SR) if ok else np.ones(4); m = fr < 5000; br.append(float((sp[m] * fr[m]).sum() / (sp[m].sum() + 1e-9)) / 1600)
    env = np.array(env) / (np.percentile(env, 92) + 1e-9); w = J[i]['words']; r = ro.split(); out[i] = dict(who=who, t0=round(t0, 3), t1=round(t0 + d, 3), ro=ro, env=[round(float(min(1.15, v)), 2) for v in env], br=[round(min(2, v), 2) for v in br], words=[[round(t0 + a, 3), round(t0 + min(b, d), 3), q] for (a, b), q in zip(w, r)]); buf.append((t0, phone(x) if who in PHONE else x)); t = t0 + d - .06
T = round((t + TAIL) * FPS) / FPS; out['T'] = T; json.dump(out, open(HERE + '/tl.json', 'w')); y = np.zeros(int((T + .3) * SR))
for t0, x in buf: a = int(t0 * SR); y[a:a + len(x)] += x
sf.write(W + 'vo.wav', y, SR); print('TOTAL', T, ' '.join('%s %.2f-%.2f' % (k, v['t0'], v['t1']) for k, v in out.items() if k != 'T'))
