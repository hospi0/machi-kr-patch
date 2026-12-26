import sys,os; sys.path.insert(0,'tools'); import iso
for n in(1,2):
    d=iso.Disc(n); os.makedirs(f'work/orig{n}',exist_ok=True)
    for k in d.files:
        if not k.endswith(('.AVI','.AIF')):
            os.makedirs(os.path.dirname(f'work/orig{n}/{k}'),exist_ok=True); open(f'work/orig{n}/{k}','wb').write(d.get(k))
