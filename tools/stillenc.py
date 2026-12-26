r"""한글 정지 화면(data/still_data.py)을 장별 AVI 에 되돌려 넣음 → work/mv/<장>.AVI (파일·덩어리 길이 원본과 같음: 남는 뒤는 0)
python tools/stillenc.py [장 …]    바뀐 줄 위쪽은 원본 부호 그대로. 조각은 work/st 에 저장(그림이 그대로면 다시 안 구움)"""
import sys,os,struct,copy,time,pickle,hashlib,numpy as np
sys.path[:0]=['tools','data']; import tm1,tm1enc,tm1band
from concurrent.futures import ProcessPoolExecutor
def chan(fr): 
    a=np.array(fr,'u8')&0xffffffff; o=np.zeros((a.shape[0],a.shape[1]*2,3),int)
    for l in(0,1):
        v=a>>np.uint64(16*l)
        for c,s in enumerate((10,5,0)): o[:,l::2,c]=((v>>np.uint64(s))&np.uint64(31)).astype(int)
    return o
def enc(b,T5,y0,lim):
    """b=원본 키 프레임, T5=목표(224,320,3) 0..31, y0 → (새 덩어리, 평균 오차, 최대 오차, 거친 단계)"""
    A,B=tm1.Decoder(),tm1.Decoder(); fr=tm1enc.trace(A,b); assert fr.key and fr.b16
    nw=fr.nw; H=fr.hgt; tg=[[tuple([int(T5[y,2*x,c]),int(T5[y,2*x+1,c])] for c in range(3)) for x in range(nw)] for y in range(H)]
    best=None
    for co in(0,.25,.5,.8,1.2,1.7,2.5,4,6,10):
        E=tm1band.BandEnc(A.tab,A.key[0],True,fr.bw,fr.bt,y0,None,co)
        try: ops,_=E.encode([list(r) for r in A.frame],[[0]*nw for _ in range(H)],tg,True)
        except tm1band.Stuck: continue
        nb=tm1enc.rebuild(fr,fr.rows[:y0]+ops,[],E.cdict)
        if len(nb)<=lim: best=(nb,co); break
    if not best: return None
    nb,co=best; B.decode(nb); R=chan(B.frame); assert (R[:y0]==chan(A.frame)[:y0]).all(); e=abs(R-T5)[y0:]
    return nb,float(e.mean()),int(e.max()),co
def job(a):
    k,lim=a; import still; n,i=k.split('.'); b=tm1.avi_frames(f'work/avi/{n}.AVI')[int(i)][1]
    D=tm1.Decoder(); D.decode(b); O=chan(D.frame); o=np.asarray(still.load(k)); m=still.make(k)
    ch=(m!=o).any(2); T=np.where(ch[...,None],np.clip((m.astype(int)*31+127)//255,0,31),O)
    if not ch.any(): return k,None,'바뀐 곳 없음'
    y0=int(np.nonzero(ch.any(1))[0][0])&~3; h=hashlib.md5(b+T.tobytes()+open('tools/stillenc.py','rb').read()).hexdigest()[:12]; p=f'work/st/{k}_{h}.pkl'
    if os.path.exists(p): return pickle.load(open(p,'rb'))
    r=enc(b,T.astype(int),y0,lim)
    r=(k,r and r[0],r and (y0,len(b),len(r[0]),lim,round(r[1],3),r[2],r[3])); pickle.dump(r,open(p,'wb')); return r
def put(n,new):
    """덩어리 길이는 원본 그대로 두고 내용만 바꿈"""
    d=bytearray(open(f'work/avi/{n}.AVI','rb').read()); F=tm1.avi_frames(f'work/avi/{n}.AVI')
    for i,x in new.items():
        b=F[i][1]; at=d.find(b); assert at>0 and d.find(b,at+1)<0 and d[at-8:at-4] in(b'00dc',b'00db') and len(x)<=len(b); d[at:at+len(b)]=x+bytes(len(b)-len(x))
    return bytes(d)
if __name__=='__main__':
    import still_data as D; t=time.time(); os.makedirs('work/st',exist_ok=True); on=sys.argv[1:]; K=[k for k in D.T if not on or k.split('.')[0] in on]; J=[]
    for k in K:
        n,i=k.split('.'); J.append((k,len(tm1.avi_frames(f'work/avi/{n}.AVI')[int(i)][1])))
    with ProcessPoolExecutor(12) as X: R=list(X.map(job,J))
    G={}
    for k,x,s in R:
        print(k,s if x else '★실패 '+str(s))
        if x: n,i=k.split('.'); G.setdefault(n,{})[int(i)]=x
    for n,g in G.items():
        o=put(n,g); open(f'work/mv/{n}.AVI','wb').write(o); F=tm1.avi_frames(f'work/mv/{n}.AVI')
        for i,x in g.items(): assert F[i][1][:len(x)]==x
    print('장',len(G),'화면',sum(map(len,G.values())),f'{time.time()-t:.0f}초')
