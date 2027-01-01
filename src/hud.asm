; ========================================================================
;  BANK 5 : TEXT, HUD, SCORECARD AND SKY LINE
; ========================================================================
        BANKORG 5
BK_TreeRow = 5
BK_ColourRow = 5
BK_FileIv  = 5
BK_Classify = 5
BK_SurfPick = 5
BK_SetSky = 5
BK_DrawTxt = 5
BK_Picture = 5
BK_HudDraw = 5
; --- HUD -----------------------------------------------------------------
        subroutine
HudDraw lda RPAGE0+1
        ldx #3
.hpos   lda HudX,x
        cpx #2
        bcc .hp1
        lda HUDR+gMtr-2,x
.hp1    tay
        jsr PosObj
        cpy #134                ; two lines each, wherever the object goes
        bcs .hp2                ; (far right is in the second line already)
        sta WSYNC
.hp2    dex
        bpl .hpos
        sta WSYNC
        sta HMOVE
        ; meter: 6 lines
        lda #cGOLD
        sta COLUPF
        lda #cWHITE
        sta COLUP0
        lda #cRED
        sta COLUP1
        ldx #$10                ; 2-pixel missiles
        stx NUSIZ0
        stx NUSIZ1
        ldx #5
        lda HUDR+gMtr
        beq .mskip
        lda #2
.mskip  sta ENAM0
        sta ENAM1
        subroutine
MetLoop sta WSYNC
        lda HUDR+gMet           ; @4
        sta PF1                 ; @7
        lda HUDR+gMet+1         ; @11
        sta PF2                 ; @14
        lda HUDR+gMetC          ; @18
        sta COLUBK              ; @21
        ldy #4                  ; @23
.md     dey
        bne .md                 ; @42
        ldy HUDR+gMet+2         ; @46
        sty.w PF2               ; @50
        lda HUDR+gMet+3         ; @54
        sta PF1                 ; @57
        dex
        bpl MetLoop
        NOCROSS MetLoop
        inx                     ; 0
        sta WSYNC
        stx COLUBK
        stx PF1
        stx PF2
        stx ENAM0
        stx ENAM1
        ldx #3                  ; three close copies, delayed writes
        stx NUSIZ0
        stx NUSIZ1
        stx VDELP0
        stx VDELP1
        ldy #HUDH-1
        ldx #2
        subroutine
TxtRow  sta WSYNC               ; blank line between rows, new colour
        lda HUDR+gHC,x
        sta COLUP0
        sta COLUP1
        stx zHudT+1
        subroutine
TxtLoop sty zHudY
        sta WSYNC
        lda HUDR+gHUD,y         ; @4
        sta GRP0                ; @7
        lda HUDR+gHUD+24,y
        sta GRP1                ; @14
        lda HUDR+gHUD+48,y
        sta GRP0                ; @21
        lda HUDR+gHUD+72,y
        sta zHudT               ; @28
        ldx HUDR+gHUD+96,y      ; @32
        lda HUDR+gHUD+120,y
        tay                     ; @38
        lda.w zHudT             ; @42
        sta GRP1                ; @45
        stx GRP0                ; @48
        sty GRP1                ; @51
        sta GRP0                ; @54
        ldy zHudY               ; @57
        dey
        tya                     ; @63
        and #7
        eor #7
        bne TxtLoop             ; @68, next WSYNC ends @76
        NOCROSS TxtLoop
        sta WSYNC
        sta GRP0
        sta GRP1
        sta GRP0
        ldx zHudT+1
        dex
        bpl TxtRow
        lda #0
        sta VDELP0
        sta VDELP1
        rts
HudX    .byte 56,64
TreeCol .byte cTREE0,cTREE0,cTREE1,cTREE1,cTREE2,cTREE2
EdgeT   .byte 10,9,10,8,8,7,6
HillT   .byte 5,6,8,9,9,8,10,11,9,7,6,5,4,4,5,7,8,8,7,6,4,3,3,4,6,7,9,10,8,6,5,4
        .byte 3,4,6,8,9,7,5,4,5,7,9,11,12,10,9,7,6,6,5,3,2,3,5,6,8,7,6,8,9,7,6,5

; --- draw one picture ----------------------------------------------------
        subroutine
Picture
        lda RPAGE0
        ldx #0
        stx GRP0
        stx GRP1
        stx PF0
        stx PF1
        stx PF2
        stx NUSIZ1
        stx ENAM0
        stx ENABL
        lda #$31                ; reflect, 8-pixel ball
        sta CTRLPF
        lda #$30                ; 8-pixel missile 0
        sta NUSIZ0
        lda #cWHITE
        sta COLUP1
        ldx #13
        ldy GR+gSkyY,x
        sta WSYNC
        stx VBLANK              ; (bit 1 of 13 is clear)
        subroutine
SkyLoop sta WSYNC
        sta HMOVE               ; @3   (the comb on every line keeps the edge straight)
        lda GR+gSKY,x
        sta COLUBK              ; @10
        lda SkL0,y
        sta PF0                 ; @17
        lda SkL1,y
        sta PF1                 ; @24
        lda SkL2,y
        sta PF2                 ; @31
        lda SkR0,y
        sta PF0                 ; @38
        lda SkR2,y              ; @42
        cpx #0                  ; @44
        nop                     ; @46
        sta.w PF2               ; @50
        lda SkR1,y
        sta PF1                 ; @57
        lda #0
        cpx zBallSk
        bne .nob
        lda #2
.nob    sta ENAM1               ; @69
        sta WSYNC
        sta HMOVE
        lda GR+gSkyC,x
        sta COLUPF              ; @10
        lda SkL0,y
        sta PF0                 ; @17
        lda SkL1,y
        sta PF1                 ; @24
        lda SkL2,y
        sta PF2                 ; @31
        lda SkR0,y
        sta PF0                 ; @38
        lda SkR2,y              ; @42
        cpx #0
        nop
        sta.w PF2               ; @50
        lda SkR1,y
        sta PF1                 ; @57
        dex
        bmi .end
        ldy GR+gSkyY,x          ; @65
        jmp SkyLoop             ; @68
.end    sta WSYNC
        sta HMOVE
        lda #0
        sta PF0                 ; @8
        sta PF1                 ; @11
        sta PF2                 ; @14
        lda #cSKYH
        sta COLUBK              ; @19
        lda #2
        sta ENAM0               ; hidden in the comb at this point
        sta ENABL               ; @27
        ldy #63                 ; @29
        ldx #7                  ; @31
.dly    dex
        bne .dly                ; @65
        nop
        jmp FarGo               ; @70, +4 for the bank switch


; fill the sky tables for pattern zSky: 0 = logo, 1-3 = clouds
        subroutine
SetSky  PAGE 1
        lda HUDR+gSky
        sta zHudT
        PAGE 0
        ldx #13
.s1     lda SkyT,x
        sta GW+gSKY,x
        ldy #20                 ; blank row
        lda zHudT
        bne .cl
        txa                     ; logo: rows 2-11, each row twice
        sec
        sbc #2
        bcc .s2
        cmp #10
        bcs .s2
        lsr
        tay
        lda LogoC,y
        bne .s3
.cl     txa
        sec
        sbc #6                  ; clouds: rows 6-10
        bcc .s2
        cmp #5
        bcs .s2
        ldy zHudT
.c1     adc #5
        dey
        bne .c1
        tay
.s2     lda #cCLOUD
.s3     sta GW+gSkyC,x
        tya
        sta GW+gSkyY,x
        dex
        bpl .s1
        rts
SkyT    .byte cSKYH,cSKY+$E,cSKY+$E,cSKY+$C,cSKY+$C,cSKY+$A,cSKY+$A,cSKY+8,cSKY+8,cSKY+6,cSKY+6,cSKY+4,cSKY+4,cSKY+2
LogoC   .byte cGOLD-4,cGOLD,cGOLD+2,cGOLD+4,cWHITE
        include "sky.inc"

; ------------------------------------------------------------------------
; Text: 3 x 12 character codes in RAM page 3 -> bitmap in page 1
; ------------------------------------------------------------------------
        seg.u ZP
        org WORK
tCh     ds 1                    ; character index 0-35
tCol    ds 1                    ; destination offset
tA      ds 2                    ; left glyph, right glyph
tB      ds 2
tK      ds 1
        seg CODE
        subroutine
DrawTxt lda #0
        sta tCh
.cell   jsr Yield
        PAGE 3
        ldx tCh
        ldy GR+gTxt,x
        lda FontLo,y
        sta tA
        lda FontHi,y
        sta tA+1
        ldy GR+gTxt+1,x
        lda FontLo,y
        sta tB
        lda FontHi,y
        sta tB+1
        PAGE 1
        jsr Yield
        lda tCh                 ; row = index / 12, column = rest / 2
        ldy #16
.r1     cmp #12
        bcc .r2
        sbc #12
        pha
        tya
        sec
        sbc #8
        tay
        pla
        bcs .r1
.r2     sty tCol                ; column * 24 = (rest / 2) * 24
        asl
        asl
        sta tK
        asl
        adc tK
        adc tCol
        tax
        inx                     ; bottom line of the cell stays blank
        ldy #6
.ln     lda tA                  ; low 3 bits of each glyph, bottom row first
        asl
        asl
        asl
        asl
        asl
        sta tK
        lda tB
        and #7
        asl
        ora tK
        sta HUDW+gHUD,x
        inx
        cpy #6                  ; rows 2 and 4 are two lines high
        beq .adv
        cpy #4
        beq .adv
        cpy #3
        beq .adv
        cpy #1
        beq .adv
        bne .nx
.adv    lda #3
        sta tK
.sh     lsr tA+1
        ror tA
        lsr tB+1
        ror tB
        dec tK
        bne .sh
.nx     dey
        bpl .ln
        inc tCh
        inc tCh
        lda tCh
        cmp #36
        beq .done
        jmp .cell
.done   rts
        include "font.inc"

; One kernel row (zRw = GTOP..63) of sky and trees.  The skyline pans with the
; view heading.  Playfield cannot reach the outer 16 pixels, so below the top
; row the picture is inverted (sky = playfield on a tree-coloured background)
; and taller trees frame both sides.
        subroutine
TreeRow lda #0
        sta zRow+13
        sta zRow+14
        sta zRow+15
        lda #cSND1
        sta zRow+16
        ldx zRw
        lda TreeCol-GTOP,x
        cpx #63
        beq .top
        sta zRow+8
        sta zRow+9
        lda #cSKYH
        sta zRow+10
        bne .t4
.top    sta zRow+10
        lda #cSKYH
        sta zRow+8
        sta zRow+9
.t4     txa
        sec
        sbc #GTOP
        asl
        adc #1
        ldy #4                  ; lower scanline
        jsr TreeBits
        inc zA
        ldy #0
        lda zA
; A = height, Y = destination: one scanline of silhouette
        subroutine
TreeBits
        sta zA
        lda #0
        sta zOff
        sta zI                  ; cell 0-31
.tb     ldx #8
        stx zB
.tc     lda zI                  ; edge trees: height of the nearer side
        cmp #16
        bcc .e0
        eor #31
.e0     cmp #7
        bcs .e1
        tax
        lda EdgeT,x
        cmp zA
        bcs .bit
.e1     lda zI
        clc
        adc zAng
        and #63
        tax
        lda HillT,x
        cmp zA
.bit    lda zRow,y
        bit zOff
        bmi .rv
        rol
        jmp .tw
.rv     ror
.tw     sta zRow,y
        inc zI
        dec zB
        bne .tc
        lda zRw
        cmp #63
        beq .ni
        lda zRow,y
        eor #$FF
        sta zRow,y
.ni     lda zOff
        eor #$80
        sta zOff
        iny
        jsr Yield
        lda zI
        cmp #32
        bne .tb
        rts
; colours of row zRw, roles taken from scanline zB
        subroutine
ColourRow
        ldx zB
        lda lBL,x
        jsr Colour
        sta zRow+8
        ldx zB
        lda lBR,x
        jsr Colour
        sta zRow+9
        lda zGrp
        bpl .pf
        lda #0
.pf     jsr Colour
        sta zRow+10
        rts
; ------------------------------------------------------------------------
; Ground colours.  A = type; depth in zLZ/zZ gives haze and mowing stripes
; ------------------------------------------------------------------------
        subroutine
Colour  tay
        beq .rough
        cmp #tGRN
        beq .grn
        bcs .ws
        bit zZ
        lda #cFWY0
        bvc .cr
        lda #cFWY1
.cr     rts
.grn    lda zZ
        and #$20
        beq .gn
        lda #cGRN1
        rts
.gn     lda #cGRN0
        rts
.ws     cmp #tSND
        beq .snd
        ldx #2
        lda zZ8
        cmp #112
        bcs .w1
        dex
        cmp #52
        bcs .w1
        dex
.w1     lda zRw
        and #7
        tay
        lda WatTab,x
        clc
        adc Ripple,y
        rts
.snd    lda zRw
        lsr
        lda #cSND0
        bcc .cr
        lda #cSND1
        rts
.rough  lda zRw                 ; dither between shades on alternate rows
        cmp #FARLO+1
        bcs .rf
        lsr                     ; golfer zone: two rows share one playfield
        bcs .rg                 ; colour, so they get the same shade
        beq .rg                 ; (row 0 stands alone)
        lda R2+pRgh
        rts
.rg     adc #0
.rf     lsr
        lda #0
        bcc .ro
        lda #$40
.ro     clc
        adc zLZ
        tay
        lda zLZ+1
        adc #0
        sta zQ
        tya
        asl
        rol zQ
        asl
        rol zQ                  ; quarter octaves
        lda zQ
        sec
        sbc #31
        bcs .rp
        lda #0
.rp     cmp #19
        bcc .rq
        lda #19
.rq     tax
        lda RghTab,x
        sta W2+pRgh
        rts
WatTab  .byte cWAT0, cWAT1, cWAT2
Ripple  .byte 0,0,2,0,0,0,2,0
RghTab  .byte cRGH0,cRGH0,cRGH0,cRGH1,cRGH1,cRGH1,cRGH1,cRGH2,cRGH2,cRGH2
        .byte cRGH3,cRGH3,cRGH3,cRGH3,cRGH3,cRGH3,cRGH3,cRGH4,cRGH4,cRGH4

; ------------------------------------------------------------------------
; Reduce the intervals to left / centre / right
; ------------------------------------------------------------------------
cCur    = zQ
cL      = zQ+1
cR      = zW
cSL     = zW+1                  ; left neighbour
cSR     = zA                    ; right neighbour
        subroutine
Classify
        lda #0
        sta cCur
        sta cL
        lda #160
        sta cR
        ldx #1                  ; distant sand is left to P1
        lda zRw
        cmp #FARLO
        bcs .k0
        dex
.k0     stx zB
        ldy #4
.ks     ldx SlotOrd,y
        lda iva,x
        cmp #255
        beq .kn
        cmp #XS+1
        bcs .kr
        lda ivb,x
        cmp #XS+1
        bcc .kl
        lda SlotTyp,x           ; contains the axis
        cmp cCur
        beq .km
        sta cCur
        lda iva,x
        sta cL
        lda ivb,x
        sta cR
        bne .kn
.km     lda iva,x
        cmp cL
        bcs .km1
        sta cL
.km1    lda ivb,x
        cmp cR
        bcc .kn
        sta cR
        bcs .kn
.kl     cpx #sSND
        beq .kn
        lda SlotTyp,x
        cmp cCur
        beq .kn
        lda ivb,x
        cmp cL
        bcc .kn
        sta cL
        bcs .kn
.kr     cpx #sSND
        beq .kn
        lda SlotTyp,x
        cmp cCur
        beq .kn
        lda iva,x
        cmp cR
        bcs .kn
        sta cR
.kn     cpy zB
        beq .ke
        dey
        bpl .ks
.ke     ldy cCur                ; what lies just beyond each end?
        lda cL
        cmp #9
        bcc .e1
        sbc #1
        jsr Sample
.e1     sty cSL
        ldy cCur
        lda cR
        cmp #152
        bcs .e2
        jsr Sample
.e2     sty cSR
        lda cCur
        bne .nr
        ; --- centre is rough ---
        lda cSL
        beq .r1
        tay
        ldx SlotL,y
        lda iva,x
        cmp #9
        ldy cSR
        beq .l1                 ; nothing on the right
        cmp #48
        ldx SlotR,y             ; something on both sides
        bcc .lf
        lda ivb,x
        cmp #128                ; (nearly full counts)
        bcc .lp                 ; two patches: the left one will do
        ldy cSL
        lda cR                  ; left patch, right side full: the background
        cmp #XS+38              ; changes at the axis, so if the edge is near
        ldx #0                  ; it, patch | rough | side all fit
        bcs .ld
        ldx SlotL,y
        jsr Patch
        ldx #0
        beq .lx
.ld     stx cL
.lx     stx cSL
        beq .st1
.lf     lda ivb,x               ; left side full
        cmp #158
        bcs .st1                ; both full: rough centre
        lda cL
        cmp #XS-38
        bcc .rd
        jsr Patch
        bcs .rx
.rd     lda #160
        sta cR
.rx     lda #0
        sta cSR
.st1    jmp .store
.l1     bcc .st1                ; it runs off the left edge: keep rough centred
.lp     ldy cSL
        ldx SlotL,y
        jmp .swap
.r1     ldy cSR
        bne .r2
        sty cR                  ; rough everywhere: an empty line
        beq .st1
.r2
        ldx SlotR,y
        lda ivb,x
        cmp #152
        bcs .st1
.swap   jsr Patch               ; lone patch on rough: make it the playfield
        lda #0
        sta cSL
        sta cSR
        beq .mx
        ; --- centre is not rough: never lose sight of water ---
.nr     cmp #tWAT               ; the axis crosses water, but only just: let the
        bne .nq                 ; background be the water and the comb fairway
        lda cL
        cmp #24
        bcs .m1
        lda cR
        cmp #XS+24
        bcs .m1
        lda iva+sFWY
        cmp #XS
        bcc .m1
        cmp #160
        bcs .m1
        jsr .fw
        sta cSR
        lda #tWAT
        sta cSL
        bne .mx
.m1     lda cR
        cmp #136
        bcc .nq
        lda cL
        cmp #XS-24
        bcc .nq
        lda iva+sFWY
        cmp #XS
        bcs .nq
        jsr .fw
        sta cSL
        lda #tWAT
        sta cSR
.mx     jmp .store
.fw     ldx #sFWY
        ldy #tFWY
        jsr Patch
        lda #0
        rts
.nq     ldy cSL                 ; a neighbour that is only a patch must not fill
        beq .q1                 ; its side, unless it is water
        cpy #tWAT
        beq .q1
        ldx SlotL,y
        lda iva,x
        cmp #3
        bcc .q1
        lda #0
        sta cSL
.q1     ldy cSR
        beq .q2
        cpy #tWAT
        beq .q2
        ldx SlotR,y
        lda ivb,x
        cmp #158
        bcs .q2
        lda #0
        sta cSR
.q2     lda cCur
        cmp #tWAT
        beq .mx
        lda #tWAT
        cmp cSL
        beq .n2
        ldx iva+sWL
        inx
        beq .n2
        inx
        cpx cL
        bcs .n2
        sta cSL
        ldx ivb+sWL
        cpx cL
        bcs .n2
        stx cL
.n2     cmp cSR
        beq .store
        ldx iva+sWR
        inx
        beq .store
        ldx ivb+sWR
        dex
        dex
        cpx cR
        bcc .store
        ldx iva+sWR
        cpx cR
        bcc .n4
        pha
        txa                     ; a wide gap to a narrow strip of water:
        sbc cR                  ; leave the water out
        cmp #20
        pla
        bcc .n3
        cpx #120
        bcs .store
.n3     stx cR
.n4     sta cSR
.store  ldx zLn
        lda cCur
        sta lC,x
        lda cL
        sta lL,x
        lda cR
        sta lR,x
        lda cSL
        sta lBL,x
        lda cSR
        sta lBR,x
        rts

; slot X, type Y becomes the centre.  Returns C = 1
        subroutine
Patch   sty cCur
        lda iva,x
        sta cL
        lda ivb,x
        sta cR
        sec
        rts

; ground type at pixel bPx of the probed depth -> X
        subroutine
SurfPick
        lda bPx
        cmp #160
        bcc .s0
        lda #159
.s0     cmp iva+sSND
        bcc .s1
        cmp ivb+sSND
        bcs .s1
        ldx #tSND
        rts
.s1     jsr Sample
        tya
        tax
        rts
; A = pixel -> Y = type (green, fairway, water, else rough)
        subroutine
Sample  sta zB
        ldy #3
.sl     ldx SampOrd,y
        lda zB
        cmp iva,x
        bcc .sn
        cmp ivb,x
        bcs .sn
        ldy SlotTyp,x
        rts
.sn     dey
        bpl .sl
        ldy #0
        rts
SampOrd .byte sWR, sWL, sFWY, sGRN
SlotOrd .byte sSND, sGRN, sFWY, sWR, sWL
SlotTyp .byte tFWY, tGRN, tSND, tWAT, tWAT
SlotL   = * - 1
        .byte sFWY, sGRN, sWL, sSND
SlotR   = * - 1
        .byte sFWY, sGRN, sWR, sSND

; ------------------------------------------------------------------------
; Renderer helper: file the pixels zA..zB under the type in zW (bits 5-7)
; ------------------------------------------------------------------------
        subroutine
FileIv lda zW
        lsr
        lsr
        lsr
        lsr
        lsr
        tax
        cpx #tWAT
        beq .water
        lda SlotOf,x
        tax
        jmp AddIv
.water  lda zA                  ; water is tracked separately on each side
        cmp #XS+1
        bcs .wr
        ldx #sWL
        jsr AddIv
        lda zB
        cmp #XS+1
        bcc .hx
.wr     ldx #sWR
        jmp AddIv
.hx     rts
SlotOf  .byte 0, sFWY, sGRN, 0, sSND

; merge zA-zB into slot X; of two separate pieces keep the more useful one
        subroutine
AddIv   ldy iva,x
        iny
        beq .set
        lda zA
        cmp ivb,x
        beq .uni
        bcs .dis
        lda zB
        cmp iva,x
        bcc .dis
.uni    lda zA
        cmp iva,x
        bcs .u1
        sta iva,x
.u1     lda zB
        cmp ivb,x
        bcc .u2
        sta ivb,x
.u2     rts
.dis    cpx #sSND               ; sand: nearest to where P1 already is
        bne .cen
        lda zRw
        cmp #FARLO
        bcc .cen
        lda zA
        jsr .dp
        sta zQ
        lda iva,x
        jsr .dp
        jmp .cmp
.cen    ldy zA                  ; others: nearest to the view axis
        lda zB
        jsr .da
        sta zQ
        ldy iva,x
        lda ivb,x
        jsr .da
.cmp    cmp zQ
        bcc .u2
        beq .u2
.set    lda zA
        sta iva,x
        lda zB
        sta ivb,x
        rts
.dp     sec
        sbc zPP
        bcs .dpx
        eor #$FF
        adc #1
.dpx    rts
.da     cmp #XS+1
        bcs .dr
        eor #$FF
        adc #XS+1
        rts
.dr     tya
        sbc #XS
        bcs .dpx
        lda #0
        rts

        include "holes5.inc"
        BANKEND 5
