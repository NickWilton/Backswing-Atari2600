; ========================================================================
;  BANK 1 : SCENE COMPILER
;  Turns the circle list of the current view into 64 kernel rows, nearest
;  row first.  Projection works on base-2 logarithms, so a circle/scanline
;  intersection costs table look-ups and additions, no multiplies.
;
;  Every scanline is reduced to three spans: left | centre | right.  The
;  centre is the playfield, the two sides are background colours, and the
;  centre always covers pixel 91 when the two sides differ.
; ========================================================================
        BANKORG 1
BK_Render  = 1
BK_Surface = 1
BK_BallX   = 1
GTAB    incbin "chord.bin"      ; -128*log2(sqrt(1-4^-q))

tRGH    = 0                     ; ground types
tFWY    = 1
tGRN    = 2
tWAT    = 3
tSND    = 4
sFWY    = 0                     ; interval slots
sGRN    = 1
sSND    = 2
sWL     = 3
sWR     = 4
XS      = 91                    ; view axis and background split
LOGK    = $0FBE                 ; log2(2*27400)
LOGFX   = $0A52                 ; log2(160*8)
Y2BOT   = 231                   ; 2y+1 of the lowest scanline
GTOP    = 58                    ; ground rows 0-57, tree line 58-63

        seg.u ZP
        org WORK
zN      ds 2                    ; log/exp operand
zRw     ds 1                    ; row number
zLn     ds 1                    ; 0 = lower scanline (B), 1 = upper (A)
zY2     ds 1                    ; 2y+1 of this scanline
zLZ     ds 2                    ; log2 of depth
zZ      ds 2                    ; depth
zZ8     ds 1                    ; depth / 8
zLS     ds 2                    ; log2 of (pixels*8 per unit)
zI      ds 1                    ; circle index
zQ      ds 2
zW      ds 2
zA      ds 1
zB      ds 1
zRow    ds 17                   ; finished row
iva     = zRow                  ; interval start / end per slot, 255 = none
ivb     = zRow+5                ; (overlays the finished row)
zPM     ds 1                    ; edge chains: M0, BL, P1 (255 = not started)
zPB     ds 1
zPP     ds 1
lC      ds 2                    ; per scanline: centre type
lBL     ds 2                    ; side types
lBR     ds 2
lL      ds 2                    ; centre span
lR      ds 2
zZmax   ds 1
zGrp    ds 1                    ; playfield type of this colour group
zPS     ds 1                    ; P1 cell size
        if . > STACKLO
        echo "render workspace overflow", .
        err
        endif
zSa     = zRow+13               ; sand interval, kept for the P1 stage
zSb     = zRow+14
        seg CODE

R2      = GR                    ; read / write ports of the selected page
W2      = GW
pFlagX  = cFREE2                ; page 2 scratch
pFlag0  = cFREE2+1              ; lowest flag row (255 = no flag)
pFlag1  = cFREE2+2              ; highest flag row
pNS     = cFREE2+3              ; number of bunker circles (they come first)
pLK     = cFREE2+4              ; log2 K for this tilt
pY0     = cFREE2+6              ; horizon shift for this tilt (half lines)
pBunX   = cFREE2+8              ; P1 position for bunker n (255 = off screen)
pNext   = cFREE2+7              ; depth at which the active list changes
pNAct   = cFREE2+39             ; circles at the current depth
pRgh    = cFREE2+63             ; rough shade of the last row
pZZ     = cFREE2+61
pSand   = cFREE2+62             ; sand in the last row?
pPos    = cFREE2+40             ; position in the active list
pAct    = cFREE2+41             ; (20)
pBunS   = cFREE2+24             ; log2 of its cell size

        subroutine
Render
        PAGE 2
        ; tilt b = zTilt/256 : log K' = log K + 3.5*zTilt, shift = 2*zTilt
        lda zTilt               ; |zTilt| < 32, so everything fits a byte
        asl
        sta W2+pY0
        asl
        sta zQ
        lda zTilt
        cmp #$80
        ror
        eor #$FF
        sec
        adc zQ                  ; 4t - t/2
        ldx #>LOGK
        cmp #$80
        bcc .t0
        dex
.t0     clc
        adc #<LOGK
        sta W2+pLK
        bcc .t1
        inx
.t1     stx W2+pLK+1
        lda #255
        sta zPM
        sta zPB
        sta zPP
        lda #0                  ; farthest circle
        sta zZmax
        ldx zNC
.zm     lda R2+cZHI,x
        cmp zZmax
        bcc .zn
        sta zZmax
.zn     jsr Yield
        dex
        bpl .zm
        jsr FlagPos
        jsr Yield
        jsr BunkerPos
        lda #0
        sta zRw
        sta W2+pNext
        subroutine
RowLoop lda zRw
        asl
        asl
        eor #$FF
        sec
        adc #Y2BOT              ; 231 - 4*row
        sta zY2
        lda #0
        jsr DoLine
        jsr Yield
        dec zY2
        dec zY2
        lda #1
        jsr DoLine
        lda iva+sSND
        ldx ivb+sSND
        sta zSa
        stx zSb
        jsr Yield
        jsr Combine
        subroutine
RowOut  jsr Yield
        ldx zRw
        jsr PutRow
        inc zRw
        lda zRw
        cmp #GTOP
        bcc RowLoop
        cmp #64
        beq .done
        CALL TreeRow            ; above the ground: sky and tree line
        lda #0
        ldx #1
        jsr Move
        sta zRow+12
        lda #0
        tax
        jsr Move
        sta zRow+11
        jmp RowOut
.done   lda zPM                 ; where the objects start each picture
        sta zX+2
        lda zPB
        sta zX+4
        lda zPP
        sta zX+1
        rts

; ------------------------------------------------------------------------
; One scanline (A = 0 lower, 1 upper)
; ------------------------------------------------------------------------
        subroutine
DoLine  sta zLn
        ldx #0
        bit R2+pY0
        bpl .d1
        dex
.d1     clc
        lda zY2
        adc R2+pY0
        sta zN
        txa
        adc #0
        sta zN+1
        bmi .inf
        ora zN
        bne .d2
.inf    lda #1                  ; at or above this slope's horizon
        sta zN
        lsr
        sta zN+1
.d2     jsr Log16
        sta zQ
        stx zQ+1
        sec
        lda R2+pLK                 ; log depth = log K' - log(2y+1)
        sbc zQ
        tay
        lda R2+pLK+1
        sbc zQ+1
        tax
        tya
        subroutine
DoDepth jsr SetDepth
        jsr Exp16
        jsr Yield
        lda zN
        sta zZ
        lda zN+1
        sta zZ+1
        cmp #8
        lda #255
        bcs .d3
        lda zN
        lsr zN+1
        ror
        lsr zN+1
        ror
        lsr zN+1
        ror
.d3     sta zZ8
        cmp R2+pNext            ; a circle starts or ends here: new list
        bcc .keep
        jsr Active
.keep   lda #255
        ldx #4
.cl     sta iva,x
        dex
        bpl .cl
        ldy R2+pNAct
        beq .cls
.cir    dey
        tya
        sta W2+pPos
        ldx R2+pAct,y
        jsr Hit
        jsr Yield
        ldy R2+pPos
        bne .cir
.cls    jsr Yield
        lda zLn
        lsr
        bne .sf                 ; (2: only the intervals are wanted)
        CALL Classify
.sf     rts

; intervals at depth zN (the ball), for SurfPick
        subroutine
Surface PAGE 2
        lda #0
        sta W2+pNext
        sta zRw
        lda #2
        sta zLn
        jsr Yield
        jsr Log16
        jmp DoDepth

; list the circles that span depth zZ8, and when that will change
        subroutine
Active  lda #255
        sta zA
        ldy #0
        ldx zNC
.a0     lda zZ8
        cmp R2+cZLO,x
        bcc .lo                 ; still to come
        cmp R2+cZHI,x
        bcs .nx                 ; passed
        cpy #20                 ; (never more than the list can hold)
        bcs .full
        txa
        sta W2+pAct,y
        iny
.full
        lda R2+cZHI,x
        bne .cmp
.lo     lda R2+cZLO,x
.cmp    cmp zA
        bcs .nx
        sta zA
.nx     txa
        and #7
        bne .ny
        jsr Yield
.ny     dex
        bpl .a0
        tya
        sta W2+pNAct
        lda zA
        sta W2+pNext
        rts

; X.A = log2 depth -> zLZ, zLS (log2 of eighth-pixels per unit)
        subroutine
SetDepth
        stx zLZ+1
        sta zLZ
        sec
        lda #<LOGFX
        sbc zLZ
        sta zLS
        lda #>LOGFX
        sbc zLZ+1
        sta zLS+1
        lda zLZ
        rts

; ------------------------------------------------------------------------
; Circle X spans this depth: add its chord to the interval list
; ------------------------------------------------------------------------
        subroutine
Hit     stx zI
        lda R2+cCZH,x
        cmp #tSND*32            ; distant sand is sampled once per row
        bcc .h0
        ldy zRw
        cpy #FARLO
        bcc .h0
        ldy zLn
        beq .ret
.h0     and #$1F
        sta zQ
        sec
        lda zZ
        sbc R2+cCZL,x
        sta zN
        lda zZ+1
        sbc zQ
        bcs .h1
        eor #$FF                ; absolute value
        tay
        lda zN
        eor #$FF
        clc
        adc #1
        sta zN
        tya
        adc #0
.h1     sta zN+1
        jsr Log16
        sta zQ
        stx zQ+1
        lda RPAGE0+3
        ldx zI
        sec                     ; q = log r - log |dz|
        lda R2+cRL,x
        sbc zQ
        sta zQ
        lda R2+cRH,x
        sbc zQ+1
        bcs .h1a
        lda RPAGE0+2            ; outside the circle
.ret    rts
.h1a    ldy #0
        cmp #4
        bcs .h2                 ; practically a full diameter
        cmp #1
        ldy zQ
        sta zQ
        tya
        bcs .h1b
        lsr                     ; below one octave: steps of 1/64
        lsr
        tay
        bpl .h1c
.h1b    lsr zQ                  ; above: steps of 1/16
        ror
        lsr zQ
        ror
        lsr
        lsr
        clc
        adc #48                 ; 64-16
        tay
.h1c    lda GTAB,y
        tay
.h2     sty zQ
        clc                     ; half width = r * scale * chord
        lda R2+cRL,x
        adc zLS
        sta zW
        lda R2+cRH,x
        adc zLS+1
        tax
        lda zW
        sec
        sbc zQ                  ; chord table is in 1/128 octaves: twice
        bcs .h3
        dex
        sec
.h3     sbc zQ
        bcs .h4
        dex

.h4     jsr Exp16
        jsr Yield
        ldx RPAGE0+3
        lda zN
        sta zW
        lda zN+1
        sta zW+1
        ldx zI
        jsr CentreC
        jsr Edges
        lda RPAGE0+2
        ldx zI
        lda zA
        cmp zB
        bcs .ret
        lda R2+cCZH,x           ; its type
        sta zW
        CALL FileIv
        rts

; zN -+ zW (eighth-pixels) -> zA, zB (pixels)
        subroutine
Edges   sec
        lda zN
        sbc zW
        tay
        lda zN+1
        sbc zW+1
        jsr PxClamp
        sta zA
        clc
        lda zN
        adc zW
        tay
        lda zN+1
        adc zW+1
        jsr PxClamp
        sta zB
        rts

; centre of circle X in signed eighth-pixels from the axis -> zN
        subroutine
CentreC lda R2+cCXL,x
        tay
        lda R2+cCXH,x
        subroutine
Centre  sta zQ                  ; A = exponent | sign, Y = fraction
        and #$7F
        tax
        tya
        clc
        adc zLS
        tay
        txa
        adc zLS+1
        tax
        tya
        jsr Exp16
        bit zQ
        bpl .cx
        sec
        lda #0
        sbc zN
        sta zN
        lda #0
        sbc zN+1
        sta zN+1
.cx     rts

; pixel of the ball (zLZ = log2 of its depth)
        subroutine
BallX   ldx zLZ+1
        lda zLZ
        jsr SetDepth
        lda bP+2
        ldy bP+1
        jsr ProjX
        sta bPx
        rts
; A.Y = signed view X -> pixel
        subroutine
ProjX   jsr LogSgn
        jsr Centre
        ldy zN
        lda zN+1
; A.Y signed eighth-pixels from the axis -> A = screen pixel 0-160
        subroutine
PxClamp cmp #$80
        bcs .pn
        cmp #4
        bcs .pmax
        bcc .pm
.pn     cmp #$FC
        bcc .pmin
.pm     sta zQ
        tya
        clc
        adc #<[XS*8+4]
        sta zQ+1
        lda zQ
        adc #>[XS*8+4]
        bmi .pmin
        lsr
        ror zQ+1
        lsr
        ror zQ+1
        lsr
        ror zQ+1
        lda zQ+1
        cmp #160
        bcc .pr
.pmax   lda #160
.pr     rts
.pmin   lda #0
        rts

; ------------------------------------------------------------------------
; Merge both scanlines into one kernel row
; ------------------------------------------------------------------------
zOff    = zW+1
        subroutine
Combine lda zRw                 ; rows that share one playfield colour write
        beq .new                ; in the kernel: 0 / 1,2 / 3,4 / ... / 25-27
        cmp #FARLO
        beq .old
        bcs .new
        lsr
        bcc .old
.new    lda #255
        sta zGrp
        lda zZ                  ; and one depth for the mowing stripes
        sta W2+pZZ
.old    lda R2+pZZ
        sta zZ
        ldx #0                  ; roles come from the lower line if it has a
        lda lR                  ; feature
        bne .c1
        inx
.c1     stx zB
        lda lR,x
        beq .c5                 ; nothing in either line
        lda lC,x
        ldy zGrp
        iny
        bne .c2
        sta zGrp
.c2     cmp zGrp
        beq .c3
        lda #0                  ; colour already taken: leave a strip of rough
        sta lR
        sta lR+1
        sta lBL,x
        sta lBR,x
        beq .c5
.c3     txa                     ; the other line must play the same role
        eor #1
        tay
        lda lR,y                ; (an empty line copies its neighbour)
        beq .c4
        lda lC,y
        cmp zGrp
        beq .c5
.c4     lda lL,x
        sta lL,y
        lda lR,x
        sta lR,y
.c5     jsr Yield
        CALL ColourRow
        ldx #0
        ldy #4
        jsr Mask
        jsr Yield
        ldx #1
        ldy #0
        jsr Mask
        jsr Yield
        ; right edge: BL
        lda #0
        sta zRow+11
        sta zRow+12
        ldx lR
        bne .b0
        lda zZ8
        cmp zZmax
        bcc .m0
        lda #0                  ; nothing beyond: park under the comb
        beq .b3
.b0     cpx #160
        bne .b1
        ldy zPB                 ; no right edge: stay, unless left of the comb
        cpy lL
        bcs .m0
.b1     txa
        sec
        sbc #9
        bcs .b2
        lda #0
.b2     cmp lL
        bcs .b3
        lda lL
.b3     ldx #1
        ldy zRw
        cpy #FARLO+1
        bcs .b5
        sta zA                  ; golfer zone: HMBL is set every other row, so
        tya                     ; one value lasts for four moves
        lsr
        bcc .m0
        lda zPB
        sta zB
        adc #0                  ; (carry is set)
        beq .b4
        clc
        lda zPB
        adc zA
        ror
        jsr Move
        sta zRow+12
        lda zPB
        asl
        sec
        sbc zB
        sta zPB
        jmp .m0
.b4     lda zA
.b5     jsr Move
        sta zRow+12
        ; left edge: M0 (only above the golfer)
.m0     lda zRw
        cmp #FARLO
        bcc .cx2
        ldx lR+1
        bne .m4
        lda zZ8
        cmp zZmax
        bcc .m3
        lda #0
        beq .m2
.m4     lda lL+1
        bne .m1
        ldy zPM                 ; no left edge: stay, unless right of the comb
        iny
        beq .m3
        cpx zPM
        bcs .m3
.m1     cmp #152
        bcc .m2
        lda #152
.m2     ldx #0
        jsr Move
        sta zRow+11
        jmp P1Stage
.m3     sec                     ; idle: M0 hides P1, so keep off the flag
        lda zPM
        sbc R2+pFlagX
        clc
        adc #8
        cmp #24
        bcs .m5
        lda R2+pFlagX
        sbc #9
        bcs .m2
.m5     jmp P1Stage
.cx2    rts

; playfield bytes for the centre span of scanline X -> zRow+Y..Y+3
        subroutine
Mask    lda #0
        sta zOff
        sta zQ
        sta zQ+1
        lda lR,x
        beq .g0
        lda lL,x                ; first cell that lies fully inside
        sec
        sbc #13
        bcs .g1
        lda #0
.g1     lsr
        lsr
        sta zQ
        lda lR,x
        sec
        sbc #16
        bcs .g2
        lda #0
.g2     lsr
        lsr
        sta zQ+1
        cmp zQ
        bcs .g0
        sta zQ
.g0     lda #4
        sta zA
.gl     lda zQ
        jsr CellBit
        sta zRow,y
        lda zQ+1
        jsr CellBit
        eor zRow,y
        sta zRow,y
        lda zOff                ; bit order alternates
        eor #9
        sta zOff
        sec
        lda zQ
        sbc #8
        sta zQ
        sec
        lda zQ+1
        sbc #8
        sta zQ+1
        iny
        dec zA
        bne .gl
        rts
        subroutine
CellBit cmp #$80                ; A = cell edge -> mask of the cells after it
        bcc .cp
        lda #0
.cp     cmp #8
        bcc .cq
        lda #8
.cq     clc
        adc zOff
        tax
        lda BitT,x
        rts
BitT    .byte $FF,$7F,$3F,$1F,$0F,$07,$03,$01,$00
        .byte $FF,$FE,$FC,$F8,$F0,$E0,$C0,$80,$00

; ------------------------------------------------------------------------
; Edge chain X: step from the row below towards pixel A.
; The object moves twice per row, so steps are even.  A = HMxx value.
; ------------------------------------------------------------------------
        subroutine
Move    ldy zPM,x
        iny
        bne .mv
        and #$FE                ; first use: start there, on an even pixel
        sta zPM,x
        lda #0
        rts
.mv     sta zQ
        sec
        lda zPM,x
        sbc zQ
        bcc .ml
        lsr
        cmp #9                  ; HMxx reaches 8 right but only 7 left
        bcc .mr
        lda #8
.mr     sta zQ
        lda zPM,x               ; upper row lies to the left
        sec
        sbc zQ
        sec
        sbc zQ
        sta zPM,x
        sec
        lda #0
        sbc zQ                  ; so move right going down
        jmp .mn
.ml     eor #$FF
        adc #1
        lsr
        cmp #8
        bcc .mk
        lda #7
.mk     sta zQ
        clc
        adc zPM,x
        clc
        adc zQ
        sta zPM,x
        lda zQ
.mn     asl
        asl
        asl
        asl
        rts

; ------------------------------------------------------------------------
; P1: bunkers and the flag
; ------------------------------------------------------------------------
        subroutine
P1Stage lda zSa
        sta zA
        lda zSb
        sta zB
        lda zZoom               ; zoom 4-7 (the green): ball 2 pixels wide
        and #4
        asl
        asl
        sta zRow+13
        lda #0
        sta zRow+14
        sta zRow+15
        sta zOff
        lda zA
        cmp #160
        bcc .pa
        lda #0
        sta zB
.pa     ldy #cSND1              ; sand, also one row above it: the colour is
        lda zB                  ; latched a line early
        tax
        ora R2+pSand
        bne .pc
        ldy #cWHITE             ; elsewhere the ball wants white
.pc     txa
        sta W2+pSand
        lda zRw
        sec
        sbc R2+pFlag1
        cmp #1
        bne .p0
        ldy #cFLAG
.p0     sty zRow+16
        ldx #2
        lda zRw
        cmp R2+pFlag0
        bcc .bunk
        cmp R2+pFlag1
        beq .flag
        bcs .bunk
.flag   lda R2+pFlagX
        jsr Move
        sta zRow+15
        ldy #cWHITE
        sec
        lda zRw
        sbc R2+pFlag0
        sta zW                  ; rows above the hole
        lda R2+pFlag1
        sbc zRw                 ; rows below the top
        ldx zZoom
        cpx #4
        bcs .near
        ldx #$80                ; far: thin pole, 7 pixel flag
        cmp #4
        bcs .fl
        ldx #$FE
.ff     ldy #cFLAG
        bne .fl
.near   sta zW+1                ; near: double width, standing in the cup
        lda #$15
        sta zRow+13
        lda zW
        cmp CupH-4,x
        bcc .cup
        bne .pole
        ldy #0
.pole   ldx #$08
        lda zW+1
        cmp #5
        bcs .fl
        ldx #$0F
        bne .ff
.cup    lda CupT-4,x
        tax
        ldy #0
.fl     stx zRow+14
        sty zRow+16
        jmp .px
.bunk   ldx #0                  ; (none in view: single size, one ball)
        stx zPS
        dex                     ; the nearest bunker not yet passed
        stx zQ
        ldy R2+pNS
.in     dey
        bmi .id
        lda zZ8
        cmp R2+cZHI,y
        bcs .in
        lda R2+cZLO,y
        cmp zQ
        bcs .in
        ldx R2+pBunX,y
        cpx #160
        bcs .in
        sta zQ
        stx zW
        lda R2+pBunS,y
        sta zPS
        bcc .in
.id     lda zRw                 ; below the flag?
        cmp R2+pFlag0
        bcs .nf
        ldx R2+pFlag0
        inx
        beq .nf
        lda zQ                  ; then go there when nothing else is left, or
        cmp #255                ; when it could not be reached from the bunker
        beq .gf                 ; (14 pixels a row at least, one row to spare)
        sec
        lda zW
        sbc R2+pFlagX
        bcs .p1
        eor #$FF
        adc #1
.p1     lsr
        lsr
        lsr
        lsr
        clc
        adc zRw
        adc #2
        cmp R2+pFlag0
        bcc .nf
.gf     lda R2+pFlagX
        jmp .go
.nf     lda zQ
        cmp #255
        beq .px
        lda zW
.go     ldx #2
        jsr Move
        sta zRow+15
        ldx zPS
        lda NusT,x
        ora zRow+13
        sta zRow+13
        lda zB                  ; sand between zA and zB as cells of P1
        beq .px
        jsr .cell
        sta zRow+14
        lda zA
        jsr .cell
        eor zRow+14
        sta zRow+14
.px     ldx zRw                 ; just above and just below the flag: colour
        dex                     ; and width are latched early, so no sand
        cpx R2+pFlag1           ; here, and the width of the cup already
        beq .cut
        inx
        inx
        cpx R2+pFlag0
        bne .pz
.cut    lda #0
        sta zRow+14
        lda zZoom
        cmp #4
        bcc .pz
        lda #$15
        sta zRow+13
.pz     lda zRw
        cmp #FARLO
        bne .py
        inc zRow+16             ; bit 0: last row of the far kernel
.py     rts
.cell   sec
        sbc zPP
        bcs .c1
        lda #0
.c1     ldx zPS
        beq .c3
        clc
        adc NusT-1,x            ; about half a cell
.c2     lsr
        dex
        bne .c2
.c3     jmp CellBit
NusT    .byte 0,5,7
CupT    .byte $18,$1C,$3E,$7F   ; zoom 4-7
CupH    .byte 1,1,1,2           ; rows

; ------------------------------------------------------------------------
; Where are the flag and the bunkers on screen?
; ------------------------------------------------------------------------
        subroutine
FlagPos lda #255
        sta W2+pFlag0
        sta W2+pFlag1
        lda zPinZ
        sta zN
        lda zPinZ+1
        bmi .fx
        sta zN+1
        ora zN
        beq .fx
        jsr Log16
        jsr SetDepth
        sec
        lda R2+pLK                 ; 2y+1 = K'/z - horizon shift
        sbc zLZ
        tay
        lda R2+pLK+1
        sbc zLZ+1
        tax
        tya
        jsr Exp16
        lda zN+1
        bne .fx
        lda zN
        sec
        sbc R2+pY0
        sta zA
        lda #Y2BOT
        sec
        sbc zA
        bcc .fx
        lsr
        lsr
        cmp #GTOP
        bcs .fx
        sta zB
        lda zPinX+1
        ldy zPinX
        jsr ProjX
        cmp #10
        bcc .fx
        cmp #150
        bcs .fx
        ldx zZoom               ; near the hole: wide P1 and a visible cup
        cpx #4
        bcc .f1
        sbc #8                  ; (centre of the cup)
.f1     sta W2+pFlagX
        lda zA
        lsr
        lsr
        lsr
        lsr
        clc
        adc #3
        adc zB
        cmp #62
        bcc .f2
        lda #62
.f2     sta W2+pFlag1
        lda zB
        cmp #FARLO+1            ; P1 is the golfer further down
        bcs .f3
        lda #FARLO+1
.f3     sta W2+pFlag0
.fx     rts

        subroutine
BunkerPos                       ; pixel and cell size for each bunker
        ldx R2+pNS
.bp     dex
        bmi .fx2
        stx zI
        lda R2+cCZL,x
        sta zN
        lda R2+cCZH,x
        and #$1F
        sta zN+1
        jsr Log16
        jsr SetDepth
        lda RPAGE0+3
        ldx zI
        clc
        lda R2+cRL,x
        adc zLS
        tay
        lda R2+cRH,x
        adc zLS+1
        tax
        tya
        jsr Exp16
        lda zN
        sta zW
        lda zN+1
        sta zW+1
        ldx zI
        jsr CentreC
        jsr Edges
        ldx RPAGE0+2
        ldy #0
        lda zB
        sec
        sbc zA                  ; width
        beq .off
        cmp #9
        bcc .s1
        iny
        cmp #17
        bcc .s1
        iny
.s1     clc
        lda zA
        adc zB
        ror                     ; middle
        sec
        sbc HalfT,y
        bcs .s2
        lda #0
        beq .s2
.off    lda #255
.s2     ldx zI
        sta W2+pBunX,x
        tya
        sta W2+pBunS,x
        jsr Yield
        jmp .bp
.fx2    rts
HalfT   .byte 4,8,16

        BANKEND 1
