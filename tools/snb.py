# SNB 대본 해석: 머리 0x120(u16 144칸, 실제 위치 = 값*2+0x120) + 명령(00/FD/FE/FF 뒤 명령 번호) + 글자(<=EF 한 바이트, 그 위 두 바이트: 번호=(코드+0x10F0)&FFFF)
import struct,glob,os,collections
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
X=open(R+'/work/orig1/0.BIN','rb').read(); T=0x13664-0x4000
LEN={0x1A0:1,0x1A4:2,0x1A8:3,0x1B8:4,0x1BC:5,0x1C0:6,0x29A:0,0x1C4:'P',0x204:'P',0x244:'C',0x260:'L'}
CMD={3+i:LEN[struct.unpack_from('>H',X,T+i*2)[0]] for i in range(0xD0)}
CMD[0x11]='L' # 실제 자료는 인자 바로 뒤부터 u16 목록(FFFF 끝) — 자료로 확인
def parse(b,o=0x120):
    out=[]
    while o<len(b):
        c=b[o]
        if c==0x0F: out.append((o,'nop',b'')); o+=1; continue
        if c in(0,0xFD,0xFE,0xFF):
            if o+1>=len(b): out.append((o,'end',b[o:])); break
            m=b[o+1]; n=CMD.get(m,0); p=o+2
            if n in('P','L'):
                q=p+(n=='P')
                while q+1<len(b) and b[q:q+2]!=b'\xff\xff': q+=2
                q+=2
            elif n=='C':
                q=p+3
                while q<len(b) and b[q]: q+=1
                q+=4
            else: q=p+n
            out.append((o,(c,m),b[p:q])); o=q; continue
        if c<=0xEF: out.append((o,'t',c)); o+=1
        else: out.append((o,'t',(struct.unpack_from('>H',b,o)[0]+0x10F0)&0xFFFF)); o+=2
    return out,o
if __name__=='__main__':
    import gsf; F=gsf.fonts(); tot=collections.Counter(); cm=collections.Counter(); bad=0; seen={}
    for d in(1,2):
        for p in sorted(glob.glob(f'{R}/work/orig{d}/*.SNB')):
            b=open(p,'rb').read(); nm=os.path.basename(p)[:-4]
            if b in seen.values(): continue
            seen[(d,nm)]=b
            r,e=parse(b); st={x[0] for x in r}
            tb={v*2+0x120 for v in struct.unpack_from('>144H',b)}; miss=[t for t in tb if t not in st and t<len(b)]
            js=[(x[0],struct.unpack('>H',x[2][:2])[0]*2+0x120) for x in r if isinstance(x[1],tuple) and x[1][1] in(8,) and len(x[2])>=2]
            jm=[(hex(a),hex(t)) for a,t in js if t not in st]
            fk=(d,nm if (d,nm) in F else nm[0]); n=len(F[fk]) if fk in F else 0
            t=[x[2] for x in r if x[1]=='t']; tot[d]+=len(t)
            for x in r:
                if isinstance(x[1],tuple): cm[x[1]]+=1
            print(d,nm,len(b),'글자',len(t),'최대번호',max(t,default=0),'/',fk,n,'표 어긋남',len(miss),'점프',len(js),'어긋남',len(jm),jm[:3])
    print(tot,sum(tot.values())); print({f'{a:02x}{b:02x}':n for (a,b),n in cm.most_common()})
