"""BLACK ICE reel soundtrack: licensed recordings (Epidemic Sound, downloaded for this video) plus own synthesised air whooshes / low thuds.
NO music, beeps, alarms, horns or electronic sounds.   python3 ice_audio.py [vo=path]"""
_s = open('/home/user/projecttyre/scripts/tyre_audio.py').read(); _i = _s.index('amb, fx = Track(), Track()\nA_, B_'); _j = _s.index('vo = Track()\nVOP')
_f = lambda t: t.replace('/home/user/projecttyre', '/home/user/projectice').replace('tyre_edl', 'ice_edl').replace('tyre_mix_raw', 'ice_mix_raw')
exec(_f(_s[:_i]))
amb, fx = Track(), Track(); A_, B_ = ST, EN; W = WT
def cut(shot, g=0.06): fx.add(A_[shot] - 0.20, whoosh(0.26, 220, 3000), g)
def thud(t, g=0.24): fx.add(t, sub_boom(1.0, 80, 33), g)
def road(s0, s1, at, g, rate=1.0, a=0.05, b=0.06):      # inside the car
    t0, t1 = A_[s0], B_[s1]; amb.add(t0 - 0.02, es('cabin', at, (t1 - t0 + 0.05) * rate, a=a, b=b, rate=rate), g)
def bed(name, s0, s1, at, g, rate=1.0, a=0.05, b=0.08):
    t0, t1 = A_[s0], B_[s1]; amb.add(t0 - 0.03, es(name, at, (t1 - t0 + 0.08) * rate, a=a, b=b, rate=rate), g)
def slide(s0, s1, at, g, at2=2.8):                      # locked tyres on ice: hiss of snow + scrape of ice grit
    bed('ice', s0, s1, at, g); bed('slide', s0, s1, at2, g * .55)
def crack(t, at, g, d=0.4, rate=1.0): fx.add(t, es('crack', at, d * rate, a=0.001, b=0.12, rate=rate), g)
def stomp(t, at, g=.5): fx.add(t - 0.02, es('pedal', at, 0.32, a=0.002, b=0.1), g); fx.add(t, impact_low(80, 0.3), g * .4)
# cold mountain wind under everything
amb.add(0, es('wind', 120.0, 33.0, a=0.02, b=0.02), 0.13)
# hook: both cars slide at you, then away from you
fx.add(0, sub_boom(1.0, 80, 33), 0.42); slide('A1', 'A1', 0.2, 0.34); fx.add(t_of('A1', 9), es('skid', 1.1, 0.9, a=0.02, b=0.15), 0.26); fx.add(B_['A1'] - .40, whoosh(0.5, 180, 3400), 0.13)
slide('A2', 'A2', 10.0, 0.36); fx.add(W['nahi'] - .12, es('gasp', 0, .28, a=.004, b=.06), 0.18); thud(W['ruki'], 0.30)
road('A3', 'A3', 10.0, 0.14); stomp(t_of('A3', 4), 0.36, 0.55)
from ice_edl import AT as AT_
k = AT_[3] + 7 / 30; fx.add(k - .30, whoosh(.32, 200, 3600), .08); fx.add(k, impact_low(110, .25), .30); thud(k, .30); bed('snow', 'A4', 'A4', 32.0, 0.13); amb.add(k + .05, es('slide', 2.8, B_['A4'] - k, a=.05, b=.1), .16)
# black ice
fx.add(A_['B1'] - .08, whoosh(.95, 130, 1800), .16); bed('wind', 'B1', 'B1', 90.0, .12); thud(W['black'], .55); amb.add(A_['B2'], es('passby', 2.45, 1.0, a=.25, b=.10), .28)
crack(A_['B3'] + .16, 1.55, .20, .5); crack(A_['B3'] + .28, 4.62, .26, .5); fx.add(A_['B3'] + .30, es('glass', .1, 1.0, a=.10, b=.35, rate=.8), .07); thud(W['barf'], .20)
crack(A_['B4'] + .1, 2.72, .09, .3); fx.add(W['saaf'] - .1, whoosh(.4, 500, 5200), .06)
fx.add(t_of('B5', 21), es('glass', 1.2, .55, a=.004, b=.25, rate=.9), .13); crack(t_of('B5', 21), 5.25, .22, .3); fx.add(t_of('B5', 22), whoosh(.6, 220, 2400), .06)
# the driver thinks it is only wet
road('C1', 'C2', 30.0, .20); fx.add(t_of('C1', 5), cloth(.30, 1400), .05); fx.add(A_['C2'] + .1, whoosh(.7, 170, 2600), .10)
bed('snow', 'C3', 'C3', 30.0, .30); cut('C3'); slide('C4', 'C4', 41.0, .34); fx.add(A_['C4'] - .30, riser(.30), .05); thud(A_['C4'] + .08, .52); fx.add(A_['C4'] + .08, es('skid', 11.5, .6, a=.01, b=.15), .20)
# the same brake point: dry stops, ice does not
fx.add(t_of('D1', 9), es('skid', 38.5, .85, a=.02, b=.2), .34); thud(t_of('D1', 9), .22); bed('ice', 'D1', 'D2', 10.0, .28); amb.add(A_['D2'] - .02, es('slide', 3.0, B_['D3'] - A_['D2'], a=.05, b=.12), .22); bed('ice', 'D3', 'D3', 96.0, .20); thud(W['dus'], .40); fx.add(A_['D3'] - .15, whoosh(.7, 150, 2600), .12); thud(W['doori'], .22)
# panic
road('E1', 'E3', 45.0, .22); fx.add(A_['E1'] + .03, es('gasp', 0, .29, a=.004, b=.06), .30); H0 = t_of('E2', round((W['brk2'] - A_['E2']) * 30 + 1) - 3); stomp(H0, 4.27, .62); thud(H0, .42); bed('ice', 'E2', 'E2', 11.0, .16)
fx.add(A_['E3'] + .04, es('wheel', 3.42, .75, a=.01, b=.12), .46); bed('ice', 'E3', 'E3', 30.0, .20); fx.add(A_['E4'] - .1, whoosh(.9, 170, 3400), .17); slide('E4', 'E4', 0.1, .44); fx.add(A_['E4'], es('skid', 25.8 - 14.0, .95, a=.01, b=.2), .26); thud(W['ghoom'], .52); fx.add(A_['E4'] + .42, whoosh(.5, 160, 2800), .11)
# remember
road('F1', 'F1', 55.0, .10); fx.add(t_of('F1', 4), cloth(.32, 1400), .05); thud(W['yaad'], .16)
road('F2', 'F2', 60.0, .12, .9); fx.add(W['chhodo'] - .06, es('pedal', 7.30, .35, a=.003, b=.12), .30); fx.add(W['chhodo'] - .1, whoosh(.5, 200, 2200), .07)
road('F3', 'F3', 65.0, .12); fx.add(A_['F3'] + .10, cloth(.22, 1600), .08); thud(W['mat'], .34); fx.add(W['mat'] - .02, cloth(.25, 1500), .09)
road('F4', 'F4', 70.0, .12); fx.add(A_['F4'] + .08, es('wheel', 1.4, .75, a=.05, b=.2), .16); slide('F5', 'F5', 48.0, .22); fx.add(A_['F5'] - .08, whoosh(.8, 170, 2400), .10); thud(W['jaana'], .24)
# the Maybach
amb.add(A_['G1'] - .05, es('suv', 5.6, B_['G1'] - A_['G1'] + .1, a=.10, b=.12), .34); bed('snow', 'G1', 'G1', 34.0, .16); cut('G1', .09); thud(W['maybach'], .30)
fx.add(A_['G2'] - .12, whoosh(.9, 160, 3000), .16); slide('G2', 'G2', 57.0, .42); thud(W['khilona'] - .02, .50)
# question, back to the hook
bed('wind', 'H1', 'H1', 128.0, .17); bed('snow', 'H1', 'H1', 26.0, .12); cut('H1'); road('H2', 'H3', 75.0, .10); fx.add(t_of('H2', 2), cloth(.22, 1500), .05); fx.add(W['no'] - .02, cloth(.2, 1500), .05)
bed('snow', 'H4', 'H4', 36.0, .16, b=.02); amb.add(A_['H4'], es('suv', 4.0, B_['H4'] - A_['H4'], a=.2, b=.02), .22); fx.add(B_['H4'] - .75, riser(.75), .045)

exec(_f(_s[_j:]))
