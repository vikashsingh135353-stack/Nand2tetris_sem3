// Box.asm  (K = 25)
// While any key is pressed a black box is shown; on release it disappears.
//
// Box: starts at row 25, is 20 rows tall (rows 25 to 44),
//      and 16 * ((25 mod 4) + 1) = 32 pixels = 2 words wide.
// First word = SCREEN + 32*25 = 16384 + 800 = 17184

(MAIN)
    @KBD
    D=M          // D = key code (0 means no key)
    @PRESSED
    D;JNE
    @color
    M=0          // no key: paint white
    @DRAW
    0;JMP

(PRESSED)
    @color
    M=-1         // key down: paint black (all 16 bits are 1)

(DRAW)
    @SCREEN
    D=A
    @800         // 32 words per row * row 25
    D=D+A
    @addr
    M=D          // addr = first word of row 25
    @20
    D=A
    @rows
    M=D          // rows still to paint

(ROW)
    @color
    D=M
    @addr
    A=M
    M=D          // left word of this row
    @addr
    A=M+1
    M=D          // right word of this row
    @32
    D=A
    @addr
    M=D+M        // go down one row
    @rows
    MD=M-1
    @ROW
    D;JGT        // more rows left?

    @MAIN        // check the keyboard again
    0;JMP
