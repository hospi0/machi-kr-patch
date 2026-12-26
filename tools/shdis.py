# SH-2 역어셈블: python tools/dis.py 시작 끝 (0.BIN = 0x06004000)
import sys,struct,os
from capstone import *
B=0x06004000; b=open(os.path.dirname(__file__)+'/../work/orig1/0.BIN','rb').read()
def dis(a,e,b=b,B=B):
    md=Cs(CS_ARCH_SH,CS_MODE_SH2|CS_MODE_BIG_ENDIAN)
    while a<e:
        c=b[a-B:a-B+2]; w,=struct.unpack('>H',c); r=list(md.disasm(c,a)); s=(r[0].mnemonic+' '+r[0].op_str) if r else '.word'
        x=''
        if w>>12==0xD: p=(a&~3)+4+(w&255)*4; x='= %08X @%08X'%(struct.unpack('>I',b[p-B:p-B+4])[0],p)
        if w>>12==9: p=a+4+(w&255)*2; x='= %04X'%struct.unpack('>H',b[p-B:p-B+2])[0]
        print('%08X %04X %-28s %s'%(a,w,s,x)); a+=2
if __name__=='__main__': dis(int(sys.argv[1],16),int(sys.argv[2],16))
