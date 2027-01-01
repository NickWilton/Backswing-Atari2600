"""Original vector artwork (ReportLab): cover scene, pixel lettering in the game's own font, hole maps."""
import math, os, sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), d) for d in ('.', '../course')]
from text import G, LET
INK = '#0b1b33'; CREAM = '#f6efdc'; GOLD = '#f2c230'; RED = '#c8372d'
SKY = ['#14275e', '#1b3b86', '#2350a8', '#2e6ac4', '#4488d8', '#62a8e8', '#86c6f2', '#b0e0f6', '#d9f1f4']
HILL = ['#0f4a3a', '#14603f', '#1b7544']
ROUGH = ['#2f9148', '#29853f', '#237938', '#1d6c31']; FAIR = ['#74c95c', '#62bb50']; GREEN = ['#a5e37a', '#93d76d']
WATER = ['#2a63c0', '#3f7dd6']; SAND = '#e9cf8b'

def fill(c, col): c.setFillColor(col)
def poly(c, pts, col):
    from reportlab.lib.colors import HexColor
    c.setFillColor(HexColor(col)); p = c.beginPath(); p.moveTo(*pts[0])
    for q in pts[1:]: p.lineTo(*q)
    p.close(); c.drawPath(p, stroke=0, fill=1)
def rect(c, x, y, w, h, col): poly(c, [(x, y), (x + w, y), (x + w, y + h), (x, y + h)], col)
def smooth(pts, n=10, closed=True):
    """Catmull-Rom curve through the points"""
    o = []; N = len(pts)
    for i in range(N if closed else N - 1):
        p = [pts[(i + k) % N] if closed else pts[min(max(i + k, 0), N - 1)] for k in (-1, 0, 1, 2)]
        for s in range(n):
            t = s / n; o.append(tuple(.5 * (2 * p[1][d] + (p[2][d] - p[0][d]) * t + (2 * p[0][d] - 5 * p[1][d] + 4 * p[2][d] - p[3][d]) * t * t + (3 * p[1][d] - p[0][d] - 3 * p[2][d] + p[3][d]) * t ** 3) for d in (0, 1)))
    return o if closed else o + [pts[-1]]
def capsule(a, b, ra, rb, n=14):
    """tapered limb from a to b"""
    w = math.atan2(b[1] - a[1], b[0] - a[0]); d = math.dist(a, b); k = math.asin(max(-1, min(1, (ra - rb) / max(d, 1e-6)))); o = []
    for i in range(n + 1): t = w + math.pi / 2 - k + (math.pi + 2 * k) * i / n; o.append((a[0] + ra * math.cos(t), a[1] + ra * math.sin(t)))
    for i in range(n + 1): t = w - math.pi / 2 + k + (math.pi - 2 * k) * i / n; o.append((b[0] + rb * math.cos(t), b[1] + rb * math.sin(t)))
    return o
def circle(x, y, rx, ry=None, n=48): ry = rx if ry is None else ry; return [(x + rx * math.cos(2 * math.pi * i / n), y + ry * math.sin(2 * math.pi * i / n)) for i in range(n)]

def pixels(c, text, x, y, px, col, shadow=None, py=None, gap=1):
    """text in the game's 3 x 5 font; returns the width"""
    py = py or px; cx = x
    for ch in text.upper():
        g = G.get(ch, G[' ']).split()
        for r, row in enumerate(g):
            k = 0
            while k < 3:
                if row[k] == '#':
                    e = k
                    while e < 3 and row[e] == '#': e += 1
                    if shadow: rect(c, cx + k * px + px * .35, y + (4 - r) * py - py * .35, (e - k) * px, py * 1.02, shadow)
                    k = e
                else: k += 1
        for r, row in enumerate(g):
            k = 0
            while k < 3:
                if row[k] == '#':
                    e = k
                    while e < 3 and row[e] == '#': e += 1
                    rect(c, cx + k * px, y + (4 - r) * py, (e - k) * px, py * 1.02, col); k = e
                else: k += 1
        cx += (3 + gap) * px
    return cx - x - gap * px
def textw(text, px, gap=1): return (len(text) * (3 + gap) - gap) * px
def logo(c, x, y, w, cols=('#fff6c8', '#ffe45c', '#f8cf2c', '#eeb616', '#d99a0a'), shadow=INK, aspect=1.25):
    """the title exactly as the game draws it, row by row"""
    rows = ['.'.join(LET[ch].split()[r] for ch in 'BACKSWING') for r in range(5)]; n = len(rows[0]); px = w / n; py = px * aspect
    for dx, dy, use in ((.45, -.45, 1), (0, 0, 0)):
        for r, row in enumerate(rows):
            k = 0
            while k < n:
                if row[k] == '#':
                    e = k
                    while e < n and row[e] == '#': e += 1
                    rect(c, x + (k + dx) * px, y + (4 - r + dy) * py, (e - k) * px, py * 1.02, shadow if use else cols[r]); k = e
                else: k += 1
    return py * 5

def golfer(c, X, Y, H):
    """top of the backswing, seen from the front; feet at X, Y, height H"""
    P = lambda *q: [(X + a * H, Y + b * H) for a, b in q]; T = lambda pts: [(X + a * H, Y + b * H) for a, b in pts]
    limb = lambda a, b, ra, rb, col: poly(c, T(capsule(a, b, ra, rb)), col)
    poly(c, T(circle(.02, -.005, .34, .022)), '#175c2a')                                                    # shadow
    # club: from the hands over the head and down behind
    hands = (-.215, .905); tip = (.33, .985)
    limb(hands, tip, .0055, .0045, '#dfe6ea'); poly(c, T(smooth([(.315, .975), (.36, .972), (.385, .945), (.37, .922), (.335, .93), (.318, .955)], 6)), INK)
    poly(c, T(smooth([(.33, .965), (.358, .962), (.372, .945), (.345, .94)], 6)), '#41546e')
    # right leg (viewer's left) and left leg
    limb((-.065, .455), (-.115, .25), .072, .052, '#d9d3c3'); limb((-.115, .25), (-.135, .045), .052, .033, '#d9d3c3')
    limb((.055, .455), (.078, .25), .072, .054, CREAM); limb((.078, .25), (.135, .045), .052, .033, CREAM)
    poly(c, T(smooth([(-.17, .012), (-.18, .038), (-.145, .06), (-.105, .045), (-.1, .012)], 6)), INK); poly(c, T(smooth([(.098, .012), (.105, .05), (.145, .06), (.2, .035), (.205, .012)], 6)), INK)
    rect(c, X - .18 * H, Y + .003 * H, .083 * H, .013 * H, '#ffffff'); rect(c, X + .097 * H, Y + .003 * H, .109 * H, .013 * H, '#ffffff')
    # far arm folds behind the shirt
    limb((-.1, .745), (-.235, .735), .042, .034, '#9c2822'); limb((-.235, .735), (-.222, .88), .03, .022, '#c98d62')
    # body: hips to shoulders, turned away from the target
    poly(c, T(smooth([(-.118, .43), (-.135, .55), (-.155, .68), (-.13, .775), (-.045, .812), (.055, .79), (.1, .735), (.098, .62), (.112, .5), (.118, .43), (0, .405)], 8)), RED)
    poly(c, T(smooth([(-.118, .43), (-.135, .55), (-.155, .68), (-.13, .775), (-.085, .795), (-.075, .68), (-.06, .55), (-.05, .415)], 8)), '#9c2822')
    poly(c, T([(-.123, .452), (.12, .452), (.12, .425), (-.122, .425)]), INK); rect(c, X + .012 * H, Y + .424 * H, .03 * H, .029 * H, GOLD)
    # head: looking down at the ball
    limb((-.018, .8), (-.012, .85), .034, .032, '#c98d62')
    poly(c, T(smooth([(-.062, .895), (-.055, .945), (-.01, .965), (.04, .948), (.05, .905), (.042, .865), (.01, .842), (-.035, .85)], 8)), '#e0a878')
    poly(c, T(smooth([(-.07, .905), (-.066, .955), (-.015, .985), (.042, .962), (.056, .918), (.01, .925)], 8)), '#ffffff')
    poly(c, T(smooth([(-.005, .922), (.056, .925), (.102, .893), (.095, .884), (.04, .9)], 6)), '#dfe6ea')
    # near arm: straight across the chest up to the hands
    limb((.07, .738), (-.065, .825), .047, .038, '#dc5146'); limb((-.065, .825), (-.2, .9), .03, .021, '#e0a878')
    poly(c, T(circle(-.213, .907, .03)), '#ffffff'); poly(c, T(circle(-.226, .893, .02)), '#e0a878')

def scene(c, x, y, w, h, man=True, mx=.27, mh=.66, horizon=.52, my=.055, clouds=((.74, .86, 1), (.12, .78, .8), (.5, .72, .6))):
    """a striped fairway bending past water and sand to the flag"""
    c.saveState(); p = c.beginPath(); p.rect(x, y, w, h); c.clipPath(p, stroke=0)
    hz = y + h * horizon; n = len(SKY)
    for i, col in enumerate(SKY): rect(c, x, hz + (h - h * horizon) * (1 - (i + 1) / n) ** 1.25, w, h, col) if i == 0 else rect(c, x, hz - 1, w, (h - h * horizon) * (1 - i / n) ** 1.25 + 1, col)
    u = h
    for cx, cy, s in clouds:                                        # clouds of stacked bars, as in the game
        for dx, dy, l in ((-.02, 0, .2), (.02, .016, .13), (.045, .032, .06)): rect(c, x + w * cx + (dx - .05) * s * u, y + h * cy + dy * s * u, l * s * u, .0165 * s * u, '#ffffff')
    for k, col in enumerate(HILL):
        pts = [(x + w * i / 40, hz + h * (.058 - .018 * k) + h * .018 * (math.sin(i * .33 + k * 2.1) + .5 * math.sin(i * .9 + k))) for i in range(41)]
        poly(c, [(x, hz - 2)] + pts + [(x + w, hz - 2)], col)
    # ground in perspective: d = 0 at the feet, 1 at the horizon
    gy = lambda d: y + (hz - y) * (1 - (1 - d) ** 2.0)
    ds = [0, .1, .19, .27, .345, .415, .48, .545, .61, .68, .76, 1]
    for i in range(len(ds) - 1): rect(c, x, gy(ds[i]) - .5, w, gy(ds[i + 1]) - gy(ds[i]) + 1, ROUGH[3 - min(3, i // 3)] if i % 2 else ROUGH[max(0, 3 - min(3, i // 3) - 0)])
    su = min(h, w * 1.18); X = lambda u_: x + w / 2 + u_ * su          # narrow pictures pull everything in
    cen = lambda d: .1 + .2 * math.sin(2.6 * d + .2) - .22 * d * d; wid = lambda d: .30 * (1 - d) ** 1.35 + .012
    st = 26
    for i in range(st):
        a, b = .0 + .74 * i / st, .74 * (i + 1) / st; m = [a + (b - a) * k / 6 for k in range(7)]
        poly(c, [(X(cen(d) - wid(d)), gy(d)) for d in m] + [(X(cen(d) + wid(d)), gy(d) + .3) for d in reversed(m)], FAIR[i % 2])
    def blob(px, d, rx, ry, cols, edge=None):
        cy = gy(d); pts = smooth([(X(px) + rx * su * math.cos(t) * (1 + .12 * math.sin(3 * t + px * 9)), cy + ry * h * math.sin(t)) for t in [2 * math.pi * k / 10 for k in range(10)]], 8)
        if edge: poly(c, [(a, b - .006 * h) for a, b in pts], edge)
        poly(c, pts, cols[0])
        return cy
    cy = blob(-.36, .56, .3, .05, WATER, '#1a4a2a')
    for k in range(5): rect(c, X(-.58 + .05 * (k % 3)), cy - .03 * h + .0135 * h * k, (.26 - .03 * (k % 2)) * h, .0042 * h, WATER[1])
    blob(.43, .42, .1, .024, [SAND], '#a98a48'); blob(.03, .745, .055, .009, [SAND], '#a98a48')
    gd = .79; gx = cen(.74) + .01; blob(gx, gd, .16, .022, GREEN, '#1b6b33')
    for k in range(3): rect(c, X(gx - .11 + .01 * k), gy(gd) - .012 * h + .009 * h * k, .2 * h, .0042 * h, GREEN[1])
    fx, fy = X(gx + .03), gy(gd) + .002 * h
    poly(c, circle(fx, fy, .012 * h, .0035 * h), INK); rect(c, fx - .002 * h, fy, .004 * h, .15 * h, '#ffffff')
    poly(c, [(fx + .002 * h, fy + .15 * h), (fx + .085 * h, fy + .125 * h), (fx + .002 * h, fy + .098 * h)], RED)
    if man:
        golfer(c, x + w * mx, y + h * my, h * mh); bx, by = x + w * mx + .045 * h * mh, y + h * my - .05 * h * mh
        poly(c, circle(bx, by - .004 * h, .016 * h, .005 * h), '#175c2a'); poly(c, circle(bx, by + .008 * h, .0105 * h), '#ffffff')
    c.restoreState()

def holemap(c, h, x, y, w, ht, scale=None, frame=True, track=None):
    """plan of a hole, tee at the bottom"""
    ext = [(a[0] - a[2], a[0] + a[2]) for a in h['fairway'] + h['green'] + h.get('sand', [])]
    lo = min([e[0] for e in ext] + [-14]) - 8; hi = max([e[1] for e in ext] + [14]) + 8; top = max(a[1] + a[2] for a in h['green']) + 14; bot = -12
    s = scale or min(w / (hi - lo), ht / (top - bot)); ox = x + w / 2 - s * (lo + hi) / 2; oy = y + (ht - s * (top - bot)) / 2 - s * bot
    M = lambda a, b: (ox + a * s, oy + b * s)
    c.saveState(); p = c.beginPath(); p.roundRect(x, y, w, ht, 4); c.clipPath(p, stroke=0); rect(c, x, y, w, ht, ROUGH[1])
    for k in range(-2, 40): rect(c, x, y + k * s * 30, w, s * 15, ROUGH[0]) if k >= 0 else None
    def union(cs, col, grow=0):
        for a in cs: poly(c, circle(*M(a[0], a[1]), (a[2] + grow) * s), col)
    def chain(cs, col, grow=0):
        for i, a in enumerate(cs):
            poly(c, circle(*M(a[0], a[1]), (a[2] + grow) * s), col)
            if i + 1 < len(cs) and len(a) < 4: b = cs[i + 1]; poly(c, capsule(M(a[0], a[1]), M(b[0], b[1]), (a[2] + grow) * s, (b[2] + grow) * s), col)
    chain(h['fairway'], '#1d6c31', 1.6); chain(h['fairway'], FAIR[0]); union(h.get('water', []), '#1a4a8a', 1.4); union(h.get('water', []), WATER[0])
    chain(h['fairway'], FAIR[0]) if h['name'] in ('The Elbow',) else None
    union(h['green'], '#1d6c31', 1.8); union(h['green'], GREEN[0]); union(h.get('sand', []), '#a98a48', 1); union(h.get('sand', []), SAND)
    tx, ty = M(0, 0); rect(c, tx - 5 * s, ty - 5 * s, 10 * s, 10 * s, FAIR[1]); 
    if track:
        from reportlab.lib.colors import HexColor
        c.setStrokeColor(HexColor('#ffffff')); c.setLineWidth(1); c.setDash(2, 2); q = c.beginPath(); q.moveTo(*M(*track[0])); [q.lineTo(*M(*t)) for t in track[1:]]; c.drawPath(q); c.setDash()
    fx, fy = M(*h['pin']); k = max(1, ht / 150); rect(c, fx - .35 * k, fy, .7 * k, 8 * k, '#ffffff'); poly(c, [(fx, fy + 8 * k), (fx + 5.5 * k, fy + 6 * k), (fx, fy + 4 * k)], RED); poly(c, circle(fx, fy, .9 * k), INK)
    c.restoreState()

if __name__ == '__main__':                                      # preview: art.py OUT.png
    from reportlab.pdfgen import canvas
    import fitz
    o = sys.argv[1]; c = canvas.Canvas(o + '.pdf', (900, 620)); scene(c, 10, 10, 400, 600); scene(c, 430, 250, 460, 360, mx=.2, mh=.72); logo(c, 460, 130, 400)
    from holes import HOLES
    for i, k in enumerate((1, 6, 12, 15)): holemap(c, HOLES[k], 430 + i * 115, 10, 108, 110)
    c.save(); fitz.open(o + '.pdf')[0].get_pixmap(dpi=120).save(o)
