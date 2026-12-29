"""per-shot look changes applied in fogpass without rendering again"""
T = {
    'A1': dict(low=.10, high=.16, head=.7, sigma=.034, front=.10), 'E5': dict(low=.10, high=.16, head=.7, sigma=.034, front=.10),
    'W1': dict(patch=2.4, nscale=5.5, sigma=.080, follow=.80), 'A2': dict(wall=.8), 'A4': dict(wall=.06),
    'C1': dict(high=.10, front=.06, sigma=.018, solid=1, amb=[.062, .084, .121], exp=.35), 'C2': dict(high=.10, front=.06, sigma=.020, amb=[.066, .090, .130], exp=.3), 'C3': dict(high=1.6), 'A5': dict(truck=.40), 'H3': dict(haz=.55), 'L2': dict(low=.22, fog=.16, fogl=.5, front=.08, sigma=.040, exp=-.25), 'E4': dict(low=.4, fog=.4, front=.08), 'W5': dict(high=.32), 'K2': dict(high=.8),
}
def tune(shot, m):
    t = T.get(shot, {}); m['fog'].update({k: v for k, v in t.items() if k in ('sigma', 'near', 'amb', 'patch', 'sky', 'nscale', 'front', 'bloom', 'solid')})
    for L in m['lights']: L['I'] *= t.get(L['kind'], 1.0) * t.get('all', 1.0)
    if 'wall' in t: m['lights'] += [dict(L, kind='wall', I=L['I'] * t['wall']) for L in m['lights'] if L['kind'] == 'high']
    if 'follow' in t: m['fog']['flow'] = [t['follow'] * m['cam'][0][3], 0, 0]      # the fog patches drift past slower than the road
    if 'exp' in t: m['view'][2] = t['exp']
    return m
