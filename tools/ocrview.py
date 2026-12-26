import pickle,sys; sys.path.insert(0,'tools'); import gsf
keys,use,out=pickle.load(open('work/ocr.pkl','rb')); F=gsf.fonts(); I={k:i for i,k in enumerate(keys)}
fk=(int(sys.argv[1]),sys.argv[2]); v=F[fk]; a0,a1=int(sys.argv[3]),int(sys.argv[4])
for a in range(a0,min(a1,len(v)),40):
    print(a,''.join(('' if out[I[g[:3]]][0][1]>.8 else '?')+out[I[g[:3]]][0][0] for g in v[a:a+40]))
