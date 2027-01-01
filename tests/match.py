"""Play whole rounds through the real title screen and check the rules from outside:
   turn order, honour, stroke counts, running totals, score card, final result, return to the title.
   tests/match.py ROM players(1|2) round(0 all 18, 1 front, 2 back) seed [SHOTPREFIX or -] [holes]"""
import sys,os,math,random,collections; sys.path[:0]=['tests','tools/emu','course','tools']
from bot import *; from round import target,rel,CLUB,PUTT; from holes import HOLES
def i8(v): return v-256 if v>127 else v
def main(rom,np,rnd,seed,pre=None,nh=18):
    b=Bot(rom,players=np,console='pal60' if 'PAL60' in rom else 'ntsc'); R=random.Random(seed); bad=[]; said=collections.Counter(); last=['']
    def shot(n):
        if pre: b.a.png(f'{pre}_{n}.png',4,2)
    def see(b):
        raw=bytes(b.a.e7[0x700+204:0x700+216])
        if raw==b.raw: return
        b.raw=raw; t=b.text()[1].strip()
        if t!=last[0]: last[0]=t; said[t]+=1
        for w in ('OUT OF','WATER','PENALTY','BOGEY','BIRDIE','EAGLE'):
            if w in t and said['!'+w]==0: said['!'+w]=b.a.frames if hasattr(b.a,'frames') else 1; b.want=w
    b.raw=b''; b.want=None; b.onframe=see
    b.busy_done(); b.run(30)
    for _ in range(np-1): b.tap('RIGHT'); b.run(20)
    for _ in range(rnd): b.tap('UP'); b.run(20)
    b.run(20); shot('title'); b.run(20); b.hold('FIRE'); b.until(lambda:b.p1('sMus')==0,60); b.hold(); first,last_h=[(0,17),(0,8),(9,17)][rnd]
    if nh<18: b.run(4); last_h=first+nh-1; b.setp1('gLast',last_h)        # a short round
    honor=0; tot=[0,0]; card=[[],[]]; shots=0; typed=0
    for hn in range(first,last_h+1):
        h=HOLES[hn]; done=[False,np==1]; order=[]; strk=[0,0]; pos=[(0,0),(0,0)]
        while not all(done):
            b.busy_done(); b.run(25); p=b.z('zPlr')
            if b.z('zHole')!=hn: bad.append(f'hole {b.z("zHole")} expected {hn}')
            live=[i for i in (0,1) if not done[i]]
            if len(live)==1: e=live[0]
            elif strk[honor]==0: e=honor
            elif strk[1-honor]==0: e=1-honor
            else:
                d=[math.dist(pos[i],h['pin']) for i in (0,1)]; e=0 if d[0]>=d[1] else 1
                if abs(d[0]-d[1])<.5: e=p               # (a tie, as precisely as the game measures)
            if p!=e: bad.append(f'hole {hn+1}: player {p+1} plays, expected {e+1} {strk} {pos}')
            if shots in (0,1): shot(f'card{shots}')
            # the other stick must do nothing
            if np==2: b.tap('FIRE',2,port=1-p); b.run(2)
            b.tap('FIRE',2,port=p); b.run(40)
            ball=b.ball(p); pin=h['pin']; lie=b.p1('gLieP',p)
            if b.z('zClub')==13:
                d=math.dist(ball,pin); want=d*1.06+.3; c=next((i for i,x in enumerate(PUTT) if x>=want),4)
                for _ in range(8):
                    g=b.p1('gPutt')
                    if g==c: break
                    b.tap('UP' if g<c else 'DOWN',port=p); b.run(8)
                pw=64*want/PUTT[c]+R.gauss(0,1.5)
            else:
                t,go=target(h,ball); dd,aim=rel(ball,pin,t); want=dd*{0:1.22,4:1.15}.get(lie,1)*(.96 if go else 1); cl=max([i for i,x in enumerate(CLUB) if x>=want] or [0])
                for _ in range(30):
                    c=b.z('zClub')
                    if c==cl: break
                    b.tap('UP' if c>cl else 'DOWN',port=p); b.run(8)
                pw=min(66,64*want/CLUB[cl]+R.gauss(0,1.5)); aim=max(-32,min(32,round(aim)))
                for _ in range(90):
                    c=i8(b.z('zAim'))
                    if c==aim: break
                    b.tap('LEFT' if c>aim else 'RIGHT',2,port=p)
            b.want=None; s0=b.p1('gStrk',p); b.swing(max(5,int(pw+.5)),int(round(R.gauss(0,3))),port=p); shots+=1
            for _ in range(2500):
                b.run()
                if b.want: b.run(3); shot('say_'+b.want.replace(' ','_')); b.want=None
                if b.z('zBusy') or b.p1('gDone',p): break
            else: raise TimeoutError('shot never ended')
            b.run(2); strk[p]=b.p1('gStrk',p); pos[p]=tuple(b.ball(p)); done[p]=bool(b.p1('gDone',p))
            if not 1<=strk[p]-s0<=3: bad.append(f'hole {hn+1}: strokes {s0} -> {strk[p]}')
        for i in range(np): card[i].append(strk[i]); tot[i]+=strk[i]-h['par']
        if np==2 and strk[0]!=strk[1]: honor=int(strk[1]<strk[0])
        b.run(20); t=b.text(); same=n=0                     # the card is typed out over a few frames: read it when it stands still
        while same<12: b.run(1); n+=1; u=b.text(); same=same+1 if u==t else 0; t=u
        typed=max(typed,20+n-12); shot(f'score{hn+1}')
        got=[i8(b.p1('gTotal',i)) for i in range(np)]
        if got!=tot[:np]: bad.append(f'hole {hn+1}: totals {got} expected {tot}')
        nine=hn//9*9; rows=[[HOLES[k]['par'] for k in range(nine,nine+9)]]+[([0]*9+c if first==9 else c)[nine:nine+9] for c in card[:np]]
        for r,line in zip(rows,t):
            r=(r+[0]*9)[:9]; w=''.join(' ' if x==0 else str(x) if x<10 else chr(55+x) for x in r)+' '+f'{sum(r):2d}'
            if line!=w: bad.append(f'hole {hn+1}: card {line!r} expected {w!r}')
        b.tap('FIRE',port=hn%2 if np==2 else 0); b.run(4)
    for n in (('front','back','result') if rnd==0 else ('result',)): b.run(20); print(n,b.text()); shot(n); b.tap('FIRE',port=hn%2 if np==2 else 0); b.run(4)
    b.busy_done(); b.run(40); shot('title2')
    print('players',np,'round',rnd,'seed',seed,'cards',card[:np],'totals',tot[:np],'shots',shots,'title again',any('COPYRIGHT' in x or 'MIT' in x or 'DIRECTED' in x for x in b.text()),'mismatches',len(bad),'card complete after',typed,'frames'); [print('  BAD',x) for x in bad[:12]]
    print('  said',{k:v for k,v in said.items() if k and k[0]!='!' and v<30 and any(c.isalpha() for c in k)})
if __name__=='__main__': main(sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),(sys.argv[5] if len(sys.argv)>5 and sys.argv[5]!='-' else None),int(sys.argv[6]) if len(sys.argv)>6 else 18)
