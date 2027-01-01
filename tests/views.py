"""Contact sheet of any spots on the course, seen through the real game.
   tests/views.py OUT.png COLS hole[:x:z[:lie]] ...   hole 1-18, yards, lie 1 green 2 fairway 3 sand 0 rough"""
import sys,os,collections; sys.path[:0]=['tests','tools/emu','course','tools']
from multiprocessing import get_context
ROM=os.environ.get('ROM','dist/Backswing_NTSC.bin')
def place(b,hole,x=None,z=None,lie=None):
    """start a round and move the first shot to another place before the view is drawn"""
    if not getattr(b,'booted',0): b.busy_done(); b.run(30)
    b.hold('FIRE')
    for k in range(40):                         # keep poking until the renderer starts
        b.run(1)
        if k==2: b.hold()
        if b.z('zBusy'): break
        b.setz('zHole',hole-1)
        if x is not None:
            for i,v in enumerate((int(x*16)&0xffff,int(z*16))): b.setp1('gBall',v&255,i*2); b.setp1('gBall',v>>8,i*2+1)
            b.setp1('gStrk',1)
        if lie is not None: b.setp1('gLieP',int(lie))
    b.hold()
def one(a):
    from bot import Bot
    i,spec,tmp=a; q=spec.split(':'); b=Bot(ROM,console='pal60' if 'PAL60' in ROM else 'ntsc'); place(b,int(q[0]),*map(float,q[1:])); n=len(b.lines); b.until(lambda:b.z('zBusy')==0,500); t=len(b.lines)-n; b.run(20); b.tap('FIRE',2); b.run(40)
    f=f'{tmp}/v{i}.png'; b.a.png(f,4,2); return f,spec,b.text(),t,b.z('zNC')+1,dict(collections.Counter(b.lines[n:]))
if __name__=='__main__':
    from PIL import Image,ImageDraw
    import tempfile
    out,c=sys.argv[1],int(sys.argv[2]); tmp=tempfile.mkdtemp()
    with get_context('spawn').Pool(8,maxtasksperchild=1) as p: R=p.map(one,[(i,s,tmp) for i,s in enumerate(sys.argv[3:])],chunksize=1)
    I=[Image.open(r[0]).convert('RGB') for r in R]; w,h=I[0].size; w//=int(os.environ.get('DIV','1')); h//=int(os.environ.get('DIV','1'))
    o=Image.new('RGB',(c*(w+8),((len(I)+c-1)//c)*(h+8)),(90,0,90)); d=ImageDraw.Draw(o)
    for i,m in enumerate(I): o.paste(m.resize((w,h),Image.LANCZOS) if m.size!=(w,h) else m,((i%c)*(w+8),(i//c)*(h+8))); d.text(((i%c)*(w+8)+4,(i//c)*(h+8)+h-14),R[i][1],fill=(255,255,255))
    o.save(out)
    for r in R: print(r[1],r[2],'frames',r[3],'circles',r[4],r[5])
