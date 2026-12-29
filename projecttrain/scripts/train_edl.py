"""Edit decision list for the last-coach X reel, cut to the recorded voiceover (28.68 s).  1 rendered frame = 1 video frame."""
FPS = 30
#      name   start  end    source first-source-frame
_C = [('T1', 0.00, 1.90, 'T1', 1), ('TZ', 1.90, 3.20, 'T9', 20), ('T2', 3.20, 5.00, 'T2', 1), ('T2B', 5.00, 6.30, 'T2B', 1),
      ('T3', 6.30, 7.50, 'T3', 2), ('T3B', 7.50, 9.60, 'T3B', 2), ('T4', 9.60, 13.20, 'T4', 2), ('T5', 13.20, 15.00, 'T5', 1),
      ('T6', 15.00, 17.20, 'T6', 1), ('T7', 17.20, 19.70, 'T7', 2), ('T9', 19.70, 22.00, 'T9', 2), ('T8', 22.00, 22.95, 'T8', 1),
      ('T8B', 22.95, 25.80, 'T8B', 1), ('T10', 25.80, 28.60, 'T10', 2)]
EDL = [(n, a, b, d, f, 'fit') for n, a, b, d, f in _C]
NSRC = dict(T1=60, T2=56, T2B=41, T3=38, T3B=65, T4=110, T5=56, T6=68, T7=77, T9=71, T8=31, T8B=88, T10=86)
for n, a, b, d, f, _ in EDL:
    assert f + round((b - a) * FPS) - 1 <= NSRC[d], (n, NSRC[d])
VO = False
def W(t):
    return t
TOTAL_S = EDL[-1][2]
def _e(name):
    return [x for x in EDL if x[0] == name][0]
def speed(name):
    return 1.0
ST = {e[0]: e[1] for e in EDL}
EN = {e[0]: e[2] for e in EDL}
def t_of(shot, f=1):
    e = _e(shot)
    return e[1] + (f - e[4]) / FPS
SNAP = t_of('T5', 32); SEEN = t_of('T4', 24); GONE = 18.50; SHOCK = t_of('T9', 11)
