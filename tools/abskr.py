r"""아오무시 특별편 *.ABS 그림 글자. data/abs_data.py 의 @t('번호.조각') 이 Pic 에 그림 → 그 그림이 쓰는 색표로 되돌림.
python tools/abskr.py <견본 이름> <번호.조각,…>  → 미리보기/<이름>.png (위 원본·아래 한글)"""
import sys,glob,numpy as np; sys.path.insert(0,'tools'); sys.path.insert(0,'data')
import still,absf; from still import Pic
from PIL import Image
still.FN.update(B='nanumbrushscript/NanumBrushScript-Regular.ttf',j='jua/Jua-Regular.ttf',D='dohyeon/DoHyeon-Regular.ttf',Y='yeonsung/YeonSung-Regular.ttf',w='gowunbatang/GowunBatang-Bold.ttf')
_c={}
def abs_(n): return _c.setdefault(n,absf.load(open(glob.glob(f'work/orig[12]/{n}.ABS')[0],'rb').read()))
def get(k):
    n,i=k.split('.'); T,P,I=abs_(n); o,h,d,l=I[int(i)]; return np.frombuffer(d,'u1').reshape(h[3],h[2]),P[h[4]&0x7fff].astype('f4')
def rgb(k): x,p=get(k); return p[x].astype('u1')
def index(k):
    """한글 그림의 색 번호 배열. 안 바뀐 화소는 원래 번호 그대로, 투명(0번)은 원본이 0번을 쓰고 새 색이 순수 바탕일 때만"""
    import abs_data as D; x,p=get(k); q=Pic(p[x]); D.T[k](q); a=q.a; y=x.copy(); ch=np.abs(a-q.o).max(2)>.6; use=np.unique(x); cand=use[use!=0]; clear=ch&(np.abs(a-p[0]).max(2)<100)&(x.min()==0)&((x==0).mean()>.05)
    A=a[ch]; r=np.zeros(len(A),'u1')
    for i in range(0,len(A),4096): r[i:i+4096]=cand[((A[i:i+4096,None]-p[cand][None])**2*np.array((.9,1.4,.7))).sum(2).argmin(1)]
    y[ch]=r; y[clear]=0; return y,p
def make(k): y,p=index(k); return p[y].astype('u1')
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor; K=sys.argv[2].split(','); c=3
    with ProcessPoolExecutor(min(4,len(K))) as X: M=dict(zip(K,X.map(make,K)))
    W=Image.new('RGB',(c*648,-(-len(K)//c)*904))
    for i,k in enumerate(K):
        for j,a in enumerate((rgb(k),M[k])): im=Image.fromarray(a); im=im if im.width<=320 else im.resize((320,im.height*320//im.width),Image.LANCZOS); W.paste(im.resize((im.width*2,im.height*2),Image.LANCZOS),(i%c*648,i//c*904+j*450))
    W.save(f'미리보기/{sys.argv[1]}.png')
