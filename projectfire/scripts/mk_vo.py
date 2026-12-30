"""cut the recording into the phrases of fire_edl.PIECES, speed each by RATE (pitch kept), place them on the reel clock"""
import subprocess, numpy as np, soundfile as sf, sys
sys.path.insert(0, '/home/user/projectfire/scripts'); from fire_edl import *
R = '/home/user/projectfire/audio/'; SR = 48000; T_ = VO_END + 0.2; out = np.zeros(int(T_ * SR) + SR)
GAIN = {0: 1.1, 2: 1.25, 3: 1.25, 4: 1.45, 5: 1.75, 6: 3.6, 7: 2.9, 8: 1.9, 9: 1.05, 10: 1.1, 11: 1.12, 12: 1.15, 14: 1.7}
for i_, ((a, b), t) in enumerate(zip(PIECES, AT)):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(a), '-t', str(b - a), '-i', R + 'vo_src.wav', '-af', 'atempo=%s' % RATE, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout
    x = np.frombuffer(r, np.float32).copy(); n = int(0.008 * SR); x[:n] *= np.linspace(0, 1, n); x[-n:] *= np.linspace(1, 0, n); i = int(t * SR); out[i:i + len(x)] += np.clip(x * GAIN.get(i_, 1.0), -.97, .97)
sf.write(R + 'vo.wav', out[:int(T_ * SR)], SR); print('vo', round(T_, 3), 'voice ends', round(VO_END, 3)); print([round(x, 2) for x in AT])
