"""Routine sizes: tools/sizes.py build/ntsc.sym src/render.asm"""
import sys,re
sym={}
for l in open(sys.argv[1],errors='ignore'):
    m=re.match(r'(\S+)\s+([0-9a-f]{4})\b',l)
    if m: sym[m.group(1)]=int(m.group(2),16)
labs=[]
for l in open(sys.argv[2]):
    m=re.match(r'([A-Za-z]\w+)\b(?!\s*(=|ds\b))',l)
    if m and m.group(1) in sym and sym[m.group(1)]>=0xf000: labs.append((sym[m.group(1)],m.group(1)))
labs=sorted(set(labs))
for (a,n),(b,_) in zip(labs,labs[1:]): print(f'{a:04x} {b-a:5d} {n}')
print(f'{labs[-1][0]:04x}       {labs[-1][1]}')
