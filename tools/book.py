"""BOOK.SET 책 띠 글자(終·回·完·話 → 끝·회·완·화). patch(b) = 같은 크기 바이트. 단독 실행 = 미리보기/그림25_책띠.png"""
import sys,os; sys.path.insert(0,'tools')
import numpy as np
from PIL import Image,ImageDraw,ImageFont
W=120; O=0xa20; Y0,Y1=95,121; CH=(('끝',12,104),('회',64,104),('완',25.5,114.3),('화',77.5,114.3))
FN='C:/Windows/Fonts/malgunbd.ttf'
def pal():
    q=np.frombuffer(open('work/orig1/PE02.SUB','rb').read()[:512],'>u2').astype(int); return np.stack([(q&31)*255//31,(q>>5&31)*255//31,(q>>10&31)*255//31],1)
def patch(b):
    b=bytearray(b); S=np.frombuffer(bytes(b[O:O+W*128]),'u1').reshape(128,W).copy(); P=pal(); A=P[S].astype(float); src=A.copy(); r=np.random.default_rng(5)
    # 글자 칸을 띠의 빈 가운데(x32~56, 숫자 자리)의 같은 줄 화소로 메움
    for c,x,y in CH:
        for yy in range(int(y-7),int(y+7)+1):
            row=src[yy,3:84]; md=np.median(src[98:119,34:57],(0,1)); e=np.abs(row-md).max(1); blank=row[np.argsort(e)[:20]]
            for xx in range(int(x-7.5),int(x+7.5)+1): A[yy,xx]=blank[r.integers(len(blank))]
    K=8; m=Image.new('L',(W*K,128*K)); d=ImageDraw.Draw(m); f=ImageFont.truetype(FN,int(12.2*K))
    for c,x,y in CH: d.text((x*K,y*K),c,font=f,fill=255,anchor='mm')
    M=np.asarray(m.resize((W,128),Image.BOX))[...,None]/255.; hi=np.roll(M,(1,1),(0,1))      # 원본처럼 오른쪽 아래 밝은 테
    A=A*(1-.35*hi)+np.array((190,206,150.))*.35*hi; A=A*(1-M)+np.array((40,52,40.))*M
    use=np.unique(S[Y0:Y1,:84]); Q=P[use]; T=(M[...,0]>0)|(np.abs(A-src).max(2)>0)
    ys,xs=np.nonzero(T); S[ys,xs]=use[((A[ys,xs][:,None]-Q[None])**2).sum(2).argmin(1)]
    b[O:O+W*128]=S.tobytes(); return bytes(b)
def view(b,n1,n2):
    S=np.frombuffer(b[O:O+W*144],'u1').reshape(144,W).copy(); D=np.frombuffer(b[:O],'u1').reshape(-1,16)
    def dg(n,x,y):
        for i,c in enumerate(f'{n:2d}'):
            if c!=' ': S[y:y+13,x+i*11:x+i*11+11]=D[int(c)*16:int(c)*16+13,:11]
    dg(n1,31,98); dg(n2,45,108); return pal()[S][:,:88].astype('u1')
if __name__=='__main__':
    b=open('work/orig1/BOOK.SET','rb').read(); k=patch(b); assert len(k)==len(b)
    I=np.hstack([view(b,23,5),np.zeros((144,6,3),'u1'),view(k,23,5)]); Image.fromarray(I).resize((I.shape[1]*6,I.shape[0]*6),0).save('미리보기/그림25_책띠.png'); print(sum(x!=y for x,y in zip(b,k)))
