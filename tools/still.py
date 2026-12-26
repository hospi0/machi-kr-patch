r"""정지 화면(장별 AVI) 글자 한글화 — data/still.py 의 목록대로 원본 위에 그림.  python tools/still.py <견본 이름> <장.프레임,…>
 → 미리보기/<견본 이름>.png(위 원본·아래 한글, 두 배). 재부호화는 하스피 확인 뒤."""
import sys,os,numpy as np,cv2; sys.path.insert(0,'tools'); sys.path.insert(0,'data')
from PIL import Image,ImageDraw,ImageFont
B='C:/claude/utils/font/'; FN=dict(g='nanum-gothic/NanumGothicBold.ttf',G='nanum-gothic/NanumGothicExtraBold.ttf',r='nanum-gothic/NanumGothic.ttf',m='nanum-myeongjo/NanumMyeongjo.ttf',M='nanum-myeongjo/NanumMyeongjoBold.ttf',X='nanum-myeongjo/NanumMyeongjoExtraBold.ttf',h='blackhansans/BlackHanSans-Regular.ttf',s='songmyung/SongMyung-Regular.ttf',d='neodgm/neodgm.ttf',p='nanum-pen/NanumPenScript-Regular.ttf',b='C:/Windows/Fonts/batang.ttc',u='C:/Windows/Fonts/gulim.ttc')
S=4; _f={}
def ft(k,z): return _f.setdefault((k,z),ImageFont.truetype(FN[k] if ':' in FN[k] else B+FN[k],z))
class Pic:
    def __init__(s,a): s.a=np.array(a,'f4'); s.o=s.a.copy(); s.r=np.random.default_rng(7)
    def mask(s,box,kind,thr=40,grow=2,win=41):
        """글자 = 둘레 배경(중앙값)보다 밝은(l)·어두운(d)·둘 다(b) 화소. all=상자 전부"""
        x0,y0,x1,y1=box; m=np.zeros(s.a.shape[:2],'u1')
        if callable(kind):
            m[y0:y1,x0:x1]=kind(s.a)[y0:y1,x0:x1]; m=cv2.dilate(m,np.ones((2*grow+1,)*2,'u1')) if grow else m; z=np.zeros_like(m); z[y0:y1,x0:x1]=1; return m&z
        if kind=='all': m[y0:y1,x0:x1]=1; return m
        g=s.a.mean(2); b=cv2.medianBlur(np.clip(g,0,255).astype('u1'),win).astype('f4'); d=g-b
        if kind=='D': d=g; t=g<thr
        elif kind=='L': t=g>thr
        else: t={'l':d>thr,'d':d<-thr,'b':abs(d)>thr}[kind]
        m[y0:y1,x0:x1]=t[y0:y1,x0:x1]; m=cv2.dilate(m,np.ones((2*grow+1,)*2,'u1')) if grow else m
        z=np.zeros_like(m); z[y0:y1,x0:x1]=1; return m&z
    def erase(s,box,kind='l',thr=40,grow=2,how='t',win=41,noise=0):
        m=s.mask(box,kind,thr,grow,win); A=np.clip(s.a,0,255).astype('u1')
        if how=='v':      # 세로 줄무늬 배경: 열마다 위아래를 이음
            for x in range(m.shape[1]):
                q=np.flatnonzero(m[:,x]==0); y=np.flatnonzero(m[:,x])
                for c in range(3):
                    if len(y): s.a[y,x,c]=np.interp(y,q,cv2.blur(s.a[:,x:x+1,c],(1,5))[q,0])
        else:
            r=cv2.inpaint(A,m,5,cv2.INPAINT_TELEA if how=='t' else cv2.INPAINT_NS).astype('f4'); s.a[m>0]=r[m>0]
        if noise: s.a[m>0]+=s.r.normal(0,noise,(int(m.sum()),1))
    def erases(s,box,thr=30,sh=(2,3),win=41,g=1,noise=0):
        """그림자 있는 밝은 글자: 글자와 그 그림자 자리만 메우고, 결은 메운 자리 둘레에서 빌림"""
        m=s.mask(box,'l',thr,0,win); w=np.zeros_like(m)
        for i in range(sh[1]+1): w|=np.roll(m,(i,round(sh[0]*i/sh[1])),(0,1))
        w=cv2.dilate(w,np.ones((2*g+1,)*2,'u1')); w=cv2.dilate(w,np.ones((2,2),'u1')); A=np.clip(s.a,0,255).astype('u1'); r=cv2.inpaint(A,w,4,cv2.INPAINT_NS).astype('f4')
        hi=s.o-cv2.GaussianBlur(s.o,(0,0),2.); ok=w==0; best=None
        for dy in range(-60,61,2):      # 같은 결을 가진 가장 가까운 깨끗한 자리
            for dx in range(-40,41,4):
                if abs(dy)<6: continue
                k=np.roll(ok,(dy,dx),(0,1)); n=(k&(w>0)).sum()-abs(dy)*.5
                if best is None or n>best[0]: best=(n,dy,dx)
        h=np.roll(hi*ok[...,None],best[1:],(0,1)); h[abs(h).max(2)>14]=0; s.a[w>0]=(r+h)[w>0]
    def twin(s,me,box,others):
        """무늬가 같고 색만 다른 그림들(others={장:(글자 상자,테두리 상자)})의 깨끗한 자리에서 가져와 색을 맞춤"""
        def dirty(k,g):
            q=load(k).astype('f4'); v=q.mean(2); d=v-cv2.GaussianBlur(cv2.medianBlur(v.astype('u1'),61).astype('f4'),(0,0),3); m=(d>22).astype('u1'); z=np.zeros_like(m)
            for a in others[k]: x0,y0,x1,y1=a; z[y0:y1,x0:x1]=1
            m&=z; w=m.copy()
            for i in range(g+1): w|=np.roll(m,(i,min(i,g-1)),(0,1))
            return cv2.dilate(w,np.ones((5,5),'u1'))>0,q
        need,_=dirty(me,6); x0,y0,x1,y1=box; z=np.zeros_like(need); z[y0:y1,x0:x1]=1; need=need&z; left=need.copy(); my,_=dirty(me,6)
        for k in others:
            if k==me or not left.any(): continue
            bad,q=dirty(k,6); ok=~bad&~my; X=np.dstack([q,np.ones(q.shape[:2])]).reshape(-1,4); c,*_=np.linalg.lstsq(X[ok.ravel()],s.o[ok],rcond=None); e=np.abs(X[ok.ravel()]@c-s.o[ok]).mean()
            if e>9: continue
            u=left&~bad; f=(X@c).reshape(s.o.shape); s.a[u]=f[u]; left&=~u
        if left.any(): t=cv2.inpaint(np.clip(s.a,0,255).astype('u1'),left.astype('u1'),4,cv2.INPAINT_NS); s.a[left]=t[left]
        s.info=(int(need.sum()),int(left.sum()))
    def group(s,me,box,others,thr=26,sh=3,win=31,also=()):
        """배경이 똑같은 그림 묶음: 글자(밝은 획+그림자)가 없는 다른 장의 화소를 가져옴. 모두 가린 곳만 메움"""
        def dirty(q):
            g=np.clip(q,0,255).mean(2); b=cv2.medianBlur(g.astype('u1'),win).astype('f4'); m=((g-b>thr)|(g>205)).astype('u1'); w=m.copy()
            for i in range(sh+1): w|=np.roll(m,(i,i),(0,1))
            return cv2.dilate(w,np.ones((3,3),'u1'))>0
        x0,y0,x1,y1=box; z=np.zeros(s.a.shape[:2],bool); z[y0:y1,x0:x1]=1; need=dirty(s.o)&z; A=np.zeros_like(s.a); n=np.zeros(s.a.shape[:2])
        for k in others:
            if k==me: continue
            q=load(k).astype('f4'); ok=~dirty(q); ok&=abs(cv2.GaussianBlur(q,(0,0),6)-cv2.GaussianBlur(s.o,(0,0),6)).mean(2)<60; A+=q*ok[...,None]; n+=ok
        u=need&(n>0); s.a[u]=(A/np.maximum(n,1)[...,None])[u]; left=need&(n==0)
        if left.any():
            t=cv2.inpaint(np.clip(s.a,0,255).astype('u1'),left.astype('u1'),4,cv2.INPAINT_TELEA); s.a[left]=t[left]
    def near(s,me,box,others,white=135,reg=False,far=99):
        """배경이 조금씩 움직이는 묶음: 흰 글자·그림자 자리만, 가장 비슷한 장부터 차례로 깨끗한 화소를 빌림(밝기는 둘레에 맞춤)"""
        def dirty(q):
            w=((q.min(2)>white)&(q.max(2)-q.min(2)<60)).astype('u1'); d=w.copy()
            for i in range(1,4): d|=np.roll(w,(i,i),(0,1))
            return cv2.dilate(d,np.ones((4,4),'u1'))>0
        x0,y0,x1,y1=box; z=np.zeros(s.a.shape[:2],bool); z[y0:y1,x0:x1]=1; my=dirty(s.o); left=my&z; C=[]
        for k in others:
            if k==me: continue
            q=load(k).astype('f4'); ok=~dirty(q)
            if reg:     # 배경이 천천히 커지는 장: 글자를 메운 그림끼리 위치를 맞춤
                cl=lambda a,b:cv2.GaussianBlur(cv2.cvtColor(cv2.inpaint(np.clip(a,0,255).astype('u1'),b.astype('u1'),3,cv2.INPAINT_TELEA),cv2.COLOR_RGB2GRAY),(0,0),1.5).astype('f4')
                try:
                    e=z.copy(); e[y0+2:min(y1,80)-2,2:-2]&=True; c0=ok&~my&z; T=cv2.findTransformECC(cl(s.o,my),cl(q,~ok),np.eye(2,3,dtype='f4'),cv2.MOTION_AFFINE,(3,80,1e-5),(e*255).astype('u1'),3)[1]
                    fl=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP; q2=cv2.warpAffine(q,T,(320,224),flags=fl,borderMode=cv2.BORDER_REPLICATE); ok2=cv2.warpAffine((~ok).astype('f4'),T,(320,224),flags=fl)<.05; ok2[y1-2:]=0; c2=ok2&~my&z
                    if c2.sum()>2000 and abs(q2-s.o)[c2].mean()<abs(q-s.o)[c0].mean(): q,ok=q2,ok2
                except cv2.error: pass
            c=ok&~my&z; C.append((abs(q-s.o)[c].mean(),k,q,ok,c))
        for e,k,q,ok,c in sorted(C,key=lambda t:t[0]):
            if e>far: break
            u=left&ok; w=cv2.GaussianBlur(c.astype('f4'),(0,0),5); D=cv2.GaussianBlur((s.o-q)*c[...,None],(0,0),5)/np.maximum(w,.02)[...,None]; s.a[u]=(q+D)[u]; left&=~u
        if left.any(): t=cv2.inpaint(np.clip(s.a,0,255).astype('u1'),left.astype('u1'),4,cv2.INPAINT_TELEA); s.a[left]=t[left]
    def keep(s,poly,soft=.6):
        """poly(손가락 등) 안은 원본 화소로 되돌림"""
        m=np.zeros(s.a.shape[:2],'u1'); cv2.fillPoly(m,[np.int32(poly)],255); m=cv2.GaussianBlur(m,(0,0),soft).astype('f4')[...,None]/255; s.a=s.a*(1-m)+s.o*m
    def paper(s,quad,W,H,draw,col,op=.92,blur=.35,bow=0,hide=None):
        """W×H 평면에 draw(ImageDraw,배율) 로 쓴 글을 quad(왼위·오위·오아래·왼아래)에 원근 맞춰 찍음"""
        Z=6; L=Image.new('L',(W*Z,H*Z)); draw(ImageDraw.Draw(L),Z)
        if bow:
            A=np.array(L); H+=12; A=np.vstack([A,np.zeros((12*Z,W*Z),A.dtype)]); L=np.stack([np.roll(A[:,x],round(bow*Z*4*(x/(W*Z))*(1-x/(W*Z)))) for x in range(W*Z)],1); quad=cv2.perspectiveTransform(np.float32([[[0,0],[W,0],[W,H],[0,H]]]),cv2.getPerspectiveTransform(np.float32([[0,0],[W,0],[W,H-12],[0,H-12]]),np.float32(quad)))[0]
        M=cv2.getPerspectiveTransform(np.float32([[0,0],[W*Z,0],[W*Z,H*Z],[0,H*Z]]),np.float32(quad)*S)
        m=cv2.warpPerspective(np.array(L),M,(320*S,224*S),flags=cv2.INTER_AREA); m=cv2.resize(m,(320,224),interpolation=cv2.INTER_AREA).astype('f4')/255
        if blur: m=cv2.GaussianBlur(m,(0,0),blur)
        if hide is not None: m=m*(1-hide)
        s.stamp(np.clip(m*1.15,0,1),col,op)
    def skin(s,box,d=22,grow=1):
        """손(붉은 기) 자리 0~1"""
        q=cv2.GaussianBlur(s.o,(0,0),1.2); m=((q[...,0]-q[...,2])>d).astype('u1'); m=cv2.morphologyEx(cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((5,5),'u1')),cv2.MORPH_CLOSE,np.ones((9,9),'u1')); m=cv2.dilate(m,np.ones((2*grow+1,)*2,'u1')) if grow else m
        z=np.zeros_like(m); x0,y0,x1,y1=box; z[y0:y1,x0:x1]=1; return cv2.GaussianBlur((m&z).astype('f4'),(0,0),.6)
    def fill(s,box,col,noise=0):
        x0,y0,x1,y1=box; s.a[y0:y1,x0:x1]=col
        if noise: s.a[y0:y1,x0:x1]+=s.r.normal(0,noise,(y1-y0,x1-x0,1))
    def stamp(s,al,col,op=1.): s.a=s.a*(1-al[...,None]*op)+np.array(col,'f4')*al[...,None]*op
    def text(s,x,y,t,f='g',z=15,col=(255,)*3,an='mm',sh=None,ol=None,rot=0,sp=0,sx=1.,blur=0,op=1.,vert=False):
        """t 를 (x,y)에. sh=(dx,dy,색,번짐,세기) 그림자, ol=(폭,색) 테두리, sp 자간, sx 가로 배율"""
        H,W=s.a.shape[:2]; F=ft(f,round(z*S)); cw=[(F.getlength(c)+sp*S)*sx for c in t]
        def lay(st):
            L=Image.new('L',(W*S,H*S)); w=sum(cw)-sp*S*sx
            if vert:
                yy=y*S-(len(t)*(z+sp)*S/2 if an[1]=='m' else 0)
                for c in t: ImageDraw.Draw(L).text((x*S,yy+(z+sp)*S/2),c,font=F,anchor='mm',fill=255,stroke_width=st); yy+=(z+sp)*S*(.45 if c==' ' else 1)
            else:
                T=Image.new('L',(int(w/sx)+80*S,int(z*S*2))); D=ImageDraw.Draw(T); xx=40*S
                for c,q in zip(t,cw): D.text((xx,z*S),c,font=F,anchor='lm',fill=255,stroke_width=st); xx+=q/sx
                if sx!=1: T=T.resize((int(T.width*sx),T.height),Image.LANCZOS)
                ox={'l':0,'m':w/2,'r':w}[an[0]]; L.paste(T,(round(x*S-ox-40*S*sx),round(y*S-z*S)))
            if rot: L=L.rotate(rot,Image.BICUBIC,center=(x*S,y*S))
            return np.array(L.resize((W,H),Image.BOX),'f4')/255
        m=lay(0)
        if sh: g=lay(round((ol or (0,))[0]*S)); g=np.roll(g,(sh[1],sh[0]),(0,1)); g=cv2.GaussianBlur(g,(0,0),sh[3]) if sh[3] else g; s.stamp(np.clip(g*1.3,0,1),sh[2],sh[4])
        if ol: s.stamp(lay(round(ol[0]*S)),ol[1])
        if blur: m=cv2.GaussianBlur(m,(0,0),blur)
        s.stamp(m,col,op)
    def para(s,x,y,w,t,f='M',z=12,lh=16,col=(20,20,20),**k):
        """양 끝 맞춤 문단. 낱말 단위로 접음 → 끝난 y"""
        F=ft(f,z*S); L=[]; c=''; ch=k.pop('ch',False)
        for q in ([] if ch else t.split(' ')):
            if c and F.getlength(c+' '+q)>w*S: L.append(c); c=q
            else: c=(c+' '+q).strip()
        if ch:      # 신문처럼 글자 단위로 접음
            for i,q in enumerate(t):
                if F.getlength(c+q)>w*S and q not in '.,)」 ' and not(q.isdigit() and c[-1:].isdigit()): L.append(c.rstrip()); c=''
                if c or q!=' ': c+=q
        L.append(c)
        for i,l in enumerate(L):
            n=len(l)-1; sp=(w-F.getlength(l)/S)/n if i<len(L)-1 and n and F.getlength(l)>w*S*.82 else 0
            s.text(x,y+i*lh,l,f,z,col,'lm',sp=sp,**k)
        return y+len(L)*lh
    def out(s): return np.clip(s.a+.5,0,255).astype('u1')
def load(k):
    n,i=k.split('.'); return np.load(f'work/still/{n}.npy',mmap_mode='r')[int(i)]
def make(k):
    import still_data as D; p=Pic(load(k)); D.T[k](p); return p.out()
if __name__=='__main__':
    K=sys.argv[2].split(','); c=3; W=Image.new('RGB',(c*324*2,-(-len(K)//c)*452*2)); os.makedirs('미리보기',exist_ok=True)
    for i,k in enumerate(K):
        for j,a in enumerate((load(k),make(k))): W.paste(Image.fromarray(np.asarray(a)).resize((640,448),Image.LANCZOS),(i%c*648,i//c*904+j*450))
    W.save(f'미리보기/{sys.argv[1]}.png')
