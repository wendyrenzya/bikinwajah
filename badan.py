# Badan chibi: baju, celana, sepatu, dan tangan, dari medan jarak yang sama dengan kepala
import math, numpy as np
from sdf import Grid, su, ss
pi=math.pi; A=np.array
def tubuh(jenis):     # jenis: ritsleting, hoodie, terusan, rompi
    hoodie=jenis in('ritsleting','hoodie'); out={}; g=Grid((-.6,-.36,.30),(.6,.42,1.36),.0075); gx,gy,gz=g.gx,g.gy,g.gz; sy=(1,.80,1)
    ls=[(s*.150,.01,1.085,.080) for s in(-1,1)]
    d=g.f([([(0,0,.70,.192),(0,0,.86,.182),(0,0,1.02,.176),(0,0,1.10,.125)],sy)],kin=.06)
    for s in(-1,1): d=su(d,g.f([[(s*.140,.01,1.075,.082),(s*.262,.012,.915,.080),(s*.352,-.010,.765,.076)]],kin=.04),.05)
    # kerutan
    for s in(-1,1):
        cr=[[(s*.215,-.075,.955,.006),(s*.265,-.085,.925,.012),(s*.315,-.060,.905,.005)],[(s*.225,-.065,.915,.005),(s*.285,-.082,.875,.011),(s*.325,-.055,.865,.004)],[(s*.095,-.150,1.03,.004),(s*.150,-.115,.985,.012),(s*.165,-.07,.94,.005)],[(s*.185,-.03,.80,.004),(s*.165,-.10,.745,.011),(s*.10,-.150,.725,.004)],[(s*.23,.085,.93,.005),(s*.28,.088,.90,.012),(s*.32,.07,.89,.005)]]
        d=ss(d,g.f(cr,k=.005),.035)
    if hoodie: d=np.maximum(d,gz-1.105).astype(np.float32)
    else: d=su(d,g.f([([(0,0,1.03,.150),(0,.015,1.125,.098),(0,.025,1.190,.080)],sy)],kin=.05),.05); d=np.maximum(d,gz-1.200).astype(np.float32)      # bahu landai sampai ke leher
    hem=np.maximum(g.f([([(0,0,.665,.176),(0,0,.70,.178)],sy)]),np.maximum(.640-gz,gz-.700)); badan_=d; d=np.maximum(d,.690-gz)
    vw=np.maximum(0,(gz-.985))*.62; V=np.maximum(abs(gx)-vw,gy+.02); V=np.maximum(V,.985-gz)
    if jenis=='ritsleting': d=ss(d,V.astype(np.float32),.012)
    out['kaos']=g.mesh(np.maximum(g.f([([(0,0,.75,.158),(0,0,1.02,.150),(0,0,1.10,.106),(0,.02,1.165,.092)],sy)],kin=.05),.72-gz))
    for s in(-1,1): d=np.maximum(d,-( (gx-s*.352)*(s*.51)+(gz-.765)*(-.86) )*-1-.012)     # potong ujung lengan
    bersih_=d
    # tudung: gulungan tebal mengelilingi leher dan kantong di punggung
    P=[]
    for t in np.linspace(-150,150,31): a=math.radians(t); f=abs(t)/150; P.append((math.sin(a)*(.150+.02*(1-f)),.030+math.cos(a)*(.150),1.180-.105*f**2.2,.062-.020*f**1.5))
    td=g.f([P],kin=.012); td=su(td,g.ell((0,.185,1.085),(.150,.085,.125)),.06); td=ss(td,g.ell((0,.10,1.235),(.105,.105,.07)),.035); td=ss(td,g.f([[(-.11,.262,1.13,.006),(0,.285,1.085,.012),(.11,.262,1.13,.006)]]),.02)
    kt=[]   # kantong depan
    for s in(-1,1): q=np.maximum(d-.012,np.maximum(np.maximum(.715-gz,gz-.865-.0),np.maximum(s*gx*-1+.022,s*gx-.150+np.maximum(0,gz-.765)*.75))); kt.append(np.maximum(q,gy))
    if jenis=='hoodie': kt=[np.maximum(d-.012,np.maximum(np.maximum(.715-gz,gz-.865),np.maximum(abs(gx)-.150+np.maximum(0,gz-.765)*.75,gy)))]*2      # satu kantong lebar
    if hoodie: out['hoodie']=g.mesh(su(d,np.minimum(kt[0],kt[1]).astype(np.float32),.006)); out['tudung']=g.mesh(td)
    if jenis=='hoodie':       # headset melingkar di leher
        hp=g.f([[(math.sin(t)*.215,.05+math.cos(t)*.185,1.150-.045*(1-math.cos(t))*.5,.018) for t in np.linspace(-2.25,2.25,24)]],kin=.01); B=[(s*.175,-.085,1.105) for s in(-1,1)]
        out['headset']=g.mesh(su(hp,np.minimum(*[g.ell(c,(.045,.050,.066)) for c in B]),.012)); out['cup']=g.mesh(np.minimum(*[g.ell((c[0]*1.17,c[1]-.012,c[2]),(.030,.038,.050)) for c in B]))
    if jenis in('terusan','rompi'):
        kr=g.f([[(s*.020,-.150,1.070,.020),(s*.072,-.125,1.105,.030),(s*.108,-.030,1.160,.031),(s*.080,.075,1.190,.030),(0,.105,1.195,.030)] for s in(-1,1)],kin=.02); out['kerah']=g.mesh(kr)
    if jenis=='terusan':
        rok=g.f([([(0,0,.80,.176),(0,0,.66,.215),(0,0,.44,.285)],sy)],kin=.10)+.0045*np.cos(np.arctan2(gy,gx)*14)*np.clip((.74-gz)/.25,0,1); rok=np.maximum(rok,np.maximum(.40-gz,gz-.84)); out['hoodie']=g.mesh(su(bersih_,rok.astype(np.float32),.03))
        out['ujungrok']=g.mesh(np.maximum(rok-.006,np.maximum(.398-gz,gz-.435)).astype(np.float32)); out['sabuk']=g.mesh(np.maximum(g.f([([(0,0,.78,.186),(0,0,.82,.184)],sy)]),np.maximum(.785-gz,gz-.822)).astype(np.float32))
        out['kancing']=g.mesh(np.minimum(np.minimum(g.ell((0,-.152,.985),(.014,.012,.014)),g.ell((0,-.156,.930),(.014,.012,.014))),g.ell((0,-.158,.875),(.014,.012,.014))))
    if jenis=='rompi':
        c=A((-.44,-.135,.70)); kt=lambda w,h,t,m,dy=0: np.maximum(np.maximum(abs(gx-c[0])-w,abs(gy-c[1]-dy)-t),abs(gz-c[2])-h)-m
        out['hp']=g.mesh(kt(.040,.080,.004,.008).astype(np.float32)); out['layar']=g.mesh(kt(.036,.074,.003,.002,-.012).astype(np.float32))
        out['kemeja']=g.mesh(bersih_); r=g.f([([(0,0,.69,.200),(0,0,.86,.192),(0,0,1.02,.186),(0,0,1.10,.150)],sy)],kin=.06); r=su(r,g.ell((0,-.05,.79),(.185,.150,.115)),.05)
        r=np.maximum(np.maximum(r,.655-gz),gz-1.10); r=ss(r,np.maximum(np.maximum(abs(gx)-np.maximum(0,gz-.93)*.62,gy+.02),.93-gz).astype(np.float32),.012)
        for s in(-1,1): r=ss(r,g.ell((s*.232,0,1.00),(.072,.20,.135)),.015)
        out['rompi']=g.mesh(r.astype(np.float32)); out['kancing']=g.mesh(np.minimum(np.minimum(g.ell((0,-.170,.885),(.013,.012,.013)),g.ell((0,-.190,.825),(.013,.012,.013))),g.ell((0,-.196,.765),(.013,.012,.013))))
    rib=.0014*np.cos(np.arctan2(gy,gx)*40); hem=np.maximum(hem+rib,np.maximum(.640-gz,gz-.700)); 
    if hoodie: out['hem']=g.mesh(hem.astype(np.float32))
    mg=[]
    for s in(-1,1):
        a0,a1=A((s*.342,-.007,.782)),A((s*.378,-.018,.722)); mg.append(np.maximum(g.f([[(*a0,.068),(*a1,.060)]]),((gx-a1[0])*(s*.51)+(gz-a1[2])*(-.86)-.0)))
    out['manset']=g.mesh(np.minimum(mg[0],mg[1]).astype(np.float32))
    if jenis=='terusan': del out['kaos']
    z=[[(0,-.158,.70,.0065),(0,-.152,.86,.0065),(0,-.148,.985,.0065)]]+[[(s*.004,-.148,.985,.006),(s*.045,-.118,1.065,.006),(s*.062,-.10,1.095,.006)] for s in(-1,1)]+[[(0,-.160,.968,.010),(0,-.166,.935,.007)]]+[[(s*.062,-.153,.850,.0045),(s*.118,-.124,.742,.0045)] for s in(-1,1)]
    if jenis=='ritsleting': out['ritsleting']=g.mesh(g.f(z))
    if hoodie: out['tali']=g.mesh(g.f([[(s*.070,-.135,1.085,.0085),(s*.078,-.158,1.03,.0085),(s*.074,-.166,.94+.02*s,.0085)] for s in(-1,1)])); out['ujung']=g.mesh(g.f([[(s*.074,-.166,.94+.02*s,.0125),(s*.073,-.167,.915+.02*s,.0125)] for s in(-1,1)]))
    # tangan
    h=Grid((-.54,-.17,.50),(.54,.13,.78),.0042); tg=[]
    for s in(-1,1):
        w=A((s*.386,-.020,.705)); u=A((s*.42,-.08,-.90)); u/=np.linalg.norm(u); fr=A((0,-1.,0)); fr-=u*fr.dot(u); fr/=np.linalg.norm(fr); si_=np.cross(u,fr)*1
        p=lambda a,b,c,r:(*(w+u*a+fr*b+si_*c),r)
        d1=h.f([[p(-.02,0,0,.038),p(.034,.004,0,.047),p(.060,.004,0,.043)]],kin=.03)
        jr=[[p(.074,b,.0,.0200),p(.112,b*1.10,-.006,.0190),p(.142+e,b*1.06,-.016,.0165)] for b,e in((.043,-.012),(.0145,.004),(-.0145,.002),(-.041,-.016))]
        d1=su(d1,h.f(jr,k=.002,kin=.01),.012); d1=su(d1,h.f([[p(.008,.036,0,.023),p(.046,.074,-.008,.0205),p(.084,.080,-.016,.0170)]],kin=.01),.016); tg.append(d1)
    out['tangan']=h.mesh(np.minimum(tg[0],tg[1]))
    # celana dan sepatu
    q=Grid((-.32,-.34,-.01),(.32,.26,.74),.0075); d=q.f([([(0,0,.66,.172),(0,0,.60,.168)],sy)],kin=.05)
    for s in(-1,1):
        d=su(d,q.f([[(s*.088,0,.56,.102),(s*.100,-.006,.36,.090),(s*.106,.010,.165,.084)]],kin=.05),.045)
        for zz,rr,am in((.205,.090,.016),(.150,.091,.017)): d=su(d,q.f([[(s*.106+math.cos(a)*.066,.010+math.sin(a)*.066,zz+.012*math.sin(a*2+s),am*1.35) for a in np.linspace(0,2*pi,18)]]),.022)
        d=ss(d,q.f([[(s*.03,-.095,.40,.004),(s*.10,-.108,.375,.010),(s*.165,-.075,.385,.004)],[(s*.045,-.09,.345,.004),(s*.11,-.100,.330,.009),(s*.17,-.06,.345,.004)],[(s*.02,-.125,.575,.004),(s*.07,-.120,.545,.011),(s*.14,-.085,.555,.004)]]),.03)
    if jenis=='terusan': d=q.f([[(s*.082,0,.50,.080),(s*.094,-.004,.34,.066),(s*.102,.008,.20,.058),(s*.106,.010,.12,.056)] for s in(-1,1)],k=.01,kin=.05)
    out['celana']=q.mesh(np.maximum(d,.112-q.gz).astype(np.float32))
    sp=[];so=[];uj=[];tl=[]
    for s in(-1,1):
        r=math.radians(s*9); T=lambda x,y,z,rr:(s*.108+x*math.cos(r)-y*math.sin(r)*-1*-1, y*math.cos(r)+x*math.sin(r)+.02,z,rr)
        up=q.f([[T(0,.062,.080,.066),T(0,-.02,.078,.070),T(0,-.125,.058,.069)]],kin=.05); up=su(up,q.f([[T(0,.05,.10,.062),T(0,.035,.118,.058)]]),.03); up=np.maximum(up,.022-q.gz); sp.append(up)
        so.append(np.maximum(q.f([([T(0,.062,.03,.078),T(0,-.02,.03,.074),T(0,-.128,.03,.080)],(1,1,1))],kin=.05),np.maximum(-q.gz+.0,q.gz-.040)))
        c=T(0,-.150,.040,0)[:3]; uj.append(np.maximum(up-.006,q.ell(c,(.090,.052,.062))))
        tl+= [[T(-.034,y,z,.0075),T(0,y-.006,z+.010,.0085),T(.034,y,z,.0075)] for y,z in((-.040,.156),(-.070,.146),(-.100,.134))]
    out['sepatu']=q.mesh(np.minimum(*sp).astype(np.float32)); out['sol']=q.mesh(np.minimum(*so).astype(np.float32)); out['ujungsepatu']=q.mesh(np.minimum(*uj).astype(np.float32)); out['talisepatu']=q.mesh(q.f(tl))
    return out
KASAR=dict(kaos=.85,hoodie=.85,tudung=.85,hem=.9,manset=.9,ritsleting=.5,tali=.8,ujung=.35,tangan=.55,celana=.85,sepatu=.7,sol=.6,ujungsepatu=.6,talisepatu=.7,headset=.4,cup=.4,kerah=.85,ujungrok=.9,sabuk=.85,kancing=.35,kemeja=.85,rompi=.95,cepol=.48,hp=.35,layar=.4,pita=.6,kacamata=.35)
# warna tiap potongan. 'tangan' mengikuti warna kulit
WARNA=dict(tangan='#ffdcc4',kaos='#f6f2ea',hoodie='#f07a24',tudung='#f07a24',hem='#c9571a',manset='#c9571a',ritsleting='#c4551a',tali='#fff6e6',ujung='#8a8f9c',celana='#2f3a5c',sepatu='#3a3f52',sol='#f7f3ec',ujungsepatu='#f7f3ec',talisepatu='#f7f3ec')
