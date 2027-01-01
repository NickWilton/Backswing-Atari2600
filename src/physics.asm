; ========================================================================
;  BANK 3 : THE SHOT
;  Ball flight in view space: 16.8 positions, 8.16 velocities, one step a
;  frame.  Launch values come from base-2 logarithms.
; ========================================================================
        BANKORG 3
BK_Launch = 3
BK_Fly    = 3
BK_Mark   = 3
BK_Unmark = 3
BK_Drop   = 3

; ball state: in the part of the render workspace that the surface probe
; does not touch
bP      = zRow+10               ; x y z: fraction, low, high
bV      = bP+9                  ; x y z: two fraction bytes, integer
bSurf   = bP+18                 ; ground under the ball
bT      = bP+19                 ; frame counter
bPx     = bP+20                 ; screen pixel
bSt     = bP+21                 ; 0 flying 1 rolling 2 at rest 3 holed 4 water
bCnt    = bP+22
        if bCnt >= STACKLO
        echo "ball workspace overflow"
        err
        endif

; carry in yards and loft (apex / carry), 32nds of an octave
ClubD   .byte 252,248,245,241,239,236,233,229,225,220,214,205,193
ClubL   .byte 98,94,88,91,86,82,77,71,66,60,54,47,40
; putter: full-power distance, log2 yards * 32 (2 4 8 16 32 yards)
PuttD   .byte 32,64,96,128,160
LieT    .byte 56,0,0,0,200      ; rough .. sand: loss in 256ths of an octave

; ------------------------------------------------------------------------
; Set up the ball from club, power, aim and timing
; ------------------------------------------------------------------------
        subroutine
Wind    ldy zClub               ; short shots are blown about less
        cpy #7
        bcc .w1
        cmp #$80
        ror
.w1     cpy #11
        bcc .w2
        cmp #$80
        ror
.w2     jmp Accel
        subroutine
Launch  PAGE 1
        jsr Tee
        ; accelerations: gravity, wind, scaled by the view
        lda HUDR+gWX
        ldx #0
        jsr Wind
        lda HUDR+gWZ
        ldx #6
        jsr Wind
        jsr Yield
        lda #<[-719]
        sta zQ
        lda #>[-719]
        sta zQ+1
        lda #$FF
        sta zW
        ldx #3
        jsr AccSt
        ; thresholds that scale with the view
        lda #4                  ; cup radius .13 yards
        ldx #kCup
        jsr Thr
        ldx #4
.c1     lsr zQ+1
        ror zQ
        dex
        bne .c1
        inc zQ
        lda zQ
        sta HUDW+kCup
        lda #5
        ldx #kThr
        jsr Thr
        lda #26                 ; 1.6 yards past the hole at most
        ldx #kFst
        jsr Thr
        jsr Yield
        lda zLie
        sta bSurf
        ; log2 of the power fraction
        lda HUDR+gPow
        cmp #3
        bcs .p1
        lda #3
.p1     sta zN
        lda #0
        sta zN+1
        jsr Log16
        sta zLZ                 ; zLZ = log2 distance in yards
        txa
        sec
        sbc #6
        sta zLZ+1
        ldx zClub
        cpx #13
        beq .putt
        lda ClubD,x
        jsr Add8
        ldy zLie
        lda LieT,y
        cpy #4                  ; the sand wedge was made for it
        bne .l1
        cpx #12
        bne .l2
        lda #50
.l1     cpy #0
        bne .l2
        sta zQ                  ; rough: some luck involved
        lda zSeed
        and #63
        adc zQ
.l2     sta zQ
        sec
        lda zLZ
        sbc zQ
        sta zLZ
        bcs .l3
        dec zLZ+1
.l3     ; log2 apex = distance + loft
        lda ClubL,x
        jsr Mul8
        sec
        lda zLZ
        sbc zQ
        sta zLS
        lda zLZ+1
        sbc zQ+1
        sta zLS+1
        ; log2 flight time = log2(27) + apex/2
        cmp #$80
        ror
        sta zZ+1
        lda zLS
        ror
        clc
        adc #$C1
        sta zZ
        lda zZ+1
        adc #4
        sta zZ+1
        ; climb = 4 * apex / time
        sec
        lda zLS
        sbc zZ
        tay
        lda zLS+1
        sbc zZ+1
        clc
        adc #2
        ldx #3
        jsr Vel
        ; speed = distance / time
        sec
        lda zLZ
        sbc zZ
        tay
        lda zLZ+1
        sbc zZ+1
        jmp .go
.putt   ldx HUDR+gPutt
        lda PuttD,x
        jsr Add8
        lda #1
        sta bSt                 ; rolls from the start
        ldy zLZ                 ; speed = distance / 32 (green friction)
        lda zLZ+1
        sec
        sbc #5
        ldx #6
        jsr Vel
        clc                     ; (it stops before speed reaches zero)
        lda bV+7
        adc HUDR+kThr
        sta bV+7
        lda bV+8
        adc HUDR+kThr+1
        sta bV+8
        jmp .gs
.go     ldx #6
        jsr Vel
.gs     jsr Yield
        ; sideways: aim, plus the start line of a mistimed hit
        lda HUDR+gErr
        cmp #$80
        ror
        clc
        adc zAim
        jsr MulVz
        ldx #2                  ; product * 4
.g1     asl zQ
        rol zQ+1
        rol zW
        dex
        bne .g1
        lda zQ
        sta bV
        lda zQ+1
        sta bV+1
        lda zW
        sta bV+2
        jsr Yield
        ; side spin bends the flight
        lda HUDR+gErr
        jsr MulVz
        ldx #4                  ; product / 16
.g2     lda zW
        cmp #$80
        ror zW
        ror zQ+1
        ror zQ
        dex
        bne .g2
        ldx #0
.g3     clc
        lda zQ
        adc HUDR+kA
        sta HUDW+kA
        lda zQ+1
        adc HUDR+kA+1
        sta HUDW+kA+1
        lda zW
        adc HUDR+kA+2
        sta HUDW+kA+2
        rts

; ball at rest on its spot
        subroutine
Tee     ldx #20
        lda #0
.t1     sta bP,x
        dex
        bpl .t1
        sta bSt
        lda #VIEWZ0
        sta bP+7
        rts

; A (32nds) * 8 -> zQ, 8.8
        subroutine
Mul8    sta zQ
        lda #0
        asl zQ
        rol
        asl zQ
        rol
        asl zQ
        rol
        sta zQ+1
        rts
; zLZ += A*8
        subroutine
Add8    jsr Mul8
        clc
        lda zLZ
        adc zQ
        sta zLZ
        lda zLZ+1
        adc zQ+1
        sta zLZ+1
        rts

; A.Y = log2 yards per frame -> velocity at bV+X in view units
        subroutine
Vel     clc
        adc #8                  ; 8 fraction bits
        subroutine
Dist    stx zI
        sec
        adc zZoom               ; + zoom + 1
        tax
        tya
        jsr Exp16
        ldx zI
        lda zN
        sta bV+1,x
        lda zN+1
        sta bV+2,x
        rts

; signed A * (speed along z) -> zQ zQ+1 zW
        subroutine
MulVz   sta zB
        cmp #$80
        bcc .m0
        eor #$FF
        adc #0
.m0     sta zA
        lda bV+7
        sta zN
        lda bV+8
        sta zN+1
        lda #0
        sta zQ
        sta zQ+1
        sta zW
        ldx #8
.m1     asl zQ
        rol zQ+1
        rol zW
        asl zA
        bcc .m2
        clc
        lda zQ
        adc zN
        sta zQ
        lda zQ+1
        adc zN+1
        sta zQ+1
        bcc .m2
        inc zW
.m2     dex
        bne .m1
        bit zB
        bpl .m3
        ldx #0
        sec
        txa
        sbc zQ
        sta zQ
        txa
        sbc zQ+1
        sta zQ+1
        txa
        sbc zW
        sta zW
.m3     rts

; wind component A (signed) * 7 -> acceleration slot X
        subroutine
Accel   sta zQ
        ldy #0
        cmp #$80
        bcc .a1
        dey
.a1     sty zQ+1
        sty zW
        asl                     ; * 7 = 8x - x
        rol zQ+1
        asl
        rol zQ+1
        asl
        rol zQ+1
        sec
        sbc zQ
        sta zQ
        lda zQ+1
        sbc zW
        sta zQ+1
        subroutine
AccSt   ldy zZoom               ; zQ zQ+1 zW << (zoom+1)
.a2     asl zQ
        rol zQ+1
        rol zW
        dey
        bpl .a2
        lda zQ
        sta HUDW+kA,x
        lda zQ+1
        sta HUDW+kA+1,x
        lda zW
        sta HUDW+kA+2,x
        rts

; A << zoom -> 16-bit value at page 1 offset X
        subroutine
Thr     sta zQ
        lda #0
        sta zQ+1
        ldy zZoom
        beq .h2
.h1     asl zQ
        rol zQ+1
        dey
        bne .h1
.h2     lda zQ
        sta HUDW,x
        lda zQ+1
        sta HUDW+1,x
        rts

; ------------------------------------------------------------------------
; Fly the ball until it stops.  Result in bSt.
; ------------------------------------------------------------------------
        subroutine
Fly     lda #0
        sta bCnt
        sta bT
.fl     jsr WaitFrame
        PAGE 1
        jsr Step
        jsr Yield
        jsr Show
        jsr Yield
        CALL SwingOn            ; the golfer finishes the swing meanwhile
        lda bSt
        cmp #2
        bcc .fl
        rts

        subroutine
Step    inc bT
        lda bSt
        bne .roll
        ldx #6                  ; velocity += acceleration
.v1     clc
        lda bV,x
        adc HUDR+kA,x
        sta bV,x
        lda bV+1,x
        adc HUDR+kA+1,x
        sta bV+1,x
        lda bV+2,x
        adc HUDR+kA+2,x
        sta bV+2,x
        jsr AddPos
        dex
        dex
        dex
        bpl .v1
        bit bV+5                ; on the way down?
        bpl .up
        jsr Ground              ; height above the slope
        sec
        lda bP+4
        sbc zQ
        lda bP+5
        sbc zQ+1
        bpl .up
        jmp Land
.up     rts

; position X += velocity X
AddPos  ldy #0
        clc
        lda bP,x
        adc bV+1,x
        sta bP,x
        lda bV+2,x
        bpl .p1
        dey
.p1     adc bP+1,x
        sta bP+1,x
        tya
        adc bP+2,x
        sta bP+2,x
        rts

.roll   ldx #0
        jsr AddPos
        ldx #6
        jsr AddPos
        ldy bSurf               ; friction
        lda RollT,y
        pha
        ldx #0
        jsr ScaleV
        pla
        ldx #6
        jsr ScaleV
        jsr Yield
        lda bSurf
        cmp #tGRN
        bne .r1
        jsr Speed               ; the green falls away, but it holds a ball
        sec                     ; that has nearly stopped
        sbc HUDR+kFst
        tya
        sbc HUDR+kFst+1
        bcc .r1
        lda HUDR+gSX
        ldx #0
        jsr Slope
        lda HUDR+gSZ
        ldx #6
        jsr Slope
.r1     jsr Ground
        lda zQ
        sta bP+4
        lda zQ+1
        sta bP+5
        jsr Yield
        jsr Cup
        bcs .in
        lda bT                  ; look at the ground again now and then
        and #7
        bne .r2
        jsr Probe
        lda bSt
        cmp #2
        bcs .r3
.r2     jsr Speed               ; slow enough to stop?
        sec
        sbc HUDR+kThr
        tya
        sbc HUDR+kThr+1
        bcc .stop
        inc bCnt
        bne .r3
.stop   lda #2
        sta bSt
.r3     rts
.in     lda #3
        sta bSt
        lda #SFX_CUP
        sta zSfxN
        rts

; --- touch down ---
        subroutine
Land    lda zQ
        sta bP+4
        lda zQ+1
        sta bP+5
        jsr Probe
        lda bSt
        bne .l9
        ldy bSurf
        lda BncY,y              ; bounce
        ldx #3
        jsr ScaleV
        jsr NegY
        ldy bSurf
        lda BncZ,y
        cpy #tGRN
        bne .l2
        sec                     ; the more loft, the more bite
        sbc zClub
        sbc zClub
        sbc zClub
        sbc zClub
.l2     pha
        ldx #6
        jsr ScaleV
        pla
        ldx #0
        jsr ScaleV
        lda #SFX_LAND
        sta zSfxN
        sec                     ; too flat to bounce again: roll
        lda bV+4
        sbc HUDR+kFst
        lda bV+5
        sbc HUDR+kFst+1
        bcs .l9
        lda #1
        sta bSt
.l9     rts

BncY    .byte 26,51,46,0,0
BncZ    .byte 64,115,96,0,26
RollT   .byte 190,236,248,0,90

; speed (rough magnitude, 8.8) -> Y.A
        subroutine
Speed   ldx #0
        jsr .abs
        sta zQ
        sty zQ+1
        ldx #6
        jsr .abs
        clc
        adc zQ
        pha
        tya
        adc zQ+1
        tay
        pla
        rts
.abs    ldy bV+2,x
        lda bV+1,x
        cpy #$80
        bcc .a9
        eor #$FF
        adc #0
        pha
        tya
        eor #$FF
        adc #0
        tay
        pla
.a9     rts

        subroutine
NegY    ldx #3
        subroutine
Neg     sec
        lda #0
        sbc bV,x
        sta bV,x
        lda #0
        sbc bV+1,x
        sta bV+1,x
        lda #0
        sbc bV+2,x
        sta bV+2,x
        rts

; velocity X *= A/256
        subroutine
ScaleV  sta zA
        lda bV+2,x
        sta zB
        bpl .s1
        jsr Neg
.s1     jsr Yield
        lda #0
        sta zQ
        sta zQ+1
        sta zW
        ldy #8
.s2     lsr zA
        bcc .s3
        clc
        lda zQ
        adc bV,x
        sta zQ
        lda zQ+1
        adc bV+1,x
        sta zQ+1
        lda zW
        adc bV+2,x
        sta zW
.s3     lsr zW
        ror zQ+1
        ror zQ
        dey
        bne .s2
        lda zQ
        sta bV,x
        lda zQ+1
        sta bV+1,x
        lda zW
        sta bV+2,x
        bit zB
        bpl .s4
        jmp Neg
.s4     rts

; green slope component A (signed) -> velocity X
        subroutine
Slope   sta zQ
        ldy #0
        cmp #$80
        bcc .o1
        dey
.o1     sty zQ+1
        ldy zZoom
        beq .o3
.o2     asl zQ
        rol zQ+1
        dey
        bne .o2
.o3     lda zQ+1
        asl
        bcc .o4
        dey
.o4     clc
        lda zQ
        adc bV,x
        sta bV,x
        lda zQ+1
        adc bV+1,x
        sta bV+1,x
        tya
        adc bV+2,x
        sta bV+2,x
        rts

; ground height under the ball = tilt * (z - z0) / 256 -> zQ (16 bit)
        subroutine
Ground  lda #0
        sta zQ
        sta zQ+1
        lda zTilt
        beq .n9
        sta zB
        bpl .n0
        eor #$FF
        clc
        adc #1
.n0     sta zA
        sec
        lda bP+7
        sbc #VIEWZ0
        sta zN
        lda bP+8
        sbc #0
        bpl .n1
        lda #0
        sta zN
.n1     sta zN+1
        lda #0                  ; zA (5 bits) * zN / 256
        sta zW
        ldx #5
.n2     lsr zA
        bcc .n3
        clc
        lda zW
        adc zN
        sta zW
        lda zQ
        adc zN+1
        sta zQ
        bcc .n3
        inc zQ+1
.n3     asl zN
        rol zN+1
        dex
        bne .n2
        bit zB
        bpl .n9
        sec
        lda #0
        sbc zQ
        sta zQ
        lda #0
        sbc zQ+1
        sta zQ+1
.n9     rts

; carry set when the ball drops
        subroutine
Cup     sec
        lda bP+1
        sbc zPinX
        tay
        lda bP+2
        sbc zPinX+1
        jsr .near
        bcs .c8
        lda bP+7
        sbc zPinZ               ; (carry clear: one unit off is fine)
        tay
        lda bP+8
        sbc zPinZ+1
        jsr .near
        bcs .c8
        jsr Speed
        sec
        sbc HUDR+kFst
        tya
        sbc HUDR+kFst+1
        bcs .c8
        sec
        rts
.c8     clc
        rts
.near   beq .c5                 ; A.Y within +-kCup: carry clear
        cmp #$FF
        bne .c6
        tya
        eor #$FF
        tay
        lda #0
.c5     tya
        cmp HUDR+kCup
        rts
.c6     sec
        rts

; what is the ball on?
        subroutine
Probe   jsr Depth
        CALL BallX
        lda bP+7
        sta zN
        lda bP+8
        sta zN+1
        CALL Surface
        CALL SurfPick
        stx bSurf
        PAGE 1
        lda bSurf
        cmp #tWAT
        bne .b9
        lda #4
        sta bSt
        lda #SFX_SPLASH
        sta zSfxN
.b9     rts
; from the water straight back towards the golfer until there is land
        subroutine
Drop    sec
        lda bP+7
        sbc #10
        sta bP+7
        bcs .e1
        dec bP+8
.e1     lda bP+8
        bne .e2
        lda bP+7
        cmp #VIEWZ0+1
        bcs .e2
        lda #VIEWZ0             ; all the way: play from the old spot
        sta bP+7
        lda #0
        sta bP+1
        sta bP+2
        lda zLie
        sta bSurf
        rts
.e2     jsr Probe
        lda #0
        sta zSfxN
        lda bSurf
        cmp #tWAT
        beq Drop
        rts
        subroutine
Depth   lda bP+7                ; zLZ = log2 depth
        sta zN
        lda bP+8
        sta zN+1
        jsr Log16
        sta zLZ
        stx zLZ+1
        rts

; ------------------------------------------------------------------------
; Put ball and shadow on the screen
; ------------------------------------------------------------------------
        subroutine
Show    jsr Depth
        CALL BallX
        jsr Yield
        PAGE 1
        lda bP+8                ; behind the camera?
        bmi .hid
        lda bPx
        cmp #158
        bcs .hid
        cmp #8
        bcc .hid
        ldy bP+4
        lda bP+5
        jsr RowOf
        stx zRw
        ldx #255
        lda bSt
        bne .s1                 ; no shadow when rolling
        jsr Ground
        ldy zQ
        lda zQ+1
        jsr RowOf
        cpx zRw
        beq .s0
        cpx #FARLO+1            ; (near the golfer M1 shares his colours)
        bcs .s1
.s0     ldx #255
.s1     stx zLn
        jsr Yield
        jsr Unmark
        ldx zLn
        bmi .s2
        stx HUDW+gShR
        ldy #gShC-gShR          ; black M1, here and a line earlier
        jsr Dark
        inx
        ldy #gShD-gShR
        jsr Dark
        lda zLn
        ldy #2
        jsr SetMark
.s2
        lda zRw
        sta HUDW+gBlR
        ldy #2
        jsr SetMark
        lda bPx
        sta zX+3
        rts
.hid
        subroutine
Unmark  PAGE 1
        lda HUDR+gBlR
        ldy #0
        jsr SetMark
        ldx HUDR+gShR
        bmi .m0
        lda HUDR+gShC
        jsr Lite
        inx
        lda HUDR+gShD
        jsr Lite
        dex
        txa
        ldy #0
        jsr SetMark
.m0     lda #255
        sta HUDW+gBlR
        sta HUDW+gShR
        rts

; P1 colour of row X: save it at gShR+Y, make it black / put A back
        subroutine
Dark    stx zA
        sty zB
        txa
        clc
        adc #oCP1-$300
        tax
        jsr Peek3
        ldy zB
        sta HUDW+gShR,y
        lda #0
        beq .da
Lite    stx zA
        pha
        txa
        clc
        adc #oCP1-$300
        tax
        pla
.da     jsr Poke3
        ldx zA
        rts

; M1 at row A on (Y=2) or off (Y=0).  PAGE 1 on exit.
        subroutine
SetMark cmp #78
        bcs .m9
        sty zB
        cmp #64
        bcs .sky
        cmp #26
        bcc .near2
        bne .m1
        lda #27
.m1     clc                     ; far rows: bit 1 of the P1 motion byte
        adc #oHP1-$300
        tax
        jsr Peek3
        and #$FD
        ora zB
        jmp Poke3
.near2  and #$FE
        tax
        PAGE 0
        lda zB
        sta GW+gC0E,x
        PAGE 1
.m9     rts
.sky    sbc #64
        cpy #0
        bne .m3
        lda #255
.m3     sta zBallSk
        rts

; height A.Y at the ball's depth -> X = row 0-77, or 255
        subroutine
RowOf   sta zA
        sec
        lda #100                ; h = 100 - y
        sty zN
        sbc zN
        tay
        lda #0
        sbc zA
        jsr LogSgn              ; A = exponent | sign, Y = fraction
        sta zB
        and #$7F
        sta zA
        tya
        clc
        adc #<LOG548
        tay
        lda zA
        adc #>LOG548
        sta zA
        tya
        sec
        sbc zLZ
        tay
        lda zA
        sbc zLZ+1
        tax
        tya
        jsr Exp16               ; half scanlines below the horizon
        lda zN+1
        bne .off
        lda zN
        bit zB
        bmi .above
        cmp #Y2BOT+1
        bcs .off
        eor #$FF
        sec
        adc #Y2BOT              ; (231 - v) / 4
        jmp .r4
.above  cmp #80
        bcs .off
        adc #Y2BOT
        ror
        lsr
        tax
        rts
.r4     lsr
        lsr
        tax
        rts
.off    ldx #255
        rts
LOG548  = $0919

; aiming mark: where a full shot would come down, if nothing interferes
        subroutine
Mark    PAGE 1
        jsr Yield
        jsr Tee
        lda #0
        sta zLZ
        sta zLZ+1
        ldx zClub
        lda ClubD,x
        cpx #13
        bne .k1
        ldx HUDR+gPutt
        lda PuttD,x
.k1     jsr Add8
        ldy zLZ
        lda zLZ+1
        ldx #6
        jsr Dist
        jsr Yield
        lda zAim
        jsr MulVz               ; x = distance * aim / 64
        asl zQ
        rol zQ+1
        rol zW
        asl zQ
        rol zQ+1
        rol zW
        lda zQ+1
        sta bP+1
        lda zW
        sta bP+2
        clc
        lda bV+7
        adc #VIEWZ0
        sta bP+7
        lda bV+8
        adc #0
        sta bP+8
        jsr Ground
        jsr Yield
        lda zQ
        sta bP+4
        lda zQ+1
        sta bP+5
        inc bSt                 ; no shadow
        jmp Show
        include "holes3.inc"
        BANKEND 3
