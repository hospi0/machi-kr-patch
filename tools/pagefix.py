"""다 만든 대본(SNB)의 쪽 시작을 게임 규칙에 맞춤 (12-27 제보 7)
1) 팁 설명글 끝 {08 자리} = 돌아갈 쪽. 우리가 쪽을 나눴으면 «낱말이 있는 쪽»으로 돌림(안 그러면 앞 쪽부터 다시 그리며 {20} 을 건너뛰어 두 쪽이 겹침)
2) 책갈피·되읽기는 쪽 시작을 2바이트 단위로 올림해 적음(0x06009A24) → 원본 17,462쪽은 모두 짝수(홀수면 {0F}). 홀수 쪽에 {0F} 를 넣고,
   밀린 1바이트는 그 쪽 안의 «두 바이트 글자+빈칸»을 한 칸 그림으로 묶어 되돌림 → 짝수였던 쪽·위치표 자리는 그대로(옛 책갈피 보존)"""
import asm,collections
OP=lambda x: x[0][1] if isinstance(x[0],tuple) else None
NOP=('nop',b'',[],None)
def size(x): return 1 if x[0]=='nop' else len(asm.enc(x[1])) if x[0]=='t' else len(x[1]) if x[0]=='end' else 2+len(x[1])
def links(t):
    """팁 낱말 → [(낱말 번호, {08} 번호, 돌아갈 번호, 사이의 {20} 수)]"""
    M=[OP(x) for x in t]; r=[]
    for i,m in enumerate(M):
        if m!=5 or t[i][2][0][1] is None: continue
        j=t[i][2][0][1]
        while M[j] not in(8,0x13): j+=1
        assert M[j]==8; q=t[j][2][0][1]; assert q<=i; r.append((i,j,q,[k for k in range(q,i) if M[k]==0x20]))
    return r
def fix(org,b,pair):
    """org = 원본 바이트, b = 만든 바이트, pair(번호, 번호, 만들기) → 묶은 글자 번호 / 0 아직 없음 / None 묶으면 안 됨"""
    h,t,bad=asm.load(b); assert not bad; T0=links(asm.load(org)[1]); T=links(t); assert len(T0)==len(T); st={'팁':0,'홀수 쪽':0,'묶음':0,'못 되돌림':0}
    for o,(i,j,q,w) in zip(T0,T):
        if len(w)>len(o[3]):
            t[j]=(t[j][0],t[j][1],[(t[j][2][0][0],w[len(w)-1-len(o[3])]+1)],t[j][3]); st['팁']+=1
    P=[x[3] for x in t]+[len(b)]; tg={l for _,l in h if l is not None}|{l for x in t for _,l in x[2] if l is not None}
    B=sorted({0}|{i+1 for i,x in enumerate(t) if OP(x)==0x20 and i+1<len(t)}|{l for l in tg if l<len(t)})+[len(t)]
    F=collections.Counter((x[1],y[1]) for x,y in zip(t,t[1:]) if x[0]==y[0]=='t')
    ed={}; sh=0      # sh = 지금까지 밀린 바이트(0·1·…)
    for a,e in zip(B,B[1:]):
        if (P[a]+sh)&1 and t[a][0]!='nop': ed[a]=[NOP,t[a]]; sh+=1; st['홀수 쪽']+=1
        elif sh and t[a][0]=='nop' and not (P[a]+sh)&1: ed[a]=[]; sh-=1      # 원래 있던 채움이 필요 없어짐
        elif sh and t[a][0]=='nop' and t[a+1][0]=='nop' and a+1<e: ed[a]=[]; sh-=1
        need=P[e]+sh>P[e]+(P[e]&1)      # 다음 쪽이 짝수 자리여야 하는데 밀려 있음
        while sh>(P[e]&1) and need:
            c=[i for i in range(a,e-2) if i not in ed and i+1 not in ed and i+1 not in tg and t[i][0]==t[i+1][0]==t[i+2][0]=='t' and t[i][1]>0xEF>=t[i+1][1]]
            c=[(pair(t[i][1],t[i+1][1],False),F[t[i][1],t[i+1][1]],-i) for i in c]; c=[x for x in c if x[0] is not None]
            if not c: st['못 되돌림']+=1; break
            c=[-max(c,key=lambda x:(x[0]>0,x[1],x[2]))[2]]      # 이미 만든 묶음 > 자주 나오는 짝
            i=c[0]; ed[i]=[('t',pair(t[i][1],t[i+1][1],True),[],None)]; ed[i+1]=[]; sh-=1; st['묶음']+=1
    mp=[]; out=[]
    for i,x in enumerate(t): mp.append(len(out)); out+=ed.get(i,[x])
    mp.append(len(out))
    pos=[0x120]
    for x in out: pos.append(pos[-1]+size(x))
    lab=lambda l: None if l is None else mp[l]+(pos[mp[l]]&1 and mp[l]<len(out) and out[mp[l]][0]=='nop')      # 홀수 자리 채움은 건너뛴 짝수 자리를 가리킴
    n=asm.save([(v,lab(l)) for v,l in h],[(k,a,[(s,lab(l)) for s,l in q],o) for k,a,q,o in out])
    # 되읽어 확인: 쪽 시작 짝수, 옛 짝수 쪽 자리 그대로, 글자·명령 차례 같음
    h2,t2,bad=asm.load(n); assert not bad; M=[OP(x) for x in t2]; S=[t2[i+1] for i,m in enumerate(M) if m==0x20 and i+1<len(t2)]
    assert all(x[3]%2==0 or x[0]=='nop' for x in S); O=[P[i+1] for i,x in enumerate(t) if OP(x)==0x20 and i+1<len(t)]
    st['자리 바뀐 쪽']=sum((p+1)//2!=(x[3]+1)//2 for p,x in zip(O,S,strict=True)); st['크기 차이']=len(n)-len(b)
    assert [len(x[3]) for x in links(t2)]==[min(len(x[3]),len(o[3])) for x,o in zip(T,T0)] and [m for m in M if m]==[OP(x) for x in t if OP(x)]
    return n,st
def pairer(nv,ok):
    """nv = {번호:(글자들,높이)}, ok(글자) = 우리 글꼴로 그리는 글자인가 → (pair, 새 글자 목록)"""
    iv={v:k for k,v in nv.items()}; new=[]
    def pair(a,s,mk):
        A,S=nv.get(a),nv.get(s)
        if not A or not S or A[1]!=19 or S[1]!=19 or len(A[0])>2 or 1 in(a,s) or not all(ok(c) for c in A[0]+S[0]): return None
        k=(A[0]+S[0],19)
        if k not in iv:
            if not mk: return 0
            n=max(max(nv),0xEF)+1 if not new else iv[new[-1]]+1; iv[k]=n; nv[n]=k; new.append(k)
        return iv[k] if iv[k]>0xEF else None      # 한 바이트 묶음은 2바이트가 줄어 안 씀
    return pair,new
def pin(ref,b,pair):
    """배포한 판(ref, 쪽 맞춤 전 바이트)과 견주어 글이 바뀐 쪽만 크기를 같게 함 → 뒤 글 자리가 안 밀려 게임 안 책갈피가 그대로 맞음(12-27 제보 10).
    짧아졌으면 쪽 끝 명령 앞에 {0F}, 길어졌으면 그 쪽의 글자 둘을 한 칸 그림으로 묶음"""
    import difflib
    h,t,bad=asm.load(b); hr,r,_=asm.load(ref); assert not bad; TG=lambda h,t: {l for _,l in h if l is not None}|{l for x in t for _,l in x[2] if l is not None}; tg={l for _,l in h if l is not None}|{l for x in t for _,l in x[2] if l is not None}
    def pages(t,g):      # 쪽 끝과 이동 도착점마다 끊음(도착점은 짝수 자리라 따로 채움이 듦)
        P=[]; s=0
        for i,x in enumerate(t):
            if OP(x) in(8,0x13,0x20) or i==len(t)-1 or i+1 in g:
                if P and all(x[0]=='nop' for x in t[s:i+1]): P[-1]=(P[-1][0],i+1)      # 채움만 있는 토막은 앞에 붙임
                else: P.append((s,i+1))
                s=i+1
        return P
    lk=lambda t,g: [tuple((x[0],x[1] if not x[2] else len(x[1])) for x in t[a:e]) for a,e in pages(t,g)]
    gr=TG(hr,r); A,B=pages(r,gr),pages(t,tg); ed={}; st=[0,0,0]; sz=lambda t,a,e: sum(size(x) for x in t[a:e])
    for k,a0,a1,b0,b1 in difflib.SequenceMatcher(None,lk(r,gr),lk(t,tg),autojunk=False).get_opcodes():
        if k=='equal': continue
        assert a1>a0 and b1>b0; n=min(a1-a0,b1-b0); G=[((a0+q,a0+q+1),(b0+q,b0+q+1)) for q in range(n-1)]+[((a0+n-1,a1),(b0+n-1,b1))]
        for (x0,x1),(y0,y1) in G:
            s0,e0=B[y0][0],B[y1-1][1]; d=sz(t,s0,e0)-sz(r,A[x0][0],A[x1-1][1]); st[0]+=d!=0
            z=e0-1
            while z>s0 and t[z][0]=='nop': z-=1
            end=lambda n: ed.__setitem__(z,[NOP]*n+ed.get(z,[t[z]]) if OP(t[z]) in(8,0x13,0x20) else ed.get(z,[t[z]])+[NOP]*n)
            for i in range(e0-1,s0,-1):
                if d>0 and t[i][0]=='nop' and i not in tg: ed[i]=[]; d-=1
            if d<0: end(-d); st[1]-=d; d=0
            while d>0:
                c=[]
                for i in range(s0,e0-2):
                    if i in ed or i+1 in ed or i+1 in tg or not t[i][0]==t[i+1][0]=='t': continue
                    v=size(t[i])+size(t[i+1])-2
                    if 0<v<=d+1 and pair(t[i][1],t[i+1][1],False) is not None: c.append((v<=d,pair(t[i][1],t[i+1][1],False)>0,v,-i))
                assert c,('묶을 글자 모자람',s0,d); _,_,v,i=max(c); i=-i; ed[i]=[('t',pair(t[i][1],t[i+1][1],True),[],None)]; ed[i+1]=[]; d-=v; st[2]+=1
            if d==-1: end(1)
    mp=[]; out=[]
    for i,x in enumerate(t): mp.append(len(out)); out+=ed.get(i,[x])
    mp.append(len(out)); lab=lambda l: None if l is None else mp[l]
    n=asm.save([(v,lab(l)) for v,l in h],[(k,a,[(s,lab(l)) for s,l in q],o) for k,a,q,o in out]); assert not asm.load(n)[2] and len(n)==len(ref),(len(n),len(ref))
    return n,st
