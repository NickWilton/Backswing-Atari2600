; ========================================================================
;  BANK 6 : THE GAME - title, turns, club choice, swing, rules, scores
; ========================================================================
        BANKORG 6

; --- title and credits ---------------------------------------------------
        subroutine
Main    lda #0
        sta zBusy
        sta zPlr
        sta zHole
        CALL LoadHole
        jsr Yield
        jsr Balls
        lda #0
        sta HUDW+gSky
        jsr Yield
        CALL SetSky
        jsr Pg1
        lda #1
        sta HUDW+sMus           ; music
        lda #0
        sta HUDW+sBas
        sta HUDW+sMusT
        sta HUDW+sBasT
        sta HUDW+gPage
        sta HUDW+gPow           ; demo swing step
        jsr ViewNL
        CALL Credits
        subroutine
TLoop   jsr Frame
        ; the golfer warms up
        jsr Pg1
        ldx HUDR+gPow
        dec zRep
        bpl .t1
        inx
        cpx #DEMON
        bcc .t0
        ldx #0
.t0     txa
        sta HUDW+gPow
        lda DemoT,x
        sta zRep
        lda DemoP,x
        sta zPose
        CALL Pose
.t1     lda zFrame              ; next page of credits
        bne .t2
        jsr Pg1
        ldx HUDR+gPage
        inx
        cpx #4
        bcc .t3
        ldx #0
.t3     txa
        sta HUDW+gPage
        CALL Credits
.t2     lda zJoyN               ; options
        ora zSel
        beq .t5
        jsr Pg1
        lda #3
        sta HUDW+gPage
        lda #1
        sta zFrame
        lda zJoyN
        and #3
        beq .t4
        ldx HUDR+gRound         ; up / down: holes
        inx
        cpx #3
        bcc .t6
        ldx #0
.t6     txa
        sta HUDW+gRound
        bpl .t7
.t4     lda HUDR+gNPl           ; left / right / SELECT: players
        eor #1
        sta HUDW+gNPl
.t7     lda #SFX_CLICK
        sta zSfxN
        CALL Credits
.t5     bit zFire
        bvs NewGame
        jmp TLoop

; --- a new round ---------------------------------------------------------
        subroutine
NewGame jsr Pg1
        lda #0
        sta HUDW+sMus
        sta HUDW+gHonor
        ldx #gBall-gScore-1
.g1     sta HUDW+gScore,x
        dex
        bpl .g1
        sta HUDW+gTotal
        sta HUDW+gTotal+1
        lda #SFX_CLICK          ; (also ends the last bass note)
        sta zSfxN
        ldx HUDR+gRound
        lda RFirst,x
        sta HUDW+gFirst
        sta zHole
        lda RLast,x
        sta HUDW+gLast

; --- a new hole ----------------------------------------------------------
        subroutine
NewHole jsr Yield
        CALL LoadHole
        jsr Yield
        CALL SetSky
        jsr Yield
        jsr Balls
        jsr Random              ; wind: any direction, 0-15
        jsr Pg1
        lda zSeed
        sta HUDW+gWind
        lda zSeed+1
        and #15
        sta HUDW+gWind+1

; --- whose turn? ---------------------------------------------------------
        subroutine
Turn    jsr Pg1
        ldx #0
        lda HUDR+gDone
        beq .p1
        lda HUDR+gDone+1
        beq .two
        jmp HoleEnd
.p1     lda HUDR+gDone+1
        bne .one
        ldx HUDR+gHonor         ; tee shots: the honour first
        lda HUDR+gStrk,x
        beq .go
        txa
        eor #1
        tax
        lda HUDR+gStrk,x
        beq .go
        CALL LoadHole           ; then whoever is farther from the hole
        lda #0
        sta zPlr
        CALL CalcDist
        jsr Pg1
        lda HUDR+gDist
        sta HUDW+gOld
        lda HUDR+gDist+1
        sta HUDW+gOld+1
        inc zPlr
        CALL CalcDist
        jsr Pg1
        sec
        lda HUDR+gOld
        sbc HUDR+gDist
        lda HUDR+gOld+1
        sbc HUDR+gDist+1
        ldx #0
        bcs .go
.two    ldx #1
        bne .go
.one    ldx #0
.go     stx zPlr

; --- one shot ------------------------------------------------------------
        subroutine
Shot    lda #0
        sta zPose
        CALL Pose
        jsr View
        jsr Pg1
        ldx zPlr
        lda HUDR+gLieP,x
        sta zLie
        txa                     ; remember the spot for penalties
        asl
        asl
        tax
        ldy #0
.s1     lda HUDR+gBall,x
        sta HUDW+gOld,y
        inx
        iny
        cpy #4
        bne .s1
        lda #0
        sta zAim
        jsr Caddie
        CALL Card                ; HOLE n PAR n / PLAYER n / SHOT n
        ldx #80
.s2     stx tM
        txa
        pha
        jsr Frame
        pla
        tax
        lda zJoyN
        ora zFire
        and #$4F
        bne .s3
        dex
        bne .s2
.s3     jsr Aim                 ; returns when the club meets the ball
        jsr Pg1
        ldx zPlr
        inc zAim                ; (keeps the flags honest)
        dec zAim
        lda HUDR+gStrk,x
        clc
        adc #1
        sta HUDW+gStrk,x
        CALL Launch
        CALL Fly
        CALL Unmark
        ; --- what happened? ---
        lda bSt
        cmp #3
        bne .n3
        jmp Holed
.n3     cmp #4
        bne .rest
        lda #sSPLASH            ; water: one penalty stroke and a drop
        jsr Say
        jsr Penalty
        CALL Drop
.rest   jsr Pg1
        ldx zPlr
        lda bSurf
        sta HUDW+gLieP,x
        jsr Yield
        CALL LoadHole
        jsr Yield
        CALL Commit
        jsr Yield
        lda zLn
        beq .ok
        lda #sOB                ; out of bounds: stroke and distance
        jsr Say
        jsr Penalty
        jsr Pg1
        lda zPlr
        asl
        asl
        tax
        ldy #0
.r1     lda HUDR+gOld,y
        sta HUDW+gBall,x
        inx
        iny
        cpy #4
        bne .r1
        ldx zPlr
        lda zLie
        sta HUDW+gLieP,x
.ok     jsr Pg1
        ldx zPlr
        lda HUDR+gStrk,x
        cmp #12
        bcc .tap
        lda #12
        sta HUDW+gStrk,x
        lda #sPICK              ; enough is enough
        jsr Say
        jmp Done
.tap    lda HUDR+gLieP,x        ; a tap-in is played for you
        cmp #tGRN
        bne .next
        CALL CalcDist
        jsr Pg1
        lda HUDR+gDist+1
        bne .next
        lda HUDR+gDist
        cmp #12
        bcs .next
        ldx zPlr
        lda HUDR+gStrk,x
        clc
        adc #1
        sta HUDW+gStrk,x
        lda #SFX_CUP
        sta zSfxN
        jmp Holed
.next   jmp Turn

        subroutine
Penalty jsr Pg1
        ldx zPlr
        lda HUDR+gStrk,x
        clc
        adc #1
        sta HUDW+gStrk,x
        lda #sPEN
        jmp Say

; --- in the hole ---------------------------------------------------------
        subroutine
Holed   jsr Pg1
        ldx zPlr
        lda HUDR+gStrk,x
        ldy #sACE
        cmp #1
        beq .h2
        sec
        sbc HUDR+gPar           ; -3 .. +n
        clc
        adc #3
        bpl .h0
        lda #0
.h0     cmp #6
        bcc .h1
        lda #6
.h1     clc
        adc #sALBA
        tay
.h2     sty tM
        ldx #SFX_CHEER
        cpy #sPAR2
        bcc .h3
        ldx #0
        cpy #sBOGEY
        bcc .h3
        ldx #SFX_GROAN
.h3     txa
        beq .h4
        sta zSfxN
.h4     lda tM
        jsr Say
        jsr Say2
        subroutine
Done    jsr Pg1
        ldx zPlr
        lda #1
        sta HUDW+gDone,x
        clc
        lda HUDR+gStrk,x        ; running total against par
        sec
        sbc HUDR+gPar
        clc
        adc HUDR+gTotal,x
        sta HUDW+gTotal,x
        lda HUDR+gStrk,x
        ldy zHole
        cpx #0
        beq .d1
        pha
        tya
        clc
        adc #18
        tay
        pla
.d1     sta HUDW+gScore,y
        jmp Turn

        subroutine
HoleEnd jsr Pg1
        lda HUDR+gNPl           ; the better score takes the honour
        beq .e2
        lda HUDR+gStrk
        cmp HUDR+gStrk+1
        beq .e2
        lda #0
        rol
        sta HUDW+gHonor
.e2     lda zHole
        sta tM
        CALL ScoreCd
        jsr WaitFi
        jsr Pg1
        lda zHole
        cmp HUDR+gLast
        bcs GameEnd
        inc zHole
        jmp NewHole

        subroutine
GameEnd lda #SFX_CHEER
        sta zSfxN
        lda HUDR+gRound         ; 18 holes: both nines again, then the result
        bne .f2
        sta tM
        CALL ScoreCd
        jsr WaitFi
        lda #17
        sta tM
        CALL ScoreCd
        jsr WaitFi
.f2     CALL Result
        jsr WaitFi
        jmp Main

; --- balls back to the tee -----------------------------------------------
        subroutine
Balls   jsr Pg1
        lda #0
        ldx #11                 ; gBall, gStrk, gDone
.b1     sta HUDW+gBall,x
        dex
        bpl .b1
        lda #tFWY
        sta HUDW+gLieP
        sta HUDW+gLieP+1
        lda HUDR+gNPl
        eor #1
        sta HUDW+gDone+1
        rts

        subroutine
View    CALL LoadHole
        subroutine
ViewNL  jsr Yield
        jsr Idle
        jsr Yield
        inc zBusy
        CALL SetupView
        CALL Render
        dec zBusy
        rts
; no text, no meter
        subroutine
Idle    jsr Pg1
        lda #0
        sta HUDW+gMtr
        ldx #4
.i1     sta HUDW+gMet,x
        dex
        bpl .i1
        ldx #143
.i2     sta HUDW+gHUD,x
        txa
        and #31
        bne .i3
        jsr Yield
.i3     lda #0
        dex
        bne .i2
        sta HUDW+gHUD
        rts

; --- input, once a frame -------------------------------------------------
        subroutine
Frame   jsr WaitFrame
        jsr Random
        ldx zJoyL               ; newly pushed directions: R L D U
        stx zJoyN
        ldx #0
        stx zJoyL
        ldx zPlr
        lda INPT4,x
        eor #$FF
        and #$80
        bpl .f2                 ; not pressed
        bit zFire
        bmi .f2
        ora #$40                ; newly pressed
.f2     sta zFire
        jsr Pg1
        lda SWCHB               ; SELECT, edge
        lsr
        lsr
        lda #0
        bcs .f3
        lda HUDR+gSelO
        eor #1
.f3     sta zSel
        beq .f5
        sta HUDW+gSelO
        rts
.f5     bcc .f6
        sta HUDW+gSelO
.f6     rts

        subroutine
Pg0     PAGE 0
        rts
        subroutine
Pg1     PAGE 1
        rts

        subroutine
Random  lda zSeed
        asl
        rol zSeed+1
        bcc .r1
        eor #$2D
.r1     sta zSeed
        rts

        subroutine
WaitFi  lda zPlr                ; either player may press
        eor #1
        sta zPlr
        jsr Frame
        bit zFire
        bvc WaitFi
        rts

; --- take aim ------------------------------------------------------------
        subroutine
Aim     lda #0
        sta zPose
        CALL Pose
        CALL Hud
.a0     lda #0                  ; redraw the mark and start a new blink
        sta zFrame
        sta tM
        CALL Mark
.a1     jsr Frame
        bit zFire
        bvc .a2
        jmp Swing
.a2     lda zFrame              ; mark and ball take turns
        and #63
        bne .a3
        lda zSeed               ; a bird, now and then
        and #7
        bne .a8
        lda #SFX_BIRD
        sta zSfxN
.a8     CALL Mark
        jmp .a1
.a3     cmp #40
        bne .a4
        jsr ShowBal
        jmp .a1
.a4     lda zJoyN
        and #3
        bne .club
        lda zJoy                ; held: left / right aim, up / down clubs
        beq .a5
        ldx zRep
        dex
        bpl .a6
        and #3
        bne .club
        ldx #3
        ldy zJoy
        lda zAim
        cpy #8
        bcc .left
        cmp #33
        bpl .a6
        inc zAim
        jmp .a7
.left   cmp #-32
        bmi .a6
        dec zAim
.a7     stx zRep
        jmp .a0
.a5     ldx #0
.a6     stx zRep
        jmp .a1
.club   and #1                  ; up = more club
        tay
        ldx zClub
        cpx #13
        beq .range
        dey
        beq .up
        cpx #12
        beq .a1b
        inx
        bne .set
.up     dex
        bmi .a1b
.set    stx zClub
        jmp .new
.range  jsr Pg1
        ldx HUDR+gPutt
        dey
        bne .dn
        inx
        cpx #5
        bcs .a1b
        bcc .ps
.dn     dex
        bmi .a1b
.ps     txa
        sta HUDW+gPutt
.new    lda #8
        sta zRep
        lda #SFX_CLICK
        sta zSfxN
        CALL Hud
        jmp .a0
.a1b    jmp .a1

; the ball at the golfer's feet
        subroutine
ShowBal CALL Unmark
        lda #91
        sta zX+3
        jsr Pg1
        lda #2
        sta HUDW+gBlR
        jsr Pg0
        lda #2
        sta GW+gC0E+2
        rts

; message A, held for a second and a half
        subroutine
Say     sta tM
        CALL SayT
        subroutine
Say2    ldx #90
.y1     txa
        pha
        jsr Frame
        pla
        tax
        dex
        bne .y1
        rts

; --- default club for the distance ---------------------------------------
        subroutine
Caddie  lda zLie
        cmp #tGRN
        beq .putt
        CALL Yards
        lda zLie                ; rough costs about a fifth
        bne .c0
        lda tN
        lsr
        lsr
        clc
        adc tN
        sta tN
        bcc .c0
        inc tN+1
.c0     ldx #12
.c1     lda tN+1
        bne .c2
        lda ClubB,x
        cmp tN
        bcs .c3
.c2     dex
        bne .c1
.c3     stx zClub
        rts
.putt   lda #13
        sta zClub
        CALL Yards
        ldx #0
        lda #2
.c4     cmp tN
        bcs .c5
        asl
        inx
        cpx #4
        bne .c4
.c5     jsr Pg1
        txa
        sta HUDW+gPutt
        rts
ClubB   .byte 235,215,200,185,175,165,154,142,130,118,104,85,65

; --- swing: hold to draw back, let go to swing, press again at impact ------
IMPX    = 40                    ; meter pixel of the impact point
        subroutine
Swing   jsr ShowBal
        jsr Pg1
        ldx #4
.w1     lda MetT,x
        sta HUDW+gMet,x
        dex
        bpl .w1
        lda #0
        sta HUDW+gPow
        sta HUDW+gErr
        lda #1
        sta HUDW+gMark
.back   jsr Frame
        jsr Pg1
        ldx HUDR+gPow
        bit zFire
        bpl .rel
        cpx #72
        bcs .rel
        inx
        txa
        sta HUDW+gPow
        jsr Cursor
        sta HUDW+gMark
        ldx zPose               ; the body follows the meter
        lda HUDR+gPow
        cmp BackT,x
        bcc .back
        inx
        jsr SetPose
        jmp .back
.rel    cpx #5                  ; a waggle, not a swing
        bcs .w2
        jsr Idle2
        pla                     ; aim again
        pla
        jmp Again
.w2     lda #SFX_SWISH
        sta zSfxN
        lda HUDR+gPow
        sta zRep                ; way down
        lda #128
        sta HUDW+gErr           ; no strike yet
.down   jsr Frame
        jsr Pg1
        dec zRep
        dec zRep
        lda zRep
        jsr Cursor
        bit zFire
        bvc .d1
        lda HUDR+gErr
        cmp #128
        bne .d1
        lda zRep                ; early is positive
        sta HUDW+gErr
.d1     ldx #10                 ; pose on the way down
        lda zRep
        bmi .dp
        cmp #6
        bcc .dp
        dex
        cmp #22
        bcc .dp
        dex
        cmp #46
        bcc .dp
        dex
.dp     cpx zPose
        bcc .d2
        beq .d2
        lda zClub               ; putters just swing through
        cmp #13
        bne .d3
        cpx #10
        bne .d2
.d3     jsr SetPose
.d2     jsr Pg1
        lda zClub
        cmp #13
        bne .d4
        lda zRep                ; putt: no timing needed
        beq .hit0
        bpl .down
.hit0   lda #0
        sta HUDW+gErr
        lda #SFX_PUTT
        bne .hit
.d4     lda zRep
        beq .d5
        bpl .down
.d5     lda HUDR+gErr
        cmp #128
        bne .d6
        lda zRep
        cmp #-10
        bpl .down
        lda SWCHB               ; never pressed: B difficulty forgives
        ldx zPlr
        bne .d7
        asl
.d7     asl
        bcs .d8
        lda #0
        sta HUDW+gErr
        beq .snd
.d8     lda zRep
.d6     jsr Clip
        sta HUDW+gErr
.snd    lda #SFX_HIT
.hit    sta zSfxN
        lda #10
        cmp zPose
        beq .h9
        tax
        jsr SetPose
.h9     jsr Pg0
        lda #3
        sta GW+gSwT
        jsr Idle2
        rts
        subroutine
Again   jmp Aim

; timing error: perfect within 2, at most +-12, worse when overswinging.
; early = hook (left), late = slice (right)
        subroutine
Clip    eor #$FF
        clc
        adc #1
        tax
        bmi .n1
        cpx #2
        bcc .n0
        cpx #13
        bcc .n2
        ldx #12
        bne .n2
.n1     cpx #-1
        bcs .n0
        cpx #-12
        bcs .n2
        ldx #-12
.n2     lda HUDR+gPow
        cmp #67
        txa
        bcc .n3
        cmp #$80
        ror
        sta tM
        txa
        clc
        adc tM
.n3     rts
.n0     lda #0
        rts

        subroutine
SetPose stx zPose
        CALL Pose
        rts
        subroutine
Idle2   jsr Pg1
        ldx #4
        lda #0
        sta HUDW+gMtr
.j1     sta HUDW+gMet,x
        dex
        bpl .j1
        rts
        subroutine
Cursor  sta tM                  ; A = power -> zMeter, and in A
        cmp #$80
        ror
        clc
        adc tM
        clc
        adc #IMPX
        sta HUDW+gMtr
        rts
MetT    .byte $06,$EF,$DF,$3E,cMETER
BackT   .byte 5,14,26,38,50,62,255,255
RFirst  .byte 0,0,9
RLast   .byte 17,8,17
DemoP   .byte 0,1,2,3,4,5,6,7,8,9,10,11,12,13,14
DemoT   .byte 120,5,5,5,5,6,16,3,3,2,2,3,4,5,110
DEMON   = 15
        include "holes6.inc"
        BANKEND 6
