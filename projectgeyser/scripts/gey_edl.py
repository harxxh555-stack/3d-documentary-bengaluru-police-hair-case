"""Edit list, GEYSER BLAST, cut to the recorded voiceover.  1 rendered frame = 1 video frame."""
FPS = 30; EST = False; RATE = 1.10; GAP = 0.055
PIECES = [(0.04, 1.30), (1.80, 2.86), (3.28, 4.38), (4.65, 5.20), (5.42, 7.66),              # 0..4 geyser on chhod diya | bathroom ud gaya | purana tha | nahi | chhota sa valve jaam tha
          (8.12, 9.42), (9.64, 11.14), (11.33, 12.06), (12.34, 13.43), (13.43, 13.88), (14.18, 14.99),     # 5..10 thermostat kharab hua | paani garam hota gaya | hota gaya | sau degree se bhi | upar | phir bhi ubla nahi
          (15.42, 17.86), (18.16, 20.06), (20.43, 21.59),                                      # 11..13 band tank ka pressure | safety valve nikaalta hai | par wo toh jaam tha
          (21.83, 22.62), (22.73, 24.58), (25.07, 27.21),                                      # 14..16 tank phata | paani ek pal mein bhaap | satrah sau guna
          (27.53, 28.10), (28.50, 29.86), (29.98, 31.21), (31.60, 32.61), (32.74, 33.59),      # 17..21 yaad rakhna | valve se paani tapke | band mat karna | geyser off karo | mechanic bulao
          (33.92, 35.54), (35.89, 36.77), (37.07, 37.80), (38.19, 39.18)]                      # 22..25 geyser abhi on hai | yes ya no | jaake dekho | kahin tumne bhi
XG = {0: .06, 1: .16, 2: .13, 3: .07, 4: .17, 5: .06, 6: .05, 7: .15, 8: .0, 9: .12, 10: .15, 11: .12, 12: .12, 13: .16, 14: .10, 15: .15, 16: .16, 17: .12, 18: .05, 19: .14, 20: .06, 21: .16, 22: .13, 23: .14, 24: .10}
AT = []; _t = 0.0
for _i, (a, b) in enumerate(PIECES):
    AT.append(_t); _t += (b - a) + XG.get(_i, GAP)
AT = [x / RATE for x in AT]; VO_END = _t / RATE - GAP / RATE
def W(t):
    """time in the raw recording -> time in the reel"""
    for (a, b), n in zip(PIECES, AT):
        if t <= b: return n + max(0.0, t - a) / RATE
    return VO_END
_q = lambda t: round(t * FPS) / FPS
WT = {k: W(v) for k, v in dict(on=.52, chhod=.84, bath=1.96, ud=2.40, purana=3.72, bas=5.46, chhota=5.98, valve=6.72, jaam=7.18, thermo=8.16, kharab=8.66, garam=10.05, hota=10.36, hota2=11.36, sau=12.42, degree=12.74, upar=13.50, ubla=14.48, nahi2=14.80,
          band=15.68, tank=16.04, pres=16.54, rok=17.20, pres2=18.36, safety=18.78, valve2=19.28, nikaal=19.56, jaam2=20.90, phata=22.12, paani=22.94, pal=23.70, bhaap=24.20, bhaap2=25.10, satrah=25.46, guna=26.14, phail=26.52,
          vpaani=29.04, tapke=29.28, use=30.0, band2=30.30, mat=30.70, off=31.96, karo=32.26, mech=32.88, bulao=33.28, tum=33.95, gey=34.32, abhi=34.72, on2=35.02, yes=35.92, no=36.50, dekho=37.42, kahin=38.20, tumne=38.50).items()}
e = -0.04
_C = [('A1', 0.0), ('A2', AT[1] + e), ('A3', WT['ud'] + e), ('B1', AT[2] + e), ('B2', AT[3] + e), ('B3', AT[4] + e), ('B4', WT['valve'] + e), ('C1', AT[5] + e), ('C2', AT[6] + e), ('C3', AT[7] + e),
      ('D1', AT[8] + e), ('D2', AT[10] + e), ('E1', AT[11] + e), ('E2', WT['pres'] + e), ('F1', AT[12] + e), ('F2', AT[13] + e), ('G1', AT[14] + e), ('G2', AT[15] + e), ('G3', WT['pal'] + e),
      ('H1', AT[16] + e), ('H2', WT['guna'] + e - .10), ('I1', AT[17] + e), ('I2', AT[18] + e), ('I3', AT[19] + e), ('I4', AT[20] + e), ('I5', AT[21] + e), ('J1', AT[22] + e), ('J2', AT[23] + e), ('K1', AT[24] + e), ('K2', AT[25] + e)]
TOTAL_S = _q(VO_END + 0.12)
EDL = [(n, _q(a), _q(_C[i + 1][1]) if i + 1 < len(_C) else TOTAL_S) for i, (n, a) in enumerate(_C)]
NCUT = {n: round((b - a) * FPS) for n, a, b in EDL}; NSRC = dict(NCUT); ST = {x[0]: x[1] for x in EDL}; EN = {x[0]: x[2] for x in EDL}
if __name__ == '__main__':
    print('TOTAL', TOTAL_S, 'frames', sum(NCUT.values())); print('  '.join('%s %.2f-%.2f %d' % (n, a, b, NCUT[n]) for n, a, b in EDL))
