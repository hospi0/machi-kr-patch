"""한글 아오무시 그림(tools/abskr.py)과 책 띠(tools/book.py)를 원본 파일 꼴로 → work/pic/*.ABS·BOOK.SET.  python tools/absenc.py"""
import sys,os,glob,struct,collections; sys.path[:0]=['tools','data']; import absf
from concurrent.futures import ProcessPoolExecutor
def pack(d):
    """가장 짧게: 되풀이(00~7F n → 다음 값 n+2번) / 그대로(81~FF → 256-n 개)"""
    n=len(d); INF=1<<30; run=[1]*n
    for i in range(n-2,-1,-1): run[i]=run[i+1]+1 if d[i]==d[i+1] else 1
    out=bytearray(); lit=bytearray(); i=0
    def fl():
        for q in range(0,len(lit),127): p=lit[q:q+127]; out.append(256-len(p)); out.extend(p)
        lit.clear()
    while i<n:
        r=min(run[i],129)
        if r>=3 or (r==2 and not lit): fl(); out+=bytes((r-2,d[i])); i+=r
        else: lit.append(d[i]); i+=1
    fl(); return bytes(out)
def job(n):
    for tol in (0,8,14,20,28,40):      # 섹터가 늘면, 바꾼 화소 가운데 왼쪽과 거의 같은 색만 왼쪽 색으로 합쳐 줄임
        r=job2(n,tol)
        if (len(r[2])+2047)//2048<=(r[1]+2047)//2048: break
    return (*r,tol)
def smooth(k,tol):
    import abskr,numpy as np
    y,p=abskr.index(k); y=y.copy(); x=abskr.get(k)[0]
    if tol:
        for r in range(y.shape[0]):
            for c in range(1,y.shape[1]):
                if y[r,c]!=x[r,c] and y[r,c] and y[r,c-1] and y[r,c]!=y[r,c-1] and np.abs(p[y[r,c]]-p[y[r,c-1]]).max()<=tol: y[r,c]=y[r,c-1]
    return y.tobytes()
def job2(n,tol):
    import abskr,abs_data as D; b=open(glob.glob(f'work/orig[12]/{n}.ABS')[0],'rb').read(); T,P,I=absf.load(b); ends=T[1:]+[len(b)]; new={}
    for k in D.T:
        m,i=k.split('.')
        if m==n: new[int(i)]=smooth(k,tol)
    o=bytearray(b[:T[2]]); off=[]
    for i in range(len(I)):
        s,h,d,l=I[i]; e=ends[i+2]
        if i in new:
            assert len(new[i])==h[2]*h[3]; z=new[i] if h[4]>>15 else pack(new[i]); assert h[4]>>15 or absf.unpack(z,0,len(z),h[2]*h[3])[0]==new[i]
            x=b[s:s+12]+struct.pack('>I',len(z))+z
        else: x=b[s:e]
        off.append(len(o)); o+=x; o+=bytes(-len(o)%ALIGN)
    for i,v in enumerate(off): struct.pack_into('>I',o,4*(i+2),v)
    U,Q,J=absf.load(bytes(o))
    for i in range(len(I)): assert J[i][2]==(new.get(i) or I[i][2]),(n,i)
    same=all(open(p,'rb').read()==b for p in glob.glob(f'work/orig[12]/{n}.ABS')); return n,len(b),bytes(o),len(new),same
ALIGN=2
if __name__=='__main__':
    import abs_data as D,book; N=sorted({k.split('.')[0] for k in D.T}); os.makedirs('work/pic',exist_ok=True); al=collections.Counter()
    for p in glob.glob('work/orig[12]/*.ABS'):
        for v in absf.load(open(p,'rb').read())[0]: al[v%16]+=1
    print('위치 나머지',al)
    with ProcessPoolExecutor(8) as X: R=list(X.map(job,N))
    for n,a,o,k,s,tol in R:
        open(f'work/pic/{n}.ABS','wb').write(o)
        if tol or (len(o)+2047)//2048>(a+2047)//2048 or not s: print(n,'합침',tol,a,'→',len(o),'섹터',(len(o)+2047)//2048-(a+2047)//2048,'두 장 같음' if s else '★두 장 다름')
    b=[open(f'work/orig{d}/BOOK.SET','rb').read() for d in(1,2)]; assert b[0]==b[1]; open('work/pic/BOOK.SET','wb').write(book.patch(b[0])); print(len(R),'파일',sum(r[3] for r in R),'그림')
