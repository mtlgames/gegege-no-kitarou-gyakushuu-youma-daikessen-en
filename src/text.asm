; English text: a variable-width drawer in place of the game's 12x12 cell drawer. Formats: docs/re/text.md.
; build.py assembles this over the EXE in the disc tree (relative path, see build.py).
.psx
.open "SLPM_872.86", 0x8001F800

FONT        equ 0x8019F800   ; section 0x12 of archive entry 0: 32-byte glyph records (tools/entext.py font_section)
BUFFERS     equ 0x801A0800   ; one 0x2000-byte bitmap per slot, in the space the 630 Japanese glyphs used
LOAD_IMAGE  equ 0x800D9044   ; LoadImage(rect, data): queued, so the data must stay valid after the call
LINE_BYTES  equ 128          ; 256 px at 4bpp
ROWS        equ 12           ; glyph and line height

; The original drew glyph by glyph: 0x80033818 (string, slot) called 0x80033794 (glyph, column, row, slot).
; Its only caller is the string-table lookup at 0x80033758, which now calls draw_text.
.org 0x8003377C
    jal     draw_text

; draw_text(a0 = string, a1 = slot): compose the slot's 256x64 bitmap in RAM, then upload it once.
; Bytes: 0 = end, 0x0A = new line, 0x01 nn = set x to nn px, 0x20.. = glyph (code - 0x20).
.org 0x80033794
.area 0x8003393C - 0x80033794, 0
draw_text:
    addiu   sp, sp, -0x20
    sw      ra, 0x18(sp)
    sll     t0, a1, 13
    li      t1, BUFFERS
    addu    t9, t0, t1            ; t9 = this slot's bitmap
    sll     v0, a1, 6             ; VRAM rect: (512, slot * 64) 64 halfwords x 64 rows
    li      v1, 512
    sh      v1, 0x10(sp)
    sh      v0, 0x12(sp)
    li      v0, 64
    sh      v0, 0x14(sp)
    sh      v0, 0x16(sp)
    move    t0, t9
    addiu   t1, t9, 0x2000
@@clear:
    addiu   t0, t0, 4
    bne     t0, t1, @@clear
    sw      zero, -4(t0)
    move    t3, t9                ; t3 = bitmap address of the current line
    move    t2, zero              ; t2 = x in px

@@next:
    lbu     v0, 0(a0)
    addiu   a0, a0, 1
    beqz    v0, @@upload
    addiu   v1, v0, -0x20
    bgez    v1, @@glyph
    li      t0, 1
    beq     v0, t0, @@set_x
    nop
    addiu   t3, t3, ROWS * LINE_BYTES   ; new line
    b       @@next
    move    t2, zero
@@set_x:
    lbu     t2, 0(a0)
    b       @@next
    addiu   a0, a0, 1

@@glyph:
    sll     v1, v1, 5
    li      t0, FONT
    addu    v1, v1, t0            ; v1 = glyph row: 12 halfwords, bit 0 = leftmost dot; advance at +24
    lbu     t7, 24(v1)
    move    t5, t3                ; t5 = bitmap address of the row
    li      t6, ROWS
@@row:
    lhu     t0, 0(v1)
    addiu   v1, v1, 2
    move    t1, t2                ; t1 = x of the dot
@@dot:
    beqz    t0, @@row_end
    sltiu   v0, t1, 256
    beqz    v0, @@row_end         ; clip at the right edge of the bitmap
    andi    v0, t0, 1
    beqz    v0, @@blank
    srl     t0, t0, 1
    srl     v0, t1, 1
    addu    v0, v0, t5
    andi    t4, t1, 1
    sll     t4, t4, 2             ; the left dot of a pair is the low nibble
    li      a2, 0x0F
    lbu     a3, 0(v0)
    sllv    a2, a2, t4
    or      a3, a3, a2
    sb      a3, 0(v0)
@@blank:
    b       @@dot
    addiu   t1, t1, 1
@@row_end:
    addiu   t6, t6, -1
    bnez    t6, @@row
    addiu   t5, t5, LINE_BYTES
    b       @@next
    addu    t2, t2, t7

@@upload:
    addiu   a0, sp, 0x10
    jal     LOAD_IMAGE
    move    a1, t9
    lw      ra, 0x18(sp)
    addiu   sp, sp, 0x20
    jr      ra
    nop
.endarea

.close
