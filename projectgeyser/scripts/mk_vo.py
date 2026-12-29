"""cut the recording into the phrases of gey_edl.PIECES, speed each by RATE (pitch kept), place them on the reel clock"""
import subprocess, numpy as np, soundfile as sf, sys
sys.path.insert(0, '/home/user/projectgeyser/scripts'); from gey_edl import *
R = '/home/user/projectgeyser/audio/'; SR = 48000; T_ = VO_END + 0.2; out = np.zeros(int(T_ * SR) + SR)
GAIN = {7: 1.35, 8: 3.3, 9: 7.0, 10: 5.4, 24: 3.9, 25: 5.6}
for i_, ((a, b), t) in enumerate(zip(PIECES, AT)):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(a), '-t', str(b - a), '-i', R + 'vo_src.wav', '-af', 'atempo=%s' % RATE, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout
    x = np.frombuffer(r, np.float32).copy(); n = int(0.008 * SR); x[:n] *= np.linspace(0, 1, n); x[-n:] *= np.linspace(1, 0, n); i = int(t * SR); out[i:i + len(x)] += np.clip(x * GAIN.get(i_, 1.0), -.97, .97)
sf.write(R + 'vo.wav', out[:int(T_ * SR)], SR); print('vo', round(T_, 3), 'voice ends', round(VO_END, 3)); print([round(x, 2) for x in AT])
