# Post-grade for T7: pale over-exposed flame regions -> fire gradient (yellow core, orange body, red-brown edges).
import sys, numpy as np
from PIL import Image
def grade(im):
    a = np.asarray(im).astype(np.float32) / 255.0
    L = a @ np.array([0.3, 0.55, 0.15], np.float32)
    mx = a.max(-1); mn = a.min(-1); sat = (mx - mn) / np.maximum(mx, 1e-4)
    m = np.clip((L - 0.42) / 0.3, 0, 1) * np.clip((0.75 - sat) / 0.5, 0, 1)    # bright, desaturated = flame/smoke glow
    t = (np.clip((L - 0.5) / 0.5, 0, 1) ** 1.3)[..., None]
    lo = np.array([0.85, 0.30, 0.06], np.float32); mid = np.array([1.0, 0.55, 0.12], np.float32); hi = np.array([1.0, 0.86, 0.45], np.float32)
    fire = np.where(t < 0.5, lo + (mid - lo) * (t / 0.5), mid + (hi - mid) * ((t - 0.5) / 0.5))
    fire = fire * (0.55 + 0.6 * L[..., None])
    o = a * (1 - m[..., None]) + np.clip(fire, 0, 1) * m[..., None]
    return Image.fromarray((np.clip(o, 0, 1) * 255).astype(np.uint8))
if __name__ == '__main__':
    src, dst = sys.argv[1], sys.argv[2]
    grade(Image.open(src).convert('RGB')).save(dst, quality=94)
