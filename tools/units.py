# 대본 → 번역 단위(쪽). 표기: /=기다림+줄바꿈 |=기다림 _=줄바꿈 [..]=팁 낱말 <..>=본문(높이 19) 아닌 글자 @=그 밖의 명령(차례대로 복원)
import sys,json,re,glob,os,collections; sys.path.insert(0,'tools'); import asm,gsf
C=json.load(open('data/charmap.json',encoding='utf-8')); F=gsf.fonts()
import extract0 as X
ORDER='U B I Y M R T K O A P Z'.split()
def fkey(d,nm): return next(k for k in((d,nm),(d,'Z' if nm=='MENU' else nm[0])) if k in F)
def pages(d,nm):
    h,t,_=asm.load(open(f'work/orig{d}/{nm}.SNB','rb').read()); fk=fkey(d,nm); f=F[fk]; cm=C[f'{d}{fk[1]}']
    tg={l for _,l in h if l is not None}|{l for x in t for _,l in x[2] if l is not None}
    out=[]; cur=[]
    def end():
        nonlocal cur
        a=[i for i in cur if t[i][0]=='t']
        if a: out.append((cur[0] if 0 else a[0],a[-1]+1))
        cur=[]
    for i,x in enumerate(t):
        if i in tg: end()
        cur.append(i)
        if isinstance(x[0],tuple) and x[0][1] in(0x20,0x08,0x0A,0x0B,0x11): end()
    end(); return t,f,cm,out
def show(t,f,cm,a,b):
    s='';cmds=[];hs=[];big=False;i=a
    while i<b:
        k,v=t[i][0],t[i][1]
        if k=='t':
            H=f[v][1]; blank=cm[v]=='　'
            if not blank and (H!=19)!=big:
                big=H!=19; s+='<' if big else '>'
                if big: hs.append(H)
            s+=cm[v]
        elif isinstance(k,tuple):
            m=k[1]; n=t[i+1][0] if i+1<b else None
            if m==0x1B and isinstance(n,tuple) and n[1]==0x14: s+='/'; i+=1
            elif m==0x1B: s+='|'
            elif m==0x14: s+='_'
            elif m==5: s+='['; cmds.append(i)
            elif m==6: s+=']'
            else: s+='@'; cmds.append(i)
        else: s+='@'; cmds.append(i)
        i+=1
    if big: s+='>'
    return X.fix(s),cmds,hs
if __name__=='__main__':
    os.makedirs('data/jp',exist_ok=True); seen={}; tot=0; n=0
    for L in ORDER:
        for d in(1,2):
            for p in sorted(glob.glob(f'work/orig{d}/{L}*.SNB'))+([f'work/orig{d}/MENU.SNB'] if L=='Z' else []):
                nm=os.path.basename(p)[:-4]
                if L=='M' and nm=='MENU': continue
                t,f,cm,pg=pages(d,nm); w=[]
                for j,(a,b) in enumerate(pg):
                    s=show(t,f,cm,a,b)[0]
                    if s in seen: continue
                    seen[s]=f'{d}{nm}.{j}'; w.append(f'{j}\t{s}'); tot+=len(s); n+=1
                if w: open(f'data/jp/{d}{nm}.tsv','w',encoding='utf-8').write('\n'.join(w)+'\n'); print(d,nm,len(w),sum(len(x) for x in w))
    print('단위',n,'글자',tot)
