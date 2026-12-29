"""cut the recording into the phrases of chain_edl.PIECES, speed each by RATE (pitch kept), place them on the reel clock"""
import subprocess, numpy as np, soundfile as sf, sys
sys.path.insert(0, '/home/user/projectchain/scripts'); from chain_edl import *
R = '/home/user/projectchain/audio/'; SR = 48000; out = np.zeros(int(TOTAL_S * SR) + SR)
for (a, b), t in zip(PIECES, AT):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(a), '-t', str(b - a), '-i', R + 'vo_src.wav', '-af', 'atempo=%s' % RATE, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout
    x = np.frombuffer(r, np.float32).copy(); n = int(0.008 * SR); x[:n] *= np.linspace(0, 1, n); x[-n:] *= np.linspace(1, 0, n); i = int(t * SR); out[i:i + len(x)] += x
sf.write(R + 'vo.wav', out[:int(TOTAL_S * SR)], SR); print('vo', TOTAL_S)
