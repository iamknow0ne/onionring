# list or extract .unitypackage files: upk.py list <pkg> | upk.py get <pkg> <projectRoot> <substr>...
import sys,tarfile,os
mode,pkg=sys.argv[1:3]; t=tarfile.open(pkg,'r:gz'); m={}
for f in t:
    a=f.name.lstrip('./').split('/')
    if len(a)==2: m.setdefault(a[0],{})[a[1]]=f
    elif len(a)==1: continue
names={}
for g,v in m.items():
    if 'pathname' in v: names[g]=t.extractfile(v['pathname']).read().decode('utf8','ignore').split('\n')[0]
if mode=='list':
    for g,n in sorted(names.items(),key=lambda x:x[1]):
        a=m[g].get('asset'); 
        if a: print(f'{a.size//1024:>8}K {n}')
else:
    root,subs=sys.argv[3],sys.argv[4:]; k=0
    for g,n in names.items():
        if subs and not any(s.lower() in n.lower() for s in subs): continue
        if '..' in n.split('/') or n.startswith('/'): continue
        if n.lower().endswith(('.cs','.dll','.unity','.asmdef','.zip','.rtf','.pdf','.unitypackage')) or '/Demo/Animator' in n: continue
        dst=os.path.join(root,n.replace('Assets/','Assets/ThirdParty/',1)); v=m[g]
        os.makedirs(os.path.dirname(dst),exist_ok=True)
        if 'asset' in v: open(dst,'wb').write(t.extractfile(v['asset']).read()); k+=1
        else: os.makedirs(dst,exist_ok=True)
        if 'asset.meta' in v: open(dst+'.meta','wb').write(t.extractfile(v['asset.meta']).read())
    print('extracted',k)
