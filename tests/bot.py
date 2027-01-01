"""Drive the game like a player.  Class Bot: start a round, take shots, read state."""
import sys,os,math; sys.path[:0]=['tests','tools/emu']
from a26 import *; from view import sym
class Bot:
    def __init__(s,rom='dist/Backswing_NTSC.bin',players=1,console='ntsc',audio=False):
        s.S=sym('build/pal60.sym' if 'PAL' in rom else 'build/ntsc.sym'); s.a=Atari(rom,console=console,audio=audio); s.lines=[]; s.onframe=None; s.players=players; s.sp=255
    def z(s,n,i=0): return int(s.a.zp[s.S[n]-0x80+i])
    def setz(s,n,v,i=0): s.a.zp[s.S[n]-0x80+i]=v
    def p1(s,n,i=0): return int(s.a.e7[0x500+s.S[n]+i])
    def setp1(s,n,v,i=0): s.a.e7[0x500+s.S[n]+i]=v
    def s16(s,lo,hi): v=lo|hi<<8; return v-65536 if v>32767 else v
    def run(s,n=1):
        for _ in range(n):
            s.a.run(1); s.lines.append(s.a.lines)
            if s.onframe: s.onframe(s)
    def text(s):
        t=s.a.e7[0x700+192:0x700+228]; C='0123456789 ABCDEFGHIJKLMNOPQRSTUVWXYZ-+/.!^/>\\v/<\\'
        return [''.join(C[c] if c<len(C) else '?' for c in t[i:i+12]) for i in (0,12,24)]
    def hold(s,*k,port=0): s.a.hold(*[globals()[q] for q in k],port=port)
    def tap(s,key,n=3,port=0): s.hold(key,port=port); s.run(n); s.hold(port=port); s.run(2)
    def until(s,f,limit=900):
        for i in range(limit):
            if f(): return i
            s.run()
        raise TimeoutError('state never reached; text '+repr(s.text()))
    def busy_done(s): s.until(lambda: s.z('zBusy')==1,1500); s.until(lambda: s.z('zBusy')==0,500)
    def start(s):
        s.busy_done(); s.run(30)
        for _ in range(s.players-1): s.tap('RIGHT')
        s.tap('FIRE')
    def ball(s,p=None):
        p=s.z('zPlr') if p is None else p
        return [s.s16(s.p1('gBall',p*4+i),s.p1('gBall',p*4+i+1))/16 for i in (0,2)]
    def dist(s): return (s.p1('gDist')|s.p1('gDist',1)<<8)/16
    def ready(s):
        """wait for a new view and dismiss the card"""
        s.busy_done(); s.run(25); p=s.z('zPlr'); s.tap('FIRE',2,port=p); s.run(45)
    def swing(s,power,err=0,port=None):
        """hold fire to reach `power`, then strike with timing error `err` (+ early)"""
        p=s.z('zPlr') if port is None else port; putt=s.z('zClub')==13
        s.setp1('gPow',0); s.hold('FIRE',port=p); s.until(lambda: s.p1('gPow')>=power or s.p1('gPow')>=72,120); s.hold(port=p)
        if not putt:
            r=lambda: (s.z('zRep')^128)-128
            s.until(lambda: s.p1('gErr')==128,20); s.until(lambda: r()<=max(err+2,-9),90); s.hold('FIRE',port=p); s.run(2); s.hold(port=p)
