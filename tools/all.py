# 두 장 모든 편 변환(디스크는 안 건드림): python tools/all.py <나올 폴더> [장글꼴 ...]   예) work/try 1M1 2K5
import sys,os,glob,traceback; sys.path.insert(0,'tools')
ROOT=sys.argv[1]; ONLY=sys.argv[2:]
import build
def groups(d):
    fs={os.path.basename(p)[:-4] for p in glob.glob(f'work/orig{d}/*.GSF')}; g={}
    for p in sorted(glob.glob(f'work/orig{d}/*.SNB')):
        n=os.path.basename(p)[:-4]; f=n if n in fs else 'Z' if n=='MENU' else n[0]; g.setdefault(f,[]).append(n)
    return g
def job(a):
    import io,contextlib
    d,f,ns=a; build.OUT=f'{ROOT}/{d}'; os.makedirs(build.OUT,exist_ok=True); o=io.StringIO(); ok=True
    with contextlib.redirect_stdout(o):
        print('==',d,f,ns)
        try: build.chapter(d,f,ns)
        except Exception as e: ok=False; print('실패',d,f,type(e).__name__,str(e)[:300],traceback.extract_tb(e.__traceback__)[-1].lineno)
    return ok,f'{d}{f}',o.getvalue()
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    J=[(d,f,ns) for d in(1,2) for f,ns in groups(d).items() if not ONLY or f'{d}{f}' in ONLY]
    with ProcessPoolExecutor(min(6,max(1,(os.cpu_count() or 2)//2))) as ex: R=list(ex.map(job,J))     # 편마다 따로라 나란히
    for ok,k,t in R: print(t,end='')
    print('실패 목록',[k for ok,k,_ in R if not ok])
