# Lukisan wajah gaya anime dengan cairo: mata berlapis, alis, hidung, mulut, dan raut
import cairocffi as C, numpy as np
S=2048; X0,X1,Z0,Z1=-.45,.45,1.10,2.00; KULIT='#ffdcc4'
def h(c): return [int(c[i:i+2],16)/255 for i in(1,3,5)]
# gaya mata: W H setengah lebar dan tinggi, luar: tinggi sudut luar, puncak: letak puncak kelopak, iris: setengah lebar iris, tebal: tebal kelopak
MATA=dict(tenang=dict(W=.080,H=.066,luar=.22,puncak=-.10,iris=.60,tebal=.20,alis=.034),lembut=dict(W=.077,H=.080,luar=.16,puncak=-.05,iris=.66,tebal=.17,alis=.034),tajam=dict(W=.083,H=.055,luar=.42,puncak=-.22,iris=.54,tebal=.24,alis=.028))
# ciri wajah yang boleh berbeda antarkarakter. iris: tepi, utama, pantulan bawah, terang, pupil
BIASA=dict(gaya='lembut',iris=('#351a10','#8f5128','#c98443','#eab46c','#1d0d09'),alis='#28212c',kelopak='#241720',kulit=KULIT)
def alis(c,W,t,expr,gaya,M,warna='#28212c'):     # tebal di dalam, lancip ke luar. d: naik turunnya ujung dalam dan luar
    d,l=dict(tegas=(-.022,.010),cemas=(.016,-.014),senang=(.008,.004),sakit=(-.014,.002)).get(expr,(-.012,.010) if gaya=='tajam' else (0,0)); a=t+M['alis']; c.set_source_rgb(*h(warna)); c.new_path()
    c.move_to(-W*.80,a+.002+d); c.curve_to(-W*.2,a+.012+d*.5,W*.6,a+.012+l*.5,W*1.26,a-.010+l); c.curve_to(W*.6,a-.001+l*.5,-W*.1,a-.003+d*.5,-W*.78,a-.013+d); c.close_path(); c.fill()
# expr: '' biasa, senang (^ ^), tegas (alis turun), cemas (alis naik di dalam), kedip, sakit (> <). buka: mulut terbuka untuk bicara
def gambar(path,expr='',buka=False,ciri={}):
    I={**BIASA,**ciri}; gaya=I['gaya']; IR=I['iris']
    U=S/(X1-X0); yy,xx=np.mgrid[0:S,0:S].astype(np.float32); X=xx/U+X0; Z=Z1-yy/U
    b=np.ones((S,S,3),np.float32)*np.array(h(I['kulit']),np.float32)
    def campur(m,c): 
        nonlocal b; b=b*(1-m[...,None])+np.array(h(c),np.float32)*m[...,None]
    campur(.42*np.clip((.335-abs(X))/.05,0,1)*np.exp(-(((abs(X)-.205)/.060)**2+((Z-1.400)/.030)**2)**1.2),'#ff8f7c')      # rona pipi
    campur(.55*np.clip((1.275-Z)/.06,0,1)*np.clip((.26-abs(X))/.08,0,1),'#e59c86')                              # teduh di bawah dagu
    campur(.45*np.clip((Z-1.57)/.06,0,1)*np.clip((.30-abs(X))/.08,0,1),'#e59f88')                                            # teduh di bawah poni
    a=np.zeros((S,S,4),np.uint8); a[...,:3]=(b[...,::-1]*255).astype(np.uint8); a[...,3]=255
    buf=bytearray(a.tobytes()); sf=C.ImageSurface(C.FORMAT_ARGB32,S,S,data=buf,stride=S*4); c=C.Context(sf); c.scale(U,-U); c.translate(-X0,-Z1); c.set_line_cap(C.LINE_CAP_ROUND); c.set_line_join(C.LINE_JOIN_ROUND)
    M=MATA[gaya]; W,H,L,P,TB=M['W'],M['H'],M['luar'],M['puncak'],M['tebal']; ex,ez=.142,1.478; lash=h(I['kelopak'])
    for s in(-1,1):
        c.save(); c.translate(s*ex,ez); c.scale(s*W,H)     # satuan mata: x -1 sudut dalam, 1 sudut luar
        def atas(): c.curve_to(-.86,.62,P-.42,.94,P,.95); c.curve_to(P+.42,.96,.80,.80,1.0,L)                 # tepi bawah kelopak atas
        def bentuk(): c.new_path(); c.move_to(-.98,-.02); atas(); c.curve_to(.98,-.40,.72,-.84,.20,-.95); c.curve_to(-.40,-1.0,-.84,-.62,-.98,-.02); c.close_path()
        if expr in('kedip','senang','sakit'):
            c.restore(); c.save(); c.translate(s*ex,ez); c.scale(s,1); c.set_source_rgb(*lash); c.new_path()
            if expr=='sakit': c.set_line_width(.017); c.move_to(W*.80,H*.55); c.line_to(-W*.62,-H*.12); c.line_to(W*.80,-H*.70); c.stroke()
            else:
                k=1 if expr=='senang' else -1; z=-H*.40; c.move_to(-W*1.0,z); c.curve_to(-W*.5,z+k*H*(.95 if k>0 else .42),W*.5,z+k*H*(.95 if k>0 else .42),W*1.10,z+H*.02); c.curve_to(W*.5,z+k*H*(.62 if k>0 else .80),-W*.5,z+k*H*(.62 if k>0 else .80),-W*1.0,z); c.close_path(); c.fill()
            alis(c,W,H*(1+TB)*(.92 if expr!='sakit' else .98),expr,gaya,M,I['alis']); c.restore(); continue
        c.save(); bentuk(); c.clip(); c.set_source_rgb(*h('#fffaf6')); c.paint()
        # iris oval tinggi, seperlima atasnya tertutup kelopak, dasarnya menyentuh kelopak bawah
        r=M['iris']; c.save(); c.translate(.0,.13); c.scale(r,1.07); c.new_path(); c.arc(0,0,1,0,6.2832); c.set_source_rgb(*h(IR[0])); c.fill()
        c.new_path(); c.arc(0,0,.885,0,6.2832); c.clip(); c.set_source_rgb(*h(IR[1])); c.paint()
        c.new_path(); c.move_to(-1,-.18); c.curve_to(-.5,-.42,.5,-.42,1,-.18); c.line_to(1,-1.2); c.line_to(-1,-1.2); c.close_path(); c.set_source_rgb(*h(IR[2])); c.fill()     # pantulan bawah
        c.new_path(); c.move_to(-.55,-.60); c.curve_to(-.25,-.86,.25,-.86,.55,-.60); c.curve_to(.25,-1.02,-.25,-1.02,-.55,-.60); c.close_path(); c.set_source_rgb(*h(IR[3])); c.fill()
        c.save(); c.translate(0,-.02); c.scale(.40,.50); c.new_path(); c.arc(0,0,1,0,6.2832); c.restore(); c.set_source_rgb(*h(IR[4])); c.fill()                  # pupil
        c.new_path(); c.rectangle(-1,.26,2,1); c.set_source_rgba(*h(IR[4]),.62); c.fill(); c.restore()                                                                 # teduh kelopak di iris, tepi tegas
        c.new_path(); c.move_to(-1,.30); c.curve_to(-.5,.66,.4,.72,1.1,L-.16); c.line_to(1.2,1.2); c.line_to(-1.2,1.2); c.close_path(); c.set_source_rgba(*h('#8d6f86'),.38); c.fill()     # teduh di putih mata
        c.restore()
        # kilau: sisi yang sama pada kedua mata
        q=W/H
        c.save(); c.scale(s,1); c.save(); c.translate(-r*.42,.40); c.rotate(.3); c.scale(.20,.20*q*1.25); c.new_path(); c.arc(0,0,1,0,6.2832); c.restore(); c.set_source_rgb(1,1,1); c.fill()
        c.save(); c.translate(r*.42,-.42); c.scale(.085,.085*q); c.new_path(); c.arc(0,0,1,0,6.2832); c.restore(); c.set_source_rgba(1,1,1,.9); c.fill(); c.restore()
        # kelopak atas: satu garis tebal, menebal ke sudut luar, tanpa bulu lentik
        c.set_source_rgb(*lash); c.new_path(); c.move_to(-1.03,-.06); atas(); c.line_to(1.17,L-.16); c.curve_to(1.13,L+.22,.98,.88+TB*.5,P+.52,1.0+TB); c.curve_to(P+.2,1.02+TB,P-.4,.98+TB*.8,-1.03,-.06); c.close_path(); c.fill()
        if I.get('lentik'):      # karakter perempuan: dua ujung bulu pendek di sudut luar, tidak lebih
            for x0,y0,x1,y1 in((1.06,L+.10,1.42,L+.34),(1.10,L-.10,1.40,L+.02)): c.new_path(); c.move_to(x0-.12,y0+.10); c.curve_to(x0+.10,y0+.10,x1-.08,y1-.06,x1,y1); c.curve_to(x1-.12,y1-.20,x0+.10,y0-.14,x0-.10,y0-.14); c.close_path(); c.fill()
        # kelopak bawah: garis tipis pendek, terputus dari sudut dalam
        c.new_path(); c.move_to(.90,-.50); c.curve_to(.72,-.86,.40,-1.0,-.05,-1.04); c.curve_to(.40,-.95,.68,-.78,.84,-.46); c.close_path(); c.fill()
        c.restore()
        c.save(); c.translate(s*ex,ez); c.scale(s,1); t=H*(1+TB)
        c.set_source_rgba(*h('#a9604c'),.8); c.set_line_width(.0032); c.new_path(); c.move_to(-W*.45,t+.010); c.curve_to(0,t+.018,W*.55,t+.015,W*.98,t*.66+.010); c.stroke()      # lipatan kelopak
        alis(c,W,t,expr,gaya,M,I['alis']); c.restore()
    c.set_source_rgba(*h('#d9806a'),.85); c.set_line_width(.006); c.new_path(); c.move_to(-.004,1.414); c.curve_to(.002,1.411,.007,1.413,.010,1.417); c.stroke()
    if I.get('keriput'):
        c.set_source_rgba(*h('#a9604c'),.75); c.set_line_width(.0055)
        for z,w in((1.690,.105),(1.722,.125)): c.new_path(); c.move_to(-w,z); c.curve_to(-w*.4,z+.013,w*.4,z+.013,w,z); c.stroke()
        for s in(-1,1):
            c.new_path(); c.move_to(s*.050,1.405); c.curve_to(s*.080,1.392,s*.094,1.365,s*.086,1.330); c.stroke()                      # garis senyum
            c.new_path(); c.move_to(s*.095,1.378); c.curve_to(s*.125,1.366,s*.165,1.366,s*.195,1.384); c.stroke()                   # kantung mata
            for d in(.022,-.012): c.new_path(); c.move_to(s*.243,ez+d); c.line_to(s*.268,ez+d*2.2); c.stroke()
    mx=1.352; bibir=h('#8a3b34')
    if buka:
        w,a,b=(.046,.006,.046) if expr=='senang' else (.026,.012,.026); c.new_path(); c.move_to(-w,mx); c.curve_to(-w*.5,mx+a*(-.6 if expr=='senang' else 1),w*.5,mx+a*(-.6 if expr=='senang' else 1),w,mx); c.curve_to(w*.9,mx-b*1.15,-w*.9,mx-b*1.15,-w,mx); c.close_path()
        c.set_source_rgb(*h('#7d2f2c')); c.fill_preserve(); c.save(); c.clip(); c.save(); c.translate(0,mx-b*.95); c.scale(w*.72,b*.42); c.new_path(); c.arc(0,0,1,0,6.2832); c.restore(); c.set_source_rgb(*h('#ef8d80')); c.fill(); c.restore()
    else:
        c.set_source_rgb(*bibir); c.set_line_width(.0062); c.new_path()
        if expr=='senang': c.move_to(-.046,mx+.008); c.curve_to(-.024,mx-.016,.024,mx-.016,.048,mx+.010)
        elif expr=='tegas': c.move_to(-.028,mx-.004); c.line_to(.030,mx-.002)
        elif expr in('cemas','sakit'): c.move_to(-.028,mx-.010); c.curve_to(-.012,mx+.004,.012,mx+.004,.030,mx-.010)
        else: c.move_to(-.034,mx+.001); c.curve_to(-.018,mx-.012,.018,mx-.012,.036,mx+.004)
        c.stroke(); c.set_source_rgba(*h('#e08a78'),.6); c.set_line_width(.005); c.new_path(); c.move_to(-.010,mx-.025); c.line_to(.010,mx-.025); c.stroke()
    if I.get('kumis'):
        c.set_source_rgb(*h(I['kumis']))
        for s in(-1,1): c.new_path(); c.move_to(0,1.388); c.curve_to(s*.030,1.402,s*.070,1.390,s*.098,1.345); c.curve_to(s*.070,1.356,s*.035,1.358,0,1.366); c.close_path(); c.fill()
    sf.flush(); import cv2; a=np.frombuffer(buf,np.uint8).reshape(S,S,4); cv2.imwrite(path,a[...,:3])
