"""where does a frame's time go?   python3 t_perf.py SHOT persist(0/1) [threads] [frames]"""
import sys, time
SH, PER = sys.argv[1], int(sys.argv[2]); TH = int(sys.argv[3]) if len(sys.argv) > 3 else 0; FR = [int(x) for x in (sys.argv[4] if len(sys.argv) > 4 else '10,11,12').split(',')]
T0 = time.time(); sys.argv = ['fail_shots.py', '--', 'shot=' + SH]
sys.path.insert(0, '/home/user/projectfail/scripts'); import fail_base, bpy
log = []
def rs(s, cam, name, n, args, **k):
    s.camera = cam; s.cycles.volume_bounces = 0; s.render.use_persistent_data = bool(PER)
    if TH: s.render.threads_mode = 'FIXED'; s.render.threads = TH
    st = lambda *a: log.append((time.time(), str(a[0]) if a else ''))
    bpy.app.handlers.render_stats.append(st); print('BUILD %.0fs' % (time.time() - T0), 'objects', len(s.objects), flush=True)
    for f in FR:
        log.clear(); t = time.time(); s.frame_set(f); t1 = time.time(); s.render.filepath = '/home/user/projectfail/qc/perf_%s_%d_%d.png' % (SH, PER, f); s.render.image_settings.file_format = 'PNG'; bpy.ops.render.render(write_still=True); t2 = time.time()
        ph = {}; last = t1; lab = 'start'
        for tt, tx in log + [(t2, 'end')]:
            ph[lab] = ph.get(lab, 0) + tt - last; last = tt
            tx = tx.split('|')[-1].strip(); lab = ' '.join(w for w in tx.split() if not any(c.isdigit() for c in w))[:34] or 'x'
        print('F%d total %.1fs  frame_set %.1fs ' % (f, t2 - t, t1 - t), ' '.join('%s=%.1f' % (k_, v) for k_, v in sorted(ph.items(), key=lambda z: -z[1])[:9]), flush=True)
fail_base.render_shot = rs
exec(compile(open('/home/user/projectfail/scripts/fail_shots.py').read(), 'fail_shots.py', 'exec'), {'__name__': '__main__'})
