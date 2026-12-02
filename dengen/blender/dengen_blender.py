# Dengen · "Gece 3'ten serin sabaha" · Blender 4.5 ürün hikâyesi (insan yok, nesneler anlatır)
# Kullanım: blender -b --factory-startup -P dengen_blender.py -- <SHOT> <out_dir> <f0> <f1> [w h samples]
# Her kare saf bir zaman fonksiyonu: pose_<shot>(t) nesneleri yerleştirir, sonra kare render edilir.
import bpy, bmesh, math, sys, os, random
from mathutils import Vector, Euler

HERE = os.path.dirname(os.path.abspath(__file__))
FPS = 24
FONT_DIR = '/usr/share/fonts/opentype/inter/'

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def lerp(a, b, k): return a + (b - a) * k
def ease(x):
    x = clamp(x); return 4 * x ** 3 if x < .5 else 1 - (-2 * x + 2) ** 3 / 2
def easeout(x): return 1 - (1 - clamp(x)) ** 3
def easein(x): return clamp(x) ** 2
def sst(a, b, x): k = clamp((x - a) / (b - a)); return k * k * (3 - 2 * k)

# ------------------------------------------------------------------ sahne
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'
    sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
    sc.cycles.max_bounces = 10; sc.cycles.transmission_bounces = 10; sc.cycles.glossy_bounces = 4
    sc.cycles.diffuse_bounces = 2; sc.cycles.transparent_max_bounces = 12; sc.cycles.volume_bounces = 0
    sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False; sc.cycles.blur_glossy = 1.0
    sc.cycles.sample_clamp_indirect = 8
    sc.render.use_persistent_data = True
    sc.view_settings.view_transform = 'AgX'
    for look in ('AgX - Medium High Contrast', 'AgX - Punchy', 'Medium High Contrast'):
        try: sc.view_settings.look = look; break
        except Exception: pass
    sc.render.image_settings.file_format = 'PNG'
    w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True
    return sc

def world(col, strength):
    bg = bpy.context.scene.world.node_tree.nodes['Background']
    bg.inputs[0].default_value = (*col, 1); bg.inputs[1].default_value = strength

def mat(name, base=(0.8, 0.8, 0.8), rough=0.5, metal=0.0, trans=0.0, ior=1.45, coat=0.0, sheen=0.0, sss=0.0, emit=None, estr=0.0, alpha=1.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    p = m.node_tree.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value = (*base, 1); p.inputs['Roughness'].default_value = rough
    p.inputs['Metallic'].default_value = metal; p.inputs['Transmission Weight'].default_value = trans
    p.inputs['IOR'].default_value = ior; p.inputs['Coat Weight'].default_value = coat
    p.inputs['Sheen Weight'].default_value = sheen; p.inputs['Subsurface Weight'].default_value = sss
    if sss: p.inputs['Subsurface Radius'].default_value = (0.01, 0.006, 0.003)
    if emit: p.inputs['Emission Color'].default_value = (*emit, 1); p.inputs['Emission Strength'].default_value = estr
    p.inputs['Alpha'].default_value = alpha
    return m

def add_noise_bump(m, scale=200, strength=0.15, detail=6):
    nt = m.node_tree; p = nt.nodes['Principled BSDF']
    n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = detail
    b = nt.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value = strength
    nt.links.new(n.outputs['Fac'], b.inputs['Height']); nt.links.new(b.outputs['Normal'], p.inputs['Normal'])
    return m

def wood_mat(name='wood', c1=(0.32, 0.16, 0.07), c2=(0.55, 0.30, 0.13)):
    m = mat(name, rough=0.45, coat=0.3); nt = m.node_tree; p = nt.nodes['Principled BSDF']
    tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (60, 6, 6)
    wv = nt.nodes.new('ShaderNodeTexWave'); wv.inputs['Scale'].default_value = 3; wv.inputs['Distortion'].default_value = 6; wv.inputs['Detail'].default_value = 4
    cr = nt.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].color = (*c1, 1); cr.color_ramp.elements[1].color = (*c2, 1)
    nt.links.new(tc.outputs['Object'], mp.inputs['Vector']); nt.links.new(mp.outputs['Vector'], wv.inputs['Vector'])
    nt.links.new(wv.outputs['Fac'], cr.inputs['Fac']); nt.links.new(cr.outputs['Color'], p.inputs['Base Color'])
    return m

def obj_from_bm(name, bm, m=None, smooth=True):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    if smooth:
        for poly in me.polygons: poly.use_smooth = True
        me.set_sharp_from_angle(angle=math.radians(35))   # köşeler keskin, yüzeyler pürüzsüz (cam doğru kırılsın)
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    if m: o.data.materials.append(m)
    return o

def lathe(name, prof, m=None, segs=96, cap_top=False, cap_bot=False, uv=False):
    """prof: [(r, z)] alttan üste. Z ekseni etrafında döndürülmüş yüzey."""
    bm = bmesh.new(); rings = []
    for (r, z) in prof:
        ring = [bm.verts.new((r * math.cos(2 * math.pi * i / segs), r * math.sin(2 * math.pi * i / segs), z)) for i in range(segs)]
        rings.append(ring)
    uvl = bm.loops.layers.uv.new('UVMap') if uv else None
    z0, z1 = prof[0][1], prof[-1][1]
    for j in range(len(rings) - 1):
        for i in range(segs):
            a, b = rings[j][i], rings[j][(i + 1) % segs]; c, d = rings[j + 1][(i + 1) % segs], rings[j + 1][i]
            f = bm.faces.new((a, b, c, d))
            if uv:
                for lp, (ii, jj) in zip(f.loops, ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))):
                    # u=0.5 kameraya bakan yüz (-Y yönü)
                    # u=0.5 kameraya bakan yüz (-Y), dikiş arkada (+Y)
                    u = ((i + 0.75 * segs) % segs) / segs + (1.0 / segs if ii == i + 1 else 0.0)
                    lp[uvl].uv = (u, (prof[jj][1] - z0) / (z1 - z0))
    if cap_bot: bm.faces.new(list(reversed(rings[0])))
    if cap_top: bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return obj_from_bm(name, bm, m)

def box(name, size, loc, m, bevel=0.003, segs=3):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc); o = bpy.context.active_object; o.name = name
    o.scale = size; bpy.ops.object.transform_apply(scale=True)
    if bevel:
        bv = o.modifiers.new('bv', 'BEVEL'); bv.width = bevel; bv.segments = segs; bv.limit_method = 'NONE'
    o.data.materials.append(m); bpy.ops.object.shade_smooth()
    return o

def sphere(name, r, loc, m, seg=32):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=seg, ring_count=seg // 2); o = bpy.context.active_object; o.name = name
    o.data.materials.append(m); bpy.ops.object.shade_smooth(); return o

def text(name, body, size, loc, m, font='Inter-Bold.otf', extrude=0.0004, rot=(math.pi / 2, 0, 0), align='CENTER'):
    cu = bpy.data.curves.new(name, 'FONT'); cu.body = body; cu.size = size; cu.extrude = extrude; cu.align_x = align; cu.align_y = 'CENTER'
    cu.font = bpy.data.fonts.load(FONT_DIR + font)
    o = bpy.data.objects.new(name, cu); bpy.context.collection.objects.link(o); o.location = loc; o.rotation_euler = rot
    o.data.materials.append(m); return o

def area(name, loc, rot, size, energy, color=(1, 1, 1), sx=None, refract=False):
    l = bpy.data.lights.new(name, 'AREA'); l.energy = energy; l.color = color
    if sx: l.shape = 'RECTANGLE'; l.size = size; l.size_y = sx
    else: l.size = size
    o = bpy.data.objects.new(name, l); bpy.context.collection.objects.link(o); o.location = loc; o.rotation_euler = rot
    if not refract: o.visible_transmission = False
    return o

def point(name, loc, energy, color=(1, 1, 1), r=0.01):
    l = bpy.data.lights.new(name, 'POINT'); l.energy = energy; l.color = color; l.shadow_soft_size = r
    o = bpy.data.objects.new(name, l); bpy.context.collection.objects.link(o); o.location = loc; return o

def sun(name, rot, energy, color=(1, 1, 1), angle=0.02):
    l = bpy.data.lights.new(name, 'SUN'); l.energy = energy; l.color = color; l.angle = angle
    o = bpy.data.objects.new(name, l); bpy.context.collection.objects.link(o); o.rotation_euler = rot; return o

def look_at(o, target):
    d = Vector(target) - o.location; o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()

def camera(lens=50, fstop=2.8):
    c = bpy.data.cameras.new('cam'); c.lens = lens; c.sensor_width = 36; c.sensor_fit = 'VERTICAL'; c.sensor_height = 36
    c.dof.use_dof = True; c.dof.aperture_fstop = fstop; c.clip_start = 0.002
    o = bpy.data.objects.new('cam', c); bpy.context.collection.objects.link(o); bpy.context.scene.camera = o; return o

def set_cam(o, pos, tgt, focus=None):
    o.location = pos; look_at(o, tgt); o.data.dof.focus_distance = focus if focus else (Vector(tgt) - Vector(pos)).length

# ------------------------------------------------------------------ Dengen şişesi (gerçek ölçü, metre)
def build_bottle(name='sise'):
    root = bpy.data.objects.new(name, None); bpy.context.collection.objects.link(root)
    amber = mat('amber', base=(0.85, 0.36, 0.06), rough=0.02, trans=1.0, ior=1.5)
    liquid = mat('sivi', base=(0.95, 0.62, 0.22), rough=0.0, trans=1.0, ior=1.34)
    R = 0.018
    prof = [(0.0001, 0.0), (R - 0.002, 0.0), (R, 0.002), (R, 0.058), (R - 0.0012, 0.0625), (0.0145, 0.0665), (0.011, 0.0695), (0.0098, 0.071), (0.0098, 0.0755)]
    inner = [(0.0085, 0.0755), (0.0085, 0.071), (0.0097, 0.0695), (0.0132, 0.0665), (R - 0.0025, 0.0625), (R - 0.0013, 0.058), (R - 0.0013, 0.003), (R - 0.003, 0.0013), (0.0001, 0.0013)]
    g = lathe(name + '_cam', prof + inner, amber, segs=128)
    g.parent = root
    lq = lathe(name + '_sivi', [(0.0001, 0.0017), (R - 0.0032, 0.0017), (R - 0.0017, 0.0032), (R - 0.0017, 0.052), (0.0001, 0.052)], liquid, segs=96)
    lq.parent = root
    # etiket baskısı: silindir kılıf, görsel dokulu
    pr = lathe(name + '_baski', [(R + 0.00012, 0.010), (R + 0.00012, 0.057)], None, segs=128, uv=True)
    pm = bpy.data.materials.new('baski'); pm.use_nodes = True; nt = pm.node_tree; pb = nt.nodes['Principled BSDF']
    pb.inputs['Base Color'].default_value = (0.95, 0.95, 0.93, 1); pb.inputs['Roughness'].default_value = 0.35
    im = nt.nodes.new('ShaderNodeTexImage'); im.image = bpy.data.images.load(os.path.join(HERE, 'etiket.png')); im.extension = 'CLIP'
    nt.links.new(im.outputs['Alpha'], pb.inputs['Alpha']); pm.blend_method = 'HASHED' if hasattr(pm, 'blend_method') else None
    pr.data.materials.append(pm); pr.parent = root
    # damlalık: parlak gümüş yüksek bilezik + şeffaf cam balon + cam pipet
    silver = mat('gumus', base=(0.9, 0.9, 0.92), rough=0.12, metal=1.0)
    dark = mat('koyu', base=(0.05, 0.05, 0.06), rough=0.3, metal=0.6)
    glass = mat('cam', base=(0.97, 0.98, 1.0), rough=0.0, trans=1.0, ior=1.5)
    dr = bpy.data.objects.new(name + '_damlalik', None); bpy.context.collection.objects.link(dr); dr.parent = root
    col = lathe(name + '_bilezik', [(0.0001, 0.0735), (0.0112, 0.0735), (0.0116, 0.0742), (0.0116, 0.0948), (0.0110, 0.0956), (0.0074, 0.0958), (0.0074, 0.0962)], silver, segs=128, cap_top=True)
    col.parent = dr
    for z in (0.0745, 0.0945):
        rg = lathe(name + f'_hat{z}', [(0.01165, z), (0.01165, z + 0.0004)], dark, segs=128); rg.parent = dr
    bulb_prof = [(0.0001, 0.0958), (0.0068, 0.0958), (0.0069, 0.098)] + [(0.0069 * math.cos(a), 0.117 + 0.0069 * math.sin(a)) for a in [i / 12 * math.pi / 2 for i in range(13)]]
    bl = lathe(name + '_balon', bulb_prof, glass, segs=96); bl.parent = dr
    sob = bl.modifiers.new('kal', 'SOLIDIFY'); sob.thickness = 0.0009; sob.offset = -1
    tube = lathe(name + '_pipet', [(0.0002, 0.008), (0.0012, 0.009), (0.0024, 0.013), (0.0024, 0.0735)], glass, segs=48); tube.parent = dr
    return root, dr

# ------------------------------------------------------------------ yatak başı seti (gece / sabah)
def build_bedside(morning=False):
    wood = wood_mat()
    box('komodin', (0.46, 0.36, 0.5), (0, 0.02, -0.25), wood, bevel=0.004)
    wall = mat('duvar', base=(0.78, 0.74, 0.70) if morning else (0.3, 0.34, 0.48), rough=0.9); add_noise_bump(wall, 40, 0.05)
    bpy.ops.mesh.primitive_plane_add(size=6, location=(0, 0.35, 1.0), rotation=(math.pi / 2, 0, 0)); bpy.context.active_object.data.materials.append(wall)
    bpy.ops.mesh.primitive_plane_add(size=6, location=(0, 0, -0.5)); bpy.context.active_object.data.materials.append(mat('zemin', base=(0.35, 0.25, 0.18), rough=0.6))
    # yatak + yorgan (kırışık / düzgün)
    fab = mat('kumas', base=(0.92, 0.92, 0.95) if morning else (0.85, 0.87, 0.95), rough=0.85, sheen=0.6)
    box('yatak', (1.8, 2.2, 0.35), (1.25, -0.6, -0.12), mat('sandik', base=(0.6, 0.5, 0.4), rough=0.7), bevel=0.02)
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=90, y_subdivisions=90, size=1, location=(1.22, -0.55, 0.07)); yorgan = bpy.context.active_object
    yorgan.scale = (1.9, 2.3, 1); bpy.ops.object.transform_apply(scale=True)
    tx = bpy.data.textures.new('kirisik', 'CLOUDS'); tx.noise_scale = 0.12 if not morning else 0.3; tx.noise_depth = 3
    dp = yorgan.modifiers.new('dp', 'DISPLACE'); dp.texture = tx; dp.strength = 0.08 if not morning else 0.025; dp.mid_level = 0.5
    yorgan.modifiers.new('ss', 'SUBSURF').levels = 1; yorgan.data.materials.append(mat('yorgan', base=(0.75, 0.82, 0.98) if not morning else (0.96, 0.95, 0.92), rough=0.9, sheen=0.7)); bpy.ops.object.shade_smooth()
    yas = box('yastik', (0.6, 0.35, 0.14), (0.62, 0.18, 0.13), fab, bevel=0.06, segs=6); yas.rotation_euler = (0.25, 0, -0.1)
    yas.modifiers.new('ss', 'SUBSURF').levels = 2
    if not morning:  # yastıkta ter lekesi hissi: hafif ıslak koyu bölge
        pass
    # su bardağı + buz
    glass = mat('bardakcam', base=(0.97, 0.98, 1.0), rough=0.02, trans=1.0, ior=1.5)
    water = mat('su', base=(0.9, 0.97, 1.0), rough=0.0, trans=1.0, ior=1.33)
    bd = lathe('bardak', [(0.0001, 0.0), (0.03, 0.0), (0.032, 0.003), (0.036, 0.11), (0.0338, 0.11), (0.0298, 0.0055), (0.0001, 0.0055)], glass, segs=96)
    bd.location = (-0.1, -0.03, 0)
    su = lathe('su_ic', [(0.0001, 0.006), (0.0294, 0.006), (0.0319, 0.0715), (0.0001, 0.0715)], water, segs=96); su.location = bd.location
    if not morning:
        ice = mat('buz', base=(0.95, 0.98, 1.0), rough=0.15, trans=1.0, ior=1.31)
        for i, (x, y, z, r) in enumerate([(-0.11, -0.03, 0.068, 0.3), (-0.09, -0.02, 0.064, 1.1), (-0.1, -0.045, 0.06, 2.0)]):
            b = box(f'buz{i}', (0.018, 0.018, 0.016), (x, y, z), ice, bevel=0.003); b.rotation_euler = (0.3 * r, 0.2, r)
        # bardak üstünde yoğuşma damlaları
        cond = mat('yogusma', base=(0.95, 0.98, 1.0), rough=0.0, trans=1.0, ior=1.33)
        rnd = random.Random(4)
        for i in range(70):
            a = rnd.uniform(-math.pi * 0.95, -math.pi * 0.05); z = rnd.uniform(0.01, 0.1); r0 = 0.032 + 0.004 * z / 0.11 + 0.0008
            s = sphere(f'yd{i}', rnd.uniform(0.0007, 0.0016), (-0.1 + r0 * math.cos(a), -0.03 + r0 * math.sin(a), z), cond, seg=12); s.scale = (1, 1, 1.4)
    # dijital saat
    blk = mat('saatgovde', base=(0.02, 0.02, 0.025), rough=0.15, coat=1.0)
    box('saat', (0.13, 0.05, 0.065), (0.1, 0.06, 0.0325), blk, bevel=0.008, segs=4)
    col = (0.25, 1.0, 0.55) if morning else (1.0, 0.08, 0.05)
    em = mat('rakam', base=(0, 0, 0), emit=col, estr=12)
    clk = text('rakamlar', '07:30' if morning else '03:00', 0.036, (0.1, 0.0345, 0.034), em, font='Inter-SemiBold.otf', extrude=0.0002)
    point('saatisik', (0.1, -0.01, 0.04), 0.08 if morning else 0.35, col, r=0.02)
    # pencere ışığı + jaluzi gölgesi
    if morning:
        world((1.0, 0.85, 0.7), 0.35)
        s = sun('gunes', (math.radians(62), 0, math.radians(-48)), 6.0, (1.0, 0.82, 0.6), angle=0.03)
    else:
        world((0.08, 0.12, 0.3), 0.1)
        s = area('ay', (-1.6, -1.2, 1.4), (0, 0, 0), 0.08, 90, (0.5, 0.65, 1.0), refract=True)
        look_at(s, (0.2, 0.3, 0.3))
    # jaluzi: ışığın önünde ince lameller
    lm = mat('lamel', base=(0.9, 0.9, 0.9), rough=0.6)
    for i in range(14):
        box(f'lamel{i}', (0.9, 0.004, 0.035), (-1.05, -0.62, 0.15 + i * 0.075), lm, bevel=0).rotation_euler = (0.5, 0, math.radians(-48))
    return clk

# ------------------------------------------------------------------ stüdyo fonu (yeşil degrade, Dengen rengi)
def studio(light=False):
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0.6, 0.4), rotation=(math.pi / 2, 0, 0)); bd = bpy.context.active_object; bd.scale = (3, 2, 1)
    m = bpy.data.materials.new('fon'); m.use_nodes = True; nt = m.node_tree; out = nt.nodes['Material Output']; nt.nodes.remove(nt.nodes['Principled BSDF'])
    em = nt.nodes.new('ShaderNodeEmission'); tc = nt.nodes.new('ShaderNodeTexCoord'); gr = nt.nodes.new('ShaderNodeTexGradient'); gr.gradient_type = 'SPHERICAL'
    mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (0.9, 1.6, 1); mp.inputs['Location'].default_value = (0, 0.1, 0)
    cr = nt.nodes.new('ShaderNodeValToRGB')
    if light: cr.color_ramp.elements[0].color = (0.25, 0.62, 0.45, 1); cr.color_ramp.elements[1].color = (0.82, 1.0, 0.9, 1)
    else: cr.color_ramp.elements[0].color = (0.004, 0.02, 0.012, 1); cr.color_ramp.elements[1].color = (0.05, 0.25, 0.14, 1)
    nt.links.new(tc.outputs['Object'], mp.inputs['Vector']); nt.links.new(mp.outputs['Vector'], gr.inputs['Vector']); nt.links.new(gr.outputs['Color'], cr.inputs['Fac'])
    nt.links.new(cr.outputs['Color'], em.inputs['Color']); em.inputs['Strength'].default_value = 1.0; nt.links.new(em.outputs['Emission'], out.inputs['Surface'])
    bd.data.materials.append(m)
    # ıslak koyu taş zemin
    st = mat('tas', base=(0.03, 0.05, 0.045) if not light else (0.75, 0.82, 0.78), rough=0.12, coat=0.6); add_noise_bump(st, 60, 0.25)
    bpy.ops.mesh.primitive_plane_add(size=2, location=(0, 0, 0)); bpy.context.active_object.data.materials.append(st)
    world((0.02, 0.06, 0.04) if not light else (0.8, 0.9, 0.85), 0.4 if not light else 0.8)

def droplets(n, rad, seed=1, z=0.0):
    dm = mat('damlacik', base=(0.95, 0.98, 1.0), rough=0.0, trans=1.0, ior=1.33); rnd = random.Random(seed)
    for i in range(n):
        a = rnd.uniform(0, 2 * math.pi); r = rnd.uniform(0.025, rad); s = rnd.uniform(0.0008, 0.0035)
        o = sphere(f'zd{i}', s, (r * math.cos(a), r * math.sin(a), z), dm, seg=16); o.scale = (1, 1, 0.45)

# ------------------------------------------------------------------ bitkiler
def leaf_mesh(name, L, Wd, m, fold=0.15, serr=0.0):
    bm = bmesh.new(); N = 16; rows = []
    for i in range(N + 1):
        t = i / N; w = Wd * math.sin(math.pi * t) ** 0.8 * (1 + serr * (0.5 - (i % 2)))
        y = t * L
        rows.append([bm.verts.new((-w, y, -fold * w * w / max(Wd, 1e-6) * 0.0 + fold * w)), bm.verts.new((0, y, 0)), bm.verts.new((w, y, fold * w))])
    for i in range(N):
        for k in range(2):
            bm.faces.new((rows[i][k], rows[i][k + 1], rows[i + 1][k + 1], rows[i + 1][k]))
    o = obj_from_bm(name, bm, m); o.modifiers.new('ss', 'SUBSURF').levels = 1
    so = o.modifiers.new('kal', 'SOLIDIFY'); so.thickness = 0.0006
    sd = o.modifiers.new('bend', 'SIMPLE_DEFORM'); sd.deform_method = 'BEND'; sd.angle = 0.5; sd.deform_axis = 'X'
    return o

def herbs():
    out = []
    # melisa (parlak yeşil), adaçayı (gri yeşil, kadifemsi)
    mel = mat('melisa', base=(0.1, 0.42, 0.05), rough=0.4); add_noise_bump(mel, 300, 0.2)
    ada = mat('adacayi', base=(0.22, 0.36, 0.2), rough=0.7); add_noise_bump(ada, 400, 0.15)
    for i in range(3): out.append(('Melisa', leaf_mesh(f'melisa{i}', 0.032, 0.012, mel, serr=0.15)))
    for i in range(3): out.append(('Adaçayı', leaf_mesh(f'adacayi{i}', 0.042, 0.009, ada)))
    # şerbetçi otu kozalağı: sarmal pullar
    hop = mat('serbetci', base=(0.55, 0.72, 0.22), rough=0.55)
    for c in range(2):
        root = bpy.data.objects.new(f'kozalak{c}', None); bpy.context.collection.objects.link(root)
        for k in range(36):
            sc = leaf_mesh(f'pul{c}_{k}', 0.011, 0.007, hop, fold=0.4); t = k / 36
            sc.parent = root; sc.location = (0, 0, -0.012 + 0.026 * t); r = 0.007 * math.sin(math.pi * (0.15 + 0.85 * t)) + 0.002
            ang = k * 2.39996; sc.location.x = r * math.cos(ang) * 0.3; sc.location.y = r * math.sin(ang) * 0.3
            sc.rotation_euler = (-1.1, 0, ang - math.pi / 2)
        out.append(('Şerbetçi otu', root))
    # hayıt (vitex) çiçek başağı: mor küçük çiçekler
    vit = mat('hayit', base=(0.45, 0.22, 0.85), rough=0.5)
    stem = mat('sap', base=(0.25, 0.4, 0.15), rough=0.6)
    for c in range(2):
        root = bpy.data.objects.new(f'hayit{c}', None); bpy.context.collection.objects.link(root); rnd = random.Random(10 + c)
        st = lathe(f'hsap{c}', [(0.0007, -0.03), (0.0006, 0.03)], stem, segs=8); st.parent = root
        for k in range(40):
            z = rnd.uniform(-0.02, 0.028); a = rnd.uniform(0, 6.28); r = 0.004 * (1 - (z + 0.02) / 0.06) + 0.0015
            f = sphere(f'hc{c}_{k}', rnd.uniform(0.0012, 0.0022), (r * math.cos(a), r * math.sin(a), z), vit, seg=10); f.parent = root
        out.append(('Hayıt', root))
    # karayılan kökü: düğümlü kahverengi
    kok = mat('karayilan', base=(0.16, 0.08, 0.04), rough=0.85); add_noise_bump(kok, 120, 0.6)
    for c in range(2):
        cu = bpy.data.curves.new(f'kok{c}', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.0035; cu.bevel_resolution = 3
        sp = cu.splines.new('BEZIER'); rnd = random.Random(30 + c); sp.bezier_points.add(3)
        for k, bp in enumerate(sp.bezier_points):
            bp.co = (k * 0.012 - 0.018, rnd.uniform(-0.006, 0.006), rnd.uniform(-0.006, 0.006)); bp.handle_left_type = bp.handle_right_type = 'AUTO'
            bp.radius = rnd.uniform(0.7, 1.4)
        o = bpy.data.objects.new(f'kok{c}', cu); bpy.context.collection.objects.link(o); o.data.materials.append(kok)
        out.append(('Karayılan', o))
    # magnezyum + B6 kristalleri
    kr = mat('kristal', base=(0.96, 0.97, 1.0), rough=0.08, trans=0.7, ior=1.6)
    for c in range(4):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.004 + 0.002 * (c % 2)); o = bpy.context.active_object; o.name = f'kristal{c}'
        o.scale = (1, 0.8, 1.3); o.data.materials.append(kr); out.append(('Magnezyum + B6', o))
    return out

# ------------------------------------------------------------------ ÇEKİMLER
SHOTS = {}
def shot(name, frames):
    def deco(fn): SHOTS[name] = (fn, frames); return fn
    return deco

@shot('S1', 108)   # Gece 3: komodin, kırmızı saat, terli su bardağı, ay ışığı
def S1():
    clk = build_bedside(False)
    cam = camera(lens=42, fstop=2.0)
    drip = sphere('kayan', 0.0018, (-0.1 + 0.0349 * math.cos(-1.9), -0.03 + 0.0349 * math.sin(-1.9), 0.09), mat('d2', base=(0.95, 0.98, 1), trans=1, ior=1.33, rough=0), seg=16)
    def pose(t):
        k = t / (108 / FPS)
        set_cam(cam, (lerp(-0.2, -0.12, ease(k)), lerp(-0.62, -0.42, ease(k)), lerp(0.2, 0.13, ease(k))), (lerp(-0.02, 0.04, ease(k)), 0.03, 0.045))
        drip.location.z = 0.095 - 0.07 * easein(clamp((t - 1.2) / 2.6)); drip.scale = (1, 1, 1.3 + 0.4 * clamp((t - 1.2) / 2.6))
        clk.data.body = '03:00' if (int(t * 2) % 2 == 0) else '03 00'
    return pose

@shot('S2', 108)   # Kahraman: şişe ıslak taşta, ışık süpürmesi
def S2():
    studio(False); root, dr = build_bottle(); droplets(45, 0.09, seed=2)
    key = area('key', (-0.6, -0.12, 0.3), (0, 0, 0), 0.8, 70, (1, 0.95, 0.9)); key.data.shape = 'DISK'; look_at(key, (0, 0, 0.05))
    rimL = area('rim', (0.22, 0.25, 0.14), (0, 0, 0), 0.08, 25, (0.8, 1.0, 0.85), sx=0.4); look_at(rimL, (0, 0, 0.05))
    sweep = area('sweep', (0, -0.3, 0.1), (0, 0, 0), 0.02, 30, (1, 1, 1), sx=0.5)
    back = point('arka', (0.0, 0.08, 0.04), 0.6, (1.0, 0.6, 0.2), r=0.01)   # şişeyi içeriden parlatan amber ışık
    cam = camera(lens=85, fstop=2.8)
    def pose(t):
        k = t / (108 / FPS); a = math.radians(lerp(-22, 12, ease(k))); d = lerp(0.42, 0.36, ease(k))
        set_cam(cam, (d * math.sin(a), -d * math.cos(a), lerp(0.075, 0.06, k)), (0, 0, 0.055))
        sweep.location = (lerp(-0.25, 0.25, sst(0.15, 0.85, k)), -0.25, 0.08); look_at(sweep, (0, 0, 0.05))
        root.rotation_euler.z = math.radians(lerp(6, -6, k))
    return pose

@shot('S3', 108)   # İçerik: bitkiler şişenin etrafında süzülür
def S3():
    studio(False); root, dr = build_bottle(); droplets(30, 0.08, seed=3)
    key = area('key', (-0.6, -0.12, 0.3), (0, 0, 0), 0.8, 70, (1, 0.96, 0.9)); key.data.shape = 'DISK'; look_at(key, (0, 0, 0.05))
    rimL = area('rim', (0.25, 0.25, 0.2), (0, 0, 0), 0.1, 30, (0.85, 1.0, 0.9), sx=0.4); look_at(rimL, (0, 0, 0.05))
    point('arka', (0.0, 0.08, 0.04), 0.5, (1.0, 0.6, 0.2), r=0.01)
    H = herbs(); rnd = random.Random(7)
    params = []
    for i, (n, o) in enumerate(H):
        params.append((o, rnd.uniform(0, 6.28), rnd.uniform(0.045, 0.085), rnd.uniform(0.01, 0.13), rnd.uniform(0.15, 0.35) * (1 if i % 2 else -1), rnd.uniform(0, 6.28), rnd.uniform(0.4, 1.2)))
    cam = camera(lens=60, fstop=3.2)
    def pose(t):
        k = t / (108 / FPS)
        set_cam(cam, (0.0, lerp(-0.42, -0.36, ease(k)), lerp(0.09, 0.07, k)), (0, 0, 0.065), focus=lerp(0.4, 0.34, ease(k)))
        root.rotation_euler.z = t * 0.15
        for (o, a0, r, z, w, sp, spin) in params:
            a = a0 + w * t; o.location = (r * math.cos(a), r * math.sin(a), z + 0.006 * math.sin(t * 1.3 + a0))
            o.rotation_euler = (sp + t * 0.3 * spin, sp * 0.5 + t * 0.2, sp + t * 0.25 * spin)
    return pose

@shot('S4', 84)    # Damla: damlalıktan suya, halkalar
def S4():
    studio(True)
    glass = mat('bardakcam', base=(0.97, 0.98, 1.0), rough=0.02, trans=1.0, ior=1.5)
    bd = lathe('bardak', [(0.0001, 0.0), (0.03, 0.0), (0.032, 0.003), (0.036, 0.11), (0.0338, 0.11), (0.0298, 0.0055), (0.0001, 0.0055)], glass, segs=128)
    water = mat('su', base=(0.92, 0.98, 1.0), rough=0.0, trans=1.0, ior=1.33)
    lathe('su_ic', [(0.0001, 0.006), (0.0294, 0.006), (0.0319, 0.0715)], water, segs=96)
    bpy.ops.mesh.primitive_circle_add(vertices=128, radius=0.0319, fill_type='TRIFAN', location=(0, 0, 0.0715)); surf = bpy.context.active_object
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.subdivide(number_cuts=12); bpy.ops.object.mode_set(mode='OBJECT')
    surf.data.materials.append(water); bpy.ops.object.shade_smooth()
    base = [v.co.copy() for v in surf.data.vertices]
    # damlalık (şişeden bağımsız, suyun üstünde)
    root, dr = build_bottle('d');
    for c in list(root.children):
        if c is not dr: bpy.data.objects.remove(c, do_unlink=True)
    root.location = (0, 0, 0.115)
    dropm = mat('damla', base=(0.95, 0.55, 0.12), rough=0.0, trans=1.0, ior=1.36)
    drop = sphere('damla', 0.0018, (0, 0, 0.12), dropm, seg=24)
    swirl = [sphere(f'sw{i}', 0.0016, (0, 0, 0.06), mat(f'swm{i}', base=(0.95, 0.6, 0.15), rough=0.0, trans=0.8, ior=1.34, alpha=0.6), seg=12) for i in range(10)]
    key = area('key', (-0.2, -0.2, 0.25), (0, 0, 0), 0.3, 25, (1, 0.97, 0.92)); look_at(key, (0, 0, 0.08))
    rim = area('rim', (0.15, 0.3, 0.2), (0, 0, 0), 0.2, 20, (1, 1, 1)); look_at(rim, (0, 0, 0.08))
    cam = camera(lens=90, fstop=4.0)
    T_IMP = 1.6
    def pose(t):
        k = t / (84 / FPS)
        set_cam(cam, (0.0, lerp(-0.52, -0.46, ease(k)), lerp(0.1, 0.105, k)), (0, 0, 0.088))
        tip = 0.115 + 0.008   # pipet ucu (yerel z 0.008)
        if t < 0.9:   # damla uçta büyür
            s = lerp(0.3, 1.0, ease(t / 0.9)); drop.location = (0, 0, tip - 0.0018 * s); drop.scale = (s, s, s * 1.15)
        elif t < T_IMP:
            u = (t - 0.9) / (T_IMP - 0.9); drop.location = (0, 0, lerp(tip - 0.0018, 0.072, easein(u))); drop.scale = (0.9, 0.9, 1.4)
        else:
            drop.location = (0, 0, -1)
        # çarpma sonrası halkalar: köşe noktalarını elle dalgalandır (saf zaman fonksiyonu)
        age = t - T_IMP
        for v, b0 in zip(surf.data.vertices, base):
            r = math.hypot(b0.x, b0.y); z = 0.0
            if age > 0:
                front = 0.03 * age; env = math.exp(-age * 1.1) * math.exp(-((r - front) / 0.006) ** 2 * 0.5) + 0.6 * math.exp(-age * 3) * math.exp(-(r / 0.004) ** 2)
                z = 0.0011 * env * math.cos((r - front) * 900)
            v.co.z = b0.z + z
        surf.data.update()
        for i, s in enumerate(swirl):
            age = t - T_IMP - 0.05
            if age < 0: s.location = (0, 0, -1); continue
            a = i / 10 * 6.28 + age * 1.5; r = 0.002 + 0.012 * easeout(age / 1.5)
            s.location = (r * math.cos(a), r * math.sin(a), 0.0705 - 0.02 * easeout(age / 1.8) - 0.002 * (i % 3))
            sc = 1 + 2.5 * easeout(age / 1.5); s.scale = (sc, sc, sc * 0.6)
    return pose

@shot('S5', 96)    # Sabah: güneş, düzgün yorgan, yeşil 07:30, şişe komodinde
def S5():
    clk = build_bedside(True)
    root, dr = build_bottle(); root.location = (-0.02, -0.06, 0); root.rotation_euler.z = math.radians(8)
    cam = camera(lens=40, fstop=2.4)
    def pose(t):
        k = t / (96 / FPS)
        set_cam(cam, (lerp(-0.1, -0.2, ease(k)), lerp(-0.36, -0.6, ease(k)), lerp(0.1, 0.17, ease(k))), (0.0, 0.0, 0.05), focus=None)
        cam.data.dof.focus_distance = (cam.location - Vector((-0.02, -0.06, 0.05))).length
    return pose

# ------------------------------------------------------------------ çalıştır
def main():
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    name, out = argv[0], argv[1]; f0, f1 = int(argv[2]), int(argv[3])
    w, h, spp = (int(argv[4]), int(argv[5]), int(argv[6])) if len(argv) >= 7 else (720, 1280, 24)
    sc = reset(); sc.render.resolution_x = w; sc.render.resolution_y = h; sc.cycles.samples = spp
    fn, frames = SHOTS[name]; pose = fn()
    os.makedirs(out, exist_ok=True)
    for f in range(f0, min(f1, frames)):
        pose(f / FPS); sc.frame_set(f)
        sc.render.filepath = os.path.join(out, f'{name}_{f:04d}.png'); bpy.ops.render.render(write_still=True)

if __name__ == '__main__':
    main()
