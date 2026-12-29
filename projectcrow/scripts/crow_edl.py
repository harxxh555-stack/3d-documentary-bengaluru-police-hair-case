"""Edit list for the KAUWA ATM reel, cut to the recorded voiceover.  1 rendered frame = 1 video frame.
PIECES: the spoken phrases kept from the recording (source seconds); long pauses are trimmed and the voice runs 7 % faster."""
FPS = 30; RATE = 1.07; GAP = 0.06; VO = True
PIECES = [(0.00, 2.00), (2.19, 4.34), (4.70, 5.10), (5.51, 7.44), (7.79, 8.93), (9.08, 10.69), (11.06, 13.71), (13.96, 15.09), (15.27, 16.99), (17.25, 17.96), (18.09, 18.81),
          (19.12, 20.26), (20.54, 22.35), (22.57, 24.95), (25.27, 25.88), (26.23, 27.38), (27.69, 28.51), (28.77, 29.52), (29.80, 35.02), (35.39, 36.41), (36.75, 37.05), (37.36, 38.10)]
AT = []; _t = 0.0
for a, b in PIECES:
    AT.append(_t); _t += (b - a) + GAP
AT = [x / RATE for x in AT]; VO_END = (_t - GAP) / RATE
def W(t):
    """source second -> reel second"""
    for (a, b), n in zip(PIECES, AT):
        if t <= b:
            return n + max(0.0, t - a) / RATE
    return VO_END
_q = lambda t: round(t * FPS) / FPS
#  name, start, source shot, first source frame
_C = [('K1', 0.0, 'K1', 1), ('K2', 2.0, 'K2', 1), ('K3', 3.9, 'K3', 1), ('K4', AT[3] + 0.78, 'K4', 1), ('K5', AT[4] - 0.04, 'K5', 1), ('K6', AT[6] - 0.04, 'K6', 1), ('K6B', AT[6] - 0.04 + 28 / 30, 'K6B', 1), ('K7', AT[6] + 1.72, 'K7', 1),
      ('K8', AT[8] - 0.04, 'K8', 26), ('K1B', AT[9] - 0.03, 'K1', 10), ('K2B', AT[10] - 0.03, 'K2', 18), ('K9', AT[11] - 0.04, 'K9', 1), ('K10', W(21.10), 'K10', 1), ('K11', AT[13] - 0.04, 'K11', 1),
      ('K12', AT[14] - 0.04, 'K12', 1), ('K13', AT[16] - 0.50, 'K13', 1), ('K14', AT[18] - 0.04, 'K14', 1), ('K14B', W(34.08), 'K14', 18), ('K15', AT[19] - 0.04, 'K15', 1)]
TOTAL_S = _q(VO_END + 0.24)
EDL = [(n, _q(a), _q(_C[i + 1][1]) if i + 1 < len(_C) else TOTAL_S, d, f, 'fit') for i, (n, a, d, f) in enumerate(_C)]
NSRC = dict(K1=60, K2=57, K3=56, K4=42, K5=83, K6=57, K6B=24, K7=64, K8=82, K9=65, K10=53, K11=76, K12=42, K13=68, K14=134, K15=82)      # shot length used by the animation
NEED = {}                                       # frames each source shot must have: (first, last)
for n, a, b, d, f, _ in EDL:
    l = f + round((b - a) * FPS) - 1; o = NEED.get(d, (f, l)); NEED[d] = (min(o[0], f), max(o[1], l))
    assert l <= NSRC[d], (n, l, NSRC[d])
ST = {e[0]: e[1] for e in EDL}; EN = {e[0]: e[2] for e in EDL}
def t_of(shot, f=1):
    e = [x for x in EDL if x[0] == shot][0]
    return e[1] + (f - e[4]) / FPS
def speed(n):
    return 1.0
if __name__ == '__main__':
    print('TOTAL', TOTAL_S); [print('%-5s %6.2f %6.2f  %3d f  from %s:%d' % (n, a, b, round((b - a) * 30), d, f)) for n, a, b, d, f, _ in EDL]; print(NEED, sum(b - a + 1 for a, b in NEED.values()))
