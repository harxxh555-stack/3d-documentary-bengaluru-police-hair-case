"""Edit list, PAHAAD PAR BRAKE FAIL, cut to the recorded voiceover.  1 rendered frame = 1 video frame."""
FPS = 30; EST = False; RATE = 1.09; GAP = 0.055
#          0 pahaad..fail  1 handbrake kheencha ghoom  2 par       3 3 crore ki maybach  4 seedhi ruk gayi  5 kyunki..sirf  6 pichhle pahiye  7 jaam, bahar     8 maybach mein..button  9 dabaye rakho   10 aur computer
PIECES = [(0.335, 2.09), (2.215, 4.56), (4.965, 5.14), (5.34, 6.71), (6.90, 7.78), (8.20, 9.90), (10.02, 11.07), (11.385, 14.10), (14.68, 16.52), (16.87, 17.58), (17.66, 18.48),
#          11 chaaron..      12 par          13 tumhari..      14 toh          15 pehle brake    16 pump karo    17 baar baar    18 pressure..      19 phir gear..    20 ek ek karke    21 engine khud..
          (18.60, 19.73), (20.30, 20.49), (20.605, 21.97), (22.31, 22.60), (23.185, 23.76), (23.86, 24.33), (24.59, 25.53), (25.835, 27.05), (27.51, 28.54), (28.895, 29.67), (29.98, 31.48),
#          22 ab handbrake   23 par dheere..  24 aur engine..   25 steering..     26 sach batao    27 tum bhi..      28 yes ya        29 no            30 save kar lo   31 kyunki ek din
          (31.98, 32.92), (33.205, 34.37), (34.715, 35.99), (36.23, 37.64), (38.145, 38.68), (39.07, 40.28), (40.645, 41.11), (41.225, 41.68), (42.20, 43.03), (43.40, 44.30)]
XG = {0: 0.09, 1: 0.10, 4: 0.12, 7: 0.10, 11: 0.10, 13: 0.09, 14: 0.12, 18: 0.09, 21: 0.09, 23: 0.09, 25: 0.10, 27: 0.09, 29: 0.12, 30: 0.09}      # a little more air after these pieces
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
# ---- word times on the reel clock (from the transcript of the tightened voice)
WT = dict(brake=0.46, fail=1.04, handbrake1=1.74, kheencha=2.28, normal=2.84, ghoom=3.40, teen=4.04, maybach=4.84, seedhi=5.45, ruk=5.84, kyunki=6.37, hb2=6.92, pichhle=7.94, pahiye=8.24, jaam=9.16, aur=9.68, control=10.34, bahar=11.02,
          maybach2=11.58, button=12.74, dabaye=13.32, computer=14.06, chaaron=14.82, par=15.95, tumhari=16.17, toh=17.51, pehle=17.89, pump=18.46, baar1=18.94, baar2=19.40, pressure=19.86, phir=21.06, neeche=21.44, lao=21.78, ek=22.05,
          engine=22.81, girayega=23.66, ab=24.27, dheere1=25.30, dheere2=25.84, aur2=26.33, band=26.80, mat=26.98, steering=27.56, bhaari=27.98, sach=28.94, tum=29.48, hb3=29.77, yes=30.67, no=31.2, save=31.68, ekdin=32.82)
e = -0.04
_C = [('H1', 0.0), ('H2', 0.70), ('H3', AT[1] + e), ('H4', WT['normal'] + e), ('M1', AT[2] + e), ('M2', AT[4] + e), ('R1', AT[5] + e), ('R2', AT[7] + e), ('D2', WT['aur'] + e), ('R3', 10.60), ('B1', AT[8] + e), ('B2', AT[9] + e), ('B3', AT[10] + e),
      ('D1', AT[12] + e), ('P1', AT[15] + e), ('P2', AT[18] + e), ('G1', AT[19] + e), ('G2', AT[20] + e), ('G3', AT[21] + e), ('S1', AT[22] + e), ('S2', WT['dheere1'] + e), ('K1', AT[24] + e), ('K2', AT[25] + e), ('E1', AT[26] + e), ('E2', WT['hb3'] + e), ('E4', AT[28] + e), ('E3', AT[30] + e)]
TOTAL_S = _q(VO_END + 0.15)
EDL = [(n, _q(a), _q(_C[i + 1][1]) if i + 1 < len(_C) else TOTAL_S) for i, (n, a) in enumerate(_C)]
TAIL = 0
NCUT = {n: round((b - a) * FPS) for n, a, b in EDL}; NSRC = {n: k + TAIL for n, k in NCUT.items()}
ST = {x[0]: x[1] for x in EDL}; EN = {x[0]: x[2] for x in EDL}
if __name__ == '__main__':
    print('TOTAL', TOTAL_S, 'frames', sum(NCUT.values())); print('  '.join('%s %.2f-%.2f %d' % (n, a, b, NCUT[n]) for n, a, b in EDL))
