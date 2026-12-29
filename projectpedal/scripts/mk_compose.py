s=open('/home/user/projectchain/scripts/chain_compose.py').read()
s=s.replace('projectchain','projectpedal').replace('chain_edl','pedal_edl').replace('chain_noaudio','pedal_noaudio').replace('TRAIN KI CHAIN','GALAT PEDAL')
a=s.index("# (start, end) in seconds of the recording"); b=s.index("def pill(")
s=s[:a]+'''CW = [(0.00, 0.84, 'Brake dabaya…'), (1.23, 1.68, 'par gaadi'), (1.68, 2.62, 'aur TEZ bhaagi?!'), (2.94, 3.80, 'Brake fail?'), (4.11, 4.99, 'Nahi!'), (5.11, 5.52, 'Pair hi'), (5.52, 6.57, 'GALAT pedal par tha!'),
      (6.93, 7.46, 'Hadbadi mein'), (7.46, 8.24, 'pair brake'), (8.24, 8.92, 'ki jagah…'), (9.14, 9.88, 'accelerator par'), (9.88, 10.62, 'chala jaata hai.'), (10.95, 11.36, 'Par dimaag'), (11.36, 11.95, 'bolta hai:'), (11.98, 12.72, 'main toh BRAKE'), (12.72, 13.36, 'daba raha hoon!'),
      (13.60, 14.52, 'Gaadi bhaagi…'), (14.72, 15.20, 'toh darr ke'), (15.20, 15.76, 'aur ZOR se'), (15.76, 16.25, 'dabaya…'), (16.41, 16.94, 'aur gaadi'), (16.94, 17.82, 'AUR tez!'), (18.13, 19.34, 'Sabse khatarnak baat?'),
      (19.66, 20.10, 'Driver ko'), (20.10, 21.05, 'pata hi nahi chalta…'), (21.35, 22.00, 'usse lagta hai'), (22.00, 23.09, 'brake FAIL ho gaya!'), (23.38, 24.00, 'Aisa ho,'), (24.00, 24.92, 'toh yaad rakhna:'), (25.28, 26.00, 'pehle pair'), (26.00, 26.46, 'UTHAO…'),
      (26.68, 27.16, 'phir brake'), (27.16, 27.60, 'dhoondo…'), (27.72, 28.40, 'aur poora'), (28.40, 28.85, 'DABAO!'), (29.10, 29.80, 'Kabhi galat'), (29.80, 30.62, 'pedal dabaya hai?'), (30.92, 31.84, 'YES ya NO?'), (32.06, 32.70, 'Sach bolna…'), (32.74, 33.50, 'warna ek'), (33.50, 34.14, 'din tum bhi'), (34.14, 35.00, 'bologe…')]
CAPS = [(TW(a), TW(b), x) for a, b, x in CW]
_F = ImageFont.truetype(R + '/assets/font/Nunito_900Black.ttf', 74); _CI = {}


def caption_at(t):
    """small white rounded letters with a thin black outline and soft shadow; quick pop on entry"""
    for i, (a, b, x) in enumerate(CAPS):
        nx = CAPS[i + 1][0] if i + 1 < len(CAPS) else TOTAL / FPS
        if a - 0.02 <= t < min(b + 0.10, nx - 0.02):
            if i not in _CI:
                w = int(_F.getlength(x)) + 60; im = Image.new('RGBA', (w, 130), (0, 0, 0, 0)); sh = im.copy(); ImageDraw.Draw(sh).text((w / 2, 69), x, font=_F, fill=(0, 0, 0, 150), anchor='mm', stroke_width=7, stroke_fill=(0, 0, 0, 150)); im = sh.filter(ImageFilter.GaussianBlur(5)); ImageDraw.Draw(im).text((w / 2, 65), x, font=_F, fill=(255, 255, 255, 255), anchor='mm', stroke_width=5, stroke_fill=(0, 0, 0, 255)); _CI[i] = im
            im = _CI[i]; k = (t - a + 0.02) * FPS; z = {0: 0.86, 1: 1.05}.get(int(k + 0.01), 1.0)
            return im if z == 1.0 else im.resize((int(im.width * z), int(im.height * z)), Image.LANCZOS)
    return None


'''+s[b:]
import re
s=re.sub(r"HITS = \[.*", "HITS = []          # kicks are animated in the shots", s)
s=s.replace("if sf == 1 and nm not in ('C1', 'C2'):","if sf == 1 and nm not in ('P1',):").replace("src_frame('C1', 1","src_frame('P1', 1").replace("if gf >= TOTAL - 8:","if gf >= TOTAL - 4:").replace("(gf - (TOTAL - 8)) / 8.0","(gf - (TOTAL - 4)) / 5.0")
s=s.replace("int(H * 0.70))","int(H * 0.765) - cap.size[1] // 2)")
s=s.replace("dx = 6 * math.sin(t * 0.9 + 1.3) + 2.5 * math.sin(t * 2.3 + 0.4)","dx = 0.0").replace("dy = 4 * math.sin(t * 0.7 + 2.1) + 2 * math.sin(t * 1.9 + 1.0)","dy = 0.0").replace("zm = 1.02 *","zm = 1.0 *").replace("0, zoom=1.02)","0, zoom=1.0)")
open('pedal_compose.py','w').write(s)
