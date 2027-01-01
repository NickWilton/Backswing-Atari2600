"""Views from awkward places: is the list of active circles ever too long, and how long does a view take?
   tests/lists.py ROM views [seed]"""
import sys,math,random; sys.path[:0]=['tests','tools/emu','course','tools']
from multiprocessing import get_context
def job(a):
    rom,spot=a; import bot; from views import place
    b=bot.Bot(rom,console='pal60' if 'PAL60' in rom else 'ntsc')
    place(b,*spot); n0=len(b.lines); b.until(lambda:b.z('zBusy')==0,900); n=b.z('zNC')+1; P=b.a.e7[0x600:0x700].astype(int)
    iv=[(P[i],P[48+i]) for i in range(n)]; m=max((sum(l<=t<h for l,h in iv) for t in range(256)),default=0); return spot,n,m,len(b.lines)-n0
if __name__=='__main__':
    from holes import HOLES
    N=int((sys.argv+['150'])[2]) if len(sys.argv)>2 else 150; R=random.Random(int(sys.argv[3]) if len(sys.argv)>3 else 1); J=[]
    while len(J)<N:
        h=R.randint(1,18); H=HOLES[h-1]; px,pz=H['pin']
        if R.random()<.55: d=R.choice((3,5,8,12,18,25,35,50)); a=R.uniform(-3.14,3.14); x,z=px+d*math.sin(a),pz-d*math.cos(a)
        else: f=R.choice(H['fairway']); x,z=f[0]+R.uniform(-45,45),f[1]+R.uniform(-20,20)
        if 0<=z<535 and abs(x)<127: J.append((h,round(x,2),round(z,2),R.choice((0,2))))
    for w in sys.argv[1:2]:
        with get_context('spawn').Pool(8,maxtasksperchild=1) as p: A=p.map(job,[(w,j) for j in J],2)
        m=sorted((a[2] for a in A),reverse=True); f=sorted((a[3] for a in A),reverse=True); print(w,'views',len(A),'longest list',m[:8],'over 20:',sum(x>20 for x in m),'frames median',f[len(f)//2],'max',f[:5]); print('   ',[a for a in A if a[2]>20][:5]); sys.exit(int(m[0]>20))
