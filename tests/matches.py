"""Many short matches at once.  tests/matches.py ROM count [first seed] [holes]: prints only what went wrong, and a summary."""
import sys, io, contextlib, traceback; sys.path[:0] = ['tests', 'tools/emu', 'course', 'tools']
from multiprocessing import get_context
def job(a):
    rom, s, nh = a; import match; f = io.StringIO(); L = []; ini = match.Bot.__init__
    def init(b, *p, **k): ini(b, *p, **k); L.append(b)
    match.Bot.__init__ = init
    try:
        with contextlib.redirect_stdout(f): match.main(rom, 1 + (s % 4 > 0), s % 3, s, None, nh)
        return s, [x.strip() for x in f.getvalue().split('\n') if 'BAD' in x], nh, ''
    except Exception as e:
        b = L[0]; t = [x for x in traceback.extract_tb(e.__traceback__) if x.filename.endswith('match.py')][-1]; w = [b.z(n) for n in ('zBusy', 'zPlr', 'zHole', 'zPose', 'zClub', 'zBank', 'zRP', 'zPhase')]; x = len(b.lines); b.a.run(300)
        return s, ['STOPPED ' + repr(e)[:110]], nh, f'match.py:{t.lineno} {t.line[:90]} | frame {x} busy,plr,hole,pose,club,bank,page,phase {w} gDone {b.p1("gDone")},{b.p1("gDone", 1)} gStrk {b.p1("gStrk")},{b.p1("gStrk", 1)} sMus {b.p1("sMus")} later {b.z("zBusy")} {b.text()}'
if __name__ == '__main__':
    rom = sys.argv[1]; n = int(sys.argv[2]); s0 = int(sys.argv[3]) if len(sys.argv) > 3 else 1; nh = int(sys.argv[4]) if len(sys.argv) > 4 else 2
    with get_context('spawn').Pool(8, maxtasksperchild=1) as p: R = p.map(job, [(rom, s, nh) for s in range(s0, s0 + n)], 1)
    bad = [r for r in R if r[1]]
    for r in bad: print('seed', r[0], r[1][:3], r[3])
    print(rom, 'matches', len(R), 'holes', sum(r[2] for r in R), 'with mismatches', sum('BAD' in r[1][0] for r in bad), 'stopped', sum('STOPPED' in r[1][0] for r in bad)); sys.exit(len(bad) > 0)
