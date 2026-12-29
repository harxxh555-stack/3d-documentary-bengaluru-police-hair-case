"""Edit list, TYRE PHAT GAYA (Part 3), cut to the recorded voiceover.  1 rendered frame = 1 video frame."""
FPS = 30; EST = False; RATE = 1.10; GAP = 0.055
PIECES = [(0.03, 1.06), (1.36, 2.23), (2.62, 3.64), (3.85, 4.81), (5.28, 6.73), (6.95, 7.70), (7.99, 8.90), (9.27, 10.0), (10.06, 11.63), (11.86, 13.12), (13.33, 14.32),   # 0..10  speed | phat gaya | brake maara | ghoom | maybach ho | normal | same | kyunki | taraf khinchti | zor ka brake | khatam
          (14.86, 15.66), (16.0, 17.24), (17.44, 18.49), (18.64, 19.88), (20.29, 21.74), (21.79, 23.14), (23.42, 24.64), (25.07, 26.29), (26.54, 27.52), (27.67, 28.57),        # 11..20 toh | steering | dono haath | seedhi | accelerator | dheere | slow hogi | speed kam | halka brake | side mein
          (29.01, 30.37), (30.87, 32.23), (32.60, 33.25), (33.64, 35.40), (35.59, 36.16), (36.36, 36.82), (37.27, 37.80), (38.20, 39.52), (39.94, 40.70), (41.09, 41.88), (42.28, 42.56), (42.65, 43.30)]   # 21 phatta kyun | zyada nahi | kam hawa | garam | aur phir | BOOM | sach batao | hawa check | yes ya no | save | kyunki | kisi din
XG = {1: 0.10, 3: 0.11, 6: 0.12, 8: 0.09, 10: 0.13, 11: 0.12, 14: 0.09, 17: 0.10, 20: 0.13, 21: 0.10, 22: 0.09, 23: 0.12, 25: 0.09, 26: 0.20, 28: 0.09, 29: 0.14, 30: 0.09}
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
WT = {k: W(v) for k, v in dict(speed=0.48, tyre=1.59, phat=1.85, brake=3.10, ghoom=4.23, crore=5.54, maybach=6.04, normal=7.08, same=8.38, phate=10.06, taraf=10.74, khinchti=11.0, upar=11.86, zor=12.34, brake2=12.72, khatam=13.78, toh=14.88, kya=15.30, steering=16.0, kaske=16.40, pakdo=16.84,
          dono=17.46, haath=17.84, seedhi=19.0, acc=20.3, pair=21.28, dheere1=21.8, dheere2=22.2, hatao=22.66, khud=23.76, slow=24.1, skam=25.46, tab=26.56, halka=26.76, side=27.86, roko=28.34, phatta=29.68, zyada=31.2, nahi=32.0, kam=32.62, garam=34.6, phir=35.8, boom=36.38, sach=37.29, mahine=38.3, hawa=38.77, yes=39.96, no=40.45, save=41.11, din=42.9).items()}
e = -0.04
_C = [('A1', 0.0), ('A2', AT[1] + e), ('A3', AT[2] + e), ('A4', AT[3] + e), ('C1', AT[4] + e), ('C2', AT[5] + e), ('C3', AT[6] + e), ('W1', AT[7] + e), ('W2', WT['khinchti'] + e), ('W3', AT[9] + e), ('W4', AT[10] + e), ('Q1', AT[11] + e),
      ('S1', AT[12] + e), ('S2', AT[13] + e), ('S3', AT[14] + e), ('F1', AT[15] + e), ('F2', AT[16] + e), ('F3', AT[17] + e), ('B1', AT[18] + e), ('B2', AT[19] + e), ('B3', AT[20] + e),
      ('T1', AT[21] + e), ('T2', AT[22] + e), ('T3', AT[23] + e), ('T4', AT[24] + e), ('T5', AT[25] + e), ('E1', AT[27] + e), ('E2', AT[28] + e), ('E3', AT[29] + e), ('E4', AT[30] + e)]
TOTAL_S = _q(VO_END + 0.15)
EDL = [(n, _q(a), _q(_C[i + 1][1]) if i + 1 < len(_C) else TOTAL_S) for i, (n, a) in enumerate(_C)]
NCUT = {n: round((b - a) * FPS) for n, a, b in EDL}; NSRC = dict(NCUT); ST = {x[0]: x[1] for x in EDL}; EN = {x[0]: x[2] for x in EDL}
if __name__ == '__main__':
    print('TOTAL', TOTAL_S, 'frames', sum(NCUT.values())); print('  '.join('%s %.2f-%.2f %d' % (n, a, b, NCUT[n]) for n, a, b in EDL))
