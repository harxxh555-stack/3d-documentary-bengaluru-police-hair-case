"""Watch rendered frames; when every shot of a timeline scene is complete, build a
captioned preview MP4 (with the current audio mix) into output/scenes/. Exits after
each new preview so the caller can review/send it. Re-run to continue."""
import json, os, subprocess, sys, time
R = '/home/user/project'
TL = json.load(open(R + '/renders/timeline.json'))
OUT = R + '/output/scenes'
os.makedirs(OUT, exist_ok=True)

def ready(s):
    for c in s['clips']:
        if c[0] == 'seq':
            d = R + '/renders/frames/' + c[1]
            if not os.path.exists('%s/%04d.jpg' % (d, c[2] + c[3] - 1)):
                return False
            # last frame must be fully written
            if time.time() - os.path.getmtime('%s/%04d.jpg' % (d, c[2] + c[3] - 1)) < 20:
                return False
    if s['name'] == 'S08':   # phone screen plays s07d footage
        f = R + '/renders/frames/s07d/0155.jpg'
        return os.path.exists(f) and time.time() - os.path.getmtime(f) > 20
    return True

def build(s):
    name = s['name']; a, b = s['start'], s['start'] + s['dur']
    v = OUT + '/.%s_v.mp4' % name
    subprocess.run(['python3', R + '/scripts/compose.py', 'from=%.3f' % a, 'to=%.3f' % b, 'out=' + v], check=True, cwd=R + '/scripts')
    out = OUT + '/%s.mp4' % name
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', v, '-ss', '%.3f' % a, '-t', '%.3f' % (b - a), '-i', R + '/audio/mix_raw.wav',
                    '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out], check=True)
    os.remove(v)
    print('PREVIEW', out, flush=True)

while True:
    built = False
    for s in TL['scenes']:
        if not os.path.exists('%s/%s.mp4' % (OUT, s['name'])) and ready(s):
            build(s); built = True
    if built:
        sys.exit(0)
    time.sleep(60)
