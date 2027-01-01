; ========================================================================
;  BANK 4 : THE COURSE, AND SETTING UP A VIEW OF IT
;  Each hole is a list of circles (sand, green, water) and a chain of
;  fairway control circles that is subdivided on the fly.
;  World unit = 1/16 yard.  x right, z from tee towards green.
; ========================================================================
        BANKORG 4
BK_SetupView = 4
BK_CalcDist = 4
BK_Commit = 4

        seg.u ZP
        org WORK
zNx     ds 2                    ; = zN, the log operand
vBX     ds 2                    ; ball, world
vBZ     ds 2
vDX     ds 2                    ; vector being rotated
vDZ     ds 2
vX      ds 2                    ; result
vZ      ds 2
vM      ds 2
vB      ds 1
vP      ds 2
vS      ds 1
        if zNx != zN
        echo "zN moved"
        err
        endif
vR      ds 1                    ; radius, half yards
vTy     ds 1                    ; type * 32
vN      ds 1                    ; items left in this list
vIdx    ds 1                    ; next circle slot
vPos    ds 1                    ; read position in the hole record
vC      ds 6                    ; fairway chain: x, z, r as 8.8
vD      ds 6                    ; steps
vSub    ds 1
vT      ds 2
        if . > STACKLO
        echo "course workspace overflow"
        err
        endif
        seg CODE
HREC    = GR+cFREE3             ; the packed hole, copied to RAM page 3
hPINX   = 0
hPINZ   = 1
hPAR    = 2                     ; par-3 (bits 0-1), sky (2-3)
hCNT1   = 3                     ; sand | water
hCNT2   = 4                     ; greens | fairway controls
hTILT   = 5                     ; ground tilt: tee shot | later shots
hSLOPE  = 6                     ; green slope: direction | strength
hDATA   = 7

; ball of player zPlr, and the vector from there to the pin
        subroutine
GetBall PAGE 1
        lda zPlr
        asl
        asl
        tax
        ldy #0
.cp     lda HUDR+gBall,x
        sta vBX,y
        inx
        iny
        cpy #4
        bne .cp
        PAGE 3
        jmp PinVec

; distance from player zPlr's ball to the pin -> gDist (1/16 yards)
        subroutine
CalcDist
        jsr GetBall
        jsr FindAngle
        PAGE 1
        lda vZ
        sta HUDW+gDist
        lda vZ+1
        sta HUDW+gDist+1
        PAGE 3
        rts

; ---- view from the current ball, heading for the pin ---------------------
        subroutine
SetupView
        jsr CalcDist
        ; zoom from the distance still to go
        ldx #0
        lda vZ
        sta vT
        lda vZ+1
        sta vT+1
.zl     cmp #>[100*16]          ; 100 yards
        bcc .zm
        bne .zd
        lda vT
        cmp #<[100*16]
        bcs .zd
.zm     inx
        cpx #7
        beq .zd
        asl vT
        rol vT+1
        lda vT+1
        bpl .zl
.zd     stx zZoom
        jsr Scale
        lda vX
        sta zPinX
        lda vX+1
        sta zPinX+1
        lda vZ
        sta zPinZ
        lda vZ+1
        sta zPinZ+1
        ; tilt: tee shot and the rest differ, flat near the green
        lda HREC+hTILT
        ldx vBZ+1
        beq .ti                 ; less than 16 yards from the tee
        asl
        asl
        asl
        asl
.ti     and #$F0
        ldx zZoom
        cpx #2
        bcc .tj
        lda #0
.tj     cmp #$80                ; / 8
        ror
        cmp #$80
        ror
        cmp #$80
        ror
        sta zTilt
        ; wind and green slope in view space
        PAGE 1
        lda HUDR+gWind+1
        sta vT
        lda HUDR+gWind
        ldx #gWX-gWX
        jsr Comp
        sta HUDW+gWArr
        jsr Yield
        PAGE 3
        lda HREC+hSLOPE
        and #15
        sta vT
        PAGEX 1
        sta HUDW+gSStr
        PAGEX 3
        asl
        asl
        adc vT
        asl
        asl                     ; strength * 20
        sta vT
        lda HREC+hSLOPE
        and #$F0
        pha
        PAGE 1
        pla
        ldx #gSX-gWX
        jsr Comp
        sta HUDW+gSArr
        PAGE 3
        ; circles
        lda #0
        sta vIdx
        lda #hDATA
        sta vPos
        lda HREC+hCNT1
        lsr
        lsr
        lsr
        lsr
        ldx #4*32
        jsr List                ; sand first
        lda RPAGE0+2
        lda vIdx
        sta GW+cFREE2+3
        lda RPAGE0+3
        lda HREC+hCNT2
        lsr
        lsr
        lsr
        lsr
        ldx #2*32
        jsr List
        lda HREC+hCNT1
        and #15
        ldx #3*32
        jsr List
        jsr Fairway
        ldx vIdx
        dex
        stx zNC
        rts

; vector of direction A and size vT -> signed x, z at gWX+X; A = arrow 0-7
        subroutine
Comp    sec
        sbc zAng
        sta vS
        jsr .one                ; sine: to the right
        sta HUDW+gWX,x
        lda vS
        clc
        adc #64
        jsr .one                ; cosine: away
        sta HUDW+gWZ,x
        lda vS
        clc
        adc #16
        lsr
        lsr
        lsr
        lsr
        lsr
        rts
.one    sta vB
        stx vN
        jsr AbsSin
        sta vT+1
        lda #0
        ldx #8
.o1     lsr vT+1                ; vT * |sin| / 256
        bcc .o2
        clc
        adc vT
.o2     ror
        dex
        bne .o1
        adc #0                  ; round
        ldx vN
        bit vB
        bpl .o3
        eor #$FF
        clc
        adc #1
.o3     rts

; ---- the ball has come to rest: view -> world, out of bounds? -------------
        subroutine
Commit  lda bP+1
        ldx bP+2
        ldy bP+7
        pha
        lda bP+8
        sta vDZ+1
        sty vDZ
        pla
        sta vDX
        stx vDX+1
        sec
        lda vDZ
        sbc #VIEWZ0
        sta vDZ
        bcs .c0
        dec vDZ+1
.c0     ldx zZoom               ; * 2^(3-zoom)
.c1     cpx #3
        beq .c4
        bcs .c2
        asl vDX
        rol vDX+1
        asl vDZ
        rol vDZ+1
        inx
        bne .c1
.c2     lda vDX+1
        cmp #$80
        ror vDX+1
        ror vDX
        lda vDZ+1
        cmp #$80
        ror vDZ+1
        ror vDZ
        dex
        bne .c1
.c4     sec                     ; turn back to world axes
        lda #0
        sbc zAng
        sta zAng
        jsr Yield
        jsr SinCos
        jsr Rotate
        jsr Yield
        PAGE 1
        lda zPlr
        asl
        asl
        tay
        ldx #0
.c5     clc
        lda vX,x
        adc HUDR+gBall,y
        sta HUDW+gBall,y
        sta vBX,x
        lda vX+1,x
        adc HUDR+gBall+1,y
        sta HUDW+gBall+1,y
        sta vBX+1,x
        iny
        iny
        inx
        inx
        cpx #4
        bne .c5
        ; out of bounds: more than 60 yards from every feature of the hole
        PAGE 3
        ldx #2                  ; ball in 2-yard units (signed bytes)
.b1     lda vBX+1,x
        sta vT+1
        lda vBX,x
        ldy #3
.b2     asl
        rol vT+1
        dey
        bne .b2
        lda vT+1
        sta vDX,x
        dex
        dex
        bpl .b1
        lda HREC+hCNT1          ; number of circles of all kinds
        jsr .sum
        sta vN
        lda HREC+hCNT2
        jsr .sum
        clc
        adc vN
        sta vN
        lda #0                  ; the tee counts too
        sta vC
        sta vC+2
        sta vR
        ldy #hDATA
.b3     sec
        lda vDX
        sbc vC
        jsr .far
        bcs .b4
        sec
        lda vDZ
        sbc vC+2
        bcs .b5                 ; (z is unsigned)
        eor #$FF
        adc #1
.b5     sec
        sbc vR
        bcc .in
        cmp #30
        bcc .in
.b4     dec vN
        bmi .out
        lda HREC,y
        sta vC
        lda HREC+1,y
        sta vC+2
        lda HREC+2,y
        lsr                     ; half yards -> 2-yard units (controls carry
        lsr                     ; two more bits: too generous, harmless)
        cmp #24
        bcc .b6
        lsr
        lsr
.b6     sta vR
        iny
        iny
        iny
        bne .b3
.in     lda #0
        beq .ret
.out    lda #1
.ret    sta zLn
        rts
.sum    pha
        lsr
        lsr
        lsr
        lsr
        sta vT
        pla
        and #15
        clc
        adc vT
        rts
.far    bpl .f1                 ; |A| - r >= 30 ?
        eor #$FF
        clc
        adc #1
.f1     sec
        sbc vR
        bcc .f2
        cmp #30
        rts
.f2     clc
        rts

; list of A circles of type X
        subroutine
List    stx vTy
        sta vN
        cmp #0
        beq .lx
.ln     ldy vPos
        lda HREC,y
        sta vC+1
        iny
        lda HREC,y
        sta vC+3
        iny
        lda HREC,y
        sta vR
        iny
        sty vPos
        lda #0
        sta vC
        sta vC+2
        jsr AddCirc
        jsr Yield
        dec vN
        bne .ln
.lx     rts

; chain of fairway controls, each followed by 1/2/4/8 interpolated circles
        subroutine
Fairway ldy #hCNT2
        lda HREC,y
        and #15
        sta vN
        lda #1*32
        sta vTy
.fc     ldy vPos
        ldx #0
.f1     lda HREC,y            ; current control
        sta vC+1,x
        lda #0
        sta vC,x
        iny
        inx
        inx
        cpx #6
        bne .f1
        lda vC+5
        and #3
        sta vSub                ; log2 of the number of steps
        lda vC+5
        lsr
        lsr
        sta vC+5
        dec vN
        beq .last
        ldx #0
.f2     lda HREC,y            ; difference to the next control
        cpx #4
        bne .f3
        lsr
        lsr
.f3     sec
        sbc vC+1,x
        sta vD+1,x
        lda #0
        sta vD,x
        cpx #2                  ; z always increases, others are signed
        beq .f5
        lda vD+1,x
.f4     cmp #$80
.f6     php
        ldy vSub
        beq .f9
.f7     plp
        php
        ror vD+1,x
        ror vD,x
        dey
        bne .f7
.f9     plp
        jmp .f8
.f5     clc
        bcc .f6
.f8     ldy vPos                ; next byte of the next control
        iny
        iny
        iny
        cpx #0
        beq .fa
        iny
        cpx #2
        beq .fa
        iny
.fa     iny
        inx
        inx
        cpx #6
        bne .f2
        lda #1
        ldx vSub
        beq .fs
.fp     asl
        dex
        bne .fp
.fs     sta vSub
.fl     lda vC+5
        sta vR
        jsr AddCirc
        ldx #0
.fi     clc
        lda vC,x
        adc vD,x
        sta vC,x
        lda vC+1,x
        adc vD+1,x
        sta vC+1,x
        inx
        inx
        cpx #6
        bne .fi
        dec vSub
        bne .fl
        lda vPos
        clc
        adc #3
        sta vPos
        jmp .fc
.last   lda vC+5
        sta vR
        ; fall through

; ---- world circle (vC x, vC+2 z, vR, vTy) into view space ----------------
        subroutine
AddCirc jsr Yield
        ; x is signed, z unsigned; 8.8 in 2-yard units, /8 = 1/16 yards
        lda vC+1
        sta vDX+1
        lda vC
        ldx #3
.a1     lsr vDX+1
        ror
        dex
        bne .a1
        sta vDX
        bit vC+1
        bpl .a2
        lda vDX+1
        ora #$E0
        sta vDX+1
.a2     lda vC+3
        sta vDZ+1
        lda vC+2
        ldx #3
.a3     lsr vDZ+1
        ror
        dex
        bne .a3
        sta vDZ
        jsr RelBall
        jsr Rotate
        jsr Scale
        bcc .in
        rts
.in     lda vR                  ; radius in view units = r << zoom
        sta vT
        lda #0
        sta vT+1
        ldx zZoom
        beq .a5
.a4     asl vT
        rol vT+1
        dex
        bne .a4
.a5     lda RPAGE0+2
        clc                     ; far side
        lda vZ
        adc vT
        sta vP
        lda vZ+1
        adc vT+1
        bmi .skip
        beq .skip0              ; entirely behind the lowest scanline
.a6     jsr Side
        bcc .skip               ; never on the screen
        jsr Div8
        adc #1
        bcc .a7
        lda #255
.a7     ldx vIdx
        sta GW+cZHI,x
        sec                     ; near side
        lda vZ
        sbc vT
        sta vP
        lda vZ+1
        sbc vT+1
        bpl .a8
        lda #0
        sta vP
.a8     jsr Div8
        cmp #200
        bcs .skip
        sta GW+cZLO,x
        lda vZ
        sta GW+cCZL,x
        lda vZ+1
        and #$1F
        ora vTy
        sta GW+cCZH,x
        lda RPAGE0+3
        jsr Yield
        lda vR
        sta zNx
        lda #0
        sta zNx+1
        jsr Log16
        sta vT
        txa
        clc
        adc zZoom
        ldx vIdx
        sta GW+cRH,x
        lda vT
        sta GW+cRL,x
        lda vX+1
        ldy vX
        jsr LogSgn
        ldx vIdx
        sta GW+cCXH,x
        tya
        sta GW+cCXL,x
        cpx #MAXC-1
        bcs .skip
        inc vIdx
.skip   lda RPAGE0+3
        rts
.skip0  lda vP
        cmp #220
        lda #0
        bcs .a6
        bcc .skip

; carry clear = circle too far to one side.  The screen shows |x| < 0.57 z, so
; |x| > z + 2r is never seen.  A = high byte of z + r (kept), vT+1 = of r
        subroutine
Side    tax
        lda vX+1
        bpl .s1
        eor #$FF
.s1     sta vDX
        txa
        sec                     ; (rounded to the safe side)
        adc vT+1
        cmp vDX
        txa
        rts

; A.vP / 8 -> A (saturates at 255), carry clear
        subroutine
Div8    cmp #8
        bcs .dm
        lsr
        ror vP
        lsr
        ror vP
        lsr
        ror vP
        lda vP
        clc
        rts
.dm     lda #255
        clc
        rts

; ---- vector from ball to pin --------------------------------------------
        subroutine
PinVec  ldy #hPINX
        lda HREC,y            ; yards, signed: * 16
        sta vDX
        ldx #0
        cmp #$80
        bcc .p0
        dex
.p0     stx vDX+1
        ldy #hPINZ
        lda HREC,y            ; 2 yards: * 32
        sta vDZ
        lda #0
        sta vDZ+1
        ldx #4
.p1     asl vDX
        rol vDX+1
        asl vDZ
        rol vDZ+1
        dex
        bne .p1
        asl vDZ
        rol vDZ+1
        subroutine
RelBall sec
        lda vDX
        sbc vBX
        sta vDX
        lda vDX+1
        sbc vBX+1
        sta vDX+1
        sec
        lda vDZ
        sbc vBZ
        sta vDZ
        lda vDZ+1
        sbc vBZ+1
        sta vDZ+1
        rts

; ---- heading of vDX,vDZ -> zAng -------------------------------------------
        subroutine
FindAngle
        lda #192                ; search -90..+90 degrees, or the far side
        bit vDZ+1
        bpl .a0
        lda #64
.a0     sta zAng
        lda #64
        sta vSub
.fa     lda zAng
        pha
        clc
        adc vSub
        sta zAng
        jsr SinCos
        jsr Rotate
        jsr Yield
        pla
        bit vX+1
        bpl .keep               ; still to the right: take the step
        sta zAng
.keep   lsr vSub
        bne .fa
        jsr SinCos
        jsr Rotate
        lda vZ                  ; round to the nearer heading: x > z/80 ?
        asl
        lda vZ+1
        rol
        sta vT                  ; z / 128
        lda vX+1
        bne .up
        lda vX
        sec
        sbc vT
        bcc .ok
        cmp vT
        bcc .ok
.up     inc zAng
.ok     rts

; |sin|, |cos| of zAng
        subroutine
SinCos  lda zAng
        jsr AbsSin
        sta zSin
        lda zAng
        clc
        adc #64
        jsr AbsSin
        sta zCos
        rts
        subroutine
AbsSin  and #127
        cmp #65
        bcc .q1
        eor #127
        adc #0                  ; 128 - a
.q1     tax
        lda SinT,x
        rts

; ---- rotate world -> view: x = dx cos - dz sin, z = dx sin + dz cos -------
        subroutine
Rotate  ldx #vDX
        lda zCos
        ldy #1
        jsr Mul
        lda vP
        sta vX
        lda vP+1
        sta vX+1
        ldx #vDZ
        lda zSin
        ldy #0
        jsr Mul
        sec
        lda vX
        sbc vP
        sta vX
        lda vX+1
        sbc vP+1
        sta vX+1
        ldx #vDX
        lda zSin
        ldy #0
        jsr Mul
        lda vP
        sta vZ
        lda vP+1
        sta vZ+1
        ldx #vDZ
        lda zCos
        ldy #1
        jsr Mul
        clc
        lda vZ
        adc vP
        sta vZ
        lda vZ+1
        adc vP+1
        sta vZ+1
        rts

; ---- signed (zp,X) * A/255 -> vP.  Y = 1: factor has cos's sign, 0: sin's --
        subroutine
Mul     sta vB
        lda zAng
        cpy #0
        beq .m0
        clc
        adc #64
.m0     eor 1,x
        sta vS                  ; bit 7 = sign of the product
        lda 0,x
        sta vM
        lda 1,x
        sta vM+1
        bpl .m1
        sec
        lda #0
        sbc vM
        sta vM
        lda #0
        sbc vM+1
        sta vM+1
.m1     jsr Yield
        lda #0
        sta vP+1
        ldx #8
.m2     lsr vB
        bcc .m3
        clc
        adc vM
        tay
        lda vP+1
        adc vM+1
        sta vP+1
        tya
.m3     ror vP+1
        ror
        dex
        bne .m2
        clc                     ; *257/256: makes 255 exactly 1.0
        adc vP+1
        sta vP
        bcc .m4
        inc vP+1
.m4     bit vS
        bpl .m5
        sec
        lda #0
        sbc vP
        sta vP
        lda #0
        sbc vP+1
        sta vP+1
.m5     rts

; ---- 1/16 yards -> view units (z measured from the camera) ----------------
; carry set = out of range
        subroutine
Scale   ldx zZoom
        cpx #3
        beq .s9
        bcs .s3
.s1     lda vX+1                ; zoomed out: shift right
        cmp #$80
        ror vX+1
        ror vX
        lda vZ+1
        cmp #$80
        ror vZ+1
        ror vZ
        inx
        cpx #3
        bne .s1
        beq .s9
.s3     asl vX                  ; zoomed in: shift left, watch for overflow
        rol vX+1
        bcs .s4
        bmi .sb
        bpl .s5
.s4     bpl .sb
.s5     asl vZ
        rol vZ+1
        bcs .s6
        bmi .sb
        bpl .s7
.s6     bpl .sb
.s7     dex
        cpx #3
        bne .s3
.s9     clc
        lda vZ
        adc #<VIEWZ0
        sta vZ
        bcc .sa
        inc vZ+1
.sa     clc
        rts
.sb     sec
        rts
VIEWZ0  = 247

SinT    incbin "sin.bin"
        include "holes4.inc"
        BANKEND 4
