"""Course compiler: course/holes.py (yards) -> build/holes.inc (packed circles).

Each hole costs 7 bytes of header plus 3 bytes per circle; fairways are chains
of control circles subdivided at run time, so a 400-yard fairway is ~15 bytes."""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "course"))
def sgn(v): v = int(round(v)); assert -128 <= v <= 127, v; return v & 255
def uns(v): v = int(round(v)); assert 0 <= v <= 255, v; return v
def circ(c): x, z, r = c; return [sgn(x / 2), uns(z / 2), uns(r * 2)]
COARSE = .72
def subdiv(a, b):
    if len(a) > 3: return a[3]                  # explicit: 0 leaves a gap in the fairway
    d = math.hypot(b[0] - a[0], b[1] - a[1]); r = min(a[2], b[2])
    for n in range(4):
        if d / (1 << n) <= COARSE * r: return n
    return 3
def pack(h):
    global COARSE
    COARSE = .72                                # finest outline that fits the 47-circle table
    while circles(h) > 47: COARSE += .02
    assert COARSE < 1.1, (h['name'], COARSE)
    F, G, W, S = h["fairway"], h["green"], h.get("water", []), h.get("sand", [])
    t1, t2 = h.get('tilt', (0, 0)); assert all(-8 <= v <= 7 for v in (t1, t2))
    sd, sm = h.get("slope", (0, 0))
    b = [sgn(h["pin"][0]), uns(h["pin"][1] / 2), (h["par"] - 3) | h.get("sky", 0) << 2,
         len(S) << 4 | len(W), len(G) << 4 | len(F), (t1 & 15) << 4 | (t2 & 15), (sd & 15) << 4 | sm]
    for c in S + G + W: b += circ(c)
    for i, c in enumerate(F):
        n = subdiv(c, F[i + 1]) if i + 1 < len(F) else 0
        b += [sgn(c[0] / 2), uns(c[1] / 2), min(63, int(round(c[2] * 2))) << 2 | n]
    return b
def circles(h): 
    n = len(h["green"]) + len(h.get("water", [])) + len(h.get("sand", [])) + 1
    return n + sum(1 << subdiv(a, b) for a, b in zip(h["fairway"], h["fairway"][1:]))
def length(h):
    p = h.get("line", [(0, 0), h["pin"]]); return int(round(sum(math.dist(a, b) for a, b in zip(p, p[1:]))))
BANKS = {}                                      # spare bytes per bank, measured by build.sh
def build(holes, out):
    """Best-fit the records into the banks' spare space."""
    recs = []
    for i, h in enumerate(holes):
        b = pack(h); assert circles(h) <= 47, (i + 1, circles(h)); assert len(b) <= 64, (i + 1, len(b)); recs.append(b)
    import random
    R = random.Random(1); where = None                     # try orders until every record has a home (repeatable)
    for _ in range(20000):
        left = dict(BANKS); w = {}; order = sorted(range(len(recs)), key=lambda i: -len(recs[i]) + R.uniform(0, 12) * (_ > 0))
        for i in order:
            fit = [k for k in left if left[k] >= len(recs[i])]
            if not fit: break
            k = min(fit, key=lambda k: left[k] + R.uniform(0, 60) * (_ > 0)); w[i] = k; left[k] -= len(recs[i])
        else: where = w; break
    assert where, ("no room for the holes", sum(map(len, recs)), BANKS)
    for k in BANKS:
        with open(os.path.join(out, f"holes{k}.inc"), "w") as f:
            for i, b in enumerate(recs):
                if where[i] == k: f.write(f"Hole{i+1} ; {holes[i].get('name','')}\n        .byte " + ",".join(f"${v:02x}" for v in b) + "\n")
    idx = [i % len(holes) for i in range(18)]
    with open(os.path.join(out, "holetab.inc"), "w") as f:
        f.write("HoleLo  .byte " + ",".join(f"<Hole{i+1}" for i in idx) + "\nHoleHi  .byte " + ",".join(f">Hole{i+1}" for i in idx) + "\nHoleBk  .byte " + ",".join(str(where[i]) for i in idx) + "\n")
    with open(os.path.join(out, "pars.inc"), "w") as f:
        f.write("ParT    .byte " + ",".join(str(holes[i]["par"]) for i in idx) + "\n")
    return sum(map(len, recs)), left
if __name__ == "__main__":
    from holes import HOLES
    import re
    out = sys.argv[1]; ALL = (2, 3, 4, 5, 6)
    if sys.argv[2:] == ["--empty"]:             # first pass: no data, to see what is left over
        for k in ALL:
            with open(os.path.join(out, f"holes{k}.inc"), "w") as f:
                if k == 2: f.write("".join(f"Hole{i+1} = $F000\n" for i in range(len(HOLES))))
        idx = range(18)
        with open(os.path.join(out, "holetab.inc"), "w") as f:
            f.write("HoleLo  .byte " + ",".join(f"<Hole{i+1}" for i in idx) + "\nHoleHi  .byte " + ",".join(f">Hole{i+1}" for i in idx) + "\nHoleBk  .byte " + ",".join("2" for i in idx) + "\n")
        with open(os.path.join(out, "pars.inc"), "w") as f: f.write("ParT    .byte " + ",".join(str(HOLES[i]["par"]) for i in idx) + "\n")
    else:
        spare = {int(a): int(b) for a, b in re.findall(r"bank (\d) free (\d+)", open(os.path.join(out, "fit.log")).read())}
        BANKS.update({k: max(0, spare.get(k, 0)) for k in ALL})
        n, left = build(HOLES, out); print("course data:", n, "bytes for", len(HOLES), "holes, left over", left)
