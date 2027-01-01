"""Font, strings, title logo and clouds -> build/font.inc, strings.inc, sky.inc"""
import sys, os
CH = {**{str(i): i for i in range(10)}, ' ': 10, **{chr(65 + i): 11 + i for i in range(26)},
      '-': 37, '+': 38, '/': 39, '.': 40, '!': 41, '>': 42, '^': 42}       # 42-49: arrows, N clockwise
G = {'0': '### #.# #.# #.# ###', '1': '.#. ##. .#. .#. ###', '2': '##. ..# .#. #.. ###', '3': '##. ..# .#. ..# ##.', '4': '#.# #.# ### ..# ..#',
     '5': '### #.. ##. ..# ##.', '6': '.## #.. ### #.# ###', '7': '### ..# ..# .#. .#.', '8': '### #.# ### #.# ###', '9': '### #.# ### ..# ##.',
     ' ': '... ... ... ... ...', 'A': '.#. #.# ### #.# #.#', 'B': '##. #.# ##. #.# ##.', 'C': '.## #.. #.. #.. .##', 'D': '##. #.# #.# #.# ##.',
     'E': '### #.. ##. #.. ###', 'F': '### #.. ##. #.. #..', 'G': '.## #.. #.# #.# .##', 'H': '#.# #.# ### #.# #.#', 'I': '### .#. .#. .#. ###',
     'J': '..# ..# ..# #.# .#.', 'K': '#.# #.# ##. #.# #.#', 'L': '#.. #.. #.. #.. ###', 'M': '#.# ### ### #.# #.#', 'N': '##. #.# #.# #.# #.#',
     'O': '.#. #.# #.# #.# .#.', 'P': '##. #.# ##. #.. #..', 'Q': '.#. #.# #.# .## ..#', 'R': '##. #.# ##. #.# #.#', 'S': '.## #.. .#. ..# ##.',
     'T': '### .#. .#. .#. .#.', 'U': '#.# #.# #.# #.# ###', 'V': '#.# #.# #.# #.# .#.', 'W': '#.# #.# ### ### #.#', 'X': '#.# #.# .#. #.# #.#',
     'Y': '#.# #.# .#. .#. .#.', 'Z': '### ..# .#. #.. ###', '-': '... ... ### ... ...', '+': '... .#. ### .#. ...', '/': '..# ..# .#. #.. #..',
     '.': '... ... ... ... .#.', '!': '.#. .#. .#. ... .#.'}
ARROW = ['.#. ### .#. .#. .#.', '### .## #.# #.. ...', '#.. ##. ### ##. #..', '... #.. #.# .## ###',
         '.#. .#. .#. ### .#.', '... ..# #.# ##. ###', '..# .## ### .## ..#', '### ##. #.# ..# ...']
def font():
    lo, hi = [], []
    for g in [G[c] for c in sorted(G, key=lambda c: CH[c])] + ARROW:
        r = [int(x.replace('#', '1').replace('.', '0'), 2) for x in g.split()]
        v = r[0] << 12 | r[1] << 9 | r[2] << 6 | r[3] << 3 | r[4]; lo.append(v & 255); hi.append(v >> 8)
    return lo, hi
S = dict(DRIVER='DRIVER', WOOD=' WOOD', IRON=' IRON', WEDGE=' WEDGE', PUTT='PUTT', PAR=' PAR ', SH='SHOT', HOLE='HOLE ',
    TEE='TEE', ROUGH='ROUGH', FAIRWAY='FAIRWAY', WATER='WATER', SAND='BUNKER', BRK='SLOPE',
    SPLASH='  SPLASH!   ', OB='OUT OF PLAY ', PEN='PENALTY +1  ', 
    ACE='HOLE IN ONE!', ALBA='ALBATROSS!  ', EAGLE='  EAGLE!    ', BIRDIE='  BIRDIE!   ', PAR2='    PAR     ', BOGEY='   BOGEY    ', DBL='DOUBLE BOGEY',
    PLAYER='PLAYER ', FINAL='FINAL SCORE ', PICK='PICKED UP   ',
    C1=' COPYRIGHT  ', C2='    2027    ', C3='NICK WILTON ', C4='MIT LICENSE ', C5='DIRECTED AND', C6=' PROGRAMMED ', C7=' BY CLAUDE  ',
    ONE='1 PLAYER    ', TWO='2 PLAYERS   ', H18='18 HOLES    ', F9='FRONT NINE  ', B9='BACK NINE   ', START='FIRE TO PLAY', BLANK='            ')
LET = dict(B='### #.# ##. #.# ###', A='.#. #.# ### #.# #.#', C='## #. #. #. ##', K='#.# #.# ##. #.# #.#', S='### #.. ### ..# ###',
           W='#...# #...# #.#.# #.#.# .#.#.', I='# # # # #', N='#..# ##.# #.## #..# #..#', G='### #.. #.# #.# ###')
LOGO = ['.'.join(LET[c].split()[r] for c in 'BACKSWING') for r in range(5)]
CLOUDS = [["......####..............................", "....#########...............###.........", "...##############.........########......",
           "......#########.........#############...", "................#####..................."],
          ["..............................####......", "...........................########.....", "....###...................#############.",
           "..########...................#######....", "....###########........................."],
          ["........#######.........................", "...####################.................", "..........#########............####.....",
           "...........................##########...", "...............................######...."]]
def pf(row):
    row = (row + '.' * 40)[:40]; b = [c == '#' for c in row]
    v = lambda bits: sum(1 << i for i, x in enumerate(bits) if x)       # bit 0 first
    L, R = b[:20], b[20:][::-1]
    enc = lambda h: (v(h[:4]) << 4, v(h[4:12][::-1]), v(h[12:20]))
    return enc(L) + enc(R)                                              # PF0 PF1 PF2 | right PF0 PF1 PF2 (reflected)
def main(out):
    lo, hi = font(); by = lambda v: '        .byte ' + ','.join(f'${x:02x}' for x in v) + '\n'
    open(os.path.join(out, 'font.inc'), 'w').write('FontLo\n' + by(lo) + 'FontHi\n' + by(hi))
    ids = list(S); [S.__setitem__(k, S[k].rstrip() or ' ') for k in ids if k not in ('WOOD', 'IRON', 'WEDGE', 'HOLE', 'PLAYER', 'PAR')]; enc = lambda s: [CH[c] for c in s[:-1]] + [CH[s[-1]] | 128]
    with open(os.path.join(out, 'strings.inc'), 'w') as f:
        for i, k in enumerate(ids): f.write(f's{k} = {i}\n')
        f.write('Strs\n')
        for i, k in enumerate(ids): f.write(f'  ; {S[k]}\n' + by(enc(S[k])))
    w = max(map(len, LOGO)); pats = [['...' + r for r in LOGO]] + CLOUDS + [['']]; T = [[] for _ in range(6)]
    for p in pats:
        for r in p[::-1]:                                               # bottom row first
            for k, b in enumerate(pf(r)): T[k].append(b)
    with open(os.path.join(out, 'sky.inc'), 'w') as f:
        for n, t in zip(('SkL0', 'SkL1', 'SkL2', 'SkR0', 'SkR1', 'SkR2'), T): f.write(n + '\n' + by(t))
    print('font', 2 * len(lo), 'strings', sum(len(s) for s in S.values()) + 2 * len(S), 'sky', 6 * len(T[0]), 'logo width', w)
if __name__ == '__main__': main(sys.argv[1])
