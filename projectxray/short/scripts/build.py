"""Generates the short-cut scripts from the original XRAY ones (originals are only read)."""
S='/home/user/projectxray/scripts/'
R="/home/user/projectxray/short"
# ---- EDL
e=open(S+'xray_edl.py').read()
a=e.index('# (name, t0'); b=e.index("VO = bool(")
EDL='''EDL = [('X1', 0.00, 1.10, 'X1', 1, 'fit'), ('X2', 1.10, 1.95, 'X2', 1, 'fit', 1.0), ('X3', 1.95, 3.00, 'X3', 1, 'fit'),
       ('X19', 3.00, 4.80, 'X19', 1, 'fit'), ('X8', 4.80, 8.00, 'X8', 1, 'fit'), ('X9', 8.00, 10.10, 'X9', 1, 'fit'),
       ('X10', 10.10, 12.50, 'X10', 1, 'fit'), ('X11', 12.50, 13.60, 'X11', 22, 'fit'), ('X12', 13.60, 15.00, 'X12', 12, 'fit'),
       ('X13', 15.00, 17.00, 'X13', 18, 'fit'), ('X15', 17.00, 18.30, 'X15', 1, 'fit'), ('X17', 18.30, 22.30, 'X17', 1, 'fit'),
       ('X14', 22.30, 24.10, 'X14', 1, 'fit'), ('X21', 24.10, 26.20, 'X21', 20, 'fit'), ('X22', 26.20, 28.00, 'X22', 1, 'fit')]
'''
e=e[:a]+EDL+e[b:]
e=e.replace("from xray_vo_map import","from short_vo_map import")
open('xray_edl.py','w').write(e)
# ---- compose
c=open(S+'xray_compose.py').read()
def rep(o,n):
    global c
    assert c.count(o)==1,(c.count(o),o[:60]); c=c.replace(o,n)
rep("sys.path.insert(0, '/home/user/projectxray/scripts')","sys.path.insert(0, '/home/user/projectxray/short/scripts')")
rep("R = '/home/user/projectxray'; FR = R + '/renders/frames/'","R = '/home/user/projectxray/short'; FR = '/home/user/projectxray/renders/frames/'")
a=c.index('CAPS = [(0.10'); b=c.index('if VO:\n    CAPS')
c=c[:a]+'''CAPS = [(0.05, 1.90, 'Bag mein GUN dikhi… par gun thi hi nahi!'),
        (1.95, 2.95, 'Kyun?'),
        (3.05, 4.75, 'Glitch nahi… machine ne jaan-boojh kar dikhayi!'),
        (4.85, 7.95, 'Machine ke paas gun, chaaku, bomb ki hazaaron NAKLI photos hain…'),
        (8.05, 10.0, '…jo woh asli bag ki X-ray pe chipka deti hai.'),
        (10.1, 12.4, 'Ise kehte hain TIP — officer ka SECRET test!'),
        (12.5, 14.9, 'Pakad liya? Test pass.'),
        (15.0, 16.9, 'Miss kiya? Sab record ho jaata hai!'),
        (17.0, 18.2, 'Par itna drama kyun?'),
        (18.4, 22.2, 'Kyunki America mein lagbhag 1 lakh 35 hazaar passengers pe sirf 1 gun milti hai.'),
        (22.3, 24.0, 'Aur itni rare cheez dimaag miss kar deta hai.'),
        (24.1, 26.1, 'Isliye asli gun se pehle… nakli gun aati hai.'),
        (26.2, 27.9, 'Toh kya pata… kal tumhare hi…')]
'''+c[b:]
a=c.index('INFO = [(0.05'); b=c.index('if VO:\n    INFO')
c=c[:a]+'''HOOK1 = stack(with_emoji(big([('BAG MEIN ', WHITE), ('GUN?!', RD)], 104), '😳'), big([('PAR THI HI ', WHITE), ('NAHI!', YEL)], 84), gap=-6)
KYUN = big([('KYUN?', YEL)], 200, stroke=14)
SECRET = card([('OFFICER KA ', WHITE), ('SECRET TEST', YEL)], 'Threat Image Projection', s1=56, s2=40)
QUIZ = card([('TUMHE PATA THA?', WHITE)], [('YES ya NO', YEL)], s1=64, s2=60)
INFO = [(0.0, 1.95, HOOK1, Y0), (1.95, 3.00, KYUN, Y0 - 20), (3.05, 4.80, GLITCH, Y0),
        (4.90, 7.95, FAKE, Y0), (13.75, 14.95, SAFE, int(H * 0.555)), (15.3, 16.95, REC, int(H * 0.555)),
        (17.05, 18.25, WHY, Y0), (22.35, 24.05, RARE, Y0), (26.25, 27.75, QUIZ, Y0)]
STAMPS = [(13.6, 14.95, TEST, 0.30), (15.0, 16.95, MISS, 0.30), (t_of('X21', 52), 26.15, REAL, 0.30)]
HITS = [0.0, t_of('X2', 12), 1.95, 3.0, 4.8, 8.0, 10.1, t_of('X11', 40), 13.6, 15.0, 17.0, 18.3, 20.6, t_of('X21', 52)]
GLITCHES = [(3.0, 0.30), (3.8, 0.15), (8.0, 0.2), (10.1, 0.25)]
ALARM = [(t_of('X2', 12), 3.0), (t_of('X21', 52), 26.2)]
'''+c[b:]
rep("if nm == 'X10' and lt > 1.0:","if nm == 'X10' and lt > 0.45:")
rep("k = min(1, (lt - 1.0) / 0.2); sc = 1.5","k = min(1, (lt - 0.45) / 0.2); sc = 1.5")
rep("if lt > 1.35:","if lt > 0.85:")
rep("img.alpha_composite(fade(TIP2, min(1, (lt - 1.35) / 0.2)), ((W - TIP2.size[0])","img.alpha_composite(fade(SECRET, min(1, (lt - 0.85) / 0.2)), ((W - SECRET.size[0])")
rep("u = min(1, tp / 1.4)","u = min(1, tp / 0.9)")
c=c.replace("if tp < 3.5:","if tp < 2.3:"); rep("if tp >= 1.9 and tp < 3.5:","if tp >= 1.0 and tp < 2.3:")
rep("(tp - 1.9) / 1.0","(tp - 1.0) / 0.7"); rep("if tp >= 3.5:","if tp >= 2.3:"); rep("(tp - 3.5) / 0.15","(tp - 2.3) / 0.15")
open('xray_compose.py','w').write(c)
# ---- audio
s=open(S+'xray_audio.py').read()
def r2(o,n):
    global s
    assert s.count(o)==1,(s.count(o),o[:60]); s=s.replace(o,n)
r2("sys.path.insert(0, '/home/user/projectxray/scripts')","sys.path.insert(0, '/home/user/projectxray/short/scripts')")
r2("R = '/home/user/projectxray'\n","R = '/home/user/projectxray/short'\n")
a=s.index('# ---------- HOOK 0-4.7'); b=s.index('vo = Track()\n')
s=s[:a]+'''# ---------- hook
punch(0.0, 1.1, whoosh_in=False)
fx.add(0.02, riser(t_of('X2', 12)), 0.06)
fx.add(t_of('X2', 12), slam(), 0.55); fx.add(t_of('X2', 12), sub_boom(1.6, 70, 26), 0.35)
fx.add(ST['X3'], whoosh(0.3, 300, 3500), 0.08); fx.add(ST['X3'], impact_low(52, 0.9), 0.25)
fx.add(ST['X3'] + 0.2, heartbeat(3, 120), 0.20)
fx.add(ST['X19'] - 0.45, riser(0.45), 0.08); punch(ST['X19'], 1.0, whoosh_in=False)
fx.add(W(3.8), hit_pop(), 0.05)
# ---------- fake photos -> icon flies in
punch(ST['X8'], 0.9)
amb.add(ST['X8'], shimmer(EN['X9'] - ST['X8']), 0.05)
for k in range(6):
    fx.add(ST['X8'] + 0.15 + 0.22 * k, hit_pop(0.12), 0.025, rnd.uniform(-0.5, 0.5))
fx.add(ST['X9'], whoosh(0.5, 200, 4000), 0.10)
fx.add(t_of('X9', 41) - 0.35, whoosh(0.45, 100, 2000), 0.12)
fx.add(t_of('X9', 53), impact_low(55, 0.8), 0.30); fx.add(t_of('X9', 53), sub_boom(1.0, 80, 30), 0.22)
# ---------- TIP
punch(ST['X10'], 1.0); fx.add(ST['X10'] + 0.45, stamp_thud(), 0.24); fx.add(ST['X10'] + 0.85, stamp_thud(), 0.14)
# ---------- press, pass, miss
fx.add(ST['X11'], whoosh(0.3, 300, 3000), 0.06); fx.add(t_of('X11', 40), slam() * 0.7, 0.42)
punch(ST['X12'], 0.7); fx.add(ST['X12'], stamp_thud(), 0.25)
punch(ST['X13'], 0.9); fx.add(ST['X13'], stamp_thud(), 0.30); fx.add(W(15.3), pen_scratch(1.1), 0.07)
# ---------- why
fx.add(ST['X15'] - 0.25, whoosh(0.35, 200, 3000), 0.09); amb.add(ST['X15'], murmur(EN['X15'] - ST['X15']), 0.08)
steps(fx, ST['X15'], EN['X15'], rate=2.4, gain=0.07, pan=0.2); fx.add(ST['X15'], sub_boom(0.9, 80, 40), 0.20)
# ---------- numbers over racing bags
punch(ST['X17'], 0.9); amb.add(ST['X17'], conveyor(EN['X17'] - ST['X17'], rate=11), 0.22)
for k in range(17):
    tt_ = ST['X17'] + (1 + k * 7 - 7) / FPS
    if ST['X17'] < tt_ < EN['X17']:
        fx.add(tt_, bag_thud(rnd.uniform(0.5, 0.9)), 0.07, rnd.uniform(-0.3, 0.3)); fx.add(tt_ + 0.1, flap(3), 0.05, 0.25)
fx.add(ST['X17'] + 1.0, whoosh(0.35, 300, 4000), 0.08); fx.add(ST['X17'] + 1.0, sub_boom(1.0, 80, 36), 0.20)
fx.add(ST['X17'] + 2.05, whoosh(0.3, 200, 3500), 0.10); fx.add(ST['X17'] + 2.3, impact_low(48, 1.4), 0.40)
fx.add(ST['X17'] + 2.3, sub_boom(1.6, 70, 26), 0.32)
# ---------- quiet beat, then the real gun
fx.add(ST['X14'] + 0.2, chair_creak(), 0.08)
amb.add(ST['X21'], drone(EN['X21'] - ST['X21'] + 0.3), 0.10); fx.add(ST['X21'] + 0.05, heartbeat(2, 110), 0.20)
punch(t_of('X21', 52), 1.25); fx.add(t_of('X21', 52), impact_low(42, 1.4), 0.45)
# ---------- bag back, riser into the loop
fx.add(ST['X22'] - 0.25, whoosh(0.35, 300, 3000), 0.07); fx.add(ST['X22'] + 0.05, conveyor(1.0, rate=14) * 0.6, 0.12)
fx.add(EN['X22'] - 0.7, riser(0.7), 0.07)

'''+s[b:]
r2("(0.3 * SR)))[:, None]","(0.04 * SR)))[:, None]")   # near-hard end so the loop has no hole
s=s.replace("float(ARGS.get('vo_at', 0.0))","float(ARGS.get('vo_at', 0.0))")
open('xray_audio.py','w').write(s)
