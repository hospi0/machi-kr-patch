# 만든 대본을 글꼴 폭·{1E}{1F}{14}{20}·선택지로 다시 흘려 보고 원본과 나란히: 자동 접힘·시작 자리·가운데 어긋남
import sys; sys.path.insert(0,'tools'); import asm,gsf,units as U
def rows(b,F,cm=None):
    h,t,_=asm.load(b); out=[]; x=L=16; y=20; cur=None; wrap=0; setx=None
    for i,k in enumerate(t):
        if k[0]=='t':
            w,H=F[k[1]][:2]
            if cur is None: cur=[x,x,y,H,[],setx]; out.append(cur)
            if x+w+2>303 and not(k[1]<=16 and not 9<=k[1]<=11): wrap+=1; x=L; y+=H+4 if H>19 else 21; cur=[x,x,y,H,[],None]; out.append(cur)
            cur[4].append(k[1]); cur[3]=max(cur[3],H); x+=w+1+(5 if k[1]==1 else 0); cur[1]=x
        elif isinstance(k[0],tuple):
            m=k[0][1]
            if m==0x14: y+=(cur[3]+4 if cur and cur[3]>19 else 21); x=L; cur=None; setx=None
            elif m==0x20: x=L=16; y=20; cur=None; setx=None
            elif m==0x1E: x=setx=int.from_bytes(k[1],'big'); cur=None
            elif m==0x1F: y=int.from_bytes(k[1],'big'); cur=None
            elif m==0x11: L=x=54; cur=None
            elif m==0x12: L=16
    return out,wrap
if __name__=='__main__':
    d,g,names=sys.argv[1],sys.argv[2],sys.argv[3:]; O=gsf.load(f'work/orig{d}/{g}.GSF'); K=gsf.load(f'work/out/{g}.GSF')
    inv={int(k):v for k,v in __import__('json').load(open(f'work/out/{g}.ids.json',encoding='utf-8')).items()}
    for n in names:
        o,_=rows(open(f'work/orig{d}/{n}.SNB','rb').read(),O); k,w=rows(open(f'work/out/{n}.SNB','rb').read(),K)
        so=[r for r in o if r[5] is not None]; sk=[r for r in k if r[5] is not None]
        print(n,'자동 접힘',w,'아래 넘친 줄',sum(r[2]>198 and any(inv.get(c)!='　' for c in r[4]) for r in k),'(원본',sum(r[2]>198 and any(U.C[f'{d}{g}'][c]!='　' for c in r[4]) for r in o),') 시작 자리 지정 줄 원본',len(so),'한글',len(sk),'값 종류',{r[5] for r in so}=={r[5] for r in sk})
        if '-v' in sys.argv or True:
            for r in so: print('   원',r[0],'~',r[1],'가운데',(r[0]+r[1])//2,'y',r[2],''.join(U.C[f'{d}{g}'][c] for c in r[4])[:22])
            for r in sk: print('   한',r[0],'~',r[1],'가운데',(r[0]+r[1])//2,'y',r[2],''.join(inv.get(c,'?') for c in r[4])[:24])
