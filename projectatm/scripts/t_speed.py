from atm_lib import *
C.reset()
for c in ['m_walk_funny_01','m_walk_neutral_01','m_walk_slow_01']:
    a=rb.action(c); print('SPEED',c, round(rb.speed(c),3), a[1])
