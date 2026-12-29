"""3dhub 'Khan Sir accident' compositor: rendered shots -> 1080x1920 graded frames with factual info cards (reported facts only),
a persistent 'Dramatised 3D reconstruction' label, sources note, 3dhub watermark and end logo; piped to ffmpeg (H.264).
Draft timing until the user's VO arrives (captions are added from the VO later).
Usage: python3 ks_compose.py [draft] [from=sec] [to=sec] [out=path] [stills=t1,t2,...]
No presenter: every frame is a rendered 3D shot or a graphic card."""
import os, subprocess, sys
sys.path.insert(0, '/home/user/project13/scripts')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import compose13 as c13
from compose13 import font, pill, two_line_card, anim_in, paste, grade, s13_frame, WM, W, H, YEL, RED, WHITE
from PIL import Image, ImageDraw
from ks_edl import EDL, STARTS, TOTAL, FPS, ts

R = '/home/user/projectks'
FR = R + '/renders/frames/'
ARGS = dict(a.split('=', 1) if '=' in a else (a, True) for a in sys.argv[1:])
DRAFT = 'draft' in ARGS
NAVY = (20, 50, 110)
DARK = (14, 14, 18)


def lab(text, size=27):
    """small always-on reconstruction label"""
    f = font('Inter-SemiBold.otf', size)
    w = int(f.getlength(text)) + 36
    img = Image.new('RGBA', (w, size + 22), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((0, 0, w - 1, size + 21), radius=(size + 22) // 2, fill=(0, 0, 0, 140))
    d.text((w / 2, (size + 22) / 2), text, font=f, fill=(240, 240, 240), anchor='mm')
    return img


LABEL = lab('Dramatised 3D reconstruction  •  based on news reports')

# cues: (t0, t1, image, y, kind) in video seconds.  Every line is a reported fact (Brut India; The Open Press).
CUES = [
    (0.2, 3.7, two_line_card('KHAN SIR', 'road accident: kya hua tha?', c1=YEL, c2=WHITE, s1=104, s2=48), 260, 'title'),
    (ts('k02', 6), ts('k02', 98), two_line_card('10 DEC  •  RAAT ~2:30 BAJE', 'Patna–Ara road, Bhojpur (Bihar)', c1=WHITE, c2=YEL, s1=56, s2=40), 270, 'pop'),
    (ts('k03', 3), ts('k03', 48), pill('AAGE: RET SE BHARA TRUCK', bg=(60, 40, 20), size=44), 290, 'pop'),
    (ts('k05', 2), ts('k05', 90), pill('REPLAY  •  SLOW MOTION', bg=DARK, size=34, border=(200, 200, 200)), 290, 'pop'),
    (ts('k05', 14), ts('k05', 90), two_line_card('SUV  →  TRUCK', 'peeche se takkar (reports)', c1=(255, 80, 80), s1=64, s2=40), 380, 'pop'),
    (ts('k06', 30), ts('k06', 148), two_line_card('SIR aur AANKH ke paas chot', 'driver bhi ghayal hua', c1=WHITE, c2=YEL, s1=52, s2=40), 280, 'pop'),
    (ts('k08', 20), ts('k08', 178), two_line_card('ESIC HOSPITAL, BIHTA', 'pehle yahan laaya gaya', c1=YEL, c2=WHITE, s1=56, s2=40), 280, 'pop'),
    (ts('k09', 160), ts('k09', 199), two_line_card('PATNA REFER', 'haalat stable (reports)', c1=YEL, c2=WHITE, s1=60, s2=40), 280, 'pop'),
    (ts('k10', 10), ts('k10', 178), two_line_card('POLICE JAANCH JAARI', 'wajah ki pushti abhi baaki', c1=WHITE, c2=YEL, s1=58, s2=40), 280, 'pop'),
]
SRC_NOTE = (ts('k10', 10), ts('k10', 178), 'Sources: Brut India, The Open Press (10 Dec 2026)')


def load_src(d, f):
    p = FR + '%s/%04d.jpg' % (d, f)
    if os.path.exists(p):
        return Image.open(p).convert('RGB')
    if DRAFT:
        im = Image.new('RGB', (720, 1280), (25, 25, 30))
        ImageDraw.Draw(im).text((360, 640), '%s #%d\n(rendering)' % (d, f), fill=(200, 200, 200), anchor='mm', align='center', font=font('Inter-Bold.otf', 40))
        return im
    raise FileNotFoundError(p)


def frame_at(gf):
    for d, a, n in EDL:
        if STARTS[d] <= gf < STARTS[d] + n:
            break
    k = gf - STARTS[d]
    if d == 'LOGO':
        return s13_frame(k, n).convert('RGB')
    base = grade(load_src(d, a + k), 1.0, gf)
    t = gf / FPS
    for t0, t1, img, y, kind in CUES:
        if t0 <= t <= t1:
            im2, dx, dy, al = anim_in(img, t, t0, t1, 'title' if kind == 'title' else 'pop')
            paste(base, im2, (W - im2.size[0]) / 2 + dx, y + dy, al)
    if SRC_NOTE[0] <= t <= SRC_NOTE[1]:
        f = font('Inter-Medium.otf', 28)
        img = Image.new('RGBA', (W, 50), (0, 0, 0, 0))
        ImageDraw.Draw(img).text((W / 2, 25), SRC_NOTE[2], font=f, fill=(235, 235, 235), anchor='mm', stroke_width=3, stroke_fill=(0, 0, 0))
        paste(base, img, 0, 1560)
    paste(base, WM, 24, 46)
    paste(base, LABEL, (W - LABEL.size[0]) / 2, 150)
    # dip to black at the real-time impact (hard cut feel) is handled by the cut itself; fade into logo
    if gf >= STARTS['LOGO'] - 6:
        base = Image.blend(base, Image.new('RGBA', (W, H), (0, 0, 0, 255)), (gf - (STARTS['LOGO'] - 6)) / 6)
    return base.convert('RGB')


def main():
    if 'stills' in ARGS:
        os.makedirs(R + '/renders/stills', exist_ok=True)
        for s in ARGS['stills'].split(','):
            gf = min(TOTAL - 1, int(float(s) * FPS))
            frame_at(gf).save(R + '/renders/stills/t%06.2f.jpg' % float(s), quality=90)
        return
    t_from = float(ARGS.get('from', 0)); t_to = float(ARGS.get('to', TOTAL / FPS))
    out = ARGS.get('out', R + '/renders/ks_noaudio.mp4')
    f0, f1 = int(t_from * FPS), min(TOTAL, int(t_to * FPS))
    cmd = ['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (W, H), '-r', str(FPS), '-i', '-',
           '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', '-profile:v', 'high', '-movflags', '+faststart', out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for gf in range(f0, f1):
        p.stdin.write(frame_at(gf).tobytes())
        if gf % 150 == 0:
            print('frame', gf, flush=True)
    p.stdin.close(); p.wait()
    print('wrote', out, TOTAL, 'frames')


if __name__ == '__main__':
    main()
