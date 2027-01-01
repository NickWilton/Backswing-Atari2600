"""Insert dasm SUBROUTINE directives so '.local' labels are scoped per routine.
A boundary is only placed at a global code label that no local reference crosses."""
import re,sys
SKIP=re.compile(r'\s*(=|ds\b|\.byte|\.word|incbin|mac\b|set\b|equ\b)',re.I)
for p in sys.argv[1:]:
    L=[l for l in open(p).read().split('\n') if l.strip().lower()!='subroutine']
    refs=[set(re.findall(r'(?<![\w$#)])(\.[a-z]\w*)\b',l.split(';')[0])) - {'.byte','.word','.w'} for l in L]
    cand=[i for i,l in enumerate(L) if re.match(r'[A-Za-z]\w*(\s|$)',l) and not SKIP.match(re.sub(r'^\w+','',l)) and not re.match(r'\w+\s+(seg|org)',l)]
    # greedy: a definition must share a scope with all its uses; names may repeat
    cuts=[]; start=0
    for n,i in enumerate(cand):
        ok=True
        for name in set().union(*refs[start:i]) if i>start else ():
            uses=[j for j in range(start,i) if name in refs[j]]
            defs=[j for j in uses if L[j].startswith(name)]
            if not defs: ok=False;break      # defined later: keep the scope open
        if ok:
            # anything after i using a name that is defined before i but not after?
            nxt=next((c for c in cand[n+1:]),len(L))
            for name in set().union(*refs[i:nxt]) if nxt>i else ():
                if not any(L[j].startswith(name) and re.match(re.escape(name)+r'(\s|$)',L[j]) for j in range(i,len(L))): ok=False
        if ok and i!=0: cuts.append(i); start=i
    out=[]
    for i,l in enumerate(L):
        if i in cuts: out.append('        subroutine')
        out.append(l)
    open(p,'w').write('\n'.join(out)); print(p,len(cuts),'scopes')
