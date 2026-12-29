"""Edit list for the TRAIN KI CHAIN reel, cut to the recorded voiceover.  1 rendered frame = 1 video frame.
PIECES: spoken phrases kept from the recording (source seconds); long pauses trimmed, voice 7 % faster."""
FPS = 30; RATE = 1.07; GAP = 0.06; VO = True
PIECES = [(0.00, 1.25), (1.47, 3.39), (3.98, 5.83), (6.36, 8.32), (8.40, 9.57), (10.07, 13.50), (13.76, 15.71), (16.10, 18.77), (18.93, 20.54), (20.69, 22.23), (22.67, 24.11), (24.18, 26.09), (26.22, 27.66),
          (27.91, 29.33), (29.57, 32.02), (32.51, 33.66), (33.83, 34.79), (35.20, 36.80), (36.86, 37.49)]
AT = []; _t = 0.0
for a, b in PIECES:
    AT.append(_t); _t += (b - a) + GAP
AT = [x / RATE for x in AT]; VO_END = (_t - GAP) / RATE
def W(t):
    """source second -> reel second"""
    for (a, b), n in zip(PIECES, AT):
        if t <= b:
            return n + max(0.0, t - a) / RATE
    return VO_END
_q = lambda t: round(t * FPS) / FPS
#  name, start, source shot, first source frame
_C = [('C1', 0.0, 'C1', 1),                    # hand yanks the chain
      ('C2', AT[1] - 0.03, 'C2', 1),           # the man behind bars
      ('C3', AT[2] - 0.04, 'C3', 1),           # train thunders past: how does it stop?
      ('C4', AT[3] - 0.04, 'C4', 1),           # under the coach: the air pipe
      ('C4B', AT[4] - 0.04, 'C4B', 1),         # x-ray pipe full of air
      ('C5', AT[5] - 0.04, 'C5', 1),           # chain -> rod -> valve
      ('C6', W(11.98), 'C6', 1),               # valve open, air blasts out
      ('C6B', AT[6] - 0.04, 'C6B', 1),         # the pipe under the train empties
      ('C7', W(14.62), 'C7', 1),               # brake block clamps on the wheel
      ('C8', AT[7] - 0.04, 'C8', 1),           # wheels spark, train slows
      ('C9', AT[8] - 0.04, 'C9', 1),           # gauge falls
      ('C10', AT[9] - 0.04, 'C10', 1),         # driver notices
      ('C11', AT[10] - 0.04, 'C11', 1),        # he sits quietly
      ('C12', AT[11] - 0.04, 'C12', 1),        # lever at the coach end stays out
      ('C13', AT[12] - 0.04, 'C13', 1),        # that coach glows red / officer looks at him
      ('C14', AT[13] - 0.04, 'C14', 1),        # line of caught passengers, counter
      ('C14B', AT[14] - 0.04, 'C14B', 1),      # officer writes them up
      ('C15', AT[15] - 0.04, 'C15', 1),        # real emergency
      ('C16', AT[17] - 0.04, 'C16', 1)]        # samosa
TOTAL_S = _q(VO_END + 0.24)
EDL = [(n, _q(a), _q(_C[i + 1][1]) if i + 1 < len(_C) else TOTAL_S, d, f, 'fit') for i, (n, a, d, f) in enumerate(_C)]
NEED = {}
for n, a, b, d, f, _ in EDL:
    l = f + round((b - a) * FPS) - 1; o = NEED.get(d, (f, l)); NEED[d] = (min(o[0], f), max(o[1], l))
NSRC = {d: l for d, (f, l) in NEED.items()}
ST = {e[0]: e[1] for e in EDL}; EN = {e[0]: e[2] for e in EDL}
def t_of(shot, f=1):
    e = [x for x in EDL if x[0] == shot][0]
    return e[1] + (f - e[4]) / FPS
def speed(n):
    return 1.0
if __name__ == '__main__':
    print('TOTAL', TOTAL_S); [print('%-5s %6.2f %6.2f  %3d f  from %s:%d' % (n, a, b, round((b - a) * 30), d, f)) for n, a, b, d, f, _ in EDL]; print(NEED, sum(b - a + 1 for a, b in NEED.values()))
