# 048 글자 무늬(일본어) 만들기: 움직임을 맞춰 겹쳐 셈 → work/mvf/tm48.npz
import numpy as np
D=np.load('work/mvf/048_d.npy').astype('f4'); n=len(D)
def track(sl,ax,f0,f1,step,size):
    """처음 f0 에서의 자리 0. 한 방향으로 step 쯤 움직이는 띠의 무늬·프레임별 자리"""
    pos={}; H,W=D[0][sl].shape; shp=(H,size) if ax==1 else (size,W); S=np.zeros(shp,'f4'); C=np.zeros(shp,'f4'); L=(W if ax==1 else H); x=0
    def add(i,x):
        s=[slice(None)]*2; s[ax]=slice(x,x+L); S[tuple(s)]+=D[i][sl]; C[tuple(s)]+=1
    def score(i,x):
        s=[slice(None)]*2; s[ax]=slice(x,x+L); t=S[tuple(s)]/np.maximum(C[tuple(s)],1); return float((t*(D[i][sl]-.08)).sum())
    add(f0,0); pos[f0]=0
    for i in range(f0+1,f1):
        c=[(score(i,x+d),-abs(d-step),x+d) for d in range(0,int(step*2.3)) if x+d+L<=size]; b=max(c); x=b[2]; pos[i]=x; add(i,x)
    return S/np.maximum(C,1),C,pos
top,c1,p1=track((slice(0,28),slice(0,320)),1,6,27,22,900)
blk,c2,p2=track((slice(0,224),slice(60,320)),0,34,76,7,620)
st={}
for k,(a,b,y0,y1,x0,x1) in dict(grid=(6,19,66,192,0,284),read=(12,46,28,46,30,170),baka=(38,46,46,62,30,320),judge=(24,38,98,128,20,270),lst=(82,94,78,186,0,240),virus=(88,106,190,214,90,316)).items(): st[k]=np.zeros((224,320),'f4'); st[k][y0:y1,x0:x1]=D[a:b,y0:y1,x0:x1].mean(0)
print(p1); print(p2)
np.savez('work/mvf/tm48.npz',top=top,blk=blk,p1=np.array(list(p1.items())),p2=np.array(list(p2.items())),**st)
from PIL import Image
W=Image.new('L',(1300,1240)); W.paste(Image.fromarray(np.uint8(top*255)),(0,0)); W.paste(Image.fromarray(np.uint8(blk*255)),(0,40))
for q,k in enumerate(st): W.paste(Image.fromarray(np.uint8(st[k]*255)).resize((480,336)),(300+q%2*490,40+q//2*340))
W.save('work/ss/z.png')
