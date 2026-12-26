# 번역 넣기: python tools/put.py 1U1 < 줄들(번호<TAB>한글). 표시가 원문과 다르면 그 줄을 거부. 부호 뒤에는 띄어쓰기를 넣음
import sys,re,os
sys.path.insert(0,'tools'); import check as Q
sys.stdin.reconfigure(encoding='utf-8')
def rd(p): return dict(l.rstrip('\n').split('\t',1) for l in open(p,encoding='utf-8') if '\t' in l) if os.path.exists(p) else {}
HJ='五十七三'      # 일부러 남기는 한자: 1K2 제비 번호(十 = ↑→ 화살표 수수께끼)·1K3 장기 자리 1三
def check(j,k):
    e=[]
    for c in '/|@[]<>♥':
        if j.count(c)!=k.count(c): e.append(f'{c} {j.count(c)}→{k.count(c)}')
    q=lambda s:re.sub(r'[^@\[\]<>|/♥]','',s)
    if not e and q(j)!=q(k): e.append('표시 순서 '+q(j)+' → '+q(k))
    if re.search('[ぁ-ヿ一-龥々]',re.sub('['+HJ+']','',k)): e.append('원문 남음')
    j=j.replace('、つりぼり”','、“つりぼり”').replace('こう……亅','こう……』').replace('″','”').replace('〝','“').replace('゛','“').replace('亅','」').replace('前↓','前』')
    for a in '「」『』“”':
        if j.count(a)!=k.count(a): e.append(f'괄호 {a} {j.count(a)}→{k.count(a)}')
    return e
import space
def norm(k): return space.fix(k)      # 부호 뒤 띄어쓰기 넣기(하스피 12-26, 이 프로젝트 예외)
if __name__=='__main__':
    f=sys.argv[1]; J=rd(f'data/jp/{f}.tsv'); K=rd(f'data/ko/{f}.tsv'); bad=0;n=0
    for l in sys.stdin:
        if '\t' not in l: continue
        i,k=l.rstrip('\n').split('\t',1); k=norm(k); e=['번호 없음'] if i not in J else check(J[i],k)+Q.check(f,i,J[i],k)
        if e: bad+=1; print('거부',i,e)
        else: K[i]=k; n+=1
    open(f'data/ko/{f}.tsv','w',encoding='utf-8').write(''.join(f'{i}\t{K[i]}\n' for i in J if i in K)); print(f,'넣음',n,'거부',bad,'진행',len(K),'/',len(J))
