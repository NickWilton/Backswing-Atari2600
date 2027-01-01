"""B: a swing without the second press flies straight.  A: it is a full slice.  Each player has an own switch."""
import sys; sys.path[:0]=['tests','tools/emu']
from multiprocessing import get_context
KEY={'LA':10,'RA':11,'LB':12,'RB':13}
def one(a):
    rom,l,r=a; import bot; from bot import Bot
    bot.SWL=KEY['L'+l]; bot.SWR=KEY['R'+r]
    b=Bot(rom,players=2); b.busy_done(); b.run(30); b.hold('SWL','SWR'); b.run(4); b.hold(); b.tap('RIGHT'); b.run(40); b.hold('FIRE'); b.until(lambda:b.p1('sMus')==0,60); b.hold(); out=[]
    for k in range(2):
        b.ready(); p=b.z('zPlr'); b.setp1('gPow',0); b.hold('FIRE',port=p); b.until(lambda:b.p1('gPow')>=50,120); b.hold(port=p); b.until(lambda:b.p1('gErr')==128,20); b.until(lambda:b.p1('gErr')!=128,120); e=b.p1('gErr'); out.append((p+1,e-256 if e>127 else e)); 
    return l,r,out
if __name__=='__main__':
    with get_context('spawn').Pool(4,maxtasksperchild=1) as p:
        for r in p.imap(one,[(sys.argv[1],l,r) for l in 'AB' for r in 'AB']): print('left',r[0],'right',r[1],'timing error',r[2])
