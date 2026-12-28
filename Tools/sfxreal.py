# sfxreal.py [group...]: cuts the game's sounds out of real recordings (Tools/sfxget.py fetches them) and layers them the way a film does:
# the first instant that says what struck, the body that says what was struck, and what is left hanging after
import sys; from snd import *
pick=lambda S,n:[S[i%len(S)] for i in range(n)]
def P(L_,lo=.94,hi=1.06): return [sp(x,rng.uniform(lo,hi)) for x in L_]
def many(ids,**k):
    S=[]
    for i in ids: S+=cut(dn(L(i)) if k.get('den',1) else L(i),**{a:b for a,b in k.items() if a!='den'})
    return S
def best(S,n): return sorted(S,key=lambda y:-loud(y))[:n]
G={}
def g(f): G[f.__name__]=f; return f
@g
def swings():
    air=[trim(dn(L(i),20),-34) for i in (59990,59992,59994,59995,60002,60003,60005,60007,60009,60013,60006,60004)]; lite=[trim(dn(L(i)),-36) for i in (395264,395265,395266,391952,388281,389690)]; big=cut(dn(L(393943)),gap=.35,mx=.7,tail=-34)[:5]+cut(dn(L(60010)),gap=.18,mx=.5)[:6]
    out('swing',[fade(lay((sp(air[k%12],rng.uniform(1.04,1.24)),0),(lite[k%6],-5,.02)),.02,.09) for k in range(10)],-23,.012,.08)
    out('swingH',[fade(lay((sp(air[(k*5+2)%12],rng.uniform(.62,.74)),0),(sp(big[k%len(big)],rng.uniform(.75,.9)),-3,.03),(sp(lite[k%6],.7),-9,.05)),.03,.14) for k in range(9)],-20,.02,.12)
@g
def cuts():
    knife=many((411743,259559),gap=.2,mx=.45)[:9]; chop=many((269484,269483,18621),gap=.25,mx=.4)[:8]; fist=[trim(L(i),-32) for i in (209393,348243)]+cut(L(413292),gap=.8,mx=.25)[:5]+[trim(L(i),-30) for i in (416886,416889,416890)]; wet=[trim(dn(L(i)),-40) for i in (360942,361030,148972,159663)]+many((379345,413645),gap=.3,mx=.3)[:4]; cloth=[trim(L(i),-34) for i in (172629,172622,172627,172626,221679)]
    F=len(fist); W=len(wet)
    out('hit',[sh(lay((sp(knife[k%len(knife)],rng.uniform(.92,1.1)),0),(lp(sp(fist[k%F],rng.uniform(.7,.85)),2600),-3,.004),(sp(wet[(k*2)%W],rng.uniform(.85,1.05)),-9,.018),(sp(cloth[k%5],1.1)[:int(.2*SR)],-14,.0)),5200,-6) for k in range(12)],-15.5)
    out('hitblunt',[lay((sp(fist[(k*3)%F],rng.uniform(.62,.78)),0),(sp(fist[(k+4)%F],1),-6,.002),(sp(wet[(k+3)%W],.8),-13,.02),(sp(chop[k%len(chop)],.8),-9,.004)) for k in range(8)],-15)
    out('stab',[lay((sp(knife[(k*2+1)%len(knife)],rng.uniform(.85,1)),0),(sp(wet[(k+1)%W],rng.uniform(.7,.85)),-6,.03),(lp(sp(fist[k%F],.7),1500),-6,.0)) for k in range(8)],-16)
@g
def bones():
    dry=[trim(L(i),-44) for i in (403642,403643,403644,403645,395423,257926)]+many((234235,174941,249811),gap=.12,mx=.35)[:10]; wet=[trim(dn(L(i)),-40) for i in (360942,361030,148972,159663,403646)]+many((370710,),gap=.35,mx=.6)[:5]; rip=[trim(L(i),-36) for i in (172623,172628,172625,172626,172627)]; chop=many((269484,18621,386223,386224),gap=.25,mx=.45)[:7]
    out('bone',[sp(dry[k%len(dry)],rng.uniform(.8,1)) for k in range(9)],-19)
    out('wet',[fade(sp(wet[k%len(wet)],rng.uniform(.8,1.05)),.002,.08) for k in range(9)],-21)
    out('sever',[lay((sp(chop[k%len(chop)],rng.uniform(.75,.9)),0),(sp(dry[(k*3)%len(dry)],rng.uniform(.72,.86)),-1,.012),(sp(rip[k%5],rng.uniform(.8,1))[:int(.4*SR)],-7,.03),(sp(wet[(k*2)%len(wet)],.8),-4,.07)) for k in range(8)],-14.5,b=.08)
    out('exec',[lay((sp(chop[(k+2)%len(chop)],.72),-2),(sp(wet[k%len(wet)],.68),0,.02),(sp(dry[(k*2+1)%len(dry)],.7),-3,.05),(sp(rip[(k+1)%5],.7)[:int(.5*SR)],-9,.08),(sp(wet[(k+2)%len(wet)],.75),-6,.24)) for k in range(6)],-14.5,b=.12)
@g
def steel():
    cl=[trim(L(i),-52) for i in (326800,326848,326838,326850,326782,326795,326851,326841,326802)]; kn=[trim(L(i),-60) for i in (118796,118799)]; bar=many((340493,434339),gap=.25,mx=.8)[:8]+[trim(L(i),-46) for i in (386214,386215,386196,386109,386114)]; plate=many((340494,),gap=.15,mx=.5)[:4]+[trim(L(i),-44) for i in (164573,164578,164581,386219,386130)]; ring=[trim(L(i),-60) for i in (386108,386129,386111)]
    links=[trim(L(i),-42) for i in (386213,386172,336580,336576,336577,336573,336579,336575)]+many((340576,),gap=.2,mx=.35)[:4]; fist=[trim(L(i),-32) for i in (209393,348243,416886,416890,416889)]; wood=[trim(L(i),-42) for i in (406276,406275,406272,406271,406270,406278,406277,406274)]
    out('clang',[lay((sp(cl[k%9],rng.uniform(.80,.95)),0),(sp(cl[(k*4+2)%9],rng.uniform(.62,.72)),-7,.006),(sp(bar[(k*3)%len(bar)],rng.uniform(.7,.85)),-8)) for k in range(12)],-16.5,b=.15)
    out('parry',[lay((sp(kn[k%2],rng.uniform(.82,.94)),0),(sp(cl[(k*2)%9],.9),-3,.002),(sp(ring[k%3],rng.uniform(.95,1.15))[:int(1.9*SR)],-9,.004)) for k in range(6)],-14.5,b=.6)
    out('hitarmor',[lay((sp(plate[k%len(plate)],rng.uniform(.72,.9)),0),(sp(bar[(k*2+1)%len(bar)],rng.uniform(.8,1)),-5,.002),(sp(fist[k%5],.7),-3,.003),(sp(links[k%len(links)],.85),-12,.03)) for k in range(12)],-15.5,b=.1)
    out('hitmail',[lay((sp(links[k%len(links)],rng.uniform(.75,.95)),0),(sp(links[(k+5)%len(links)],.7),-4,.02),(sp(fist[k%5],.75),-1,.001),(sp(cl[k%9],.7),-13)) for k in range(8)],-16,b=.08)
    out('shield',[lay((sp(wood[k%8],rng.uniform(.62,.8)),0),(sp(wood[(k*3+1)%8],.5),-3,.002),(sp(plate[k%len(plate)],.9),-11,.004),(sp(cl[k%9],.75),-17,.001)) for k in range(9)],-16,b=.08)
    out('guardbreak',[lay((sp(wood[k%8],.5),0),(sp(plate[k%len(plate)],.6),-2,.01),(sp(cl[k%9],.6),-4,.0),(sp(links[k],.7),-6,.08)) for k in range(4)],-14,b=.15)
    out('gear_plate',[sp(plate[k%len(plate)],rng.uniform(1.0,1.25))[:int(.16*SR)] if k%3==0 else sp(links[k%len(links)],rng.uniform(.8,1.05))[:int(.22*SR)] for k in range(12)],-30,b=.07)
    out('gear_mail',[sp(links[2+k%(len(links)-2)],rng.uniform(.85,1.1))[:int(.26*SR)] for k in range(10)],-31,b=.08)
    dr=[trim(L(394338),-46),*many((245204,),gap=.5,mx=1.0,drop=30)[:3],trim(L(351367),-40),trim(L(336586),-40)]; out('draw',[lay((sp(x,rng.uniform(.86,.98)),0),(links[k+2],-14,.02)) for k,x in enumerate(dr)],-21,b=.2)
    chk=[lay((sp(cl[k%9],rng.uniform(.95,1.1))[:int(.35*SR)],-2),(st,0,.001)) for k,st in enumerate(many((389692,),gap=.12,mx=.2)[:8])]; out('stonehit',chk,-19,b=.1)
@g
def wood():
    ax=[fade(trim(L(i),-46)[:int(.42*SR)],.001,.15) for i in (386223,386224)]+many((386222,320733,419928),gap=.3,mx=.5)[:9]; crk=[trim(L(i),-42) for i in (164472,354102,319231,183453,183451,144945,354095)]+many((109359,378292,183450,354099),gap=.25,mx=.7)[:8]; drop=[trim(L(i),-46) for i in (349263,349264,349265,349266,349268,349270,349272,349269,349271,349273)]
    out('chop',[lay((sp(ax[k%len(ax)],rng.uniform(.8,.95)),0),(sp(crk[k%len(crk)],1)[:int(.2*SR)],-13,.015)) for k in range(10)],-16,b=.1)
    out('woodbreak',[lay((sp(go(crk[(k*2)%len(crk)],-10),rng.uniform(.62,.8)),0),(sp(crk[(k*3+1)%len(crk)],.9),-4,.05),(sp(drop[k%10],rng.uniform(.75,.95)),-3,.16)) for k in range(8)],-15.5,b=.15)
    boughs=dn(L(354099)); split=dn(L(354104)); tim=dn(L(393342))
    out('treefall',[lay((sp(split,.6)[:int(3.2*SR)],-4),(sp(crk[k+1],.5),0,.9),(sp(crk[k+4],.55),-2,1.7),(sp(boughs,.7),-1,2.3),(sp(drop[k],.45),0,3.6),(sp(boughs,.55),-5,3.5)) for k in range(2)],-15,b=.8)
@g
def stones():
    dr=many((369981,),gap=.4,mx=1.2)[:8]; bk=many((204110,),gap=.12,mx=.5)[:6]; grit=[soft(x,16) for x in many((353799,398778,401346),gap=.1,mx=.25)[:10]]; deb=dn(L(132929)); vase=[trim(L(i),-48) for i in (194684,214336,321143)]
    out('crumble',[lay((sp(dr[k%len(dr)],rng.uniform(.55,.7)),0),(sp(dr[(k+3)%len(dr)],.7),-3,.12),(sp(bk[k%len(bk)],.7),-4,.07),(sp(bk[(k+2)%len(bk)],.8),-7,.32),*((sp(grit[(k*3+j)%len(grit)],rng.uniform(.8,1.3)),-9-1.4*j+rng.uniform(-3,2),.40+.13*j+rng.uniform(0,.09)) for j in range(7))) for k in range(6)],-15,b=.3)
    out('debris',[lay((sp(bk[k%len(bk)],1),0),(grit[k],-3,.08),(grit[(k+3)%10],-6,.2),(grit[(k+5)%10],-9,.33)) for k in range(6)],-25,b=.12)
    out('potbreak',[lay((sp(vase[k%3],rng.uniform(.8,.95))[:int(1.1*SR)],0),(sp(dr[k%len(dr)],1.1)[:int(.2*SR)],-8)) for k in range(5)],-18,b=.25)
@g
def ice():
    c=[trim(L(i),-46) for i in (262635,262634,406071,406073,406074,406076)]+many((342546,119452,177214,262632),gap=.2,mx=.7)[:9]; foot=many((405633,405632,263920,263931),gap=.12,mx=.4)[:8]; sing=L('yell-YellowstoneLakeSings'); si=cut(dn(bp(sing,120,6000)),gap=.8,mx=2.2,drop=18,tail=-30)[:6]
    out('icebreak',[lay((sp(c[k%len(c)],rng.uniform(.5,.66)),0),(sp(c[(k+4)%len(c)],.85),-3,.03),(sp(foot[k%len(foot)],.8),-6,.09),(sp(si[k%len(si)],.9),-8,.02)) for k in range(6)],-16,b=.35)
    out('freeze',[fade(lay((sp(foot[k],1.15),-4),(sp(foot[k+2],1.3),-2,.12),(sp(c[k+6],1.1),0,.26),(sp(foot[k+3],1.2),-5,.40),(sp(c[k+2],1.4),-7,.55),(si[k],-9,.1)),.02,.4) for k in range(3)],-20,b=.4)
    out('shatter',[lay((sp(c[k],.8),0),(sp(c[k+5],1.1),-2,.02),(sp(c[k+8],1.2),-5,.12),(sp(foot[k],1),-5,.18)) for k in range(4)],-16,b=.3)
    out('lakesong',[fade(x,.05,.6) for x in si],-26,.05,.6)
@g
def steps():
    sn=[y for i in (379212,262699,379207,187381,231852,420552) for y in best(cut(dn(L(i),12),gap=.22,mx=.42,rise=3.5,drop=20,tail=-26),5)]; thud=[trim(lp(L(i),700),-26) for i in (166509,345440,251788,422756)]
    out('step_snow',[fade(lay((sp(sn[(k*7)%len(sn)],rng.uniform(.86,1.04)),0),(sp(thud[k%4],rng.uniform(.9,1.1)),-9,.01)),.004,.1) for k in range(16)],-26,.004,.09)
    dt=[y for i in (353799,422854,223154,429802,431893) for y in best(cut(dn(L(i),10),gap=.22,mx=.32,rise=4,tail=-28),5)]; lf=[y for i in (422745,422739,319206,155920,362249,335176,421791 if False else 259697) for y in best(cut(dn(L(i),10),gap=.2,mx=.36,rise=3.5,tail=-26),3)]
    out('step_dirt',[lay((sp(dt[(k*3)%len(dt)],rng.uniform(.88,1.05)),0),(sp(thud[k%4],1),-8,.004)) for k in range(14)],-26,.002,.07)
    out('step_grass',[lay((sp(lf[(k*5)%len(lf)],rng.uniform(.9,1.08)),0),(sp(thud[k%4],1),-8,.004)) for k in range(14)],-27,.003,.08)
    gr=[y for i in (398778,401346,422758,422747,422743,419931) for y in best(cut(dn(L(i),10),gap=.2,mx=.34,rise=4,tail=-28),4)]; out('step_gravel',[lay((sp(gr[(k*5)%len(gr)],rng.uniform(.88,1.05)),0),(sp(thud[k%4],.95),-9,.004)) for k in range(14)],-26,.002,.07)
    st=[y for i in (429317,431902,422756,422762,138095,429314) for y in best(cut(dn(L(i),12),gap=.25,mx=.3,rise=5,tail=-34),4)]; out('step_stone',[lay((sp(st[(k*5)%len(st)],rng.uniform(.8,.95)),0),(soft(sp(gr[(k*3)%len(gr)],1.2),22),-13,.004)) for k in range(14)],-25.5,.001,.07)
    wd=[y for i in (405112,119914,94348 if False else 168258,275252) for y in best(cut(dn(L(i),12),gap=.25,mx=.34,rise=5,tail=-32),4)]; out('step_wood',[sp(wd[k%len(wd)],rng.uniform(.85,1)) for k in range(12)],-25.5,.001,.08)
    ic=many((405633,405632,405634,263920),gap=.12,mx=.3)[:9]; out('step_ice',[lay((sp(st[(k*3)%len(st)],.9),-2),(soft(sp(ic[k%len(ic)],1.1),10),-3,.004)) for k in range(10)],-26,.001,.08)
    wt=[y for i in (316579,391948,391949,404829,164595,406668) for y in best(cut(dn(L(i),10),gap=.3,mx=.6,rise=4,tail=-30),2)]; out('step_water',[fade(sp(wt[k%len(wt)],rng.uniform(.75,1))[:int(.55*SR)],.004,.2) for k in range(10)],-25,.004,.15)
@g
def body():
    fl=[y for i in (389170,431655,78966,389805) for y in best(cut(dn(L(i),12),gap=.15,mx=.35,rise=3.5,tail=-24),4)]; le=best(cut(dn(L(127555),14),gap=.15,mx=.45,rise=3.5,tail=-26),8); fall=[trim(L(i),-36) for i in (346692,389665,164585,345440,133282)]; links=[trim(L(i),-42) for i in (386213,336580,336576,336577,336573,336579,336575)]; plate=[trim(L(i),-40)[:int(.2*SR)] for i in (164573,164578,164581,386219)]; sn=[y for i in (379212,187381) for y in best(cut(dn(L(i),12),gap=.22,mx=.42,rise=3.5,drop=20,tail=-26),4)]
    out('gear_cloth',[fade(sp(fl[k%len(fl)],rng.uniform(.8,1)),.01,.09) for k in range(12)],-33,.01,.08); out('gear_leather',[fade(sp(le[k%len(le)],rng.uniform(.85,1.05)),.008,.09) for k in range(8)],-33,.008,.08)
    out('roll',[lay((sp(fl[k],.62),0),(sp(fall[k%5],.85),-2,.10),(sp(le[k%len(le)],.8),-6,.06),(sp(links[k],.9),-13,.16),(sp(sn[k],.7),-5,.22),(sp(fl[k+3],.7),-4,.30)) for k in range(6)],-22,.01,.12)
    out('jump',[lay((sp(fl[k],.75),0),(sp(sn[k],1.1),-4),(sp(links[k%7],1),-15,.03)) for k in range(5)],-26,.006,.1)
    out('land',[lay((sp(fall[k%5],.8),0),(sp(sn[k],.8),-5,.004),(sp(links[k%7],.8),-12,.015),(sp(fl[k],.7),-9,.03)) for k in range(6)],-20,.002,.12)
    out('bodyfall',[lay((sp(fall[k%5],.62),0),(sp(fall[(k+2)%5],.75),-3,.13),(sp(links[k%7],.72),-10,.05),(sp(plate[k%4],.7),-16,.14),(sp(fl[k],.6),-8,.02),(sp(sn[k%len(sn)],.7),-7,.1)) for k in range(8)],-18,.002,.15)
    out('throw',[lay((trim(dn(L(i),20),-30),0),(sp(fl[k],.9),-8)) for k,i in enumerate((60007,60009,59995,60005))],-25,.01,.08)
@g
def bows():
    rel=[trim(L(i),-44) for i in (394185,394178,394180)]; fly=[trim(dn(L(394181)),-30)]+best(cut(dn(L(394004)),gap=.25,mx=.45,tail=-28),4); le=best(cut(dn(L(127555),14),gap=.15,mx=.7,rise=3,tail=-24),5); wc=dn(L(104008),14); tg=cut(dn(L(249160)),gap=.4,mx=.6)[:2]; ax=many((411743,259559),gap=.2,mx=.3)[:5]
    out('bow',[lay((sp(rel[k%3],rng.uniform(.8,.96)),0),(sp(fly[k%len(fly)],.9),-9,.05),(sp(le[k%5],1.2)[:int(.1*SR)],-12)) for k in range(6)],-18.5,.001,.12)
    out('drawbow',[fade(lay((sp(le[k%5],.7),0),(sp(wc[int(k*.5*SR):int((k*.5+1.0)*SR)],.6),-7,.05),(sp(le[(k+2)%5],.62),-3,.42)),.05,.2) for k in range(4)],-28,.04,.2)
    out('arrowhit',[lay((sp(ax[k%5],1.15),0),(sp(rel[k%3],1.6)[:int(.12*SR)],-8,.004)) for k in range(5)],-18,.001,.06); out('flyby',[fade(x,.02,.1) for x in fly],-22,.02,.1)
@g
def horse():
    h=[y for i in (322448,197212,165532) for y in best(cut(L(i),gap=.07,mx=.22,rise=4,tail=-30),8)]; sh_=[y for i in (345656,362959) for y in best(cut(dn(L(i),12),gap=.12,mx=.3,rise=5,tail=-34),8)]; sn=[y for i in (379212,187381,262699) for y in best(cut(dn(L(i),12),gap=.22,mx=.34,rise=3.5,drop=20,tail=-26),4)]; gr=[soft(y,14) for i in (398778,401346) for y in best(cut(dn(L(i),10),gap=.2,mx=.3),4)]; th=[trim(lp(L(i),500),-26) for i in (166509,345440,346692)]
    out('hoof_dirt',[lay((sp(h[(k*5)%len(h)],rng.uniform(.75,.95)),0),(sp(th[k%3],1.1),-4),(sp(gr[k%8],.9),-11,.01)) for k in range(12)],-22,.001,.06); out('hoof_snow',[lay((sp(lp(h[(k*5)%len(h)],3000),rng.uniform(.65,.8)),0),(sp(th[k%3],1),-4),(sp(sn[k%12],rng.uniform(.75,.9)),-2,.006)) for k in range(12)],-23,.002,.08); out('hoof_stone',[lay((sp(sh_[(k*3)%len(sh_)],rng.uniform(.82,.98)),0),(sp(th[k%3],1.2),-7)) for k in range(12)],-20,.001,.07)
    out('snort',[L(397236,.38,.92),L(397236,1.8,2.4),sp(L(397236,.38,.92),.88),*[sp(x,.95) for x in best(cut(dn(L(400702)),gap=1,mx=1.4,rise=4,tail=-26),2)]],-21,.01,.2); out('neigh',[dn(L(149024,3.3,6.9),10),dn(L(347036,1.15,3.7),10),dn(bp(L(385947,4.95,7.1),250,9000),18)],-17,.02,.25); br=dn(L(275388)); out('horsebreath',[fade(br[int(a*SR):int((a+1.3)*SR)],.08,.3) for a in (.2,1.6,3.0)],-30,.08,.3)
def seg(i,W,**k): return [fade(dn(L(i,a,b),k.get('r',12)),.01,min(.12,(b-a)*.3)) for a,b in W]
@g
def voices():
    e1=cut(L(427972),gap=.5,mx=.6,tail=-36); e2=cut(L(218894),gap=.6,mx=.9,tail=-36); e3=cut(L(218895),gap=.6,mx=.8,tail=-36); e4=cut(dn(L(319104,0,8)),gap=.35,mx=.6,tail=-32); hurt=cut(L(256603),gap=1,mx=.8,tail=-34)+cut(L(128227),gap=.45,mx=.6,tail=-34)+[trim(L(i),-36) for i in (252231,221543)]+[L(399626,.45,1.0)]
    out('grunt',[sp(go(x),rng.uniform(.9,1.02)) for x in pick(e1[:9]+e4[:5],12)],-20,.004,.06); out('hurt',[sp(x,rng.uniform(.9,1.02)) for x in pick(hurt,13)],-19,.004,.08); out('p_effort',[sp(go(x),rng.uniform(.97,1.03)) for x in pick(e3[:8]+e2[2:6],11)],-23,.004,.06); out('p_hurt',[sp(x,rng.uniform(.97,1.03)) for x in pick(e2[:4]+hurt[3:9],9)],-20,.004,.08)
    D_=[L(396799,0,1.05),trim(L(345450),-34),L(178313,.95,2.85),L(243380,.25,2.3),L(243376,.3,2.9),L(249791,.38,1.6),L(257691,.55,2.35),trim(L(320247),-34),trim(L(416545),-34),trim(L(402861),-30),trim(L(221543),-34)]
    out('die',[lay((sp(x,rng.uniform(.88,.98)),0),(lp(sp(L(190580),.9),3000),-19,max(0,len(x)/SR*.5))) for x in D_],-18,.006,.3); out('p_die',[lay((sp(L(345450),.95),0),(sp(L(190580),.85),-14,.9)),lay((sp(L(243380,.25,2.3),.92),0),(L(190580),-15,1.1))],-18,.006,.4)
    pt=L(317478); pc=[(0,1.75),(2.5,4.6),(4.7,7.1)]; out('p_breath',[fade(pt[int(a*SR):int(b*SR)],.05,.2) for a,b in pc],-29,.05,.25)
    # the hollow ones: breath and throat, no words left in them
    z=seg(426229,[(.2,2.65),(3.05,5.4),(5.75,8.1)])+[trim(L(196718),-36),L(196723,0,3.45),trim(L(196721),-36),trim(L(396048),-34)]; q=cut(L(218893),gap=.8,mx=1.5,tail=-34); co=cut(dn(L(318079)),gap=.3,mx=.5,tail=-30)[:6]
    out('moan',[sp(x,rng.uniform(.74,.9)) for x in pick(z+q[:3],11)],-23,.05,.25); out('husk_hurt',[lay((sp(q[k%len(q)],rng.uniform(.75,.92))[:int(.8*SR)],0),(sp(co[k%6],.8),-7,.01)) for k in range(8)],-20,.004,.1); out('husk_grunt',[sp(go(x),rng.uniform(.8,.95)) for x in pick(q+co,10)],-21,.004,.08); out('husk_die',[lay((sp(q[k%len(q)],.7),-2),(sp(z[k%len(z)],.66)[:int(2.2*SR)],0,.15),(lp(sp(L(190580),.75),2600),-13,.7)) for k in range(6)],-20,.006,.5)
@g
def beasts():
    griz=seg('yell-YELLgrizzlyC20160626SM303143',[(9,11.6),(11.4,14),(25,28),(28,31.6),(47,50.8)],r=10); gv=dn(L('yell-YELLGrizzlyBearVocalizations20160520Android1',.9,3.5),10); bis=seg('yell-YELLMM8K2005914Bison',[(1.55,2.95),(5.5,6.35),(9.2,10)])+seg('yell-YELLMM8K2005918Bison',[(6.1,7.4),(9.6,10.9)]); li=seg(270383,[(1.2,2.15),(3.4,4.3)])+[trim(L(429124),-36),L(410343,.5,5.6)]
    rap=L(154637); r_=[rap[int(a*SR):int(b*SR)] for a,b in ((4.35,7.35),(0,2.15),(8.35,8.95),(9.05,9.7))]; dino=L(320345,2.85,5.7); br=L(326743,.3,1.85); ch=[L(208032,a,b) for a,b in ((1.62,3.25),(3.9,5.05),(5.3,6.5))]; dog=L(337167); dg=[fade(dog[int(a*SR):int(b*SR)],.02,.15) for a,b in ((3.05,5.1),(5.85,8.1),(9.2,11.2))]; pig=[trim(dn(L(i)),-32) for i in (233173,233171,233170,233172,233162,233148,233159)]; sq=[trim(dn(L(i)),-32) for i in (233151,233175,233176,233155,233152,365141)]; low=[trim(L(i),-36) for i in (366088,)]
    out('growl',[lay((sp(a,ra),0),(sp(b,rb),-5,.02)) for a,ra,b,rb in ((dg[0],.62,pig[0],.6),(r_[2],.7,pig[1],.62),(li[0],.85,pig[2],.55),(dg[1],.6,li[1],.8),(r_[3],.66,pig[4],.6),(r_[1],.72,dg[2],.55),(bis[1],.8,pig[3],.6),(gv,.8,dg[2],.6))],-20,.02,.2)
    out('beast_hurt',[lay((sp(sq[k%6],rng.uniform(.58,.72))[:int(1.0*SR)],0),(sp(pig[k%7],.55),-4,.01)) for k in range(8)],-18.5,.004,.15)
    out('beast_die',[lay((sp(sq[(k+3)%6],.55),0),(sp(li[k%3],.7),-3,.1),(sp(L(276577),.8)[int(1.7*SR):int(5.5*SR)],-5,.8)) for k in range(4)],-17,.006,.6)
    out('roar',[lay((sp(griz[k%5],rng.uniform(.74,.86)),0),(sp([dino,br,li[3],r_[0],dino][k],[.8,.7,.8,.7,.68][k]),-3,.04),(sp(bis[k],.6),-4,.0)) for k in range(5)],-14.5,.02,.5)
    out('boss_roar',[lay((sp(griz[a],.62),0),(sp(bis[b],.42),-1,.05),(sp(dino if k%2 else br,.55),-3,.02),(sp(li[3],.6),-5,.1),(sp(griz[(a+2)%5],.5),-6,.5)) for k,(a,b) in enumerate(((0,3),(2,0),(3,4),(4,1)))],-12.5,.03,.9)
    out('hound_growl',[sp(x,rng.uniform(.68,.8)) for x in dg+ch],-20,.02,.15); out('hound_bark',[lay((sp(x,rng.uniform(.62,.78)),0),(sp(pig[k],.6),-9)) for k,x in enumerate((go(L(270590,1.05,1.75),-8),ch[2],ch[1],trim(L(270590),-30)))],-16,.003,.12)
@g
def birds():
    cr=cut(L(182090),gap=.2,mx=.4,tail=-32)[:9]; ra=cut(dn(L('yell-RavenBlackSandBasin')),gap=.3,mx=.7,tail=-30)[:7]; k2=cut(dn(L(389609)),gap=.3,mx=.5,tail=-30)[:6]
    out('caw',[lay((sp(x[a],1),0),(sp(x[b],.98),-2,g1),(sp(x[c],1.01),-4,g1*2.1)) if m>1 else x[a] for x,a,b,c,g1,m in ((ra,0,1,2,.7,3),(ra,3,4,5,.9,3),(cr,0,1,2,.45,3),(k2,0,1,2,.6,3),(ra,2,0,1,.7,1),(cr,4,5,6,.5,3),(k2,3,4,1,.7,2),(ra,6,2,3,1.1,2))],-22,.006,.15)
    w=[trim(L(i),-36) for i in (330963,330964,330965,330966,330967,240469,240476)]; out('wings',[lay((w[k],0),(sp(w[(k+2)%7],.94),-2,.12),(sp(w[(k+4)%7],1.06),-4,.31),(sp(w[(k+5)%7],.9),-7,.6)) for k in range(4)],-21,.004,.4)
    out('owl',[dn(bp(L(398734),150,1600),20),sp(dn(bp(L(398734),150,1600),20),.9)],-28,.05,.4); wv=lambda f,a,b:dn(bp(L(f,a,b),180,3200),14)
    out('wolves',[wv('yell-YELLWolves20160111T20ms2',4,17),wv('yell-YELLWolves20160111T20ms2',17,30),wv('yell-YELLWolves20160111T20ms2',63,72.5),wv('yell-YELLWolves20160111T20ms2',74,83.5)],-27,.8,2); out('elk',[dn(bp(L('yell-ElkBugle1',2.4,6.2),200,6000),14),dn(bp(L('yell-ElkBugle2',0,8),200,6000),14)],-26,.3,1.2)
@g
def fires():
    ig=[lay((L(186932,1.05,3.9),-2),(L(423809),-9)),lay((L(386164,0,2.7),0),(L(398448),-6)),lay((L(244926,.2,3.0),0),(sp(L(186932,1.05,3.5),1.2),-6)),lay((sp(L(386163),.8)[:int(2.4*SR)],0),(L(423811),-8))]; out('ignite',ig,-18,.004,.8)
    sz=[go(L(405755,0,4)),go(L(405754,0,4)),go(sp(L(405753,0,4),.85))]; out('steam',[lay((x,0),(L(398077),-6)) for x in sz],-21,.01,.8); out('fizz',[trim(L(90143),-36)[:int(.7*SR)],go(L(405755,0,3))[:int(.6*SR)],L(237407,.2,1.0)],-26,.004,.3)
    z=L(396240); out('zap',[lay((go(z[int(a*SR):int((a+.5)*SR)],-10)[:int(.42*SR)],0),(sp(L(74892,1.28,1.6),1.4),-7)) for a in (.1,.5,1.6,2.2,3.0,3.6)],-19,.001,.12)
    out('thunder',[go(L(253953,0,13)),go(L(427417,1.2,14)),go(L(434126,1.8,15)),go(L(240792,0,6.9)),go(L(361772,10.5,24),-18)],-15,.01,4); out('thunder_far',[lp(L(17057,2.6,18),900),lp(L(361772,12,26),700),lp(L(434126,2.4,16),600),lp(sp(L(394071,0,16),.8),800)],-25,.8,5)
    out('bolt',[lay((L(186907,5.3,8.3),0),(z[int(.1*SR):int(.5*SR)],-8)),lay((L(74892,1.28,4.6),0),(z[int(2*SR):int(2.4*SR)],-9))],-13,.001,1.2)
    ex=[lay((L(388329,.05,4.2),0),(sp(L(186951),.7),-3)),lay((L(174281),-1),(sp(L(366088,0,4),.9),0),(L(186932,1.05,3.6),-7,.05)),lay((L(418970,0,4),0),(L(186932,1.1,3.9),-4,.04)),lay((L(132929,0,5),0),(sp(L(186951),.6),-2))]; out('boom',ex,-13,.001,1.2)
@g
def heavy():
    th=[trim(L(i),-38) for i in (346692,389665,164585)]; dr=many((369981,),gap=.4,mx=1.2)[:6]; bk=many((204110,),gap=.12,mx=.5)[:6]
    out('slam',[lay((sp(L(186951),rng.uniform(.62,.78)),0),(sp(th[k%3],.5),-2),(sp(dr[k%len(dr)],.5),-3,.01),(sp(bk[k%len(bk)],.8),-10,.12),(sp(bk[(k+2)%len(bk)],.9),-13,.3)) for k in range(6)],-14,.001,.4)
    out('break',[lay((sp(L(386215),.62),0),(sp(L(326838),.55),-3),(sp(L(403645),.55),-3,.01),(sp(L(186951),.8),-6)),lay((sp(L(386214),.58),0),(sp(L(326795),.52),-3),(sp(L(403643),.55),-3,.01),(sp(L(186951),.74),-6))],-14.5,.001,.5)
@g
def bells():
    b=[L(i) for i in (144493,144494,144495)]; out('bell',[lay((sp(b[0],.5)[:int(11*SR)],0),(sp(b[2],.375)[:int(9*SR)],-7,.01),(sp(L(270587,.8,5),.4),-14)),lay((sp(b[0],.54)[:int(11*SR)],0),(sp(b[1],.40)[:int(9*SR)],-7,.012),(sp(L(270587,.8,5),.42),-15))],-17,.001,4)
    import re; C=json.load(open(D+'/cc0.json')); T={v['title']:i for i,v in C.items() if v['uploader']=='Samulis'}; f=lambda k:next(L(i) for t,i in T.items() if k in t)
    ho=[lay((f('Sustain_F1_v5_2'),0),(sp(f('Sustain_G1_v4_1'),.891*1.004),-3,.06),(sp(f('Tuba3_sus_F1_v3'),.997),-2,.03),(sp(f('Sustain_F1_v5_2'),.5),-6,.1))]; hr=ho[0][:int(5.2*SR)]; n=int(3.2*SR); im=rng.standard_normal(n)*np.exp(-np.arange(n)/SR*1.7); im=lp(hp(im,120),2200); w=ss.fftconvolve(hr,im); w=nrm(w)*.55; o=np.zeros(len(w)); o[:len(hr)]=nrm(lp(hr,3200))*.8; out('horn',[o+w],-19,.12,2.5)
    out('whistle',[dn(bp(L(390313,6.2,6.95),900,4200),24)],-20,.03,.15)
@g
def spells(): # nothing electric: struck bronze, breath, ice, sparks
    bw=[L(i) for i in (389523,389522,417117,417116)]; gr=L(375548); gs=[L(i) for i in (375550,375551,375552)]; w=[L(398608,.05,.62),L(398608,1.3,1.9),L(398608,2.75,3.4)]; z=L(396240); tk=[trim(L(i),-40) for i in (406071,406074,262635)]
    out('cast',[lay((sp(w[k],.95),0),(sp(bw[k],1.5)[:int(1.5*SR)],-9,.10),(sp(tk[k],1.3),-9,.09),(gs[k][:int(1.3*SR)],-14,.05)) for k in range(3)],-20,.01,.7)
    out('charge',[lay((gr[int(1.1*SR):int(2.9*SR)],0),(sp(gr[int(1.4*SR):int(3*SR)],1.5),-8,.6),(L(242721,2,3.6),-8,.1))],-23,.1,.12); out('charged',[lay((sp(bw[2],1.26)[:int(1.5*SR)],0),(sp(tk[1],1.2),-6),(z[int(.1*SR):int(.3*SR)],-13))],-21,.001,.8)
    out('heal',[lay((L(398448),-4),(L(386385),-5,.08),(sp(bw[0],.75)[:int(3*SR)],-8,.12),(L(398944),-9,.55))],-22,.004,1.4); out('rest',[lay((L(386379),-3),(L(386162,0,3.5),-6,.05),(sp(L(144495),.5)[:int(6*SR)],-5,.25),(sp(bw[0],.5)[:int(5*SR)],-9,.4))],-21,.004,3)
    out('level',[lay((sp(bw[0],.667)[:int(4*SR)],0),(sp(bw[1],1.0)[:int(4*SR)],-6,.16),(sp(L(144495),.75)[:int(4*SR)],-7,.32),(gr[int(1.6*SR):int(6*SR)],-14))],-20,.004,2); out('vow',[lay((L(375533,.05,6.5),0),(sp(L(144493),.5)[:int(5*SR)],-6,.02),(gs[1],-14))],-19,.002,3)
    ch=L(398496); out('mote',[lay((sp(ch,r)[:int(1.1*SR)],0),(sp(tk[0],1.8),-16)) for r in (1.5,1.68,1.89,2.0,2.24)],-31,.001,.7); out('perfect',[lay((sp(gr[int(1.7*SR):int(3.1*SR)][::-1],1.6),-8),(sp(bw[1],.75)[:int(2*SR)],0,.02),(sp(w[1],.7),-4))],-20,.002,1.2)
    out('blink',[lay((sp(w[2],.8)[::-1],0),(L(389170),-8,.3),(sp(gs[0],.8)[:int(1.2*SR)],-13,.4)),lay((sp(w[0],.75)[::-1],0),(L(389170),-8,.35),(sp(gs[2],.8)[:int(1.2*SR)],-13,.42))],-20,.02,.6); out('comet',[lay((sp(L(244926,.2,3.4),.8),0),(sp(w[2],.35),-3,.2))],-19,.15,.5)
    sw=[trim(L(i),-46) for i in (326841,326800,326795)]; out('cleave',[lay((sp(w[k],.62),0),(L(186956),-5,.02),(sp(sw[k],.7),-13,.05),(sp(bw[k],.9)[:int(1.6*SR)],-15,.08)) for k in range(3)],-17,.01,.5)
@g
def things():
    cl=[trim(L(i),-42) for i in (386213,336580,336573)]; out('chest',[lay((L(371300,0,3.4),-3),(L(402465,.1,2.9),0,.1),(cl[0],-10,.05),(sp(L(346692),.8),-6,2.6)),lay((L(402464,.8,4.4),0),(cl[1],-9,.02),(L(386172),-8,.1))],-20,.004,.5)
    out('drop',[lay((sp(L(389665),.9)[:int(.5*SR)],0),(cl[k],-7,.02),(sp(L(127555,.5,1.0),.9),-9,.04)) for k in range(3)],-23,.002,.15); out('buy',[L(395824,.25,1.35),L(257347),L(364848)],-25,.002,.3); out('click',[sp(trim(L(i),-34),1.25)[:int(.12*SR)] for i in (137080,137082)],-30,.001,.05); out('lock',[lay((sp(trim(L(386406),-36),1.3)[:int(.12*SR)],0),(sp(cl[2],1.2)[:int(.1*SR)],-9))],-28,.001,.06)
    sp_=[L(i) for i in (406668,406664,406667,399577,404829)]; out('splash',[lay((go(trim(dn(x),-34)),0),(sp(trim(dn(sp_[(k+2)%5]),-34),.7),-5,.05)) for k,x in enumerate(sp_)],-18,.002,.5); out('eat',[fade(L(379343,1,2),.01,.1)],-26)
    cr=dn(L(104008),16); do=[L(398919,1.6,3.3),L(390124),L(394673,4.6,7)]; out('creak',[fade(sp(x,r),.08,.3) for x,r in ((do[0],.55),(do[1],.6),(do[2],.45),(cr,.5),(do[1],.48))],-30,.08,.4)
@g
def menus():
    c=[trim(L(i),-34) for i in (137080,137082)]; lk=trim(L(386406),-40); mt=L(389665); fl=L(398448); lo=L(144495)
    out('move',[soft(lp(sp(c[k%2],r),5200)[:int(.09*SR)],30,.012) for k,r in enumerate((.92,.98,1.05,1.0))],-37,.001,.04)
    out('ok',[lay((sp(lk,1.05)[:int(.5*SR)],0),(sp(mt,1.5)[:int(.7*SR)],-9,.02),(sp(c[0],.7),-4))],-25,.001,.3); out('back',[lay((lp(sp(lk,.78),3600)[:int(.4*SR)],0),(sp(c[1],.6),-2,.03))],-28,.001,.2)
    out('start',[lay((fl,-3),(sp(lo,.75)[:int(5*SR)],-2,.02),(sp(mt,.6)[:int(1.4*SR)],-9),(sp(L(386385),.8),-7,.1))],-19,.002,2.6)
if __name__=='__main__':
    for k in (sys.argv[1:] or list(G)): print('--',k); G[k]()
    json.dump(sorted(set(json.load(open(D+'/used.json')) if os.path.exists(D+'/used.json') and sys.argv[1:] else [])|set(USED)),open(D+'/used.json','w'))
