"""subtitle file for YouTube: python srt.py OUT.srt"""
import sys, overlay as o
f = lambda t: '%02d:%02d:%02d,%03d' % (t // 3600, t // 60 % 60, t % 60, round(t % 1 * 1000) % 1000)
open(sys.argv[1], 'w').write('\n'.join('%d\n%s --> %s\n%s: %s\n' % (i + 1, f(max(0, c['t0'])), f(c['t1']), o.NAME[c['who']][0], ' '.join(c['w'])) for i, c in enumerate(o.CAP)))
