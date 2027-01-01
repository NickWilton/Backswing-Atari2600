"""How fast can a club be picked?  Taps at human speed must not get lost; holding must repeat."""
import sys; sys.path[:0]=['tests','tools/emu']
from bot import *; from views import place
rom=sys.argv[1] if len(sys.argv)>1 else 'dist/Backswing_NTSC.bin'
b=Bot(rom); place(b,1); b.until(lambda:b.z('zBusy')==0,500); b.run(40); b.tap('FIRE',2); b.run(60)
b.hold('DOWN'); t=0; c=b.z('zClub'); h0=bytes(b.a.e7[0x500:0x500+144]); ch=[]
for i in range(30):
    b.run(1); h=bytes(b.a.e7[0x500:0x500+144]); 
    if h!=h0: ch.append(i+1); h0=h
    if i==5: b.hold()
print('redraw bitmap changes at frames',ch,'club',c,'->',b.z('zClub'))
for on,off in ((6,6),(5,5),(4,4),(8,8),(6,10)):
    for _ in range(14): b.tap('UP',5); b.run(20)
    c=b.z('zClub')
    for _ in range(8): b.hold('DOWN'); b.run(on); b.hold(); b.run(off)
    b.run(40); print(f'{60/(on+off):.1f} taps/s: 8 taps moved',b.z('zClub')-c)
for _ in range(14): b.tap('UP',5); b.run(20)
b.hold('DOWN'); L=[]; c=b.z('zClub')
for i in range(150):
    b.run(1)
    if b.z('zClub')!=c: c=b.z('zClub'); L.append(i)
b.hold(); print('hold: changes at',L)
