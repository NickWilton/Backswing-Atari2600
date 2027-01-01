; ========================================================================
;  BANK 2 : THE GOLFER
;  16 poses of 24 upper-body lines, 4 sets of legs, one club per pose.
;  A pose is unpacked into RAM page 0, where the kernel reads it.
; ========================================================================
        BANKORG 2
BK_Pose    = 2
BK_SwingOn = 2
gPtr    = zVec                  ; (free once a far call has arrived)

; show pose zPose
        subroutine
Pose    PAGE 0
        ldy zPose
        lda LegsOf,y
        cmp GR+gLegs
        beq .up
        sta GW+gLegs
        tax
        lda LegsLo,x
        sta gPtr
        lda LegsHi,x
        sta gPtr+1
        ldy #55
        ldx #gG1B+13
.l1     jsr Yield
        lda #14
        sta zHudT
.l2     lda (gPtr),y
        sta GW,x
        dex
        dey
        dec zHudT
        bne .l2
        txa
        sec
        sbc #12                 ; previous block of 26
        tax
        tya
        bpl .l1
        jsr Yield               ; (block + colours do not fit in one slice)
        ldy #56
        ldx #1
        lda #63
        jsr Cols
        jsr Yield
.up     ldy zPose
        lda PoseLo,y
        sta gPtr
        lda PoseHi,y
        sta gPtr+1
        ldy #47
        ldx #gG1B+25
.u1     jsr Yield
        lda #12
        sta zHudT
.u2     lda (gPtr),y
        sta GW,x
        dex
        dey
        dec zHudT
        bne .u2
        txa
        sec
        sbc #14
        tax
        tya
        bpl .u1
        jsr Yield
        ldy #48
        ldx #15
        lda #54
        jsr Cols
        jsr Yield
        ; club
        lda (gPtr),y            ; Y = 54: entry motion | width
        and #$F0
        sta zClubHM
        lda (gPtr),y
        asl
        asl
        asl
        asl
        sta zNusG0
        iny
        lda (gPtr),y
        sta zHudT               ; first row
        iny
        lda (gPtr),y
        sta zHudT+1             ; last row + 1
        iny
        ldx #0
.c1     lda (gPtr),y
        asl
        asl
        asl
        asl
        jsr .row
        lda (gPtr),y
        and #$F0
        jsr .row
        iny
        txa
        and #7
        bne .c2
        jsr YieldH
.c2     cpx #26
        bne .c1
        rts
YieldH  lda zHudT               ; (the picture uses these two)
        pha
        lda zHudT+1
        pha
        jsr Yield
        pla
        sta zHudT+1
        pla
        sta zHudT
        rts
.row    cpx zHudT
        bcc .r1
        cpx zHudT+1
        bcs .r1
        ora #2
.r1     sta GW+gHMC,x
        inx
        rts

; colour pairs from Y up to A-1, into odd rows from X
        subroutine
Cols    sta zHudT
.k1     lda (gPtr),y
        pha
        lsr
        lsr
        lsr
        lsr
        jsr .get
        sta GW+gC0E,x
        pla
        and #15
        clc
        adc #6                  ; the front is in the sun
        jsr .get
        sta GW+gC1,x
        inx
        inx
        iny
        cpy zHudT
        bne .k1
        rts
.get    sty zHudT+1
        ldy zPlr
        beq .g1
        clc
        adc #12
.g1     tay
        lda Outfit,y
        ldy zHudT+1
        rts
;               hat        skin     shirt    pants     shoes   nothing
Outfit  .byte cWHITE-2,  cSKIN-2, cRED,    cLGREY,   cLGREY,  cWHITE-2  ; back
        .byte cWHITE,    cSKIN,   cRED2,   cWHITE-2, cWHITE,  cWHITE    ; front
        .byte cGOLD-2,   cSKIN-2, cBLUE,   cLGREY,   cLGREY,  cWHITE-2
        .byte cGOLD+2,   cSKIN,   cBLUE2,  cWHITE-2, cWHITE,  cWHITE

; called once a frame after the strike: finish the swing
        subroutine
SwingOn PAGE 0
        ldx GR+gSwT
        dex
        stx GW+gSwT
        bne .s9
        ldx zPose
        lda NextP,x
        beq .s9
        cmp #11
        bne .s1
        ldy zClub
        cpy #13
        bne .s1
        lda #15
.s1     sta zPose
        tax
        lda HoldP,x
        sta GW+gSwT
        jmp Pose
.s9     rts
NextP   .byte 0,0,0,0,0,0,0,0,0,10,11,12,13,14,0,0
HoldP   .byte 0,0,0,0,0,0,0,0,0,2,3,4,5,6,0,0

        include "golfer.inc"
        include "holes2.inc"
        BANKEND 2
