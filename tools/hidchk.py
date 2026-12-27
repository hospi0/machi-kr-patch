# 원본과 견주어 «글자 층이 숨은 채 단추를 기다리는 쪽» 전수 + 네 화면 그림
import sys,json,glob,os;sys.path.insert(0,'tools');import asm,gsf,numpy as np
from PIL import Image
R=sys.argv[1]
def hid(p):
    t=asm.load(open(p,'rb').read())[1]; r=[];v=True
    tg={l for x in t for _,l in x[2]}
    for i,k in enumerate(t):
        if i in tg or k[0]==(0,0x13): v=True
        if k[0]==(0,0x41): v=False
        elif k[0]==(0,0x42): v=True
        elif k[0]==(0,0x20) and not v: r.append(i)
    return r
n=0
for d in(1,2):
    for p in sorted(glob.glob(f'{R}/{d}/*.SNB')):
        a,b=hid(f'work/orig{d}/'+os.path.basename(p)),hid(p);n+=1
        if len(a)!=len(b): print('★',d,os.path.basename(p),'원본',len(a),'한글',len(b))
print('검사한 대본',n)
def draw(d,nm,g,root,pick):
    b=f'{root}/{d}/' if root!='o' else f'work/orig{d}/'
    t=asm.load(open(b+nm+'.SNB','rb').read())[1];F=gsf.load(b+g+'.GSF');out=[]
    for s in [i for i,k in enumerate(t) if k[0]==(0,0x41)]:
        im=np.zeros((224,320),'u1');x,y,L,e,nx=16,20,16,s,0;pg=[]
        while e<len(t) and t[e][0]!=(0,0x13) and len(pg)<2:
            k=t[e];e+=1
            if k[0]=='t':
                w,h,c=F[k[1]][:3];a=np.frombuffer(c,'u1').reshape(h,w)
                if x+w+2>303+10:x=16;y+=L+5
                yy=max(0,y+16-h);v=im[yy:yy+h,x:x+w];np.maximum(v,a[:v.shape[0],:v.shape[1]],out=v);x+=w+1
            elif isinstance(k[0],tuple):
                m=k[0][1]
                if m==0x14:x=16;y+=L+5
                elif m==0x1E:x=int.from_bytes(k[1],'big');nx+=1
                elif m==0x1F:y=int.from_bytes(k[1],'big')
                elif m==4:L=k[1][0]
                elif m==0x20:pg.append(im);im=np.zeros((224,320),'u1');x,y=16,20
        out.append((nx,pg))
    return pick(out)
Z=lambda q:np.hstack([np.pad(np.minimum(p.astype(int)*17,255),2,constant_values=120) for p in q])
grid=lambda o:max(o,key=lambda z:z[0])[1]
rows=[Z([draw(2,'K5','K5',r,grid)[0] for r in('o','work/try',R)]+[draw(2,'K5','K5','work/try',grid)[1]])]
for n,g in(('Y1','Y'),('B1','B'),('I1','I')):
    A,B=(draw(1,n,g,r,lambda o:o) for r in('work/try',R)); hs=hid(f'work/try/1/{n}.SNB')[0]
    t=asm.load(open(f'work/try/1/{n}.SNB','rb').read())[1]; q=max(i for i,s_ in enumerate([i for i,k in enumerate(t) if k[0]==(0,0x41)]) if s_<hs)
    rows.append(Z(A[q][1]+B[q][1]+B[q+1][1][:0]))
Image.fromarray(np.vstack(rows).astype('u1')).save('미리보기/숨은쪽_비교.png')
