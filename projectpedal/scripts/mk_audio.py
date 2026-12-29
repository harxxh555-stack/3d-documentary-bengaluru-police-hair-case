s=open('/home/user/projectchain/scripts/chain_audio.py').read().replace('projectchain','projectpedal').replace('chain_edl','pedal_edl').replace('chain_mix_raw','pedal_mix_raw').replace('TRAIN KI CHAIN','GALAT PEDAL')
a=s.index("# hook: the chain is yanked"); b=s.index("vo = Track()\nVOP"); s=s[:a]+'''_c = es('cabin'); 
def eng(tr, shot0, shot1, at, g, rate=1.0, a=0.05, b=0.06):
    t0, t1 = A_[shot0], B_[shot1]; tr.add(t0 - 0.02, es('cabin', at, (t1 - t0 + 0.05) * rate, a=a, b=b, rate=rate), g)
def ped(t, g=0.5, which=8.0):
    fx.add(t - 0.03, es('pedal', which, 0.45, a=0.002, b=0.15), g); fx.add(t, impact_low(70, 0.35), g * 0.35)
# hook: stamp, engine leaps
eng(amb, 'P1', 'P1', 2.0, 0.10, a=0.01); k = t_of('P1', 7); fx.add(k - 0.22, whoosh(0.24, 250, 2600), 0.07); ped(k, 0.62); thud(k, 0.34); fx.add(k + 0.05, es('cabin', 9.0, 0.6, a=0.08, b=0.12, rate=1.15), 0.28)
fx.add(A_['P2'] - 0.05, es('pull', 3.9, 1.65, a=0.03, b=0.30), 0.62); fx.add(t_of('P2', 15), es('passby', 18.1, 1.1, a=0.15, b=0.5), 0.46); fx.add(t_of('P2', 14) - 0.1, whoosh(0.4, 200, 3200), 0.12); thud(t_of('P2', 17), 0.20)
# driver, drop to his feet, reveal
eng(amb, 'P3', 'P4', 11.5, 0.14); thud(A_['P3'], 0.26); cut('P3', 0.05); fx.add(A_['P4'] + 0.12, whoosh(0.62, 180, 3600), 0.15); k = W(5.55); thud(k, 0.36); fx.add(k, es('pedal', 4.4 / 2 - 0.02, 0.4, b=0.15), 0.22); eng(amb, 'P5', 'P5', 14.0, 0.13)
# the hurried foot
eng(amb, 'P6', 'P7', 4.0, 0.10); fx.add(t_of('P6', 4), cloth(0.35, 1500), 0.10); fx.add(t_of('P6', 12), whoosh(0.35, 250, 2000), 0.07); fx.add(t_of('P6', 38), cloth(0.40, 1700), 0.09); k = t_of('P7', 11); fx.add(k - 0.2, whoosh(0.2, 300, 2500), 0.06); ped(k, 0.58); thud(k, 0.30); fx.add(k + 0.03, es('cabin', 8.5, B_['P7'] - k, a=0.10, b=0.08, rate=1.1), 0.20)
# inside the body: heartbeat, rushing signal, press
amb.add(A_['P8'] - 0.05, es('heart', 1.0, B_['P8'] - A_['P8'] + 0.1, a=0.05, b=0.12), 0.62); cut('P8', 0.09); fx.add(t_of('P8', 26), whoosh(0.85, 160, 1900), 0.15); k = t_of('P8', 50); ped(k, 0.40); thud(k, 0.30)
# wheelspin, scream, floor it, needle, windscreen
fx.add(A_['P9'] - 0.02, es('pull', 4.1, 1.05, a=0.02, b=0.15), 0.62); cut('P9', 0.06); eng(fx, 'P10', 'P10', 13.0, 0.30, 1.12); thud(A_['P10'], 0.22); k = t_of('P11', 8); ped(k, 0.66); thud(k, 0.42); eng(fx, 'P11', 'P11', 14.0, 0.28, 1.12, b=0.02); eng(fx, 'P12', 'P13', 15.5, 0.36, 1.18, a=0.02, b=0.03); cut('P12', 0.08); amb.add(A_['P13'], windy(B_['P13'] - A_['P13']), 0.16); fx.add(t_of('P13', 8), whoosh(0.30, 200, 3000), 0.16); fx.add(t_of('P13', 17), whoosh(0.28, 200, 3000), 0.12)
# time slows
thud(A_['P14'], 0.46); amb.add(A_['P14'], es('heart', 1.0, B_['P14'] - A_['P14'] + 0.05, a=0.02, b=0.15), 0.66); eng(amb, 'P15', 'P15', 5.0, 0.11); fx.add(t_of('P15', 7), cloth(0.25, 1500), 0.05)
# the untouched brake
amb.add(A_['P16'] - 0.03, es('spin', 17.5, (B_['P16'] - A_['P16'] + 0.06) * 1.4, a=0.05, b=0.08, rate=1.4), 0.24); cut('P16', 0.08); fx.add(t_of('P16', 12), whoosh(0.7, 200, 2200), 0.08); thud(W(22.32), 0.30)
fx.add(A_['P17'] - 0.05, es('pull', 5.0, 1.5, a=0.05, b=0.25), 0.40); fx.add(t_of('P17', 8), es('skid', 0.9, 0.6, a=0.05, b=0.2), 0.10); fx.add(t_of('P17', 24), es('skid', 0.9, 0.6, a=0.05, b=0.2), 0.09)
# lift, find, press
k = W(25.90); eng(amb, 'P18', 'P18', 5.0, 0.08); fx.add(k, es('pedal', 0.0, 0.4, a=0.002, b=0.15), 0.40); fx.add(k + 0.02, whoosh(0.30, 300, 2400), 0.10); eng(amb, 'P19', 'P19', 3.0, 0.07); fx.add(t_of('P19', 4), cloth(0.45, 1600), 0.10); fx.add(W(27.35), es('pedal', 2.0, 0.35, b=0.15), 0.26); k = W(28.12) + 0.10; ped(k, 0.56, 4.5); thud(k, 0.30)
k = t_of('P20', 3); fx.add(k, impact_low(60, 0.6), 0.34); fx.add(k, es('squeak', 0.0, 0.42, a=0.01, b=0.12), 0.20); fx.add(k + 0.02, es('skid', 0.10, 1.05, a=0.03, b=0.35), 0.50); k = t_of('P21', 13); thud(k, 0.34); fx.add(k, cloth(0.25, 900), 0.10); amb.add(A_['P21'], es('street', 40, B_['P21'] - A_['P21'] + 0.05, a=0.15, b=0.1), 0.26)
# question, relief, back to the hook
amb.add(A_['P22'], es('street', 60, B_['P23'] - A_['P22'] + 0.05, a=0.08, b=0.1), 0.14); cut('P22', 0.06); k = W(31.25); fx.add(k, whoosh(0.24, 300, 2400), 0.08); fx.add(t_of('P23', 2), es('breath', 0.4, 1.0, a=0.05, b=0.3), 0.10); eng(amb, 'P24', 'P24', 1.0, 0.10); fx.add(t_of('P24', 8), cloth(0.40, 1500), 0.08); fx.add(B_['P24'] - 0.65, riser(0.65), 0.06)

'''+s[b:]
open('pedal_audio.py','w').write(s)
c=open('pedal_compose.py').read()
if 'def look(' not in c:
    c=c.replace("PUNCH = {}","def look(a):\n    \"\"\"clean, bright, slightly richer colour (matches the reference shorts)\"\"\"\n    x = np.clip(a / 255.0, 0, 1); l = x.mean(-1, keepdims=True); x = l + (x - l) * 1.10; x = np.clip(x, 0, 1) ** 0.93; x = x + 0.05 * (x - 0.5) * (1 - np.abs(2 * x - 1)); return np.clip(x, 0, 1) * 255.0\n\n\nPUNCH = {}",1).replace("    img = to_img(a)\n    if True:","    img = to_img(look(a))\n    if True:")
    open('pedal_compose.py','w').write(c)
