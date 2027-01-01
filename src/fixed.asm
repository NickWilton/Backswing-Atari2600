; ========================================================================
;  FIXED BANK  $FA00-$FFFF : always visible
; ========================================================================
        seg CODE
        org  $3A00
        rorg $FA00
LOGT    incbin "log.bin"        ; 256*log2(1+i/256)
EXPT    incbin "exp.bin"        ; 256*(2^(i/256)-1)

; --- scene kernel (the rows live behind bank 7, so this code must be here) --
        subroutine
FarGo   lda RAMBANK             ; @76
        include "kernel.asm"
        sta HMOVE               ; one black line to finish on
        lda #0
        sta COLUBK
        sta PF1
        sta PF2
        sta GRP0
        sta GRP1
        sta ENABL
        sta ENAM0
        sta ENAM1
        lda zBusy
        bne .busy
        lda BANK0+BK_HudDraw
        jmp HudDraw
.busy   sta WSYNC
        rts

; --- frame scheduler -----------------------------------------------------
; Long jobs call Yield between small steps (512 cycles at most).  When the
; current blanking interval is nearly over it produces VSYNC or the picture
; and then returns, so any amount of work can run behind a steady display.
        subroutine
Yield   lda TIMINT              ; already expired?
        bmi .ygo
        lda INTIM
        bmi .ygo
        cmp #16                 ; less than 64*16 cycles left?
        bcc .ygo
        rts
.ygo    txa
        pha
        tya
        pha
        jsr FrameStep
        pla
        tay
        pla
        tax
        rts

        subroutine
WaitFrame                       ; returns after the next picture
        lda #0
        sta zShown
.wf     jsr FrameStep
        lda zShown
        beq .wf
        rts

        subroutine
FrameStep
.tw     lda TIMINT              ; expired a while ago?
        bmi .td
        lda INTIM               ; or just now (this read clears the flag)
        bpl .tw
.td     lda INTIM               ; now counting single cycles: how late are we?
        eor #$FF
        lsr
        lsr
        lsr
        lsr
        lsr
        lsr
        sta zHudT               ; shorten the next interval by as much
        lda zPhase
        bne .pic
        ; end of overscan: VSYNC, then place the movable objects
        lda #2
        sta WSYNC
        sta VSYNC
        sta WSYNC
        sta WSYNC
        lda #T_VBL
        sec
        sbc zHudT
        ldx #0
        sta WSYNC
        stx VSYNC
        sta TIM64T
        inc zPhase              ; (was 0)
        sta HMCLR
        ldx #4
.ps     lda zX,x
        jsr PosObj
        dex
        bpl .ps
        sta WSYNC
        sta HMOVE
        sta WSYNC
        sta HMCLR
        rts
.pic    lda zHudT
        pha
        lda BANK0+BK_Picture
        jsr Picture
        lda #2
        sta VBLANK
        pla
        eor #$FF
        sec
        ldx zBusy
        bne .bz
        adc #T_OVS
        bne .nb
.bz     adc #T_BUSY
.nb     sta TIM64T
        inc zFrame
        lda #0
        sta zPhase
        inc zShown
        lda SWCHA               ; the stick is read every frame, so that no
        ldx zPlr                ; tap is lost while text or views are drawn
        bne .j1
        lsr
        lsr
        lsr
        lsr
.j1     eor #$FF
        and #15
        tax
        eor zJoy
        stx zJoy
        and zJoy
        ora zJoyL
        sta zJoyL
        ldy #BK_SoundTick
        lda BANK0,y
        jsr SoundTick
        ldy zRP
        lda RPAGE0,y
        ldy zBank
        lda BANK0,y
        rts

        subroutine
PosObj  cpx #2                  ; A = pixel, X = object (missiles and ball
        adc #0                  ; sit one pixel to the left of players)
        sec
        sta WSYNC
.dv     sbc #15
        bcs .dv
        eor #7
        asl
        asl
        asl
        asl
        sta.wx HMP0,x
        sta RESP0,x
        rts

; --- 64 bytes from (zVec) in bank Y to RAM page 3 ------------------------
        subroutine
CopyRec lda BANK0,y
        ldy #63
.h1     lda (zVec),y
        sta GW+cFREE3,y
        dey
        bpl .h1
        ldy zBank
        jmp GoBank

; --- far call ------------------------------------------------------------
        subroutine
FarCall sta zVec
        stx zVec+1
        lda zBank
        pha
        sty zBank
        lda BANK0,y
        jsr .ind
        pla
.fin    sta zBank
        tay
GoBank  lda BANK0,y
        rts
.ind    jmp (zVec)

; --- log / exp arithmetic ------------------------------------------------
; Log16: zN (16 bit, not 0) -> X = exponent, A = fraction.  Uses Y.
        subroutine
Log16   ldx #15
        lda zN+1
        beq .lo
.hl     asl zN
        rol
        bcs .ld
        dex
        bpl .hl
.lo     ldx #7
        lda zN
        beq .lz
.ll     asl
        bcs .ld
        dex
        bpl .ll
.ld     tay
        lda LOGT,y
        rts
.lz     ldx #0
        rts
; Exp16: X.A -> zN (16 bit, saturates at $3F3F; 0 below 2^0)
        subroutine
Exp16   cpx #14
        bcs .sat
        tay
        lda EXPT,y
        sta zN
        lda #1
        sta zN+1
        cpx #8
        beq .ex
        bcs .el
.er     lsr zN+1
        ror zN
        inx
        cpx #8
        bne .er
.ex     rts
.el     asl zN
        rol zN+1
        dex
        cpx #8
        bne .el
        rts
.sat    lda #0                  ; negative exponent -> 0, overflow -> $3F3F
        cpx #$80
        bcs .sz
        lda #$3F
.sz     sta zN+1
        sta zN
        rts

; A.Y signed -> log form used by Centre (A = exponent | sign, Y = fraction)
        subroutine
LogSgn  sta zSgn
        cmp #$80
        bcc .l1
        tya
        eor #$FF
        clc
        adc #1
        tay
        lda zSgn
        eor #$FF
        adc #0
.l1     sty zN
        sta zN+1
        jsr Log16
        tay
        txa
        bit zSgn
        bpl .l2
        ora #$80
.l2     rts
; --- single bytes of the row tables at $300: X = offset ------------------
        subroutine
Peek3   sta RAMBANK             ; (STA: how emulators recognise this mapper)
        lda RR+$300,x
        jmp PokeX
        subroutine
Poke3   ldy RAMBANK
        sta RW+$300,x
        subroutine
PokeX   pha
        ldy zBank
        lda BANK0,y
        pla
        rts

; --- store a compiled row in the 1K RAM: zRow -> row X -------------------
        subroutine
PutRow  lda RAMBANK
        lda zRow+0
        sta RW+o1LA,x
        lda zRow+1
        sta RW+o2LA,x
        lda zRow+2
        sta RW+o2RA,x
        lda zRow+3
        sta RW+o1RA,x
        lda zRow+4
        sta RW+o1LB,x
        lda zRow+5
        sta RW+o2LB,x
        lda zRow+6
        sta RW+o2RB,x
        lda zRow+7
        sta RW+o1RB,x
        lda zRow+8
        sta RW+oBKL,x
        lda zRow+9
        sta RW+oBKR,x
        lda zRow+10
        sta RW+oPFC,x
        lda zRow+11
        sta RW+oHM0,x
        lda zRow+12
        sta RW+oHMB,x
        cpx #FARLO
        bcc .pr
        lda zRow+13
        sta RW+oNUS,x
        lda zRow+14
        sta RW+oGR1,x
        lda zRow+15
        sta RW+oHP1,x
        lda zRow+16
        sta RW+oCP1,x
.pr     ldy zBank
        lda BANK0,y
        rts

        subroutine
Start   sei
        cld
        ldx #$FF
        txs
        lda BANK0+BK_Boot
        jmp Boot

        if . > $FFE0
        echo "*** FIXED BANK OVERFLOW", [. - $FFE0]d
        err
        endif
        echo "fixed bank free", [$FFE0 - .]d
        ds $FFE0 - ., $FF
        ds 12, $FF              ; $FFE0-$FFEB: hotspots
        ds 16, $FF
        .word Start
        .word Start
