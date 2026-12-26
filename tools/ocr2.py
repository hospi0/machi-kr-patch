# 2차: 견본을 게임 크기로 줄여 그린 뒤 비교 + 칸 안 세로 위치·크기 벌점 + 제2수준 한자 벌점
import sys,pickle,numpy as np,cv2; sys.path.insert(0,'tools'); import gsf
from PIL import Image,ImageDraw,ImageFont
F=gsf.fonts(); use={}
for k,v in F.items():
    for i,g in enumerate(v): use.setdefault(g[:3],[]).append((k,i))
keys=list(use); chars=[]; pen=[]
for a in list(range(0x81,0x85))+list(range(0x87,0xA0))+list(range(0xE0,0xEB)):
    for b in range(0x40,0xFD):
        if b==0x7F: continue
        s=a<<8|b
        try: c=bytes([a,b]).decode('cp932')
        except: continue
        if 0x2500<=ord(c)<=0x257F or 0x391<=ord(c)<=0x451 or c in chars: continue
        chars.append(c); pen.append(.035 if s>=0x989F and a>=0x98 else 0)
pen=np.array(pen,np.float32); N=20
def crop(a):
    m=a>60; ys=np.where(m.any(1))[0]; xs=np.where(m.any(0))[0]
    if len(ys)==0: return None
    return a[ys[0]:ys[-1]+1,xs[0]:xs[-1]+1],ys[0],ys[-1]
def vec(c):
    r=cv2.resize(c.astype(np.float32),(N,N),interpolation=cv2.INTER_LINEAR); out=[]
    r=cv2.GaussianBlur(r,(0,0),.7); r-=r.mean(); return (r/(np.linalg.norm(r)+1e-6)).ravel()
fl=['BIZ-UDGothicB.ttc','BIZ-UDGothicR.ttc','msgothic.ttc','meiryob.ttc','YuGothB.ttc']
FT=[ImageFont.truetype('C:/Windows/Fonts/'+f,160) for f in fl]
REF=[]
for ft in FT:
    bx=ft.getbbox('田'); L=[]
    for c in chars:
        im=Image.new('L',(200,240)); ImageDraw.Draw(im).text((20,20),c,font=ft,fill=255); a=np.array(im); r=crop(a); L.append(r)
    t=L[chars.index('国')]; REF.append((L,t[1],t[2]-t[1]+1))   # 국(國) 위·높이 기준
res=[None]*len(keys)
for h in sorted({k[1] for k in keys}):
    ii=[i for i,k in enumerate(keys) if k[1]==h]; G=[];gy=[];gh=[];gw=[]
    A=[]
    for i in ii:
        k=keys[i]; r=crop(np.frombuffer(k[2],np.uint8).reshape(k[1],k[0])*17); A.append(r)
    hs=[r[0].shape[0] for r in A if r]; full=float(np.percentile(hs,80)) if len(hs)>20 else h*14.5/19
    tops=[r[1] for r in A if r and abs(r[0].shape[0]-full)<=1]; top=float(np.median(tops)) if tops else 1
    S=[]
    for (L,t0,H0) in REF:
        s=full/H0; M=np.zeros((len(chars),N*N),np.float32); P=np.zeros((len(chars),3),np.float32)
        for j,r in enumerate(L):
            if r is None: continue
            a=r[0]; w=max(1,round(a.shape[1]*s)); hh=max(1,round(a.shape[0]*s))
            M[j]=vec(cv2.resize(a.astype(np.float32),(w,hh),interpolation=cv2.INTER_AREA)); P[j]=((r[1]-t0)*s,hh,w)
        B=np.zeros((len(ii),len(chars)),np.float32)
        for q,r in enumerate(A):
            if r is None: continue
            c=M@vec(r[0]); y=r[1]-top; d=np.abs(P[:,0]-y)/full; e=np.abs(np.log((P[:,1]+1)/(r[0].shape[0]+1))); f=np.abs(np.log((P[:,2]+1)/(r[0].shape[1]+1)))
            B[q]=c-.35*np.minimum(d,.5)-.25*np.minimum(e,.8)-.15*np.minimum(f,.8)
        S.append(B)
    S=np.sort(np.stack(S),0)[-3:].mean(0)-pen
    for q,i in enumerate(ii):
        o=np.argsort(-S[q])[:10]; res[i]=[(chars[j],float(S[q,j])) for j in o]
        if A[q] is None: res[i]=[('　',9),('　',0)]
pickle.dump((keys,use,res),open('work/ocr.pkl','wb'))
s=np.array([r[0][1] for r in res]); m=s-np.array([r[1][1] for r in res]); print('0.7 미만',(s<.7).sum(),'차 .03 미만',(m<.03).sum())
