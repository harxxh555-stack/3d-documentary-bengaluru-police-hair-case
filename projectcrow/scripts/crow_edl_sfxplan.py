"""Edit list for the KAUWA ATM reel.  1 rendered frame = 1 video frame.  NSRC keeps a few spare frames per shot for the voice cut."""
FPS = 30
#      name  length(s) spare frames
_L = [('K1', 1.8, 6), ('K2', 1.7, 6), ('K3', 1.6, 8), ('K4', 1.2, 6), ('K5', 2.5, 8), ('K6', 1.7, 6), ('K7', 1.8, 10), ('K8', 2.4, 10), ('K9', 1.9, 8), ('K10', 1.5, 8),
      ('K11', 1.9, 10), ('K12', 1.2, 6), ('K13', 1.7, 8), ('K14', 4.0, 14), ('K15', 2.4, 10)]
NSRC = {n: round(l * FPS) + s for n, l, s in _L}
EDL = []; _t = 0.0
for n, l, s in _L:
    EDL.append((n, round(_t, 3), round(_t + l, 3), n, 1, 'fit')); _t += l
TOTAL_S = round(_t, 3)
ST = {e[0]: e[1] for e in EDL}; EN = {e[0]: e[2] for e in EDL}
def t_of(shot, f=1):
    e = [x for x in EDL if x[0] == shot][0]
    return e[1] + (f - e[4]) / FPS
def speed(n):
    return 1.0
