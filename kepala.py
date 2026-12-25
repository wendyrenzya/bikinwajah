# Bentuk kepala (medan jarak) dan rambut dari gumpal pipih meruncing, dirender dengan Blender (bpy)
import math, numpy as np, bpy
from sdf import Grid, su, ss
pi=math.pi; A=np.array; rg=np.random.default_rng(5); ROOT=None
def hexc(h): h=h.lstrip('#'); return [int(h[i:i+2],16)/255 for i in(0,2,4)]
def lin(h): return [((c/12.92) if c<=.04045 else ((c+.055)/1.055)**2.4) for c in hexc(h)]
def mat(n,col,rough=.62,tex=None,sss=0,sheen=0,glow=0):
    m=bpy.data.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*lin(col),1); b.inputs['Roughness'].default_value=rough
    b.inputs['Specular IOR Level'].default_value=.3; b.inputs['Sheen Weight'].default_value=sheen
    if sss: b.inputs['Subsurface Weight'].default_value=sss; b.inputs['Subsurface Radius'].default_value=(.06,.025,.015); b.inputs['Subsurface Scale'].default_value=1
    if glow: b.inputs['Emission Color'].default_value=(*lin(col),1); b.inputs['Emission Strength'].default_value=glow
    if tex:
        t=m.node_tree.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(tex); m.node_tree.links.new(t.outputs[0],b.inputs[0])
    return m
def stage(w,h,cx,cz,dist,spp=40,polos=True,lensa=85,atas=.09):
    # polos: latar transparan untuk sprite; selain itu lantai dan dinding krem
    sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=spp
    sc.cycles.use_denoising=True; sc.cycles.denoiser='OPENIMAGEDENOISE'
    sc.view_settings.view_transform='Standard'; sc.render.resolution_x=w; sc.render.resolution_y=h; sc.render.film_transparent=polos
    wd=bpy.data.worlds.new('w'); sc.world=wd; wd.use_nodes=True; bg=wd.node_tree.nodes['Background']; bg.inputs[0].default_value=(.93,.80,.74,1); bg.inputs[1].default_value=.75
    from mathutils import Vector
    def L(loc,e,size,col):
        l=bpy.data.lights.new('l','AREA'); l.energy=e; l.size=size; l.color=col; o=bpy.data.objects.new('l',l); bpy.context.collection.objects.link(o); o.location=loc
        o.rotation_euler=(Vector((cx,0,1.1))-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    L((cx-3,-4,4.5),190,2.2,(1,.95,.88)); L((cx+4,-3,2),60,3,(.85,.9,1)); L((cx+1.5,4,4),130,2,(1,.85,.75))
    if not polos: bpy.ops.mesh.primitive_plane_add(size=60); bpy.context.object.data.materials.append(mat('fl','#f6e6da',.9))
    cam=bpy.data.cameras.new('c'); cam.lens=lensa; o=bpy.data.objects.new('c',cam); bpy.context.collection.objects.link(o)
    o.location=(cx,-dist,cz+dist*atas); o.rotation_euler=(Vector((cx,0,cz))-o.location).to_track_quat('-Z','Y').to_euler(); sc.camera=o
def render(out):
    bpy.context.scene.render.filepath=out; bpy.ops.render.render(write_still=True)
def tambah(n,v,f,m,it=3,col=None):
    me=bpy.data.meshes.new(n); me.from_pydata(np.asarray(v).tolist(),[],f if isinstance(f,list) else f.tolist()); me.update(); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); me.materials.append(m)
    if col is not None:
        a=me.color_attributes.new('col','FLOAT_COLOR','POINT'); a.data.foreach_set('color',np.concatenate([col,np.ones((len(col),1))],1).astype(np.float32).ravel())
    o=bpy.data.objects.new(n,me); bpy.context.collection.objects.link(o); o.parent=ROOT
    if it: s=o.modifiers.new('s','SMOOTH'); s.iterations=it
    return o
def cat(c): return A([ (lambda v: v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4)(int(c[i:i+2],16)/255) for i in(1,3,5)])
def matcol(n,rough=.5,sheen=0):
    m=mat(n,'#ffffff',rough,sheen=sheen); b=m.node_tree.nodes['Principled BSDF']; a=m.node_tree.nodes.new('ShaderNodeVertexColor'); a.layer_name='col'; m.node_tree.links.new(a.outputs[0],b.inputs['Base Color']); return m
def chaikin(P,n=3):
    P=A(P,float)
    for _ in range(n): Q=[P[0]]; [Q.extend([.75*a+.25*b,.25*a+.75*b]) for a,b in zip(P[:-1],P[1:])]; Q.append(P[-1]); P=A(Q)
    return P
def resam(P,n):
    d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; t=np.linspace(0,d[-1],n); return np.stack([np.interp(t,d,P[:,i]) for i in range(P.shape[1])],1)
def kepala(tahap=4):     # tahap 1 sampai 4, lihat README
    g=Grid((-.5,-.5,1.05),(.5,.55,2.1),.0075)
    d=g.ell((0,.035,1.645),(.335,.352,.325)); d=su(d,g.ell((0,-.045,1.475),(.250,.262,.215)),.15)     # 1: batok dan rahang
    if tahap>=2:      # dagu dan pipi
        d=su(d,g.ell((0,-.158,1.300),(.062,.080,.055)),.13)
        for s in(-1,1): d=su(d,g.ell((s*.142,-.185,1.420),(.098,.095,.080)),.09)
    if tahap>=3:      # cekungan di antara mata, hidung, bibir
        d=ss(d,g.ell((0,-.392,1.520),(.17,.078,.050)),.05)
        d=su(d,g.ell((0,-.312,1.440),(.026,.036,.024)),.050)
        d=ss(d,g.ell((0,-.345,1.385),(.05,.030,.014)),.030); d=su(d,g.ell((0,-.286,1.352),(.045,.022,.016)),.035); d=ss(d,g.ell((0,-.330,1.318),(.06,.030,.013)),.035)
    if tahap>=4:      # leher dan telinga
        d=su(d,g.f([[(0,.035,1.12,.070),(0,.03,1.34,.074)]]),.05)
        for s in(-1,1): e=g.ell((s*.338,.045,1.50),(.030,.062,.082)); e=ss(e,g.ell((s*.372,.022,1.505),(.026,.036,.052)),.015); d=su(d,e,.02)
    return g.mesh(d)
CP=A((0,.045,1.66)); RR=A((.352,.372,.375))
def batok(az,th,l):
    a,t=math.radians(az),math.radians(th); q=A((math.sin(t)*math.sin(a),-math.sin(t)*math.cos(a),math.cos(t)))
    r=RR.copy(); p=CP+q*r+q*l
    if th>95: p[0]*=1-.0022*(th-95); p[1]=CP[1]+(p[1]-CP[1])*(1-.0030*(th-95))
    return p
V_,F_,C_=[],[],[]
WR=[None]*4; RINCI=[26,12]     # ruas sepanjang dan sekeliling tiap gumpal rambut
def gumpal(titik,W,T,gelap=0.,runcing=1.0,awal=.45):
    n,m=RINCI; P=resam(chaikin([batok(*t) if len(t)==3 else t for t in titik]),n); b=sum(map(len,V_)); V=[];Co=[]
    tg=np.gradient(P,axis=0); tg/=np.linalg.norm(tg,axis=1)[:,None]
    for i in range(n):
        t=i/(n-1); N=P[i]-CP; N=N/np.linalg.norm(N); N=N-tg[i]*N.dot(tg[i]); N/=np.linalg.norm(N); B=np.cross(tg[i],N)
        s=(awal+(1-awal)*math.sin(min(1,t/.42)*pi/2)) if t<.42 else max(0,math.cos((t-.42)/.58*pi/2))**(.8*runcing)
        w=W*max(s,.004); h=T*max(s,.004)**.85
        for j in range(m):
            a=2*pi*j/m; x=math.cos(a); y=math.sin(a); y=np.sign(y)*abs(y)**1.15; k=1-.16*math.exp(-(x/.16)**2) if y>0 else 1   # alur tipis di tengah
            V.append(P[i]+B*w*x*(1-.12*(y>0))+N*h*y*k)
            z=V[-1][2]; kil=math.exp(-((z-1.80-.03*math.sin(6*V[-1][0]))/.030)**2)*(y>.25)*max(0,1-abs(x)*1.15)+.55*math.exp(-((z-1.735)/.012)**2)*(y>.4)*max(0,1-abs(x)*1.5)
            dasar=cat(WR[0])*(1-t)**.6+cat(WR[1])*(1-(1-t)**.6); Co.append((dasar*(1-gelap))*(1-kil)+cat(WR[2])*kil)
    F=[(b+i*m+j,b+i*m+(j+1)%m,b+(i+1)*m+(j+1)%m,b+(i+1)*m+j) for i in range(n-1) for j in range(m)]
    c0=len(V); V+=[P[0],P[-1]]; Co+=[Co[0],Co[-1]]; F+=[(b+(j+1)%m,b+j,b+c0,b+c0) for j in range(m)]+[(b+(n-1)*m+j,b+(n-1)*m+(j+1)%m,b+c0+1,b+c0+1) for j in range(m)]
    V_.append(A(V)); C_.append(A(Co)); F_.extend([f if f[2]!=f[3] else f[:3] for f in F])
U=(1.30,.62,1.05,.48)      # irama lebar: besar, sedang, besar, kecil
J=lambda a:rg.uniform(-a,a)
def pendek():              # rambut pendek: tengkuk, belakang bertingkat, samping, cambang
    # tengkuk
    for n,az in enumerate(range(120,241,20)): j=J(4); gumpal([(az+j,50,.0),(az+j,92,.022),(180+(az-180)*.86,124,.012),(180+(az-180)*.72+(6 if n%2 else -5),149+J(4)+4*(n%2),.026)],.070*(1.15 if n%2 else .8),.028,.35,runcing=.9)
    # belakang, tiga lapis bertingkat. Ujung berselang-seling saling mendekat dan menjauh
    for n,az in enumerate(range(92,269,22)): j=J(4); gumpal([(az*.6+72,14,.01),(az+j,55,.044),(az+j,95,.046),(az+j+(9 if n%2 else -8),131+J(5),.060)],.080*(1.15,.8)[n%2],.034,.14)
    for n,az in enumerate(range(80,281,25)): j=J(4); k=U[n%4]; gumpal([(az*.5+90,8,.022),(az+j,40,.066),(az+j,75,.066+.012*(k<.7)),(az+j+(12 if n%3 else -14),106+8*(k>1)+J(3),.084)],.084*k,.036*min(1,k+.2),.04)
    for n,az in enumerate((100,142,170,214,252)): k=(1.0,.5,1.35,.6,1.1)[n]; gumpal([(az*.4+108,6,.035),(az,30,.086),(az+3,56,.090),(az+(14,-10,16,-12,10)[n],86-6*(k<.7),.100)],.078*k,.032)
    # samping dan cambang
    for s in(-1,1):
        gumpal([(s*44,20,.02),(s*78,56,.044),(s*82,90,.030),(s*68,114,.016)],.060,.028,.12,runcing=.9); gumpal([(s*62,18,.02),(s*94,52,.054),(s*103,90,.050),(s*99,108,.044)],.076,.032,.04)
        gumpal([(s*34,22,.03),(s*66,56,.056),(s*73,88,.044),(s*58,117,.020)],.036,.022); gumpal([(s*70,14,.03),(s*108,46,.080),(s*114,76,.080),(s*106,102,.074)],.066,.030)
def poni_runcing():
    # alas poni: beberapa gumpal lebar yang menutup dahi
    for az0,az1,th1,w in((28,22,97,.066),(26,2,102,.074),(24,-20,103,.074),(18,-42,103,.070),(-2,-58,103,.066),(-30,-76,108,.064),(40,46,99,.066),(56,63,106,.064),(66,79,112,.058)): gumpal([(az0,12,.012),((az0+az1)/2+5,40,.048),(az1+7,72,.050),(az1-2,th1,.030)],w,.028,.08)
    # poni utama: tiga besar, dua sedang, lalu helai kecil yang memecah irama
    for az0,az1,th1,w in((27,-7,101,.094),(24,-31,97,.086),(30,14,94,.070),(10,-52,104,.066),(-8,-68,99,.058)): gumpal([(az0,16,.036),((az0+az1)/2+8,40,.080),(az1+13,68,.086),(az1-7,th1,.056)],w,.033)
    gumpal([(44,14,.036),(50,40,.082),(52,66,.084),(64,96,.056)],.080,.032); gumpal([(38,16,.04),(40,42,.086),(39,66,.088),(45,90,.062)],.046,.026); gumpal([(70,10,.03),(74,38,.082),(80,66,.082),(88,98,.062)],.056,.028)
    for az0,az1,th1,w,l in((29,3,108,.026,.066),(22,-21,109,.030,.070),(16,-43,110,.026,.066),(31,25,103,.024,.066),(-4,-60,111,.024,.06)): gumpal([(az0,22,.05),((az0+az1)/2+6,44,.092),(az1+7,72,.092),(az1-3,th1,l*.75)],w,.018,runcing=.9)
    # jambul kecil
    gumpal([(170,8,.03),(120,5,.075),(40,14,.108),(5,28,.112)],.030,.016,0,runcing=1.2); gumpal([(190,10,.03),(215,12,.070),(230,24,.100),(238,36,.108)],.028,.015,0,runcing=1.2)
def bob():                 # sebahu dagu, ujung melengkung ke dalam
    for n,az in enumerate(range(108,253,24)): j=J(3); gumpal([(az,20,.012),(az+j,62,.050),(az+j,108,.070),(180+(az-180)*.93,142,.060)],.094*(1.1 if n%2 else .85),.036,.16,runcing=.62)
    for n,az in enumerate(range(98,263,27)): j=J(3); k=U[n%4]; gumpal([(az*.5+90,8,.022),(az+j,42,.072),(az+j,88,.092),(180+(az-180)*.95,130+6*(n%2),.082)],.082*min(k,1.1),.034,.04,runcing=.7)
    for s in(-1,1):
        for a,b,w,t,l in((70,80,.072,134,.040),(84,92,.080,138,.050),(96,104,.076,140,.052),(62,71,.040,126,.050)): gumpal([(s*34,16,.022),(s*a,50,.064),(s*b,92,.074),(s*b*.95,t,l)],w,.032,.05*(a>80),runcing=.68)
def poni_rata():           # poni lurus lembut sampai alis
    for a0,a1,w in((-6,-52,.074),(-4,-33,.080),(-2,-13,.078),(2,8,.080),(4,28,.080),(6,48,.074),(-12,-68,.062),(12,64,.064)): gumpal([(a0,12,.02),((a0+a1)/2,38,.072),(a1,66,.080),(a1*.97,95,.048)],w,.032,.03,runcing=.5)
    for a,t in((-43,98),(-23,99),(-3,100),(18,99),(38,98)): gumpal([(a*.3,22,.04),(a*.8,46,.088),(a,72,.090),(a,t,.054)],.034,.019,runcing=.7)
def topi(jenis):     # alas rambut di bawah gumpalan
    g=Grid((-.5,-.5,1.2),(.5,.55,2.12),.010); d=g.ell(tuple(CP),tuple(RR+.010)); d=ss(d,g.ell((0,-.36,1.50),(.32,.34,.33)),.03); d=np.maximum(d,1.475-g.gz+np.maximum(0,-(g.gy-.10))*1.1); 
    if jenis=='botak': d=np.maximum(d,g.gz-1.80+np.maximum(0,-g.gy)*.6)
    return g.mesh(d.astype(np.float32))
