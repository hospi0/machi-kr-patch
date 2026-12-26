r"""동영상 속 글자 한글화 → work/mv/<번호>.AVI.  python tools/mvtext.py draw <번호…>  (그림만, work/mvf/<번호>_k.npy) / enc <번호…>  (재부호화)
그림 = 아래 T[번호](원본 프레임들) → 한글 프레임들. 재부호화 = 키 프레임 사이마다, 바뀐 줄부터 아래만 다시(위쪽·소리는 원본 그대로)."""
import sys,os,copy,time,pickle,hashlib,struct,numpy as np,cv2
sys.path[:0]=['tools','data']; import tm1,tm1enc,tm1band
from PIL import Image,ImageDraw,ImageFont
from concurrent.futures import ProcessPoolExecutor
GF='C:/claude/utils/font/Galmuri-v2.40.3/'; T={}
def t(n):
    def g(f): T[n]=f; return f
    return g
CI=['시를새기는열셋의종　혼돈의대지의　우레','재앙의아이　예언은목마를넘어시대의장미','눈에꽃의슬픔깊은선토이케　고통스러이바','칠지혜필요하니전후를바꾸기산자여이기려','하는자모이세균열의결투의상대전사로인정','심판의일이오면폭탄이다꿈꾸는거리에있다']
_g={}
def glyph(c,f='Galmuri11.ttf',z=12,W=14,H=14):
    """점글꼴 한 글자 → H×W 참거짓"""
    k=(c,f,z,W,H)
    if k not in _g:
        F=ImageFont.truetype(GF+f,z); im=Image.new('1',(W*2,H*2)); D=ImageDraw.Draw(im); D.fontmode='1'; D.text((4,2),c,font=F,fill=1); a=np.array(im); o=np.zeros((H,W),bool)
        if a.any():
            y,x=np.nonzero(a); a=a[y.min():y.max()+1,x.min():x.max()+1]; h,w=a.shape; assert h<=H and w<=W,(c,h,w); y0,x0=(H-h)//2,(W-w)//2; o[y0:y0+h,x0:x0+w]=a
        _g[k]=o
    return _g[k]
def cells(a,refs):
    """045~047: 검은 바탕 19칸×8줄 표. 칸마다 바탕·글자색을 재서 같은 색으로 한글을 찍음"""
    X0,Y0=27,61; R=[np.load(f'work/mvf/{r}.npy',mmap_mode='r')[0].max(2) for r in refs]; ref=R[1].copy(); ref[Y0+31:Y0+47,X0+14*18-1:]=R[0][Y0+31:Y0+47,X0+14*18-1:]; ref=ref>70; out=a.copy(); K=CI+['　'*13+'악마　의부하']; L=[]
    B=lambda r,q:(slice(Y0+16*r-1,Y0+16*r+15),slice(X0+14*q-1,X0+14*q+14))
    for i in range(len(a)):
        for r in range(6):
            for q in range(19):
                m=ref[B(r,q)]
                if m.any():
                    p=a[i][B(r,q)].astype('f4'); far=cv2.dilate(m.astype('u1'),np.ones((3,3),'u1'))==0; L.append((np.median(p[far],0) if far.sum()>8 else np.median(p[~m],0),np.median(p[m],0)))
    LB=np.array([l[0] for l in L]); LF=np.array([l[1] for l in L]); lit=LB.max(1)>70; white=np.median(LF[(LB.max(1)<40)&(LF[:,2]>120)],0); yel=np.median(LF[(LB.max(1)<40)&(LF[:,2]<110)&(LF[:,0]>120)],0)
    for i in range(len(a)):
        for r in range(7):
            for q in range(13 if r==6 else 0,19):
                s=B(r,q); m=ref[s]; p=a[i][s].astype('f4'); c=K[r][q]; o=p.copy()
                if m.any():
                    far=cv2.dilate(m.astype('u1'),np.ones((3,3),'u1'))==0; bg=np.median(p[far],0) if far.sum()>8 else np.median(p[~m],0); fg=np.median(p[m],0)
                    e=cv2.dilate(m.astype('u1'),np.ones((3,3),'u1'))>0; o[e]=bg; o[~m&~e]=p[~m&~e] if bg.max()<40 else bg
                    if bg.max()<40 and fg.max()<70: fg=white
                else:
                    bg=np.median(p[:12].reshape(-1,3),0); u=p[12:16,2:13]; hot=u.max()>70
                    if hot or bg.max()>40: o[:]=bg
                    fg=LF[lit][((LB[lit]-bg)**2).sum(1).argmin()] if bg.max()>70 else yel if hot else white
                if bg.max()>40: fg=np.array((10,10,2.)) if bg[:2].mean()>110 else yel
                if c!='　':
                    g=np.zeros(p.shape[:2],bool); g[1:15,0:15]=np.pad(glyph(c,W=15),0)[:14,:15]; o[g]=fg
                out[i][s]=np.clip(o,0,255).astype('u1')
    return out
for _n in('045','046','047'): T[_n]=lambda a:cells(a,('045','046'))

# ── 048·061: 화면 위에 겹쳐 흐르는 청록 글자 ──
MINT=np.array((158,240,215.))
def det(p):
    q=p.astype('f4'); md=lambda z:cv2.medianBlur(np.clip(z,0,255).astype('u1'),15).astype('f4'); g=np.minimum(q[...,1],q[...,2]); c=(q[...,1]+q[...,2])/2-q[...,0]; return ((g-md(g)>14)&(c-(md(c+128)-128)>3)).astype('u1')
def line(s,f,z,k=1,adv=None,sp=.5,sy=None):
    """점글꼴 한 줄을 k 배로 → 참거짓 그림. adv = 글자 간격(배율 전)"""
    F=ImageFont.truetype(GF+f if 'neo' not in f else 'C:/claude/utils/font/neodgm/neodgm.ttf',z); im=Image.new('1',(1200,z*2)); D=ImageDraw.Draw(im); D.fontmode='1'; x=2
    for c in s: D.text((x,2),c,font=F,fill=1); w=F.getlength(c); x+=(adv*(sp if c==' ' else 1) if adv else w)
    a=np.array(im); y=np.nonzero(a.any(1))[0]; a=a[2:z+4,2:int(np.nonzero(a.any(0))[0].max())+2]; return np.kron(a,np.ones((sy or k,k),bool))
def lay(C,a,y,x):
    """C(큰 판, bool) 에 a 를 (y,x) 에"""
    h,w=a.shape; y0,x0=max(0,y),max(0,x); y1,x1=min(C.shape[0],y+h),min(C.shape[1],x+w)
    if y1>y0 and x1>x0: C[y0:y1,x0:x1]|=a[y0-y:y1-y,x0-x:x1-x]
def over(p,J,K,box,col=MINT,sig=9,grow=1,gain=1.,floor=.12,uni=False):
    """p 에서 J(원문 무늬)를 메워 지우고, 원문이 그 둘레에서 보이던 세기 그대로 K(한글 무늬)를 찍음. box = 글자가 있을 수 있는 상자들"""
    Z=np.zeros(p.shape[:2],bool)
    for x0,y0,x1,y1 in box: Z[max(0,y0):max(0,y1),max(0,x0):max(0,x1)]=1
    if not Z.any() or not (J&Z).any() and not (K&Z).any(): return p
    dt=det(p)>0; G=lambda v,g=sig:cv2.GaussianBlur(v.astype('f4'),(0,0),g); JZ=J&Z; hit=JZ&dt; pr=G(hit)/np.maximum(G(JZ),1e-3); pr=np.where(G(JZ)>.003,pr,hit.sum()/max(1,JZ.sum())); on=np.clip((pr-.12)/.3,0,1)      # 그 둘레에서 원문이 실제로 보이는 정도
    if hit.sum()<12: return p
    if uni:      # 한 덩어리로 나타났다 사라지는 글: 세기도 하나
        r=hit.sum()/max(1,JZ.sum())
        if r<.16: return p
        on=np.full_like(on,min(1,(r-.1)/.15)); sig=60
    m=(JZ|(dt&Z&(uni|(cv2.dilate(J.astype('u1'),np.ones((5,5),'u1'))>0))))&(on>.05)&(uni|(cv2.medianBlur(p.min(2),21)<236)); m=cv2.dilate(m.astype('u1'),np.ones((2*grow+1,)*2,'u1')); b=cv2.inpaint(p,m,3,cv2.INPAINT_TELEA).astype('f4'); q=p.astype('f4'); d=col-b; w=(d*d).sum(2)+60; e=((q-b)*d).sum(2)
    num,den=G(e*hit),G(w*hit); al=np.where(G(hit)>.003,num/np.maximum(den,1e-3),(e*hit).sum()/((w*hit).sum()+1)); al=np.clip(al*gain,.8 if uni else 0,1)*on; al[al<floor]=0
    return np.clip(b+(K&Z)[...,None]*al[...,None]*d+.5,0,255).astype('u1')
_tm={}
def tm():
    if not _tm: _tm.update(np.load('work/mvf/tm48.npz'))
    return _tm
BL=['oct.13(금)','어리석은 경찰에게','이토록 어리석을 줄이야','어리석은 행위는 어리석은 목숨으로','최종 폭탄은 기동했다','폭발은 예고 일시대로']
LS=['브레인','1525','위저드','트로이의 목마','테킬라','13일의 금요일','넵튠']
def show(a,idx,dy=0,clip=(0,224),gy=(0,0)):
    """a = 프레임들, idx[i] = 048 에서 같은 때의 번호(소수 가능). 글자 자리는 048 기준 + dy"""
    M=tm(); out=a.copy(); H0=224; ref=np.load('work/mvf/046.npy',mmap_mode='r')[0].max(2)>70; r5=np.load('work/mvf/045.npy',mmap_mode='r')[0].max(2)>70; ref[93:110,27+14*18-1:]=r5[93:110,27+14*18-1:]
    # 정지한 것: 표·바보·심판·목록·바이러스
    JG=np.zeros((H0,320),bool); KG=JG.copy(); K7=CI+['　'*13+'악마　의부하']
    for r in range(7):
        yy=GY+15*(r+1); jj=ref[61+16*r:61+16*r+14,26:26+268]; lay(JG,jj if r<6 else np.where(np.arange(268)>=13*14,jj,False),yy,GX-1)
        for q,c in enumerate(K7[r]):
            if c!='　': lay(KG,glyph(c),yy,GX+14*q-1)
    J2={k:M[k]>c for k,c in(('baka',.2),('judge',.28),('lst',.15),('virus',.18))}
    k=line('바보는못보는말엉덩이','Galmuri11.ttf',12,2,adv=13,sy=1); KB=np.zeros((H0,320),bool); lay(KB,k,47,41)
    KJ=KB*0>0; lay(KJ,line('심판의일요세균폭탄','Galmuri11.ttf',12,2,adv=14.4),100,25)
    KL=KB*0>0
    for i,(s,x) in enumerate(zip(LS,LX)):
        if i!=1: lay(KL,line('('+s+')','Galmuri11.ttf',12),LY+16*i,x)
    KV=KB*0>0; lay(KV,line('바이러스전산기케이토선','neodgm.ttf',16,1,adv=18),194,104)
    top=M['top']>.33; blk=M['blk']>.3; KT=np.zeros((28,1100),bool); lay(KT,line('혼돈을 잠재우고 싶거든 두뇌를 가져와라','Galmuri9.ttf',10,2,adv=10.4,sp=.55),5,TX)
    KK=np.zeros((620,900),bool); 
    for s,y in zip(BL,BY): lay(KK,line(s,'Galmuri11.ttf',12,2,adv=12,sp=.5),y,4)
    P1=dict(M['p1'].tolist())
    for i,f in enumerate(idx):
        if f is None: continue
        p=a[i]; sh=lambda C:np.roll(C,dy,0) if dy else C; f=int(f); z=lambda b:[(x0,max(clip[0],y0+dy),x1,min(clip[1],y1+dy)) for x0,y0,x1,y1 in b]
        if f<=26:
            x=P1.get(f,P1[6]-22*(6-f))
            if dy: D=np.roll(det(p),-dy,0)[clip[0]-dy:28].astype('f4'); x=max((float((np.pad(top.astype('f4'),((0,0),(400,400)))[clip[0]-dy:28,400+v:720+v]*(D-.1)).sum()),v) for v in range(x-24,x+25))[1]
            J=np.zeros((H0,320),bool); K=J.copy(); lay(J,top,0,-x); lay(K,KT,0,-x); x0=TX-x-3; p=over(p,sh(J),sh(K),z([(x0,0,320,27)]),sig=14)
        if f<=20: p=over(p,sh(JG),sh(KG),z([(4,GY+13,276,GY+15*8-1)]),sig=8)
        if f<=47: p=over(p,sh(J2['baka']),sh(KB),z([(38,46,318,62)]),sig=6)
        if 20<=f<=40: p=over(p,sh(J2['judge']),sh(KJ),z([(22,98,276,126)]),uni=True)
        if 31<=f<=75:
            v=vpos(f,a[i],dy,blk,i if dy else None); J=np.zeros((H0,320),bool); K=J.copy(); lay(J,blk[80:270],80-v,60)
            if dy: J|=ghost(p,dy,blk,v)
            lay(K,KK,-v,60); p=over(p,sh(J),sh(K),z([(59,84-v,320,264-v)]),sig=12)
        if 66<=f<=97:
            for q in(0,2,3,4,5,6): p=over(p,sh(J2['lst']),sh(KL),z([(LX[q],LY-2+16*q,LX[q]+LW[q],LY+13+16*q)]),uni=True)
        if 82<=f<=110: p=over(p,sh(J2['virus']),sh(KV),z([(100,190,306,214)]),uni=True)
        out[i]=p
    return out
GX,GY=7,71; TX=215; LY=80; LX=[55,52,61,52,63,101,66]; LW=[80,72,94,98,80,116,106]; BY=[88,117,147,177,206,236]
_v={}
def vpos(f,p,dy,blk,i=None):
    """큰 글 덩어리의 세로 자리: 046 앞은 무늬를 맞춰 찾음"""
    P=dict(tm()['p2'].tolist())
    if f>=46 and not dy: return P[f]
    if f<32: return round(-108-7.3*(32-f))
    if (f,dy,i) not in _v:
        D=np.roll(det(p),-dy,0)[:,60:].astype('f4'); g=P[f] if f>=46 else round((f-45)*8); c=[]
        for v in range(g-26,g+27):
            t=np.zeros((224,260),'f4'); lay2(t,blk[80:270].astype('f4'),80-v); c.append((float((t*(D-.1)).sum()),v))
        _v[f,dy,i]=max(c)[1]
    return _v[f,dy,i]
def ghost(p,dy,blk,v):
    """061 은 앞 프레임이 겹쳐 비침: 가까운 둘째 자리의 원문도 지울 무늬에 넣음"""
    D=np.roll(det(p),-dy,0)[:,60:].astype('f4'); c=[]
    for w in range(v-16,v+17):
        t=np.zeros((224,260),'f4'); lay2(t,blk[80:270].astype('f4'),80-w); c.append((float((t*(D-.1)).sum()),w))
    b=max(c)[0]; e=max([x for x in c if abs(x[1]-v)>=5]); J=np.zeros((224,320),bool)
    if e[0]>.3*b: lay(J,blk[80:270],80-e[1],60)
    return J
def lay2(C,a,y):
    y0,y1=max(0,y),min(C.shape[0],y+a.shape[0])
    if y1>y0: C[y0:y1]=a[y0-y:y1-y]
@t('048')
def _(a): return show(a,list(range(139))+[None]*(len(a)-139))
def red(a):
    """040: 검은 전광판의 빨간 爆破 → 폭파(같은 상자·같은 색)"""
    out=a.copy(); F=ImageFont.truetype('C:/claude/utils/font/blackhansans/BlackHanSans-Regular.ttf',400); L=Image.new('L',(1200,600)); ImageDraw.Draw(L).text((50,50),'폭파',font=F,fill=255); L=L.crop(L.getbbox())
    for i in range(82,len(a)):
        p=a[i][24:166,42:274].astype(int); g=p[...,0]-p[...,1]; m=g>max(9,g.max()*.42)
        if m.sum()<60: continue
        y,x=np.nonzero(m); y0,y1,x0,x1=y.min(),y.max()+1,x.min(),x.max()+1; col=np.percentile(p[m],70,0) if 0 else np.median(p[m],0); q=p.astype('f4'); e=cv2.dilate(m.astype('u1'),np.ones((7,7),'u1'))>0; q[e]=np.median(p[~e&(g<6)&(p.max(2)<40)],0)
        M=np.zeros(m.shape,'f4'); M[y0:y1,x0:x1]=np.asarray(L.resize((x1-x0,y1-y0),Image.BOX),'f4')/255; out[i][24:166,42:274]=np.clip(q*(1-M[...,None])+col*M[...,None]+.5,0,255).astype('u1')
    return out
T['040']=red
GOLD=None
@t('041')
def _(a):
    """군중 위에 한 글자씩 찍히는 금색 암호문: 검은 화면(뒤쪽)에서 무늬를 얻고, 앞쪽은 칸마다 보이는 세기를 재서 한글로"""
    r=a[190].astype('f4'); J=r.max(2)>70; col=np.median(r[r.max(2)>190],0); ys=[k for k in range(1,223) if J[k].any() and not J[k-1].any()]; out=a.copy(); print('041 줄',ys,'열',np.nonzero(J[ys[1]:ys[1]+12].any(0))[0][[0,-1]])
    X0,Y0,PX,PY=G41; K7=CI+['　'*13+'악마　의부하']; al=np.zeros((len(a),7,19),'f4'); mk={}
    for q in range(7):
        for c in range(13 if q==6 else 0,19):
            s=(slice(Y0+PY*q-1,Y0+PY*q+14),slice(round(X0+PX*c)-1,round(X0+PX*c)+14)); mk[q,c]=s
    F=ImageFont.truetype('C:/claude/utils/font/nanum-gothic/NanumGothicBold.ttf',12*4)
    def gl(c):
        L=Image.new('L',(15*4,15*4)); ImageDraw.Draw(L).text((7.2*4,7.4*4),c,font=F,fill=255,anchor='mm'); return np.asarray(L.resize((15,15),Image.BOX),'f4')/255
    N={k:gl(K7[k[0]][k[1]]) for k in mk}
    on={k:(103.2+(k[0]*19+k[1])/2 if k[0]<6 else 182+(k[1]-13)/2) for k in mk}      # 한 프레임에 두 글자씩
    for i in range(100,len(a)):
        m=np.zeros((224,320),'u1')
        for k,s in mk.items():
            if on[k]-1.5<=i: m[s]=cv2.dilate(J[s].astype('u1'),np.ones((3,3),'u1'))
        if not m.any(): continue
        q=cv2.inpaint(a[i],m,3,cv2.INPAINT_TELEA).astype('f4'); M=np.zeros((226,322),'f4')
        for k,s in mk.items():
            t=min(1,max(0,(i-on[k]+1)/2)); y,x=s[0].start,s[1].start
            if t>0: M[y:y+15,x:x+15]=np.maximum(M[y:y+15,x:x+15],N[k]*t)
        M=M[:224,:320]; sh=np.zeros_like(M); sh[1:,1:]=M[:-1,:-1]; q*=1-.45*sh[...,None]; w=np.clip(M*1.15,0,1)[...,None]*.97; g=col*(.74+.26*np.clip((i-162)/10,0,1)); out[i]=np.clip(q*(1-w)+g*w+.5,0,255).astype('u1')
    return out
G41=(24,55,14.5,20)
def zoom(src,s,b,ox,oy,n=13):
    """046 화면이 커지며 번지는 장면(061 앞쪽): 배율 s(세로 .915), 번짐 b, 가운데 (150,101)→(ox,oy). 값 = work/fit61.py 로 맞춘 것"""
    o=0
    for u in np.linspace(-.5,.5,n)*b:
        k=s*(1+u); o=o+cv2.warpAffine(src.astype('f4'),np.float32([[k,0,ox-150*k],[0,k*.915,oy-101*k*.915]]),(320,224),flags=cv2.INTER_LINEAR)
    return o/n
@t('061a')
def _(a):
    P=pickle.load(open('work/mvf/fit61.pkl','rb')); O=np.load('work/mvf/046.npy'); K=np.load('work/mvf/046_k.npy'); out=a.copy(); X=np.array([p[1:5] for p in P]); t=np.arange(len(P)); C=[np.polyfit(t,X[:,j],2) for j in range(4)]; k=20; ks=[]
    for i in range(len(a)):
        s,b,ox,oy=[np.polyval(c,i) for c in C]; o=a[i].astype('f4'); c=[]
        for kk in range(k,min(88,k+7)): c.append((float(((zoom(O[kk],s,b,ox,oy,5)-o)[40:178]**2).mean()),kk))
        k=min(c)[1]; ks.append(k); z=zoom(K[k],s,b,ox,oy); zo=zoom(O[k],s,b,ox,oy); g=o[40:178].mean()/max(1,zo[40:178].mean()); y0,y1=38,181; z=np.clip(8+(z-8)*1.65,0,255)
        out[i][y0:y1]=np.clip(z[y0:y1]+.5,0,255).astype('u1')
    print('061a',ks); return out
@t('061b')
def _(a):
    A=np.load('work/mvf/048.npy',mmap_mode='r'); da=[np.roll(det(x),22,0)[40:180].astype('f4') for x in A[:139]]; idx=[]
    for i in range(len(a)):
        d=det(a[i])[40:180]; g=.905*i+.5; idx.append(max((float((da[f]*d).sum())/(1+da[f].sum()**.5),f) for f in range(max(0,round(g)-2),min(139,round(g)+3)))[1])
    print('061b',idx); return show(a,idx,22,(38,181))
# ── 재부호화 ──
real=lambda b:len(b)>=2 and tm1.COMP[tm1.header(b)['compression']][0]
PART={('061',1032):'061a',('061',1163):'061b'}
src=lambda n:'work/mv/061_song.bak' if n=='061' else f'work/avi/{n}.AVI'
def seg(j):
    n,k0,k1,cap=j; F=tm1.avi_frames(src(n))[k0:k1]; p,z=(PART[n,k0],0) if n=='061' else (n,k0); O=np.load(f'work/mvf/{p}.npy',mmap_mode='r')[z:z+k1-k0]; K=np.load(f'work/mvf/{p}_k.npy',mmap_mode='r')[z:z+k1-k0]
    h=hashlib.md5(K.tobytes()+repr((n,cap)).encode()+open('tools/mvtext.py',encoding='utf8').read().partition('# ── 재부호화 ──')[2].encode()).hexdigest()[:12]; f=f'work/mv/seg/{n}_{k0}_{h}.pkl'
    if os.path.exists(f): return pickle.load(open(f,'rb'))
    A,B=tm1.Decoder(),tm1.Decoder(); out=[]; dirty=None; st=[]; TG={}      # TG[블록] = 마지막 목표·횟수: 목표가 그대로고 두 번 이상 고쳤으면 앞 화면 그대로
    for k,(_,b) in enumerate(F):
        if not real(b): out.append(b); assert not (O[k]!=K[k]).any() or k and (K[k]==K[k-1]).all(),(n,k0+k,'빈 프레임에 바뀐 그림'); continue
        key=bool(tm1.header(b)['kflags']&tm1.FLAG_KEYFRAME); d=(O[k]!=K[k]).any((1,2)); y=int(np.nonzero(d)[0][0])&~3 if d.any() else None
        if key: dirty=None
        if y is None and dirty is None: A.decode(b); B.decode(b); out.append(b); continue
        y0=min(v for v in(y,dirty) if v is not None); dirty=y0; P=copy.deepcopy(B.frame); fr=tm1enc.trace(A,b); nw=fr.nw; H=fr.hgt; P=P or [[0]*nw for _ in range(H)]
        T5=np.where((O[k]!=K[k]).any(2)[...,None],np.clip((K[k].astype(int)*31+127)//255,0,31),O[k]>>3).astype(int).tolist(); tg=[[tuple([r[2*x][c],r[2*x+1][c]] for c in range(3)) for x in range(nw)] for r in T5]
        T4=np.array(T5); new={}
        if fr.key: TG={}
        for by in range(y0>>2,H>>2):
            for q in range(nw>>1):
                v=T4[by*4:by*4+4,q*4:q*4+4]; o=TG.get((by,q)); sm=o is not None and abs(v-o[0]).max()<=1
                if sm and o[1]>=2:
                    for y in range(by*4,by*4+4):
                        for x in(q*2,q*2+1): tg[y][x]=tuple(list(c) for c in tm1band.unpack(P[y][x],True))
                else: new[(by,q)]=(v,o[1]+1 if sm else 1)
        TG.update(new)
        lim=max(int(len(b)*cap)+64,3000); nb=None
        for tol,co in((1,0),(2,0),(2,.5),(3,1),(3,2),(4,3),(5,5),(7,8),(10,12)):
            force=set(); ops=None
            while True:
                E=tm1band.BandEnc(A.tab,A.key[0],True,fr.bw,fr.bt,y0,tol,co)
                try: ops,cb=E.encode([list(r) for r in A.frame],P,tg,fr.key,force); break
                except tm1band.Stuck as s:
                    by=s.y>>2; c=[q for q in range(s.blk,-1,-1) if (by,q) not in force]
                    if not c: break
                    force.add((by,c[0]))
            if ops is None: continue
            nb=tm1enc.rebuild(fr,fr.rows[:y0]+ops,[] if fr.key else fr.cbits[:y0>>2]+cb,E.cdict)
            if len(nb)<=lim: break
        assert nb and len(nb)<=lim,(n,k0+k,nb and len(nb),lim)
        B.decode(nb); R=np.frombuffer(tm1.to_rgb(B.frame,True),'u1').reshape(H,320,3)>>3; assert (R[:y0]==O[k][:y0]>>3).all(); e=abs(R[y0:].astype(int)-np.array(T5)[y0:]); st.append((k0+k,len(b),len(nb),round(float(e.mean()),2),co)); out.append(nb)
    r=(out,st); os.makedirs('work/mv/seg',exist_ok=True); pickle.dump(r,open(f,'wb')); return r
def cuts(n):
    F=tm1.avi_frames(src(n)); return F,[i for i,(_,b) in enumerate(F) if real(b) and tm1.header(b)['kflags']&tm1.FLAG_KEYFRAME]
def draw(n): a=np.load(f'work/mvf/{n}.npy'); k=T[n](a); np.save(f'work/mvf/{n}_k.npy',k); return n,int((a!=k).any((1,2,3)).sum())
def write(n,N):
    """묶음(rec) 없이 덩어리가 바로 놓인 AVI(040·041)도 다룸. 나머지는 song.write"""
    import song; d=open(f'work/avi/{n}.AVI','rb').read(); u=lambda o:struct.unpack_from('<I',d,o)[0]
    if d[4096:4100]==b'LIST': return song.write(n,N)
    e=4092+u(4088); i=4096; body=bytearray(); idx=[]; v=0; assert d[4092:4096]==b'movi'
    while i<e:
        t,s=d[i:i+4],u(i+4); x=d[i+8:i+8+s]; assert t[2:] in(b'dc',b'db',b'wb')
        if t[2:]!=b'wb': x=N[v]; v+=1
        idx.append((t,len(body)+4,len(x))); body+=t+struct.pack('<I',len(x))+x+bytes(len(x)&1); i+=8+s+(s&1)
    oi=i; assert d[oi:oi+4]==b'idx1' and v==len(N); fl=[(d[oi+8+q:oi+12+q],u(oi+12+q),u(oi+16+q),u(oi+20+q)) for q in range(0,u(oi+4),16)]; assert len(fl)==len(idx) and all(a[0]==b[0] for a,b in zip(idx,fl))
    base=fl[0][2]-4; o=bytearray(d[:4084])+b'LIST'+struct.pack('<I',len(body)+4)+b'movi'+body+b'idx1'+struct.pack('<I',16*len(idx))+b''.join(t+struct.pack('<3I',f[1],a+base,s) for (t,a,s),f in zip(idx,fl))+d[oi+8+u(oi+4):]
    struct.pack_into('<I',o,4,u(4)+len(o)-len(d)); return d,bytes(o)
if __name__=='__main__':
    import song; t0=time.time(); N=sys.argv[2:]
    if sys.argv[1]=='draw':
        with ProcessPoolExecutor(6) as X: print(list(X.map(draw,N)))
    else:
        CAP=dict(p.split('=') for p in os.environ.get('CAP','').split(',') if p); J=[]
        for n in N:
            if n=='061': J+=[('061',1032,1068,1.15),('061',1163,1309,1.15)]; continue
            F,c=cuts(n); c=[c[0]]+[k for i,k in enumerate(c[1:],1)]; J+=[(n,a,b,float(CAP.get(n,1))) for a,b in zip(c,c[1:]+[len(F)])]
        J.sort(key=lambda j:j[1]-j[2])
        with ProcessPoolExecutor(14) as X: R=dict(zip(J,X.map(seg,J)))
        for n in N:
            S=sorted(j for j in R if j[0]==n); L=[x for j in S for x in R[j][0]]
            if n=='061':
                L=[b for _,b in tm1.avi_frames(src(n))]
                for j in S: L[j[1]:j[2]]=R[j][0]
            st=[x for j in S for x in R[j][1]]; d,o=write(n,L); open(f'work/mv/{n}.AVI','wb').write(o)
            print(n,'다시 쓴',len(st),'/',len(L),'크기',len(d),'→',len(o),'섹터',(len(o)+2047)//2048-(len(d)+2047)//2048,'평균 오차 최대',max(x[3] for x in st),'거친 단계 최대',max(x[4] for x in st),'최대 덩어리',max(map(len,L)),'avih',struct.unpack_from('<I',d,d.find(b'avih')+36)[0])
    print(f'{time.time()-t0:.0f}초')
