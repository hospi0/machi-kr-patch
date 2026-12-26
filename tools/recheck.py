# 저장된 번역 전부를 다시 검사
import sys,glob,os; sys.path.insert(0,'tools'); import check,put
n=b=0
for p in sorted(glob.glob('data/ko/*.tsv')):
    f=os.path.basename(p)[:-4]; J=put.rd(f'data/jp/{f}.tsv')
    for i,k in put.rd(p).items():
        n+=1; e=put.check(J[i],k)+check.check(f,i,J[i],k)
        if e: b+=1; print(f,i,e,'|',J[i][:60],'|',k[:90])
print('검사',n,'문제',b)
