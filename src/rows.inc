; ------------------------------------------------------------------------
; Scene "row" tables in the 1K RAM bank.  One row = 2 scanlines, row 63 is
; the top of the scene, row 0 the bottom.  Every table is 64 bytes aligned
; so that abs,Y reads never cross a page (a crossing would cost a cycle and
; would also hit the RAM write port).
; ------------------------------------------------------------------------
RR      = $F400         ; read port
RW      = $F000         ; write port
o1LA    = $000          ; PF1 left,  line A
o2LA    = $040          ; PF2 left,  line A
o2RA    = $080          ; PF2 right, line A
o1RA    = $0C0          ; PF1 right, line A
o1LB    = $100          ; same for line B
o2LB    = $140
o2RB    = $180
o1RB    = $1C0
oBKL    = $200          ; background left of the hidden split
oBKR    = $240          ; background right of the split
oPFC    = $280          ; playfield colour (also M0 and BL)
oHM0    = $2C0          ; motion of M0 (left edge smoother)
oHMB    = $300          ; motion of BL (right edge smoother)
FARLO   = 27            ; lowest row drawn by the far kernel
TROW    = 26            ; transition row (repositions P1/M0 for the golfer)
NROWS   = 26            ; rows 0-25: golfer kernel
FARN    = 64-FARLO      ; 37 rows
oNUS    = $340-FARLO            ; P1 size
oGR1    = $340+FARN-FARLO       ; P1 graphics
oHP1    = $340+FARN*2-FARLO     ; P1 motion | ENAM1 in bit 1
oCP1    = $340+FARN*3-FARLO     ; P1 colour  | bit 0 = last far row
oFREE   = $340+FARN*4           ; 44 spare bytes
; Golfer page (256 byte RAM page 0)
GR      = $F900
GW      = $F800
gG0A    = 0             ; GRP0 lines A
gG0B    = 26
gG1A    = 52            ; GRP1
gG1B    = 78
gHMC    = 104           ; club: HMM0 | ENAM0 bit 1
gC0E    = 130           ; odd rows: COLUP0, even rows: ENAM1
gC1     = 156           ; odd rows: COLUP1
gSKY    = 182           ; sky colours
