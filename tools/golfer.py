"""Procedural golfer: a 3-D skeleton swung on an inclined plane, projected down
the target line and rasterised to two 8-pixel players (16 x 52, one colour per
half every 4 lines) plus a missile for the club, steered by HMOVE.

  python tools/golfer.py build            -> build/golfer.bin / .inc
  python tools/golfer.py build preview.png
"""
import sys, math, os
import numpy as np
X0, LINES = 67, 52                     # left pixel of player 0, height
PXM, LNM = 15.8, 26.6                  # pixels and scanlines per metre
FX, FY = 75.5, 46.5                    # where the feet stand (pixel, line)
HAT, SKIN, SHIRT, PANTS, SHOE = range(5)

def proj(p):
    s = 1 / (1 + (p[2]) / 6.0)
    return FX + p[0] * PXM * s, FY - (p[1] + 0.10) * LNM * s + 0.10 * LNM

# key poses, metres, seen down the target line
#  lean  hipx  hipy  headdx  grip x,y      club head x,y   heel  arms behind?
POSES = [
    (1.00, -.13, .90, 0,    ( .37,  .86), ( .96,  .02), 0,   0),   # 0 address
    (1.00, -.13, .90, 0,    ( .37,  .88), ( .90,  .18), 0,   0),   # 1 takeaway
    (1.00, -.12, .90, 0,    ( .36,  .93), ( .78,  .68), 0,   0),   # 2 club level
    (1.00, -.11, .90, 0,    ( .32, 1.13), ( .22, 1.66), 0,   0),   # 3 arms level
    (1.00, -.10, .90, -.01, ( .20, 1.38), (-.12, 1.78), 0,   0),   # 4
    (1.00, -.09, .90, -.02, ( .06, 1.54), (-.34, 1.74), 0,   0),   # 5
    (1.00, -.08, .90, -.02, (-.03, 1.60), (-.40, 1.42), 0,   0),   # 6 top
    (1.00, -.11, .90, 0,    ( .14, 1.43), (-.28, 1.74), 0,   0),   # 7 start down
    (1.00, -.13, .90, 0,    ( .30, 1.10), ( .00, 1.60), 0,   0),   # 8
    (1.00, -.15, .89, 0,    ( .37,  .88), ( .66,  .42), .03, 0),   # 9 late release
    ( .97, -.15, .90, 0,    ( .39,  .86), ( .96,  .03), .05, 0),   # 10 impact
    ( .90, -.13, .91, .01,  ( .40,  .90), ( .88,  .46), .09, 0),   # 11 through
    ( .72, -.09, .89, .00,  ( .36, 1.18), ( .30, 1.70), .13, 0),   # 12
    ( .42, -.04, .87, -.01, ( .12, 1.47), (-.22, 1.76), .17, 1),   # 13
    ( .24, -.02, .855, -.01, (-.03, 1.47), (-.44, 1.08), .20, 1),   # 14 finish
    (1.00, -.13, .90, 0,    ( .39,  .87), ( .93,  .14), 0,   0),   # 15 putt, through
]
LOWER = [0] * 9 + [1, 1, 2, 2, 3, 3, 0]     # which frames share their legs
LEGREF = [0, 10, 12, 14]
def skeleton(i):
    lean, hipx, hipy, hdx, g, c, heel, behind = POSES[i]
    hip = np.array([hipx, hipy, 0]); sp = math.radians(33) * lean
    sh = hip + .52 * np.array([math.sin(sp), math.cos(sp), 0])
    head = sh + np.array([.10 * lean + .02 + hdx, .19 + .03 * (1 - lean), 0])
    grip = np.array([g[0], g[1], 0]); club = np.array([c[0], c[1], 0])
    m = (sh + grip) / 2; d = grip - sh; n = np.array([d[1], -d[0], 0]); n /= max(.01, np.linalg.norm(n))
    fold = max(0, .56 - np.linalg.norm(d)) * .45
    return dict(hip=hip, sh=sh, head=head, grip=grip, club=club, elbow=m + fold * n, heel=heel, behind=behind)

def raster(i, ss=8, armless=False):
    k = skeleton(i); H, Wd = LINES * ss, 16 * ss
    yy, xx = np.mgrid[0:H, 0:Wd]; px = X0 + (xx + .5) / ss; ln = (yy + .5) / ss
    cls = np.full((H, Wd), -1)
    def cap(a, b, r0, r1, c):          # tapered capsule in metres
        ax, ay = proj(a); bx, by = proj(b)
        ux, uy = (px - ax) / PXM, (ln - ay) / LNM; vx, vy = (bx - ax) / PXM, (by - ay) / LNM
        t = np.clip((ux * vx + uy * vy) / max(1e-6, vx * vx + vy * vy), 0, 1)
        d = np.hypot(ux - t * vx, uy - t * vy); cls[d < r0 + (r1 - r0) * t] = c
    V = np.array
    hip, sh, head, grip, el = k['hip'], k['sh'], k['head'], k['grip'], k['elbow']
    h = k['heel']
    # far (left) leg, then near (right) leg
    for z, lift in ((.24, 0), (-.20, h)):
        kn = V([.07 + .3 * lift, .48, z * .8]); an = V([-.02, .09 + lift, z])
        cap(hip + V([.01, -.02, z * .4]), kn, .125, .085, PANTS); cap(kn, an, .082, .055, PANTS)
        cap(an + V([-.03, -.03, 0]), V([.15, .04, z]), .055, .045, SHOE)
    cap(hip + V([-.01, .03, 0]), hip + V([.0, -.06, 0]), .15, .14, PANTS)
    cap(hip + V([.02, .10, 0]), sh + V([-.02, -.06, 0]), .135, .165, SHIRT)
    behind = k['behind']
    def arms():
        cap(sh + V([.02, -.02, 0]), el, .075, .06, SHIRT); cap(el, grip, .05, .045, SKIN); cap(grip, grip, .06, .06, SKIN)
    if behind and not armless: arms()
    cap(sh + V([.03, .05, 0]), head, .06, .07, SKIN)
    cap(head, head + V([.03, -.03, 0]), .105, .095, SKIN)
    cap(head + V([-.03, .075, 0]), head + V([.03, .08, 0]), .085, .085, HAT)
    cap(head + V([.05, .055, 0]), head + V([.17, .045, 0]), .03, .024, HAT)
    if not behind and not armless: arms()
    cov = np.zeros((LINES, 16)); col = np.full((LINES, 16), -1)
    for y in range(LINES):
        for x in range(16):
            b = cls[y * ss:(y + 1) * ss, x * ss:(x + 1) * ss].ravel(); f = b[b >= 0]
            cov[y, x] = len(f) / b.size
            if len(f): col[y, x] = np.bincount(f).argmax()
    bits = cov >= .5
    for y in range(1, LINES - 1):       # trim one-line, one-pixel bumps
        for x in range(1, 15):
            if bits[y, x] and not bits[y - 1, x] and not bits[y + 1, x] and not (bits[y, x - 1] and bits[y, x + 1]): bits[y, x] = False
    half = np.full((13, 2), -1)
    for g in range(13):
        for s in range(2):
            o = g * 4 + s               # COLUP1 takes effect one line later
            m = bits[o:o + 4, s * 8:s * 8 + 8]; c = col[o:o + 4, s * 8:s * 8 + 8][m]
            if len(c):
                n = np.bincount(c[c >= 0], minlength=5) * np.array([1.3, .8, 1, 1, 1.2]); half[g, s] = n.argmax()
    return bits, half, k

def clubtrack(k):
    """M0 position per row B-line, club row range, width."""
    (gx, gy), (cx, cy) = proj(k['grip']), proj(k['club'])
    # extend the shaft a little into the hands
    y0, y1 = sorted((gy, cy)); flip = gy > cy
    def xat(y):
        if abs(cy - gy) < 1e-3: return (gx + cx) / 2
        return gx + (cx - gx) * min(1, max(0, (y - gy) / (cy - gy)))
    rows = [r for r in range(25, -1, -1) if y0 - .8 <= 2 * (25 - r) + 1.5 <= y1 + .8]
    if not rows: rows = [max(0, min(25, int(round(25 - (y0 + y1) / 4))))]
    slope = abs(cx - gx) / max(1, (y1 - y0))           # pixels per line
    w = 0 if slope <= 1.1 else 1 if slope <= 2.2 else 2 if slope <= 4.5 else 3
    wp = 1 << w
    want = {}
    for r in rows:
        y = 2 * (25 - r) + 1.5; want[r] = xat(y) - wp / 2 + .5
    # dynamic programme over even steps: x[r-1] = x[r] + 2h, h in -7..8
    INF = 1e9; lo, hi = 40, 120
    start = 71; best = {}; prev = []
    cost = {start + 2 * h: (0 if 1 else 0) for h in range(-7, 9)}       # row 25 from the entry offset
    def pen(r, x): return (x - want[r]) ** 2 if r in want else 0.0
    cost = {x: pen(25, x) for x in cost}; trace = [{x: None for x in cost}]
    for r in range(24, -1, -1):
        new, tr = {}, {}
        for x, c in cost.items():
            for h in range(-7, 9):
                n = x + 2 * h
                if not lo <= n <= hi: continue
                v = c + .02 * abs(h) + pen(r, n)
                if v < new.get(n, INF): new[n] = v; tr[n] = x
        cost = new; trace.append(tr)
    x = min(cost, key=cost.get); xs = [x]
    for tr in reversed(trace[1:]): x = tr[x]; xs.append(x)
    xs = xs[::-1]                                      # index 0 = row 25
    X = {25 - i: v for i, v in enumerate(xs)}
    return X, set(rows), w, start

def hm(right): return ((-right) & 15) << 4
def frame(i, armless=False):
    bits, half, k = raster(i, armless=armless); X, rows, w, start = clubtrack(k)
    b = lambda y, s: int(''.join('1' if v else '0' for v in bits[y, s * 8:s * 8 + 8]), 2)
    G0, G1 = [b(y, 0) for y in range(LINES)], [b(y, 1) for y in range(LINES)]
    HMC = []
    for r in range(26):
        h = (X[r - 1] - X[r]) // 2 if r else 0
        HMC.append(hm(h) | (2 if r in rows else 0))
    return dict(G0=G0, G1=G1, half=half, HMC=HMC, w=w, init=hm((X[25] - start) // 2), X=X, rows=rows)

def preview(frames, path):
    from PIL import Image
    C = {HAT: (236, 236, 236), SKIN: (224, 150, 104), SHIRT: (200, 52, 44), PANTS: (214, 214, 200), SHOE: (120, 84, 40), -1: (255, 0, 255)}
    S = 4; n = len(frames); cols = 8; rowsn = (n + cols - 1) // cols
    im = np.zeros((rowsn * 56, cols * 44, 3), np.uint8); im[:] = (28, 92, 20)
    for i, f in enumerate(frames):
        ox, oy = (i % cols) * 44 - 56, (i // cols) * 56 + 2
        for y in range(LINES):
            r = 25 - y // 2; g = y // 4
            def put(x, c):
                if 0 <= ox + x < im.shape[1] and 56 <= x < 100: im[oy + y, ox + x] = c
            for s, G in ((0, f['G0']), (1, f['G1'])):
                for b in range(8):
                    if G[y] >> (7 - b) & 1: put(X0 + s * 8 + b, C[f['half'][g, s]])
            # club: row r covers its B line and the following A line
            rr = r if y & 1 else r + 1
            if rr in f['rows']:
                x = f['X'][rr] if y & 1 else (f['X'][rr] + f['X'].get(rr - 1, f['X'][rr])) // 2
                for b in range(1 << f['w']): put(x + b, C[f['half'][g, 0]] if f['half'][g, 0] >= 0 else (200, 200, 200))
            if 44 <= y < 48: put(91, (255, 255, 255)); put(92, (255, 255, 255))
    Image.fromarray(im).resize((im.shape[1] * S * 7 // 4, im.shape[0] * S), 0).save(path)

UPL = 24                                # lines in the upper part
def pack(F):
    """upper: 4 x 12 graphics, 6 colours, club (init|width, first, last, 13 nibble pairs); lower: 4 x 14 + 7"""
    def rows(G, lo, hi):                 # G line L goes to slot L-1: slot 2k = line A of row 25-k
        g = lambda s: G[s + 1] if s + 1 < LINES else 0
        return [g(2 * (25 - r)) for r in range(lo, hi)], [g(2 * (25 - r) + 1) for r in range(lo, hi)]
    col = lambda f, g: ((f['half'][g, 0] % 6) << 4) | (f['half'][g, 1] % 6)
    up = []
    for f in F:
        a, b = rows(f['G0'], 14, 26); c, d = rows(f['G1'], 14, 26)
        H = f['HMC']; R = sorted(f['rows'])
        up.append(a + b + c + d + [col(f, g) for g in range(5, -1, -1)] + [f['init'] | f['w'], R[0], R[-1] + 1] +
                  [(H[2 * i + 1] & 0xF0) | (H[2 * i] >> 4) for i in range(13)])
    lo = []
    for i in LEGREF:
        f = frame(i, True); a, b = rows(f['G0'], 0, 14); c, d = rows(f['G1'], 0, 14)
        lo.append(a + b + c + d + [col(f, g) for g in range(12, 5, -1)])
    return up, lo
def emit(F, out):
    up, lo = pack(F); by = lambda v: '        .byte ' + ','.join(f'${x:02x}' for x in v)
    L = ['PoseLo  .byte ' + ','.join(f'<Up{i}' for i in range(len(up))), 'PoseHi  .byte ' + ','.join(f'>Up{i}' for i in range(len(up))),
         'LegsLo  .byte ' + ','.join(f'<Lo{i}' for i in range(len(lo))), 'LegsHi  .byte ' + ','.join(f'>Lo{i}' for i in range(len(lo))),
         'LegsOf  .byte ' + ','.join(map(str, LOWER))]
    for i, u in enumerate(up): L += [f'Up{i}', by(u[:48]), by(u[48:])]
    for i, u in enumerate(lo): L += [f'Lo{i}', by(u)]
    open(os.path.join(out, 'golfer.inc'), 'w').write('\n'.join(L) + '\n')
    return sum(map(len, up)) + sum(map(len, lo))

if __name__ == '__main__':
    F = [frame(i) for i in range(len(POSES))]
    print('golfer data:', emit(F, sys.argv[1]), 'bytes')
    if len(sys.argv) > 2: preview(F, sys.argv[2])
