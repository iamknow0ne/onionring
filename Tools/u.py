#!/usr/bin/env python3
"""u.py build            refresh, compile, print errors
   u.py play|stop        
   u.py cs '<c#>'        run code in the editor
   u.py shot name '<c# run first>' [wait s]"""
import socket,struct,json,sys,time,re,os
LOG='/tmp/gloam_editor.log'
def rx(s,n):
    b=b''
    while len(b)<n:
        c=s.recv(n-len(b)); 
        if not c: raise EOFError
        b+=c
    return b
def port():
    import glob
    for f in glob.glob(os.path.expanduser('~/.unity-mcp/unity-mcp-status-*.json')):
        try: j=json.load(open(f))
        except ValueError: continue
        if j.get('project_path','').startswith(os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))): return j['unity_port']
    raise IOError('no bridge')
def up():
    # after a reload the bridge comes back only once the editor has had focus
    for i in range(25):
        try: return port()
        except IOError:
            if i%6==3: # bring this project's own editor forward, never another one
                q=os.popen('pgrep -f "MacOS/Unity -projectPath '+os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))+' "').read().split()
                if q: os.system("osascript -l JavaScript -e \"ObjC.import('AppKit'); \\$.NSRunningApplication.runningApplicationWithProcessIdentifier(%s).activateWithOptions(3)\" >/dev/null 2>&1"%q[0])
            time.sleep(1)
    return port()
def call(t,p={},to=60): # the bridge drops the line now and then, above all just after a reload
    for k in range(5):
        try: return call1(t,p,to)
        except (EOFError,ConnectionError):
            if k==4: raise
            time.sleep(1.5+k)
def call1(t,p={},to=60):
    s=socket.create_connection(('127.0.0.1',up()),timeout=to); s.settimeout(to); h=b''
    while not h.endswith(b'\n'): h+=s.recv(1)
    m=json.dumps({'type':t,'params':p}).encode(); s.sendall(struct.pack('>Q',len(m))+m)
    while True:
        n=struct.unpack('>Q',rx(s,8))[0]
        if n==0: continue
        r=json.loads(rx(s,n)); s.close(); return r
def cs(code,to=60):
    r=call('execute_code',{'action':'execute','code':code,'safety_checks':False,'compiler':'auto'},to); r=r.get('result',r); d=r.get('data') or {}; return d.get('result',r) if r.get('success') else r
def ready(t=150):
    e=time.time()+t
    while time.time()<e:
        try:
            if cs('return (EditorApplication.isCompiling||EditorApplication.isUpdating).ToString();',8)=='False': return True
        except Exception: pass
        time.sleep(1)
    return False
def build():
    import glob
    if cs('return EditorApplication.isPlaying.ToString();')=='True': cs('EditorApplication.isPlaying=false; return 1;'); time.sleep(3); ready(); os.path.exists('Temp/gloam_test') and os.remove('Temp/gloam_test')
    n=os.path.getsize(LOG); import hashlib; H=lambda d:hashlib.md5(b''.join(open(f,'rb').read() for f in sorted(glob.glob('Assets/Gloam/%s/*.cs'%d)))).hexdigest(); old=json.load(open('/tmp/gloam_hash.json')) if os.path.exists('/tmp/gloam_hash.json') else {}; cur={d:H(d) for d in('Scripts','Editor')}; dl=lambda k:os.path.getmtime('Library/ScriptAssemblies/%s.dll'%k)
    need=[(k,dl(k)) for k,d in (('Assembly-CSharp','Scripts'),('Assembly-CSharp-Editor','Editor')) if old.get(d)!=cur[d]]
    call('refresh_unity',{'mode':'force','scope':'all','compile':'request','wait_for_ready':False},240); e=time.time()+30; er=[]
    while time.time()<e:
        time.sleep(1); f=open(LOG,'rb'); f.seek(n); x=f.read().decode('utf8','replace'); er=sorted(set(re.findall(r'.*error CS.*',x)))
        if er or all(dl(k)>t for k,t in need): break
    else:
        ready(20)
        if cs('return EditorUtility.scriptCompilationFailed.ToString();')!='False': x=open(LOG,'rb').read().decode('utf8','replace'); print('TIMEOUT',*sorted(set(re.findall(r'.*error CS.*',x)[-4:])),sep='\n'); return False
    time.sleep(1.5); ready(); x=open(LOG,'rb').read()[n:].decode('utf8','replace'); er=sorted(set(re.findall(r'.*error CS.*|.*Shader error.*|Shader Graph at .*error.*',x))); print('ERRORS\n'+'\n'.join(e[:260] for e in er[:14]) if er else 'compiled ok %s'%[k for k,_ in need]); er or json.dump(cur,open('/tmp/gloam_hash.json','w')); return not er
def play(w=6):
    if cs('return EditorApplication.isPlaying.ToString();')=='True': cs('EditorApplication.isPlaying=false; return 1;'); time.sleep(2); ready()
    open('Temp/gloam_test','w').write('1'); n=os.path.getsize(LOG); cs('EditorApplication.isPlaying=true; return 1;'); e=time.time()+90
    while time.time()<e:
        f=open(LOG,'rb'); f.seek(n); x=f.read().decode('utf8','replace')
        if 'world built in' in x or 'Exception' in x: break
        time.sleep(1)
    while time.time()<e:
        try:
            if cs('return Gloam.Game.I?Gloam.Game.I.mode:"";',10)=='hub': break
        except Exception: pass
        time.sleep(1)
    time.sleep(w); errs(n)
def errs(n):
    f=open(LOG,'rb'); f.seek(n); x=f.read().decode('utf8','replace'); L=x.split('\n'); c={}
    for i,l in enumerate(L):
        if re.search(r'Exception|^.*Error[: ]',l) and 'ErrorCode' not in l: k=l[:200]+' | '+' < '.join(q.strip()[:90] for q in L[i+1:i+4] if '(at' in q or 'Gloam' in q); c[k]=c.get(k,0)+1
    for k,v in list(c.items())[:10]: print(v,'x',k)
def shot(name,code='',w=3):
    if code: r=cs(code); r not in(None,1,'1') and print('->',r)
    time.sleep(w); print(cs('var c=Camera.main; if(Application.isBatchMode) Gloam.Eye.file="Captures/%s.png"; else ScreenCapture.CaptureScreenshot("Captures/%s.png"); return c.transform.position.ToString()+" fps "+(1f/Time.smoothDeltaTime).ToString("0");'%(name,name))); time.sleep(.9); os.system('sips -s format jpeg -s formatOptions 82 -Z 1280 Captures/%s.png --out Captures/%s.jpg >/dev/null 2>&1; rm -f Captures/%s.png'%(name,name,name))
if __name__=='__main__':
    a=sys.argv[1:]; n=os.path.getsize(LOG)
    if a[0]=='build': sys.exit(0 if build() else 1)
    if a[0]=='play': play(float(a[1]) if len(a)>1 else 6)
    if a[0]=='stop':
        cs('EditorApplication.isPlaying=false; return 1;'); time.sleep(1.5)
        if os.path.exists('Temp/gloam_test'): os.remove('Temp/gloam_test')
    if a[0]=='cs': print(cs(a[1],float(a[2]) if len(a)>2 else 60)); time.sleep(.3); errs(n)
    if a[0]=='shot': shot(a[1],a[2] if len(a)>2 else '',float(a[3]) if len(a)>3 else 3); errs(n)
    if a[0]=='wait':
        e=time.time()+float(a[2])
        while time.time()<e:
            f=open(LOG,'rb'); f.seek(0); x=f.read().decode('utf8','replace')
            if re.search(a[1],x): break
            time.sleep(1)
