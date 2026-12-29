"""Edit list, SIM reel (new WhatsApp accounts need the SIM in the same phone), cut to the recorded voiceover.  1 rendered frame = 1 video frame."""
FPS = 30; EST = False; RATE = 1.0; GAP = 0.16
PIECES = [(0.03, 1.27), (1.46, 2.70), (3.05, 4.24),                                   # 0..2  1 january ke baad | naya whatsapp banaya | aur account bana hi nahi
          (4.62, 6.03), (6.22, 7.82),                                                 # 3,4   kyunki ab naya account | aapke sim se chipak jaayega
          (8.23, 9.86), (10.10, 12.92),                                               # 5,6   jis number se account banaoge | wahi sim usi phone mein hona zaroori hoga
          (13.28, 14.62), (14.86, 16.78), (16.98, 17.55),                             # 7..9  app khud check karega | ki sim sach mein is phone mein hai | ya nahi
          (17.83, 18.94), (19.28, 20.13), (20.18, 21.66),                             # 10..12 iska asli target | fake numbers | aur scam wale accounts
          (21.90, 22.82), (23.06, 23.68), (23.98, 25.06),                             # 13..15 purana account hai | ghabrao mat | filhaal chalta rahega
          (25.40, 26.97), (27.10, 28.54), (28.88, 29.55)]                             # 16..18 par naya account banana ho toh | sim saath mein daalna | warna
XG = {0: .17, 1: .24, 2: .34, 3: .14, 4: .34, 5: .20, 6: .30, 7: .20, 8: .18, 9: .28, 10: .24, 11: .05, 12: .30, 13: .22, 14: .24, 15: .30, 16: .12, 17: .30}
AT = []; _t = 0.04
for _i, (a, b) in enumerate(PIECES):
    AT.append(_t); _t += (b - a) + XG.get(_i, GAP)
AT = [x / RATE for x in AT]; VO_END = (_t - GAP) / RATE
def W(t):
    """time in the raw recording -> time in the reel"""
    for (a, b), n in zip(PIECES, AT):
        if t <= b: return n + max(0.0, t - a) / RATE
    return VO_END
_q = lambda t: round(t * FPS) / FPS
WT = {k: W(v) for k, v in dict(jan=.32, baad=1.00, wa=1.86, banaya=2.28, acc=3.24, bana=3.54, nahi=3.92, ab=4.92, naya2=5.26, acc2=5.54, sim=6.58, chipak=7.20, jaayega=7.50, number=8.52, acc3=8.96, banaoge=9.30, sim2=10.48, usi=10.78, phone=11.44, hona=11.90, zaroori=12.16, hoga=12.60,
          khud=13.62, check=13.92, karega=14.16, sim3=15.02, sach=15.26, isi=15.84, phone2=15.98, hai=16.42, nahi2=17.16, asli=18.12, target=18.40, fake=19.28, numbers=19.54, scam=20.36, wale=20.78, accs=21.02, purana=21.95, acc4=22.26, hai2=22.56, mat=23.50, chalta=24.38, rahega=24.76, naya3=25.60, acc5=25.96, banana=26.30, sim4=27.28, saath=27.62, daalna=28.20).items()}
e = -0.05
_C = [('A1', 0.0), ('A2', AT[1] + e), ('A3', WT['banaya'] + .12), ('B0', AT[3] + e), ('B1', AT[3] + e + .57), ('B2', AT[4] + e), ('B3', WT['chipak'] + e), ('C1', AT[5] + e), ('C2', AT[6] + e), ('C3', WT['usi'] + e), ('C4', WT['hona'] + .10),
      ('D1', AT[7] + e), ('D2', AT[8] + e), ('D3', WT['isi'] + e), ('E1', AT[10] + e), ('E2', AT[11] + e), ('E3', AT[12] + e + .04), ('F1', AT[13] + e), ('F2', AT[15] + e), ('G1', AT[16] + e), ('G2', AT[17] + e), ('G3', WT['saath'] + .10), ('H1', AT[18] + e - .12)]
TOTAL_S = _q(VO_END + 0.34)
EDL = [(n, _q(a), _q(_C[i + 1][1]) if i + 1 < len(_C) else TOTAL_S) for i, (n, a) in enumerate(_C)]
NCUT = {n: round((b - a) * FPS) for n, a, b in EDL}; NSRC = dict(NCUT); ST = {x[0]: x[1] for x in EDL}; EN = {x[0]: x[2] for x in EDL}
if __name__ == '__main__':
    print('TOTAL', TOTAL_S, 'frames', sum(NCUT.values())); print('  '.join('%s %.2f-%.2f %d' % (n, a, b, NCUT[n]) for n, a, b in EDL))
