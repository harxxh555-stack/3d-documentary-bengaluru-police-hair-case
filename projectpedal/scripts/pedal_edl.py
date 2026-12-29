"""Edit list for the GALAT PEDAL reel, cut to the recorded voiceover.  1 rendered frame = 1 video frame."""
FPS = 30; RATE = 1.07; GAP = 0.06
#          0 brake dabaya  1 par gaadi..    2 brake fail    3 nahi        4 pair hi galat  5 hadbadi     6 accelerator   7 par dimaag    8 gaadi bhaagi   9 darr ke       10 aur gaadi    11 sabse
PIECES = [(0.00, 0.84), (1.23, 2.58), (2.94, 3.80), (4.11, 4.99), (5.11, 6.57), (6.93, 8.92), (9.14, 10.62), (10.95, 13.34), (13.60, 14.52), (14.72, 16.25), (16.41, 17.82), (18.13, 19.34),
          (19.66, 21.05), (21.35, 23.09), (23.38, 24.92), (25.28, 26.44), (26.68, 27.57), (27.72, 28.79), (29.10, 30.57), (30.92, 31.79), (32.06, 35.00)]
#         12 driver ko     13 usse lagta   14 aisa ho      15 pair uthao   16 brake dhoondo 17 poora dabao 18 kabhi galat  19 yes ya no    20 sach bolna
AT = []; _t = 0.0
for a, b in PIECES:
    AT.append(_t); _t += (b - a) + GAP
AT = [x / RATE for x in AT]; VO_END = (_t - GAP) / RATE
def W(t):
    for (a, b), n in zip(PIECES, AT):
        if t <= b:
            return n + max(0.0, t - a) / RATE
    return VO_END
_q = lambda t: round(t * FPS) / FPS; e = -0.04
_C = [('P1', 0.0), ('P2', AT[1] + e), ('P3', AT[2] + e), ('P4', AT[3] + e), ('P5', AT[4] - 0.16), ('P6', AT[5] + e), ('P7', AT[6] + e), ('P8', AT[7] + e), ('P9', AT[8] + e), ('P10', AT[9] + e), ('P11', W(15.52)),
      ('P12', AT[10] + e), ('P13', W(17.02)), ('P14', AT[11] + e), ('P15', AT[12] + e), ('P16', AT[13] + e), ('P17', AT[14] + e), ('P18', AT[15] + e), ('P19', AT[16] + e), ('P20', W(28.42)), ('P21', AT[18] + 0.10),
      ('P22', AT[19] + e), ('P23', AT[20] + e), ('P24', W(33.50))]
TOTAL_S = _q(VO_END + 0.16)
EDL = [(n, _q(a), _q(_C[i + 1][1]) if i + 1 < len(_C) else TOTAL_S, n, 1, 'fit') for i, (n, a) in enumerate(_C)]
NSRC = {n: round((b - a) * FPS) for n, a, b, *_ in EDL}
ST = {x[0]: x[1] for x in EDL}; EN = {x[0]: x[2] for x in EDL}
def t_of(shot, f=1):
    return ST[shot] + (f - 1) / FPS
if __name__ == '__main__':
    print('TOTAL', TOTAL_S, sum(NSRC.values())); print(NSRC); print([round(x, 2) for x in AT])
