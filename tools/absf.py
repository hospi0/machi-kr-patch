# 배경 그림 *.ABS: 머리 u32 위치표(0 끝) = 연출표 · 팔레트들(각 512바이트 BGR555) · 그림들
# 그림 = u16 x,y,폭,높이,팔레트 번호?,? + u32 압축 길이 + 묶음(00~7F n → 다음 값 n+2번, 81~FF → 256-n개 그대로, 80 = 끝 채움)
import struct,numpy as np
def unpack(b,o,end,n):
    r=bytearray()
    while len(r)<n and o<end:
        c=b[o]; o+=1
        if c==128: break
        if c<128: r+=bytes([b[o]])*(c+2); o+=1
        else: r+=b[o:o+256-c]; o+=256-c
    return bytes(r),o
def load(b):
    T=[]; i=0
    while (v:=struct.unpack_from('>I',b,i)[0]): T.append(v); i+=4
    p0,p1=T[1],T[2]; P=[]
    for o in range(p0,p1-511,512):
        q=np.frombuffer(b[o:o+512],'>u2').astype(int); P.append(np.stack([(q&31)*255//31,(q>>5&31)*255//31,(q>>10&31)*255//31],1).astype('u1'))
    I=[]
    for k in range(2,len(T)):
        o=T[k]; h=struct.unpack_from('>6HI',b,o)
        if h[4]>>15: I.append((o,h,b[o+16:o+16+h[2]*h[3]],h[6])); assert h[6]==h[2]*h[3]; continue      # 압축 안 함
        d,e=unpack(b,o+16,o+16+h[6],h[2]*h[3]); I.append((o,h,d,h[6] if len(d)==h[2]*h[3] and 0<=h[6]-(e-o-16)<=2 else e-o-16))
    return T,P,I
if __name__=='__main__':
    import glob,os,collections
    from PIL import Image
    st=collections.Counter(); L=[]; H={}
    for d in(1,2):
        for p in sorted(glob.glob(f'work/orig{d}/*.ABS')):
            n=os.path.basename(p)[:-4]; b=open(p,'rb').read()
            if n in H: st['두 장 같음' if H[n]==b else '두 장 다름 '+n]+=1; continue
            H[n]=b
            try: T,P,I=load(b)
            except Exception as e: st[f'못 읽음 {n} {e}']+=1; continue
            for k,(o,h,x,z) in enumerate(I):
                st[('크기',h[2],h[3])]+=1; st['길이 맞음' if z==h[6] and len(x)==h[2]*h[3] else f'어긋남 {n}.{k} {z} {h}']+=1; st[('팔레트 번호',h[4],h[4]<len(P))]+=1
                L.append((d,n,k,h,x,P[h[4]] if h[4]<len(P) else P[0]))
    print(len(H),len(L)); [print(k,v) for k,v in st.most_common(40)]
    os.makedirs('work/abs',exist_ok=True)
    for d,n,k,h,x,p in L:
        if len(x)==h[2]*h[3]: Image.fromarray(p[np.frombuffer(x,'u1')].reshape(h[3],h[2],3)).save(f'work/abs/{n}_{k}.png')
