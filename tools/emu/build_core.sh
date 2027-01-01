#!/bin/sh
# Builds a native Stella 7.0 libretro core with a few read-only debug exports.
# Used only for headless testing / capture. Stella is GPLv2 and is NOT part of
# this repository: it is cloned into $1 (default: .emu) and built there.
set -e
DEST="${1:-.emu}"
HERE="$(cd "$(dirname "$0")" && pwd)"
mkdir -p "$DEST"
[ -d "$DEST/stella" ] || git clone --depth 1 -b 7.0 https://github.com/stella-emu/stella "$DEST/stella"
cd "$DEST/stella/src"
if ! grep -q a26_exports os/libretro/libretro.cxx; then
  cp "$HERE/a26_exports.inc" os/libretro/a26_exports.inc
  printf '\n#include "a26_exports.inc"\n' >> os/libretro/libretro.cxx
  perl -0pi -e 's/(class CartridgeE7 : public Cartridge\n\{)/$1\n  public: uInt8* a26ram() { return myRAM.data(); }\n/' emucore/CartE7.hxx
  perl -pi -e 's#^    // (uInt16 getPC\(\) const \{ return PC; \})#    $1#' emucore/M6502.hxx
  if [ "$(uname -m)" = arm64 ]; then
    perl -pi -e 's/-target x86_64-apple-macos10.13/-target arm64-apple-macos12/' os/libretro/Makefile
  fi
fi
cp "$HERE/a26_exports.inc" os/libretro/a26_exports.inc; touch os/libretro/libretro.cxx
cd os/libretro
case "$(uname -s)" in Darwin) P=osx;; *) P=unix;; esac
make platform=$P -j"${JOBS:-8}" >/dev/null 2>"$OLDPWD/../build.log" || { tail -20 "$OLDPWD/../build.log"; exit 1; }
ls -la stella_libretro.*
