; ========================================================================
;  Zero page ($80-$FF)
; ========================================================================
        seg.u ZP
        org $80
zBank   ds 1            ; ROM bank in the lower window
zRP     ds 1            ; RAM page (0-3) at F800/F900
zVec    ds 2            ; far-call vector
zBusy   ds 1            ; not 0: HUD off, its time goes to computing
zPhase  ds 1            ; 0 = overscan, 1 = vertical blank
zFrame  ds 1            ; frame counter
zShown  ds 1            ; set to 1 each time a picture has been drawn
zNusG0  ds 1            ; NUSIZ0 / NUSIZ1 in the golfer zone
zNusG1  ds 1
zClubHM ds 1            ; first club motion
zX      ds 5            ; pixel of P0 P1 M0 M1 BL at the top of the scene
zBallSk ds 1            ; ball row in the sky (1-14), 0 = none
zSeed   ds 2            ; random numbers
; input
zJoy    ds 1            ; current player's stick, 1 = pressed: RLDU....
zFire   ds 1            ; bit7 held, bit6 newly pressed
zJoyN   ds 1            ; directions pushed since the last frame
zSel    ds 1            ; SELECT newly pressed
zJoyL   ds 1            ; directions pushed, collected by FrameStep
zRep    ds 1            ; auto-repeat counter
; game
zHole   ds 1            ; 0-17
zPlr    ds 1            ; 0/1
zClub   ds 1
zZoom   ds 1            ; view scale exponent + 1 (0 = two units per yard)
zAng    ds 1            ; view heading, 256 = full circle, 0 = +z
zCos    ds 1            ; |cos|, |sin| of the heading, 255 = 1.0
zSin    ds 1
zTilt   ds 1            ; ground tilt (signed, 1/256 per unit)
zAim    ds 1            ; aiming mark, pixel
zLie    ds 1            ; ground type under the ball
zPose   ds 1            ; golfer frame
zSfxN   ds 1            ; sound effect to start
zPinX   ds 2            ; pin, view space
zPinZ   ds 2
zNC     ds 1            ; circles in the current view - 1
zSgn    ds 1
zHudY   ds 1
zHudT   ds 2
WORK    = .
        ; WORK .. STACKLO-1 : scratch, owned by whichever module is running
STACKLO = $E3

; ------------------------------------------------------------------------
; RAM page 1: HUD bitmap + game state that outlives a shot
; ------------------------------------------------------------------------
HUDR    = $F900
HUDW    = $F800
HUDH    = 24            ; text lines: 3 rows of 8
gHUD    = 0             ; 6 columns x 24 lines
gScore  = 144           ; 18 x 2
gBall   = 180           ; per player: x lo, x hi, z lo, z hi (1/16 yard)
gStrk   = 188           ; strokes this hole, per player
gDone   = 190           ; holed out flag, per player
gTotal  = 192           ; running total vs par, per player (signed)
gHonor  = 194           ; player with the honour
gOld    = 195           ; previous position (4) for penalties
gMtr    = 200           ; meter cursor and mark (pixel, 0 = hidden)
gMark   = 201
gSky    = 202           ; sky pattern
gSelO   = 203           ; last state of SELECT
gWind   = 204           ; wind direction (0-255), speed
gLieP   = 206           ; lie, per player
gMet    = 208           ; meter playfield bytes (4) + track colour
gMetC   = 212
kA      = 213           ; 9: acceleration x y z (8.16 per frame)
kThr    = 222           ; 2: rolling stops below this speed (8.8)
kCup    = 224           ; cup radius (view units)
kFst    = 225           ; 2: too fast for the cup (8.8)
gBlR    = 227           ; rows where M1 is switched on: ball, shadow
gShR    = 228
gShC    = 229           ; colours that the shadow replaced
gShD    = 255
gWX     = 230           ; wind in view space, signed
gWZ     = 231
gSX     = 232           ; green slope in view space, signed (follows gWX, gWZ)
gSZ     = 233
gPow    = 234           ; power 0-72 (64 = full)
gErr    = 235           ; timing error, pixels
gPutt   = 236           ; putter range 0-4
gNPl    = 237           ; players - 1
sMus    = 238           ; sound: tune position, ticks left,
sMusT   = 239
sSfx    = 240           ; effect, its step and ticks
sSfxP   = 241
sSfxT   = 242
gHC     = 243           ; 3: text row colours, bottom to top
gDist   = 246           ; 2: distance to the pin (1/16 yard)
gWArr   = 248           ; wind and slope arrows, relative to the view
gSArr   = 249
gPar    = 250           ; par of this hole
gFirst  = 251           ; first and last hole of the round
gLast   = 252
gPage   = 253           ; title text page
gSStr   = 254           ; slope of the green, 0-4
gRound  = 199           ; 18 holes, front nine, back nine
sBas    = kA            ; bass line (never during a shot)
sBasT   = kA+1
sBasF   = kA+2
; RAM page 0 (golfer): free bytes behind the sky colours
gLegs   = 196           ; legs now unpacked (255 = none)
gSwT    = 197           ; frames until the next pose
gSkyY   = 198           ; 14: playfield row for each sky row
gSkyC   = 212           ; 14: its colour
; RAM page 3
gTxt    = cFREE3        ; 36 characters for DrawTxt

; ------------------------------------------------------------------------
; RAM pages 2 and 3: view-space circles for the current view
; ------------------------------------------------------------------------
MAXC    = 48
cZLO    = 0             ; page 2: first / last z (units of 8)
cZHI    = 48
cCZL    = 96            ; centre z
cCZH    = 144           ; centre z high (bits 0-4), type in bits 5-7
cFREE2  = 192           ; 64 bytes: tree line heights etc.
cCXL    = 0             ; page 3: log2 |centre x| (8.8), bit 7 of hi = negative
cCXH    = 48
cRL     = 96            ; log2 radius
cRH     = 144
cFREE3  = 192
