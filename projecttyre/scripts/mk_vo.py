"""cut the recording into the phrases of tyre_edl.PIECES, speed each by RATE (pitch kept), place them on the reel clock"""
import subprocess, numpy as np, soundfile as sf, sys
sys.path.insert(0, '/home/user/projecttyre/scripts'); from tyre_edl import *
R = '/home/user/projecttyre/audio/'; SR = 48000; T_ = VO_END + 0.2; out = np.zeros(int(T_ * SR) + SR)
GAIN = {0: 1.25, 11: 1.2, 12: 1.25, 14: 1.3, 16: 1.5, 17: 1.3, 20: 1.35, 21: 1.35, 27: 1.6, 28: 1.15, 30: 2.4, 31: 3.2, 32: 2.2}      # softly spoken lines, for phone speakers
for i_, ((a, b), t) in enumerate(zip(PIECES, AT)):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(a), '-t', str(b - a), '-i', R + 'vo_src.wav', '-af', 'atempo=%s' % RATE, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout
    x = np.frombuffer(r, np.float32).copy(); n = int(0.008 * SR); x[:n] *= np.linspace(0, 1, n); x[-n:] *= np.linspace(1, 0, n); i = int(t * SR); out[i:i + len(x)] += np.clip(x * GAIN.get(i_, 1.0), -.97, .97)
sf.write(R + 'vo.wav', out[:int(T_ * SR)], SR); print('vo', round(T_, 3), 'voice ends', round(VO_END, 3)); print([round(x, 2) for x in AT])
