; Atari 2600 hardware equates (TIA / RIOT) and E7 cartridge hotspots
VSYNC   = $00
VBLANK  = $01
WSYNC   = $02
NUSIZ0  = $04
NUSIZ1  = $05
COLUP0  = $06
COLUP1  = $07
COLUPF  = $08
COLUBK  = $09
CTRLPF  = $0A
REFP0   = $0B
REFP1   = $0C
PF0     = $0D
PF1     = $0E
PF2     = $0F
RESP0   = $10
RESP1   = $11
RESM0   = $12
RESM1   = $13
RESBL   = $14
AUDC0   = $15
AUDC1   = $16
AUDF0   = $17
AUDF1   = $18
AUDV0   = $19
AUDV1   = $1A
GRP0    = $1B
GRP1    = $1C
ENAM0   = $1D
ENAM1   = $1E
ENABL   = $1F
HMP0    = $20
HMP1    = $21
HMM0    = $22
HMM1    = $23
HMBL    = $24
VDELP0  = $25
VDELP1  = $26
VDELBL  = $27
RESMP0  = $28
RESMP1  = $29
HMOVE   = $2A
HMCLR   = $2B
CXCLR   = $2C
INPT4   = $0C
INPT5   = $0D
SWCHA   = $0280
SWACNT  = $0281
SWCHB   = $0282
SWBCNT  = $0283
INTIM   = $0284
TIMINT  = $0285
TIM64T  = $0296
TIM1024T = $0297

; --- E7 bankswitching ---------------------------------------------------
; $F000-$F7FF  2K window: ROM bank 0-6, or 1K RAM when bank 7 is selected
; $F800-$F9FF  256 bytes of RAM (one of four pages): write F800, read F900
; $FA00-$FFFF  last 1.5K of ROM bank 7, always visible
BANK0   = $FFE0
RAMBANK = $FFE7
RPAGE0  = $FFE8
