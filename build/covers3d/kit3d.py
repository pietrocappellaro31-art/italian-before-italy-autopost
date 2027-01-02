"""3D cover kit (Blender as a Python module, Cycles on CPU). See README.md in this folder.
Coordinates: px(x, y) turns cover pixels (1080x1920, y down) into the plane depth=0. Depth: negative = toward the camera."""
import math
import os
import random

import bpy  # first: it provides bmesh and mathutils
import bmesh
from mathutils import Euler, Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, "Montserrat-Black.ttf")
ORANGE, CREAM, INK, WHITE = "#FF4A22", "#FFF3DC", "#2A1036", "#FFFFFF"
YELLOW, PINK, RED, GREEN, BLUE = "#FFC800", "#FF3D8B", "#E8202A", "#0FA958", "#1565FF"
CAM = 40.0


def lin(h):
    v = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4 for c in v) + (1,)


def px(x, y, d=0.0):
    k = (CAM + d) / CAM
    return Vector(((x - 540) / 100 * k, d, (960 - y) / 100 * k))


_m = {}


def mat(color, rough=.32, coat=.35, metal=0.0, emit=0.0, glass=False):
    key = (color, rough, coat, metal, emit, glass)
    if key in _m:
        return _m[key]
    m = bpy.data.materials.new("m")
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = lin(color)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Coat Weight"].default_value = coat
    b.inputs["Coat Roughness"].default_value = .12
    b.inputs["Metallic"].default_value = metal
    if emit:
        b.inputs["Emission Color"].default_value = lin(color)
        b.inputs["Emission Strength"].default_value = emit
    if glass:  # clear toy plastic: cheap to render, never black
        b.inputs["Alpha"].default_value = .28
    _m[key] = m
    return m


def two_tone(a, b):
    """Material that switches from a to b where the vertex value 'mask' passes 0.5, with a crisp edge."""
    m = mat(a).copy()
    n, l = m.node_tree.nodes, m.node_tree.links
    at = n.new("ShaderNodeAttribute"); at.attribute_name = "mask"
    r = n.new("ShaderNodeValToRGB")
    r.color_ramp.elements[0].position, r.color_ramp.elements[1].position = .49, .51
    r.color_ramp.elements[0].color, r.color_ramp.elements[1].color = lin(a), lin(b)
    l.new(at.outputs["Fac"], r.inputs[0]); l.new(r.outputs[0], n["Principled BSDF"].inputs["Base Color"])
    return m


def obj(me, m, loc=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1), parent=None, smooth=True):
    o = bpy.data.objects.new("o", me)
    bpy.context.collection.objects.link(o)
    if m:
        me.materials.append(m)
    o.location, o.rotation_euler = loc, rot
    o.scale = (scale,) * 3 if isinstance(scale, (int, float)) else scale
    o.parent = parent
    if smooth and hasattr(me, "polygons"):
        for p in me.polygons:
            p.use_smooth = True
    return o


def group(loc=(0, 0, 0), rot=(0, 0, 0), scale=1.0, parent=None):
    return obj(None, None, loc, rot, scale, parent, False)


def _bm(fn):
    b = bmesh.new(); fn(b)
    me = bpy.data.meshes.new("x"); b.to_mesh(me); b.free()
    return me


def ball(m, loc, s, rot=(0, 0, 0), parent=None):
    return obj(_bm(lambda b: bmesh.ops.create_uvsphere(b, u_segments=48, v_segments=32, radius=1)), m, loc, rot, s, parent)


def cone(m, loc, r1, r2, h, rot=(0, 0, 0), parent=None, bevel=.04, seg=64, scale=(1, 1, 1)):
    """Cylinder or cone standing along local z, centred on loc."""
    o = obj(_bm(lambda b: bmesh.ops.create_cone(b, cap_ends=True, segments=seg, radius1=r1, radius2=r2, depth=h)), m, loc, rot, scale, parent)
    return soften(o, bevel)


def soften(o, w, seg=4):
    if w:
        b = o.modifiers.new("b", "BEVEL"); b.width, b.segments, b.limit_method, b.angle_limit = w, seg, "ANGLE", .6
        o.modifiers.new("n", "WEIGHTED_NORMAL")
    return o


def box(m, loc, size, rot=(0, 0, 0), parent=None, bevel=.08):
    def f(b):
        bmesh.ops.create_cube(b, size=1); bmesh.ops.scale(b, vec=size, verts=b.verts)
    return soften(obj(_bm(f), m, loc, rot, 1, parent), bevel, 5)


def lathe(m, prof, loc=(0, 0, 0), rot=(0, 0, 0), parent=None, seg=96, scale=1):
    """Turn a profile [(radius, z)...] around z."""
    vs = [(r * math.cos(a), r * math.sin(a), z) for r, z in prof for a in [2 * math.pi * i / seg for i in range(seg)]]
    fs = [(j * seg + i, j * seg + (i + 1) % seg, (j + 1) * seg + (i + 1) % seg, (j + 1) * seg + i) for j in range(len(prof) - 1) for i in range(seg)]
    me = bpy.data.meshes.new("l"); me.from_pydata(vs, [], fs); me.validate()
    return obj(me, m, loc, rot, scale, parent)


def tube(m, pts, r, parent=None, taper=None):
    """Smooth rope through the points; taper = radius factor per point."""
    cu = bpy.data.curves.new("t", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = r; cu.bevel_resolution = 10; cu.use_fill_caps = True; cu.resolution_u = 24
    s = cu.splines.new("BEZIER"); s.bezier_points.add(len(pts) - 1)
    for i, (b, p) in enumerate(zip(s.bezier_points, pts)):
        b.co = p; b.handle_left_type = b.handle_right_type = "AUTO"; b.radius = taper[i] if taper else 1
    o = obj(cu, m, parent=parent, smooth=False)
    for i in (0, -1):
        ball(m, pts[i], r * (taper[i] if taper else 1), parent=parent)
    return o


def plate(m, poly, thick, loc=(0, 0, 0), rot=(0, 0, 0), parent=None, bevel=.06):
    """Flat shape from (x, z) points, facing the camera."""
    def f(b):
        fc = b.faces.new([b.verts.new((x, 0, z)) for x, z in poly])
        r = bmesh.ops.extrude_face_region(b, geom=[fc])
        bmesh.ops.translate(b, vec=(0, thick, 0), verts=[v for v in r["geom"] if isinstance(v, bmesh.types.BMVert)])
        bmesh.ops.recalc_face_normals(b, faces=b.faces)
    return soften(obj(_bm(f), m, loc, rot, 1, parent, False), bevel)


def words(s, loc, height=None, width=None, face=WHITE, side=YELLOW, back=INK, depth=.45, rot=(0, 0, 0), parent=None, outline=.13, tight=.97, thin=0.0):
    """Chunky 3D lettering. height = capital height, or width = total width. The dark backing keeps it readable on any colour."""
    g = group(loc, rot, 1, parent)

    def make(off, ext):
        cu = bpy.data.curves.new("w", "FONT"); cu.body = s; cu.font = bpy.data.fonts.load(FONT, check_existing=True)
        cu.align_x = "CENTER"; cu.space_character = tight; cu.extrude = ext; cu.offset = off; cu.bevel_depth = .004 if thin else .018; cu.bevel_resolution = 3; cu.resolution_u = 10
        o = bpy.data.objects.new("w", cu); bpy.context.collection.objects.link(o); bpy.context.view_layer.update()
        return o
    t = make(0, .1); w0 = t.dimensions.x; bpy.data.objects.remove(t)
    k = width / w0 if width else height / .7
    if width and height:
        k = min(k, height / .7)
    for off, ext, y, face_c in ((-thin, depth / k / 2, 0, face), (outline / k, depth / k / 2 * .8, depth * .55, None)):
        if face_c is None and not back:
            continue
        o = make(off, ext)
        me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o)
        me.materials.clear()
        q = obj(me, None, (0, y, 0), (math.pi / 2, 0, 0), k, g, False)
        if face_c:
            me.materials.append(mat(face, .3, .5)); me.materials.append(mat(side, .35, .3))
            for p in me.polygons:
                p.material_index = 0 if p.normal.z > .9 else 1
        else:
            me.materials.append(mat(back, .5, .2))
    return g


def coin(loc, r=.5, rot=(0, 0, 0), sign="€", parent=None):
    g = group(loc, rot, 1, parent); gold = mat("#FFB800", .22, .5, .55)
    cone(gold, (0, 0, 0), r, r, r * .26, (math.pi / 2, 0, 0), g, r * .07)
    cone(mat("#FFD84A", .25, .5, .4), (0, -.02, 0), r * .8, r * .8, r * .28, (math.pi / 2, 0, 0), g, r * .03)
    if sign:
        words(sign, (0, -r * .20, -r * .49), height=r * 1.12, face="#8A3A00", side="#C97800", back=None, depth=r * .14, thin=.028, parent=g)
    return g


# ---------- the Fox ----------
def _head(d):
    x, y, z = d
    X = x * 1.28 * (1 + .20 * math.exp(-((z + .12) / .36) ** 2))
    if z < -.2:
        X *= 1 - .42 * min(1, (-.2 - z) / .8)
    Y = y * 1.0
    a = math.acos(max(-1, min(1, Vector((0, -.93, -.36)).normalized().dot(Vector(d)))))
    b = math.exp(-(a / .40) ** 2)
    return Vector((X, Y - .62 * b, z * 1.05 - .10 * b))


def fox(loc, scale=1.0, look=(0, 0), lh=(-1.9, -.6, .4), rh=(1.9, -.6, .4), mood="sly", turn=0.0, tilt=0.0, tail=1, elbow=(1.0, 1.0), wink=False, body=True):
    """The Fox, standing with the middle of her chest at loc. lh/rh = hands (x, depth, z) from the chest. look = (-1..1, -1..1)."""
    root = group(loc, (0, 0, 0), scale)
    org, crm, ink = mat(ORANGE), mat(CREAM), mat(INK, .25, .6)
    paw = mat("#8E1230", .35, .4)
    H = group((0, -.25, 2.05), (0, tilt, turn), 1.12, root)
    me = _bm(lambda b: bmesh.ops.create_uvsphere(b, u_segments=192, v_segments=128, radius=1))
    at = me.attributes.new("mask", "FLOAT", "POINT")
    for i, v in enumerate(me.vertices):
        d = v.co.copy(); ax = abs(d.x)
        edge = -.46 + .56 * min(1, max(0, (ax - .10) / .42)) ** .8 - .30 * max(0, ax - .62)
        at.data[i].value = .5 + max(-.5, min(.5, (edge - d.z) * 3)) if d.y < .35 else 0
        v.co = _head(d)
    obj(me, two_tone(ORANGE, CREAM), parent=H)
    for s in (-1, 1):
        # ears
        e = group((s * .80, .10, .98), (0, s * .34, 0), 1, H)
        cone(org, (0, 0, .28), .56, .07, 1.35, (0, 0, 0), e, .06, scale=(1, .55, 1))
        cone(ink, (0, 0, .80), .215, .075, .36, (0, 0, 0), e, .05, scale=(1, .56, 1))
        cone(mat("#8E1230"), (0, -.10, .12), .34, .05, .78, (.07, 0, 0), e, .03, scale=(1, .55, 1))
        # cheek tufts
        for k, (zz, ang, ln) in enumerate(((-.12, 1.75, .75), (-.42, 2.10, .62))):
            cone(crm, (s * (1.42 - .20 * k), .05, zz - .02), .30, .02, ln, (0, s * ang, 0), H, .02, scale=(1, .6, 1))
        # eyes
        p = _head(Vector((s * .43, -.86, .22)).normalized())
        E = group(p + Vector((0, .10, 0)), (0, 0, s * .22), 1, H)
        ball(mat(WHITE, .15, .8), (0, 0, 0), (.37, .20, .40), parent=E)
        lx, lz = look[0] * .11, look[1] * .11
        ball(mat("#FFA400", .12, 1), (lx - s * .04, -.115, lz - .02), (.225, .12, .245), parent=E)
        ball(mat("#2B0B1E", .12, 1), (lx * 1.25 - s * .04, -.165, lz * 1.25 - .02), (.135, .095, .165), parent=E)
        ball(mat(WHITE, .1, 1, emit=1.2), (lx - s * .04 + .07, -.245, lz + .08), (.062, .03, .062), parent=E)
        # sly lid
        lid = {"sly": .16, "wide": -.6, "happy": .3}[mood]
        if wink and s == 1:
            lid = 1.9
        cap = _bm(lambda b: (bmesh.ops.create_uvsphere(b, u_segments=48, v_segments=32, radius=1), bmesh.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], plane_co=(0, 0, 0), plane_no=(0, 0, 1), clear_inner=True)))
        if mood != "wide":
            obj(cap, mat("#E53A14"), (0, 0, .02), (lid * .75, s * -.24, 0), (.375, .225, .385), E)
        # brow
        bz = .54 if mood != "wide" else .70
        tilt_b = .20 if mood != "wide" else -.08
        tube(mat("#8E1230", .3, .5), [(-s * .34, -.20, bz - tilt_b), (0, -.25, bz - .02), (s * .34, -.13, bz + tilt_b * .55)], .072, E, (1, 1.15, .5))
    # nose and smirk
    ball(ink, (0, -1.60, -.36), (.23, .16, .165), parent=H)
    ball(mat(WHITE, .1, 1), (-.06, -1.735, -.30), (.05, .02, .03), parent=H)
    if mood == "wide":
        ball(mat("#7A0F2B", .4), (0, -1.36, -.84), (.17, .12, .20), parent=H)
    else:
        pts = [(-.42, -1.13, -.62), (-.20, -1.38, -.745), (0, -1.45, -.70), (.22, -1.38, -.74), (.50, -1.06, -.54)]
        tube(ink, pts, .045, H, (.6, 1, 1, 1, .7))
        cone(mat(WHITE, .15, .8), (.27, -1.33, -.80), .015, .065, .17, (.15, 0, 0), H, 0)
    # body
    if body:
        prof = [(0, 1.15), (.42, 1.12), (.66, .9), (.82, .4), (.98, -.4), (1.10, -1.2), (1.08, -1.9), (.85, -2.35), (0, -2.45)]
        b = lathe(org, prof, parent=root); b.scale = (1, .8, 1); b.modifiers.new("s", "SUBSURF").render_levels = 2
        ball(crm, (0, -.27, -.75), (.70, .66, 1.45), parent=root)
        ball(crm, (0, -.50, .72), (.55, .36, .42), parent=root)
        for s, h, el in ((-1, lh, elbow[0]), (1, rh, elbow[1])):
            sh = Vector((s * .68, -.05, .55)); hv = Vector(h); mid = (sh + hv) / 2 + Vector((s * .35 * el, .05, -.55 * el))
            tube(org, [sh, mid, hv], .27, root, (1.05, .95, .85))
            ball(paw, hv, .36, parent=root)
            for a in (-.7, 0, .7):
                ball(paw, hv + Vector((math.sin(a) * .26, -.14, math.cos(a) * .27)), .15, parent=root)
            ball(paw, (s * .55, -.45, -2.35), (.42, .58, .28), parent=root)
        if tail:
            q = [(0, .6, -1.9), (tail * 1.35, .9, -2.0), (tail * 2.15, 1.0, -1.0), (tail * 1.9, 1.0, .2), (tail * 2.25, .9, 1.05)]
            tube(org, q[:4], .62, root, (.35, .85, 1.18, 1.02))
            tube(crm, [q[3], (tail * 1.93, .98, .55), q[4]], .62, root, (1.03, .85, .08))
    return root


def person(loc, scale=1.0, skin="#FFC79A", hair="#F4F4F8", top="#1FA85A", cap=None, moustache=True, glasses=True, turn=0.0, tilt=0.0, happy=True):
    """A friendly toy person (head and shoulders to the floor). Always kind: only the Fox is sly."""
    root = group(loc, (0, 0, 0), scale); sk, hr, ink = mat(skin, .4, .2), mat(hair, .5, .1), mat(INK, .25, .6)
    b = lathe(mat(top, .5, .1), [(0, 1.05), (.45, 1.0), (.95, .7), (1.15, .1), (1.2, -1.2), (1.1, -2.3), (0, -2.35)], parent=root); b.scale = (1, .75, 1); b.modifiers.new("s", "SUBSURF").render_levels = 2
    H = group((0, -.1, 1.95), (0, tilt, turn), 1, root)
    ball(sk, (0, 0, 0), (1.12, 1.0, 1.12), parent=H); ball(sk, (0, -1.03, -.10), (.30, .28, .26), parent=H)
    for s in (-1, 1):
        ball(sk, (s * 1.10, .05, -.05), (.20, .16, .30), parent=H); ball(hr, (s * .95, .15, .22), (.32, .6, .46), parent=H)
        ball(mat("#FF8C7A", .5, .1), (s * .66, -.74, -.24), (.24, .12, .18), parent=H)
        if happy:
            tube(ink, [(s * .42 - .20, -.93, .16), (s * .42, -.98, .32), (s * .42 + .20, -.90, .16)], .055, H)
        else:
            ball(ink, (s * .42, -.93, .2), (.12, .08, .15), parent=H)
        tube(hr, [(s * .22, -.98, .60), (s * .44, -.96, .70), (s * .68, -.80, .58)], .085, H, (.8, 1, .5))
        if moustache:
            tube(hr, [(0, -1.12, -.36), (s * .32, -1.10, -.42), (s * .72, -.86, -.30)], .17, H, (.9, 1.1, .3))
        if glasses:
            bpy.ops.mesh.primitive_torus_add(major_radius=.33, minor_radius=.045, major_segments=64, minor_segments=16)
            o = bpy.context.object; o.data.materials.append(mat("#C2182B", .25, .6)); o.parent = H; o.location = (s * .42, -1.06, .2); o.rotation_euler = (math.pi / 2, 0, s * .2)
    tube(ink, [(-.30, -.88, -.60), (0, -.95, -.72), (.30, -.88, -.60)], .05, H)
    if cap:
        c = mat(cap, .6, .05)
        ball(c, (0, .08, .72), (1.22, 1.15, .50), (.12, 0, 0), H); ball(c, (0, -.85, .72), (.80, .55, .11), (-.12, 0, 0), H); ball(c, (0, .05, 1.22), (.12, .12, .08), parent=H)
    return root


def cup(loc, scale=1.0, rot=(0, 0, 0), color=WHITE, coffee="#5A2A12", band=RED, saucer=True):
    g = group(loc, rot, scale); w = mat(color, .15, .8)
    lathe(w, [(0, -1), (.55, -1), (.68, -.92), (1.0, -.3), (1.22, .55), (1.27, .95), (1.22, 1.0), (1.15, .95), (1.08, .5), (0, .4)], parent=g)
    lathe(mat(band, .2, .7), [(1.075, -.10), (1.115, -.08), (1.19, .22), (1.15, .24)], parent=g)
    cone(mat(coffee, .15, .9), (0, 0, .76), 1.12, 1.14, .06, parent=g, bevel=.02)
    tube(w, [(1.12, 0, .60), (1.75, 0, .52), (1.70, 0, -.15), (.98, 0, -.32)], .13, g)
    if saucer:
        lathe(w, [(0, -1.08), (.9, -1.08), (1.9, -.86), (1.95, -.80), (1.88, -.78), (.9, -.98), (0, -.98)], parent=g)
    return g


def flute(loc, scale=1.0, rot=(0, 0, 0)):
    g = group(loc, rot, scale); gl = mat("#FFFFFF", .05, 1, glass=True)
    lathe(gl, [(0, -1.5), (.55, -1.5), (.55, -1.45), (.07, -1.38), (.06, -.55), (.22, -.38), (.40, .2), (.42, 1.15), (.385, 1.15), (.36, .2), (.18, -.33), (0, -.40)], parent=g)
    lathe(mat("#FFC21A", .15, .5, emit=.5), [(0, -.36), (.17, -.30), (.345, .2), (.365, .80), (0, .80)], parent=g)
    rnd = random.Random(4)
    for _ in range(16):
        a, r = rnd.uniform(0, 6.3), rnd.uniform(.05, .30)
        ball(mat(WHITE, .3, .5), (r * math.cos(a), r * math.sin(a), .84), rnd.uniform(.07, .12), parent=g)
    return g


# ---------- the set ----------
def stage(wall, floor, disc=None, rays=None, glow="#FFFFFF", disc_at=(540, 1040, 4.4)):
    sc = bpy.context.scene
    wl = mat(wall, .7, 0, emit=.12)
    box(wl, (0, 9, 0), (60, .2, 60), bevel=0)
    box(mat(floor, .5, 0), (0, 0, -5.75), (60, 40, .5), bevel=0)
    if rays:
        r = mat(rays, .7, 0, emit=.12); c = px(disc_at[0], disc_at[1], 8.6)
        for i in range(9):
            a = 2 * math.pi * i / 9 + .17; w = .17
            pts = [(0, 0), (30 * math.cos(a - w), 30 * math.sin(a - w)), (30 * math.cos(a + w), 30 * math.sin(a + w))]
            plate(r, pts, .25, c, bevel=0)
    if disc:
        cone(mat(disc, .5, .1, emit=.35), px(disc_at[0], disc_at[1], 7), disc_at[2] * 1.17, disc_at[2] * 1.17, .7, (math.pi / 2, 0, 0), bevel=.12, seg=160)
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (1, .96, .95, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .55

    def area(loc, target, size, power, color):
        l = bpy.data.lights.new("a", "AREA"); l.size = size; l.energy = power; l.color = lin(color)[:3]
        o = bpy.data.objects.new("a", l); sc.collection.objects.link(o); o.location = loc
        o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    area((-9, -15, 13), (0, 0, 0), 6, 3300, "#FFF3E0")
    area((11, -10, 3), (0, 0, -1), 8, 900, glow)
    area((0, 5, 11), (0, 2, 0), 5, 700, glow)


def confetti(colors, n=26, seed=1, avoid=None, y=(330, 1500)):
    rnd = random.Random(seed); k = 0
    while k < n:
        x, yy = rnd.uniform(40, 1040), rnd.uniform(*y)
        if avoid and any(a < x < c and b < yy < d for a, b, c, d in avoid):
            continue
        c = mat(rnd.choice(colors), .3, .5); p = px(x, yy, rnd.uniform(1, 5)); r = [rnd.uniform(0, 3) for _ in range(3)]; s = rnd.uniform(.12, .22)
        ball(c, p, s) if k % 3 == 0 else box(c, p, (s * 2.4, s * 1.1, s * .5), r, bevel=.03)
        k += 1


def start():
    bpy.ops.wm.read_factory_settings(use_empty=True); _m.clear()


def render(out, draft=False):
    sc = bpy.context.scene
    bpy.ops.preferences.addon_enable(module="cycles")
    sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = 16 if draft else 40; sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 6; sc.cycles.transparent_max_bounces = 16; sc.cycles.caustics_reflective = sc.cycles.caustics_refractive = False
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, 50 if draft else 100
    sc.view_settings.view_transform = "Standard"; sc.view_settings.look = "None"
    cam = bpy.data.cameras.new("c"); cam.sensor_fit = "VERTICAL"; cam.angle = 2 * math.atan(9.6 / CAM)
    o = bpy.data.objects.new("c", cam); sc.collection.objects.link(o); o.location = (0, -CAM, 0); o.rotation_euler = (math.pi / 2, 0, 0); sc.camera = o
    sc.render.image_settings.file_format = "JPEG"; sc.render.image_settings.quality = 93
    sc.render.filepath = os.path.abspath(out); bpy.ops.render.render(write_still=True)


# ---- 1 Jan 2027, breakfast: croissant and hotel desk bell ----
def croissant(loc, scale=1.0, rot=(0, 0, 0)):
    g = group(loc, rot, scale); a = mat("#EEA040", .35, .6); b = mat("#C8721F", .38, .5)
    n = 7
    for i in range(n):
        k = i / (n - 1); ang = math.pi * (.12 + .76 * k); r = .2 + .5 * math.sin(k * math.pi)
        ball(a if i % 2 == 0 else b, (math.cos(ang) * 1.25, 0, math.sin(ang) * .9 - .3), (r * .62, r * .95, r), rot=(0, math.pi / 2 - ang, 0), parent=g)
    return g


def bell(loc, scale=1.0, rot=(0, 0, 0)):
    g = group(loc, rot, scale); gd = mat("#FFC21A", .16, .5, metal=1.0); ch = mat("#E8ECF5", .12, .5, metal=1.0)
    cone(mat("#1C2340", .3, .6), (0, 0, .1), 1.32, 1.32, .22, parent=g)
    lathe(gd, [(0, .2), (1.05, .2), (1.03, .45), (.92, .75), (.66, .98), (.35, 1.1), (0, 1.13)], parent=g)
    cone(ch, (0, 0, 1.3), .08, .08, .36, parent=g)
    ball(ch, (0, 0, 1.5), (.24, .24, .1), parent=g)
    return g


# ---- 2 Jan 2027: a warm paper bag of chestnuts, water bottles ----
def nut_bag(loc, scale=1.0, rot=(0, 0, 0)):
    g = group(loc, rot, scale); pap = mat("#F2D9A6", .7, .1); nut = mat("#7A3A16", .22, 1.0); nut2 = mat("#8E4A1E", .22, 1.0)
    lathe(pap, [(0, -1.6), (.08, -1.55), (1.05, .9), (1.1, 1.0), (1.0, 1.0), (0, .6)], parent=g)
    lathe(mat(RED, .4, .3), [(1.02, .72), (1.1, .72), (1.13, .9), (1.05, .9)], parent=g)
    rnd = random.Random(3)
    for i in range(7):
        a = i * 2 * math.pi / 7; r = .55 if i else 0
        ball(nut if i % 2 else nut2, (r * math.cos(a), r * math.sin(a), 1.05 + (.25 if i == 0 else rnd.uniform(0, .12))), (.36, .32, .3), (0, rnd.uniform(-.5, .5), a), parent=g)
        ball(mat("#E9C27A", .6, 0), (r * math.cos(a), r * math.sin(a) - .12, .88 + (.25 if i == 0 else 0)), (.26, .22, .1), parent=g)
    for i in range(3):
        ball(mat(WHITE, .9, 0, glass=True), (-.3 + i * .3, 0, 1.9 + i * .45), .28 + i * .08, parent=g)
    return g


def bottle(loc, scale=1.0, rot=(0, 0, 0), cap=BLUE, label="NATURALE", fizz=False):
    g = group(loc, rot, scale); gl = mat("#DDF4FF", .04, 1, glass=True)
    lathe(gl, [(0, -2.0), (.78, -2.0), (.86, -1.85), (.86, .55), (.55, 1.35), (.3, 1.85), (.3, 2.25), (0, 2.25)], parent=g)
    lathe(mat("#9ED8FF", .1, .6), [(0, -1.9), (.78, -1.9), (.78, .3), (0, .3)], parent=g)
    cone(mat(cap, .3, .6), (0, 0, 2.4), .36, .36, .35, parent=g, bevel=.05)
    lathe(mat(cap, .35, .4), [(.885, -1.1), (.89, -1.1), (.89, .0), (.885, .0)], parent=g)
    words(label, (0, -.93, -.55), width=1.45, face=WHITE, side=WHITE, back=None, depth=.06, parent=g)
    if fizz:
        rnd = random.Random(8)
        for i in range(12):
            ball(mat(WHITE, .2, .6), (rnd.uniform(-.5, .5), -.2, rnd.uniform(-1.7, .3)), rnd.uniform(.05, .11), parent=g)
    return g
