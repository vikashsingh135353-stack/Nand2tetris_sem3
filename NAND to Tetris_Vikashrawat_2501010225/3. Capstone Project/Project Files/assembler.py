#!/usr/bin/env python3
"""Hack assembler (Nand to Tetris). K=25 -> extra feature: clear error messages with line numbers.
Usage: python assembler.py Prog.asm   (writes Prog.hack)"""
import sys

COMP = {'0':'0101010','1':'0111111','-1':'0111010','D':'0001100','A':'0110000','!D':'0001101',
 '!A':'0110001','-D':'0001111','-A':'0110011','D+1':'0011111','A+1':'0110111','D-1':'0001110',
 'A-1':'0110010','D+A':'0000010','D-A':'0010011','A-D':'0000111','D&A':'0000000','D|A':'0010101',
 'M':'1110000','!M':'1110001','-M':'1110011','M+1':'1110111','M-1':'1110010','D+M':'1000010',
 'D-M':'1010011','M-D':'1000111','D&M':'1000000','D|M':'1010101'}
DEST = {'':'000','M':'001','D':'010','MD':'011','A':'100','AM':'101','AD':'110','AMD':'111'}
JUMP = {'':'000','JGT':'001','JEQ':'010','JGE':'011','JLT':'100','JNE':'101','JLE':'110','JMP':'111'}
SYMS = {'SP':0,'LCL':1,'ARG':2,'THIS':3,'THAT':4,'SCREEN':16384,'KBD':24576}
SYMS.update({f'R{i}': i for i in range(16)})

class AsmError(Exception):
    pass

def clean(line):
    return line.split('//')[0].replace(' ', '').replace('\t', '').strip()

def valid_symbol(s):
    return s != '' and not s[0].isdigit() and all(c.isalnum() or c in '_.$:' for c in s)

def assemble_c(code):
    dest, comp, jump = '', code, ''
    if '=' in code:
        dest, comp = code.split('=', 1)
    if ';' in comp:
        comp, jump = comp.split(';', 1)
    if dest not in DEST:
        raise AsmError('invalid destination "%s"' % dest)
    if comp not in COMP:
        # allow commuted forms like A+D, M+D, A&D ...
        alt = None
        for op in '+&|':
            if op in comp:
                a, b = comp.split(op, 1)
                alt = b + op + a
        if alt in COMP:
            comp = alt
        else:
            raise AsmError('invalid computation "%s"' % comp)
    if jump not in JUMP:
        raise AsmError('invalid jump "%s"' % jump)
    return '111' + COMP[comp] + DEST[dest] + JUMP[jump]

def assemble(path):
    out_path = path.rsplit('.', 1)[0] + '.hack'
    errors = []
    lines = []                      # (source line number, cleaned text)
    with open(path) as f:
        for n, raw in enumerate(f, 1):
            c = clean(raw)
            if c:
                lines.append((n, c))

    # ---------- First reading: labels ----------
    table = dict(SYMS)
    rom = 0
    instrs = []
    for n, c in lines:
        if c.startswith('('):
            if not c.endswith(')') or not valid_symbol(c[1:-1]):
                errors.append('Line %d: invalid label "%s"' % (n, c))
            elif c[1:-1] in table:
                errors.append('Line %d: label "%s" already defined' % (n, c[1:-1]))
            else:
                table[c[1:-1]] = rom
        else:
            instrs.append((n, c))
            rom += 1

    # ---------- Second reading: translate ----------
    nxt = 16
    result = []
    for n, c in instrs:
        try:
            if c[0] == '@':
                s = c[1:]
                if s == '':
                    raise AsmError('empty A-instruction')
                if s.isdigit():
                    v = int(s)
                    if v > 32767:
                        raise AsmError('address %d too large (max 32767)' % v)
                elif valid_symbol(s):
                    if s not in table:
                        table[s] = nxt
                        nxt += 1
                    v = table[s]
                else:
                    raise AsmError('invalid instruction "%s"' % c)
                result.append(format(v, '016b'))
            else:
                result.append(assemble_c(c))
        except AsmError as e:
            errors.append('Line %d: %s' % (n, e))

    if errors:
        for e in sorted(errors, key=lambda x: int(x.split(':')[0].split()[1])):
            print(e)
        print('Assembly failed: %d error(s). No .hack file written.' % len(errors))
        return False
    with open(out_path, 'w') as f:
        f.write('\n'.join(result) + '\n')
    print('OK: %s -> %s (%d instructions)' % (path, out_path, len(result)))
    return True

if __name__ == '__main__':
    if len(sys.argv) != 2:
        print('Usage: python assembler.py Prog.asm')
        sys.exit(1)
    sys.exit(0 if assemble(sys.argv[1]) else 1)
