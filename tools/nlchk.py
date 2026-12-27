import sys,struct,random;sys.path.insert(0,'tools');import nameplate as Q
from capstone import *
md=Cs(CS_ARCH_SH,CS_MODE_SH2|CS_MODE_BIG_ENDIAN)
O=open('work/orig1/0.BIN','rb').read()[0x11EEC:0x11F3C];N=Q.newline(O);B=0x6015EEC
sx=lambda v,n:(v&((1<<n)-1))-((v>>(n-1)&1)<<n)
def run(code,mem):
    M=dict(mem);R=[random.getrandbits(32) for _ in range(16)];R[15]=0x6001000;S=list(R);PR=0x1234;T=0;pc=B;calls=0;dl=None
    def rd(a,n):
        assert a%n==0
        if B<=a<B+80:return int.from_bytes(code[a-B:a-B+n],'big')
        return int.from_bytes(bytes(M[a+i] for i in range(n)),'big')
    def wr(a,v,n):
        for i,x in enumerate((v&((1<<8*n)-1)).to_bytes(n,'big')):M[a+i]=x
    while 1:
        w=rd(pc,2);n=w>>8&15;m=w>>4&15;d=w&15;h=w>>12;nx=pc+2;j=None
        if w==9:pass
        elif w&0xF00F==0x2006:R[n]-=4;wr(R[n],R[m],4)
        elif w&0xF00F==0x2001:wr(R[n],R[m],2)
        elif w&0xF0FF==0x4022:R[n]-=4;wr(R[n],PR,4)
        elif w&0xF0FF==0x4026:PR=rd(R[n],4);R[n]+=4
        elif w&0xF00F==0x6006:v=rd(R[m],4);R[m]+=4;R[n]=v
        elif w&0xF00F==0x6003:R[n]=R[m]
        elif w&0xF00F==0x6001:R[n]=sx(rd(R[m],2),16)&0xFFFFFFFF
        elif w&0xF00F==0x6000:R[n]=sx(rd(R[m],1),8)&0xFFFFFFFF
        elif w&0xF00F==0x600C:R[n]=R[m]&255
        elif w&0xF00F==0x600D:R[n]=R[m]&65535
        elif h==0xD:R[n]=rd((pc&~3)+4+(w&255)*4,4)
        elif h==7:R[n]=(R[n]+sx(w&255,8))&0xFFFFFFFF
        elif w&0xF00F==0x300C:R[n]=(R[n]+R[m])&0xFFFFFFFF
        elif w&0xF00F==0x3006:T=R[n]>R[m]
        elif w>>8==0x85:R[0]=sx(rd(R[m]+d*2,2),16)&0xFFFFFFFF
        elif w>>8==0x84:R[0]=sx(rd(R[m]+d,1),8)&0xFFFFFFFF
        elif w>>8==0x81:wr(R[m]+d*2,R[0],2)
        elif w>>8==0x8B:nx=pc+4+2*sx(w&255,8) if not T else nx
        elif w>>8==0x8F:j=pc+4+2*sx(w&255,8) if not T else pc+4
        elif w&0xF0FF==0x400B:PR=pc+4;assert R[n]==0x6015E98;calls+=1;j=PR
        elif w==0x000B:j=PR
        else:raise SystemExit('모르는 명령 %04X @%x'%(w,pc))
        if dl is not None:
            pc=dl;dl=None
            if pc==0x1234:break
        else:pc=nx
        if j is not None:dl=j;pc=nx if nx==pc else pc
    assert R[8:]==S[8:]
    return calls,{a:v for a,v in M.items() if 0x60D84C0<=a<0x60D84E0}
for a in range(0,52,2):
    i=next(md.disasm(N[a:a+2],B+a));print('%x %s %s'%(B+a,i.mnemonic,i.op_str),end=' | ')
print();hit=0
for q in range(3000):
    mem={a:random.getrandbits(8) for a in range(0x60D84C0,0x60D84E0)};mem.update({a:0 for a in range(0x6000F00,0x6001000)})
    y=random.randrange(0,230);mem[0x60D84C4],mem[0x60D84C5]=0,y;mem[0x60D84D2],mem[0x60D84D3]=0,198;mem[0x60D84C6]=random.choice((16,19,23,200))
    a,b=run(O,mem),run(N,mem);hit+=a[0]
    e=dict(a[1]);e[0x60D84CE],e[0x60D84CF]=mem[0x60D84C8],mem[0x60D84C9];assert a[0]==b[0] and e==b[1]
print('3000번 비교: 84CE 말고 모두 같음, 화면 지움 갈래',hit)
