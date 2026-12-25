# Render tiap langkah ke folder hasil/. Pakai: python langkah.py [nama_langkah ...]
import sys, os, math
import numpy as np, bpy
import kepala as K, wajah, badan
OUT = 'hasil'; os.makedirs(OUT, exist_ok=True)

def kosong():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    K.ROOT = bpy.data.objects.new('akar', None); bpy.context.collection.objects.link(K.ROOT)

def pasang_kepala(tahap=4, tekstur=None):     # tanpa tekstur: warna tanah liat supaya bentuknya terbaca
    v, f = K.kepala(tahap)
    m = K.mat('kulit', '#ffffff' if tekstur else '#a8958a', .55, tekstur, sss=.06)
    o = K.tambah('kepala', v, f, m, 4)
    if not tekstur: return
    # UV dihitung SETELAH mesh dihaluskan, kalau tidak muncul garis bergerigi di depan telinga
    o.data = me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear()
    v = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3)
    uv = me.uv_layers.new(name='uv'); vi = np.empty(len(me.loops), int); me.loops.foreach_get('vertex_index', vi)
    q = np.stack([(v[vi, 0] - wajah.X0) / (wajah.X1 - wajah.X0), (v[vi, 2] - wajah.Z0) / (wajah.Z1 - wajah.Z0)], 1)
    belakang = np.repeat(v[vi, 1].reshape(-1, 3).mean(1) > -.03, 3)     # sisi belakang cukup warna kulit
    q[belakang] = [(.40 - wajah.X0) / (wajah.X1 - wajah.X0), .42]; uv.data.foreach_set('uv', q.ravel())

def pasang_rambut(model, warna=('#1d1a26', '#3b3550', '#8d93c4', '#231f2e')):
    K.rg = np.random.default_rng(5); K.V_.clear(); K.F_.clear(); K.C_.clear(); K.WR[:3] = warna[:3]
    for f in model: f()
    v, f = K.topi(''); K.tambah('alas', v, f, K.mat('alas', warna[3], .6), 4)
    K.tambah('rambut', np.concatenate(K.V_), list(K.F_), K.matcol('rambut', .48), 0, np.concatenate(K.C_))

def pasang_badan(polos=False):
    for k, (v, f) in badan.tubuh('ritsleting').items():
        r = badan.KASAR[k]
        K.tambah(k, v, f, K.mat(k, '#a8958a' if polos else badan.WARNA[k], r, sheen=.12 if r > .8 else 0), {'tangan': 2, 'ritsleting': 2, 'tali': 2, 'hem': 1}.get(k, 4))

def foto(nama, sudut=22, tahap=4, muka=None, rambut=None, utuh=False, **ciri):
    kosong(); tekstur = None
    if muka is not None:
        tekstur = os.path.abspath(f'{OUT}/_tekstur.png'); wajah.gambar(tekstur, muka, False, ciri)
    pasang_kepala(tahap, tekstur)
    if rambut: pasang_rambut(rambut)
    if utuh: pasang_badan(muka is None)
    K.ROOT.rotation_euler.z = math.radians(sudut)
    if utuh: K.stage(600, 900, 0, 1.04, 6.3, 24, False, 95)     # seluruh badan
    else: K.stage(600, 600, 0, 1.60, 4.2, 24, False, 110)
    K.render(os.path.abspath(f'{OUT}/{nama}.png')); print('jadi', nama)

PENDEK = (K.pendek, K.poni_runcing); BOB = (K.bob, K.poni_rata)
LANGKAH = {f'bentuk{t}': dict(tahap=t) for t in (1, 2, 3, 4)}
LANGKAH.update({'profil': dict(sudut=90), 'wajah': dict(muka='')})
LANGKAH.update({f'mata_{g}': dict(sudut=0, muka='', gaya=g) for g in ('lembut', 'tenang', 'tajam')})
LANGKAH.update({f'raut_{r}': dict(sudut=0, muka=r, rambut=PENDEK) for r in ('senang', 'tegas', 'cemas', 'kedip', 'sakit')})
LANGKAH.update({'alas_dan_belakang': dict(muka='', rambut=PENDEK[:1]), 'rambut_pendek': dict(muka='', rambut=PENDEK), 'rambut_bob': dict(muka='', rambut=BOB, lentik=True)})

LANGKAH['badan_utuh'] = dict(muka='', rambut=PENDEK, utuh=True)

if __name__ == '__main__':
    for n in sys.argv[1:] or LANGKAH: foto(n, **LANGKAH[n])
