"""The trailer: real frames and real sound from the ROM -> dist/Backswing_Trailer.mp4 (1920 x 1080, 60 fps)
   tools/trailer.py            record, then edit        tools/trailer.py edit [STILL_SECONDS ...]   edit only / stills only"""
import os, sys, subprocess; sys.path[:0] = ['tests', 'tools/emu', 'course', 'tools']
from multiprocessing import get_context
import numpy as np
T = 'build/trailer'; ROM = 'dist/Backswing_NTSC.bin'; SPF = 524                                     # sound samples per frame
# --- recording ---------------------------------------------------------------
class Tape:
    def __init__(s, b): s.b = b; s.F = []; s.A = []; s.E = []; s.lut = np.zeros((256, 3), np.uint8); s.on = False; s.busy = 1; b.onframe = s.frame
    def frame(s, b):
        au = np.concatenate(b.a.audio)[::2] if b.a.audio else np.zeros(SPF, np.int16); b.a.audio.clear()
        if not s.on: return
        f = b.a.fb(); r = b.a.rgb; r = r[:, ::r.shape[1] // 160]; t = (f.shape[0] - 216) // 2; f = f[t:t + 216]; r = r[t:t + 216]
        if len(s.F) % 16 == 0 or not s.lut[f].any(): s.lut[f.ravel()] = r.reshape(-1, 3)
        new = [c for c in np.unique(f) if not s.lut[c].any() and c]
        for c in new: y, x = np.argwhere(f == c)[0]; s.lut[c] = r[y, x]
        s.F.append(f.copy()); a = np.zeros(SPF, np.float32); a[:min(SPF, len(au))] = au[:SPF]; s.A.append(a)
        z = b.z('zBusy'); s.E.append((len(s.F) - 1, z, b.z('zPose'), b.p1('gPow'), b.p1('gErr'), b.p1('gStrk', b.z('zPlr')), b.p1('gDone')))
    def save(s, n): np.savez(f'{T}/{n}.npz', F=np.array(s.F), A=np.array(s.A), E=np.array(s.E), lut=s.lut); return n, len(s.F)
def record(job):
    import bot; from views import place
    kind, arg = job; P = 2 if kind == 'two' else 1
    if kind == 'hole':                                              # the test golfer plays a whole hole
        import round as R; hn, seed = arg; tape = []; ini = bot.Bot.__init__
        def init(s, *a, **k): ini(s, *a, **{**k, 'audio': True}); tape.append(Tape(s))
        bot.Bot.__init__ = init; tap = bot.Bot.tap
        def slow(s, key, n=3, port=0): tap(s, key, n, port); s.run(5 if key != 'FIRE' else 0); tape[0].on = True
        bot.Bot.tap = slow; r = R.hole((ROM, hn, seed, 0, None)); assert r[2] > 0, r; return tape[0].save(f'hole{hn}')
    b = bot.Bot(ROM, players=P, audio=True); t = Tape(b)
    def view(*pos, s=5): b.busy_done(); b.booted = 1; b.run(30); b.setz('zSeed', s); b.setz('zSeed', s * 7 & 255, 1); place(b, *pos); b.until(lambda: b.z('zBusy') == 0, 500)
    if kind == 'title': b.busy_done(); b.run(12); t.on = True; b.run(1640)
    elif kind == 'tee': view(arg); t.on = True; b.run(30); b.tap('FIRE', 2); b.run(130)
    elif kind == 'splash': view(3); b.run(20); b.tap('FIRE', 2); b.run(50); t.on = True; b.run(30); b.swing(44); b.run(470)
    elif kind == 'bunker': view(10, 34, 396, 4, s=2); b.run(20); b.tap('FIRE', 2); b.run(50); t.on = True; b.run(40); b.swing(27); b.until(lambda: b.z('zBusy') == 1 or b.p1('gDone') == 1, 900); b.run(170)
    elif kind == 'two':
        b.busy_done(); b.run(30); b.setz('zSeed', 9); b.setz('zSeed', 63, 1); b.tap('RIGHT'); b.run(40); b.hold('FIRE'); b.until(lambda: b.p1('sMus') == 0, 60); b.hold(); b.ready(); b.swing(60); b.busy_done(); t.on = True; b.run(70); b.tap('FIRE', 2, port=1); b.run(50); b.swing(62); b.until(lambda: b.z('zBusy') == 1, 900); b.run(5)
    return t.save(kind + (str(arg) if kind == 'tee' else ''))
JOBS = [('title', 0), ('hole', (14, 0)), ('hole', (4, 0)), ('splash', 0), ('bunker', 0), ('two', 0)] + [('tee', k) for k in (1, 3, 5, 7, 9, 11, 13, 18)]
# --- pictures ------------------------------------------------------------------
def art_png(draw, w, h, name):
    from reportlab.pdfgen import canvas; import fitz; from PIL import Image
    c = canvas.Canvas(f'{T}/{name}.pdf', (w / 2, h / 2)); draw(c, w / 2, h / 2); c.save(); p = fitz.open(f'{T}/{name}.pdf')[0].get_pixmap(dpi=144); return np.array(Image.frombytes('RGB', (p.width, p.height), p.samples))[:h, :w]
def panel(hole, lines, cache={}):
    from art import INK, GOLD, logo, holemap, pixels, rect, textw, SKY, ROUGH, FAIR; from course import length; from holes import HOLES
    k = (hole, tuple(lines))
    if k in cache: return cache[k]
    def draw(c, w, h):
        rect(c, 0, 0, w, h, INK)
        for i, col in enumerate(SKY[:7]): rect(c, 0, h - 70 + 70 * (1 - (i + 1) / 7), w, 70 / 7 + .4, col)
        rect(c, 0, h - 74, w, 4, FAIR[0]); rect(c, 0, 0, 3, h, '#05101f'); logo(c, 20, h - 52, w - 44)
        y = h - 110
        if hole:
            H_ = HOLES[hole - 1]; n = str(hole); pixels(c, n, 20, y - 14, 8, GOLD); x = 20 + textw(n, 8) + 14; pixels(c, H_['name'].replace("'", ''), x, y + 10, min(3, (w - x - 14) / textw(H_['name'], 1)), '#ffffff'); pixels(c, f"PAR {H_['par']}  {length(H_)}Y", x, y - 11, 3, '#9fc3ea'); holemap(c, H_, 20, y - 240, w - 40, 212); y -= 262
        for s in lines:
            s, col = (s[1:], GOLD) if s[:1] == '*' else (s, '#ffffff'); pixels(c, s, 20, y - 20, min(4, (w - 36) / max(1, textw(s, 1))), col); y -= 30
    cache[k] = art_png(draw, 480, 1080, 'p'); return cache[k]
def card(kind, n=99):
    from art import INK, GOLD, scene, logo, pixels, textw, rect, SKY, ROUGH, FAIR
    def draw(c, w, h):
        if kind == 'title':                                         # the very first frame: also the thumbnail
            scene(c, 0, 0, w, h, mx=.17, mh=.8, horizon=.32, my=.07, clouds=((.9, .44, .6), (.44, .95, .5))); logo(c, 352, 382, 580); q = 352 + 290
            for i, (s, px, col) in enumerate((('18 HOLES OF GOLF', 7, '#ffffff'), ('FOR THE ATARI 2600', 5, GOLD))): pixels(c, s, q - textw(s, px) / 2, 320 - i * 48, px, col, INK)
        elif kind == 'intro':
            rect(c, 0, 0, w, h, INK); L = ['A CONSOLE FROM 1977.', 'A 16K CARTRIDGE.', 'EIGHTEEN HOLES OF GOLF.']
            for i, s in enumerate(L[:n]): pixels(c, s, (w - textw(s, 7)) / 2, h - 190 - i * 80, 7, GOLD if i == 2 else '#ffffff')
        else:
            scene(c, 0, 0, w, h, mx=.17, mh=.76, horizon=.45, my=.1, clouds=((.9, .93, .6), (.44, .95, .5))); logo(c, 372, 388, 540); q = 372 + 270
            for i, (s, px, col) in enumerate((('18 HOLES. 1 OR 2 PLAYERS.', 4.2, '#ffffff'), ('NTSC AND PAL60. 16K E7 ROM.', 4.2, '#ffffff'))[:n]): pixels(c, s, q - textw(s, px) / 2, 346 - i * 32, px, col, INK)
            rect(c, 0, 0, w, 66, INK); rect(c, 0, 66, w, 3, GOLD); s = 'COPYRIGHT 2027 NICK WILTON.  MIT LICENSE.'; pixels(c, s, (w - textw(s, 3)) / 2, 40, 3, GOLD); s = 'DIRECTED AND PROGRAMMED BY CLAUDE.'; pixels(c, s, (w - textw(s, 3)) / 2, 14, 3, '#ffffff')
    return art_png(draw, 1920, 1080, 'c')
# --- the cut ---------------------------------------------------------------------
def edit(stills=None):
    D = {}
    def clip(n):
        if n not in D: z = np.load(f'{T}/{n}.npz'); D[n] = (z['F'], z['A'], z['E'], z['lut'])
        return D[n]
    S = []                                                          # (kind, data, frames, hole, lines, music level)
    def play(n, a, b, hole, lines, mus): S.append(('clip', (n, a), b - a, hole, lines, mus))
    S += [('card', ('title', 0), 150, 0, [], 1)]
    S += [('card', ('intro', 1), 75, 0, [], 1), ('card', ('intro', 2), 75, 0, [], 1), ('card', ('intro', 3), 110, 0, [], 1)]
    play('title', 260, 510, 0, ['*GOLF,', '*THE LONG WAY', '', 'TITLE TUNE', 'PLAYED BY', 'THE CONSOLE'], 1)
    for k, L in zip((1, 3, 5, 7, 9, 11, 13, 18), (['*18 HOLES', 'IN 765 BYTES'],) * 2 + (['*TRUE', '*PERSPECTIVE', 'IN FULL WIDTH'],) * 3 + (['*NO FLICKER', 'RECORDED', 'FROM THE ROM'],) * 3): play(f'tee{k}', 32, 32 + 72, k, L, 1)
    def ev(n, k=0):                                                 # shot k of a tape: club starts back, strike, next view begins, hole finished
        E = clip(n)[2]; N = len(E); hit = [i for i in range(1, N) if E[i][2] == 10 and E[i - 1][2] != 10][k]; back = max(i for i in range(hit) if E[i][2] == 0); nxt = next((i for i in range(hit, N) if E[i][1]), N); done = next((i for i in range(hit, N) if E[i][6]), N)
        return back, hit, nxt, done
    low = .2
    # one hole from tee to cup
    a, h, n, d = ev('hole14'); play('hole14', a - 50, a, 14, ['*PICK A CLUB', 'READ THE WIND'], low); play('hole14', a, h - 42, 14, ['*HOLD FIRE', 'TO DRAW BACK'], low); play('hole14', h - 42, h + 22, 14, ['*LET GO', 'FIRE AGAIN', 'AT IMPACT'], low); play('hole14', h + 22, h + 290, 14, ['*WATCH', '*THE SHADOW'], low)
    play('hole14', n, n + 156, 14, ['THE CONSOLE', 'DRAWS THE', 'NEXT VIEW', 'FROM WHERE', 'THE BALL LIES'], low)
    a, h, n, d = ev('hole14', 1); play('hole14', a - 30, h + 345, 14, ['*148 YARDS', 'OVER THE RIVER'], low)
    a, h, n, d = ev('hole14', 2); play('hole14', a - 40, d + 150, 14, ['*35 FEET', '*FOR BIRDIE'], low)
    a, h, n, d = ev('splash'); play('splash', h - 70, h + 340, 3, ['*WATER', 'COSTS', 'A STROKE'], low)
    a, h, n, d = ev('bunker'); play('bunker', a - 20, h + 230, 10, ['*UP AND DOWN', 'FROM THE SAND'], low); play('bunker', d - 30, d + 120, 10, ['*UP AND DOWN', 'FROM THE SAND'], low)
    a, h, n, d = ev('two'); play('two', a - 30, h + 180, 1, ['*2 PLAYERS', 'LEFT AND', 'RIGHT PORT'], low)
    a, h, n, d = ev('hole4', 2); play('hole4', a - 30, d + 130, 4, ['*17 YARDS', 'FOR EAGLE'], low)
    S += [('card', ('end', 0), 60, 0, [], .9), ('card', ('end', 1), 60, 0, [], .9), ('card', ('end', 2), 330, 0, [], .9)]
    total = sum(s[2] for s in S); print('length', round(total / 60, 1), 's'); start = np.cumsum([0] + [s[2] for s in S])
    if stills is not None:
        from PIL import Image
        for t in stills: k = int(t * 60); i = int(np.searchsorted(start, k, 'right') - 1); Image.fromarray(frame(S[i], k - start[i], clip, {})).save(f'{T}/still_{t:05.1f}.png')
        return
    # sound: effects from the clips, the title tune underneath
    mus = clip('title')[1].reshape(-1); sfx = np.zeros(total * SPF, np.float32); bed = np.zeros(total * SPF, np.float32); lev = np.zeros(total * SPF, np.float32)
    L = len(mus); base = np.resize(mus[6 * SPF:6 * SPF + LOOP * SPF], total * SPF); m0 = 0
    for s, a in zip(S, start):
        i, j = a * SPF, (a + s[2]) * SPF; lev[i:j] = s[5]
        if s[0] == 'clip' and s[1][0] != 'title': x = clip(s[1][0])[1][s[1][1]:s[1][1] + s[2]].reshape(-1).copy(); r = np.linspace(0, 1, 260); x[:260] *= r; x[-260:] *= r[::-1]; sfx[i:j] = x
    k = SPF * 24; c = np.cumsum(np.insert(lev, 0, 0)); n = len(lev); ix = np.arange(n); lo = np.maximum(ix - k // 2, 0); hi = np.minimum(ix + k // 2, n); lev = (c[hi] - c[lo]) / (hi - lo)      # smooth level changes
    fade = np.ones(n); fade[-SPF * 120:] = np.linspace(1, 0, SPF * 120)
    from scipy.signal import butter, sosfiltfilt
    hp = butter(2, 35, 'hp', fs=SPF * 60, output='sos'); mix = sosfiltfilt(hp, sfx) * 1.0 + sosfiltfilt(hp, base) * lev * fade * .8; mix *= .89 * 32767 / max(1, abs(mix).max())
    import wave
    with wave.open(f'{T}/mix.wav', 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SPF * 60); w.writeframes(mix.astype(np.int16).tobytes())
    ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1920x1080', '-r', '60', '-i', '-', '-i', f'{T}/mix.wav', '-c:v', 'libx264', '-preset', 'medium', '-crf', '16', '-pix_fmt', 'yuv420p', '-tune', 'animation',
        '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-vf', 'scale=out_color_matrix=bt709', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-movflags', '+faststart', '-shortest', 'dist/Backswing_Trailer.mp4'], stdin=subprocess.PIPE)
    memo = {}
    for s in S:
        for k in range(s[2]): ff.stdin.write(frame(s, k, clip, memo).tobytes())
    ff.stdin.close(); assert ff.wait() == 0; print('trailer', os.path.getsize('dist/Backswing_Trailer.mp4') // 1024, 'KB')
LOOP = 1152                                                         # frames in one turn of the tune
def frame(s, k, clip, memo):
    kind, d, n, hole, lines, _ = s
    if kind == 'card':
        if d not in memo: memo[d] = card(*d)
        return memo[d]
    F, A, E, lut = clip(d[0]); o = np.empty((1080, 1920, 3), np.uint8); o[:, :1440] = np.repeat(np.repeat(lut[F[d[1] + k]], 5, 0), 9, 1); o[:, 1440:] = panel(hole, lines); return o
if __name__ == '__main__':
    os.makedirs(T, exist_ok=True)
    if sys.argv[1:2] != ['edit']:
        with get_context('spawn').Pool(8, maxtasksperchild=1) as p:
            for r in p.imap_unordered(record, JOBS): print(*r, end='; ', flush=True)
        print()
    edit([float(x) for x in sys.argv[2:]] if len(sys.argv) > 2 else None)
