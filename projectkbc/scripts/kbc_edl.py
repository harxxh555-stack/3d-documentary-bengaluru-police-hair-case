"""Shared timeline, cut to the user's VO (vo_v1, 60.48 s, placed at t=0).
(name, start_s, end_s, source dir, first source frame, mode). mode 'fit': play at speed max(0.8, nsrc/nout) then hold."""
FPS = 30
NSRC = dict(K1=120, K2=96, K3=126, K4=150, K5=84, K6=300, K7=190, K8=120, K9=282, K10=110, K11=110)
EDL = [('K1', 0.0, 4.9, 'K1', 1, 'fit'), ('FRZ', 4.9, 6.0, 'K1', 120, 'freeze'), ('K2', 6.0, 9.1, 'K2', 1, ''),
       ('K3', 9.1, 14.4, 'K3', 1, 'fit'), ('K4', 14.4, 21.3, 'K4', 1, 'fit'), ('K5', 21.3, 24.0, 'K5', 1, 'fit'),
       ('K6', 24.0, 34.0, 'K6', 1, ''), ('K7', 34.0, 40.3, 'K7', 1, 'fit'), ('K8', 40.3, 44.3, 'K8', 1, ''),
       ('K9', 44.3, 53.7, 'K9', 1, ''), ('K10', 53.7, 57.4, 'K10', 1, 'fit'), ('K11', 57.4, 60.9, 'K11', 1, 'hold')]
TOTAL_S = EDL[-1][2]


def speed(name):
    for nm, a, b, d, f0, mode in EDL:
        if nm == name:
            if mode == 'fit':
                return max(0.8, min(1.0, NSRC[d] / ((b - a) * FPS)))
            return 1.0
    return 1.0


ST = {e[0]: e[1] for e in EDL}


def t_of(shot, f=1):
    return ST[shot] + (f - 1) / FPS / speed(shot)
