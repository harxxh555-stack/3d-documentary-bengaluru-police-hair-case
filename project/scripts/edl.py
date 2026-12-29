"""Edit decision list -> renders/timeline.json
Clip kinds: ('seq', dir, f0, f1)  frames f0..f1 (local numbering, inclusive) of renders/frames/<dir>
            ('hold', dir, frame, n, zoom)  freeze-frame n frames with slow push (zoom end factor)
            ('gen', name, n)  2D generated scene (s08 phone, s13 end card)
Each scene: name, clips, vo key (audio/vo/vo_<key>.wav) and graphics cues (in scene-local seconds)."""
import json, os
R = '/home/user/project'
FPS = 30
VO = json.load(open(R + '/audio/vo/vo.json'))

SCENES = [
 ('S01', [('seq', 's01a', 1, 126), ('seq', 's01b', 1, 164), ('hold', 's01b', 164, 8, 1.03)], 's01'),
 ('S02', [('seq', 's02a', 1, 110), ('seq', 's02b', 1, 114)], 's02'),
 ('S03', [('seq', 's03a', 1, 100), ('seq', 's03b', 1, 50), ('hold', 's03b', 50, 18, 1.05), ('seq', 's03c', 1, 54)], 's03'),
 ('S04', [('seq', 's04a', 1, 106), ('hold', 's04a', 106, 18, 1.04), ('seq', 's04b', 1, 104)], 's04'),
 ('S05', [('seq', 's05a', 1, 61), ('seq', 's05b', 1, 149), ('hold', 's05b', 149, 22, 1.05)], 's05'),
 ('S06', [('seq', 's06a', 1, 83), ('hold', 's06a', 83, 40, 1.05), ('seq', 's06b', 1, 102)], 's06'),
 ('S07', [('seq', 's07a', 1, 125), ('seq', 's07b', 1, 80), ('seq', 's07c', 1, 110), ('hold', 's07c', 110, 30, 1.04), ('seq', 's07d', 1, 155)], 's07'),
 ('S08', [('gen', 's08', 170)], 's08'),
 ('S09', [('seq', 's09', 1, 265)], 's09'),
 ('S10', [('seq', 's10', 1, 120)], 's10'),
 ('S11', [('seq', 's11a', 1, 64), ('seq', 's11b', 1, 66)], 's11'),
 ('S12', [('seq', 's12a', 1, 118), ('seq', 's12b', 1, 172)], 's12'),
 ('S13', [('gen', 's13', 90)], None),
]


def clip_len(c):
    if c[0] == 'seq':
        return c[3] - c[2] + 1
    if c[0] == 'hold':
        return c[3]
    return c[2]


def build():
    t = 0
    out = []
    vo_end = 0.0
    for name, clips, vk in SCENES:
        n = sum(clip_len(c) for c in clips)
        start = t / FPS
        sc = dict(name=name, f0=t, n=n, start=round(start, 3), dur=round(n / FPS, 3), clips=clips)
        if vk:
            vs = max(start - 0.35, vo_end + 0.2)
            sc['vo'] = dict(key=vk, start=round(vs, 3), dur=VO[vk]['dur'], spans=VO[vk]['spans'], lines=VO[vk]['lines'])
            vo_end = vs + VO[vk]['dur']
            sc['drift'] = round(vs - start, 2)
            sc['overrun'] = round(vo_end - (start + n / FPS), 2)
        out.append(sc)
        t += n
    json.dump(dict(fps=FPS, frames=t, scenes=out), open(R + '/renders/timeline.json', 'w'), ensure_ascii=False, indent=1)
    return out, t


if __name__ == '__main__':
    out, t = build()
    for s in out:
        print(s['name'], 'start %.2f dur %.2f' % (s['start'], s['dur']), 'drift', s.get('drift'), 'overrun', s.get('overrun'))
    print('total frames', t, 'sec', t / FPS)
