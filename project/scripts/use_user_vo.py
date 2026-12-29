"""Cut the user's ElevenLabs VO (one take, 12 paragraphs) into per-scene clips; rewrite audio/vo/vo.json.
Paragraph and line boundaries = measured pauses (see segmentation in this file)."""
import json, numpy as np, soundfile as sf, shutil, os
R = '/home/user/project'
a, sr = sf.read(R + '/audio/vo_user/bunty_full.wav')
# (paragraph start, end) and internal line-break pauses (start,end) per scene, seconds in the take
SEG = {
 's01': (0.00, 9.72, [(5.19, 5.61)]),
 's02': (10.34, 17.32, [(13.35, 13.79)]),
 's03': (17.87, 24.18, [(21.22, 21.71)]),
 's04': (24.69, 32.28, [(28.30, 28.85)]),
 's05': (32.73, 39.96, [(36.78, 37.12)]),
 's06': (40.38, 48.04, [(44.26, 44.76)]),
 's07': (48.46, 63.85, [(54.11, 54.58), (57.57, 57.96)]),
 's08': (64.28, 68.90, [(66.15, 66.31)]),
 's09': (69.41, 77.64, [(71.44, 72.09)]),
 's10': (78.10, 81.35, []),
 's11': (81.72, 85.36, []),
 's12': (85.83, 94.71, [(88.80, 90.43)]),
}
old = json.load(open(R + '/audio/vo/vo_v3.json'))
pre, post = 0.05, 0.18
out = {}
for sc, (s, e, br) in SEG.items():
    s0, e0 = max(0, s - pre), min(len(a) / sr, e + post)
    x = a[int(s0 * sr):int(e0 * sr)].copy()
    n = int(0.01 * sr); x[:n] *= np.linspace(0, 1, n); x[-n * 4:] *= np.linspace(1, 0, n * 4)
    sf.write(R + '/audio/vo/vo_%s.wav' % sc, x.astype(np.float32), sr)
    pts = [s] + [v for b in br for v in b] + [e]
    spans = [(round(pts[i] - s0, 3), round(pts[i + 1] - s0, 3)) for i in range(0, len(pts), 2)]
    assert len(spans) == len(old[sc]['spans']), sc
    out[sc] = dict(dur=round(len(x) / sr, 3), spans=spans, lines=old[sc]['lines'], source='ElevenLabs (user) Bunty')
    print(sc, out[sc]['dur'], spans)
json.dump(out, open(R + '/audio/vo/vo.json', 'w'), ensure_ascii=False, indent=1)
print('total', round(sum(v['dur'] for v in out.values()), 2))
