"""Symbols of a build: sym('build/ntsc.sym') -> {name: address}"""
def sym(path='build/ntsc.sym'):
    S={}
    for l in open(path):
        p=l.split()
        if len(p)>=2:
            try: S[p[0]]=int(p[1],16)
            except ValueError: pass
    return S
