"""Stills for the manual, taken from the real ROM -> build/shots/*.png (160 x 216 pixels, one per console pixel)"""
import sys, os; sys.path[:0] = ['tests', 'tools/emu', 'course', 'tools']
from multiprocessing import get_context
OUT = 'build/shots'
def save(b, name):
    from PIL import Image
    r = b.a.rgb; r = r[:, ::r.shape[1] // 160]; t = (r.shape[0] - 216) // 2; Image.fromarray(r[t:t + 216]).save(f'{OUT}/{name}.png')
def go(b, hole, *pos):
    from views import place
    place(b, hole, *pos); b.until(lambda: b.z('zBusy') == 0, 500); b.run(25); b.tap('FIRE', 2); b.run(50)
def shot(job):
    from bot import Bot
    rom, name, kind, arg = job; b = Bot(rom, players=2 if kind == 'card2' else 1)
    if kind == 'title': b.busy_done(); b.run(40); [b.run(1) for _ in range(1300) if b.p1('gPage') != arg or b.z('zFrame') != 60]; save(b, name); return name
    if kind == 'options': b.busy_done(); b.run(40); b.tap('RIGHT'); b.run(70); save(b, name); return name
    if kind == 'card2':
        b.busy_done(); b.run(30); b.tap('RIGHT'); b.run(40); b.hold('FIRE'); b.until(lambda: b.p1('sMus') == 0, 60); b.hold(); b.ready(); b.swing(60); b.busy_done(); b.run(25); save(b, name); return name
    if kind == 'score':
        import match; from PIL import Image
        match.main(rom, 2, 1, 1, OUT + '/m', 5); i = Image.open(OUT + '/m_score5.png'); i = i.resize((160, i.size[1] // 2), 0); t = (i.size[1] - 216) // 2; i.crop((0, t, 160, t + 216)).save(f'{OUT}/{name}.png')
        import glob; [os.remove(f) for f in glob.glob(OUT + '/m_*.png')]; return name
    go(b, *arg)
    if kind == 'view': b.until(lambda: b.z('zFrame') % 64 == 10, 100); save(b, name)
    if kind == 'swing':
        b.setp1('gPow', 0); b.hold('FIRE'); last = -1
        for i in range(70):
            b.run(1)
            if b.z('zPose') != last: last = b.z('zPose'); save(b, f'{name}_{last:02d}')
            if b.p1('gPow') >= 64: break
        save(b, name + '_top'); b.hold(); b.until(lambda: b.p1('gErr') == 128, 20); hit = 0
        for i in range(70):
            b.run(1)
            r = (b.z('zRep') ^ 128) - 128
            if r <= 2 and not hit: hit = 1; b.hold('FIRE')
            elif hit == 1 and r < 0: hit = 2; b.hold()
            if b.z('zPose') != last: last = b.z('zPose'); save(b, f'{name}_{last:02d}')
            if i == 14: save(b, name + '_down')
        save(b, name + '_flight'); b.run(40); save(b, name + '_flight2'); b.run(50); save(b, name + '_flight3')
    return name
JOBS = [('title', 'title', 0), ('credits2', 'title', 1), ('credits3', 'title', 2), ('options', 'options', 0), ('card2', 'card2', 0), ('tee1', 'view', (1,)), ('tee4', 'view', (4,)), ('tee9', 'view', (9,)), ('tee3', 'view', (3,)),
        ('tee11', 'view', (11,)), ('tee13', 'view', (13,)), ('tee18', 'view', (18,)), ('appr16', 'view', (16, -20, 280, 1)), ('appr4', 'view', (4, -10, 370, 1)), ('appr14', 'view', (14, 30, 340, 0)), ('bunker', 'view', (6, 16, 169, 4)), ('bunker10', 'view', (10, 34, 396, 4)),
        ('putt', 'view', (2, 96, 380, 2)), ('swing', 'swing', (1,)), ('swing9', 'swing', (9, -6, 385, 1)), ('score', 'score', 0)]
if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True); rom = sys.argv[1] if len(sys.argv) > 1 else 'dist/Backswing_NTSC.bin'
    with get_context('spawn').Pool(8, maxtasksperchild=1) as p:
        for r in p.imap_unordered(shot, [(rom,) + j for j in JOBS]): print(r, end=' ', flush=True)
    print()
