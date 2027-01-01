; ------------------------------------------------------------------------
        mac CALL                ; far call: CALL label
        lda #<{1}
        ldx #>{1}
        ldy #[BK_{1}]
        jsr FarCall
        endm
        mac NOP3                ; 3-cycle nop (reads zero page)
        .byte $04,$80
        endm
        mac BANKORG             ; BANKORG n
        seg CODE
        org  [{1}]*$800
        rorg $F000
        endm
        mac BANKEND
.used   set . - $F000
        if .used > $800
        echo "*** BANK", [{1}], "OVERFLOW BY", [.used-$800]d
        err
        endif
        echo "bank", [{1}]d, "free", [$800-.used]d
        ds $800-.used, $FF
        endm
        mac PAGE                ; select RAM page n
        lda #[{1}]
        sta zRP
        sta RPAGE0+[{1}]
        endm
        mac PAGEX               ; the same for a few instructions: no Yield before
        sta RPAGE0+[{1}]        ; the next PAGE
        endm
        mac NOCROSS             ; assert that label..here stays in one page
        if >{1} != >[.-1]
        echo "*** page crossing at", {1}
        err
        endif
        endm
