"""Edit list, GAS LEAK reel, cut to the recorded voiceover.  1 rendered frame = 1 video frame."""
FPS = 30; EST = False; RATE = 1.0; GAP = 0.16
PIECES = [(0.34, 1.62), (1.83, 3.15),                 # 0,1   bas light ka switch dabaya | aur poora ghar ud gaya
          (3.61, 4.84), (4.84, 6.74),                 # 2,3   galti switch ki nahi | raat bhar leak hoti gas ki thi
          (6.98, 9.15), (9.25, 10.94),                # 4,5   cylinder ki gas hawa se bhaari hoti hai | isliye farsh par jamti rehti hai
          (11.41, 12.15), (12.38, 13.23),             # 6,7   chupchaap | poore kitchen mein
          (13.48, 15.60), (15.80, 16.60),             # 8,9   phir switch ke andar ek chhoti si chingaari | BOOM
          (16.90, 17.60), (17.72, 21.97),             # 10,11 aur wo badboo | gas ki apni nahi hai, jaan bujhkar milayi jaati hai, taaki aap bach sako
          (22.18, 25.50), (25.64, 28.47),             # 12,13 badboo aaye toh switch ko haath mat lagao, na on na off | regulator band karo, khidki kholo, aur bahar niklo
          (28.73, 29.78)]                             # 14    warna agli baar
XG = {0: .18, 1: .40, 2: .04, 3: .28, 4: .14, 5: .40, 6: .20, 7: .30, 8: .14, 9: .46, 10: .18, 11: .26, 12: .22, 13: .30}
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
WT = {k: W(v) for k, v in dict(bas=.38, light=.66, switch=1.00, dabaya=1.22, aur=1.86, poora=2.10, ghar=2.44, ud=2.70, gaya=2.90, galti=3.66, switch2=3.99, nahi=4.39, raat=4.89, bhar=5.31, leak=5.55, hoti=5.93, gas=6.13, ki=6.35, thi=6.49,
          cylinder=7.05, gas2=7.73, hawa=7.97, bhaari=8.45, hoti2=8.79, isliye=9.30, farsh=9.73, jamti=10.23, rehti=10.57, chup=11.47, poore=12.42, kitchen=12.71, phir=13.68, switch3=13.87, andar=14.17, ek=14.42, chhoti=14.60, si=14.99, ching=15.14, boom=15.86,
          aur2=16.93, wo=17.06, badboo=17.16, gas3=17.78, ki3=18.22, apni=18.34, nahi2=18.58, hai3=18.80, jaan=18.95, bujh=19.62, milayi=20.06, jaati=20.32, taaki=20.72, aap=21.08, bach=21.30, sako=21.58, badboo2=22.23, aaye=22.70, toh=22.88, switch4=23.04, haath=23.38, mat=23.64, lagao=23.78,
          na=24.08, on=24.46, na2=24.78, off=25.14, reg=25.70, band=26.20, karo=26.46, khidki=26.66, kholo=27.14, aur3=27.46, bahar=27.72, niklo=28.10, warna=28.80, agli=29.06, baar=29.40).items()}
e = -0.05
_C = [('A1', 0.0), ('A2', WT['dabaya'] - .10), ('A3', AT[1] + e), ('B1', AT[2] + e - .10), ('B2', AT[3] + e), ('C1', AT[4] + e - .06), ('C2', AT[5] + e), ('D1', AT[6] + e - .10), ('E1', AT[8] + e - .04), ('E2', WT['ek'] - .04), ('G1', WT['boom'] - .07),
      ('F1', AT[10] + e - .10), ('F2', AT[11] + e), ('F3', WT['jaan'] - .04), ('F4', WT['taaki'] - .04), ('H1', AT[12] + e - .04), ('H2', WT['na'] - .04), ('I1', AT[13] + e), ('I2', WT['khidki'] - .05), ('I3', WT['aur3'] - .04), ('J1', AT[14] + e - .08)]
TOTAL_S = _q(VO_END + 0.24)
EDL = [(n, _q(a), _q(_C[i + 1][1]) if i + 1 < len(_C) else TOTAL_S) for i, (n, a) in enumerate(_C)]
NCUT = {n: round((b - a) * FPS) for n, a, b in EDL}; NCUT['TH'] = 30; NSRC = dict(NCUT); ST = {x[0]: x[1] for x in EDL}; EN = {x[0]: x[2] for x in EDL}
if __name__ == '__main__':
    print('TOTAL', TOTAL_S, 'frames', sum(NCUT.values()) - 30); print('  '.join('%s %.2f-%.2f %d' % (n, a, b, NCUT[n]) for n, a, b in EDL))
    f = lambda t: (t - [a for n, a, b in EDL if a <= t][-1]) * FPS + 1
    print('  '.join('%s:%s@%d' % (k, [n for n, a, b in EDL if a <= t][-1], f(t)) for k, t in WT.items()))
