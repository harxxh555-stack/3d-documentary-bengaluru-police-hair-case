"""BUILDING FIRE reel soundtrack: licensed recordings (Epidemic Sound, downloaded for this video) + own air/low sounds.  No music, no alarms, no sirens.   python3 fire_audio.py vo=path"""
_s = open('/home/user/projecttyre/scripts/tyre_audio.py').read(); _i = _s.index('amb, fx = Track(), Track()\nA_, B_'); _j = _s.index('vo = Track()\nVOP')
_f = lambda t: t.replace('/home/user/projecttyre', '/home/user/projectfire').replace('tyre_edl', 'fire_edl').replace('tyre_mix_raw', 'fire_mix_raw')
exec(_f(_s[:_i])); from fire_edl import AT, NCUT
amb, fx = Track(), Track(); A_, B_ = ST, EN; W = WT; UP = 1.7; T = lambda s_, f: ST[s_] + (f - 1) / 30
def wf(k, s): return round((WT[k] - ST[s]) * 30) + 1          # frame of a spoken word inside its shot (same as in the pictures)
def cut(shot, g=.06): fx.add(A_[shot] - .20, whoosh(.26, 220, 3000), g)
def thud(t, g=.24): fx.add(t, sub_boom(1.0, 80, 33), g)
def bed(name, s0, s1, at, g, a=.05, b=.08, rate=1.0): t0, t1 = A_[s0], B_[s1]; amb.add(t0 - .03, es(name, at, (t1 - t0 + .08) * rate, a=a, b=b, rate=rate), g * UP)
def one(name, t, at, d, g, a=.003, b=.10, rate=1.0): fx.add(t, es(name, at, d * rate, a=a, b=b, rate=rate), g * UP)
def muffle(x, f): y = lp(x, f); return y / (np.abs(y).max() + 1e-9)
def far(s0, s1, at, g, f=420):
    """the fire heard through a wall or a door"""
    t0, t1 = A_[s0], B_[s1]; amb.add(t0 - .03, muffle(es('fire', at, t1 - t0 + .08, a=.08, b=.10), f), g * UP)
def smoke(s, at, g, d=None, a=.10): amb.add(A_[s] - .02, muffle(es('smoke', at, d or (B_[s] - A_[s] + .05), a=a, b=.18), 2600), g * UP)
city = lambda s0, s1, g=.10, at=6: bed('night', s0, s1, at + 1.3 * len(s0 + s1), g, a=.10, b=.10)
step = lambda t, g=.10: fx.add(t, impact_low(105, .10), g)
def shuffle(t, d, g): fx.add(t, es('cloth', .2, d, a=.03, b=.10), g * UP)
amb.add(0, muffle(es('night', 30, T_ALL := TOTAL_S - .02, a=.05, b=.05), 700), .085 * UP)      # quiet air in every room: never dead silence
# 1  hook: up the burning tower, he is at the window; look down
city('S01', 'S03', .10); bed('fire', 'S01', 'S01', 3, .30, a=.02); one('burst', A_['S01'] + .02, .08, 1.7, .34, b=.5); thud(A_['S01'] + .04, .42); fx.add(T('S01', NCUT['S01'] - 26), whoosh(.9, 160, 2600), .16); fx.add(A_['S01'] + .15, riser(1.4), .10)
far('S02', 'S02', 9, .20, 700); cut('S02'); fx.add(A_['S03'] - .10, whoosh(.55, 140, 2200), .14); bed('fire', 'S03', 'S03', 14, .17, a=.08); thud(A_['S03'] + .06, .26)
# 2  to the lift ... STOP ... no power: caged
cut('S04'); one('run', A_['S04'] + .02, .60, B_['S04'] - A_['S04'] - .04, .62, b=.06); far('S04', 'S04', 11, .12); k = W['2.ruk']; thud(k, .44); fx.add(k - .20, whoosh(.24, 240, 3200), .12); shuffle(k - .05, .4, .10)
g_ = T('S06', wf('3.gayi', 'S06') + 4); amb.add(A_['S06'] - .03, es('liftmove', 9, g_ - A_['S06'] + .06, a=.06, b=.04), .20 * UP); one('poweroff', g_ - .08, .08, .75, .34, b=.3); one('liftstop', g_ + .02, 7.4, 1.1, .46, b=.5); thud(g_, .52)
amb.add(g_ + .35, muffle(es('fire', 20, max(.6, B_['S06'] - g_ - .30), a=.4, b=.10), 380), .20 * UP); fx.add(g_ + .95, whoosh(.8, 90, 900), .09)
# 3  touch the door; behind it the fire; cool: look out; stairs
cut('S07'); far('S07', 'S07', 26, .18); k = T('S07', wf('4.chhoo', 'S07') - 8); shuffle(k - .55, .45, .10); step(k, .20)
fx.add(A_['S08'] - .08, whoosh(.45, 180, 2400), .13); bed('fire', 'S08', 'S08', 33, .34, a=.03); one('burst', A_['S08'], .10, 1.4, .28, b=.5); thud(A_['S08'] + .03, .34); k = T('S08', wf('5.toh', 'S08') - 2); shuffle(k, .5, .12); fx.add(k, whoosh(.32, 260, 2600), .08)
cut('S09'); FO = 6; one('dooropen', T('S09', FO) - .30, .15, .55, .30, b=.15); one('dooropen', T('S09', FO) + .10, 2.75, .9, .26, b=.2); step(T('S09', FO + 13), .10); step(T('S09', FO + 22), .10)
cut('S10'); one('stairs', A_['S10'] + .02, 14.0, B_['S10'] - A_['S10'] - .02, .42, b=.12)
# 4  smoke in the corridor: back in, shut the door
fx.add(A_['S11'] - .08, whoosh(1.3, 80, 1000), .20); far('S11', 'S11', 38, .26, 900); smoke('S11', 9, .10); k = T('S11', wf('7.bhara', 'S11') + 6); step(k + .10, .10); step(k + .42, .10); fx.add(k, whoosh(.40, 200, 2000), .07)
one('slam', T('S12', 12) - .02, .0, .45, .52, b=.25); thud(T('S12', 12), .34); shuffle(A_['S12'], .4, .10)
# 5  smoke under the door; the wet cloth
far('S13', 'S14', 6, .10); smoke('S13', 10, .15, a=.25); fx.add(A_['S13'] + .1, riser(2.0), .08); cut('S14', .05)
cut('S15', .05); one('bucket', A_['S15'] + .05, 4.6, B_['S15'] - A_['S15'], .40, b=.10); one('wring', T('S15', 16), 0, .55, .34, b=.2)
smoke('S16', 9.5, .13, d=.95, a=.04); one('wring', T('S16', 14), .05, .5, .26, b=.2, rate=.9); one('cloth', T('S16', 6), .2, .9, .20, b=.2); one('cloth', T('S16', 26), .9, .6, .14, b=.2)
# 6  still smoke: cough, get down, clean air
far('S15', 'S20', 15, .13); smoke('S17', 11, .11); one('cough', T('S17', 12), .05, .95, .26, b=.15); one('cough', T('S17', 40), 1.55, .75, .20, b=.15)
fx.add(A_['S18'], whoosh(.75, 120, 1500), .14); shuffle(A_['S18'] + .05, .8, .16); step(T('S18', 18), .22); fx.add(T('S18', 32), whoosh(1.5, 500, 3600), .06)
cut('S19', .05); shuffle(T('S19', 3), .4, .07)
# 7  which flat; how will they find you
fx.add(A_['S20'] - .08, whoosh(.7, 130, 1900), .12); k = T('S20', wf('11.flat', 'S20') - 1); thud(k, .30); fx.add(k - .20, whoosh(.24, 240, 2600), .09)
city('S21', 'S25', .11, 20); bed('truck', 'S21', 'S21', 5, .07, a=.15, b=.15); bed('fire', 'S21', 'S21', 27, .10, a=.10); fx.add(A_['S21'] - .05, whoosh(.8, 110, 1500), .12); fx.add(T('S21', 30), riser(1.6), .07)
# 8  wave the cloth, wave the torch; never jump
one('window', A_['S22'] - .02, .02, .9, .28, b=.15); bed('flap', 'S22', 'S22', 13.4, .30, a=.10); one('torch', T('S23', 2), 0, .36, .34, b=.08); far('S23', 'S23', 30, .16, 900)
for q in range(3): fx.add(T('S23', 4 + 13 * q), whoosh(.40, 200, 1900), .05)
cut('S24'); k = T('S24', wf('14.koodna', 'S24') - 2); thud(k, .42); fx.add(k - .05, whoosh(.34, 240, 2600), .11); step(k + .20, .14); step(k + .42, .12)
# 9  help; where is your fire exit
bed('truck', 'S25', 'S25', 14, .06, a=.10); one('arm', A_['S25'] + .02, 1.6, B_['S25'] - A_['S25'], .30, b=.12); one('arm', T('S25', 27), 3.35, .6, .20, b=.3)
fx.add(A_['S26'] - .05, whoosh(1.4, 100, 1500), .14); one('exitdoor', T('S26', 60), .15, 1.1, .36, b=.3); fx.add(T('S26', 60), whoosh(1.0, 120, 1700), .07); bed('night', 'S26', 'S26', 70, .07, a=.15)
for tr_ in (fx, amb): tr_.L *= 1.35; tr_.R *= 1.35
exec(_f(_s[_j:]))
