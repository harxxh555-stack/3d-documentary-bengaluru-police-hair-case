"""Verify every render frame the timeline needs exists and decodes; delete corrupt ones (re-render via render_all.sh)."""
import json, os
from PIL import Image
R = '/home/user/project'
TL = json.load(open(R + '/renders/timeline.json'))
need = {}
for s in TL['scenes']:
    for c in s['clips']:
        if c[0] == 'seq':
            need.setdefault(c[1], set()).update(range(c[2], c[3] + 1))
        elif c[0] == 'hold':
            need.setdefault(c[1], set()).add(c[2])
need.setdefault('s07d', set()).update(range(1, 156))
missing, bad = [], []
for d, fs in sorted(need.items()):
    for f in sorted(fs):
        p = R + '/renders/frames/%s/%04d.jpg' % (d, f)
        if not os.path.exists(p):
            missing.append(p); continue
        try:
            im = Image.open(p); im.load()
        except Exception:
            bad.append(p); os.remove(p)
print('missing', len(missing), 'corrupt(deleted)', len(bad))
by = {}
for p in missing:
    by.setdefault(p.split('/')[-2], 0); by[p.split('/')[-2]] += 1
print(by)
