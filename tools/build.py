# 장 하나(글꼴 하나를 같이 쓰는 대본들) → 한글 SNB·GSF.  python tools/build.py 1 U U1 U2 U3  → {OUT}/
import sys,os,glob,json,collections; sys.path.insert(0,'tools')
import pagefix,units as U,asm,check,put,kfont,gsf,labels,pe16
from fontTools.ttLib import TTFont
CM=TTFont('C:/claude/utils/font/nanum-gothic/NanumGothicBold.ttf').getBestCmap()
check.R=302                                  # 게임은 x+폭+2>303 이면 접음
CH=check.CH; FIX=222; OUT=os.environ.get('MACHI_OUT','work/out')
def starts(t,F):
    """원본 {1E} 토큰 번호 → (시작x, 끝x, 앞뒤 줄과 시작이 같은 묶음인가)"""
    r=[]; cur=None
    for i,k in enumerate(t):
        if isinstance(k[0],tuple):
            m=k[0][1]
            if m==0x1E: v=int.from_bytes(k[1],'big'); cur=[i,v,v]; r.append(cur)
            elif m in(0x14,0x20): cur=None
        elif k[0]=='t' and cur: cur[2]+=F[k[1]][0]+1+(5 if k[1]==1 else 0)
    r=[x for x in r if x[2]>x[1]]
    out={}; q=0
    while q<len(r):
        e=q+1
        while e<len(r) and r[e][1]==r[q][1] and r[e][0]-r[e-1][0]<60: e+=1
        c=[(x[1]+x[2])/2 for x in r[q:e]]
        for x in r[q:e]: out[x[0]]=(x[1],x[2],max(c)-min(c)>6)     # 시작은 같고 가운데가 다르면 들여쓰기 묶음
        q=e
    return out
def place(S,i,w):
    """한글 줄 폭 w 의 시작 자리: 같은 자리에서 시작하는 묶음은 그대로(들여쓰기), 외줄은 원본 가운데에 맞춤"""
    x0,x1,blk=S[i]
    if blk or 16+w>302: return x0
    return max(16,min(302-w,round((x0+x1)/2-w/2)))
def trans():
    tr={}
    for p in glob.glob(os.environ.get('MACHI_KO','data/ko')+'/*.tsv'):
        f=os.path.basename(p); J=put.rd('data/jp/'+f)
        for i,k in put.rd(p).items(): tr[J[i]]=(k,f[:-4]+'.'+i)
    return tr
CUTS=json.load(open('data/cuts.json',encoding='utf-8'))      # 앞 토막(이동 08·0A)과 한 화면으로 이어져 10줄이 되는 쪽: 이 글 앞에서 쪽을 나눔(work/flow.py 로 찾음)
def forced(k,key):
    if key not in CUTS: return None
    q=k.index('/'+CUTS[key]); return [k[:q],k[q+1:]]
def cutof(k,key):
    c=CH.get(key)
    if c is None: return 0
    seen=0
    for q,ch in enumerate(k):
        if ch in '@/|_[]':
            seen+=1
            if seen>c[0]: return q
    return len(k)
def lay(k,hs,cut,x0=None,S={},mv=None,cv=()):
    """→ [기호] : ('t',글자,높이) | 표시글자 | 'W'(접은 자리 줄바꿈). 접힌 자리의 빈칸은 버림
    x0·lf = {1E} 토큰 번호, cv = '@'·'[' 차례의 명령. {1E:x} 로 시작한 줄이 접히면 새 줄도 x 에서('X',x)"""
    hs=list(hs); h=19; segs=[]; cur=[]; brk=None; at=0; ci=iter(cv); lf=x0
    for q,c in enumerate(k+'\0'):
        if c in '/_\0': segs.append((brk,cur,at,lf)); brk=c; cur=[]; at=q+1; lf=None; continue
        if c in '@[':
            m=next(ci,None)
            if m and m[0]==0x1E and m[2] in S:
                if any(isinstance(x,tuple) and x[1]!='　' for x in cur): segs.append((brk,cur,at,lf)); brk=''; cur=[]; at=q
                lf=m[2]
        if c=='<': h=hs.pop(0) if hs else 23
        elif c=='>': h=19
        elif c in '@[]|': cur.append(c)
        else: cur.append(('t',c,h if c!='　' else 19))
    L=[]                                       # 줄: [앞 줄바꿈, 기호들]
    for b,s,at,lf in segs:
        ch=[(x[1],x[2]) for x in s if isinstance(x,tuple)]
        if lf is not None:
            i_=lf; e_=len(ch)
            while e_ and ch[e_-1][0] in ' 　': e_-=1          # 줄 끝 빈칸은 폭에서 뺌
            lf=place(S,i_,sum(check.adv(*g) for g in ch[:e_])); mv[i_]=lf
        w=check.wrap(ch,lf if lf is not None else check.CL if cut and at<cut else check.L)
        it=iter(s); buf=[]; first=True
        def take(n_c):
            out=[]
            for x in it:
                if isinstance(x,tuple):
                    if (x[1],x[2])!=n_c:
                        assert x[1]==' ',(x,n_c); continue
                    out.append(x); return out
                out.append(x)
            raise AssertionError('글자 어긋남')
        for l in w:
            r=[]
            for g in l: r+=take(g)
            L.append([b if first else ('W' if lf is None else ('X',lf)),r,[(c,h) for c,h in l]]); first=False
        L[-1][1]+=[x for x in it if not isinstance(x,tuple)]
    r=[x[2] for x in L]
    while len(r)>1 and not r[-1]: r.pop()
    for q in range(len(r)-1,0,-1):
        if check.over(r) and not r[q] and not r[q-1]:
            b,m,_=L.pop(q); del r[q]; L[q-1][1]+=(['|'] if b=='/' else [])+m
    out=[]
    for b,m,_ in L: out+=([b] if b else [])+m
    return out
def merge(seq,h0=None):
    """글자 바로 뒤 빈칸을 한 칸 그림으로 묶음(폭·모양 같음, 대본 바이트만 줄어듦)"""
    out=[]
    for x in seq:
        if isinstance(x,tuple) and x[0]=='t' and x[1]==' ' and out and isinstance(out[-1],tuple) and out[-1][0]=='t' and len(out[-1][1])==1 and out[-1][2]==x[2]==19 and ord(out[-1][1]) in CM and out[-1][1] not in ' 　': out[-1]=('t',out[-1][1]+' ',19)
        elif x==('t','…',19) and out and out[-1]==x: out[-1]=('t','……',19)
        else: out.append(x)
    return out
def screens(t,tg,skip=lambda i:False,pick=None):
    """실제 줄 간격(04 값+5, 다음 쪽까지 이어짐)으로 흘려 봄: 198 을 넘으면 게임이 기다리지 않고 화면을 지움(0x06015EEC)
    → (쪽으로 바꿀 대기 자리, 대기를 끼울 줄바꿈 자리, 선택지라 못 고친 자리)"""
    y=20; LH=16; w=None; ch=False; A=set(); B=set(); C=[]; cand=[]      # cand = 이 화면의 줄바꿈 자리(pick 이 끊기 좋은 곳을 고름)
    for i,k in enumerate(t):
        if i in tg: y=20; w=None; ch=False; cand=[]
        if not isinstance(k[0],tuple): continue
        m=k[0][1]
        if m==4: LH=k[1][0]
        elif m==0x20: y=20; w=None; ch=False; cand=[]
        elif m==0x1F: y=int.from_bytes(k[1],'big'); w=None; cand=[]
        elif m==0x11: ch=True; w=None; cand=[]
        elif m==0x12: ch=False
        elif m==0x14:
            wait=isinstance(t[i-1][0],tuple) and t[i-1][0][1]==0x1B; y+=LH+5
            if y>198:
                if not wait and not skip(i):
                    if ch: C.append(i); y=20
                    elif w is not None: A.add(w[0]); y=20+y-w[1]
                    else:
                        c,cy=pick(cand,i,y) if pick else (i,y); B.add(c); y=20+y-cy
                else: y=20
                w=None; cand=[]
            elif not wait and not ch: cand.append((i,y))
            if wait and not ch: w=(i-1,y)
    return A,B,C
def hidden(nm,t,new,nv,tg):
    """{41}(글자 층 숨김)~{42}(서서히 나타냄) 사이에 우리가 끼운 {20} 은 «안 보이는 쪽»에서 단추를 기다리게 함(배드 엔딩 힌트 앞 쪽이 안 보임, 12-27 제보)
    → 원본 «끝» 화면과 같은 차례 {42}{44}{20}{41} 로 바꾸고, 뒤쪽 빈 줄(되돌아가기 앞은 늘 아홉 줄이라 줄 수는 유지)의 전각 빈칸을 빼 바이트 수를 그대로 둠(책갈피 위치 보존)"""
    M=lambda x: x[0][1] if isinstance(x[0],tuple) else None; T=lambda m,a=b'':((0,m),a,[],None); NOP=('nop',b'',[],None)
    def reg(t):
        r=[]; s=None
        for i,x in enumerate(t):
            m=M(x)
            if m==0x41: s=i
            elif m==0x13: s=None
            elif m==0x42 and s is not None: r.append((s,i)); s=None
        return r
    size=lambda q: sum(1 if x[0]=='nop' else len(asm.enc(x[1])) if x[0]=='t' else 2+len(x[1]) for x in q)
    A,B=reg(t),reg(new); assert len(A)==len(B),(nm,len(A),len(B)); ed={}; grid=0; done=0
    for (s,e),(u,v) in zip(A,B):
        o=sum(M(x)==0x20 for x in t[s:e]); P=[i for i in range(u,v) if M(new[i])==0x20]
        if len(P)<=o: continue
        assert o==0 and len(P)==1,(nm,u,P); i=P[0]; done+=1
        if sum(M(x)==0x1E for x in new[u:v])>20:      # 글자마다 자리를 정한 표(폭파 예고문): 원본과 줄 수가 같아 나눌 필요 없음
            ed[i]=[NOP,NOP]; L=lambda t,a,b: [q for q in range(max(q for q in range(a,b) if M(t[q])==0x14),b) if M(t[q])==0x1E]
            for q,w in zip(L(t,s,e),L(new,u,v),strict=True): ed[w]=[T(0x1E,t[q][1])]      # 마지막 줄(영문) 자리는 원본대로
            continue
        sp=new[v][1]; pg=[T(0x42,sp),T(0x44,sp),T(0x20),T(0x41,b'\x01')]; j=i-1; add=size(pg)
        while M(new[j]) is None and nv.get(new[j][1],'?') not in '.!?': j-=1
        if j<i-1 and M(new[j]) is None:      # 줄 가운데 문장 끝에서 나누고 뒤 문장은 다시 접음
            sq=new[j+1]; assert nv[sq[1]]==' '; q=[sq if M(x) in(0x14,0x20) else x for x in new[j+2:v]]; assert all(x[0]=='t' for x in q)
            tx=[(nv[x[1]],19) for x in q]; w=check.wrap(tx); o2=[]; z=0
            for n_,l in enumerate(w):
                if n_: o2.append(T(0x14)); z+=nv[q[z][1]]==' '
                o2+=q[z:z+len(l)]; z+=len(l)
                while o2[-1][0]=='t' and nv[o2[-1][1]]==' ': o2.pop()
            for z in range(j+1,v): ed[z]=[]
            ed[j+1]=pg+o2; add=size(ed[j+1])-size(new[j+1:v])
        else:
            ed[i]=pg; add-=2
            if M(new[i+1])==0x14: ed[i+1]=[]; add-=2
        k=v
        while M(new[k])!=0x13: k+=1; assert k<v+60 and k not in tg
        while add>0:
            k-=1
            assert k>v
            if M(new[k])==0x14 and new[k-1][0]=='t' and nv[new[k-1][1]]=='　': ed[k-1]=[]; add-=1
        ed[v+1]=[new[v+1]]+[NOP]*-add; assert M(new[v+1])==0x44
    out=[]; rm=[]
    for i,x in enumerate(new): rm.append(len(out)); out+=ed.get(i,[x])
    rm.append(len(out)); assert size(out)==size(new),(nm,size(out),size(new))
    if done: print('숨은 쪽 고침',nm,done)
    return out,rm
def chapter(d,g,names):
    r=_chapter(d,g,names)
    if max(r.values())>102944: print('→ 글자+빈칸 묶어 다시'); r=_chapter(d,g,names,True); assert max(r.values())<=102944,('대본 한도 넘음',r)
    return r
def _chapter(d,g,names,lig=False):
    tr=trans(); src=[]; cnt=collections.Counter(); st=collections.Counter()
    for nm in names:
        h,t,bad=asm.load(open(f'work/orig{d}/{nm}.SNB','rb').read()); assert not bad
        t0,f,cm,pg=U.pages(d,nm); assert [x[:2] for x in t0]==[x[:2] for x in t]
        P=[]; S=starts(t,f); mv={}
        for a,b in pg:
            s,cmds,hs=U.show(t,f,cm,a,b); k,key=tr[s]; cut=cutof(k,key); sp=forced(k,key) or check.split(k,cut,hs) or [k]      # 나눌 자리 없음 = 원문부터 화면보다 긴 연출 쪽(recheck 가 걸러 둠)
            seq=[]; n=0; m0=0; x0=None; i=a-1
            cv=[(t[i_][0][1],t[i_][1],i_) if isinstance(t[i_][0],tuple) else (0,b'',i_) for i_ in cmds]
            while i>=0 and t[i][0]!='t' and not(isinstance(t[i][0],tuple) and t[i][0][1] in(0x14,0x20)):
                if isinstance(t[i][0],tuple):
                    if t[i][0][1]==0x1E and x0 is None and i in S: x0=i
                i-=1
            for q,x in enumerate(sp):
                seq+=(['Q' if key in CUTS else 'P'] if q else [])+lay(x,hs[n:],cut if q==0 else 0,x0 if q==0 else None,S,mv,cv[m0:]); n+=x.count('<'); m0+=x.count('@')+x.count('['); st['이어받음']+=sum(isinstance(z,tuple) and z[0]=='X' for z in seq[-len(seq):]) if q==len(sp)-1 else 0; st['나눔']+=q>0
            if lig: seq=merge(seq)
            cnt.update((x[1],x[2]) for x in seq if isinstance(x,tuple) and x[0]=='t'); P.append((a,b,seq,cmds))
        for i,v in mv.items(): t[i]=(t[i][0],v.to_bytes(2,'big'),t[i][2],t[i][3])
        src.append((nm,h,t,P))
    # 번호: 고정 문구 글자(모든 장 같은 칸) → 자주 쓰는 순으로 빈 한 바이트 칸 → 240번부터 두 바이트
    ID={(c,19):i for c,i in labels.FIXED.items()}; one=iter(labels.REST); nx=0xF0
    if g=='K5':
        for c in pe16.CHARS:
            if (c,19) not in ID: ID[(c,19)]=next(one)      # 범인 이름 글자판
    fz=f'data/idmap/{d}{g}.json'      # 배포한 뒤로는 글자 번호를 얼림(바뀌면 대본 전체가 밀려 책갈피가 어긋남). 새 글자만 맨 뒤에
    if os.path.exists(fz): ID={(c,h):i for c,h,i in json.load(open(fz,encoding='utf-8'))}; one=iter(()); nx=max([0xEF]+list(ID.values()))+1
    for x,_ in cnt.most_common():
        if x in ID: continue
        i=next(one,None)
        if i is None: i=nx; nx+=1
        ID[x]=i
    json.dump({i:x[0] for x,i in ID.items()},open(f'{OUT}/{g}.ids.json','w',encoding='utf-8'),ensure_ascii=False)
    json.dump([[c,h,i] for (c,h),i in ID.items()],open(f'{OUT}/{g}.map.json','w',encoding='utf-8'),ensure_ascii=False)
    np=__import__('numpy'); F=gsf.load(f'work/orig{d}/{g}.GSF'); cm=U.C[f'{d}{g}']; O=lambda i: np.frombuffer(F[i][2],'u1').reshape(F[i][1],F[i][0]); alt=[]
    gl=[O(i) for i in range(0xF0)]+[None]*(nx-0xF0); blank=np.zeros((1,1),'u1')
    for i in labels.FREE: gl[i]=blank
    for (c,h),n in ID.items():
        if len(c)==2: a,b=(kfont.glyph(z,h)[0] for z in c); gl[n]=np.hstack([a,np.zeros((a.shape[0],1),'u1'),b])      # 폭 = 두 칸 나아감 합과 같음
        elif ord(c) in CM or c in ' 　' or c in kfont.ROT: gl[n]=kfont.glyph(c,h)[0]
        else:
            i=next((i for i,x in enumerate(cm) if x==c and F[i][1]==h),None)
            if i is None: i=next((i for i,x in enumerate(cm) if x==c),None)
            alt.append((c,h,i)); assert i is not None,('글꼴에 없음',c,h); gl[n]=O(i)
    gb=kfont.gsf_bytes(gl); open(f'{OUT}/{g}.GSF','wb').write(gb); D=gsf.load(f'{OUT}/{g}.GSF')
    assert all((x[0],x[1],x[2])==(y.shape[1],y.shape[0],y.tobytes()) for x,y in zip(D,gl)); assert len(gb)<=245760
    print(g,'글꼴',len(gl),'자',len(gb),'원본',os.path.getsize(f'work/orig{d}/{g}.GSF'),'원본 그림 빌림',alt)
    T=lambda m,a=b'':((0,m),a,[],None); res={}
    for nm,h,t,P in src:
        new=[]; mp={}; pos=0
        for a,b,seq,cmds in P:
            for i in range(pos,a): mp[i]=len(new); new.append(t[i])
            mp[a]=len(new); ci=iter(cmds)
            for x in seq:
                if isinstance(x,tuple) and x[0]=='X': new+=[T(0x14),T(0x1E,x[1].to_bytes(2,'big'))]
                elif isinstance(x,tuple): new.append(('t',ID[(x[1],x[2])],[],None))
                elif x=='/': new+=[T(0x1B),T(0x14)]
                elif x=='|': new.append(T(0x1B))
                elif x in '_W': new.append(T(0x14))
                elif x=='P': new.append(T(0x20))
                elif x=='Q': new+=[T(0x20)]+[('nop',b'',[],None)]*2      # 뒤 글 자리가 밀리지 않게(책갈피) 채움
                elif x==']': new.append(T(6))
                else: new.append(t[next(ci)])
            assert next(ci,None) is None,(nm,a); pos=b
        for i in range(pos,len(t)+1):
            mp[i]=len(new)
            if i<len(t): new.append(t[i])
        # 줄 간격이 큰 구간의 넘침: 앞선 대기를 쪽 넘김으로(원본도 넘치는 연출 쪽은 그대로)
        T0={l for _,l in h if l is not None}|{l for x in t for _,l in x[2] if l is not None}; X=screens(t,T0); X=X[0]|X[1]|set(X[2])
        un=sorted((mp[a],any(a<=i<=b for i in X)) for a,b,_,_ in P); ks=[u for u,_ in un]; bi=__import__('bisect').bisect_right
        nv={v:k[0] for k,v in ID.items()}
        def blank(i,st):      # i 줄바꿈의 앞/뒤 줄에 보이는 글자가 없음(«끝» 화면을 밀어 올리는 빈 줄)
            i+=st
            while 0<=i<len(new) and new[i][0] not in((0,0x14),(0,0x20)):
                if new[i][0]=='t' and nv.get(new[i][1],'?') not in ' 　': return False
                i+=st
            return True
        def prv(i):           # 앞 줄바꿈 자리(없으면 None)
            i-=1
            while i>=0 and new[i][0]!=(0,0x14):
                if new[i][0]==(0,0x20): return None
                i-=1
            return i if i>=0 else None
        def last(i):
            i-=1
            while i>=0 and (new[i][0]!='t' or nv.get(new[i][1],'?') in ' 　'): i-=1
            return nv.get(new[i][1],'?')[-1] if i>=0 else ''
        def pick(cand,i,y):   # 문장 끝 > 쉼표 > 두 줄 앞. 새 쪽에 두 줄 이상 남게
            if blank(i,-1) or blank(i,1): return i,y
            c=[x for x in cand[-4:] if not blank(x[0],-1) and not blank(x[0],1)]
            for cs in ('.!?」』…',','):
                g=[x for x in c+[(i,y)] if last(x[0])[-1:] in tuple(cs)]
                if g: return g[-1]
            return c[-1] if c else (i,y)
        A,B,C=screens(new,{mp[l] for l in T0},lambda i:bool(un) and un[max(0,bi(ks,i)-1)][1],pick)
        B={i for i in B if not blank(i,1) and not(blank(i,-1) and (prv(i) is None or blank(prv(i),-1)))}
        out=[]; rm=[]
        if os.environ.get('MACHI_DBG'):
            for i in sorted(B): print('대기@',nm,''.join(nv.get(x[1],'?') if x[0]=='t' else '/' if x[0]==(0,0x14) else '#' if x[0]==(0,0x20) else '|' if x[0]==(0,0x1B) else '' for x in new[max(0,i-150):i])[-75:],'▲',''.join(nv.get(x[1],'?') if x[0]=='t' else '/' if x[0]==(0,0x14) else '' for x in new[i:i+30]))
        for i,x in enumerate(new):
            rm.append(len(out))
            if i in A: out.append(T(0x20)); continue
            if i-1 in A: assert x[0]==(0,0x14); continue
            if i in B: assert x[0]==(0,0x14); out.append(T(0x20)); continue      # 기다렸다 지우고 새 쪽
            out.append(x)
        rm.append(len(out)); mp={k:rm[v] for k,v in mp.items()}; new=out; new,rm=hidden(nm,asm.load(open(f'work/orig{d}/{nm}.SNB','rb').read())[1],new,nv,{mp[l] for l in T0}); mp={k:rm[v] for k,v in mp.items()}; st['줄 간격 쪽']+=len(A); st['대기 끼움']+=len(B); st['선택지 넘침']+=len(C)
        LB={mp[l] for l in T0}
        for i in range(1,len(new)):      # 팁 낱말 바로 뒤 줄바꿈은 낱말 밖으로(밑줄 끝 자리)
            if new[i][0] in((0,6),(0,0xD)) and new[i-1][0]==(0,0x14) and i not in LB: new[i-1],new[i]=new[i],new[i-1]; st['낱말 뒤 줄바꿈']+=1
        new=[(k,a,[(s,None if l is None else mp[l]) for s,l in q],o) for k,a,q,o in new]
        b=asm.save([(v,None if l is None else mp[l]) for v,l in h],new); open(f'{OUT}/{nm}.SNB','wb').write(b)
        # 되읽기: 명령 차례·글자·위치값
        h2,t2,bad=asm.load(b); assert not bad,bad[:3]
        z=lambda t:[(k,a if not q else None) for k,a,q,o in t if k!='nop']; assert z(new)==z(t2)
        c=lambda t,no=(): [x[0][1] for x in t if isinstance(x[0],tuple) and x[0][1] not in(0x14,0x1B,0x20,0x1E,*no)]
        if nm in('Y1','B1','I1'): H=(0x41,0x42,0x44); assert c(t,H)==c(t2,H) and len(c(t2))==len(c(t))+3      # hidden() 이 넣은 세 명령
        else: assert c(t)==c(t2)
        if len(b)>102944: print('★대본 한도 넘음',nm,len(b),len(b)-102944)
        res[nm]=len(b); print(nm,len(b),'원본',os.path.getsize(f'work/orig{d}/{nm}.SNB'))
    nv={i:k for k,i in ID.items()}; pair,mk=pagefix.pairer(nv,lambda c: c==' ' or ord(c) in CM and c!='　'); tot=collections.Counter()
    for nm in res:      # 팁에서 돌아갈 쪽·쪽 시작 짝수 자리(12-27 제보 7)
        p=f'{OUT}/{nm}.SNB'; b=open(p,'rb').read(); y=f'data/layout/{d}{nm}.SNB'      # data/layout = 배포한 판의 쪽 맞춤 전 대본(자리 기준)
        if os.environ.get('MACHI_RAW'): open(y,'wb').write(b)
        elif os.path.exists(y) and (lig or len(b)<=102944):      # 큰 편은 묶어 다시 만들 때만
            b,pn=pagefix.pin(open(y,'rb').read(),b,pair)
            if pn[0]: print('글 바뀐 쪽 크기 맞춤',nm,'쪽',pn[0],'채움',pn[1],'묶음',pn[2])
        b,q=pagefix.fix(open(f'work/orig{d}/{nm}.SNB','rb').read(),b,pair); open(p,'wb').write(b); res[nm]=len(b); tot.update(q)
    assert max(res.values())<=102944 or not lig,res
    for k in mk:
        n=max(ID.values())+1 if max(ID.values())>=0xF0 else 0xF0; assert n==len(gl) and nv[n]==k; ID[k]=n
        z=[kfont.glyph(c,19)[0] for c in k[0]]; gl.append(np.hstack([x for a in z for x in(a,np.zeros((a.shape[0],1),'u1'))][:-1]))
    gb=kfont.gsf_bytes(gl); assert len(gb)<=245760; open(f'{OUT}/{g}.GSF','wb').write(gb); D=gsf.load(f"{OUT}/{g}.GSF"); assert len(D)-len(gl) in(0,1) and all((x[0],x[1],x[2])==(y.shape[1],y.shape[0],y.tobytes()) for x,y in zip(D,gl))
    json.dump({i:x[0] for x,i in ID.items()},open(f'{OUT}/{g}.ids.json','w',encoding='utf-8'),ensure_ascii=False); json.dump([[c,h,i] for (c,h),i in ID.items()],open(f'{OUT}/{g}.map.json','w',encoding='utf-8'),ensure_ascii=False)
    print('쪽 시작 맞춤',dict(tot),'묶은 글자',len(mk),'글꼴',len(gl),'자',len(gb))
    print('나눈 쪽',st['나눔'],'줄 간격 때문에 더 나눔',st['줄 간격 쪽'],'대기 끼움',st['대기 끼움'],'선택지 넘침',st['선택지 넘침'],'시작 자리 이어받은 줄',st['이어받음']); return res
if __name__=='__main__':
    os.makedirs(OUT,exist_ok=True); chapter(int(sys.argv[1]),sys.argv[2],sys.argv[3:])
