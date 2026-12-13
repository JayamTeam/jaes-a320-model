"""Aset modul Fly-by-Wire 3D dari model FlightGear A320-family (GPL v2).

    blender --background --factory-startup --disable-autoexec --python scripts/fbw3d/export_model.py -- \
        A320-family-dev/Models assets/fbw3d

Menulis a320.glb (badan digabung, bidang kendali terpisah dengan garis engselnya,
tekstur dua warna bergaya kartun) dan stick.json (sidestick asli dari kokpit).
"""
import json
import math
import os
import sys
import xml.etree.ElementTree as ET

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import acparse

models, out = [os.path.abspath(p) for p in sys.argv[sys.argv.index('--') + 1:][:2]]
os.makedirs(out, exist_ok=True)

BERGERAK = ['AileronL', 'AileronR', 'ElevatorL', 'ElevatorR', 'Rudder']
BERGERAK += ['Spoiler%s%d' % (s, i) for s in 'LR' for i in range(1, 6)]
# roda pendarat (pesawat sedang terbang), winglet varian lain, turbin darurat, tulisan registrasi
BUANG_AWALAN = ('MLG', 'NLG', 'SideStay', 'GearLDoorActuator')
BUANG = {'WingtipFence', 'navglass', 'Rat', 'RatSpinner', 'Fuselage.Placards'}
PUTIH, GELAP = (244 / 255, 247 / 255, 252 / 255), (36 / 255, 52 / 255, 92 / 255)


def ke_blender(v):
    """AC3D (x ke ekor, y atas, z kiri) -> Blender (x ke ekor, y kanan, z atas)."""
    return (v[0], -v[2], v[1])


def dua_warna(path, sisi):
    img = bpy.data.images.load(path)
    w, h = img.size
    k = min(1.0, sisi / max(w, h))
    img.scale(max(1, int(w * k)), max(1, int(h * k)))
    px = list(img.pixels)
    for i in range(0, len(px), 4):
        warna = GELAP if px[i] + px[i + 1] + px[i + 2] < 120 / 255 else PUTIH
        px[i:i + 4] = (*warna, 1.0)
    img.pixels = px
    img.update()
    img.pack()
    return img


bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()
scene = bpy.context.scene
bahan, gambar = {}, {}


# cat badan yang boleh dilukis (lihat buat_cat.py); kalau ada, dipakai apa adanya
LIVERY = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'livery-a320.png')


def cat_badan():
    img = bpy.data.images.load(LIVERY)
    img.pack()
    return img


def kaca():
    """Warna kaca kokpit. Harus berupa tekstur: penampil di web mengabaikan warna dasar material."""
    img = bpy.data.images.new('kaca', 4, 4)
    img.pixels = (*GELAP, 1.0) * 16
    img.pack()
    return img


def material(tex):
    if tex not in bahan:
        m = bpy.data.materials.new('m%d' % len(bahan))
        m.use_nodes = True
        bsdf = m.node_tree.nodes['Principled BSDF']
        if tex and (tex == 'kaca' or os.path.exists(tex)):
            if tex not in gambar:
                if tex == 'kaca':
                    gambar[tex] = kaca()
                elif 'Fuse-Main' in tex and os.path.exists(LIVERY):
                    gambar[tex] = cat_badan()
                else:
                    gambar[tex] = dua_warna(tex, 1024 if 'Fuse-Main' in tex else 512)
            node = m.node_tree.nodes.new('ShaderNodeTexImage')
            node.image = gambar[tex]
            m.node_tree.links.new(node.outputs['Color'], bsdf.inputs['Base Color'])
        bahan[tex] = m
    return bahan[tex]


bagian = {}
for rel in ('Fuselage/res/A320-216.ac', 'Fuselage/res/CFM56.ac'):
    path = os.path.join(models, rel)
    _, roots = acparse.load(path)
    for o, verts in acparse.walk(roots):
        muka = [s for s in o.surfs if s[0] & 0xF == 0 and len(s[2]) >= 3]
        if not muka or o.name in BUANG or o.name.startswith(BUANG_AWALAN) or 'FanSpinning' in o.name:
            continue
        me = bpy.data.meshes.new(o.name)
        me.from_pydata([ke_blender(v) for v in verts], [], [[r[0] for r in s[2]] for s in muka])
        tex = os.path.normpath(os.path.join(os.path.dirname(path), o.tex)) if o.tex else None
        me.materials.append(material('kaca' if o.name == 'Windsheild' else tex))
        uv = me.uv_layers.new(name='UVMap')
        for poly, (_, _, refs) in zip(me.polygons, muka):
            for li, (_, u, v) in zip(poly.loop_indices, refs):
                uv.data[li].uv = (u, v)
        me.validate()
        me.shade_smooth()
        me.set_sharp_from_angle(angle=math.radians(45))
        ob = bpy.data.objects.new(o.name, me)
        scene.collection.objects.link(ob)
        bagian[ob.name] = ob

# garis engsel langsung dari berkas animasi FlightGear; titik asal tiap bidang dipindah ke engselnya
engsel = {}
for a in ET.parse(os.path.join(models, 'Fuselage', 'fuselage.xml')).getroot().iter('animation'):
    sumbu = a.find('axis')
    if a.findtext('type') != 'rotate' or sumbu is None or sumbu.find('x1-m') is None:
        continue
    p1 = Vector(tuple(float(sumbu.findtext(k + '1-m')) for k in 'xyz'))
    p2 = Vector(tuple(float(sumbu.findtext(k + '2-m')) for k in 'xyz'))
    for n in a.findall('object-name'):
        if n.text in BERGERAK and n.text in bagian and n.text not in engsel:
            engsel[n.text] = (p1, p2, float(a.findtext('factor') or 1))

hilang = sorted(set(BERGERAK) - set(engsel))
if hilang:
    raise SystemExit('bidang tanpa engsel: %s' % hilang)

diam = []
for nama, ob in bagian.items():
    if nama not in engsel:
        diam.append(ob)
        continue
    p1, p2, faktor = engsel[nama]
    tengah = (p1 + p2) / 2
    ob.data.transform(Matrix.Translation(-tengah))
    ob.location = tengah
    arah = (p2 - p1).normalized()
    ob['hingeAxis'] = [arah.x, arah.z, -arah.y]  # glTF: Y ke atas
    ob['factor'] = faktor

bpy.ops.object.select_all(action='DESELECT')
for ob in diam:
    ob.select_set(True)
bpy.context.view_layer.objects.active = diam[0]
bpy.ops.object.join()
bpy.context.view_layer.objects.active.name = 'Body'

bpy.ops.object.select_all(action='SELECT')
glb = os.path.join(out, 'a320.glb')
bpy.ops.export_scene.gltf(filepath=glb, export_format='GLB', use_selection=True, export_extras=True)

_, roots = acparse.load(os.path.join(models, 'FlightDeck/res/fd_complete.ac'))
stick = []
for o, verts in acparse.walk(roots):
    nama = o.name.lower()
    if not nama.startswith('sidestick_1') or 'axis' in nama:
        continue
    pos = []
    for flags, _, refs in o.surfs:
        if flags & 0xF or len(refs) < 3:
            continue
        for i in range(1, len(refs) - 1):
            for k in (0, i, i + 1):
                pos += [round(c, 5) for c in verts[refs[k][0]]]
    if pos:
        stick.append({'name': o.name, 'pos': pos})
with open(os.path.join(out, 'stick.json'), 'w', encoding='utf-8') as f:
    json.dump(stick, f, separators=(',', ':'))

print('REPORT bergerak=%d gambar=%d glb_MB=%.2f stick=%d' % (
    len(engsel), len(gambar), os.path.getsize(glb) / 1048576, len(stick)))
