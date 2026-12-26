# 대본 다시 조립: 위치값을 전부 토큰 번호(라벨)로 바꿨다가 새 위치로 다시 씀
import sys,struct,glob,os; sys.path.insert(0,'tools'); import snb
def slots(k,a):
    if not isinstance(k,tuple): return []
    m=k[1]
    if m==5: return [2]  # 0C 의 인자는 표시번호·파일 이름(ASCII)·장면 번호라 위치 아님
    if m==8: return [0]
    if m in(0x0A,0x0B): return [3]
    if m==0x11: return [i for i in range(4,len(a)-2,2)]
    if m==0x24: return [i for i in range(0,len(a)-2,2)]
    return []
def load(b):
    r,_=snb.parse(b); ix={x[0]:i for i,x in enumerate(r)}; ix[len(b)]=len(r); bad=[]
    def lab(v,w):
        t=v*2+0x120
        if t not in ix: bad.append((w,hex(t))); return None
        return ix[t]
    hd=[(v,lab(v,'머리') if v*2+0x120<=len(b) else None) for v in struct.unpack_from('>144H',b)]
    toks=[]
    for o,k,a in r:
        if k=='t': toks.append(('t',a,[],o)); continue
        toks.append((k,a,[(s,lab(struct.unpack_from('>H',a,s)[0],'%02X@%x'%(k[1],o))) for s in slots(k,a)],o))
    return hd,toks,bad
def enc(n): return bytes([n]) if n<=0xEF else struct.pack('>H',(n-0x10F0)&0xFFFF)
def save(hd,toks,need=None):
    # 라벨이 걸린 토큰은 짝수 위치(값*2) → 필요하면 앞에 0F(무시) 채움
    tg={l for _,l in hd if l is not None}|{l for t in toks for _,l in t[2] if l is not None}
    body=bytearray(); pos=[]
    for i,(k,a,s,o) in enumerate(toks):
        if i in tg and len(body)&1: body.append(0x0F)
        pos.append(len(body))
        if k=='t': body+=enc(a)
        elif k=='nop': body.append(0x0F)
        elif k=='end': body+=a
        else: body+=bytes(k)+a
    pos.append(len(body)); assert len(body)//2<=65536,('대본이 128KB 를 넘음',len(body))
    for i,(k,a,s,o) in enumerate(toks):
        for q,l in s:
            if l is not None: struct.pack_into('>H',body,pos[i]+2+q,pos[l]//2)
    return struct.pack('>144H',*[pos[l]//2 if l is not None else v for v,l in hd])+bytes(body)
if __name__=='__main__':
    ok=0; B=0
    for p in sorted(glob.glob('work/orig[12]/*.SNB')):
        b=open(p,'rb').read(); h,t,bad=load(b); n=save(h,t); ok+=n==b; B+=len(bad)
        if n!=b or bad: print(p,'같음' if n==b else '다름',len(b),len(n),'어긋난 위치값',len(bad),bad[:4])
    print('왕복 같음',ok,'/ 전체, 어긋남',B)
