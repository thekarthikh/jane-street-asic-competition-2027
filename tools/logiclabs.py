#!/usr/bin/env python3
"""Assembler, disassembler, and independent cycle-accurate LogicLabs model."""
from dataclasses import dataclass, field
import argparse, re

OPS = {n:i for i,n in enumerate("NOP SET MOV ADD SUB AND OR XOR SHL SHR IN WAIT DELAY JMP JZ JNZ LOOP WAIT_EDGE CAPTURE HALT OUT OUT_IO SETDIR XCHG".split())}
REG = re.compile(r"R([0-9]|1[0-5])$", re.I)

def number(s, symbols):
    s=s.strip(); return symbols[s] if s in symbols else int(s, 0)
def reg(s):
    m=REG.fullmatch(s.strip());
    if not m: raise ValueError(f"expected register, got {s}")
    return int(m.group(1))

def encode(op, rd=0, ra=0, rb=0, imm=0):
    if not 0 <= imm < 256: raise ValueError(f"8-bit immediate out of range: {imm}")
    if rb > 7: raise ValueError("third register is limited to R0..R7 by the compact encoding")
    return (OPS[op]<<19)|(rd<<15)|(ra<<11)|(rb<<8)|imm

def assemble(text):
    lines=[]; labels={}; pc=0
    for raw in text.splitlines():
        s=raw.split(';',1)[0].split('#',1)[0].strip()
        if not s: continue
        if ':' in s:
            lab,s=s.split(':',1); lab=lab.strip()
            if not re.fullmatch(r'[A-Za-z_]\w*',lab): raise ValueError(f"bad label: {lab}")
            labels[lab]=pc; s=s.strip()
        if s: lines.append(s); pc+=1
    out=[]
    for line in lines:
        parts=[x for x in re.split(r'[\s,]+',line) if x]; op=parts[0].upper(); a=parts[1:]
        if op not in OPS: raise ValueError(f"unknown opcode {op}")
        try:
            if op in {'NOP','HALT'}: word=encode(op)
            elif op=='SET': word=encode(op,reg(a[0]),imm=number(a[1],labels))
            elif op=='MOV': word=encode(op,reg(a[0]),ra=reg(a[1]))
            elif op in {'CAPTURE','OUT','OUT_IO','SETDIR'}: word=encode(op,reg(a[0]))
            elif op=='IN': word=encode(op,reg(a[0]),imm=number(a[1],labels) if len(a)>1 else 0)
            elif op in {'ADD','SUB','AND','OR','XOR','XCHG'}: word=encode(op,reg(a[0]),reg(a[1]),reg(a[2]) if len(a)>2 else 0)
            elif op in {'SHL','SHR','DELAY','JMP'}: word=encode(op,reg(a[0]) if op in {'SHL','SHR'} else 0,imm=number(a[1] if op in {'SHL','SHR'} else a[0],labels))
            elif op=='WAIT': word=encode(op,ra=reg(a[0]),imm=number(a[1],labels) if len(a)>1 else 0)
            elif op in {'JZ','JNZ','LOOP'}: word=encode(op,reg(a[0]),imm=number(a[1],labels))
            elif op=='WAIT_EDGE': word=encode(op,imm=number(a[0],labels))
            else: raise ValueError('unsupported operand form')
        except (IndexError,ValueError) as e: raise ValueError(f"line '{line}': {e}") from e
        out.append(word)
    return out

def disassemble(words):
    rev={v:k for k,v in OPS.items()}; out=[]
    for pc,w in enumerate(words):
        op=rev.get((w>>19)&31,'INVALID'); rd=(w>>15)&15; ra=(w>>11)&15; rb=(w>>8)&7; imm=w&255
        out.append(f"{pc:03}: {op:9} r{rd}, r{ra}, r{rb}, 0x{imm:02x}")
    return '\n'.join(out)

@dataclass
class VM:
    mem:list=field(default_factory=lambda:[0]*256); r:list=field(default_factory=lambda:[0]*16)
    pc:int=0; timer:int=0; timestamp:int=0; out:int=0; io_out:int=0; io_oe:int=0; edge_last:int=0; halted:bool=False
    def step(self, ui=0, uio=0):
        self.timestamp=(self.timestamp+1)&255
        if self.halted or self.timer: self.timer=(self.timer-1)&255 if self.timer else 0; return
        w=self.mem[self.pc]; self.pc=(self.pc+1)&255; op=(w>>19)&31; rd=(w>>15)&15; ra=(w>>11)&15; rb=(w>>8)&7; imm=w&255
        if op==OPS['SET']: self.r[rd]=imm
        elif op==OPS['MOV']: self.r[rd]=self.r[ra]
        elif op==OPS['ADD']: self.r[rd]=(self.r[ra]+self.r[rb])&255
        elif op==OPS['SUB']: self.r[rd]=(self.r[ra]-self.r[rb])&255
        elif op==OPS['AND']: self.r[rd]=self.r[ra]&self.r[rb]
        elif op==OPS['OR']: self.r[rd]=self.r[ra]|self.r[rb]
        elif op==OPS['XOR']: self.r[rd]=self.r[ra]^self.r[rb]
        elif op==OPS['SHL']: self.r[rd]=(self.r[ra]<<imm)&255
        elif op==OPS['SHR']: self.r[rd]=self.r[ra]>>imm
        elif op==OPS['IN']: self.r[rd]=uio if imm&1 else ui
        elif op==OPS['WAIT']:
            if (uio if imm&1 else ui) != self.r[ra]: self.pc=(self.pc-1)&255
        elif op==OPS['DELAY']: self.timer=imm
        elif op==OPS['JMP']: self.pc=imm
        elif op==OPS['JZ'] and self.r[rd]==0: self.pc=imm
        elif op==OPS['JNZ'] and self.r[rd]!=0: self.pc=imm
        elif op==OPS['LOOP']:
            if self.r[rd]: self.r[rd]=(self.r[rd]-1)&255; self.pc=imm
        elif op==OPS['WAIT_EDGE']:
            bit=1 << (imm & 7)
            if (uio & bit) == (self.edge_last & bit): self.pc=(self.pc-1)&255
            else: self.edge_last=(self.edge_last & ~bit) | (uio & bit)
        elif op==OPS['CAPTURE']: self.r[rd]=self.timestamp
        elif op==OPS['HALT']: self.halted=True
        elif op==OPS['OUT']: self.out=self.r[rd]
        elif op==OPS['OUT_IO']: self.io_out=self.r[rd]
        elif op==OPS['SETDIR']: self.io_oe=self.r[rd]
        elif op==OPS['XCHG']: self.r[rd],self.r[ra]=self.r[ra],self.r[rd]
        elif op>=len(OPS): self.halted=True

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('file'); ap.add_argument('--disassemble',action='store_true'); ap.add_argument('--hex',action='store_true'); ns=ap.parse_args()
    text=open(ns.file,encoding='utf-8').read(); words=[int(x,16) for x in text.split()] if ns.disassemble else assemble(text)
    print(disassemble(words) if ns.disassemble else '\n'.join(f'{w:06x}' for w in words))
if __name__=='__main__': main()
