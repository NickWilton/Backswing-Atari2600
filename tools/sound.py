"""Effects and the (original) title tune -> build/sound.inc"""
import sys, os
# step = frames, distortion, volume, pitch
SFX = dict(
 HIT=[(1,8,15,2),(1,8,11,5),(1,3,9,3),(1,8,6,9),(2,8,3,12)],
 LAND=[(1,8,7,16),(1,15,5,20),(2,8,2,24)],
 SPLASH=[(2,8,9,4),(2,8,13,8),(3,8,14,12),(3,8,11,16),(3,8,9,20),(4,8,7,24),(4,8,5,27),(5,8,3,29),(6,8,2,31)],
 CUP=[(2,4,10,14),(2,4,0,0),(2,4,8,12),(3,4,0,0),(1,4,6,13),(4,4,0,0),(5,12,8,9),(5,12,8,7),(5,4,8,19),(12,12,8,4),(8,12,4,4)],
 PUTT=[(1,4,8,20),(1,4,5,22),(1,4,2,22)],
 SWISH=[(2,8,1,6),(2,8,3,3),(2,8,5,1),(2,8,2,0)],
 CLICK=[(1,12,4,11),(1,12,2,11)],
 CHEER=[(4,12,8,9),(4,12,8,7),(4,4,8,19),(8,12,8,4),(3,8,3,9),(2,8,5,7),(2,8,3,10),(3,8,6,8),(2,8,4,6),(3,8,6,9),(2,8,4,7),(3,8,6,10),(2,8,4,8),
        (3,8,5,7),(2,8,3,9),(4,8,4,8),(4,8,3,9),(5,8,2,8),(6,8,1,9)],
 GROAN=[(8,12,6,15),(8,12,6,17),(16,12,5,19),(8,12,2,19)],
 BIRD=[(1,4,3,4),(1,4,3,3),(1,4,2,5),(5,4,0,0),(1,4,3,4),(1,4,3,3),(1,4,2,5),(9,4,0,0),(1,4,2,3),(1,4,2,2),(1,4,1,3)])
# notes that the TIA plays in tune: (distortion, divider)
N = {'-': (0, 0), 'E4': (12, 15), 'A4': (12, 11), 'C5': (12, 9), 'D5': (12, 8), 'E5': (12, 7), 'G5': (4, 19), 'A5': (12, 5), 'C6': (12, 4), 'D6': (4, 12), 'E6': (4, 11)}
NI = list(N); L = {1: 0, 2: 1, 3: 2, 4: 3, 6: 4, 8: 5}
TUNE = """E5 1 G5 1 A5 1 G5 1 E5 2 D5 1 C5 1 | A4 1 C5 1 E5 2 D5 2 C5 2 | A5 2 G5 1 A5 1 C6 2 A5 2 | G5 2 E5 2 D5 4 |
E5 1 G5 1 A5 1 G5 1 C6 2 A5 1 G5 1 | E5 2 G5 1 E5 1 D5 2 C5 2 | A4 1 C5 1 D5 1 E5 1 D5 2 C5 1 A4 1 | C5 6 - 2"""
BASS = [31, 15, 18, 18, 23, 11, 20, 20, 31, 15, 18, 18, 23, 11, 31, 31]        # C Am F G C Am F C
def main(out):
    by = lambda v: '        .byte ' + ','.join(f'${x:02x}' for x in v) + '\n'
    data = [0]; at = []
    for k, s in SFX.items():
        at.append(len(data))
        for d, c, v, f in s: data += [d, c << 4 | v, f]
        data.append(0)
    assert len(data) < 256, len(data)
    t = TUNE.replace('|', ' ').split(); tune = [NI.index(n) << 3 | L[int(d)] for n, d in zip(t[::2], t[1::2])]
    assert all(tune) and sum(int(d) for d in t[1::2]) == 64, sum(int(d) for d in t[1::2])
    with open(os.path.join(out, 'sound.inc'), 'w') as f:
        for i, k in enumerate(SFX): f.write(f'SFX_{k} = {i + 1}\n')
        f.write('SfxAt\n' + by(at) + 'SfxD\n' + by(data) + 'Tune\n' + by(tune + [0]) + 'Bass\n' + by(BASS) + 'NoteC\n' + by([N[n][0] for n in NI]) + 'NoteF\n' + by([N[n][1] for n in NI]))
    print('sound', len(data) + len(at) + len(tune) + 1 + 16 + 2 * len(NI))
if __name__ == '__main__': main(sys.argv[1])
