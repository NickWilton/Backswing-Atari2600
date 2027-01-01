"""One ball only: P1's size register also sets how many copies of M1 (the ball) are drawn, so on every far row it must
   ask for a single copy, 1 pixel wide (2 on the green, but for the six rows at the horizon).  The holes are really played: a fresh start leaves scratch memory too clean to show a mistake.
   tests/ghosts.py [ROM] [rounds]"""
import sys; sys.path[:0] = ['tests', 'tools/emu', 'course', 'tools']
from multiprocessing import get_context
ROM = next((a for a in sys.argv[1:] if a.endswith('.bin')), 'dist/Backswing_NTSC.bin'); N = int(next((a for a in sys.argv[1:] if a.isdigit()), 4)); FARN = 37; oNUS = 0x340     # picture RAM
def job(a):
    import bot, round as R; hn, seed = a; out = []; ini = bot.Bot.__init__
    def init(s, *p, **k):
        ini(s, *p, **k); last = [1]
        def look(b):
            z = b.z('zBusy')
            if last[0] and not z: v = [int(x) for x in b.a.e7[oNUS:oNUS + FARN]]; out.append((hn, seed, len(out), b.z('zZoom'), sorted({x for i, x in enumerate(v) if x & 7 not in (0, 5, 7) or (i < 31 and x >> 4 != (b.z('zZoom') >= 4))}), sorted({x >> 4 for x in v})))
            last[0] = z
        s.onframe = look
    bot.Bot.__init__ = init; r = R.hole((ROM, hn, seed, 1, None)); bot.Bot.__init__ = ini; return r[2], out[1:]                 # (the first one is power-on noise)
def main():
    with get_context('spawn').Pool(8, maxtasksperchild=1) as p: R = p.map(job, [(h, 20 + s) for h in range(1, 19) for s in range(N)], 1)
    V = [v for r in R for v in r[1]]; bad = [v for v in V if v[4]]
    print('holes', len(R), 'unfinished', sum(r[0] <= 0 for r in R), 'views', len(V), 'with ghost balls', len(bad), '(zoom, ball width bits)', sorted({(v[3], w) for v in V if not v[4] for w in v[5]}))
    for v in bad[:6]: print('  hole', v[0], 'seed', v[1], 'view', v[2], 'zoom', v[3], [hex(x) for x in v[4]])
    return len(bad)
if __name__ == '__main__': sys.exit(main() > 0)
