"""Old (doc-script) timeline -> VO timeline. Anchors = start/end of each of the 26 lines.
VO is placed at VO_AT and gets GAP s of silence inserted after 'dhamaka' (keeps the 1 s blackout)."""
VO_AT = 0.15; CUT = 52.75; GAP = 0.6
SEG = [(0.0, 3.09), (3.51, 7.2), (7.72, 9.74), (10.2, 12.35), (12.78, 13.63), (14.16, 15.82), (16.27, 21.25),
       (21.68, 22.91), (23.33, 28.08), (28.54, 29.89), (30.35, 33.72), (34.09, 36.01), (36.28, 38.53),
       (38.9, 42.25), (42.47, 44.43), (44.75, 48.32), (48.71, 51.57), (52.07, 52.61), (52.97, 54.94),
       (55.24, 57.53), (57.77, 59.6), (59.95, 63.42), (63.79, 66.38), (66.75, 69.31), (69.64, 73.52), (73.97, 74.58)]
def vo_t(x):                      # VO-file time -> video time
    return x + VO_AT + (GAP if x > CUT else 0.0)
OLD = [(0.15, 2.4), (2.6, 5.9), (6.1, 8.3), (8.5, 10.9), (11.1, 12.3), (12.4, 14.6), (14.8, 18.9), (19.1, 21.0),
       (21.2, 25.9), (26.1, 27.6), (27.8, 30.9), (31.1, 33.6), (33.8, 35.9), (36.1, 39.2), (39.4, 42.9), (43.1, 47.9),
       (48.1, 50.4), (51.0, 52.55), (53.5, 55.8), (56.0, 58.5), (58.7, 60.9), (61.1, 65.2), (65.5, 68.9),
       (69.1, 71.6), (71.8, 75.6), (75.8, 77.8)]
OLD_TOTAL = 78.0
NEW_TOTAL = round(vo_t(SEG[-1][1]) + 1.4, 2)
A = [(0.0, 0.0)]
for (o0, o1), (s0, s1) in zip(OLD, SEG):
    A += [(o0, vo_t(s0)), (o1, vo_t(s1))]
A += [(OLD_TOTAL, NEW_TOTAL)]
def _interp(x, P, Q):
    for i in range(len(P) - 1):
        if x <= P[i + 1]:
            u = (x - P[i]) / max(1e-9, P[i + 1] - P[i]); return Q[i] + u * (Q[i + 1] - Q[i])
    return Q[-1]
def warp(t_old):  return _interp(t_old, [a for a, b in A], [b for a, b in A])
def unwarp(t_new): return _interp(t_new, [b for a, b in A], [a for a, b in A])
if __name__ == '__main__':
    print('new total', NEW_TOTAL)
    for i in range(len(A) - 1):
        (a0, b0), (a1, b1) = A[i], A[i + 1]
        r = (b1 - b0) / max(1e-9, a1 - a0)
        if r < 0.6 or r > 1.6: print('ratio %.2f  old %.2f-%.2f  new %.2f-%.2f' % (r, a0, a1, b0, b1))
