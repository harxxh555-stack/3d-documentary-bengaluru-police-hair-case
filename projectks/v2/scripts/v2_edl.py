"""Khan Sir accident v2: edit list (30 fps, 1380 frames = 46.0 s) and estimated VO caption timing.
Each shot: (id, [(render dir, local frame), ...], fx). Retime CAPS when the user's VO arrives."""
FPS = 30
V1 = '/home/user/projectks/renders/frames/'      # v1 renders (hospital k08 is reused)
V2 = '/home/user/projectks/v2/renders/frames/'


def rng_(d, a, b, step=1.0):
    out = []; x = float(a)
    while x <= b + 1e-6:
        out.append((d, int(round(x)))); x += step
    return out


def hook():
    # s01 slow-mo (4x): approach, impact (local 19), FREEZE + white flash, then the crush continues
    return rng_('s01', 1, 21) + [('s01', 21)] * 15 + rng_('s01', 22, 45)


def vhs():
    # rewind: the POV run-up and the drone flight play backwards fast, landing on the empty foggy road
    return rng_('s05', 1, 60, 3)[::-1] + rng_('s03', 1, 91, 4.2)[::-1] + [('s03', 1)] * 3


# timed to the user's VO (ElevenLabs, 42.84 s): impact on "DHAAAM!" at 13.69 s
SHOTS = [
    ('01_hook', hook(), 'hook'),
    ('02_vhs', vhs(), 'vhs'),
    ('03_drone', rng_('s03', 1, 91) + [('s03', 91)] * 2, 'hud'),
    ('04_toll', rng_('s04', 2, 61), ''),
    ('05_pov', rng_('s05', 1, 60, 0.72), ''),
    ('06_tyre', rng_('s06', 1, 30, 0.535), ''),
    ('07_impact', rng_('s07a', 1, 37) + rng_('s07b', 8, 31) + rng_('s07c', 6, 41), 'impact'),
    ('08_replay', [x for f in rng_('s07a', 6, 28) for x in (f, f)][:45], 'replay'),
    ('09_after', rng_('s09', 1, 45), ''),
    ('10_people', rng_('s10a', 1, 36) + rng_('s10b', 6, 36) + rng_('s10c', 1, 20), ''),
    ('11_info', rng_('s11', 8, 37), 'info'),
    ('12_amb', rng_('s12', 1, 26), ''),
    ('13_hosp', [(V1 + 'k08', f) for _, f in rng_('k08', 40, 130, 3)][:30], ''),
    ('14_map', rng_('s14', 1, 120, 1.95), ''),
    ('15_court', rng_('s15a', 1, 35) + rng_('s15b', 1, 45) + rng_('s15c', 1, 33), 'flashback'),
    ('16_police', rng_('s16', 1, 120, 0.83), ''),
    ('17_sunrise', rng_('s17', 1, 83), ''),
    ('18_outro', [('s17', 90 - (i % 90)) for i in range(146)], 'outro'),
]
IMP_IDX = 15                                    # s07a local 16 inside shot 07
STARTS = {}
_f = 0
for _id, _fr, _fx in SHOTS:
    STARTS[_id] = _f; _f += len(_fr)
TOTAL = _f


def t_of(shot, i=0):
    return (STARTS[shot] + i) / FPS


IMPACT_T = t_of('07_impact', IMP_IDX)
IMPACT_HOOK = t_of('01_hook', 20)            # freeze starts here

# estimated VO lines (seconds). Corrected against reports: time ~3 am (not 3:30), no 'after a programme', no eye side,
# 'stable bataayi gayi' (reports), police attributed the crash to fog (reports); the question stays a question.
VO_PATH = '/home/user/projectks/v2/audio/vo/vo_v1.mp3'
# caption windows = speech regions of the user's VO (silence detection, -38 dB / 0.25 s)
CAPS = [
    (0.02, 1.20, 'Khan Sir ka accident!'),
    (1.70, 4.14, '10 December… tadke lagbhag teen baje…'),
    (4.51, 6.75, 'Bhojpur mein Sakaddi toll plaza ke paas.'),
    (7.16, 8.49, 'Khan Sir Patna laut rahe the.'),
    (8.88, 10.26, 'Bahar ghana kohra tha…'),
    (10.62, 11.21, 'aur achanak…'),
    (11.48, 13.43, 'saamne aa gaya balu-lada truck.'),
    (13.69, 14.37, 'DHAAAM!'),
    (14.63, 17.29, 'Fortuner ka aage ka hissa poori tarah pichak gaya.'),
    (17.63, 20.58, 'Reports ke mutabik… sir aur aankh ke paas chot aayi,'),
    (20.96, 22.00, 'driver bhi ghayal hua.'),
    (22.35, 22.99, 'Taanke bhi lage.'),
    (23.32, 25.43, 'Pehle ESIC Hospital, Bihta le jaaya gaya…'),
    (25.76, 26.88, 'phir Patna refer kiya gaya.'),
    (27.27, 30.99, 'Lekin… kuch hi din pehle Khan Sir ne High Court se suraksha maangi thi.'),
    (31.34, 32.45, 'Police jaanch kar rahi hai…'),
    (32.75, 33.54, 'sirf hadsa…'),
    (33.83, 34.40, 'ya kuch aur?'),
    (34.78, 35.69, 'Pushti abhi baaki hai.'),
    (36.04, 36.61, 'Achhi khabar…'),
    (36.97, 38.28, 'haalat stable bataayi gayi hai.'),
]
