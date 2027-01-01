"""Decode the compiled kernel rows from cartridge RAM (debug aid)."""
def decode(e7):
    F=27; n=37; R=[]
    bits=lambda b,rev:[(b>>(i if rev else 7-i))&1 for i in range(8)]
    hm=lambda v:-(((v>>4)^8)-8)
    for y in range(64):
        g=lambda o:int(e7[o+y])
        A=bits(g(0),0)+bits(g(0x40),1)+bits(g(0x80),0)+bits(g(0xC0),1)
        B=bits(g(0x100),0)+bits(g(0x140),1)+bits(g(0x180),0)+bits(g(0x1C0),1)
        r=dict(A=''.join('.#'[b] for b in A),B=''.join('.#'[b] for b in B),L=g(0x200),R=g(0x240),P=g(0x280),m0=hm(g(0x2C0)),mb=hm(g(0x300)))
        if y>=F:
            b=0x340-F; r.update(nus=g(b),gr=g(b+n),hp=hm(g(b+2*n)),cp=g(b+3*n))
        R.append(r)
    return R
def dump(e7,lo=0,hi=63):
    for y in range(hi,lo-1,-1):
        r=decode(e7)[y]; s=f"{y:2d} {r['A']} {r['L']:02x}|{r['P']:02x}|{r['R']:02x} m0{r['m0']:+d} bl{r['mb']:+d}"
        if 'gr' in r: s+=f"  p1 {r['gr']:08b} sz{r['nus']} {r['hp']:+d} c{r['cp']:02x}"
        print(s); print('  ',r['B'])
