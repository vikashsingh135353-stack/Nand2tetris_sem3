// Box.asm  -- K = 25
// Black box while any key pressed. Starts at row 25, 20 rows tall,
// 16*((25 mod 4)+1) = 32 pixels wide (2 words).
// First word address = SCREEN + 32*25 = 16384 + 800 = 17184

(LOOP)
    @KBD
    D=M
    @BLACK
    D;JNE           // key pressed -> black
    @color
    M=0             // no key -> white
    @DRAW
    0;JMP
(BLACK)
    @color
    M=-1            // all 16 bits set
(DRAW)
    @17184
    D=A
    @addr
    M=D             // addr = start of row 25
    @20
    D=A
    @rows
    M=D             // rows = 20
(ROWLOOP)
    @color
    D=M
    @addr
    A=M
    M=D             // first word of the row
    A=A+1
    M=D             // second word of the row
    @30
    D=A
    @addr
    M=D+M           // addr += 30 (+2 already covered) -> next row (+32)
    @rows
    MD=M-1
    @ROWLOOP
    D;JGT
    @LOOP
    0;JMP
