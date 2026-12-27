# 원본 트랙 1 사본에 한글 파일 넣기 + 목차(위치·크기) + EDC/ECC.  python tools/disc.py <1|2> <변환 폴더> [dry]   /   python tools/disc.py <1|2> install [허용할 지금 md5…]
import sys,os,shutil,struct,hashlib,glob,json; sys.path.insert(0,'tools'); import iso,cdmode1,labels,pe16,nameplate,gsf,kfont,numpy as np
d=int(sys.argv[1]); OUT=f'build/disc{d}_track1.bin'
def md5(p):
    h=hashlib.md5()
    with open(p,'rb') as f:
        while b:=f.read(1<<22): h.update(b)
    return h.hexdigest()
def files(d,root):
    N={os.path.basename(p):open(p,'rb').read() for e in('GSF','SNB') for p in glob.glob(f'{root}/{d}/*.{e}')}
    for k in [k for k in N if k[-4:]=='.GSF']:      # 인물 이름 10장(이름마다 글자 하나)
        G=lambda p: [np.frombuffer(x[2],'u1').reshape(x[1],x[0]) for x in gsf.load(p)]; g=G(f'{root}/{d}/{k}'); assert kfont.gsf_bytes(g)==N[k],('왕복 다름',k)
        N[k]=kfont.gsf_bytes(nameplate.font(g,G(f'work/orig{d}/{k}'))); assert len(N[k])<=245760
    b=labels.patch(open(f'work/orig{d}/0.BIN','rb').read()); o=labels.BASE-0x06004000; N['0.BIN']=nameplate.exe(b[:o]+nameplate.table(b[o:o+308])+b[o+308:])
    N['PE03.SUB']=nameplate.pe03(open(f'work/orig{d}/PE03.SUB','rb').read())
    N['PE16.SUB']=pe16.patch(open(f'work/orig{d}/PE16.SUB','rb').read(),json.load(open(f'{root}/2/K5.map.json',encoding='utf-8')))
    for p in glob.glob('work/pic/*'):      # 아오무시 그림·책 띠(tools/absenc.py)
        if os.path.basename(p) in iso.Disc(d).files: N[os.path.basename(p)]=open(p,'rb').read()
    if os.path.isdir('work/mv'):      # 가사 자막 영상(tools/song.py). 커진 만큼 앞 파일들을 대본 덩어리 빈 섹터 쪽으로 당김
        for p in sorted(glob.glob('work/mv/*.AVI')):
            if os.path.basename(p) in iso.Disc(d).files: N[os.path.basename(p)]=open(p,'rb').read()
    return N
def main():
    s=iso.src(d); D=iso.Disc(d); N=files(d,sys.argv[2]); sc=lambda n:(n+2047)//2048
    assert {k for k in D.files if k[-4:] in('.GSF','.SNB')}<=set(N) ,'덜 변환됨'
    # 대본·글꼴이 잇달아 놓인 덩어리마다 그 안에서만 다시 이어 놓음(동영상·그림 등 다른 파일은 안 움직임)
    F=sorted(D.files.items(),key=lambda x:x[1][0]); T=lambda k:k in N and k[-4:] in('.GSF','.SNB'); P={}; bad=0; i=0; moved=[]
    while i<len(F):
        if not T(F[i][0]): i+=1; continue
        j=i
        while j<len(F) and T(F[j][0]): j+=1
        lo=at=F[i][1][0]; hi=F[j][1][0] if j<len(F) else F[j-1][1][0]+sc(F[j-1][1][1])
        for k,v in F[i:j]: P[k]=at; at+=sc(len(N[k]))
        big=[q for q in range(j,len(F)) if F[q][0] in N and sc(len(N[F[q][0]]))>sc(F[q][1][1])]
        if big and hi-at>8:      # 뒤에 커진 파일이 있음: 마지막 커진 파일까지 이어서 다시 놓음(순서 그대로, 원본도 빈틈 0)
            for k,v in F[j:big[-1]+1]:
                if k not in N: N[k]=D.get(k); moved.append(k)
                P[k]=at; at+=sc(len(N[k]))
            j=big[-1]+1; hi=F[j][1][0]; assert at<=hi,('자리 모자람',at-hi)
        print(f'디스크 {d}: 덩어리 {lo}~{hi} {F[i][0]}~{F[j-1][0]} 파일 {j-i} 남는 섹터 {hi-at}'); bad+=at>hi; i=j
    for k in N:
        if k not in P: assert sc(len(N[k]))<=sc(D.files[k][1]),k; P[k]=D.files[k][0]
    print('영상과 함께 자리만 옮긴 파일',len(moved))
    if bad: print('★자리 모자란 덩어리',bad)
    if 'dry' in sys.argv: return
    assert not bad
    os.makedirs('build',exist_ok=True); shutil.copyfile(s,OUT); f=open(OUT,'r+b'); ch=set(); ok={P[k]+i for k in N for i in range(sc(len(N[k])))}
    def put(l,off,x):
        f.seek(l*2352); b=bytearray(f.read(2352)); assert b[15]==1
        if b[16+off:16+off+len(x)]==x: return
        b[16+off:16+off+len(x)]=x; f.seek(l*2352); f.write(cdmode1.fix(b)); ch.add(l)
    for n,x in N.items():
        x+=bytes(-len(x)%2048)
        for i in range(len(x)//2048): put(P[n]+i,0,x[i*2048:i*2048+2048])
    r=D.sec(16)[156:190]; l0,=struct.unpack('>I',r[6:10]); sz,=struct.unpack('>I',r[14:18]); seen=0
    for l in range(l0,l0+sc(sz)):
        x=D.sec(l); o=0
        while o<2048 and x[o]:
            nm=x[o+33:o+33+x[o+32]].decode('latin1').split(';')[0]
            if nm in N: put(l,o+2,struct.pack('<I',P[nm])+struct.pack('>I',P[nm])+struct.pack('<I',len(N[nm]))+struct.pack('>I',len(N[nm]))); seen+=1
            o+=x[o]
    f.close(); assert seen==len(N)
    iso.src=lambda n:OUT; E=iso.Disc(d); assert E.files.keys()==D.files.keys() and all(E.get(n)==N[n] for n in N) and all(E.files[k]==D.files[k] for k in D.files if k not in N)
    a=open(s,'rb'); b=open(OUT,'rb'); l=0; df=set()
    while x:=a.read(2352*2048):
        y=b.read(2352*2048)
        if x!=y: df|={l+i for i in range(len(x)//2352) if x[i*2352:i*2352+2352]!=y[i*2352:i*2352+2352]}
        l+=2048
    assert df<=ch and not b.read(1); assert cdmode1.verify(OUT,sorted(ch))==(len(ch),0); print('바뀐 섹터',len(df),'크기',os.path.getsize(OUT),'원본 md5',md5(s),'결과 md5',md5(OUT))
if sys.argv[2]!='install': main()
else:
    t=glob.glob(f'F:/hospi/roms/ss roms/Sound Novel Machi*Disc {d}*/*(Track 1).bin'); assert len(t)==1; t=t[0]
    m=md5(t); print('지금 F:',m); assert m in (md5(iso.src(d)),*sys.argv[3:]),'원본이 아님 — 멈춤'
    shutil.copyfile(OUT,t); a,b=md5(OUT),md5(t); assert a==b; print('설치 끝',b,t)
