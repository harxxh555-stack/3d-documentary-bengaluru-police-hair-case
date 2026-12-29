"""Shared edit list for the Khan Sir accident video (draft timing until the user's VO arrives).
Each entry: (shot dir, first local frame, number of frames). 'LOGO' is the end card."""
FPS = 30
EDL = [('k01', 1, 121), ('k02', 1, 100), ('k03', 1, 48), ('k04', 12, 80), ('k05', 1, 91),
       ('k06', 1, 150), ('k06b', 1, 121), ('k07', 1, 150), ('k08', 1, 180), ('k09', 1, 200), ('k10', 1, 180), ('LOGO', 1, 69)]
STARTS = {}
_f = 0
for _d, _a, _n in EDL:
    STARTS[_d] = _f; _f += _n
TOTAL = _f


def ts(shot, local):
    """video seconds at 1-based local render frame `local` of `shot`"""
    first = [a for d, a, n in EDL if d == shot][0]
    return (STARTS[shot] + local - first) / FPS


# key moments (video seconds)
IMPACT = ts('k04', 13)            # real-time impact (k04 local 13 = internal frame F(9.0))
IMPACT_SLOW = ts('k05', 7)        # slow-motion replay impact (k05 local 7)
