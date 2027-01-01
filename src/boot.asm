; ========================================================================
;  BANK 0 : START-UP, COURSE DATA, SOUND
; ========================================================================
        BANKORG 0
BK_Boot      = 0
BK_SoundTick = 0
BK_LoadHole  = 0

        subroutine
Boot    ldx #0                  ; clear TIA and RAM; leaves SP = $FF, A = 0
        txa
.z      dex
        txs
        pha
        bne .z
        sta SWACNT
        ldx #3
.pg     stx zRP
        lda RPAGE0,x
        ldy #0
        tya
.pc     sta GW,y
        iny
        bne .pc
        dex
        bpl .pg
        lda #255
        sta zBallSk
        sta GW+gLegs            ; (page 0 is selected)
        lda INTIM               ; whatever the RIOT woke up with
        ora #1
        sta zSeed
        lda #T_OVS
        sta TIM64T
        lda #2
        sta VBLANK
        ldx #63                 ; blank rows; bit 0 of row 27's colour lets
.rc     lda #0                  ; the far kernel exit
        cpx #FARLO
        bne .rd
        lda #1
.rd     sta zRow+16
        jsr PutRow
        dex
        bpl .rc
        lda #67                 ; golfer and ball
        sta zX
        lda #91
        sta zX+3
        lda #$10                ; two-pixel ball near the golfer
        sta zNusG1
        subroutine
ToMain  ldx #$FF                ; also where RESET leads, at any time
        txs
        ldy #6
        sty zBank
        lda #>[Main-1]
        pha
        lda #<[Main-1]
        pha
        jmp GoBank

; copy the record of hole zHole to RAM page 3
        subroutine
LoadHole
        PAGE 3
        ldx zHole
        lda HoleLo,x
        sta zVec
        lda HoleHi,x
        sta zVec+1
        ldy HoleBk,x
        jsr Yield               ; (keeps Y)
        jsr CopyRec
        jsr Yield
        lda GR+cFREE3+2
        pha
        PAGE 1
        pla
        pha
        and #3
        clc
        adc #3
        sta HUDW+gPar
        pla
        lsr
        lsr
        and #3
        sta HUDW+gSky
        rts

; ------------------------------------------------------------------------
; Sound, once a frame.  Voice 0: effects (or bass), voice 1: melody
; ------------------------------------------------------------------------
        subroutine
SoundTick
        lda SWCHB
        lsr
        bcc ToMain
        PAGEX 1
        ldx zSfxN               ; a new effect?
        beq .s1
        lda SfxAt-1,x
        sta HUDW+sSfxP
        lda #1
        sta HUDW+sSfxT
        lda #0
        sta zSfxN
.s1     ldy HUDR+sSfxP
        beq .mus
        ldx HUDR+sSfxT
        dex
        stx HUDW+sSfxT
        bne .mus
        lda SfxD,y
        sta HUDW+sSfxT
        beq .off
        lda SfxD+1,y
        sta AUDV0
        lsr
        lsr
        lsr
        lsr
        sta AUDC0
        lda SfxD+2,y
        sta AUDF0
        iny
        iny
        iny
        tya
        sta HUDW+sSfxP
        bne .mus
.off    sta AUDV0
        sta HUDW+sSfxP
.mus    ldy HUDR+sMus           ; melody
        beq .quiet
        ldx HUDR+sMusT
        dex
        bpl .hold
        lda Tune-1,y
        bne .n1
        ldy #1                  ; repeat
        lda Tune
.n1     iny
        pha
        tya
        sta HUDW+sMus
        pla
        pha
        and #7
        tax
        lda Len,x
        tax
        pla
        lsr
        lsr
        lsr
        tay
        lda NoteF,y
        sta AUDF1
        lda NoteC,y
        sta AUDC1
.hold   txa
        sta HUDW+sMusT
        lsr
        lsr
        clc
        adc #2
        cmp #7
        bcc .v1
        lda #7
.v1     sta AUDV1
        ; bass
        ldx HUDR+sBasT
        dex
        bpl .b2
        ldy HUDR+sBas
        lda Bass,y
        sta HUDW+sBasF
        iny
        tya
        and #15
        sta HUDW+sBas
        ldx #BEAT*4-1
.b2     txa
        sta HUDW+sBasT
        ldy HUDR+sSfxP
        bne .b3
        lda HUDR+sBasF
        sta AUDF0
        lda #1
        sta AUDC0
        txa
        lsr
        lsr
        lsr
        sta AUDV0
.b3     rts
.quiet  sty AUDV1               ; (Y = 0)
        rts
        include "holetab.inc"
BEAT    = 9
Len     .byte BEAT-1,BEAT*2-1,BEAT*3-1,BEAT*4-1,BEAT*6-1,BEAT*8-1
        include "sound.inc"
        include "text.asm"
        BANKEND 0
