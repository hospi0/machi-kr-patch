# 글자 그림 → 문자 후보(여러 글꼴 맞춤 투표). 결과 work/ocr.json : [{id,w,h,cand:[(문자,점수)..]}]
import sys,json,pickle,numpy as np,cv2; sys.path.insert(0,'tools'); import gsf
from PIL import Image,ImageDraw,ImageFont
F=gsf.fonts(); U={}; use={}
for k,v in F.items():
    for i,g in enumerate(v): use.setdefault(g[:3],[]).append((k,i)); U.setdefault(g[:3],len(U))
chars=[]
for a in range(0x81,0xEB):
    if 0xA0<=a<=0xDF: continue
    for b in list(range(0x40,0x7F))+list(range(0x80,0xFD)):
        try: c=bytes([a,b]).decode('cp932')
        except: continue
        if 0x2500<=ord(c)<=0x257F or 0x391<=ord(c)<=0x451: continue
        chars.append(c)
chars=list(dict.fromkeys(chars))
N=24
def norm(a):
    ys,xs=np.where(a>70)
    if len(ys)==0: return None
    c=a[ys.min():ys.max()+1,xs.min():xs.max()+1].astype(np.float32); h,w=c.shape
    s=(N-2)/max(h,w); r=cv2.resize(c,(max(1,round(w*s)),max(1,round(h*s))),interpolation=cv2.INTER_AREA if s<1 else cv2.INTER_LINEAR)
    o=np.zeros((N,N),np.float32); y=(N-r.shape[0])//2; x=(N-r.shape[1])//2; o[y:y+r.shape[0],x:x+r.shape[1]]=r
    o=cv2.GaussianBlur(o,(0,0),0.9); o-=o.mean(); return (o/ (np.linalg.norm(o)+1e-6)).ravel()
fl=[('BIZ-UDGothicB.ttc',0),('BIZ-UDGothicR.ttc',0),('msgothic.ttc',0),('meiryob.ttc',0),('YuGothB.ttc',0)]
T=[]
for f,ix in fl:
    ft=ImageFont.truetype('C:/Windows/Fonts/'+f,48,index=ix); M=np.zeros((len(chars),N*N),np.float32)
    for i,c in enumerate(chars):
        im=Image.new('L',(72,72)); ImageDraw.Draw(im).text((10,8),c,font=ft,fill=255); n=norm(np.array(im))
        if n is not None: M[i]=n
    T.append(M)
keys=list(U); G=np.zeros((len(keys),N*N),np.float32)
for i,k in enumerate(keys):
    n=norm(np.frombuffer(k[2],np.uint8).reshape(k[1],k[0])*17)
    if n is not None: G[i]=n
S=sum(np.sort(np.stack([G@M.T for M in T]),0)[-3:])/3
o=np.argsort(-S,1)[:,:8]
out=[[(chars[j],round(float(S[i,j]),3)) for j in o[i]] for i in range(len(keys))]
pickle.dump((keys,use,out),open('work/ocr.pkl','wb'))
s=S[np.arange(len(keys)),o[:,0]]; m=s-S[np.arange(len(keys)),o[:,1]]
print(len(keys),'평균',s.mean(),'0.85 미만',(s<.85).sum(),'차 0.02 미만',(m<.02).sum())
v=F[(1,'K1')]
for a in range(80,700,40): print(a,''.join(out[U[g[:3]]][0][0] for g in v[a:a+40]))
