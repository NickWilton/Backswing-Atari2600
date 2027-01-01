; ========================================================================
;  BANK 0 (continued) : ALL TEXT - credits, head-up display, scorecard
; ========================================================================
BK_SayT    = 0
BK_Credits = 0
BK_Card    = 0
BK_ScoreCd = 0
BK_Result  = 0
BK_Yards   = 0
BK_Hud     = 0
        seg.u ZP
        org WORK
tX      ds 1                    ; text position 0-35
tP      ds 2
tN      ds 2
tM      ds 1
        seg CODE
; --- text ----------------------------------------------------------------
        subroutine
PutS    tax                     ; string A at tX.  PAGE 3
        lda #<Strs
        sta tP
        lda #>Strs
        sta tP+1
        ldy #0
        cpx #0
        beq .p1
.p0     lda (tP),y              ; skip X strings (the last letter has bit 7)
        inc tP
        bne .p2
        inc tP+1
.p2     asl
        bcc .p0
        jsr Yield
        dex
        bne .p0
.p1     lda (tP),y
        pha
        and #$7F
        jsr PutC
        iny
        pla
        bpl .p1
        rts
        subroutine
PutC    ldx tX
        sta GW+gTxt,x
        inc tX
        jmp Yield               ; (keeps X)
        subroutine
Put3    ldx #10                 ; tN (0-999), three places, leading blanks
.q1     lda tN
        sec
        sbc #100
        tay
        lda tN+1
        sbc #0
        bcc .q2
        sta tN+1
        sty tN
        cpx #10
        bne .q3
        ldx #0
.q3     inx
        bne .q1
.q2     txa
        jsr PutC
        lda tN
        cpx #10                 ; (PutC leaves the position in X)
        subroutine
Put2    ldy #0                  ; A = 0-99
.q4     cmp #10
        bcc .q5
        sbc #10
        iny
        bne .q4
.q5     pha
        tya
        bne .q6
        ldx tX                  ; blank a leading zero unless a digit precedes
        beq .q7
        lda GR+gTxt-1,x
        cmp #10
        lda #0
        bcc .q6
.q7     lda #10
.q6     jsr PutC
        pla
        jmp PutC

        subroutine
Tg1     PAGE 1
        rts
        subroutine
Tg3     PAGE 3
        rts

        subroutine
Clear   jsr Tg3
        ldx #35
        lda #10
.c1     sta GW+gTxt,x
        dex
        bpl .c1
        inx
        stx tX
        rts
; text colours: A = top row
        subroutine
Cols3   pha
        jsr Tg1
        pla
        sta HUDW+gHC+2
        lda #cWHITE
        sta HUDW+gHC+1
        lda #cTEXT
        sta HUDW+gHC
        rts
        subroutine
Draw    ldx zPlr
        lda PCol,x
        jsr Cols3
        CALL DrawTxt
        rts
PCol    .byte cGOLD, cPINK

        subroutine
Credits jsr Tg1
        lda HUDR+gPage
        pha
        jsr Clear
        pla
        cmp #3
        beq .opt
        sta tM
        asl
        adc tM
        tay
        ldx #2
.k1     lda CredT,y
        sta tN
        tya
        pha
        txa
        pha
        ldy RowX,x
        sty tX
        lda tN
        jsr PutS
        pla
        tax
        pla
        tay
        iny
        dex
        bpl .k1
        jmp Draw
.opt    lda #sSTART
        jsr PutS
        lda #12
        sta tX
        jsr Tg1
        lda HUDR+gRound
        pha
        lda HUDR+gNPl
        pha
        jsr Tg3
        pla
        clc
        adc #sONE
        jsr PutS
        lda #24
        sta tX
        pla
        clc
        adc #sH18
        jsr PutS
        jmp Draw
RowX    .byte 24,12,0
CredT   .byte sC1,sC2,sC3, sBLANK,sC4,sBLANK, sC5,sC6,sC7

; message tM on the middle row
        subroutine
SayT    lda tM
        pha
        jsr Clear
        lda #12
        sta tX
        pla
        jsr PutS
        jmp Draw

        subroutine
Card    jsr Clear
        lda #sHOLE
        jsr PutS
        ldx zHole
        inx
        txa
        jsr Put2
        jsr Tg1
        lda HUDR+gPar
        pha
        lda HUDR+gNPl
        pha
        ldx zPlr
        lda HUDR+gStrk,x
        pha
        jsr Tg3
        lda #sPAR
        jsr PutS
        lda #24
        sta tX
        lda #sSH
        jsr PutS
        pla
        clc
        adc #1
        jsr Put2
        pla
        beq .a3
        lda #12
        sta tX
        lda #sPLAYER
        jsr PutS
        ldx zPlr
        inx
        txa
        jsr PutC
.a3     lda #11
        sta tX
        pla
        jsr PutC
        jmp Draw

; the nine that hole tM belongs to: par and scores
        subroutine
ScoreCd lda tM
        cmp #9
        lda #0
        bcc .s0
        lda #9
.s0     sta tM
        jsr Clear
        ldy tM
        jsr .row
        lda tM
        clc
        adc #18
        tay
        jsr .row
        jsr Tg1
        ldx HUDR+gNPl
        jsr Tg3                 ; (not PAGEX: Yield must come back to page 3)
        txa
        beq .tot
        lda tM
        clc
        adc #36
        tay
        jsr .row
        jmp Draw
.tot    jsr ToPar0
        jmp Draw
.row    lda #0                  ; 9 digits and their sum
        sta tN
        ldx #9
.s1     stx tN+1
        jsr .get
        sta tP
        clc
        adc tN
        sta tN
        lda tP
        bne .s3
        lda #10                 ; not played yet
        bne .s4
.s3     cmp #10
        bcc .s4
        adc #0                  ; 10 and up as letters
.s4     jsr PutC
        iny
        ldx tN+1
        dex
        bne .s1
        stx tN+1
        jmp Put3
.get    cpy #18
        bcs .g1
        lda ParT,y
        rts
.g1     PAGEX 1
        lda HUDR+gScore-18,y
        PAGEX 3
        rts

        subroutine
ToPar0  ldx #0
        subroutine
ToPar   PAGEX 1                 ; total of player X against par
        lda HUDR+gTotal,x
        PAGEX 3
        pha
        lda #sPLAYER
        cpx #0
        beq .u0
        ldx #1
.u0     stx tM
        jsr PutS
        ldx tM
        inx
        txa
        jsr PutC
        inc tX
        pla
        bne .u1
        lda #15                 ; E = even
        jmp PutC
.u1     bmi .u2
        pha
        lda #38
        bne .u3
.u2     eor #$FF
        clc
        adc #1
        pha
        lda #37
.u3     jsr PutC
        pla
        cmp #10
        bcs .u4
        jmp PutC
.u4     jmp Put2

        subroutine
Result  jsr Clear
        lda #sFINAL
        jsr PutS
        inc tX
        jsr ToPar0
        lda #24
        sta tX
        jsr Tg1
        ldx HUDR+gNPl
        jsr Tg3
        txa
        beq .v1
        ldx #1
        jsr ToPar
.v1     jmp Draw

; distance to the pin in yards -> tN
        subroutine
Yards   jsr Tg1
        lda HUDR+gDist
        sta tN
        lda HUDR+gDist+1
        ldx #4
.y2     lsr
        ror tN
        dex
        bne .y2
        sta tN+1
        rts
ClubY   .byte 235,215,200,185,175,165,154,142,130,118,104,85,65

; --- the head-up display ---------------------------------------------------
        subroutine
Hud     jsr Clear
        ldx zHole
        inx
        txa
        jsr Put2                ; " 3 PAR4 382Y"
        lda #sPAR
        jsr PutS
        dec tX
        PAGEX 1
        lda HUDR+gPar
        PAGEX 3
        jsr PutC
        inc tX
        jsr Yards
        jsr Tg3
        lda zClub
        cmp #13
        php
        bne .h1
        jsr Feet
.h1     jsr Put3
        lda #35                 ; Y
        plp
        bne .h2
        lda #16                 ; F
.h2     jsr PutC
        ; club and what it does at full power
        ldx zClub
        lda ClubC,x
        cmp #10
        beq .h3
        jsr PutC
.h3     ldx zClub
        lda ClubS,x
        jsr PutS
        lda #20
        sta tX
        lda #0
        sta tN+1
        ldx zClub
        lda ClubY,x
        cpx #13
        bne .h4
        PAGEX 1
        ldx HUDR+gPutt
        PAGEX 3
        lda PuttF,x
.h4     sta tN
        jsr Put3
        lda #35
        ldx zClub
        cpx #13
        bne .h5
        lda #16
.h5     jsr PutC
        ; lie and wind, or the slope of the green
        ldx zLie
        lda LieS,x
        PAGEX 1
        cpx #tFWY
        bne .h6
        ldy zPlr
        ldx HUDR+gStrk,y
        bne .h6
        lda #sTEE
.h6     PAGEX 3
        jsr PutS
        lda #32
        sta tX
        PAGEX 1
        lda HUDR+gWArr
        ldx HUDR+gWind+1
        ldy zLie
        cpy #tGRN
        bne .h7
        lda HUDR+gSArr
        ldx HUDR+gSStr
.h7     PAGEX 3
        cpx #0
        beq .h8
        clc
        adc #42
        stx tN
        jsr PutC
        lda tN
        jsr Put2
.h8     jmp Draw
        subroutine
Feet    lda tN                  ; yards -> feet, with the fraction
        PAGEX 1
        lda HUDR+gDist
        sta tP
        lda HUDR+gDist+1
        sta tP+1
        PAGEX 3
        clc                     ; * 3 / 16
        lda tP
        adc tP
        sta tN
        lda tP+1
        adc tP+1
        sta tN+1
        clc
        lda tN
        adc tP
        sta tN
        lda tN+1
        adc tP+1
        ldx #4
.w1     lsr
        ror tN
        dex
        bne .w1
        sta tN+1
        rts
ClubC   .byte 10,3,5,3,4,5,6,7,8,9,26,17,29,10
ClubS   .byte sDRIVER,sWOOD,sWOOD,sIRON,sIRON,sIRON,sIRON,sIRON,sIRON,sIRON
        .byte sWEDGE,sWEDGE,sWEDGE,sPUTT
PuttF   .byte 6,12,24,48,96
LieS    .byte sROUGH,sFAIRWAY,sBRK,sWATER,sSAND

        include "pars.inc"
        include "strings.inc"
