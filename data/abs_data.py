# 아오무시 특별편 그림 글자. 말끝 ノデ = 거시다, 青ムシ抄 = 아오무시쇼(12-27 하스피)
import numpy as np,cv2
T={}
def t(k):
    def d(f): T[k]=f; return f
    return d
def dil(m,n): return cv2.dilate(m.astype('u1'),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*n+1,)*2))>0
def bx(p,b): m=np.zeros(p.a.shape[:2],bool); m[b[1]:b[3],b[0]:b[2]]=1; return m
def smooth(p,er,ok,noise=2,sg=(2,5,14)):
    V=ok&~er; num=den=0
    for s_,w in zip(sg,(1,.02,.0004)): num=num+w*cv2.GaussianBlur(p.o*V[...,None].astype('f4'),(0,0),s_); den=den+w*cv2.GaussianBlur(V.astype('f4'),(0,0),s_)
    p.a[er]=(num/np.maximum(den,1e-9)[...,None])[er]+p.r.normal(0,noise,(int(er.sum()),1))
def vert(p,x,y0,y1,s_,f,z,col,**k):
    """세로 글: y0~y1 에 고르게(빈칸은 .5)"""
    u=[.5 if c==' ' else 1 for c in s_]; a=0
    for c,w in zip(s_,u):
        if c!=' ': p.text(x,y0+(y1-y0)*(a+w/2)/sum(u),c,f,z,col,**k)
        a+=w
def white(p,b,thr=200,grow=1): er=dil(p.o.mean(2)<thr,grow)&bx(p,b); p.a[er]=np.median(p.o[bx(p,b)&(p.o.mean(2)>230)],0)
BK=(8,8,10)
@t('0000.0')
def _(p):
    yy,xx=np.mgrid[:224,:320]; E=np.hypot((xx-256)/58,(yy-103)/78)<1; er=(dil(p.o.mean(2)<225,1)&E)|((bx(p,(221,150,236,182))|bx(p,(270,38,299,112)))&(np.hypot((xx-256)/61,(yy-103)/84)<1)); p.a[er]=np.median(p.o[E&(p.o.mean(2)>230)],0); vert(p,284,42,98,'너느은','j',19,BK); vert(p,257,42,166,'누구의 몇 시로','j',19,BK); vert(p,230,42,166,'가고 싶은 거신가?','j',16.5,BK)
    o=p.o; g=o.mean(2); s=o.max(2)-o.min(2); b=bx(p,(4,3,118,46)); lt=(s<34)&(g>70); dk=g<20; m=dil(lt,1)|(dk&dil(lt,6)); er=dil(m,1)&b; smooth(p,er,~dil(m,2)&(g>14),3,(3,7,20))
    x=[15,37,59,80,103]
    for c,X,z in zip('아오무시쇼',x,(42,)*5): p.text(X+1.6,25.6,c,'B',z,(168,164,168),ol=(.8,(168,164,168))); p.text(X,24,c,'B',z,(0,0,0),ol=(.8,(0,0,0)))
def disc(n):
    def f(p):
        d=(p.o.mean(2)<215)&(p.o.max(2)-p.o.min(2)<40); nc,L,S_,_=cv2.connectedComponentsWithStats((d&bx(p,(0,0,150,130))).astype('u1'),connectivity=8); m=np.zeros_like(d)
        for i in range(1,nc):      # 글자 덩어리만: 상자가 글 영역 안에 다 들어가고 테두리·손과 안 이어진 것
            x,y,w,h=S_[i][:4]
            if x+w<=128 and y+h<=116 and y>=8 and w<40 and h<36: m|=L==i
        p.a[dil(m,1)&~(d&~m)]=np.median(p.o[bx(p,(2,8,120,110))&(p.o.mean(2)>230)],0)
        for y,s_,x in((24,'마치',22),(60,f'DISC {n}'+'을를'[n-1],6),(97,'넣는 거시다',4)): p.text(x,y,s_,'j',25,BK,an='lm',sx=.96)
        p.text(84,24,'의','j',25,BK,sx=.96)
        for q in(((12,30),(12,13),(19,13)),((70,18),(70,35),(63,35))): m=np.zeros((224*4,320*4),'u1'); cv2.polylines(m,[np.int32(np.float32(q)*4)],False,255,10,cv2.LINE_AA); p.stamp(cv2.resize(m,(320,224),interpolation=cv2.INTER_AREA).astype('f4')/255,BK)
    return f
T['0001.0']=disc(1); T['0002.0']=disc(2)
BL=(0,92,160); HI=(236,240,244)
def beam(p,er,b):
    """빛 웅덩이 가장자리: 타원 반지름이 같은 화소는 같은 색 → 글자 없는 화소로 반지름별 색을 재서 채움(가운데·비율은 가장 잘 맞는 값)"""
    o=p.o; yy,xx=np.mgrid[:o.shape[0],:o.shape[1]]; ok=~dil(er,1)&bx(p,(b[0]-6 if b[0]>200 else 0,max(0,b[1]-10),320 if b[0]>200 else b[2]+14,min(224,b[3]+8)))&(o[...,2]<=o[...,0]+8)&(o.mean(2)>85); g=o.mean(2); best=None; Y_,X_=(v[::7] for v in np.nonzero(ok)); G_=g[Y_,X_]
    for cx in range(60,221,8):
        for cy in range(60,291,12):
            for q in(.35,.45,.55,.65,.75,.85,1,1.15,1.35):
                k=(np.hypot(X_-cx,(Y_-cy)*q)/2).astype(int); n=np.bincount(k); m=np.bincount(k,G_)/np.maximum(n,1); e=((G_-m[k])**2).mean()
                if best is None or e<best[0]: best=(e,cx,cy,q)
    _,cx,cy,q=best; R=np.hypot(xx-cx,(yy-cy)*q); k=R[ok]; od=np.argsort(k); ks=k[od]; C=[np.convolve(np.pad(o[ok][od,c],15,'edge'),np.ones(31)/31,'valid') for c in range(3)]; p.a[er]=np.stack([np.interp(R[er],ks,c) for c in C],1)+p.r.normal(0,2,(int(er.sum()),1)); p.info=best[0]**.5
def cover(p,a=True):
    o=p.o; blue=(o[...,2]>o[...,0]+14)
    for b in((20,12,45,108),(266,10,312,158)) if a else ((266,10,312,158),): er=dil(blue,3)&bx(p,b); beam(p,er,b)
    if a: [p.text(x+.8,y+.8,c,'M',19,HI) or p.text(x,y,c,'M',19,BL) for x,y,c in zip([32]*6,(20,36,52,68,84,100),'아오이노리오')]
    for c,y in zip('아오무시쇼',(26,55,84,113,142)): p.text(290,y+1.4,c,'M',32,HI); p.text(288.6,y,c,'M',32,BL)
@t('0003.0')
def _(p): cover(p)
@t('0004.2')
def _(p): cover(p)
@t('0004.1')
def _(p): cover(p,False)
@t('0015.2')
def _(p):
    p.a[:]=p.a[0,100]
    for c,x,y,z,r in(('만',34,148,54,38),('세',82,99,56,30),('에',133,63,46,24),('에',181,40,46,20),('!',222,25,46,18),('!',240,18,46,16)): p.text(x+3,y+2,c,'h',z,(20,10,90),rot=r); p.text(x,y,c,'h',z,(255,0,40),rot=r)
@t('0003.1')
def _(p):
    o=p.o; blue=o[...,2]>o[...,0]+10
    for b in((98,18,122,66),(204,18,228,86)): er=dil(blue,2)&bx(p,b); smooth(p,er,~dil(blue,1)&(o.mean(2)>85),2,(1.8,4,10))
    B2=(60,132,176)
    for c,y in zip('아오이노리오',(25,33,41,49,57,65)): p.text(110.4,y-1.6,c,'M',9.6,B2)
    for c,y in zip('아오무시쇼',(27.5,40.5,53.5,66.5,79.5)): p.text(216.8,y+.8,c,'M',14.5,HI); p.text(216,y,c,'M',14.5,B2)

def lay(p,items,sh=None):
    """[(글자,x,y,글꼴,크기,회전)] → 화소 마스크. 색표 그림이라 테두리·그림자는 겹쳐 찍음"""
    q=type(p)(np.zeros_like(p.a)); [q.text(x,y,c,f,z,(255,)*3,rot=r) for c,x,y,f,z,r in items]; return q.a[...,0]/255
def flat(p,b): p.a[b[1]:b[3],b[0]:b[2]]=(0,0,255)
def hard(p,m,col,t=.5): p.a[m>t]=col
def dl(m,n): return cv2.dilate(m,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*n+1,)*2))
def cells(p,items,f,bold=0):
    """[(글자,왼x,위y,폭,높이)] 잉크를 칸에 꼭 맞춘 마스크(4배로 그려 줄임)"""
    import still; from PIL import Image,ImageDraw
    H,W=p.a.shape[:2]; L=np.zeros((H*4,W*4),'u1'); F=still.ft(f,400)
    for c,x,y,w,h in items:
        q=F.getbbox(c,stroke_width=bold); T=Image.new('L',(q[2]-q[0],q[3]-q[1])); ImageDraw.Draw(T).text((-q[0],-q[1]),c,font=F,fill=255,stroke_width=bold); m=np.array(T.resize((round(w*4),round(h*4)),Image.LANCZOS)); X,Y=round(x*4),round(y*4); v=L[Y:Y+m.shape[0],X:X+m.shape[1]]; np.maximum(v,m[:v.shape[0],:v.shape[1]],out=v)
    return cv2.resize(L,(W,H),interpolation=cv2.INTER_AREA).astype('f4')/255
@t('0089.1')
def _(p):      # ノデェ〜ッ! → 거시다아~! (물결·느낌표는 원본 그대로, 하트 무늬는 원본 글자에서 빌림)
    o=p.o; flat(p,(0,0,318,136)); flat(p,(524,98,558,136))
    m=cells(p,[('거',6,18,68,92),('시',84,14,66,92),('다',161,18,70,92),('아',242,26,68,82)],'h'); sh=np.maximum.reduce([np.roll(m,(k,k),(0,1)) for k in(1,2,3)]); hard(p,sh,(24,16,24))
    src=o[93:115,222:308]; tile=np.tile(np.vstack([src,src[:,::-1]]),(4,8,1))[:136,:632]; q=m>.5; p.a[q]=tile[q]
@t('0100.3')
def _(p):      # いじめカッコ悪い
    flat(p,(112,0,216,200)); y=[26,62,98,134,170]; I=[('따',187,30,'j',48,0),('돌',187,72,'j',48,0),('림',187,114,'j',48,0),('은',187,156,'j',48,0)]+[(c,140,q,'j',48,0) for c,q in zip('꼴사납다',(30,72,114,156))]
    m=lay(p,I); hard(p,dl(m,1),(56,56,64)); q=m>.5; p.a[q]=(255,255,255)
@t('0133.1')
def _(p):      # 麻薬やめますか それとも 美少女やめますか
    flat(p,(68,0,288,216)); C=lambda s_,x,y0,y1,w,z:[(c,x-w*k/2,y0+(y1-y0)*i/len(s_),w*k,(y1-y0)/len(s_)-3) for i,(c,k) in enumerate(zip(s_,z))]
    I=C('마약',246,4,82,60,(1,1))+C('그만둡니까',246,84,214,46,(1,1,1,1,1))+C('아니면',168,20,100,32,(1,1,1))+C('미소녀',101,4,102,58,(1,1,1))+C('그만둡니까',101,104,214,44,(1,)*5)
    m=cells(p,I,'B',5); hard(p,dl(m,2),(8,8,8)); p.a[m>.45]=(250,250,250)
@t('0114.1')
def _(p):      # 官能亭 砂夢猫 = 간노테이 샤무네코
    b=(6,8,44,98); er=dil(p.o.mean(2)<225,1)&bx(p,b); p.a[er]=(255,255,255)
    [p.text(35,y,c,'h',12,BK) for c,y in zip('간노테이',(16,28,40,52))]; [p.text(17,y,c,'h',19,BK) for c,y in zip('샤무네코',(34,52,70,88))]
@t('0178.0')
def _(p): p.a[:]=0; p.text(160,96,'끝','G',29,(255,255,255))
@t('0178.1')
def _(p): p.a[:]=0; p.text(5,16,'배드 엔딩','D',18,(136,136,136),an='lm')
def boost(p,top,name,age,yn,stamp=False):
    """0163·0164 응원 그림: 왼쪽 세로 이름, 오른쪽 위 붓글씨 판"""
    o=p.o; b=(8,yn,32,184); w=(o.min(2)>150)&bx(p,b); m=(dil(w,3)|dil((o.max(2)<70)&bx(p,b),1))&bx(p,(6,yn-3,36,186)); smooth(p,m,~dil(w,3)&(o[...,2]>150)&(o[...,0]<90),5,(3,7,20))
    n=len(name); h=min(18,(184-yn)/n)
    for i,c in enumerate(name):
        for d,col in((1.4,(0,10,40)),(0,(255,255,255))): p.text(22+d,yn+h*(i+.5)+d,c,'G',14.5,col)
    p.a[12:107,292:308]=(252,252,252); k=cells(p,[(c,293,y,14,h) for c,y,h in zip('힘내라아오시',(12.4,25.6,38.6,51.6,64.4,94.6),(12.2,11.8,11.8,11.6,11.2,11.6))],'B',5); m=np.zeros((224*8,320*8),'u1')
    for q,w0,w1 in[((a,b),w,v) for a,b,w,v in(((294.6,79.2),(295.6,84.8),1.7,1.5),((294.4,79.4),(304.2,78.5),1.4,1.9),((304.2,78.6),(303.2,84.6),1.9,1.6),((295.6,84.7),(303.4,84.3),1.4,1.4),((293.2,88),(306.6,87),1.5,2.1),((300.2,88),(299.2,92.8),2,1.2))]:
        for t_ in np.linspace(0,1,60): cv2.circle(m,tuple(int(round(8*(q[0][d]*(1-t_)+q[1][d]*t_+.5*d))) for d in(0,1)),max(1,round(4*(w0*(1-t_)+w1*t_))),255,-1)      # «무»는 속이 막히지 않게 붓 획을 직접
    k=np.maximum(k,cv2.resize(m,(320,224),interpolation=cv2.INTER_AREA).astype('f4')/255); p.stamp(np.clip(k*1.25,0,1),(6,6,6))
    if stamp:      # よくできました → 참 잘했어요
        yy,xx=np.mgrid[:224,:320]; z=(np.hypot((xx-172)/14.5,(yy-32)/19.5)<1)&~((xx>174)&(yy<15+(xx-174)*.9)&(xx<181))|bx(p,(179,44,189,50)); rd=(o[...,0]-o[...,1]>40); er=dil(rd&z,1)&z; L_=er&(xx<179); p.a[L_]=(252,252,252); smooth(p,er&(xx>=179),(xx>=180)&~dil(rd,1),2,(1.5,4,9))
        k=cells(p,[('참',161,17,11.5,12),('잘',174,17,11.5,12),('했',158.6,31.5,9,11.5),('어',168.6,32,8.6,10.5),('요',178,32,8.6,10.5)],'G'); p.stamp(np.clip(k*1.3,0,1),(240,10,14))
PEN=(84,88,92)
def kid(p,b,items,hollow=True,col=PEN,bold=0):
    """아이 손글씨: 종이의 원래 글씨를 지우고 새로. hollow=속 빈 글자"""
    p.a[b[1]:b[3],b[0]:b[2]]=np.where((p.o[b[1]:b[3],b[0]:b[2]].mean(2)<243)[...,None],np.array((254,254,254),'f4'),p.o[b[1]:b[3],b[0]:b[2]])
    if not hollow: p.stamp(np.clip(cells(p,items,'p',bold)*1.5,0,1),col); return
    a=cells(p,items,'p',26); c=cells(p,[(q,x+1.3,y+1.3,w-2.6,h-2.6) for q,x,y,w,h in items],'p',10); p.stamp(np.clip(a*1.2,0,1),col); p.stamp(np.clip(c*1.5,0,1),(254,254,254))
def B(k,nm,age,yn,stamp,*kids):
    def f(p):
        boost(p,0,nm,age,yn,stamp); [kid(p,*q[:2],**(q[2] if len(q)>2 else {})) for q in kids]
    T[k]=f
B('0163.0','마츠시타슌스케',4,48,0)
B('0163.1','초4남자',10,122,0,((72,170,133,192),[('노',76,172,15,17),('리',96,171,13,18),('오',113,172,15,17)],dict(hollow=False,col=(50,44,60),bold=4)))
B('0164.0','후루카와요이치',7,62,1,((68,151,175,193),[('쿠',70,155,23,30),('로',96,157,23,29),('카',122,154,23,33),('와',148,157,24,31)]))
B('0164.1','후루카와요이치',7,62,1,((64,152,170,187),[('흰',66,153,30,31),('돼',102,154,30,30),('지',139,153,25,31)]))
B('0164.2','후루카와요이치',7,62,1,((74,130,176,175),[('노',78,137,25,29),('리',110,134,24,33),('오',143,137,26,30)]))
B('0164.3','후루카와쥰야',5,62,1,((111,155,174,164),[],dict(hollow=False)),((83,162,174,192),[('흰',88,163,23,24),('돼',117,164,24,24),('지',148,163,18,24)],dict(hollow=False,bold=2)),((62,93,74,103),[('노',63,93.5,10,9.5)],dict(hollow=False)))
# ── 끝·배드 엔딩·제목·예고 화면(틀 공통) ──
for n in('0179','0259','0361','0511','0618'): T[n+'.0']=T['0178.0']; T[n+'.1']=T['0178.1']
WT=(255,255,255)
def mix(p,x,y,s_,z,col,an='l',f='h'):
    """글꼴에 없는 부호(『』·…)는 나눔고딕 엑스트라볼드로 대신 찍는 한 줄. 폭을 돌려줌"""
    import still; F=lambda c:'G' if c in '『』·…「」' else f
    w=[still.ft(F(c),z*4).getlength(c)/4*(.62 if c in '『』' else .7 if c=='·' else 1) for c in s_]; X=x-{'l':0,'m':sum(w)/2,'r':sum(w)}[an]
    for c,q in zip(s_,w):
        if c!=' ':
            dx={'『':-.19,'』':.19}.get(c,0)*z; b=F(c)=='G'; p.text(X+q/2+dx,y-(2 if c=='』' else 0),c,F(c),z*(1.1 if c in '『』' else 1),col,ol=(.45,col) if c in '·…' else (.12,col) if b else None)
        X+=q
    return sum(w)
def card(k,head,title,end='',top='',f='h'):
    """검은 화면 흰 글자. 제목은 원본 제목 줄의 가운데에(화면 밖으로 나가지 않게)"""
    def g(p):
        w=np.nonzero((p.o[108:136].mean(2)>60).any(0))[0]; c=(w[0]+w[-1])/2; p.a[:]=0; z=21; q=type(p)(p.a); L=mix(q,0,0,title,z,WT,f=f)
        zz=z if L<292 else z*292/L; L=min(L,292); c=min(max(c,L/2+12),308-L/2)
        if top: mix(p,145,25,top,z,WT,'m')
        mix(p,27,86,head,z,WT)
        if f=='h': mix(p,c,121,title,zz,WT,'m')
        else: mix(p,c,121,title,18,WT,'m',f)
        if end: mix(p,303,201,end,z,WT,'r')
    T[k]=g
SP='아오무시쇼·특별편'
card('0180.0',SP,'『스캔들·스쿠프』'); card('0181.0',SP,'『안녕, 느끼한 오빠』'); card('0260.0',SP,'『훌라 댄스의 개』'); card('0362.0',SP,'『쾌기 아오무시 사나이』',f='m'); card('0512.0',SP,'『악어 vs 마린 아오무시』'); card('0619.0',SP,'『스타더스트 메모리』')
E1,E2,E3,E4,E5='『어째서냐!? 주인공은 변태 소년』','『검은 편집자!! 악몽의 퇴짜 지옥』','『야한 만화 세계 제일 결정전』','『예기치 못한 대괴총 사고!!』','『잘 있거라 재난의 나날, 그리고…』'
for k,n,t_ in(('0182',1,E1),('0261',2,E2),('0363',3,E3),('0513',4,E4)): card(k+'.0',f'제{n}화',t_,'끝')
for k,n,t_ in(('0182','제2화',E2),('0261','제3화',E3),('0363','제4화',E4),('0513','최종회',E5)): card(k+'.1',n,t_,'……로 이어진다','다음 회 예고')
@t('0069.2')
def _(p):      # 亜美決定! 투명 바탕에 검은 글자
    flat(p,(0,0,48,184)); m=cells(p,[('아',2,1,36,33),('미',2,39,36,33),('결',2,77,36,35),('정',2,117,36,35),('!',13,155,13,28)],'G',10); hard(p,m,(0,0,0))
def cred(k,items,bg):
    def g(p):
        p.a[:]=bg
        for s_,x,y,z,sp in items:
            m=lay_text(p,s_,x,y,z,sp)
            for d in(1,2): hard(p,np.roll(m,(d,d),(0,1)),(0,0,0))
            if bg[2]: hard(p,m,(255,255,255))
            else: p.stamp(m,(255,255,255))
    T[k]=g
def lay_text(p,s_,x,y,z,sp): q=type(p)(np.zeros_like(p.a)); q.text(x,y,s_,'h',z,WT,sp=sp); return q.a[...,0]/255
cred('0052.1',[('제작',159,70,20,2),('아오이 제작 위원회',160,110,28,1)],(0,0,0)); cred('0052.22',[('아오이 제작 위원회',112,16,28,1)],(0,0,255)); cred('0052.23',[('제작',21,10,20,2)],(0,0,255)); cred('0060.9',[('출연',26,13,25,2)],(0,0,255))
# ── 그림30: 표지·의성어·로고·별점 등 ──
def rows(p,er,b,noise=0):
    """가로 결 판: 줄마다 글자 없는 화소에서 색을 뽑아 채움"""
    x0,y0,x1,y1=b; er=er&bx(p,b)
    for y in range(y0,y1):
        q=np.flatnonzero(~er[y,x0:x1])+x0; e=np.flatnonzero(er[y])
        if len(e) and len(q)>4:
            v=np.stack([np.interp(e,q,cv2.blur(p.o[y,q][:,None,c],(1,9))[:,0]) for c in range(3)],1); p.a[y,e]=v+p.r.normal(0,noise,(len(e),1))
def shear(m,k,cy):
    return cv2.warpAffine(m,np.float32([[1,-k,k*cy],[0,1,0]]),m.shape[::-1],flags=cv2.INTER_LINEAR)
@t('0166.1')
def _(p):      # 잡지 표지(확정한 정지 화면 T1.45 와 같은 문구, 크게 잘린 화면)
    o=p.o; K=(10,8,8); md=lambda b,g=60:np.median(o[b[1]:b[3],b[0]:b[2]][o[b[1]:b[3],b[0]:b[2]].mean(1 if 0 else 2)>g],0)
    wh=np.array((248,248,248.)); yl=md((240,60,308,200),120); band=np.zeros((224,320),'u1'); cv2.fillPoly(band,[np.int32([(0,0),(249,0),(249,2),(236,21),(0,21)])],1); p.a[band>0]=wh
    q=type(p)(p.a)
    for s_,x,w,c in(('간',-22,58,(255,16,72)),('춘',66,84,(44,40,255)),('여',156,60,(255,16,72)),('성',214,56,(255,16,72))):
        import still; from PIL import Image,ImageDraw
        F=still.ft('h',300); B=F.getbbox(s_); I=Image.new('L',(B[2]-B[0],B[3]-B[1])); ImageDraw.Draw(I).text((-B[0],-B[1]),s_,font=F,fill=255); g=np.array(I.resize((w*4,54*4)),'f4')/255
        L=np.zeros((224*4,(320+80)*4),'f4'); X=(int(x-w/2)+80-0)*4; L[:19*4,X:X+w*4]=g[35*4:]; L=shear(L,.22,0); m=cv2.resize(L[:,80*4:],(320,224),interpolation=cv2.INTER_AREA); s=np.roll(m,(3,5),(0,1)); s[:3]=0; s*=band; m*=band
        p.stamp(s,(168,168,176)); p.stamp(m,c)
    p.fill((254,0,309,12),md((253,0,306,13),110)); p.text(280,4,'격사!!','G',16,K)
    p.fill((239,17,312,224),yl); p.fill((237,26,240,224),yl)
    for c,y in zip('코즈키미카레',(35,67,99,142,174,206)): p.text(290,y,c,'h',35,K,sx=1.12)
    for c,y in zip('푹빠진고교생T군',(36,66,87,117,138,159,182,204)): p.text(254,y,c,'h',23,K)
    p.fill((0,22,9,224),md((0,30,10,220),110)); 
    for i,c in enumerate('쿠라로 게임에 출연'): 
        if c!=' ': p.text(1,33+i*20,c,'h',19,K)
    R=(214,20,10); p.fill((46,195,129,224),md((46,195,129,203),110)); p.text(88,207,'며느리 게임을','h',14.5,R); p.text(88,224,'뺏는 시어머니!!','h',14,R)
    p.fill((131,195,151,224),md((131,195,151,224),110)); vert(p,146,196,231,'장갑으','G',9,K); vert(p,137,196,236,'가을멋','G',11.5,(36,36,200))
    p.fill((153,195,183,224),md((153,195,183,224),130)); vert(p,178,196,229,'특급정','G',8.6,(20,50,40)); vert(p,168.5,196,232,'숨은캐','G',10,(36,60,200)); vert(p,158,196,232,'콘겟치','G',10,(36,60,200))
    p.fill((186,195,235,224),(255,0,0)); vert(p,222,196,240,'시부','h',20,(255,)*3); vert(p,198,196,240,'보증','h',17,(255,)*3)
    blue=(o[...,2]>240)&(o[...,0]<8)&(o[...,1]<8); p.a[blue]=(0,0,255)
@t('0173.6')
def _(p):      # バン → 콰앙(가방은 그대로)
    o=p.o; ye=(o[...,0]>200)&(o[...,1]>200)&(o[...,2]<140); br=(o[...,0]>o[...,2]+12)&~dil(ye,1); n,L,S,_=cv2.connectedComponentsWithStats(br.astype('u1')); br=np.isin(L,[i for i in range(1,n) if S[i][4]>60]); er=dil(ye,5)&~dil(br,2)|ye; p.a[er]=(0,0,255)
    m=lay(p,[('콰',84,30,'h',50,14),('앙',168,134,'h',46,14)]); hard(p,dl(m,2),(8,8,8)); p.a[m>.5]=(255,255,72)
    bag=~er&~((o[...,2]>240)&(o[...,0]<8)&(o[...,1]<8)); p.a[bag]=o[bag]
def botsu(p):
    white(p,(38,38,108,168)); [p.text(74,y,c,'G',52,BK) for c,y in(('퇴',74),('짜',134))]
T['0211.0']=T['0213.3']=botsu
def idol(p,x0,y0,k_,red):
    """アイドール ペロペロ 69 → 아이돌 날름날름 69 (69 는 원본). x0,y0,k_ = 로고 왼위와 배율"""
    o=p.o; rd=(o[...,0]>200)&(o[...,1]<90)&(o[...,2]<90); n,L,S,_=cv2.connectedComponentsWithStats(rd.astype('u1'),connectivity=4); big=[i for i in range(1,n) if S[i][0]>x0+165*k_ and S[i][2]>40*k_]; A=np.isin(L,big); B=rd&~A
    D=lambda m:cv2.distanceTransform((~m).astype('u1'),cv2.DIST_L2,5); da,db=D(A),D(B); top=np.zeros_like(rd); top[:round(y0+93*k_)]=1; k=(da<=db)&(da<14)&(np.cumsum(A,1)>0); bg=o[0,0] if o[0,0].sum()<9 else np.array((0,0,255.)); p.a[top&~k]=bg
    X=lambda v:x0+v*k_; Y=lambda v:y0+v*k_
    u=shear(cells(p,[(c,X(a),Y(1),w*k_,43*k_) for c,a,w in(('아',12,56),('이',74,42),('돌',122,54))],'h',0),.3,Y(44)); d=shear(cells(p,[(c,X(38+i*35.5),Y(50),31*k_,29*k_) for i,c in enumerate('날름날름')],'G',1),.18,Y(79)); m=np.maximum(u,d)
    v=m>.5; y=np.zeros_like(v)
    for i in range(1,4): y|=np.roll(v,(1,i),(0,1))
    if bg[2]: p.a[dil(y|v,1)&~k&top]=(8,8,8)
    p.a[y&~k]=(255,248,0); p.a[v&~k]=red; p.info=(len(big),)
@t('0222.0')
def _(p): idol(p,7,48,1,(255,0,0))
@t('0452.4')
def _(p):
    idol(p,2,0,.81,(255,48,48)); p.a[76:104]=(0,0,255); m=lay(p,[('초저질화 전설',127,90,'G',24,0)]); m=shear(m,.25,90); hard(p,np.roll(m,(1,1),(0,1)),(0,0,0),.35); p.a[m>.45]=(120,196,232)
@t('0232.1')
def _(p):
    flat(p,(0,0,240,40)); m=lay(p,[('들추는 만남 알몸의 하늘',118,20,'m',22,0)]); hard(p,dl(m,1),(0,0,0),.4); q=m>.22; p.a[q]=np.clip(m[q]*1.5,0,1)[:,None]*np.array((255,)*3)
@t('0275.5')
def _(p):
    p.a[:]=0; q=type(p)(p.a)
    vert(q,240,4,112,'흰돼지 네놈','m',23,WT); vert(q,160,10,190,'지금은 두고 보자','m',23,WT); vert(q,80,68,196,'용서 못 한다','m',23,WT); q.text(17,139,'by','m',14,WT); vert(q,17,150,196,'아오이','m',14,WT)
    g=np.array(q.a,'f4'); p.a[:]=np.clip(g+cv2.GaussianBlur(g,(0,0),1.6)*.55,0,255)
@t('0346.3')
def _(p):      # バーン → 두둥!
    flat(p,(0,0,272,128)); m=cells(p,[('두',6,14,104,106),('둥',114,6,96,112),('!',222,4,38,104)],'B',9); hard(p,dl(m,2),(255,)*3); p.a[m>.5]=(32,136,72)
@t('0364.0')
def _(p):      # 大マンション荘 → 대맨션장 (비스듬한 간판)
    o=p.o; P=np.zeros((224,320),'u1'); cv2.fillPoly(P,[np.int32([(74,73),(146,0),(149,0),(149,46),(137,54),(90,94),(80,103),(74,113)])],1); P=P>0; g=o.mean(2); f=cv2.GaussianBlur(g,(0,0),12); dk=P&(g<np.percentile(g[P],62)-9); er=dil(dk,1)&P; ok=~dil(dk,1)&P; smooth(p,er,ok,2.5,(2.5,6,16))
    import still; from PIL import Image,ImageDraw
    I=Image.new('L',(880,240)); d=ImageDraw.Draw(I); F=still.ft('G',235)
    for i,c in enumerate('대맨션장'): d.text((110+i*220,120),c,font=F,fill=255,anchor='mm')
    M=cv2.getPerspectiveTransform(np.float32([(0,0),(880,0),(880,240),(0,240)]),np.float32([(78,73),(147,9),(147,43),(78,97)])*4); m=cv2.warpPerspective(np.array(I),M,(1280,896)); p.stamp(cv2.resize(m,(320,224),interpolation=cv2.INTER_AREA).astype('f4')/255,np.percentile(o[dk],20,axis=0))
def san(p):
    o=p.o; lt=o[...,2]>95; n,L,S,_=cv2.connectedComponentsWithStats(lt.astype('u1')); lt=np.isin(L,[i for i in range(1,n) if S[i][4]<900])&bx(p,(30,38,186,88)); er=dil(lt,2); smooth(p,er,~dil(lt,3)&(o[...,2]<80),3,(3,8,20)); 
    for d,c in((1,(232,140,60)),(0,(255,234,246))):
        for s_,x,y,r in(('아',50,65,5),('오',77,64,-4),('무',104,65,4),('시',131,62,-3),('씨',163,63,4)): p.text(x,y,s_,'j',31,c,rot=r,ol=(d*.8+.5,c))
T['0369.0']=T['0370.0']=T['0371.0']=san
def board(p,b,thr,L,z,f='G'):
    """결 있는 금속 판의 흰 글자(검은 그림자)"""
    o=p.o; g=o.mean(2); w=(g>thr)&bx(p,b); er=dil(w,1)
    for i in(1,2): er|=np.roll(dil(w,1),(i,i),(0,1))
    rows(p,er,b,2)
    for x,y,s_ in L:
        p.text(x+1.3,y+1.3,s_,f,z,(10,10,12),'lm'); p.text(x,y,s_,f,z,(250,)*3,'lm')
def plate(p,b,s_,x,y,z):
    o=p.o; w=(o.min(2)>105)&bx(p,b); smooth(p,dil(w,2)&bx(p,b),~dil(w,2)&bx(p,b),2,(2,5,14)); p.text(x,y,s_,'g',z,(250,)*3)
@t('0385.0')
def _(p):
    plate(p,(172,23,288,42),'12위  처녀자리',230,33,18); board(p,(169,59,300,102),165,((172,69.5,'럭키 컬러☆'),(250,69.5,'청죽 2호'),(172,92.5,'럭키 아이템☆'),(250,92.5,'나프탈렌')),11.5)
@t('0386.0')
def _(p):
    plate(p,(60,34,206,62),'처녀자리',128,49,25); board(p,(21,105,306,206),150,((25,119,'인생 최악의 종말……아니 주말.'),(25,143,'무엇을 해도 잘 풀리지 않습니다.'),(25,167,'오늘의 행동이 인생을 좌우할지도….'),(25,191,'얌전히 방에서 지냅시다.')),16.5)
@t('0325.9')
def _(p):      # ヤッタノデ → 해낸 거시다 (빨간 글자 + 아래 소실점으로 뻗는 청록 기둥)
    H,W=192,280; m=cells(p,[('해',2,6,62,84),('낸',60,2,52,66),('거',118,8,48,72),('시',164,2,46,82),('다',212,8,54,66)],'h'); m=shear(m,.12,50); v=m>.5; vx,vy=138.,300.; yy,xx=np.mgrid[:H,:W].astype('f4'); body=np.zeros((H,W),bool); edge=np.zeros((H,W),bool)
    ang=np.arctan2(xx-vx,vy-yy); hid=np.zeros((H,W),bool)
    c,_h=cv2.findContours(v.astype('u1'),cv2.RETR_LIST,cv2.CHAIN_APPROX_SIMPLE); C=[cv2.approxPolyDP(q,5,True)[:,0] for q in c]
    for s_ in np.linspace(0,.75,200):
        M=np.float32([[1/(1-s_),0,vx-vx/(1-s_)],[0,1/(1-s_),vy-vy/(1-s_)]]); body|=cv2.warpAffine(v.astype('f4'),M,(W,H),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP)>.5
    t_=(np.sin(ang*13+.6)+np.sin(ang*29))*.25+.5; t_=np.clip(t_*.8+(yy/H-.45)*.5,0,1)[...,None]; col=np.array((0,88,72.))*(1-t_)+np.array((72,152,136.))*t_
    L=np.zeros((H*4,W*4),'u1')
    for q in C:
        for i in range(len(q)):
            a,b,d=q[i-1],q[i],q[(i+1)%len(q)]; g=lambda z:np.arctan2(z[0]-vx,vy-z[1])
            if (g(a)-g(b))*(g(d)-g(b))>0: e=b+(np.array((vx,vy))-b)*.75; cv2.line(L,tuple(int(z*4+2) for z in b),tuple(int(z*4+2) for z in e),255,2,cv2.LINE_AA)
    # 모서리 빛줄기
    l=cv2.resize(L,(W,H),interpolation=cv2.INTER_AREA).astype('f4')[...,None]/255; col=col*(1-l)+np.array((152,208,196.))*l
    p.a[:]=(0,0,255); p.a[body]=col[body]; p.a[v]=(255,0,0)
def poly(p,q): m=np.zeros(p.a.shape[:2],'u1'); cv2.fillPoly(m,[np.int32(q)],1); return m>0
def sig(p,q,x,y,rot,z=25):
    """원고의 서명 砂夢猫 → 샤무네코: 굵은 획만 지우고 붓글씨"""
    er=dil(p.o.mean(2)<120,1)&poly(p,q); p.a[er]=(252,)*3; even(p,'샤무네코',x,y,'B',z,rot)
def even(p,s_,x,y,f,z,rot,ol=.5,gap=1.5):
    """붓글씨 한 줄을 고르게: 글자마다 잉크 가운데를 한 직선에, 글자 사이 틈은 같게"""
    import still; F=still.ft(f,round(z*4)); B=[F.getbbox(c,anchor='lm') for c in s_]; W=[(b[2]-b[0])/4 for b in B]; u=-(sum(W)+gap*(len(s_)-1))/2; a=np.radians(rot); c_,q_=np.cos(a),np.sin(a)
    for c,b,w in zip(s_,B,W):
        U=u+w/2+(F.getlength(c)/2-(b[0]+b[2])/2)/4; V=-(b[1]+b[3])/8; p.text(x+U*c_+V*q_,y-U*q_+V*c_,c,f,z,BK,rot=rot,ol=(ol,BK)); u+=w+gap
def path(p,s_,a,b,f,z,rot=0,ol=.3):
    n=max(1,len(s_)-1)
    for i,c in enumerate(s_):
        if c!=' ': p.text(a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n,c,f,z,BK,rot=rot,ol=(ol,BK))
def puff(p,s_,x,y,f,z,rot,w=1.5,sx=1.,sp=0):
    p.text(x+.8,y+.8,s_,f,z,BK,rot=rot,ol=(w,BK),sx=sx,sp=sp); p.text(x,y,s_,f,z,(252,)*3,rot=rot,ol=(.1,(252,)*3),sx=sx,sp=sp)
@t('0216.0')
def _(p):      # るぱんちら賛成 カリヲ吸ットルの白 / パンチラに クラクラリッス.. / 砂夢猫
    W=(253,)*3
    for q in([(5,62),(40,42),(84,24),(90,14),(108,14),(110,6),(130,0),(188,0),(192,14),(192,30),(172,34),(150,54),(95,75),(62,94),(44,118),(24,112),(16,100)],[(95,80),(172,33),(190,27),(202,42),(196,52),(165,62),(145,69),(128,81),(110,94),(98,94)],[(183,50),(200,44),(222,46),(255,74),(254,90),(237,89),(235,78),(222,79),(221,87),(203,87)],[(52,118),(74,118),(152,195),(150,214),(120,214),(52,146)]): p.a[poly(p,q)]=W
    # 가로글은 모두 종이 기울기(24도)로 나란히, 부제는 제목 오른끝에 맞춤, 세로글은 종이 왼쪽 모서리와 나란히
    p.a[54:74,186:195]=W; import still; A=24; c_,s_=np.cos(np.radians(A)),np.sin(np.radians(A)); at=lambda u,v:(18+u*c_+v*s_,81-u*s_+v*c_); L=lambda t,z:still.ft('j',round(z*4)).getlength(t)/4
    z1,z2=31,12; w1,w2=L('르팡치라 찬성',z1),L('카리를 빨아들인 하양',z2)
    puff(p,'르팡치라 찬성',*at(w1/2,0),'j',z1,A,1.5); p.text(*at(w1-w2/2,25),'카리를 빨아들인 하양','j',z2,BK,rot=A)
    p.text(212,66,'팡치라에','j',13.5,BK,rot=A)
    for i,c in enumerate('어질어질릿스'): p.text(66+i*17*s_,124+i*17*c_,c,'j',17,BK,rot=A)
    sig(p,[(233,185),(285,159),(298,168),(298,187),(246,214),(235,212)],266,187,A)
@t('0218.2')
def _(p):      # 水曜日のハメルの笛吹き美少女と七匹のしもべたち
    p.a[poly(p,[(4,60),(4,48),(50,24),(98,3),(130,1),(147,3),(151,20),(162,22),(205,20),(214,30),(206,44),(153,65),(146,60),(120,62),(100,74),(90,84),(64,99),(38,99),(34,86),(8,84)])]=(253,)*3
    p.a[82:93,13:23]=(253,)*3; puff(p,'수요일의 하멜',77,43,'j',24,24,1.3); p.text(96,69,'피리 부는 미소녀와','j',14,BK,rot=24); p.text(176,33.5,'일곱 마리의 하인들','j',9.2,BK,rot=24); sig(p,[(230,186),(258,160),(290,156),(297,170),(294,190),(246,212),(232,212)],262,191,24)
@t('0435.2')
def _(p):      # 상태 창: 이름과 ぷ·れ
    o=p.o; w=(o.min(2)>165); b1=bx(p,(23,6,100,16)); b2=bx(p,(22,46,32,59))|bx(p,(62,46,73,59)); er=dil(w&(b1|b2),1)&(b1|b2); smooth(p,er,~dil(w,1)&bx(p,(18,2,102,62)),4,(1.5,3,8))
    import still; from PIL import Image,ImageDraw
    F=still.ImageFont.truetype(still.B+'Galmuri-v2.40.3/Galmuri7.ttf',8); I=Image.new('1',(320,p.a.shape[0])); d=ImageDraw.Draw(I); d.fontmode='1'
    for x,y,c in((24,7,'요헤~이'),(66,7,'미나~코'),(23,48,'플'),(63,48,'레')): d.text((x,y),c,font=F,fill=1)
    p.a[np.array(I)]=(255,)*3
@t('0240.0')
def _(p):      # アイドール エ♡エ♡ 69 / 砂夢猫 (잉크 원고)
    yy,xx=np.mgrid[:224,:320]; q=poly(p,[(28,56),(52,46),(92,18),(120,10),(147,10),(148,40),(128,54),(88,66),(62,76),(50,84),(30,68)]); ln=np.interp(xx,(48,62,80,110,147),(90,68,52,45,46)); p.a[q]=(254,)*3; p.a[q&(yy>ln)&(xx>58)]=(2,)*3
    p.a[poly(p,[(70,74),(86,70),(87,82),(91,96),(74,99),(66,86)])|poly(p,[(110,60),(122,54),(124,68),(128,76),(113,80),(107,68)])]=(2,)*3
    puff(p,'아이돌',93,43,'h',39,27,1.7,1.08); puff(p,'에',78,86,'j',23,20,1.6); puff(p,'에',116,68,'j',21,20,1.6)
    m=lay(p,[('샤',156,212,'B',37,24),('무',177,203,'B',37,24),('네',198,193,'B',37,24),('코',217,184,'B',37,24)]); b=dl(m,5)*(cv2.GaussianBlur(p.r.random((224,320)).astype('f4'),(0,0),1.2)>.36); p.a[poly(p,[(140,206),(166,190),(186,180),(190,205),(170,224),(142,224)])]=(2,)*3; hard(p,b,(2,)*3); m=dl(m,0); p.stamp(np.clip(m*1.5,0,1),(254,)*3)
@t('0383.1')
def _(p):      # アイドール ペロペロ 69 (흑백 교정쇄)
    o=p.o; q=poly(p,[(81,150),(172,150),(176,154),(168,168),(163,176),(161,196),(95,196),(95,182),(86,172)]); hand=dil(o[...,0]>o[...,2]+22,2); q&=~hand; g=o.mean(2); lt=(g>178)&q; n,L,S,_=cv2.connectedComponentsWithStats(lt.astype('u1'),connectivity=4); er=dil(lt,2)&q; smooth(p,er,~er&~hand&(g>24)&((g<178)|~q),1.5,(1.6,4,14))
    u=shear(cells(p,[('아',84,152,27,22),('이',113,152,20,22),('돌',135,152,28,22)],'h',0),.25,174); d=shear(cells(p,[(c,97+i*15.5,178,14,16) for i,c in enumerate('날름날름')],'G',4),.12,195); m=np.maximum(u,d)
    k=~hand&(np.mgrid[:224,:320][1]<166); hard(p,dl(m,1)*k,(14,)*3,.4); w=np.clip(m*1.2,0,1)*(m>.3)*k; p.stamp(w,(208,214,224))
@t('0310.0')
def _(p):      # 세일러 돌즈 포스터
    o=p.o; g=o.mean(2); b=bx(p,(4,4,112,40)); er=dil(o[...,0]>o[...,2]-25,3)&b; smooth(p,er,~er&(o[...,2]>140)&(o[...,0]<150),4,(3,8,20))
    p.text(55,12.5,'무적 미소녀','G',11.5,(214,220,20)); p.text(58,28.5,'세일러 돌즈','h',22,(214,8,12),ol=(1.3,(236,214,226)))
    b=bx(p,(223,2,245,14))|bx(p,(223,14,320,30)); er=dil(g<112,1)&b; smooth(p,er,~dil(g<112,1),4,(2.5,6,16)); N=(8,26,52)
    p.text(225,8,'협찬','G',10,N,'lm'); p.text(226,18,'매주 토요일 밤 7:00~','G',7.6,N,'lm'); p.text(226,26,'TV 태양계에서 절찬 방영 중!!','G',7.4,N,'lm')
    for b in((113,171,159,186),(243,171,300,186)): rows(p,dil(o.max(2)<172,1)&~(o[...,2]>o[...,0]+70),b,2)
    p.text(115,179,'하게 적나라','G',9.6,(20,16,16),'lm'); p.text(245,179,'하게 대소동','G',10.4,(20,16,16),'lm')
    gy=np.median(o[215:221,20:200],(0,1)); p.fill((6,186,186,201),gy); p.fill((6,201,221,217),gy); LB=(120,176,228); B3=(44,24,214)
    for x,y,t_,z in((9,194,'이번 토·일은 토큐 토요코 옥상에서',12.6),(9,208.5,'우리와 함께 두근두근 첫 만남!!',15)): p.text(x-.8,y+.6,t_,'G',z,LB,'lm',ol=(.7,LB)); p.text(x,y,t_,'G',z,B3,'lm')
    p.fill((230,194,274,202),np.median(o[194:202,226:276][o[194:202,226:276,0]>o[194:202,226:276,1]+120],0)); p.text(252,198,'10월 14, 15일','G',7,(250,)*3); p.fill((226,203,244,216),gy); p.text(228,206.5,'1회','G',6.4,(16,)*3,'lm'); p.text(228,212.7,'2회','G',6.4,(16,)*3,'lm')
# ── 그림31: 마지막 묶음 ──
@t('0510.2')
def _(p): p.a[:]=255; p.text(159,109,'끝','h',100,BK)
@t('0514.1')
def _(p):      # 등판의 仮 → 임시
    b=bx(p,(20,56,53,82)); er=dil(p.o.mean(2)<70,1)&b; smooth(p,er,~er&(p.o.mean(2)>170),1,(2,5,12)); m=cells(p,[('임',22,59,14,20),('시',38,59,12.5,20)],'G',4); p.stamp(m,BK)
@t('0609.0')
def _(p):      # 偉ァいネェエエ! → 훌륭하네에에에에!
    p.a[:]=255
    for c,x,y,z,r in(('훌',58,66,116,6),('륭',146,66,116,4),('하',238,62,126,4),('네',52,176,130,6),('에',120,184,96,8),('에',174,172,80,8),('에',216,158,64,10),('에',248,146,48,10),('!',290,170,130,-6)): p.text(x,y,c,'B',z,BK,rot=r,ol=(1.2,BK))
def name(k,s_,mx):
    """배역 이름: 흰 글자 + 오른아래 검은 그림자, 왼쪽 맞춤"""
    def g(p):
        import still; H,W=p.a.shape[:2]; o=p.o; w=o.min(2)>200; Y=np.flatnonzero(w.any(1)); y=(Y[0]+Y[-1])/2; z=mx
        while sum(still.ft('h',round(z*4)).getlength(c)/4+1 for c in s_)>W-5: z-=.25
        y=max(y,z*.5+1); p.a[:]=(0,0,255); q=type(p)(np.zeros_like(p.a)); q.text(1,y,s_,'h',z,WT,an='lm',sp=1); m=q.a[...,0]/255
        for d in(1,2,3): hard(p,np.roll(m,(d,d),(0,1)),(0,0,0),.4)
        hard(p,dl(m,1)*(m>.12),(0,0,0),.2); v=m>.3; p.a[v]=(np.clip(m*1.15,0,1)[...,None]*255*np.ones(3))[v]
    T[k]=g
for n,a,b in(('0620','아오무시','아오이 노리오'),('0621','엠퍼러 쿠로카와','쿠로카와 이타치'),('0622','흰돼지','시로타 타쿠로'),('0623','요헤이','토비사와 요헤이'),('0624','아미 짱','쿠라시나 아미'),('0625','뾰족머리','타카미네 류지'),('0626','즈라르 성인','헤치마르')): name(n+'.1',a,21); name(n+'.2',b,30)
@t('0628.1')
def _(p):      # また会う日までなのデ
    g=p.o.mean(2); n,L,S,_=cv2.connectedComponentsWithStats((g<150).astype('u1')); m=np.isin(L,[i for i in range(1,n) if S[i][4]<700 and S[i][0]>58]); p.a[dil(m,3)&bx(p,(62,26,134,166))]=255; vert(p,113,30,118,'또 만날','j',20,BK); vert(p,80,28,158,'그날까지인 거시다','j',17,BK)
@t('0629.0')
def _(p): p.a[58:89]=0; p.a[122:165]=0; p.text(161,74,'아오무시쇼','G',24,WT); p.text(160,143,'완','G',33,WT)
@t('0630.0')
def _(p):      # おしまい → 이걸로 끝
    o=p.o; g=o.mean(2); b=bx(p,(166,146,302,188)); er=dil(g-cv2.erode(cv2.GaussianBlur(g,(0,0),1),np.ones((25,25)))>26,2)&b; smooth(p,er,~er&(g<110),1.5,(3,8,20))
    q=type(p)(np.zeros_like(p.a)); [q.text(x,y,c,'j',30,WT,rot=r) for c,x,y,r in(('이',188,167,4),('걸',212,166,-3),('로',237,168,3),('끝',273,165,-4))]; m=q.a[...,0]/255; p.stamp(cv2.GaussianBlur(m,(0,0),2)*.5,(220,220,214)); p.stamp(cv2.GaussianBlur(m,(0,0),.6),(250,250,246))
def shamu(p,b):
    """팻말의 砂夢猫(노랑+남색 테두리) → 샤무네코. 팻말 바탕은 민무늬"""
    o=p.o; X=o[b[1]:b[3],b[0]:b[2]]; bg=np.median(X[X.min(1 if 0 else 2)>200],0); p.a[b[1]:b[3],b[0]:b[2]]=bg; x0,y0,x1,y1=b; w=(x1-x0-8)/4
    m=cells(p,[(c,x0+4+i*w,y0+5,w-3,y1-y0-10) for i,c in enumerate('샤무네코')],'G',9); hard(p,dl(m,2),(56,24,240)); hard(p,m,(255,255,0))
@t('0017.2')
def _(p): shamu(p,(88,54,216,100))
@t('0018.4')
def _(p): shamu(p,(88,54,216,100))
@t('0018.3')
def _(p):      # ㊙ → 비밀(12-27 하스피)
    o=p.o; rd=(o[...,0]>190)&(o[...,1]<120)&(o[...,2]<120); yy,xx=np.mgrid[:o.shape[0],:o.shape[1]]; Y,X=np.nonzero(rd); cx,cy=(X.min()+X.max())/2,(Y.min()+Y.max())/2; R=(X.max()-X.min())/2; q=np.hypot(xx-cx,yy-cy)<R-4.6; p.a[q]=np.median(o[q&(o.min(2)>200)],0); m=cells(p,[('비',cx-17.5,cy-12.5,16,25),('밀',cx+1.5,cy-12.5,16.5,25)],'G',8); p.stamp(m*q,np.median(o[rd],0))
def mosaic(k,B_):
    """0019: 0018 화면이 흐려지는 모자이크. 바뀐 글자만큼의 차이를 같은 칸 크기로 평균 내어 더함"""
    def g(p):
        import abskr as A; D=np.zeros_like(p.a)
        for q,(ox,oy) in MO.items():
            a=A.rgb(q).astype('f4'); d=A.make(q).astype('f4')-a; h,w=d.shape[:2]; h=min(h,224-oy); w=min(w,320-ox); D[oy:oy+h,ox:ox+w]+=d[:h,:w]
        H,W=D.shape[:2]; M=D.reshape(H//B_,B_,W//B_,B_,3).mean((1,3)); p.a[:]=np.clip(p.o+np.repeat(np.repeat(M,B_,0),B_,1),0,255)
    T[k]=g
MO={'0018.4':(9,99),'0018.3':(29,15)}
for k,b in(('0019.3',4),('0019.2',8),('0019.1',16),('0019.0',32)): mosaic(k,b)
# ── 간판(12-27 하스피 «나머지는 ㄱ») ──
def show(p,b,u,m,z1,z2,k):
    o=p.o; X=o[b[1]:b[3],b[0]:b[2]]; bg=np.median(X[X.min(2)>190],0); er=dil(np.abs(o-bg).max(2)>16,1)&bx(p,b); p.a[er]=bg+p.r.normal(0,1.5,(int(er.sum()),1))
    p.text(*u,'무적 미소녀','G',z1,(74,66,200),'lm',sp=k*.3); q=type(p)(np.zeros_like(p.a)); q.text(*m,'세일러 돌즈 쇼','G',z2,WT,sp=k); v=q.a[...,0]/255
    if k: v=shear(v,.18,m[1])
    yy,xx=np.mgrid[:o.shape[0],:o.shape[1]]; t_=np.clip((yy-m[1])/z2*1.3+.35+.2*np.sin((xx-b[0])/9.),0,1)[...,None]; p.a[:]=p.a*(1-v[...,None])+(np.array((36,112,190))*(1-t_)+np.array((92,190,64))*t_)*v[...,None]
@t('0411.0')
def _(p): show(p,(99,26,238,53),(107,32.4),(168,44.6),9.6,17.5,1.6)
@t('0399.0')
def _(p): show(p,(122,151,193,166),(125.5,154.4),(158,161.4),5.6,9.4,0)
@t('0160.1')
def _(p):      # マンガ専門店 渋谷店 まんたらげ / まんがの林
    o=p.o; g=o.mean(2); W=np.median(o[(o.min(2)>225)],0); o4=lambda q:[(x/4,(y-330)/4) for x,y in q]
    rd=(o[...,0]>190)&(o[...,1]<125)&(o[...,2]<125); n_,L_,S_,_=cv2.connectedComponentsWithStats(rd.astype('u1')); far=cv2.distanceTransform((L_!=1+S_[1:,2].argmax()).astype('u1'),cv2.DIST_L2,5)>2.6      # 빨간 테두리와 그 안쪽 어두운 선은 그대로
    P=np.zeros(o.shape[:2],bool)
    for q in([(356,858),(425,770),(415,722),(950,340),(1015,400),(925,500),(965,618),(456,990),(410,972),(370,912)],[(912,500),(1080,398),(1152,490),(988,594)]):
        m=np.zeros(o.shape[:2],'u1'); cv2.fillPoly(m,[np.int32(np.float32(o4(q))*16)],1,cv2.LINE_8,4); P|=m>0
    yy,xx=np.mgrid[:480,:304]; P&=far&((np.hypot(xx-74,yy-117)>31)|((xx>91)&(yy>130)&(o[...,0]>o[...,1]+18)&(np.hypot(xx-74,yy-117)>25))); er=dil((o.min(2)<226)&P,2)&P; smooth(p,er,(o.min(2)>232)&~er,2,(3,7,18))
    R=(255,44,50); K=(20,30,36); A=33.8
    def tilt(items,f,w,h,x,y,rot,bold,col):      # 반듯하게 그린 한 줄을 통째로 기울여 얹음: 글자마다 높낮이가 어긋나지 않게
        q=type(p)(np.zeros((h+20,w+20,3),'f4')); m=cells(q,items,f,bold); a_=np.radians(rot); c_,q_=np.cos(a_),np.sin(a_); H=np.float32([[c_,q_,x-c_*(w/2+10)-q_*(h/2+10)],[-q_,c_,y+q_*(w/2+10)-c_*(h/2+10)]]); p.stamp(np.clip(cv2.warpAffine(m,H,(304,480),flags=cv2.INTER_CUBIC),0,1),col)
    tilt([(c,10+x,10,33,30.5) for c,x in zip('만타라게',(0,37,73.5,107.5))],'j',141,31,165.5,101.5,35,3,R)
    p.text(179,58.5,'만화 전문점  시부야점','G',15.4,K,rot=A,sp=1.1)
    q=np.float32(o4([(921,506),(1078,405),(1143,487),(990,586)])); C_=(150,152,154); m=np.zeros((480*4,304*4),'u1'); L=lambda a,b:cv2.line(m,tuple(int(v*4) for v in a),tuple(int(v*4) for v in b),255,2,cv2.LINE_AA); M=lambda a,b,t_:a+(b-a)*t_
    for i in range(4): L(q[i],q[(i+1)%4])
    L(M(q[0],q[3],.5),M(q[1],q[2],.5)); L(M(q[0],q[1],.33),M(q[3],q[2],.33)); p.stamp(cv2.resize(m,(304,480),interpolation=cv2.INTER_AREA).astype('f4')/255,C_)
    at=lambda u,v:M(M(q[0],q[1],u),M(q[3],q[2],u),v)
    for u,v,s_,z in((.165,.25,'3F',6),(.165,.75,'2F',6),(.665,.25,'동인지 CD',6),(.665,.75,'소년 소녀',6)): p.text(*at(u,v),s_,'G',z,(96,98,102),rot=33)
    gr=(o[...,1]>o[...,0]+30)&(o[...,2]<150)&(o[...,1]>85)&(o[...,1]>o[...,2]+22); n_,L_,S_,_=cv2.connectedComponentsWithStats(gr.astype('u1')); gr=np.isin(L_,[i for i in range(1,n_) if S_[i][4]>25]); er=dil(gr,2)&~((o[...,0]>200)&(o[...,1]<110)); y=(o[...,0]>230)&(o[...,1]>180)&(o[...,2]<90); er&=np.mgrid[:480,:304][0]>225; smooth(p,er,y&~er,2,(2,5,12)); G_=(0,124,58)
    for c,x,yy,z in(('만',63,280,30),('화',93,310,30),('의',131,350,27),('숲',160,385,32)): p.text(x,yy,c,'j',z,G_)
