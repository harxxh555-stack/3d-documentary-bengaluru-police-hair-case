"""Edit list, BUILDING FIRE (10th floor) reel.  1 rendered frame = 1 video frame.
EST = True: no voice yet, the timing is estimated from the text.  When the voice arrives put (start, end) of every line in PIECES and the word times in WX."""
import re
FPS = 30; EST = True; GAP = .20
LINES = ["Building mein AAG lagi aur tum 10th floor par ho!", "Kaise bachoge?", "Lift ki taraf bhaage? RUK JAO!", "Bijli gayi toh lift hi tumhara PINJRA ban jayegi!",
         "Toh seedhiyan? Pehle darwaza chhoo kar dekho", "GARAM hai? Toh kholna mat!", "Thanda hai aur raasta saaf hai toh seedhiyon se neeche niklo.",
         "Lekin corridor mein dhuaan bhara hai toh wapas ANDAR!", "Ab dhuaan darwaze ke neeche se ghusne laga kya karoge?", "Kapde geele karo aur har daraar BAND kar do!",
         "Phir bhi dhuaan aa raha hai? Neeche jhuk jao saaf hawa farsh ke paas hoti hai.", "Fire brigade ko call karo floor aur flat number batao!", "Par itne dhuein mein wo tumhe DHOONDHENGE kaise?",
         "Khidki par jao aur chamakdaar kapda ya phone ki TORCH hilao!", "Aur chahe kuch bhi ho khidki se KOODNA MAT!", "Dekho madad aa gayi!", "Ab batao tumhari building mein fire exit kahan hai?"]
PIECES = None; WX = {}
def _est():
    P, t = [], .06
    for L in LINES: d = .20 + .058 * len(re.sub(r'\W', '', L)) + .13 * L.count('?') + .06 * L.count(' '); P.append((t, t + d)); t += d + GAP
    return P
_P = PIECES or _est()
AT = []; _t = .06
for a, b in _P: AT.append(_t); _t += (b - a) + GAP
VO_END = _t - GAP; WT = {}
for i, L in enumerate(LINES):          # WT['3.lift'] = start of the word "lift" in line 3
    w = L.split(); d = _P[i][1] - _P[i][0]; n = [len(re.sub(r'\W', '', x)) + 1.2 for x in w]; c = 0
    for j, x in enumerate(w):
        k = '%d.%s' % (i, re.sub(r'\W', '', x).lower()); WT.setdefault(k, WX.get(k, AT[i] + d * c / sum(n))); c += n[j]
_CL = []      # caption words
for i, L in enumerate(LINES):
    w = L.split(); s = []; c = {}
    for x in w: k = '%d.%s' % (i, re.sub(r'\W', '', x).lower()); c[k] = c.get(k, 0) + 1; s.append(WT[k] if c[k] == 1 else None)
    d = _P[i][1] - _P[i][0]; n = [len(re.sub(r'\W', '', x)) + 1.2 for x in w]; o = 0
    for j in range(len(w)):
        if s[j] is None: s[j] = WX.get('%d.%s%d' % (i, re.sub(r'\W', '', w[j]).lower(), 2), AT[i] + d * o / sum(n))      # second time the same word is said in a line
        o += n[j]
    for j, x in enumerate(w): _CL.append((round(s[j] - .02, 3), round((s[j + 1] if j + 1 < len(w) else AT[i] + d + .12) - .02, 3), x.upper()))
WORDS = _CL
_q = lambda t: round(t * FPS) / FPS
e = -.05
_C = [('S01', 0.0), ('S02', WT['0.tum'] + e), ('S03', AT[1] + e), ('S04', AT[2] + e), ('S05', WT['2.ruk'] + e), ('S06', AT[3] + e), ('S07', AT[4] + e), ('S08', AT[5] + e), ('S09', AT[6] + e), ('S10', WT['6.seedhiyon'] + e),
      ('S11', AT[7] + e), ('S12', WT['7.wapas'] + e), ('S13', AT[8] + e), ('S14', WT['8.kya'] + e), ('S15', AT[9] + e), ('S16', WT['9.aur'] + e), ('S17', AT[10] + e), ('S18', WT['10.neeche'] + e), ('S19', AT[11] + e), ('S20', WT['11.floor'] + e),
      ('S21', AT[12] + e), ('S22', AT[13] + e), ('S23', WT['13.phone'] + e), ('S24', AT[14] + e), ('S25', AT[15] + e), ('S26', AT[16] + e)]
TOTAL_S = _q(VO_END + .30)
EDL = [(n, _q(a), _q(_C[i + 1][1]) if i + 1 < len(_C) else TOTAL_S) for i, (n, a) in enumerate(_C)]
NCUT = {n: round((b - a) * FPS) for n, a, b in EDL}; NCUT['TH'] = 30; NSRC = dict(NCUT); ST = {x[0]: x[1] for x in EDL}; EN = {x[0]: x[2] for x in EDL}
if __name__ == '__main__': print('TOTAL', TOTAL_S, 'frames', sum(NCUT.values()) - 30); print('  '.join('%s %d' % (n, NCUT[n]) for n, a, b in EDL))
