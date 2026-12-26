# GSF 글꼴: u16 위치표(×4) + 글자(폭,높이,4비트 압축: F A B = A 를 B+4 번, 줄 경계에서 반복 끊김 없음)
import struct,glob,os,numpy as np
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def load(p):
    b=open(p,'rb').read(); n=struct.unpack_from('>H',b)[0]*2; w=struct.unpack_from('>%dH'%n,b); out=[]
    for i in range(n):
        if i and w[i]<w[i-1]: break
        o=w[i]*4; 
        if o+2>len(b): break
        W,H=b[o],b[o+1]; p=(o+2)*2; g=[]; run=0
        nib=lambda q:(b[q>>1]>>(4*(1-(q&1))))&15 if q>>1<len(b) else 0
        while len(g)<W*H:
            v=nib(p); p+=1
            if v==15: g+=[nib(p)]*(nib(p+1)+4); p+=2
            else: g.append(v)
        out.append((W,H,bytes(g[:W*H]),len(g)-W*H,(w[i+1]*4 if i+1<n else len(b))-((p+1)>>1)))
    return out
def fonts():
    r={}
    for d in(1,2):
        for p in sorted(glob.glob(f'{R}/work/orig{d}/*.GSF')): r[(d,os.path.basename(p)[:-4])]=load(p)
    return r
if __name__=='__main__':
    from PIL import Image
    F=fonts(); uniq={}
    for k,v in F.items():
        print(k,len(v),'넘침',sum(1 for g in v if g[3]>0),'꼬리',sorted({g[4] for g in v}),'폭',min(g[0] for g in v),max(g[0] for g in v),'높이',sorted({g[1] for g in v}))
        for g in v: uniq.setdefault(g[:3],len(uniq))
    print('서로 다른 글자',len(uniq))
    def sheet(gs,fn,cols=40):
        im=Image.new('L',(cols*26,(len(gs)+cols-1)//cols*26),60)
        for i,g in enumerate(gs):
            a=np.frombuffer(g[2],np.uint8).reshape(g[1],g[0])*17; im.paste(Image.fromarray(a),(i%cols*26,i//cols*26))
        im.resize((im.width*3//2,im.height*3//2),0).save(fn)
    sheet(F[(1,'Z')],R+'/work/font_Z.png')
    sheet(F[(1,'K1')][:900],R+'/work/font_K1.png')
