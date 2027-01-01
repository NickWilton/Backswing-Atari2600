"""Measured effect of timing, power, wind and lie on a shot (numbers used in the manual)."""
import sys; sys.path[:0]=['tests','tools/emu']
from multiprocessing import get_context
def one(a):
    label,club,power,err,wind,lie=a; from bot import Bot; from views import place
    b=Bot(ROM); b.busy_done(); b.booted=1; b.run(30); place(b,1,0.0,20.0,lie)
    # flat, known conditions: the wind is set before the view is computed
    b.setp1('gWind',wind[0]); b.setp1('gWind',wind[1],1); b.until(lambda:b.z('zBusy')==0,500); b.run(25); b.tap('FIRE',2); b.run(45)
    for _ in range(30):
        c=b.z('zClub')
        if c==club: break
        b.tap('UP' if c>club else 'DOWN'); b.run(14)
    p0=b.ball(); b.swing(power,err); e=(b.p1('gErr')^128)-128
    b.until(lambda:b.z('zBusy')==1,1500); b.until(lambda:b.z('zBusy')==0,500); p=b.ball(); import math
    import math; pin=(14,384); h=math.atan2(pin[0]-p0[0],pin[1]-p0[1]); dx,dz=p[0]-p0[0],p[1]-p0[1]
    return label,'err',e,'pow',b.p1('gPow'),'forward',round(dx*math.sin(h)+dz*math.cos(h)),'right',round(dx*math.cos(h)-dz*math.sin(h)),'lie',b.p1('gLieP')
ROM=sys.argv[1] if len(sys.argv)>1 else 'dist/Backswing_NTSC.bin'
if __name__=='__main__':
    J=[(f'driver timing {e}',0,64,e,(0,0),1) for e in (10,6,4,2,0,-2,-4,-6,-10)]
    J+=[(f'driver power {p}',0,p,0,(0,0),1) for p in (32,48,64,68,72)]+[(f'overswing mistimed {p}',0,p,-5,(0,0),1) for p in (64,71)]
    J+=[(f'driver wind {d} {s}',0,64,0,(d,s),1) for d in (0,64,128,192) for s in (8,15)]+[(f'wedge wind {d} 15',12,64,0,(d,15),1) for d in (0,64,128)]+[(f'7 iron wind {d} 15',7,64,0,(d,15),1) for d in (0,64,128)]+[('7 iron calm',7,64,0,(0,0),1)]
    J+=[(f'{n} lie {l}',c,64,0,(0,0),l) for c,n in ((0,'driver'),(5,'5 iron'),(9,'9 iron'),(12,'sand wedge')) for l in (1,0,4)]
    with get_context('spawn').Pool(8,maxtasksperchild=1) as p:
        for r in p.imap(one,J,chunksize=1): print(*r)
