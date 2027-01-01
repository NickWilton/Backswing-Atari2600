"""Headless Atari 2600 harness: drives a real Stella core through libretro.

    from a26 import Atari
    a = Atari("dist/Backswing_NTSC.bin"); a.run(60); a.png("shot.png")
"""
import ctypes as C, os, sys, glob, signal
import numpy as np

UP, DOWN, LEFT, RIGHT, FIRE = 4, 5, 6, 7, 0           # libretro joypad ids
SELECT, RESET = 2, 3
WATCHDOG = 20                                         # seconds per 256 frames
_ENV = C.CFUNCTYPE(C.c_bool, C.c_uint, C.c_void_p)
_VID = C.CFUNCTYPE(None, C.c_void_p, C.c_uint, C.c_uint, C.c_size_t)
_AUD = C.CFUNCTYPE(None, C.c_int16, C.c_int16)
_AUB = C.CFUNCTYPE(C.c_size_t, C.POINTER(C.c_int16), C.c_size_t)
_POL = C.CFUNCTYPE(None)
_INP = C.CFUNCTYPE(C.c_int16, C.c_uint, C.c_uint, C.c_uint, C.c_uint)

class _GameInfo(C.Structure):
    _fields_ = [("path", C.c_char_p), ("data", C.c_void_p), ("size", C.c_size_t), ("meta", C.c_char_p)]
class _Var(C.Structure):
    _fields_ = [("key", C.c_char_p), ("value", C.c_char_p)]

def core_path():
    for p in [os.environ.get("A26_CORE", "")] + glob.glob(os.path.join(os.path.dirname(__file__), "../../.emu/stella/src/os/libretro/stella_libretro.*")):
        if p and os.path.exists(p): return p
    raise SystemExit("No emulator core: run tools/emu/build_core.sh, or set A26_CORE")

class Atari:
    """One machine per process (the core keeps global state)."""
    def __init__(self, rom, console="ntsc", audio=False):
        self.lib = C.CDLL(core_path()); L = self.lib
        self.vars = {b"stella_console": console.encode(), b"stella_palette": b"standard", b"stella_filter": b"disabled",
                     b"stella_phosphor": b"off", b"stella_stereo": b"off", b"stella_crop_hoverscan": b"disabled",
                     b"stella_ntsc_aspect": b"par", b"stella_pal_aspect": b"par"}
        self.pad = [set(), set()]; self._raw = None; self.keep_audio = audio; self.audio = []
        self.frame = 0; self.hooks = []
        self._cb = (_ENV(self._env), _VID(self._vid), _AUD(lambda l, r: None), _AUB(self._aud), _POL(lambda: None), _INP(self._inp))
        L.retro_set_environment(self._cb[0]); L.retro_init()
        L.retro_set_video_refresh(self._cb[1]); L.retro_set_audio_sample(self._cb[2])
        L.retro_set_audio_sample_batch(self._cb[3]); L.retro_set_input_poll(self._cb[4]); L.retro_set_input_state(self._cb[5])
        self.data = open(rom, "rb").read(); self._buf = C.create_string_buffer(self.data, len(self.data))
        gi = _GameInfo(os.path.abspath(rom).encode(), C.cast(self._buf, C.c_void_p), len(self.data), None)
        L.retro_load_game.restype = C.c_bool
        assert L.retro_load_game(C.byref(gi)), "load failed"
        for n in ("a26_fb", "a26_e7ram", "a26_zp"): getattr(L, n).restype = C.POINTER(C.c_ubyte)
        L.a26_cycles.restype = C.c_ulonglong
        self.zp = np.ctypeslib.as_array(L.a26_zp(), (128,))          # $80-$FF, read/write between frames
    def _env(self, cmd, data):
        cmd &= 0xffff
        if cmd == 15:                                               # GET_VARIABLE
            v = C.cast(data, C.POINTER(_Var)).contents
            if v.key in self.vars: v.value = self.vars[v.key]; return True
            return False
        if cmd == 10: return True                                   # SET_PIXEL_FORMAT
        if cmd == 17: C.cast(data, C.POINTER(C.c_bool))[0] = False; return True
        return cmd in (16, 11, 35, 8, 32, 37)
    def _vid(self, data, w, h, pitch):
        if data and self.want_rgb:
            self._raw = (C.string_at(data, h * pitch), h, pitch, w)       # decoded only when somebody looks
    @property
    def rgb(self):
        if self._raw is None: return None
        d, h, pitch, w = self._raw; b = np.frombuffer(d, np.uint32).reshape(h, pitch // 4)[:, :w]
        return np.stack([(b >> 16) & 255, (b >> 8) & 255, b & 255], -1).astype(np.uint8)
    want_rgb = True
    def _aud(self, data, n):
        if self.keep_audio: self.audio.append(np.ctypeslib.as_array(data, (n * 2,)).copy())
        return n
    def _inp(self, port, dev, idx, id):
        if dev != 1 or port > 1: return 0
        p = self.pad[port]
        if id == 256: return sum(1 << b for b in p)
        return 1 if id in p else 0
    # --- driving -------------------------------------------------------
    def run(self, n=1):
        # A ROM that never issues VSYNC would hang the core: SIGALRM's default
        # action kills the process if one batch takes implausibly long.
        signal.signal(signal.SIGALRM, signal.SIG_DFL)
        for i in range(n):
            if i % 256 == 0: signal.alarm(WATCHDOG)
            self.lib.retro_run(); self.frame += 1
            for h in self.hooks: h(self)
        signal.alarm(0)
        return self
    def hold(self, *keys, port=0): self.pad[port] = set(keys); return self
    def tap(self, *keys, port=0, n=4, gap=6): self.hold(*keys, port=port).run(n); self.hold(port=port).run(gap); return self
    # --- inspection ----------------------------------------------------
    @property
    def lines(self): return self.lib.a26_scanlines()
    @property
    def cycles(self): return self.lib.a26_cycles()
    @property
    def e7(self): return np.ctypeslib.as_array(self.lib.a26_e7ram(), (2048,))
    def fb(self):
        h = self.lib.a26_height(); return np.ctypeslib.as_array(self.lib.a26_fb(), (h, 160)).copy()
    def image(self, sx=4, sy=2):
        r = self.rgb
        if r.shape[1] != 160: r = r[:, ::r.shape[1] // 160]
        return np.repeat(np.repeat(r, sy, 0), sx, 1)
    def png(self, name, sx=4, sy=2):
        from PIL import Image
        Image.fromarray(self.image(sx, sy)).save(name); return name
    def wav(self, name, rate=31440):
        import wave
        a = np.concatenate(self.audio) if self.audio else np.zeros(2, np.int16)
        with wave.open(name, "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(rate); w.writeframes(a.tobytes())
