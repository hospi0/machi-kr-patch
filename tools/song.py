r"""노래 가사 자막 굽기: data/song.tsv → work/mv/<이름>.AVI   (python tools/song.py [이름…])
 카오스 시드·VIRUS 의 TrueMotion 1 도구(tm1*.py) 사용. 화면 아래 띠만 다시 부호화하고 위쪽·소리는 원본 그대로.
 키 프레임에서 앞 화면을 안 쓰므로 그 자리에서 잘라 동시에 돌림. 파일은 자막만큼 커짐(디스크 빈 섹터로 흡수)."""
import sys,os,struct,copy,time,csv,pickle; sys.path.insert(0,'tools'); import tm1,tm1enc,tm1band
from concurrent.futures import ProcessPoolExecutor
from PIL import Image,ImageDraw,ImageFont
FT=ImageFont.truetype(r'C:\claude\utils\font\nanum-gothic\NanumGothicBold.ttf',14)
PLACE={'010':(204,213),'061':(192,204),'088':(192,204)}      # 띠 시작 줄(4의 배수), 글 가운데 줄
def cues(n):
    r=[(float(a),float(b),t) for m,a,b,t in csv.reader(open('data/song.tsv',encoding='utf8'),delimiter='\t',quoting=csv.QUOTE_NONE) if m==n]
    for i,(a,b,t) in enumerate(r): assert a<b and (i==0 or r[i-1][1]<=a+1e-6),(n,a,t); assert FT.getlength(t)<=300,('폭',n,t,FT.getlength(t))
    return r
real=lambda b:len(b)>=2 and tm1.COMP[tm1.header(b)['compression']][0]
def inter(b0):      # 앞 화면 그대로(위쪽) + 띠만 바꾸는 프레임 틀
    h=tm1.header(b0); f=tm1enc.Frame(); f.h=dict(h); f.nop=False; alg,bw,bh,bt=tm1.COMP[h['compression']]; f.b16=True; f.w,f.hgt=h['xsize'],h['ysize']; f.nw=f.w>>1; f.rowsize=((f.w>>2)+7)>>3; f.key=0; f.bw,f.bt=bw,bt
    k=f.nw>>1; full=bytes([255]*(k>>3))+(bytes([(1<<(k&7))-1]) if k&7 else b''); f.cbits=[full+bytes(f.rowsize-len(full))]*(f.hgt>>2); f.rows=[[] for _ in range(f.hgt)]
    hs=h['size']; hb=bytearray(b0[i]^b0[i+1] for i in range(1,hs)); hb[11]=(hb[11]|tm1.FLAG_INTERFRAME)&~tm1.FLAG_KEYFRAME&255
    f.buf=bytes([b0[0]])+bytes(hs); e=tm1enc.enc_header(bytes(hb),hs,0); f.buf=bytes([b0[0]]+e[1:hs])+bytes([0]); return f
def seg(a):      # 조각마다 저장: 가사·도구가 그대로면 다시 안 구움
    import hashlib; n=a[0]; f=f'work/mv/seg/{n}_{a[1]}_'+hashlib.md5(repr((a,cues(n),PLACE[n],open('tools/song.py',encoding='utf8').read())).encode()).hexdigest()[:10]+'.pkl'
    if os.path.exists(f): return pickle.load(open(f,'rb'))
    r=seg2(a); os.makedirs('work/mv/seg',exist_ok=True); pickle.dump(r,open(f,'wb')); return r
def seg2(a):
    n,k0,k1,lim=a; F=tm1.avi_frames(f'work/avi/{n}.AVI'); C=cues(n); y0,yc=PLACE[n]; A,B=tm1.Decoder(),tm1.Decoder(); out=[]; pl=None; t0=None; bad=0; mxerr=0; TG={}      # TG[블록] = 마지막으로 부호화한 목표와 횟수: 목표가 그대로면 앞 화면을 그대로 씀
    for k in range(k0,k1):
        b=F[k][1]; t=k/15; ln=next((c[2] for c in C if c[0]<=t<c[1]),None)
        if real(b):
            t0=b
            if ln is None and (A.frame is None or B.frame==A.frame or tm1.header(b)['kflags']&tm1.FLAG_KEYFRAME): A.decode(b); B.decode(b); out.append(b); pl=None; continue
            P=copy.deepcopy(B.frame); fr=tm1enc.trace(A,b)
        else:
            if ln==pl or A.frame is None: out.append(b); continue
            P=copy.deepcopy(B.frame); fr=inter(t0)
        nw=len(A.frame[0]); H=len(A.frame); P=P or [[0]*nw for _ in range(H)]
        im=Image.frombytes('RGB',(nw*2,H),tm1.to_rgb(A.frame,True))
        if ln: ImageDraw.Draw(im).text((nw,yc),ln,font=FT,anchor='mm',fill=(255,255,255),stroke_width=1,stroke_fill=(0,0,0))
        px=im.load(); tg=[[tuple([px[2*x,y][c]>>3,px[2*x+1,y][c]>>3] for c in range(3)) for x in range(nw)] if y>=y0 else None for y in range(H)]
        full=[r and list(r) for r in tg]; new={}
        if not fr.key and ln:      # 지울 때(가사 없음)는 자국이 안 남게 끝까지 고쳐 씀
            for by in range(y0>>2,H>>2):
                for q in range(nw>>1):
                    v=[c for y in range(by*4,by*4+4) for x in(q*2,q*2+1) for c3 in full[y][x] for c in c3]; o=TG.get((by,q))
                    if o and o[1]>=2 and max(abs(i-j) for i,j in zip(v,o[0]))<=1:
                        for y in range(by*4,by*4+4):
                            for x in(q*2,q*2+1): tg[y][x]=tuple(list(c) for c in tm1band.unpack(P[y][x],True))
                    else: new[(by,q)]=(v,(o[1] if o and max(abs(i-j) for i,j in zip(v,o[0]))<=1 else 0)+1)
        else:
            for by in range(y0>>2,H>>2):
                for q in range(nw>>1): new[(by,q)]=([c for y in range(by*4,by*4+4) for x in(q*2,q*2+1) for c3 in full[y][x] for c in c3],1)
        nb=None
        for tol,co in(((0,0),) if ln is None else ())+((None,0),(2,0),(3,1),(4,2),(6,4)):
            force=set()
            while True:
                E=tm1band.BandEnc(A.tab,A.key[0],True,fr.bw,fr.bt,y0,tol,co)
                try: ops,cb=E.encode([list(r) for r in A.frame],P,tg,fr.key,force); break
                except tm1band.Stuck as s:
                    by=s.y>>2; c=[q for q in range(s.blk,-1,-1) if (by,q) not in force]
                    if not c: ops=None; break
                    force.add((by,c[0]))
            if ops is None: continue
            nb=tm1enc.rebuild(fr,fr.rows[:y0]+ops,[] if fr.key else fr.cbits[:y0>>2]+cb,E.cdict)
            if len(nb)<=lim: break
        assert nb and len(nb)<=lim,(n,k,nb and len(nb),lim)
        B.decode(nb); assert all((B.frame[y][x]^A.frame[y][x])&0x7FFFFFFF==0 for y in range(y0) for x in range(nw)),(n,k,'위쪽')
        for y in range(y0,H):
            for x in range(nw):
                U=tm1band.unpack(B.frame[y][x],True); mxerr+=sum(abs(U[c][l]-full[y][x][c][l]) for c in range(3) for l in(0,1))
        TG.update(new); tg=full; out.append(nb); pl=ln; bad+=1
    return out,bad,mxerr
def write(n,N):
    """rec 묶음·idx1·RIFF 크기를 다시 셈"""
    d=open(f'work/avi/{n}.AVI','rb').read(); u=lambda o:struct.unpack_from('<I',d,o)[0]; e=4084+8+u(4088); i=4096; body=bytearray(); idx=[]; v=0; oi=e+(e&1); assert d[oi:oi+4]==b'idx1'; fl=[(d[oi+8+q:oi+12+q],u(oi+12+q)) for q in range(0,u(oi+4),16)]
    while i<e:
        assert d[i:i+4]==b'LIST' and d[i+8:i+12]==b'rec '; q=i+12; z=i+8+u(i+4); r=bytearray(b'rec '); w=len(idx); idx.append(None); at=len(body)+4
        while q<z:
            t=d[q:q+4]; s=u(q+4); x=d[q+8:q+8+s]
            if t[2:] in(b'dc',b'db'): x=N[v]; v+=1
            idx.append((t,at+8+len(r),len(x))); r+=t+struct.pack('<I',len(x))+x+bytes(len(x)&1); q+=8+s+(s&1)
        idx[w]=(b'rec ',at,len(r)); body+=b'LIST'+struct.pack('<I',len(r))+r; i=z+(z&1)
    if idx[-1][2]==4: idx.pop()      # 맨 끝 빈 묶음은 원본 색인에도 없음
    assert v==len(N) and len(idx)==len(fl) and all(a[0]==b[0] for a,b in zip(idx,fl))
    o=bytearray(d[:4084])+b'LIST'+struct.pack('<I',len(body)+4)+b'movi'+body+b'idx1'+struct.pack('<I',16*len(idx))+b''.join(t+struct.pack('<3I',f[1],a,s) for (t,a,s),f in zip(idx,fl))+d[oi+8+u(oi+4):]
    struct.pack_into('<I',o,4,u(4)+len(o)-len(d)); return d,bytes(o)
if __name__=='__main__':
    t0=time.time(); names=sys.argv[1:] or list(PLACE); J=[]; os.makedirs('work/mv',exist_ok=True)
    for n in names:
        cues(n); F=tm1.avi_frames(f'work/avi/{n}.AVI'); d,o=write(n,[b for _,b in F]); assert d==o,'왕복'; K=[i for i,(_,b) in enumerate(F) if real(b) and tm1.header(b)['kflags']&tm1.FLAG_KEYFRAME]; assert K[0]==0; lim=max(max(len(b) for _,b in F),struct.unpack_from('<I',d,d.find(b'avih')+36)[0]); print(n,'덩어리 한도',lim); c=[0]      # avih 권장 버퍼
        for k in K[1:]:
            if k-c[-1]>=60: c.append(k)
        J+=[(n,a,b,lim) for a,b in zip(c,c[1:]+[len(F)])]
    J.sort(key=lambda j:j[1]-j[2]); R={}
    with ProcessPoolExecutor(14) as ex:
        for j,r in zip(J,ex.map(seg,J)): R[j]=r
    for n in names:
        S=sorted(j for j in R if j[0]==n); N=[x for j in S for x in R[j][0]]
        d,o=write(n,N); open(f'work/mv/{n}.AVI','wb').write(o); print(n,'다시 쓴 프레임',sum(R[j][1] for j in S),'/',len(N),'크기',len(d),'→',len(o),'섹터 +',(len(o)+2047)//2048-(len(d)+2047)//2048,'띠 평균 오차',round(sum(R[j][2] for j in S)/max(1,sum(R[j][1] for j in S))/(320*(224-PLACE[n][0])*3),3))
    print(f'{time.time()-t0:.0f}초, 가장 긴 조각',J[0])
