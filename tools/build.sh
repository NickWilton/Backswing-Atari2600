#!/bin/sh
# Assemble one ROM: tools/build.sh ntsc|pal60 [extra dasm flags].  Quiet on success.
cd "$(dirname "$0")/.." || exit 1
t=$1; shift
case $t in ntsc) out=dist/Backswing_NTSC.bin; f=;; pal60) out=dist/Backswing_PAL60.bin; f=-DPAL60=1;; *) echo "ntsc or pal60?"; exit 2;; esac
mkdir -p build dist; rm -f "$out"
PY=${PY:-python3}
$PY tools/tables.py build && $PY tools/course.py build --empty && $PY tools/text.py build && $PY tools/sound.py build || exit 1
[ build/golfer.inc -nt tools/golfer.py ] || ${PYNUM:-$PY} tools/golfer.py build || exit 1
# pass 1 without the holes shows how much room each bank has; pass 2 fills it
dasm src/main.asm -f3 -obuild/fit.bin -Isrc -Ibuild $f "$@" >build/fit.log 2>&1
grep "OVERFLOW" build/fit.log | sort -u
$PY tools/course.py build || exit 1
dasm src/main.asm -f3 -o"$out" -Isrc -Ibuild $f "$@" -lbuild/$t.lst -sbuild/$t.sym >build/$t.log 2>&1
if grep -q "error\|OVERFLOW\|overflow\|crossing\|moved" build/$t.log || [ "$(stat -f%z "$out" 2>/dev/null || stat -c%s "$out" 2>/dev/null)" != 16384 ]; then
  grep "OVERFLOW\|overflow\|crossing\|moved" build/$t.log | sort -u | head -5
  grep "error" build/$t.log | grep -v "Unknown Mnemonic '[a-z]* [^']*'\.$" | head -12
  grep -A2 -i "undefined\|unresolved" build/$t.log | head -12
  grep "Unknown Mnemonic" build/$t.log | head -3
  rm -f "$out"; exit 1
fi
grep free build/$t.log | tr -s ' ' | paste -sd';' -
