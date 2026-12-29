"""Edit list, KOHRE MEIN HIGH BEAM (Part 4), cut to the recorded voiceover.  1 rendered frame = 1 video frame."""
FPS = 30; EST = False; RATE = 1.10; GAP = 0.055
PIECES = [(0.0, 1.32), (1.72, 2.59), (2.83, 4.02), (4.25, 4.92), (5.15, 5.51),                      # 0..4 high beam jalaya | raasta gayab | safed deewar | uske peeche | TRUCK
          (5.99, 7.48), (7.70, 8.47), (8.75, 9.55),                                                  # 5..7 maybach ho | normal gaadi | dono andhi
          (10.01, 12.23), (12.28, 13.46), (13.81, 15.29), (15.53, 17.65),                            # 8..11 kohra matlab paani ki | boondein | light takraati | aankhon mein wapas
          (17.98, 18.74), (19.15, 20.64), (21.16, 22.97), (23.21, 24.73),                            # 12..15 doosri galti | hazard light | ruke ho | indicator nahi dikhta
          (25.16, 25.92), (26.31, 26.93), (27.12, 28.30), (28.70, 29.74), (30.03, 32.43),            # 16..20 karna kya | low beam | fog light on | speed kam | lambi doori
          (32.91, 33.75), (33.85, 35.22), (35.51, 36.86), (37.22, 38.11),                            # 21..24 kuch na dikhe | beech road | safe jagah | tab hazard on
          (38.58, 39.12), (39.47, 40.76), (41.15, 41.60), (41.66, 42.01), (42.49, 43.29), (43.71, 44.79)]     # 25..30 sach batao | hazard jalate ho | yes | ya no | save | agli subah
XG = {0: 0.09, 2: 0.09, 3: 0.10, 4: 0.26, 7: 0.14, 9: 0.09, 11: 0.14, 12: 0.10, 13: 0.10, 15: 0.14, 16: 0.12, 18: 0.10, 20: 0.12, 24: 0.14, 26: 0.12, 28: 0.14, 29: 0.09}
AT = []; _t = 0.0
for _i, (a, b) in enumerate(PIECES):
    AT.append(_t); _t += (b - a) + XG.get(_i, GAP)
AT = [x / RATE for x in AT]; VO_END = (_t - XG.get(len(PIECES) - 1, GAP)) / RATE
def W(t):
    """time in the raw recording -> time in the reel"""
    for (a, b), n in zip(PIECES, AT):
        if t <= b:
            return n + max(0.0, t - a) / RATE
    return VO_END
_q = lambda t: round(t * FPS) / FPS
WT = {k: W(v) for k, v in dict(high=0.52, gayab=2.10, deewar=3.62, truck=5.18, crore=6.28, maybach=6.82, normal=7.86, dono=8.78, andhi=9.12, kohra=10.32, hawa=11.16, paani=11.68, boond=13.02, light=14.05, takra=14.62, seedha=15.8, aankh=16.60, wapas=17.08, galti=18.30, chalti=19.18, hazard=20.02,
          lagta=21.80, ruke=22.40, indicator=23.62, nahi=24.24, kya=25.5, low=26.34, fog=27.30, on=28.03, speed=28.73, kam=29.36, aage=30.36, lambi=31.60, doori=32.14, dikhe=33.35, beech=33.96, ruko=34.76, safe=35.54, side=36.20, tab=37.26, haz2=37.46, on2=37.94, sach=38.61, haz3=39.88, jalate=40.26, yes=41.18, no=41.80, save=42.52, agli=44.0).items()}
e = -0.04
_C = [('A1', 0.0), ('A2', AT[1] + e), ('A3', AT[2] + e), ('A4', AT[3] + e), ('A5', AT[4] + e), ('C1', AT[5] + e), ('C2', AT[6] + e), ('C3', AT[7] + e),
      ('W1', AT[8] + e), ('W2', WT['hawa'] + e), ('W3', AT[9] + e), ('W4', AT[10] + e), ('W5', AT[11] + e), ('W6', WT['aankh'] + e),
      ('D1', AT[12] + e), ('D2', AT[13] + e), ('H1', AT[14] + e), ('H2', WT['ruke'] + e - .06), ('H3', AT[15] + e), ('H4', WT['nahi'] + e - .06), ('Q1', AT[16] + e), ('L1', AT[17] + e), ('L2', AT[18] + e), ('S1', AT[19] + e), ('S2', AT[20] + e), ('S3', WT['lambi'] + e),
      ('K1', AT[21] + e), ('K2', AT[22] + e), ('K3', AT[23] + e), ('K4', AT[24] + e), ('E1', AT[25] + e), ('E2', AT[26] + e), ('E3', AT[27] + e), ('E4', AT[29] + e), ('E5', AT[30] + e)]
TOTAL_S = _q(VO_END + 0.12)
EDL = [(n, _q(a), _q(_C[i + 1][1]) if i + 1 < len(_C) else TOTAL_S) for i, (n, a) in enumerate(_C)]
NCUT = {n: round((b - a) * FPS) for n, a, b in EDL}; NSRC = dict(NCUT); ST = {x[0]: x[1] for x in EDL}; EN = {x[0]: x[2] for x in EDL}
if __name__ == '__main__':
    print('TOTAL', TOTAL_S, 'frames', sum(NCUT.values())); print('  '.join('%s %.2f-%.2f %d' % (n, a, b, NCUT[n]) for n, a, b in EDL))
