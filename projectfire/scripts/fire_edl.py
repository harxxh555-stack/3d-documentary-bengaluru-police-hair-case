"""Edit list, BUILDING FIRE (10th floor) reel, short version cut to the voice (29 s).  1 rendered frame = 1 video frame.
Scenes rendered before the voice arrived keep their old timing (fire_edl_v1.py) and are entered at frame OFF + 1."""
FPS = 30
_W = """BUILDING .02 MEIN .42 AAG .58 LAGI .86-1.20 | AUR 1.64 TUM 1.76 10TH 1.92 FLOOR 2.18 PAR 2.42 HO! 2.56-2.80
LIFT? 3.19-3.60 | RUK 3.80 JAO! 3.98-4.24
BIJLI 4.50 GAYI 4.84-5.14 | TOH 5.34 LIFT 5.46 HI 5.74 TUMHARA 5.84 PINJRA 6.18 BAN 6.50 JAYEGI! 6.64-7.04
DARWAZA 7.46 CHHOO 7.90 KAR 8.10 DEKHO 8.24-8.60
GARAM 8.89 HAI? 9.16-9.40 | TOH 9.63 KHOLNA 9.74 MAT! 10.02-10.32
THANDA 10.62 HAI 10.90-11.10 | RAASTA 11.30 SAAF 11.58 HAI? 11.82-12.04 | SEEDHIYON 12.24 SE 12.66 NIKLO! 12.76-13.08
CORRIDOR 13.46 MEIN 13.80 DHUAAN? 13.92-14.30 | WAPAS 14.55 ANDAR! 14.80-15.18
GEELE 15.45 KAPDE 15.74 SE 16.04 HAR 16.22 DARAAR 16.48 BAND 16.80 KARO 17.08-17.36 | AUR 17.52 NEECHE 17.66 JHUK 17.94 JAO! 18.10-18.36
FIRE 18.73 BRIGADE 18.98 KO 19.26 CALL 19.36 KARO 19.54-19.84 | FLOOR 20.10 AUR 20.44 FLAT 20.60 NUMBER 20.86 BATAO! 21.10-21.46
KHIDKI 21.72 SE 22.00 CHAMAKDAAR 22.16 KAPDA 22.64 YA 22.94 PHONE 23.10 KI 23.38 TORCH 23.50 HILAO! 23.76-24.16
PAR 24.42 KOODNA 24.58 MAT! 24.98-25.40
DEKHO 25.74-26.14 | MADAD 26.41 AA 26.64 GAYI! 26.76-27.02
TUMHARI 27.38 BUILDING 27.66 MEIN 27.94 FIRE 28.10 EXIT 28.42 KAHAN 28.66 HAI? 28.90-29.20"""
WORDS = []
for _l in _W.split('\n'):
    for _p in _l.split('|'):
        _t = _p.split(); _w = _t[::2]; _s = _t[1::2]; _e = float(_s[-1].split('-')[1]); _a = [float(x.split('-')[0]) for x in _s]
        for j, x in enumerate(_w): WORDS.append((round(_a[j] - .02, 3), round((_a[j + 1] if j + 1 < len(_a) else _e) - .02, 3), x))
LINES = _W.split('\n'); AT = [float(l.split()[1].split('-')[0]) for l in LINES]; VO_END = 29.20
# moments the scenes and the sound wait for (names from the first version)
WT = {'0.tum': 1.64, '0.ho': 2.56, '2.ruk': 3.80, '3.gayi': 4.84, '4.chhoo': 8.10, '5.toh': 9.63, '7.bhara': 13.78, '11.flat': 20.60, '14.koodna': 24.87, '16.exit': 28.42, '12.dhoondhenge': 25.9}
_q = lambda t: round(t * FPS) / FPS
_C = [('S01', 0.0), ('S02', 1.59), ('S03', 2.30), ('S04', 2.90), ('S05', 3.75), ('S06', 4.46), ('S07', 7.41), ('S08', 8.84), ('S09', 10.57), ('S10', 12.19), ('S11', 13.41), ('S12', 14.50), ('S15', 15.40), ('S16', 16.20), ('S18', 17.47),
      ('S19', 18.68), ('S20', 20.05), ('S22', 21.67), ('S23', 22.97), ('S24', 24.37), ('S21', 25.69), ('S25', 26.25), ('S26', 27.33)]
TOTAL_S = _q(29.40)
OFF = {'S01': 2, 'S02': 14, 'S03': 12, 'S04': 16, 'S05': 0, 'S06': 1, 'S21': 45, 'S23': 1, 'S24': 45, 'S25': 4, 'S26': 37}
EDL = [(n, _q(a), _q(_C[i + 1][1]) if i + 1 < len(_C) else TOTAL_S) for i, (n, a) in enumerate(_C)]
NCUT = {n: round((b - a) * FPS) for n, a, b in EDL}; NSRC = {n: NCUT[n] + OFF.get(n, 0) for n in NCUT}; NCUT['TH'] = 30; ST = {x[0]: x[1] for x in EDL}; EN = {x[0]: x[2] for x in EDL}
if __name__ == '__main__':
    print('TOTAL', TOTAL_S, 'frames', sum(NCUT.values()) - 30); print('  '.join('%s %d' % (n, NCUT[n]) for n, a, b in EDL))
    import fire_edl_v1 as o, os
    for n in OFF: h = len(os.listdir('/home/user/projectfire/renders/frames/' + n)); print(n, 'uses', OFF[n] + 1, '-', NSRC[n], 'of', o.NCUT[n], 'rendered', h, '' if h >= NSRC[n] else '<-- MORE NEEDED')
