"""Edit list, BARF PAR BRAKE (Part 5, black ice), cut to the recorded voiceover.  1 rendered frame = 1 video frame."""
FPS = 30; EST = False; RATE = 1.10; GAP = 0.055
PIECES = [(0.0, 1.31), (1.80, 2.90), (3.34, 4.04), (4.39, 5.02), (5.25, 6.72),                       # 0..4 barf par brake maara | gaadi ruki hi nahi | brake fail? | nahi | bilkul theek tha
          (7.14, 7.94), (8.48, 9.47), (9.80, 11.36), (11.79, 12.60), (12.86, 13.43), (13.54, 14.13), (14.24, 14.53),      # 5..11 road par thi | BLACK ICE | sheeshe jaisi patli barf | itni saaf | ki neeche ki | kaali road | dikhti hai
          (14.94, 17.01), (17.36, 18.96), (19.33, 22.81), (23.19, 24.75), (24.98, 25.81), (26.11, 26.98),                 # 12..17 driver ko lagta | tyre ki pakad gayab | dus guna | ghabra ke brake | steering ghumaya | ghoom gayi
          (27.39, 28.51), (28.98, 30.06), (30.36, 31.71), (31.98, 33.05), (33.16, 34.00),                                 # 18..22 phisle toh | accelerator chhodo | brake mat maaro | steering udhar | jahan jaana hai
          (34.40, 36.47), (36.57, 37.34), (37.75, 39.14), (39.50, 40.31), (40.75, 41.56), (41.85, 42.80)]                 # 23..28 teen crore maybach | khilona hai | new year pahaad | yes ya no | ja rahe ho toh | mat bhoolna
XG = {1: 0.10, 2: 0.10, 4: 0.13, 5: 0.11, 6: 0.13, 8: 0.05, 9: 0.02, 10: 0.02, 11: 0.13, 13: 0.14, 14: 0.12, 17: 0.16, 18: 0.12, 19: 0.10, 20: 0.10, 21: 0.02, 22: 0.14, 23: 0.02, 24: 0.14, 25: 0.11, 26: 0.12}
AT = []; _t = 0.0
for _i, (a, b) in enumerate(PIECES):
    AT.append(_t); _t += (b - a) + XG.get(_i, GAP)
AT = [x / RATE for x in AT]; VO_END = (_t - XG.get(len(PIECES) - 1, GAP)) / RATE
def W(t):
    """time in the raw recording -> time in the reel"""
    for (a, b), n in zip(PIECES, AT):
        if t <= b: return n + max(0.0, t - a) / RATE
    return VO_END
_q = lambda t: round(t * FPS) / FPS
WT = {k: W(v) for k, v in dict(brake=0.50, maara=0.96, ruki=2.24, nahi=2.68, fail=3.70, thik=6.10, black=8.50, ice=8.95, sheeshe=9.82, patli=10.56, barf=11.00, saaf=12.10, road=15.95, bas=16.25, geeli=16.50, tyre=17.38, pakad=18.0, gayab=18.45, rukne=20.18, dus=20.86, guna=21.12, zyada=21.58, doori=21.98,
          le=22.20, zor=23.74, brk2=24.20, steer=25.0, ghumaya=25.40, ghoom=26.46, yaad=27.92, acc=29.0, chhodo=29.66, jhatke=30.38, mat=31.10, maaro=31.32, udhar=32.60, jaana=33.45, teen=34.42, maybach=35.20, khilona=36.72, newyear=37.78, pahaad=38.35, yes=39.52, no=40.02, ja=40.78, mat2=42.15).items()}
e = -0.04
_C = [('A1', 0.0), ('A2', AT[1] + e), ('A3', AT[2] + e), ('A4', AT[3] + e), ('B1', AT[5] + e), ('B2', AT[6] + e), ('B3', AT[7] + e), ('B4', AT[8] + e), ('B5', AT[9] + e),
      ('C1', AT[12] + e), ('C2', WT['road'] + e), ('C3', AT[13] + e), ('C4', WT['gayab'] + e - .06), ('D1', AT[14] + e), ('D2', WT['dus'] + e), ('D3', WT['doori'] + e),
      ('E1', AT[15] + e), ('E2', WT['zor'] + e), ('E3', AT[16] + e), ('E4', AT[17] + e), ('F1', AT[18] + e), ('F2', AT[19] + e), ('F3', AT[20] + e), ('F4', AT[21] + e), ('F5', AT[22] + e - .10),
      ('G1', AT[23] + e), ('G2', AT[24] + e), ('H1', AT[25] + e), ('H2', AT[26] + e), ('H3', AT[27] + e), ('H4', AT[28] + e)]
TOTAL_S = _q(VO_END + 0.12)
EDL = [(n, _q(a), _q(_C[i + 1][1]) if i + 1 < len(_C) else TOTAL_S) for i, (n, a) in enumerate(_C)]
NCUT = {n: round((b - a) * FPS) for n, a, b in EDL}; NSRC = dict(NCUT); ST = {x[0]: x[1] for x in EDL}; EN = {x[0]: x[2] for x in EDL}
if __name__ == '__main__':
    print('TOTAL', TOTAL_S, 'frames', sum(NCUT.values())); print('  '.join('%s %.2f-%.2f %d' % (n, a, b, NCUT[n]) for n, a, b in EDL))
