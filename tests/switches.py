"""RESET in every phase of play must lead to a working title; SELECT changes the players."""
import sys; sys.path[:0]=['tests','tools/emu']
from multiprocessing import get_context
def one(a):
    rom,ph=a; from bot import Bot
    b=Bot(rom); b.busy_done(); b.run(30); n0=b.p1('gNPl'); b.tap('SELECT',4); b.run(30); n1=b.p1('gNPl'); b.tap('SELECT',4); b.run(30); n2=b.p1('gNPl')
    b.hold('FIRE'); b.until(lambda:b.p1('sMus')==0,60); b.hold()
    if ph=='compute': b.until(lambda:b.z('zBusy')==1,200); b.run(40)
    elif ph!='start':
        b.ready()
        if ph=='backswing': b.hold('FIRE'); b.run(35)
        if ph=='flight': b.swing(50); b.run(45)
        if ph=='late': b.swing(50); b.run(160)
    b.hold('RESET'); b.run(6); b.hold(); b.run(3)
    b.until(lambda:any(w in ' '.join(b.text()) for w in ('COPYRIGHT','FIRE TO')),900); b.busy_done() if b.z('zBusy') else None; b.until(lambda:b.z('zBusy')==0,600); b.run(60); t=b.text()
    b.hold('FIRE'); b.until(lambda:b.p1('sMus')==0,200); b.hold(); b.busy_done(); b.run(40); b.tap('FIRE',2); b.run(60); return ph,(n0,n1,n2),t,b.text(),b.p1('gStrk'),sorted(set(b.lines[40:]))
if __name__=='__main__':
    with get_context('spawn').Pool(6,maxtasksperchild=1) as p:
        for r in p.imap(one,[(sys.argv[1],x) for x in ('start','compute','aim','backswing','flight','late')]): print(*r)
