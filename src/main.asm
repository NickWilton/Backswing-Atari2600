; BACKSWING - golf for the Atari 2600 (16K E7: 16K ROM + 2K RAM)
; Copyright 2027 Nick Wilton.  MIT License.
        processor 6502
T_VBL   = 37                    ; vertical blank / overscan timers (x64)
T_OVS   = 24
T_BUSY  = T_OVS+54              ; overscan when the HUD is switched off
        include "hardware.inc"
        include "macros.inc"
        include "colors.inc"
        include "rows.inc"
        include "ram.inc"
        include "boot.asm"
        include "render.asm"
        include "golfer.asm"
        include "physics.asm"
        include "course.asm"
        include "hud.asm"
        include "rules.asm"
        seg CODE
        org $3800
        ds $200, $FF            ; hidden behind the cartridge RAM
        include "fixed.asm"
