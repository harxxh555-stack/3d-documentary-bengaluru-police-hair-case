"""Shared timeline (planned; retime when the VO arrives). (name, start_s, end_s, source dir, first source frame, mode)"""
FPS = 30
EDL = [('K1', 0.0, 4.0, 'K1', 1, ''), ('FRZ', 4.0, 5.2, 'K1', 120, 'freeze'), ('K2', 5.2, 7.9, 'K2', 1, ''),
       ('K3', 7.9, 12.0, 'K3', 1, ''), ('K4', 12.0, 17.0, 'K4', 1, ''), ('K5', 17.0, 19.2, 'K5', 1, ''),
       ('K6', 19.2, 26.7, 'K6', 1, ''), ('K7', 26.7, 32.2, 'K7', 1, ''), ('K8', 32.2, 35.4, 'K8', 1, ''),
       ('K9', 35.4, 41.7, 'K9', 1, ''), ('K10', 41.7, 45.3, 'K10', 1, ''), ('K11', 45.3, 48.9, 'K11', 1, 'hold')]
TOTAL_S = EDL[-1][2]
ST = {e[0]: e[1] - (e[4] - 1) / FPS if e[5] != 'freeze' else e[1] for e in EDL}
def t_of(shot, f=1):
    return ST[shot] + (f - 1) / FPS
