; ========================================================================
;  THE SCENE KERNEL
;
;  A full-width 160 x 128 perspective view, no flicker.  Each scanline is
;  exactly 76 cycles with no WSYNC; "@nn" is the cycle at the end of each
;  instruction.
;
;  * CTRLPF reflect, PF0 always 0.  PF1/PF2 are rewritten mid-line, giving
;    32 independent playfield cells.
;  * COLUBK is rewritten at cycle 53 (pixel 91).  The row compiler makes
;    sure that playfield covers that spot, so the split is never seen and a
;    line can show a different ground type on either side of the fairway.
;  * M0 and BL carry the playfield colour and are steered by an HMOVE on
;    every line to round the 4-pixel playfield steps to 1-pixel edges.
;  * P1 (size, shape, motion, colour per row) draws bunkers and the flag,
;    M1 is the ball / its shadow / the aiming mark.
; ========================================================================
FarLoop                         ; @74
        sta HMOVE               ; @1
        lda RR+oBKL,y
        sta COLUBK              ; @8
        lda RR+oPFC,y
        sta COLUPF              ; @15
        sta COLUP0              ; @18
        lda RR+o1LA,y
        sta PF1                 ; @25
        lda RR+o2LA,y
        sta PF2                 ; @32
        lda RR+o1RA,y
        sta PF1                 ; @39
        ldx RR+o2RA,y           ; @43
        lda RR+oBKR,y           ; @47
        stx PF2                 ; @50
        sta COLUBK              ; @53
        lda RR+oNUS,y
        sta NUSIZ1              ; @60
        lda RR+oGR1,y
        sta GRP1                ; @67
        lda RR+oHM0,y
        sta HMM0                ; @74
        ; line B
        sta HMOVE               ; @1
        lda RR+oBKL,y
        sta COLUBK              ; @8
        lda RR+o1LB,y
        sta PF1                 ; @15
        lda RR+o2LB,y
        sta PF2                 ; @22
        lda RR+oHP1,y           ; @26
        sta ENAM1               ; @29
        sta HMP1                ; @32
        lda RR+o1RB,y
        sta PF1                 ; @39
        ldx RR+o2RB,y           ; @43
        lda RR+oBKR,y           ; @47
        stx PF2                 ; @50
        sta COLUBK              ; @53
        lda RR+oCP1,y           ; @57
        sta COLUP1              ; @60
        lsr                     ; @62  bit 0 = last far row
        lda RR+oHMB,y           ; @66
        sta HMBL                ; @69
        dey                     ; @71
        bcc FarLoop             ; @74
                                ; @73
; --- transition row: bring P1 and M0 back to the golfer ------------------
        sta HMOVE               ; @0
        lda RR+oBKL+TROW
        sta COLUBK              ; @7
        lda RR+o1LA+TROW
        sta PF1                 ; @14
        lda RR+o2LA+TROW
        sta PF2                 ; @21
        lda #0                  ; @23
        sta GRP1                ; @26
        sta HMP1                ; @29
        ldx RR+o2RA+TROW        ; @33
        ldy RR+o1RA+TROW        ; @37
        lda RR+oBKR+TROW        ; @41
        .byte $04,$80           ; @44  (nop zp)
        sta RESP1               ; @47  P1 -> pixel 78 (then HMOVE)
        stx PF2                 ; @50
        sta COLUBK              ; @53
        sty PF1                 ; @56
        lda #$30                ; @58  P1 left 3
        sta HMP1                ; @61
        lda zNusG1              ; @64  ball size, P1 x1
        sta NUSIZ1              ; @67
        lda zNusG0              ; @70  club width, P0 x1
        nop                     ; @72
        nop                     ; @74
        ; line B
        sta HMOVE               ; @1
        sta NUSIZ0              ; @4
        lda RR+oBKL+TROW
        sta COLUBK              ; @11
        lda RR+o1LB+TROW
        sta PF1                 ; @18
        lda RR+o2LB+TROW
        sta PF2                 ; @25
        ldx RR+o2RB+TROW        ; @29
        ldy RR+o1RB+TROW        ; @33
        lda #0                  ; @35
        sta ENAM1               ; @38
        lda RR+oBKR+TROW        ; @42
        sta RESM0               ; @45  M0 -> pixel 71
        nop                     ; @47
        stx PF2                 ; @50
        sta COLUBK              ; @53
        sty PF1                 ; @56
        lda zClubHM             ; @59  club entry offset
        sta HMM0                ; @62
        lda #0                  ; @64
        sta HMP1                ; @67
        sta ENAM0               ; @70  (club hidden until its first row)
        ldy #NROWS-2            ; @72
        nop
        nop                     ; @76
; --- golfer kernel: 4 lines per pass --------------------------------------
NearLoop                        ; @76 (this line starts two cycles late)
        sta HMOVE               ; @3
        lda RR+oBKL+1,y
        sta COLUBK              ; @10
        lda RR+o1LA+1,y
        sta PF1                 ; @17
        lda RR+o2LA+1,y
        sta PF2                 ; @24
        lda GR+gC0E+1,y
        sta.w COLUP0            ; @32
        ldx RR+o2RA+1,y         ; @36
        lda RR+o1RA+1,y
        sta PF1                 ; @43
        lda RR+oBKR+1,y         ; @47
        stx PF2                 ; @50
        sta COLUBK              ; @53
        lda GR+gG0A+1,y
        sta GRP0                ; @60
        lda GR+gG1A+1,y
        sta GRP1                ; @67
        lda GR+gC1+1,y
        sta COLUP1              ; @74
        ; line 2
        sta HMOVE               ; @1
        lda RR+oBKL+1,y
        sta COLUBK              ; @8
        lda RR+o1LB+1,y
        sta PF1                 ; @15
        lda RR+o2LB+1,y
        sta PF2                 ; @22
        lda GR+gHMC+1,y         ; @26
        sta ENAM0               ; @29
        sta HMM0                ; @32
        ldx RR+o2RB+1,y         ; @36
        lda RR+o1RB+1,y
        sta PF1                 ; @43
        lda RR+oBKR+1,y         ; @47
        stx PF2                 ; @50
        sta COLUBK              ; @53
        lda GR+gG0B+1,y
        sta GRP0                ; @60
        lda GR+gG1B+1,y
        sta GRP1                ; @67
        lda RR+oHMB+1,y
        sta HMBL                ; @74
        ; line 3
        sta HMOVE               ; @1
        lda RR+oBKL,y
        sta COLUBK              ; @8
        lda RR+oPFC,y
        sta COLUPF              ; @15
        lda RR+o1LA,y
        sta PF1                 ; @22
        lda RR+o2LA,y
        sta PF2                 ; @29
        .byte $04,$80           ; @32
        ldx RR+o2RA,y           ; @36
        lda RR+o1RA,y
        sta PF1                 ; @43
        lda RR+oBKR,y           ; @47
        stx PF2                 ; @50
        sta COLUBK              ; @53
        lda GR+gG0A,y
        sta GRP0                ; @60
        lda GR+gG1A,y
        sta GRP1                ; @67
        lda GR+gC0E,y
        sta ENAM1               ; @74
        ; line 4
        sta HMOVE               ; @1
        lda RR+oBKL,y
        sta COLUBK              ; @8
        lda RR+o1LB,y
        sta PF1                 ; @15
        lda RR+o2LB,y
        sta PF2                 ; @22
        lda GR+gHMC,y           ; @26
        sta ENAM0               ; @29
        sta HMM0                ; @32
        ldx RR+o2RB,y           ; @36
        lda RR+o1RB,y
        sta PF1                 ; @43
        lda RR+oBKR,y           ; @47
        stx PF2                 ; @50
        sta COLUBK              ; @53
        lda GR+gG0B,y
        sta GRP0                ; @60
        lda GR+gG1B,y
        sta GRP1                ; @67
        dey
        dey                     ; @71
        bmi NearEnd
        jmp NearLoop            ; @76
NearEnd
