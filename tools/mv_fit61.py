import sys; sys.path[:0]=['tools','work']; import numpy as np,cv2,pickle
def minimize(f,p,args,st):
    """좌표마다 걸음을 줄여 가는 탐색"""
    p=np.array(p,float); st=np.array(st,float); c=f(p,*args)
    for _ in range(6):
        for j in range(len(p)):
            for d in(1,-1):
                while True:
                    q=p.copy(); q[j]+=d*st[j]; e=f(q,*args)
                    if e<c-1e-6: p,c=q,e
                    else: break
        st/=2
    return p,c
a=np.load('work/mvf/061a.npy').astype('f4'); r=np.load('work/mvf/046.npy').astype('f4'); a[180:]=0
def zoom(src,s,q,cx,cy,b,ox,oy,n=9):
    o=0
    for u in np.linspace(-.5,.5,n)*b:
        k=s*(1+u); o=o+cv2.warpAffine(src,np.float32([[k,0,ox-cx*k],[0,k*q,oy-cy*k*q]]),(320,224),flags=cv2.INTER_LINEAR)
    return o/n
def cost(p,i,k,sl=slice(40,178)):
    z=zoom(r[k],p[0],.915,150,101,abs(p[1]),p[2],p[3]); d=z[sl]-a[i][sl]; return float((d*d).mean())
if __name__=='__main__':
    P=[]; p=np.array([1.03,.1,153,106]); k=21
    for i in range(36):
        best=None
        for kk in range(max(0,k-1),min(88,k+4)):
            c=cost(p*np.array([1.012,1,1,1]),i,kk)
            if best is None or c<best[0]: best=(c,kk)
        k=best[1]; p,fun=minimize(cost,p*np.array([1.012 if i else 1,1,1,1]),(i,k),(.03,.03,3,3)); P.append((k,*p,fun)); 
        if i%5==0: print(i,k,p.round(3),round(fun,1),'諛뷀깢',round(float((a[i][40:178]**2).mean()),1),flush=True)
    pickle.dump(P,open('work/mvf/fit61.pkl','wb'))
