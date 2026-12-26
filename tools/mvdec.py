import sys; sys.path[:0]=['tools']; import tm1,numpy as np,collections
n=sys.argv[1]; F=tm1.avi_frames(f'work/avi/{n}.AVI'); D=tm1.Decoder(); o=[]; ty=[]
for _,b in F:
    r=len(b)>=2 and tm1.COMP[tm1.header(b)['compression']][0]
    if len(b)>=2: D.decode(b)
    h=tm1.header(b) if len(b)>=2 else {}
    ty.append((bool(r),h.get('compression'),bool(h.get('kflags',0)&16),len(b))); o.append(np.frombuffer(tm1.to_rgb(D.frame,True),'u1').reshape(224,320,3))
np.save(f'work/mvf/{n}.npy',np.array(o)); print(n,len(o),'키',[i for i,t in enumerate(ty) if t[2]],'종류',collections.Counter((t[0],t[1]) for t in ty),'최대',max(t[3] for t in ty))
