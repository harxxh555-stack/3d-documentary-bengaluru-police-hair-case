"""Edit list, PRESSURE COOKER reel, cut to the recorded voiceover.  1 rendered frame = 1 video frame."""
FPS = 30; EST = False; RATE = 1.0; GAP = 0.16
PIECES = [(0.09, 1.42), (1.80, 3.20),                          # 0,1   cooker ki seeti nahi baji | aur poora kitchen ud gaya
          (3.56, 4.96), (5.04, 6.90),                          # 2,3   galti cooker ki nahi | is chhote se chhed ki thi
          (7.28, 8.87), (9.10, 10.97), (11.21, 13.38),         # 4..6  andar paani bhaap banta hai | aur bhaap dhakkan ko dhakelti hai | lagbhag teen sau kilo ke zor se
          (13.69, 14.60), (14.86, 16.32),                      # 7,8   seeti ka kaam | extra bhaap bahar nikaalna
          (16.65, 19.76),                                      # 9     par daal ka ek daana phas gaya toh raasta band
          (20.03, 22.18), (22.50, 23.96),                      # 10,11 ab bachata hai sirf ye safety valve | aur agar wo bhi kharab ho
          (24.17, 25.00),                                      # 12    BOOM
          (25.20, 27.58), (27.82, 29.95),                      # 13,14 isliye dhakkan lagane se pehle chhed check karo | aur dhakkan kabhi zabardasti mat kholo
          (30.28, 31.33)]                                      # 15    warna agli baar
XG = {0: .20, 1: .40, 2: .08, 3: .24, 4: .16, 5: .16, 6: .30, 7: .16, 8: .28, 9: .22, 10: .22, 11: .20, 12: .34, 13: .20, 14: .24}
AT = []; _t = 0.06
for _i, (a, b) in enumerate(PIECES):
    AT.append(_t); _t += (b - a) + XG.get(_i, GAP)
AT = [x / RATE for x in AT]; VO_END = (_t - GAP) / RATE
def W(t):
    """time in the raw recording -> time in the reel"""
    for (a, b), n in zip(PIECES, AT):
        if t <= b: return n + max(0.0, t - a) / RATE
    return VO_END
_q = lambda t: round(t * FPS) / FPS
WT = {k: W(v) for k, v in dict(cooker=.12, seeti=.52, nahi=.92, baji=1.10, aur=1.84, poora=2.09, kitchen=2.47, ud=2.74, gaya=2.95, galti=3.61, nahi2=4.57, iss=5.08, chhote=5.39, chhed=6.05, thi=6.61,
          andar=7.33, paani=7.66, bhaap=8.00, banta=8.36, aur2=9.15, bhaap2=9.29, dhakkan=9.65, dhakelti=10.33, lagbhag=11.26, teen=11.90, sau=12.16, kilo=12.48, zor=12.92, seeti2=13.74, kaam=14.26, extra=14.91, bhaap3=15.30, bahar=15.56, nikaalna=15.88,
          par=16.70, daal=16.83, daana=17.73, phas=18.01, toh=18.59, raasta=18.83, band=19.23, ab=20.08, bachata=20.30, sirf=20.84, safety=21.38, valve=21.80, aur3=22.55, wo=22.90, kharab=23.24, ho=23.63, boom=24.21, isliye=25.25, dhakkan2=25.58, pehle=26.46, chhed2=26.74, check=27.12, karo=27.34, aur4=27.87, dhakkan3=28.01, kabhi=28.44, zabardasti=28.82, mat=29.47, kholo=29.61, warna=30.33, agli=30.62, baar=30.86).items()}
e = -0.05
_C = [('A1', 0.0), ('A2', AT[1] + e), ('A3', WT['ud'] - .02), ('B1', AT[2] + e - .12), ('B2', AT[3] + e), ('C1', AT[4] + e - .06), ('C2', AT[5] + e), ('C3', AT[6] + e), ('D1', AT[7] + e - .06), ('D2', AT[8] + e),
      ('E1', AT[9] + e - .04), ('E2', WT['daana'] + .10), ('E3', WT['toh'] - .03), ('F1', AT[10] + e), ('F2', AT[11] + e), ('G1', WT['boom'] - .05), ('H1', AT[13] + e - .04), ('H2', WT['pehle'] + .10), ('H3', AT[14] + e), ('I1', AT[15] + e - .06)]
TOTAL_S = _q(VO_END + 0.26)
EDL = [(n, _q(a), _q(_C[i + 1][1]) if i + 1 < len(_C) else TOTAL_S) for i, (n, a) in enumerate(_C)]
NCUT = {n: round((b - a) * FPS) for n, a, b in EDL}; NCUT['TH'] = 30; NSRC = dict(NCUT); ST = {x[0]: x[1] for x in EDL}; EN = {x[0]: x[2] for x in EDL}
if __name__ == '__main__':
    print('TOTAL', TOTAL_S, 'frames', sum(NCUT.values()) - 30); print('  '.join('%s %.2f-%.2f %d' % (n, a, b, NCUT[n]) for n, a, b in EDL))
    f = lambda t: (t - [a for n, a, b in EDL if a <= t][-1]) * FPS + 1
    print('  '.join('%s:%s@%d' % (k, [n for n, a, b in EDL if a <= t][-1], f(t)) for k, t in WT.items()))
