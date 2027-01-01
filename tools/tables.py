"""Lookup tables for the log/exp renderer -> build/*.bin"""
import math, sys, os
def build(out):
    w = lambda n, b: open(os.path.join(out, n), "wb").write(bytes(b))
    r = lambda v: max(0, min(255, int(round(v))))
    w("log.bin", [r(256 * math.log2(1 + i / 256)) for i in range(256)])
    w("exp.bin", [r(256 * (2 ** (i / 256) - 1)) for i in range(256)])
    chord = lambda q: r(-128 * math.log2(math.sqrt(1 - 4 ** -q)))
    w("chord.bin", [255] + [chord((i + .5) / 64) for i in range(1, 64)] + [chord(1 + (i + .5) / 16) for i in range(48)])
    w("sin.bin", [r(255 * math.sin(i * math.pi / 128)) for i in range(65)])
if __name__ == "__main__": build(sys.argv[1])
