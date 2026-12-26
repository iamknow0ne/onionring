# clumps of winter undergrowth from the sheet that undertex.py draws
import bpy,sys,os,math; sys.path.insert(0,os.path.abspath('Tools'))
import numpy as np, bl_props as P, bl_spruce as T
from mathutils import Vector as V3
M='winter_reed'; BOX=dict(hay=(.005,.502,.495,.998),low=(.505,.502,.995,.998),reed1=(.02,.001,.23,.498),reed2=(.27,.001,.48,.498),heath=(.505,.001,.745,.498),sedge=(.755,.001,.995,.498))
def clump(seed,n,R,kinds,h,w,tilt,droop,scale=1):
    r=np.random.default_rng(seed); U=r.uniform; b=T.B()
    for i in range(n):
        a=i*2.39996+U(-.4,.4); q=R*math.sqrt((i+.5)/n); p=V3((math.cos(a)*q,math.sin(a)*q,-.02)); f=a+U(-.8,.8); out=V3((math.cos(a),math.sin(a),0)); hh=U(*h)*scale*(1-.25*q/max(R,.01)); d=(V3((0,0,1))+out*tilt*U(.3,1.3)*(q/max(R,.01)+.25)).normalized(); s=V3((-math.sin(f),math.cos(f),0)); s=(s-d*s.dot(d)).normalized(); k=kinds[int(r.integers(len(kinds)))]; x=BOX[k]; b.card(p,d,s,hh,w*hh*scale,x,M,droop*U(.5,1.3),(V3((0,0,1))+out*.35).normalized(),r.random()<.5)
    return b.obj('t')
def go(nm,n,R,kinds,h,w,tilt,droop,far):
    bpy.ops.wm.read_homefile(use_empty=True); a=clump(5,n,R,kinds,h,w,tilt,droop); c=clump(5,far[0],R,kinds,h,w*far[1],tilt,droop); Ht=max(v.co.z for v in a.data.vertices)
    for o in(a,c): ph=np.random.default_rng(1).random(len(o.data.vertices)//6); P.colors(o,lambda v,me:np.stack([np.repeat(ph,6)[:len(v)],np.clip(v[:,2]/Ht,0,1)*.4,np.clip(v[:,2]/Ht,0,1.2)**1.5*.30*min(1.6,max(.6,Ht)),np.clip(.42+v[:,2]/Ht*.9,0,1)],1))
    P.export([a,c],nm)
go('grass_d',12,.34,['hay','low','hay'],(.36,.70),1.0,.45,.12,(6,1.35)); go('grass_e',12,.42,['low'],(.20,.38),1.15,.7,.18,(6,1.4)); go('grass_f',13,.22,['sedge'],(.55,.85),.55,.75,.30,(7,1.5))
go('grass_reed',10,.62,['reed1','reed2'],(1.4,2.3),.46,.14,.05,(6,1.4)); go('grass_heath',20,.44,['heath'],(.28,.50),.78,1.15,.05,(9,1.35)); print('@@ DONE')
