"""GEYSER BLAST soundtrack: licensed recordings (Epidemic Sound, downloaded for this video) plus own synthesised air whooshes / low thuds.
NO music, beeps, alarms, horns or electronic sounds.   python3 gey_audio.py [vo=path]"""
_s = open('/home/user/projecttyre/scripts/tyre_audio.py').read(); _i = _s.index('amb, fx = Track(), Track()\nA_, B_'); _j = _s.index('vo = Track()\nVOP')
_f = lambda t: t.replace('/home/user/projecttyre', '/home/user/projectgeyser').replace('tyre_edl', 'gey_edl').replace('tyre_mix_raw', 'gey_mix_raw')
exec(_f(_s[:_i]))
amb, fx = Track(), Track(); A_, B_ = ST, EN; W = WT
UP = 1.7                    # recorded sounds against the synthesised thuds
def cut(shot, g=0.06): fx.add(A_[shot] - 0.20, whoosh(0.26, 220, 3000), g)
def thud(t, g=0.24): fx.add(t, sub_boom(1.0, 80, 33), g)
def bed(name, s0, s1, at, g, rate=1.0, a=0.05, b=0.08):
    t0, t1 = A_[s0], B_[s1]; amb.add(t0 - 0.03, es(name, at, (t1 - t0 + 0.08) * rate, a=a, b=b, rate=rate), g * UP)
def one(name, t, at, d, g, a=.003, b=.10, rate=1.0): fx.add(t, es(name, at, d * rate, a=a, b=b, rate=rate), g * UP)
def drip(t, g=.20, at=11.98): one('drip', t, DRIP, .34, g, a=.002, b=.14)
import soundfile as _sf
_x, _sr = _sf.read(R + '/audio/es/drip.wav'); DRIP = max(0, int(np.abs(_x).argmax()) / _sr - .012)
amb.add(0, es('room', 5.0, 32.5, a=.02, b=.02), .035)
# hook: hissing, shaking, bang, door
bed('leak', 'A1', 'A1', 3.0, .17, a=.004, b=.05); bed('rattle', 'A1', 'A1', .15, .26, a=.004, b=.03); one('groan', A_['A1'] + .30, 19.2, .85, .20, a=.05, b=.06); fx.add(0, sub_boom(1.0, 80, 33), .34); fx.add(B_['A1'] - .34, riser(.34), .05)
k = t_of('A2', 2); one('boom', k - .03, .0, 2.0, .30, a=.002, b=.9); fx.add(k, impact_low(90, .4), .42); one('tiles', k + .12, 1.5, 1.3, .10, b=.5); one('burst', k + .02, .0, .85, .08, b=.35)
k = t_of('A3', 1); one('wood', k - .02, 1.28, .62, .34, b=.25); thud(k, .44); one('boom', k, 11.48, .75, .22, b=.35); one('tiles', k + .22, 3.1, .9, .09, b=.4)
# it was new
bed('hum', 'B1', 'B1', 1.0, .05); one('gasp', A_['B2'] + .02, 0, .28, .10, a=.02, b=.08); thud(W['nahi2'] * 0 + A_['B2'] + .06, .22); cut('B1'); fx.add(A_['B3'] - .10, whoosh(1.1, 150, 2400), .13); bed('hum', 'B3', 'B4', 3.0, .05)
fx.add(W['valve'] - .02, impact_low(130, .2), .20); one('squeak', W['jaam'] - .04, 3.0, .32, .13, b=.12); thud(W['jaam'], .30); bed('leak', 'B4', 'B4', 9.0, .06)
# thermostat, hotter and hotter
bed('hum', 'C1', 'E2', 0.5, .055); fx.add(A_['C1'] - .10, whoosh(.9, 150, 2200), .11); one('spark', W['kharab'] - .05, .0, .62, .19, b=.2); one('spark', W['kharab'] + .48, 1.0, .30, .09, b=.1); thud(W['kharab'], .22)
t0 = A_['C2']; amb.add(t0, es('boil', 25.0, B_['C3'] - t0 + .1, a=.8, b=.12), .15); bed('bubbles', 'C2', 'C3', 13.0, .10, a=.7); cut('C3', .07); amb.add(A_['D1'], es('boil', 27.0, B_['D1'] - A_['D1'], a=.1, b=.08), .20); one('groan', A_['D1'] + .2, 4.2, 1.2, .13, a=.2, b=.3); thud(W['upar'], .42); fx.add(W['upar'] - .30, riser(.30), .035)
drip(W['nahi2'] + .02, .10); thud(W['nahi2'], .16)
# the tank holds it down
bed('bubbles', 'E1', 'E2', 25.0, .15); bed('groan', 'E1', 'E1', 1.0, .22); cut('E1'); one('groan', A_['E2'], 14.5, 1.3, .20, a=.05, b=.2); thud(W['rok'], .34); fx.add(A_['E2'] - .1, whoosh(.6, 170, 2400), .07)
# safety valve: open / stuck
k = t_of('F1', 14); one('squeak', k - .10, 2.95, .16, .12, b=.06); fx.add(k, impact_low(140, .2), .22); amb.add(k, es('jet', .9, B_['F1'] - k + .05, a=.03, b=.10), .15); one('burst', k, 3.0, B_['F1'] - k, .035, a=.02, b=.15); fx.add(A_['F1'] - .1, whoosh(.6, 170, 2400), .07)
bed('rattle', 'F2', 'F2', 2.0, .11, rate=1.25); one('squeak', W['jaam2'] - .05, .0, .42, .16, b=.15); thud(W['jaam2'], .48); one('groan', A_['F2'] + .1, 19.0, 1.05, .17, a=.2, b=.05); fx.add(B_['F2'] - .38, riser(.38), .045)
# it goes
k = W['phata']; one('groan', A_['G1'], 19.5, .30, .22, a=.01, b=.08); one('burst', A_['G1'] + .05, .0, .75, .20, b=.2); one('boom', k - .03, .0, 2.4, .50, a=.002, b=1.2); fx.add(k, impact_low(85, .4), .36)
one('burst', A_['G2'], 11.6, B_['G2'] - A_['G2'] + .1, .24, a=.02, b=.2); fx.add(A_['G2'] - .05, whoosh(1.0, 120, 1500), .14); k = t_of('G3', 2); one('boom', k, 6.17, 1.5, .34, a=.002, b=.8); thud(k, .36); k = t_of('G3', 8); fx.add(k, impact_low(110, .3), .30); one('tiles', k + .1, 5.0, 1.0, .13, b=.5); one('burst', A_['G3'], 7.0, .95, .13, a=.03, b=.3)
# one litre -> a room full
for f_, g in ((4, .22), (9, .10)): drip(t_of('H1', f_), g)
fx.add(A_['H1'] - .1, whoosh(.8, 170, 2400), .08); fx.add(A_['H2'] - .02, whoosh(.62, 110, 1900), .24); one('burst', A_['H2'] + .02, 24.0, 1.15, .13, a=.04, b=.6); thud(t_of('H2', 13), .46)
# remember
cut('I1', .07); thud(W['vpaani'] * 0 + A_['I1'] + .10, .18); bed('hum', 'I2', 'I3', 5.0, .035)
for f_ in (10, 21, 32): drip(t_of('I2', f_) + .06, .24)
for f_ in (12, 25): drip(t_of('I3', f_) + .05, .14)
fx.add(A_['I3'] + .05, cloth(.35, 1400), .06); thud(W['mat'], .42); fx.add(W['mat'], cloth(.25, 1500), .08)
k = max(t_of('I4', 6), W['off']); one('switch', k - .02, .0, .10, .42, a=.001, b=.04); fx.add(k, impact_low(150, .12), .16); fx.add(A_['I4'] + .04, cloth(.25, 1500), .05); fx.add(A_['I5'] + .05, cloth(.3, 1400), .06)
# is yours on?
bed('hum', 'J1', 'J1', 4.0, .09); fx.add(A_['J1'] - .1, whoosh(1.0, 140, 2000), .11); drip(A_['J1'] + .62, .10); thud(W['on2'], .28); fx.add(W['yes'] - .02, cloth(.2, 1500), .05); fx.add(W['no'] - .02, cloth(.2, 1500), .05)
bed('leak', 'K1', 'K1', 14.0, .05, a=.3); fx.add(A_['K1'] + .10, cloth(.3, 1400), .07); one('door', A_['K2'] - .05, .15, 1.0, .20, a=.02, b=.2); bed('leak', 'K2', 'K2', 17.0, .13, a=.35, b=.01); bed('rattle', 'K2', 'K2', 1.1, .10, a=.6, b=.01); fx.add(B_['K2'] - .75, riser(.75), .04)

exec(_f(_s[_j:]))
