"""FOG reel soundtrack: licensed recordings (Epidemic Sound) plus own synthesised air whooshes / low thuds.
NO music, beeps, alarms, horns or electronic sounds.   python3 fog_audio.py [vo=path]"""
_s = open('/home/user/projecttyre/scripts/tyre_audio.py').read(); _i = _s.index('amb, fx = Track(), Track()\nA_, B_'); _j = _s.index('vo = Track()\nVOP')
_f = lambda t: t.replace('/home/user/projecttyre', '/home/user/projectfog').replace('tyre_edl', 'fog_edl').replace('tyre_mix_raw', 'fog_mix_raw')
exec(_f(_s[:_i]))
amb, fx = Track(), Track()
HZ = (2.395, 2.790); DR = [10.13, 4.335, 8.65, 13.03, 17.53, 7.21]      # start of tick / tock and of single drops in the recordings
A_, B_ = ST, EN; W = WT
def cut(shot, g=0.06): fx.add(A_[shot] - 0.20, whoosh(0.26, 220, 3000), g)
def thud(t, g=0.24): fx.add(t, sub_boom(1.0, 80, 33), g)
def road(s0, s1, at, g, rate=1.0, a=0.05, b=0.06):      # inside the car
    t0, t1 = A_[s0], B_[s1]; amb.add(t0 - 0.02, es('cabin', at, (t1 - t0 + 0.05) * rate, a=a, b=b, rate=rate), g)
def bed(name, s0, s1, at, g, rate=1.0, a=0.06, b=0.08):
    t0, t1 = A_[s0], B_[s1]; amb.add(t0 - 0.03, es(name, at, (t1 - t0 + 0.08) * rate, a=a, b=b, rate=rate), g)
TK, TO = HZ
def tick(t, g): fx.add(t, es('hazard', TK - 0.012, 0.10, a=0.002, b=0.05), g)
def tock(t, g): fx.add(t, es('hazard', TO - 0.012, 0.10, a=0.002, b=0.05), g * .8)
def blinks(sh, o, T, g, f0=1):      # the relay clicks exactly when the lamps swell / die
    f = f0; n = round((B_[sh] - A_[sh]) * 30)
    while f <= n:
        q = (f + o) % T
        if q == 0: tick(t_of(sh, f + 1), g)
        if q == int(T * .6): tock(t_of(sh, f + 1), g)
        f += 1
# fog bed under everything: soft open-field air
amb.add(0, es('wind', 8.0, 34.4, a=0.05, b=0.05), 0.10)
# hook: car comes out of the fog, switch, light, the road drowns, truck
amb.add(0, es('passby', 1.6, 1.30, a=0.02, b=0.10), 0.36); bed('wet', 'A1', 'A1', 5.0, 0.16); fx.add(W['high'] - 0.05, es('switch', 0, 0.2, a=0.001), 0.42); thud(W['high'] + 0.03, 0.40); fx.add(W['high'] - 0.22, whoosh(0.5, 200, 4200), 0.12)
road('A2', 'A2', 10.0, 0.22); fx.add(W['gayab'] - 0.55, whoosh(0.8, 160, 2600), 0.14); road('A3', 'A3', 14.0, 0.18); thud(W['deewar'], 0.34); fx.add(A_['A3'] + 0.03, es('gasp', 0, 0.45, a=0.005, b=0.1), 0.20)
road('A4', 'A4', 18.0, 0.20); fx.add(A_['A4'], riser(B_['A4'] - A_['A4'] - 0.02), 0.09); amb.add(A_['A4'], es('truck', 8.6, 1.5, a=0.5, b=0.08), 0.42)
fx.add(A_['A5'] - 0.02, es('skid', 0.7, 0.60, a=0.01, b=0.06), 0.46); fx.add(A_['A5'] + 0.02, es('air', 11.44, 0.55, a=0.01, b=0.1), 0.34); thud(A_['A5'] + 0.02, 0.62); fx.add(A_['A5'] - 0.02, whoosh(0.6, 170, 3200), 0.16)
# Maybach, normal car, both blind
amb.add(A_['C1'] - 0.05, es('passby', 1.9, 1.50, a=0.06, b=0.10), 0.36); cut('C1'); bed('wet', 'C2', 'C2', 40.0, 0.24); cut('C2'); thud(W['andhi'] - 0.03, 0.40); fx.add(A_['C3'] - 0.05, whoosh(0.6, 170, 2600), 0.13); bed('wet', 'C3', 'C3', 5.5, 0.20)
# why: into the fog, drops, light hits, comes back
fx.add(A_['W1'] - 0.1, whoosh(1.1, 130, 1500), 0.17); bed('wind', 'W1', 'W1', 100.0, 0.16)
amb.add(A_['W2'], rumble(B_['W4'] - A_['W2']), 0.04); fx.add(A_['W2'] - 0.1, whoosh(0.35, 250, 2600), 0.06)
for t, at, g in ((W['paani'], DR[0], .20), (W['hawa'] + .25, DR[1], .10), (A_['W3'] + .08, DR[2], .22), (A_['W3'] + .52, DR[3], .12), (W['boond'] + .02, DR[4], .22)): fx.add(t, es('drop', max(0, at - .02), 0.30, a=0.002, b=0.12), g)
fx.add(W['light'] - 0.15, whoosh(0.45, 260, 4200), 0.10); thud(W['takra'], 0.26)
for k in range(7): fx.add(W['takra'] + k * .11, es('drop', max(0, DR[k % 6] - .01), 0.16, a=0.001, b=0.08, rate=1.25 + .07 * (k % 3)), 0.07)
fx.add(A_['W5'] - 0.05, whoosh(0.55, 200, 2600), 0.09); fx.add(W['seedha'] + 0.10, whoosh(0.75, 160, 3400), 0.13); bed('wet', 'W5', 'W5', 22.0, 0.10); road('W6', 'W6', 22.0, 0.12); fx.add(W['wapas'] - 0.50, riser(0.48), 0.07); thud(W['wapas'], 0.52); fx.add(W['wapas'] - 0.05, whoosh(0.5, 200, 3600), 0.10)
# hazard lamps while driving
road('D1', 'D1', 26.0, 0.14); k = t_of('D1', 10); fx.add(k, es('button', 0, 0.35, a=0.001, b=0.05), 0.52); fx.add(k, impact_low(90, 0.25), 0.14); blinks('D1', -10, 20, 0.30, 11)
amb.add(A_['D2'] - 0.04, es('passby', 2.2, 1.55, a=0.08, b=0.08), 0.28); bed('wet', 'D2', 'D2', 48.0, 0.14); blinks('D2', 6, 20, 0.45)
road('H1', 'H1', 34.0, 0.18); thud(W['lagta'], 0.18); fx.add(W['ruke'] - 0.55, riser(0.5), 0.07); road('H2', 'H2', 38.0, 0.18); fx.add(A_['H2'] + 0.02, es('wheel', 0.05, 0.6, a=0.004, b=0.1), 0.42); fx.add(A_['H2'], es('gasp', 0, 0.45, a=0.005, b=0.1), 0.24); fx.add(A_['H2'] + 0.06, es('skid', 0.5, 0.55, a=0.03, b=0.10), 0.30); thud(W['ruke'], 0.40)
bed('wet', 'H3', 'H3', 56.0, 0.16); blinks('H3', 2, 14, 0.40); cut('H3'); bed('wet', 'H4', 'H4', 60.0, 0.18); fx.add(A_['H4'] + 0.05, es('skid', 0.3, 0.55, a=0.05, b=0.12), 0.18); fx.add(A_['H4'], whoosh(0.6, 180, 2200), 0.10)
# what to do
road('Q1', 'Q1', 44.0, 0.11); fx.add(t_of('Q1', 6), cloth(0.35, 1400), 0.06)
k = W['low']; fx.add(k - 0.02, es('switch', 0, 0.2, a=0.001), 0.44); thud(k + 0.02, 0.26); bed('wet', 'L1', 'L1', 12.0, 0.10); k = W['fog'] - 0.02; fx.add(k, es('switch', 0, 0.2, a=0.001), 0.40); fx.add(k - 0.05, whoosh(0.5, 200, 2600), 0.09); thud(W['on'], 0.24); amb.add(A_['L2'], es('passby', 0.9, 1.2, a=0.1, b=0.1), 0.20)
road('S1', 'S1', 50.0, 0.20, 0.88, b=0.2); fx.add(W['kam'] - 0.1, whoosh(0.5, 150, 1400), 0.07); bed('wet', 'S2', 'S2', 27.0, 0.14); cut('S2', 0.05); road('S3', 'S3', 56.0, 0.11); thud(W['doori'], 0.16)
# nothing visible
road('K1', 'K1', 60.0, 0.09); bed('wind', 'K1', 'K2', 101.0, 0.12); amb.add(A_['K2'], es('truck', 7.4, 1.38, a=0.25, b=0.05), 0.50); fx.add(B_['K2'] - 0.7, riser(0.66), 0.08); thud(W['ruko'], 0.34)
t0, t1 = A_['K3'], B_['K3']; amb.add(t0 - 0.02, es('gravel', 11.0, t1 - t0 + 0.30, a=0.05, b=0.25), 0.40); cut('K3', 0.05)
k = W['on2'] - 0.10; fx.add(k, es('button', 0, 0.35, a=0.001, b=0.05), 0.34); thud(k + 0.02, 0.24); f_ = max(2, round((W['on2'] - A_['K4']) * 30 + 1)) - 3; blinks('K4', -f_, 20, 0.45, f_ + 1)
# question, save, back to the hook
road('E1', 'E1', 66.0, 0.09); fx.add(t_of('E1', 2), whoosh(0.22, 300, 2400), 0.07); fx.add(t_of('E1', 2), cloth(0.25, 1500), 0.06); blinks('E2', 2, 18, 0.45); fx.add(W['haz3'], impact_low(100, 0.25), 0.10)
road('E3', 'E3', 70.0, 0.09); amb.add(A_['E4'] - 0.03, es('passby', 1.4, 0.9, a=0.1, b=0.1), 0.24); bed('wet', 'E4', 'E5', 32.0, 0.12, b=0.02); amb.add(A_['E5'], es('passby', 0.45, B_['E5'] - A_['E5'], a=0.25, b=0.02), 0.34); fx.add(B_['E5'] - 0.75, riser(0.75), 0.04)

exec(_f(_s[_j:]))
