# bark and twig sprays for the birches, alders and snags, drawn from scratch; also gives the pine trunks their own photographed bark
import os,json,math,cv2,numpy as np
O='Assets/Gloam/Art/PropTex/'; r=np.random.default_rng(4)
def noise(w,h,fx,fy,seed,octs=4):
    q=np.random.default_rng(seed); o=np.zeros((h,w),'f4'); a=1;t=0
    for k in range(octs):
        nx,ny=max(1,fx<<k),max(1,fy<<k); g=q.random((ny,nx)).astype('f4'); g=np.pad(g,((2,2),(2,2)),'wrap'); s=cv2.resize(g,(int(w*(nx+4)/nx),int(h*(ny+4)/ny)),interpolation=cv2.INTER_CUBIC); x=int(round(2*w/nx));y=int(round(2*h/ny)); o+=cv2.resize(s[y:y+h,x:x+w],(w,h))*a; t+=a; a*=.55
    return o/t
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def normal(h,k):
    gx=(np.roll(h,-1,1)-np.roll(h,1,1))*k; gy=(np.roll(h,-1,0)-np.roll(h,1,0))*k; l=np.sqrt(gx*gx+gy*gy+1); return (np.dstack([1/l,gy/l,-gx/l])*127+128).clip(0,255).astype('u1') # bgr, gl convention
def save(n,rgb,h,sm,k,al=None):
    a=(np.clip(rgb,0,1)*255).astype('u1')[...,::-1]; a=np.dstack([a,(al*255).astype('u1')]) if al is not None else a; cv2.imwrite(O+n+'_albedo.png',a,[16,1]); cv2.imwrite(O+n+'_normal.png',normal(h.astype('f4'),k),[16,1]); lo=cv2.GaussianBlur(h.astype('f4'),(0,0),14); ao=np.clip(1+(h-lo)*1.6,.35,1); cv2.imwrite(O+n+'_mask.png',np.dstack([(np.clip(h,0,1)*255),ao*255,h*0,np.clip(sm,0,1)*255]).astype('u1'),[16,1]); print(n,a.shape,a[...,:3].mean((0,1)))
def birch(w=1024,H=2048):
    b=noise(w,H,6,5,1); fine=noise(w,H,40,160,2,3); band=noise(w,H,3,60,3,3); c=np.dstack([.66+.16*b,.63+.16*b,.58+.17*b])*(0.90+.2*fine[...,None]); h=.6+.12*(fine-.5)+.1*(band-.5); c*=(1-.16*ss(.55,.75,band))[...,None]; c=c*(1-.22*ss(.55,.8,noise(w,H,4,7,9))[...,None]*np.array([.2,.6,1.]))
    m=np.zeros((H,w),'f4') # lenticels
    for i in range(1500):
        x,y=r.random()*w,r.random()*H; L=r.uniform(6,60)*(1 if r.random()<.8 else 2.2); t=r.uniform(.8,3.2)
        for ox in(-w,0,w): cv2.ellipse(m,((x+ox),y),(L,t*2),r.uniform(-3,3),1,-1) if False else cv2.ellipse(m,(int(x+ox),int(y)),(int(L/2),max(1,int(t))),r.uniform(-3,3),0,360,1,-1,cv2.LINE_AA)
    m=np.clip(cv2.GaussianBlur(m,(0,0),.8),0,1); c=c*(1-m[...,None]*.82)+np.array([.055,.045,.04])*m[...,None]*.82; h-=m*.22
    s=np.zeros((H,w),'f4') # black diamond scars, torn curls
    for i in range(13):
        x,y=r.random()*w,r.random()*H; W,T=r.uniform(24,110),r.uniform(12,44); a=np.linspace(0,2*np.pi,40); rr=1+r.normal(0,.16,40); p=np.stack([np.sign(np.cos(a))*np.abs(np.cos(a))**1.6*W*rr,np.sign(np.sin(a))*np.abs(np.sin(a))**1.3*T*rr],1)
        for ox in(-w,0,w): cv2.fillPoly(s,[(p+[x+ox,y]).astype('i4')],1,cv2.LINE_AA)
    s=cv2.GaussianBlur(s,(0,0),3); cr=noise(w,H,30,20,7,4); s=ss(.35,.65,s+(cr-.5)*.7); c=c*(1-s[...,None])+(np.array([.050,.045,.043])*(.6+1.1*cr[...,None]))*s[...,None]; h=h*(1-s)+(.25+.6*cr)*s
    save('birch_bark',c,h,.28+.12*b-.1*s,4.5)
def alder(w=1024,H=2048):
    x=noise(w,H,14,3,21,4); f=noise(w,H,34,8,22,4); rid=1-np.abs(x-.5)*2; g=ss(.72,.98,rid+(f-.5)*.35); h=.75-g*.6+(f-.5)*.35; c=np.dstack([.19+.10*h,.165+.09*h,.14+.08*h])*(.55+.6*h)[...,None]*1.35; li=ss(.60,.74,noise(w,H,9,12,23,5)+(f-.5)*.2); c=c*(1-li[...,None]*.65)+np.array([.30,.34,.29])*(.7+.5*f[...,None])*li[...,None]*.65; h+=li*.06; save('alder_bark',c,h,.18+.1*f,7)
def spray(name,pal,seed,droop,dens,rime,ang=(.45,.95),n=2048):
    q=np.random.default_rng(seed); A=np.zeros((n,n),'f4'); S=np.zeros((n,n),'f4'); segs=[]
    def grow(p,a,L,t,lv):
        k=max(5,int(L/18)); pts=[p]; 
        for i in range(k): a+=q.normal(0,.07)+(math.pi/2-a)*(.10 if lv==0 else droop*.02); p=(p[0]+math.cos(a)*L/k,p[1]-math.sin(a)*L/k); pts.append(p)
        for i in range(k): segs.append((pts[i],pts[i+1],t*(1-.6*i/k),lv))
        if lv>=3: return
        m=int(dens*(11 if lv==0 else 8)*(.6+L/n)); sd=1
        for j in range(m): u=.12+.86*(j+q.random()*.7)/m; i=min(k-1,int(u*k)); sd=-sd; grow(pts[i],math.atan2(pts[i][1]-pts[i+1][1],pts[i+1][0]-pts[i][0])+sd*q.uniform(*ang),L*(1.05-u*.75)*q.uniform(.42,.62),max(3.2,t*.55),lv+1)
    grow((n/2,n-4),math.pi/2,n*.88,13,0)
    for p,b,t,lv in segs: cv2.line(A,(int(p[0]*8),int(p[1]*8)),(int(b[0]*8),int(b[1]*8)),1,max(2,int(round(t))),cv2.LINE_AA,3)
    A=np.clip(A,0,1); d=cv2.distanceTransform((A>.5).astype('u1'),cv2.DIST_L2,5); hh=np.clip(d/5,0,1); f=noise(n,n,120,120,seed+3,2); c=np.array(pal)[None,None]*(.55+.6*hh+.5*(f-.5))[...,None]; top=np.clip((np.roll(cv2.GaussianBlur(A,(0,0),2),3,0)*-1+cv2.GaussianBlur(A,(0,0),2))*3.2+.35,0,1)*rime; top=top*ss(.35,.7,f+.1)*.75; c=c*(1-top[...,None])+np.array([.74,.79,.85])*top[...,None]; bl=cv2.GaussianBlur(c*A[...,None],(0,0),9)/np.maximum(cv2.GaussianBlur(A,(0,0),9),.02)[...,None]; c=np.where(A[...,None]>.3,c,np.where(cv2.GaussianBlur(A,(0,0),9)[...,None]>.02,bl,np.array(pal))); save(name,c,hh,.25+0*hh,2,A)
def main():
    birch(); spray('birch_twig',(.30,.205,.175),5,1.2,.85,1.0,(.25,.6)); spray('alder_twig',(.13,.105,.09),8,.2,.8,.5,(.4,.95))
    for k,t in(('albedo',(.78,.86,.92)),('normal',None),('mask',None)): # snags: a photographed bark, greyed by weather
        s=[x for x in(f'Assets/Gloam/Art/Tex/bark_brown_02/bark_brown_02_{k}.'+e for e in('png','jpg')) if os.path.exists(x)][0]; a=cv2.imread(s,-1); a=a[...,:3] if k!='mask' else a
        if t: g=a.astype('f4'); m=g.mean(2,keepdims=True); a=((m*.55+g*.45)*np.array(t[::-1])[::-1]).clip(0,255).astype('u1')
        cv2.imwrite(O+'alder_bark_'+k+'.png',a,[16,1])
    D='Tools/dl/models/fir_tree_01/textures/'
    for t in 'ab':
        a=cv2.imread(D+f'fir_tree_01_trunk_{t}_diff_2k.png')[...,:3]; b=cv2.imread(D+f'fir_tree_01_trunk_{t}_nor_gl_2k.png')[...,:3]; g=cv2.imread(D+f'fir_tree_01_trunk_{t}_rough_2k.png',0); f=O+f'fir_tree_01_trunk_{t}'; h=cv2.GaussianBlur(cv2.cvtColor(a,cv2.COLOR_BGR2GRAY),(0,0),2); lo=cv2.GaussianBlur(h.astype('f4'),(0,0),24); cv2.imwrite(f+'_albedo.png',a,[16,1]); cv2.imwrite(f+'_normal.png',b,[16,1]); cv2.imwrite(f+'_mask.png',np.dstack([h,np.clip(1+(h-lo)/70,.45,1)*255,h*0,255-g]).astype('u1'),[16,1])
    I=[cv2.resize(cv2.imread(O+n+'_albedo.png',-1)[...,:3],(700,900)) for n in('birch_bark','alder_bark','birch_twig','alder_twig')]; J=[cv2.resize(cv2.imread(O+n+'_albedo.png',-1)[...,3],(700,900)) for n in('birch_twig','alder_twig')]; cv2.imwrite('Captures/ttx.jpg',np.hstack(I[:2]+[np.dstack([j]*3) for j in J]+I[2:3]))
if __name__=='__main__': main()
