// Extra debug exports for the Backswing test harness (appended to libretro.cxx)
#include "CartE7.hxx"
#include "M6502.hxx"
#include "Switches.hxx"
extern "C" {
unsigned a26_scanlines() { return stella.osystem().console().tia().scanlinesLastFrame(); }
unsigned a26_height()    { return stella.osystem().console().tia().height(); }
unsigned char* a26_fb()  { return stella.osystem().console().tia().frameBuffer(); }
unsigned char* a26_e7ram(){ return static_cast<CartridgeE7&>(stella.osystem().console().cartridge()).binram(); }
unsigned char* a26_zp()  { return stella.getRAM(); }
unsigned a26_pc()        { return stella.osystem().console().system().m6502().getPC(); }
unsigned long long a26_cycles() { return stella.osystem().console().system().cycles(); }
unsigned a26_ystart()    { return stella.osystem().console().tia().startLine(); }
}
extern "C" {
// single-step by scanline: lets the harness sample PC / zero page per line
unsigned a26_step_line() { auto& t = stella.osystem().console().tia(); t.updateScanline(); return t.scanlines(); }
unsigned a26_peek_zp(unsigned a) { return stella.osystem().console().system().m6532().getRAM()[a & 127]; }
}
// a frame by hand: begin, step lines until the line counter wraps, end
extern "C" void a26_begin() {
  auto& c = stella.osystem().console(); update_input();
  for(int i = 0; i < 128; i++) c.system().m6532().poke(i | 0x80, stella.getRAM()[i]);
  c.leftController().update(); c.rightController().update(); c.switches().update();
}
extern "C" void a26_end() { memcpy(stella.getRAM(), stella.osystem().console().system().m6532().getRAM(), 128); }
