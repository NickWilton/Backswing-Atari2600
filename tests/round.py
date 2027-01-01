"""Play holes the way a person would: aim, pick a club, swing with small errors.
   tests/round.py ROM holes(1-18, comma or a-b) [seeds] [skill]   skill = swing noise, 0 perfect, 1 good, 2 average"""
import sys,os,math,random,collections; sys.path[:0]=['tests','tools/emu','course','tools']
from multiprocessing import get_context
CLUB=[235,215,200,185,175,165,154,142,130,118,104,85,65]; PUTT=[2,4,8,16,32]
NAME='DR 3W 5W 3I 4I 5I 6I 7I 8I 9I PW GW SW PT'.split()
def rel(ball,pin,t):
    """target seen from the ball: distance and aim units (pin = 0)"""
    a=math.atan2(pin[0]-ball[0],pin[1]-ball[1]); d=math.dist(ball,t); b=math.atan2(t[0]-ball[0],t[1]-ball[1])
    return d,64*math.tan(b-a)
def target(h,ball):
    """where a sensible player aims: the pin when in range, else a point on the line of play"""
    pin=h['pin']; d=math.dist(ball,pin)
    if d<=238: return pin,True
    L=h.get('line',[(0,0),pin]); best=None
    pts=[(f[0],f[1]) for f in h['fairway']]; pts=[((a[0]*(4-k)+b[0]*k)/4,(a[1]*(4-k)+b[1]*k)/4) for a,b in zip(pts,pts[1:]) for k in range(4)]+[pts[-1]]
    for p in pts:
        q=math.dist(ball,p)
        if 60<q<=238 and p[1]>ball[1]:
            s=-q-.15*(d-math.dist(p,pin))*2
            if best is None or s<best[0]: best=(s,p)
    return (best[1] if best else pin),False
def hole(a):
    rom,hn,seed,skill,shots=a; from bot import Bot; from views import place; from holes import HOLES
    h=HOLES[hn-1]; R=random.Random(seed*100+hn); b=Bot(rom,console='pal60' if 'PAL60' in rom else 'ntsc'); log=[]; stack=255
    def watch(b):
        nonlocal stack
    try:
        b.busy_done(); b.booted=1; b.run(30); b.setz('zSeed',(seed*29+hn*7+1)&255); b.setz('zSeed',(seed*53+hn*3)&255,1); place(b,hn); b.until(lambda:b.z('zBusy')==0,500)
        for n in range(16):
            b.run(20); b.tap('FIRE',2); b.run(40); ball=b.ball(); lie=b.p1('gLieP'); pin=h['pin']; putt=b.z('zClub')==13
            d=math.dist(ball,pin); s0=b.p1('gStrk')
            if shots: b.a.png(f'{shots}_{hn}_{n}.png',4,2)
            if putt:
                want=d*1.06+.3; c=next((i for i,x in enumerate(PUTT) if x>=want),4)
                for _ in range(8):
                    g=b.p1('gPutt')
                    if g==c: break
                    b.tap('UP' if g<c else 'DOWN'); b.run(8)
                aim=0; pw=64*want/PUTT[c]+R.gauss(0,1.5*skill); cl=13
            else:
                t,go=target(h,ball); dd,aim=rel(ball,pin,t)
                dd*=.96 if go else 1
                loss={0:1.22,4:1.15}.get(lie,1); want=dd*loss
                cl=max([i for i,x in enumerate(CLUB) if x>=want] or [0]) 
                if lie==4 and dd<60: cl=12
                for _ in range(30):
                    c=b.z('zClub')
                    if c==cl: break
                    b.tap('UP' if c>cl else 'DOWN'); b.run(8)
                pw=min(66,64*want/CLUB[cl]+R.gauss(0,1.5*skill)); aim=max(-32,min(32,round(aim)))
                for _ in range(90):
                    c=(b.z('zAim')^128)-128
                    if c==aim: break
                    b.tap('LEFT' if c>aim else 'RIGHT',2)
            b.swing(max(5,int(pw+.5)),0 if putt else int(round(R.gauss(0,3*skill))))
            b.run(5); err=(b.p1('gErr')^128)-128; pow_=b.p1('gPow')
            b.until(lambda:b.z('zBusy')==1 or b.p1('gDone')==1,1500); b.run(3)
            log.append((NAME[cl],round(d,1),'lie',lie,'pw',pow_,'aim',(b.z('zAim')^128)-128,'err',err,'->',[round(v,1) for v in b.ball()],'strk',b.p1('gStrk'),'lie',b.p1('gLieP')))
            if b.p1('gDone')==1: break
            b.until(lambda:b.z('zBusy')==0,500)
        sc=b.p1('gStrk'); b.run(200); 
        if shots: b.a.png(f'{shots}_{hn}_card.png',4,2)
        b.tap('FIRE'); b.run(30)
        return hn,seed,sc,h['par'],len(b.lines),log,dict(collections.Counter(b.lines)),b.text()
    except Exception as e: return hn,seed,-1,h['par'],len(b.lines),log,repr(e)[:200],b.text()
if __name__=='__main__':
    rom=sys.argv[1]; H=[]
    for p in sys.argv[2].split(','): q=p.split('-'); H+=range(int(q[0]),int(q[-1])+1)
    S3=sys.argv[3] if len(sys.argv)>3 else '1'; seeds=[int(x[1:]) for x in S3.split(',')] if S3[0]=='s' else range(int(S3)); skill=float(sys.argv[4]) if len(sys.argv)>4 else 1
    with get_context('spawn').Pool(8,maxtasksperchild=1) as p: R=p.map(hole,[(rom,h,s,skill,os.environ.get('SHOTS')) for h in H for s in seeds],chunksize=1)
    tot=collections.defaultdict(list); L=collections.Counter()
    for hn,s,sc,par,fr,log,ln,tx in R:
        tot[hn].append(sc-par if sc>0 else None)
        if isinstance(ln,dict): L.update(ln)
        if os.environ.get('V') or sc<0:
            print(f'hole {hn} seed {s} par {par} score {sc} frames {fr}',tx if sc>0 else (ln,tx)); [print('   ',*l) for l in log]
    for h in tot: print(h,tot[h])
    v=[x for t in tot.values() for x in t if x is not None]; print('mean vs par per hole',round(sum(v)/max(1,len(v)),2),'failed',sum(x is None for t in tot.values() for x in t)); print('lines',sorted(L.items()))
