"""
BOROJO APOCALYPSE - ZOMBI Z02 "NEXUS" (futurista / cibernético)
Blender 5.3 (compatible 4.x)

Construye un zombi humanoide futurista con ropa rota, implantes
cibernéticos, esqueleto (armature) con pesos, y genera:

  - Z02_frontal.png    vista ortográfica frontal  (cámara en -Y)
  - Z02_espalda.png    vista ortográfica espalda  (cámara en +Y)
  - Z02_lateral.png    vista ortográfica lateral  (cámara en +X)
  - Z02_superior.png   vista ortográfica superior (plano Z, desde arriba)
  - Z02_cabeza_superior.png  primer plano de la cabeza desde arriba
  - Z02_presentacion.png     vista 3/4 en perspectiva
  - Z02_hoja_referencia.png  las 4 vistas juntas
  - NEXUS_Z02.blend / NEXUS_Z02.glb

Uso:
  - Blender: pestaña Scripting > Abrir este archivo > Run Script
  - Terminal: blender -b -P crear_zombie_z02.py

Convenciones: Z arriba, el zombi mira hacia -Y (igual que Z01),
1 unidad = 1 metro, altura ~1.86 m, pies en Z = 0.
Lado izquierdo del personaje = +X (huesos "_L").
"""

import bpy
import bmesh
import math
import os
import random
from mathutils import Vector, Matrix

# =====================================================
# OPCIONES
# =====================================================

RENDERIZAR_VISTAS = True       # renderiza las imágenes de referencia
CREAR_REFERENCIAS = True       # coloca las imágenes como fondos en la escena
EXPORTAR_GLB = True
MUESTRAS_RENDER = 48           # Cycles; súbelo para más calidad
RESOLUCION = 1024              # cada vista es cuadrada
ESCALA_ORTO = 2.2              # metros que cubre cada imagen (ancho y alto)
SEMILLA = 2077

random.seed(SEMILLA)

try:
    ROOT = os.path.dirname(os.path.abspath(__file__))
except NameError:
    ROOT = os.path.dirname(bpy.data.filepath) or os.path.expanduser("~")
if not os.path.isdir(ROOT):
    ROOT = os.path.dirname(bpy.data.filepath) or os.path.expanduser("~")
OUT = ROOT if os.path.basename(ROOT) == "zombie_z02_futurista" \
    else os.path.join(ROOT, "zombie_z02_futurista")
os.makedirs(OUT, exist_ok=True)

# =====================================================
# ESCENA LIMPIA
# =====================================================

if bpy.context.object and bpy.context.object.mode != "OBJECT":
    bpy.ops.object.mode_set(mode="OBJECT")
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)
for block in (bpy.data.meshes, bpy.data.materials, bpy.data.curves,
              bpy.data.cameras, bpy.data.lights, bpy.data.armatures):
    for item in list(block):
        if item.users == 0:
            block.remove(item)

scene = bpy.context.scene


def collection(name):
    c = bpy.data.collections.get(name) or bpy.data.collections.new(name)
    if c.name not in scene.collection.children:
        scene.collection.children.link(c)
    return c


CHAR = collection("Z02_PERSONAJE")
PREVIEW = collection("Z02_PRESENTACION")


def move(obj, col=CHAR):
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)
    return obj

# =====================================================
# MATERIALES (solo Principled BSDF -> se exportan bien a GLB)
# =====================================================


def material(name, color, metallic=0.0, roughness=0.6,
             emission=None, strength=0.0):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*color, 1)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    if emission:
        sock = bsdf.inputs.get("Emission Color") or bsdf.inputs.get("Emission")
        if sock:
            sock.default_value = (*emission, 1)
        st = bsdf.inputs.get("Emission Strength")
        if st:
            st.default_value = strength
    return m


SKIN = material("Z02_Piel", (0.16, 0.2, 0.14), roughness=0.55)
SKIN_DARK = material("Z02_Piel_Necrosis", (0.05, 0.06, 0.04), roughness=0.6)
WOUND = material("Z02_Herida", (0.22, 0.015, 0.02), roughness=0.3)
BRAIN = material("Z02_Cerebro", (0.42, 0.12, 0.15), roughness=0.35)
BONE_M = material("Z02_Hueso_Dientes", (0.62, 0.57, 0.45), roughness=0.5)
DARK = material("Z02_Cavidad", (0.006, 0.005, 0.005), roughness=0.9)
CLOTH = material("Z02_Traje", (0.025, 0.045, 0.055), roughness=0.85)
CLOTH_2 = material("Z02_Pantalon", (0.04, 0.038, 0.035), roughness=0.9)
METAL = material("Z02_Metal", (0.32, 0.34, 0.38), metallic=1.0, roughness=0.3)
METAL_DARK = material("Z02_Metal_Oscuro", (0.04, 0.045, 0.05),
                      metallic=0.85, roughness=0.42)
RUST = material("Z02_Metal_Oxidado", (0.18, 0.08, 0.035),
                metallic=0.6, roughness=0.75)
GLOW_GREEN = material("Z02_Neon_Biohazard", (0.1, 0.6, 0.05),
                      emission=(0.25, 1.0, 0.1), strength=6)
GLOW_GREEN_SOFT = material("Z02_Fluido_Celula", (0.08, 0.4, 0.04),
                           emission=(0.25, 1.0, 0.1), strength=2.0)
GLOW_CYAN = material("Z02_Neon_Cian", (0.0, 0.4, 0.5),
                     emission=(0.0, 0.85, 1.0), strength=5)
GLOW_RED = material("Z02_Optico_Rojo", (0.5, 0.0, 0.0),
                    emission=(1.0, 0.05, 0.02), strength=10)

# =====================================================
# ESQUELETO (definido antes: las piezas se pesan contra él)
# =====================================================

BONES = {
    # nombre: (cabeza, cola, padre)
    "Root": ((0, 0, 0), (0, 0, 0.25), None),
    "Hips": ((0, 0, 0.95), (0, 0, 1.08), "Root"),
    "Spine": ((0, 0, 1.08), (0, -0.005, 1.28), "Hips"),
    "Chest": ((0, -0.005, 1.28), (0, -0.015, 1.50), "Spine"),
    "Neck": ((0, -0.02, 1.52), (0, -0.04, 1.62), "Chest"),
    "Head": ((0, -0.04, 1.62), (0, -0.05, 1.88), "Neck"),
}
for s, sd in ((1, "L"), (-1, "R")):
    BONES.update({
        "Shoulder_" + sd: ((s * 0.05, -0.01, 1.45), (s * 0.20, 0, 1.45), "Chest"),
        "UpperArm_" + sd: ((s * 0.21, 0, 1.44), (s * 0.36, -0.01, 1.18), "Shoulder_" + sd),
        "Forearm_" + sd: ((s * 0.36, -0.01, 1.18), (s * 0.46, -0.08, 0.96), "UpperArm_" + sd),
        "Hand_" + sd: ((s * 0.46, -0.08, 0.96), (s * 0.49, -0.11, 0.80), "Forearm_" + sd),
        "Thigh_" + sd: ((s * 0.105, 0, 0.95), (s * 0.115, -0.01, 0.52), "Hips"),
        "Shin_" + sd: ((s * 0.115, -0.01, 0.52), (s * 0.12, 0.01, 0.11), "Thigh_" + sd),
        "Foot_" + sd: ((s * 0.12, 0.01, 0.11), (s * 0.12, -0.13, 0.03), "Shin_" + sd),
    })


def P(name, t):
    """Punto a lo largo de un hueso (t=0 cabeza, t=1 cola)."""
    h, tl, _ = BONES[name]
    return Vector(h).lerp(Vector(tl), t)


TORSO_B = ["Hips", "Spine", "Chest", "Neck"]
HEAD_B = ["Head", "Neck"]


def arm_b(sd):
    return ["Shoulder_" + sd, "UpperArm_" + sd, "Forearm_" + sd, "Hand_" + sd]


def leg_b(sd):
    return ["Hips", "Thigh_" + sd, "Shin_" + sd, "Foot_" + sd]

# =====================================================
# PRIMITIVAS
# =====================================================


def finish(o, mat, bones=None, smooth=True, subdiv=0):
    o.data.materials.clear()
    o.data.materials.append(mat)
    if smooth:
        for p in o.data.polygons:
            p.use_smooth = True
    if subdiv:
        m = o.modifiers.new("Subdiv", "SUBSURF")
        m.levels = subdiv
        m.render_levels = subdiv
    o["z_bones"] = ",".join(bones) if bones else ""
    return move(o)


def sphere(name, loc, scale, mat, bones=None, rot=(0, 0, 0), seg=20, rings=12):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=rings,
                                         location=loc, rotation=rot)
    o = bpy.context.object
    o.name = name
    o.scale = scale
    return finish(o, mat, bones)


def box(name, loc, dims, mat, bones=None, rot=(0, 0, 0), bevel=0.006):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    o = bpy.context.object
    o.name = name
    o.scale = dims
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel:
        b = o.modifiers.new("Bisel", "BEVEL")
        b.width = bevel
        b.segments = 2
    return finish(o, mat, bones, smooth=False)


def rod(name, a, b, radius, mat, bones=None, verts=10, radius2=None):
    a, b = Vector(a), Vector(b)
    d = b - a
    bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=radius,
                                    radius2=radius if radius2 is None else radius2,
                                    depth=d.length, location=(a + b) / 2)
    o = bpy.context.object
    o.name = name
    o.rotation_mode = "QUATERNION"
    o.rotation_quaternion = d.to_track_quat("Z", "Y")
    return finish(o, mat, bones)


def disc(name, loc, normal, radius, depth, mat, bones=None, verts=16):
    n = Vector(normal).normalized()
    a = Vector(loc) - n * depth / 2
    return rod(name, a, a + n * depth, radius, mat, bones, verts)


def ring(name, loc, normal, radius, thick, mat, bones=None):
    bpy.ops.mesh.primitive_torus_add(major_radius=radius, minor_radius=thick,
                                     major_segments=20, minor_segments=6,
                                     location=loc)
    o = bpy.context.object
    o.name = name
    o.rotation_mode = "QUATERNION"
    o.rotation_quaternion = Vector(normal).to_track_quat("Z", "Y")
    return finish(o, mat, bones)


def cable(name, points, radius, mat, bones=None):
    """Cable curvo: curva bezier con bisel convertida a malla."""
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = radius
    cu.bevel_resolution = 2
    cu.resolution_u = 6
    sp = cu.splines.new("BEZIER")
    sp.bezier_points.add(len(points) - 1)
    for bp, p in zip(sp.bezier_points, points):
        bp.co = p
        bp.handle_left_type = bp.handle_right_type = "AUTO"
    o = bpy.data.objects.new(name, cu)
    scene.collection.objects.link(o)
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.convert(target="MESH")
    o = bpy.context.object
    return finish(o, mat, bones)


def tube(name, centers, radii, mat, bones=None, segs=16, cap_start=False,
         cap_end=False, ragged_start=0.0, ragged_end=0.0, holes=(),
         hole_prob=0.0, thickness=0.0, subdiv=1, seed=0, tear_teeth=0.35):
    """
    Tubo elíptico a lo largo de una polilínea.
      radii: float o (rx, ry) por centro.
      ángulo 0 = eje u (+X en tubos verticales), pi/2 = +Y (espalda),
      3pi/2 = -Y (frente).
      holes: (t, ángulo, medio_t, medio_ángulo) -> agujeros/rasgaduras.
      ragged_*: borde desgarrado (desplazamiento irregular + dientes).
    """
    rnd = random.Random(SEMILLA + seed)
    C = [Vector(c) for c in centers]
    R = [(r, r) if isinstance(r, (int, float)) else r for r in radii]
    n = len(C)
    bm = bmesh.new()
    rings_v = []
    for i, c in enumerate(C):
        if i == 0:
            t = C[1] - C[0]
        elif i == n - 1:
            t = C[-1] - C[-2]
        else:
            t = C[i + 1] - C[i - 1]
        t.normalize()
        ref = Vector((0, 1, 0)) if abs(t.dot(Vector((0, 1, 0)))) < 0.9 else Vector((1, 0, 0))
        u = ref.cross(t).normalized()
        if u.dot(Vector((1, 0, 0))) < -0.3 or (abs(u.x) < 0.3 and u.z > 0):
            u = -u
        v = t.cross(u).normalized()
        rx, ry = R[i]
        ring_v = []
        for k in range(segs):
            a = 2 * math.pi * k / segs
            p = c + u * (rx * math.cos(a)) + v * (ry * math.sin(a))
            if i == 0 and ragged_start:
                p += t * rnd.uniform(-0.15, 1.0) * ragged_start
            if i == n - 1 and ragged_end:
                p -= t * rnd.uniform(-0.15, 1.0) * ragged_end
            ring_v.append(bm.verts.new(p))
        rings_v.append(ring_v)

    kill = []
    for i in range(n - 1):
        for k in range(segs):
            f = bm.faces.new((rings_v[i][k], rings_v[i][(k + 1) % segs],
                              rings_v[i + 1][(k + 1) % segs], rings_v[i + 1][k]))
            tt = (i + 0.5) / (n - 1)
            aa = 2 * math.pi * (k + 0.5) / segs
            dead = False
            for (ht, ha, hdt, hda) in holes:
                da = math.atan2(math.sin(aa - ha), math.cos(aa - ha))
                q = (abs(tt - ht) / hdt) ** 2 + (abs(da) / hda) ** 2
                if q < 1.0 + rnd.uniform(-0.35, 0.25):
                    dead = True
            if 0 < i < n - 2 and rnd.random() < hole_prob:
                dead = True
            if ragged_end and i == n - 2 and rnd.random() < tear_teeth:
                dead = True
            if ragged_start and i == 0 and rnd.random() < tear_teeth:
                dead = True
            if dead:
                kill.append(f)
    if cap_start:
        bm.faces.new(list(reversed(rings_v[0])))
    if cap_end:
        bm.faces.new(rings_v[-1])
    if kill:
        bmesh.ops.delete(bm, geom=kill, context="FACES_ONLY")
        loose = [v for v in bm.verts if not v.link_faces]
        bmesh.ops.delete(bm, geom=loose, context="VERTS")
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    scene.collection.objects.link(o)
    if thickness:
        s = o.modifiers.new("Grosor", "SOLIDIFY")
        s.thickness = thickness
        s.offset = 1.0
    # Solidify va antes que Subdiv: bordes de tela suaves
    return finish(o, mat, bones, subdiv=subdiv)


def limb(a, b, n=5):
    a, b = Vector(a), Vector(b)
    return [a.lerp(b, i / (n - 1)) for i in range(n)]

# =====================================================
# CUERPO (PIEL)
# =====================================================

TORSO_Z = [0.88, 0.96, 1.06, 1.18, 1.30, 1.40, 1.47, 1.52]
TORSO_Y = [0.0, 0.0, 0.0, 0.005, 0.0, -0.005, -0.01, -0.02]
TORSO_R = [(0.15, 0.10), (0.165, 0.11), (0.14, 0.095), (0.15, 0.10),
           (0.18, 0.115), (0.195, 0.105), (0.15, 0.085), (0.065, 0.06)]
tube("Torso_Piel", [(0, y, z) for y, z in zip(TORSO_Y, TORSO_Z)], TORSO_R,
     SKIN, TORSO_B, segs=20, cap_start=True, cap_end=True, subdiv=1)

tube("Cuello", [(0, -0.015, 1.48), (0, -0.03, 1.57), (0, -0.045, 1.66)],
     [0.052, 0.046, 0.048], SKIN, ["Chest", "Neck", "Head"], segs=12,
     cap_start=True, cap_end=True)

# Costillas visibles (bajo la rasgadura del traje, lado izquierdo frontal)


def torso_r(z):
    """Radios (rx, ry) del torso interpolados a la altura z."""
    for i in range(len(TORSO_Z) - 1):
        if TORSO_Z[i] <= z <= TORSO_Z[i + 1]:
            f = (z - TORSO_Z[i]) / (TORSO_Z[i + 1] - TORSO_Z[i])
            return tuple(a + (b - a) * f for a, b in zip(TORSO_R[i], TORSO_R[i + 1]))
    return TORSO_R[-1]


# Cavidad oscura + costillas sobre la superficie (bajo la rasgadura)
sphere("Cavidad_Abdomen", (0.085, -0.085, 1.18), (0.06, 0.03, 0.085),
       SKIN_DARK, ["Spine"], rot=(0, 0, math.radians(-35)))
for i, z in enumerate((1.11, 1.16, 1.21, 1.26)):
    rx, ry = torso_r(z)
    pts = []
    for k in range(5):
        a = math.radians(-105 + k * 15)
        pts.append((math.cos(a) * (rx + 0.004), math.sin(a) * (ry + 0.006),
                    z - 0.006 * k))
    cable("Costilla_%d" % i, pts, 0.0065, BONE_M, ["Spine", "Chest"])
sphere("Herida_Abdomen", (0.06, -0.095, 1.09), (0.03, 0.015, 0.035), WOUND,
       ["Spine"], rot=(0, 0, math.radians(-30)))
sphere("Herida_Abdomen_Glow", (0.105, -0.07, 1.14), (0.012, 0.01, 0.016),
       GLOW_GREEN, ["Spine"])

# ---------- Piernas ----------
for s, sd in ((1, "L"), (-1, "R")):
    tube("Muslo_" + sd, limb(P("Thigh_" + sd, 0), P("Thigh_" + sd, 1), 5),
         [0.085, 0.082, 0.072, 0.062, 0.052], SKIN, leg_b(sd), segs=12,
         cap_start=True, cap_end=True)
    sphere("Rodilla_" + sd, P("Shin_" + sd, 0) + Vector((0, -0.012, 0)),
           (0.05, 0.05, 0.055), SKIN, leg_b(sd))
    tube("Espinilla_" + sd, limb(P("Shin_" + sd, 0), P("Shin_" + sd, 0.95), 5),
         [0.05, 0.052, 0.046, 0.038, 0.034], SKIN, leg_b(sd), segs=12,
         cap_start=True, cap_end=True)

# ---------- Brazos ----------
for s, sd in ((1, "L"), (-1, "R")):
    sphere("Hombro_" + sd, P("UpperArm_" + sd, 0), (0.06, 0.058, 0.058),
           SKIN, arm_b(sd))
    tube("Brazo_" + sd, limb(P("UpperArm_" + sd, 0), P("UpperArm_" + sd, 1), 5),
         [0.055, 0.052, 0.046, 0.04, 0.036], SKIN, arm_b(sd), segs=12,
         cap_start=True, cap_end=True)
    sphere("Codo_" + sd, P("Forearm_" + sd, 0), (0.037, 0.037, 0.037),
           SKIN, arm_b(sd))

# Antebrazo IZQUIERDO: orgánico, piel podrida y hueso expuesto
tube("Antebrazo_L", limb(P("Forearm_L", 0), P("Forearm_L", 1), 5),
     [0.037, 0.04, 0.035, 0.03, 0.027], SKIN, arm_b("L"), segs=12,
     cap_start=True, cap_end=True, holes=[(0.55, math.pi * 1.5, 0.22, 0.9)])
rod("Cubito_Expuesto_L", P("Forearm_L", 0.3) + Vector((0, -0.005, 0)),
    P("Forearm_L", 0.8) + Vector((0, -0.005, 0)), 0.011, BONE_M, arm_b("L"))
sphere("Carne_Antebrazo_L", P("Forearm_L", 0.55), (0.026, 0.026, 0.05), WOUND,
       arm_b("L"), rot=(math.radians(-20), math.radians(18), 0))
sphere("Necrosis_Brazo_L", P("UpperArm_L", 0.45) + Vector((0.012, -0.03, 0)),
       (0.03, 0.022, 0.05), SKIN_DARK, arm_b("L"))

# Mano izquierda: garra orgánica
hl = P("Hand_L", 0.25)
sphere("Palma_L", hl, (0.022, 0.04, 0.05), SKIN, arm_b("L"),
       rot=(math.radians(-15), 0, math.radians(15)))
for f in range(4):
    base = hl + Vector((-0.005 + 0.006 * f, -0.028 + 0.018 * f, -0.04))
    mid = base + Vector((0.006, -0.012, -0.045))
    tip = mid + Vector((-0.002, -0.022, -0.028))
    rod("Dedo_L%d" % f, base, mid, 0.0075, SKIN, arm_b("L"), verts=8)
    rod("Falange_L%d" % f, mid, tip, 0.0065, SKIN, arm_b("L"), verts=8)
    rod("Una_L%d" % f, tip, tip + Vector((-0.003, -0.012, -0.01)), 0.004, DARK,
        arm_b("L"), verts=6, radius2=0.0005)
rod("Pulgar_L", hl + Vector((-0.012, -0.035, -0.01)),
    hl + Vector((-0.02, -0.06, -0.05)), 0.008, SKIN, arm_b("L"), verts=8)

# Antebrazo DERECHO: prótesis cibernética
f0, f1 = P("Forearm_R", 0.05), P("Forearm_R", 0.95)
rod("Cibernetico_Hueso_R", f0, f1, 0.014, METAL, arm_b("R"), verts=12)
for i, t in enumerate((0.12, 0.42, 0.72)):
    a = P("Forearm_R", t)
    b = P("Forearm_R", t + 0.2)
    rod("Ciber_Placa_R%d" % i, a, b, 0.036 - 0.004 * i, METAL_DARK, arm_b("R"),
        verts=8, radius2=0.032 - 0.004 * i)
    ring("Ciber_Anillo_R%d" % i, b, f1 - f0, 0.03 - 0.004 * i, 0.004,
         GLOW_CYAN, arm_b("R"))
for k, off in enumerate((Vector((0.03, -0.02, 0)), Vector((-0.012, 0.03, 0)))):
    rod("Piston_R%d" % k, f0 + off, f1 + off * 0.7, 0.006, METAL, arm_b("R"), verts=8)
    rod("Piston_Cilindro_R%d" % k, f0 + off, f0.lerp(f1, 0.5) + off * 0.85,
        0.009, METAL_DARK, arm_b("R"), verts=8)

hr = P("Hand_R", 0.25)
box("Palma_R", hr, (0.025, 0.07, 0.075), METAL_DARK, arm_b("R"),
    rot=(math.radians(-15), 0, math.radians(-15)))
disc("Palma_Nucleo_R", hr + Vector((0.014, -0.0, 0)), (1, 0, 0), 0.014, 0.004,
     GLOW_CYAN, arm_b("R"))
for f in range(4):
    base = hr + Vector((0.005 - 0.006 * f, -0.028 + 0.018 * f, -0.04))
    mid = base + Vector((-0.004, -0.014, -0.045))
    tip = mid + Vector((0.002, -0.022, -0.03))
    rod("Dedo_R%d" % f, base, mid, 0.0068, METAL, arm_b("R"), verts=8)
    sphere("Nudillo_R%d" % f, mid, (0.0085,) * 3, METAL_DARK, arm_b("R"), seg=10, rings=6)
    rod("Falange_R%d" % f, mid, tip, 0.006, METAL, arm_b("R"), verts=8, radius2=0.0035)
rod("Pulgar_R", hr + Vector((0.012, -0.035, -0.01)),
    hr + Vector((0.02, -0.06, -0.05)), 0.0075, METAL, arm_b("R"), verts=8)

# =====================================================
# CABEZA
# =====================================================

sphere("Craneo", (0, -0.035, 1.745), (0.096, 0.112, 0.118), SKIN, HEAD_B, seg=28, rings=16)
sphere("Cara", (0, -0.08, 1.685), (0.078, 0.07, 0.068), SKIN, HEAD_B)
sphere("Pomulo_L", (0.048, -0.112, 1.70), (0.026, 0.022, 0.018), SKIN, HEAD_B)
sphere("Pomulo_R", (-0.048, -0.112, 1.70), (0.026, 0.022, 0.018), SKIN, HEAD_B)
sphere("Ceja", (0, -0.125, 1.758), (0.082, 0.028, 0.02), SKIN, HEAD_B)
sphere("Mandibula", (0, -0.085, 1.612), (0.062, 0.062, 0.03), SKIN, HEAD_B,
       rot=(math.radians(14), 0, 0))
sphere("Boca", (0, -0.128, 1.632), (0.04, 0.018, 0.018), DARK, HEAD_B)
for i in range(7):
    x = -0.03 + 0.01 * i
    y = -0.142 + 0.006 * abs(x) * 20 * 0.5
    box("Diente_Sup_%d" % i, (x, y, 1.642), (0.0075, 0.006, 0.012 + 0.004 * (i % 2)),
        BONE_M, HEAD_B, bevel=0.0015)
    if i % 2 == 0:
        box("Diente_Inf_%d" % i, (x, y + 0.004, 1.621), (0.0072, 0.006, 0.01),
            BONE_M, HEAD_B, bevel=0.0015)
sphere("Ojera_L", (0.04, -0.125, 1.712), (0.026, 0.012, 0.012), SKIN_DARK, HEAD_B)
sphere("Mancha_Mejilla_L", (0.06, -0.1, 1.67), (0.018, 0.02, 0.022), SKIN_DARK, HEAD_B)
sphere("Herida_Labio", (0.028, -0.132, 1.645), (0.014, 0.01, 0.01), WOUND, HEAD_B)
sphere("Necrosis_Cuello", (0.03, -0.055, 1.56), (0.025, 0.02, 0.035), SKIN_DARK,
       ["Neck"])
sphere("Necrosis_Muslo_L", P("Thigh_L", 0.9) + Vector((0.02, -0.04, 0)),
       (0.03, 0.02, 0.04), SKIN_DARK, leg_b("L"))
sphere("Nariz_Podrida", (0, -0.142, 1.70), (0.016, 0.01, 0.02), DARK, HEAD_B)

# Ojo izquierdo: cuenca hundida con brillo enfermizo
sphere("Cuenca_L", (0.037, -0.13, 1.728), (0.026, 0.012, 0.019), DARK, HEAD_B)
sphere("Ojo_L", (0.037, -0.134, 1.727), (0.011, 0.008, 0.011), GLOW_GREEN, HEAD_B)

# Lado derecho: placa craneal metálica + óptica roja
bpy.ops.mesh.primitive_uv_sphere_add(segments=28, ring_count=16,
                                     location=(0, -0.035, 1.745))
plate = bpy.context.object
plate.name = "Placa_Craneal_R"
plate.scale = (0.103, 0.119, 0.125)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
bm = bmesh.new()
bm.from_mesh(plate.data)
dead = [v for v in bm.verts if v.co.x > -0.005 or v.co.z < -0.02
        or (v.co.y < -0.06 and v.co.z < 0.015)]
bmesh.ops.delete(bm, geom=dead, context="VERTS")
bm.to_mesh(plate.data)
bm.free()
sol = plate.modifiers.new("Grosor", "SOLIDIFY")
sol.thickness = 0.006
finish(plate, METAL, HEAD_B)
for i, (y, z) in enumerate(((-0.10, 1.80), (-0.03, 1.855), (0.04, 1.835),
                            (0.07, 1.77), (-0.06, 1.835))):
    sphere("Remache_%d" % i, (-0.07 if abs(y) > 0.05 else -0.055, y, z),
           (0.007,) * 3, METAL_DARK, HEAD_B, seg=8, rings=5)
disc("Optico_Carcasa_R", (-0.038, -0.13, 1.73), (0, -1, 0), 0.025, 0.03,
     METAL_DARK, HEAD_B)
disc("Optico_Lente_R", (-0.038, -0.146, 1.73), (0, -1, 0), 0.015, 0.006,
     GLOW_RED, HEAD_B)
ring("Optico_Anillo_R", (-0.038, -0.146, 1.73), (0, -1, 0), 0.02, 0.003,
     METAL, HEAD_B)
disc("Oreja_Receptor_R", (-0.1, -0.03, 1.72), (-1, 0, 0), 0.026, 0.012,
     METAL_DARK, HEAD_B)
disc("Oreja_Led_R", (-0.107, -0.03, 1.72), (-1, 0, 0), 0.008, 0.004,
     GLOW_CYAN, HEAD_B)
rod("Antena_R", (-0.072, 0.03, 1.82), (-0.11, 0.07, 1.93), 0.004, METAL,
    HEAD_B, verts=6, radius2=0.002)
sphere("Antena_Punta_R", (-0.11, 0.07, 1.93), (0.007,) * 3, GLOW_RED, HEAD_B,
       seg=8, rings=5)
sphere("Oreja_L", (0.096, -0.025, 1.725), (0.012, 0.022, 0.03), SKIN_DARK, HEAD_B)

# Parte superior: cráneo abierto con chip neural (vista superior)
sphere("Cerebro_Expuesto", (0.035, -0.005, 1.845), (0.048, 0.062, 0.022),
       BRAIN, HEAD_B)
for i in range(3):
    cable("Pliegue_Cerebro_%d" % i,
          [(0.015 + 0.02 * i, -0.05, 1.862), (0.02 + 0.02 * i, 0, 1.868),
           (0.015 + 0.02 * i, 0.045, 1.86)], 0.004, WOUND, HEAD_B)
box("Chip_Neural", (0.03, 0.0, 1.872), (0.035, 0.045, 0.01), METAL_DARK,
    HEAD_B, bevel=0.002)
box("Chip_Neural_Led", (0.03, 0.0, 1.878), (0.022, 0.03, 0.004), GLOW_CYAN,
    HEAD_B, bevel=0.0)
for i in range(4):
    sphere("Grapa_Craneo_%d" % i, (0.085, -0.045 + 0.03 * i, 1.81 - 0.004 * i),
           (0.006, 0.012, 0.004), METAL, HEAD_B, seg=8, rings=5,
           rot=(0, math.radians(40), 0))
for i, x in enumerate((0.02, 0.04)):
    cable("Cable_Craneo_%d" % i,
          [(x, 0.02, 1.876), (x - 0.01, 0.08, 1.83), (x * 0.5, 0.115, 1.72),
           (0.0, 0.10, 1.60), (0.0, 0.11, 1.50)], 0.0055,
          METAL_DARK if i else RUST, ["Head", "Neck", "Chest"])

# =====================================================
# IMPLANTE DE COLUMNA (espalda)
# =====================================================

for i in range(9):
    z = 1.00 + i * 0.058
    y = 0.112 + 0.012 * math.sin(i / 8 * math.pi)
    box("Vertebra_%d" % i, (0, y, z), (0.05 - 0.002 * i, 0.03, 0.036),
        METAL_DARK, TORSO_B, bevel=0.006)
    box("Vertebra_Aleta_%d" % i, (0, y + 0.02, z), (0.012, 0.02, 0.03),
        METAL, TORSO_B, bevel=0.003)
    if i < 8:
        disc("Disco_Glow_%d" % i, (0, y, z + 0.029), (0, 0, 1), 0.015, 0.01,
             GLOW_GREEN, TORSO_B, verts=12)
for s in (1, -1):
    cable("Cable_Espalda_%d" % (s + 1),
          [(s * 0.035, 0.12, 0.98), (s * 0.05, 0.135, 1.18),
           (s * 0.04, 0.13, 1.38), (s * 0.02, 0.11, 1.52)], 0.006,
          RUST if s > 0 else METAL_DARK, TORSO_B)

# Célula de energía en la espalda (fuera del traje, con correa)
rod("Celula_Carcasa", (-0.10, 0.145, 1.22), (-0.10, 0.145, 1.40), 0.038,
    METAL_DARK, TORSO_B, verts=16)
rod("Celula_Fluido", (-0.10, 0.145, 1.245), (-0.10, 0.145, 1.375), 0.041,
    GLOW_GREEN_SOFT, TORSO_B, verts=16)
for z in (1.25, 1.31, 1.37):
    ring("Celula_Aro_%d" % int(z * 100), (-0.10, 0.145, z), (0, 0, 1), 0.042,
         0.004, METAL, TORSO_B)
cable("Celula_Manguera", [(-0.10, 0.145, 1.41), (-0.07, 0.15, 1.45),
                          (-0.02, 0.13, 1.44), (0.0, 0.12, 1.42)],
      0.007, METAL_DARK, TORSO_B)

# =====================================================
# ROPA ROTA
# =====================================================

# Chaqueta / traje táctico futurista
JK_Z = [0.95, 1.02, 1.10, 1.20, 1.30, 1.40, 1.47, 1.51]
JK_R = [(0.185, 0.13), (0.172, 0.123), (0.16, 0.117), (0.17, 0.12),
        (0.198, 0.135), (0.215, 0.127), (0.18, 0.11), (0.115, 0.095)]
tube("Chaqueta", [(0, y, z) for y, z in zip(TORSO_Y, JK_Z)], JK_R, CLOTH,
     TORSO_B, segs=24, ragged_start=0.06, thickness=0.008, hole_prob=0.04,
     holes=[(0.30, math.radians(305), 0.2, 0.5),      # abdomen izq. (costillas)
            (0.55, math.pi / 2, 0.55, 0.32),           # espalda: columna
            (0.68, math.radians(215), 0.08, 0.22)],    # pecho der. arañazo
     seed=1, tear_teeth=0.4)
tube("Cuello_Alto", [(0, -0.015, 1.49), (0, -0.025, 1.56)],
     [(0.088, 0.078), (0.075, 0.068)], CLOTH, ["Chest", "Neck"], segs=16,
     thickness=0.008, ragged_end=0.025, seed=2, holes=[(0.5, math.pi / 2, 0.8, 0.35)])

# Franja de neón del traje (rota)
tube("Franja_Neon_Pecho", [(0, 0.0, 1.335), (0, 0.0, 1.35)],
     [(0.211, 0.139), (0.214, 0.137)], GLOW_CYAN, ["Chest"], segs=48,
     hole_prob=0.0, holes=[(0.5, math.radians(305), 2, 0.6),
                           (0.5, math.pi / 2, 2, 0.4),
                           (0.5, math.radians(210), 2, 0.2)], subdiv=0, seed=3)
box("Placa_Pecho_L", (0.11, -0.128, 1.40), (0.06, 0.01, 0.04), METAL_DARK,
    ["Chest"], rot=(math.radians(-8), 0, math.radians(15)), bevel=0.004)
disc("Placa_Pecho_Led", (0.11, -0.135, 1.40), (0.25, -1, 0), 0.008, 0.004,
     GLOW_GREEN, ["Chest"])

# Manga derecha (rota a la altura del codo) + hombrera dañada
tube("Manga_R", limb(P("UpperArm_R", -0.12), P("UpperArm_R", 0.92), 5),
     [0.078, 0.072, 0.065, 0.058, 0.054], CLOTH, arm_b("R"), segs=14,
     thickness=0.007, ragged_end=0.05, hole_prob=0.07, seed=4)
tube("Manga_R_Neon", limb(P("UpperArm_R", 0.30), P("UpperArm_R", 0.34), 2),
     [0.07, 0.069], GLOW_CYAN, arm_b("R"), segs=24, subdiv=0,
     holes=[(0.5, 0.0, 2, 0.9)], seed=5)
bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=10,
                                     location=P("UpperArm_R", 0.02) + Vector((0, 0, 0.02)))
pad = bpy.context.object
pad.name = "Hombrera_R"
pad.scale = (0.09, 0.085, 0.07)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
bm = bmesh.new()
bm.from_mesh(pad.data)
bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -0.005 or
                           (v.co.x > 0.03 and v.co.y < -0.02)], context="VERTS")
bm.to_mesh(pad.data)
bm.free()
pad.modifiers.new("Grosor", "SOLIDIFY").thickness = 0.008
finish(pad, METAL_DARK, arm_b("R"))
for i in range(3):
    box("Hombrera_Placa_%d" % i, P("UpperArm_R", 0.18 + 0.12 * i) +
        Vector((-0.06, 0, 0.0)), (0.012, 0.07, 0.035), METAL, arm_b("R"),
        rot=(0, math.radians(-25), 0), bevel=0.003)

# Manga izquierda arrancada: solo queda un jirón en el hombro
tube("Manga_L_Jiron", limb(P("UpperArm_L", -0.12), P("UpperArm_L", 0.28), 3),
     [0.076, 0.072, 0.066], CLOTH, arm_b("L"), segs=14, thickness=0.007,
     ragged_end=0.06, seed=6, tear_teeth=0.55)
for i, (dy, ln) in enumerate(((-0.03, 0.13), (0.035, 0.09))):
    a = P("UpperArm_L", 0.22) + Vector((0.055, dy, 0))
    box("Tira_Tela_L%d" % i, a + Vector((0.008, 0, -ln / 2)), (0.006, 0.022, ln),
        CLOTH, arm_b("L"), rot=(0, math.radians(-14), math.radians(8 * i)),
        bevel=0.002)

# Pantalón: cadera + piernas
tube("Pantalon_Cadera", [(0, 0, 0.84), (0, 0, 0.92), (0, 0, 1.01)],
     [(0.185, 0.125), (0.18, 0.125), (0.19, 0.135)], CLOTH_2, ["Hips"],
     segs=24, thickness=0.008, seed=7)
tube("Cinturon", [(0, 0, 0.975), (0, 0, 1.0)], [(0.196, 0.14), (0.196, 0.14)],
     METAL_DARK, ["Hips"], segs=24, cap_start=False, subdiv=1, thickness=0.01)
box("Hebilla", (0, -0.145, 0.988), (0.05, 0.012, 0.03), METAL, ["Hips"])
disc("Hebilla_Led", (0, -0.152, 0.988), (0, -1, 0), 0.008, 0.004, GLOW_GREEN, ["Hips"])
box("Bolsa_Cinturon", (0.17, -0.06, 0.95), (0.04, 0.06, 0.07), CLOTH_2,
    ["Hips"], rot=(0, 0, math.radians(-30)), bevel=0.008)
box("Bolsa_Cinturon_2", (-0.16, 0.07, 0.95), (0.04, 0.07, 0.065), METAL_DARK,
    ["Hips"], rot=(0, 0, math.radians(25)), bevel=0.008)

# Pierna derecha: completa hasta la bota, con agujeros y rodillera
tube("Pantalon_R", limb(P("Thigh_R", -0.1), P("Shin_R", 0.82), 7),
     [0.108, 0.1, 0.088, 0.072, 0.066, 0.06, 0.058], CLOTH_2, leg_b("R"),
     segs=14, thickness=0.008, ragged_end=0.02, hole_prob=0.06,
     holes=[(0.3, math.radians(280), 0.07, 0.45)], seed=8)
bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10,
                                     location=P("Shin_R", 0.02) + Vector((0, -0.03, 0)))
kp = bpy.context.object
kp.name = "Rodillera_R"
kp.scale = (0.066, 0.045, 0.08)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
bm = bmesh.new()
bm.from_mesh(kp.data)
bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.y > 0.0], context="VERTS")
bm.to_mesh(kp.data)
bm.free()
kp.modifiers.new("Grosor", "SOLIDIFY").thickness = 0.01
finish(kp, METAL, leg_b("R"))
disc("Rodillera_Led", P("Shin_R", 0.02) + Vector((0, -0.077, 0)), (0, -1, 0),
     0.01, 0.004, GLOW_CYAN, leg_b("R"))

# Pierna izquierda: rota por encima de la rodilla
tube("Pantalon_L", limb(P("Thigh_L", -0.1), P("Thigh_L", 0.86), 5),
     [0.108, 0.1, 0.09, 0.08, 0.072], CLOTH_2, leg_b("L"), segs=14,
     thickness=0.008, ragged_end=0.09, hole_prob=0.05, seed=9, tear_teeth=0.5)
sphere("Herida_Rodilla_L", P("Shin_L", 0.0) + Vector((0.005, -0.04, 0.01)),
       (0.03, 0.02, 0.035), WOUND, leg_b("L"))
sphere("Necrosis_Espinilla_L", P("Shin_L", 0.45) + Vector((0.01, -0.035, 0)),
       (0.025, 0.02, 0.06), SKIN_DARK, leg_b("L"))
for i in range(3):
    ring("Abrazadera_Tibia_L%d" % i, P("Shin_L", 0.35 + 0.15 * i),
         P("Shin_L", 1) - P("Shin_L", 0), 0.05 - 0.004 * i, 0.006, METAL,
         leg_b("L"))

# Botas tecnológicas
for s, sd in ((1, "L"), (-1, "R")):
    x = s * 0.12
    tube("Cana_Bota_" + sd, [(x, 0.01, 0.06), (x, 0.01, 0.14), (x, 0.012, 0.24)],
         [(0.064, 0.07), (0.058, 0.062), (0.06, 0.062)], METAL_DARK, leg_b(sd),
         segs=16, cap_start=True, thickness=0.006,
         ragged_end=0.02 if sd == "L" else 0.0, seed=10 + s)
    box("Bota_Pie_" + sd, (x, -0.05, 0.05), (0.11, 0.24, 0.09), METAL_DARK,
        leg_b(sd), bevel=0.03)
    box("Suela_" + sd, (x, -0.045, 0.012), (0.12, 0.27, 0.024), RUST if sd == "L"
        else METAL, leg_b(sd), bevel=0.008)
    box("Bota_Neon_" + sd, (x, -0.17, 0.035), (0.085, 0.012, 0.012), GLOW_CYAN,
        leg_b(sd), bevel=0.0)
    box("Bota_Talon_" + sd, (x, 0.07, 0.07), (0.07, 0.03, 0.1), METAL, leg_b(sd),
        bevel=0.008)

# =====================================================
# ARMATURE + PESOS
# =====================================================

arm_data = bpy.data.armatures.new("Z02_Armature")
rig = bpy.data.objects.new("Z02_Armature", arm_data)
CHAR.objects.link(rig)
rig.show_in_front = True
bpy.ops.object.select_all(action="DESELECT")
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
for name, (h, t, par) in BONES.items():
    b = arm_data.edit_bones.new(name)
    b.head, b.tail = h, t
for name, (h, t, par) in BONES.items():
    if par:
        eb = arm_data.edit_bones[name]
        eb.parent = arm_data.edit_bones[par]
        eb.use_connect = (Vector(arm_data.edit_bones[par].tail) - Vector(h)).length < 1e-4
bpy.ops.object.mode_set(mode="OBJECT")


def seg_dist(p, a, b):
    ab = b - a
    t = max(0.0, min(1.0, (p - a).dot(ab) / ab.length_squared))
    return (p - a.lerp(b, t)).length


meshes = [o for o in CHAR.objects if o.type == "MESH"]
bpy.ops.object.select_all(action="DESELECT")
for o in meshes:
    o.select_set(True)
bpy.context.view_layer.objects.active = meshes[0]
bpy.ops.object.convert(target="MESH")          # aplica todos los modificadores
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)

for o in meshes:
    cands = [b for b in o.get("z_bones", "").split(",") if b] or \
        [b for b in BONES if b != "Root"]
    segs = {b: (Vector(BONES[b][0]), Vector(BONES[b][1])) for b in cands}
    groups = {b: o.vertex_groups.new(name=b) for b in cands}
    for v in o.data.vertices:
        ds = sorted((seg_dist(v.co, a, b), n) for n, (a, b) in segs.items())
        d0, n0 = ds[0]
        if len(ds) > 1:
            d1, n1 = ds[1]
            w0 = 1.0 / max(d0, 1e-4) ** 4
            w1 = 1.0 / max(d1, 1e-4) ** 4
            tot = w0 + w1
            groups[n0].add([v.index], w0 / tot, "REPLACE")
            if w1 / tot > 0.02:
                groups[n1].add([v.index], w1 / tot, "REPLACE")
        else:
            groups[n0].add([v.index], 1.0, "REPLACE")

bpy.ops.object.select_all(action="DESELECT")
for o in meshes:
    o.select_set(True)
body = [o for o in meshes if o.name == "Torso_Piel"][0]
bpy.context.view_layer.objects.active = body
bpy.ops.object.join()
body = bpy.context.object
body.name = "Z02_Nexus"
body.data.name = "Z02_Nexus_Mesh"
for k in list(body.keys()):
    del body[k]
bpy.ops.object.shade_smooth_by_angle(angle=math.radians(50)) \
    if hasattr(bpy.ops.object, "shade_smooth_by_angle") else None
body.parent = rig
mod = body.modifiers.new("Armature", "ARMATURE")
mod.object = rig

tris = sum(len(p.vertices) - 2 for p in body.data.polygons)
print("Triángulos del personaje:", tris)

# =====================================================
# PRESENTACIÓN: luces, mundo, regla, cámaras
# =====================================================

world = scene.world or bpy.data.worlds.new("World")
scene.world = world
world.use_nodes = True
wn = world.node_tree.nodes
wl = world.node_tree.links
wn.clear()
lp = wn.new("ShaderNodeLightPath")
bg_cam = wn.new("ShaderNodeBackground")
bg_cam.inputs["Color"].default_value = (0.012, 0.016, 0.024, 1)
bg_light = wn.new("ShaderNodeBackground")
bg_light.inputs["Color"].default_value = (0.55, 0.6, 0.68, 1)
bg_light.inputs["Strength"].default_value = 0.55
mix = wn.new("ShaderNodeMixShader")
outw = wn.new("ShaderNodeOutputWorld")
wl.new(lp.outputs["Is Camera Ray"], mix.inputs[0])
wl.new(bg_light.outputs[0], mix.inputs[1])
wl.new(bg_cam.outputs[0], mix.inputs[2])
wl.new(mix.outputs[0], outw.inputs[0])


def sun(name, rot, energy, color):
    ld = bpy.data.lights.new(name, "SUN")
    ld.energy = energy
    ld.color = color
    ld.angle = math.radians(8)
    o = bpy.data.objects.new(name, ld)
    o.rotation_euler = [math.radians(a) for a in rot]
    PREVIEW.objects.link(o)
    return o


sun("Sol_Principal", (50, 0, -25), 3.2, (1.0, 0.95, 0.88))
sun("Sol_Contra", (-55, 0, 160), 2.2, (0.45, 0.7, 1.0))
sun("Sol_Relleno_Verde", (75, 0, 110), 1.0, (0.35, 1.0, 0.45))

TEXT_MAT = material("Z02_Texto", (0.6, 0.8, 0.9), emission=(0.6, 0.85, 1.0),
                    strength=1.5)
GUIDE_MAT = material("Z02_Guia", (0.2, 0.25, 0.3), emission=(0.25, 0.32, 0.4),
                     strength=0.8)


def guide_box(name, loc, dims):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.object
    o.name = name
    o.scale = dims
    o.data.materials.append(GUIDE_MAT)
    o.visible_shadow = False
    return move(o, PREVIEW)


def ruler(prefix, axis_offset):
    """Regla de altura de 0 a 2 m con marcas cada 10 cm."""
    objs = []
    off = Vector(axis_offset)
    objs.append(guide_box(prefix + "_Barra", off + Vector((0, 0, 1.0)),
                          (0.006, 0.006, 2.0)))
    for i in range(21):
        w = 0.06 if i % 5 == 0 else 0.03
        objs.append(guide_box("%s_Marca_%02d" % (prefix, i),
                              off + Vector((0, 0, i * 0.1)), (w, w, 0.004)))
    objs.append(guide_box(prefix + "_Suelo", off * 0 + Vector((0, 0, -0.002)),
                          (2.2, 2.2, 0.004)))
    return objs


RULER_FRONT = ruler("Regla_Frontal", (0.85, 0.0, 0.0))
RULER_SIDE = ruler("Regla_Lateral", (0.0, 0.75, 0.0))


def text(name, body_txt, cam):
    cu = bpy.data.curves.new(name, "FONT")
    cu.body = body_txt
    cu.size = cam.data.ortho_scale * 0.022
    o = bpy.data.objects.new(name, cu)
    o.data.materials.append(TEXT_MAT)
    PREVIEW.objects.link(o)
    o.parent = cam
    if cam.data.type == "ORTHO":
        half = cam.data.ortho_scale / 2
        o.location = (-half * 0.96, half * 0.92, -1.0)
    else:
        o.location = (-0.33, 0.31, -1.0)
        cu.size = 0.018
    o.visible_shadow = False
    return o


def camera(name, loc, rot, ortho=ESCALA_ORTO, lens=None):
    cd = bpy.data.cameras.new(name)
    cd.clip_end = 100
    if lens:
        cd.type = "PERSP"
        cd.lens = lens
    else:
        cd.type = "ORTHO"
        cd.ortho_scale = ortho
    o = bpy.data.objects.new(name, cd)
    o.location = loc
    if rot == "AIM":
        o.rotation_euler = (Vector((0, 0, 1.0)) - Vector(loc)).to_track_quat(
            "-Z", "Y").to_euler()
    else:
        o.rotation_euler = [math.radians(a) for a in rot]
    PREVIEW.objects.link(o)
    return o


CZ = 0.95   # centro vertical de las vistas completas
VIEWS = [
    # archivo, cámara, etiqueta, objetos de guía visibles
    ("Z02_frontal", camera("Cam_Frontal", (0, -10, CZ), (90, 0, 0)),
     "Z02 NEXUS  -  FRONTAL  (-Y)", RULER_FRONT),
    ("Z02_espalda", camera("Cam_Espalda", (0, 10, CZ), (90, 0, 180)),
     "Z02 NEXUS  -  ESPALDA  (+Y)", RULER_FRONT),
    ("Z02_lateral", camera("Cam_Lateral", (10, 0, CZ), (90, 0, 90)),
     "Z02 NEXUS  -  LATERAL  (+X)", RULER_SIDE),
    ("Z02_superior", camera("Cam_Superior", (0, 0, 10), (0, 0, 0)),
     "Z02 NEXUS  -  SUPERIOR  (plano Z)", []),
    ("Z02_cabeza_superior", camera("Cam_Cabeza_Superior", (0, -0.02, 10),
                                   (0, 0, 0), ortho=0.45),
     "CABEZA - VISTA SUPERIOR (Z)", []),
    ("Z02_presentacion", camera("Cam_Presentacion", (1.45, -2.55, 1.4),
                                "AIM", lens=50),
     "BOROJO APOCALYPSE - Z02 NEXUS", []),
]
LABELS = {f: text("Etiqueta_" + f, lbl, cam) for f, cam, lbl, _ in VIEWS}
ALL_GUIDES = RULER_FRONT + RULER_SIDE

# =====================================================
# RENDER DE VISTAS
# =====================================================

scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = MUESTRAS_RENDER
scene.cycles.use_denoising = True
scene.render.resolution_x = RESOLUCION
scene.render.resolution_y = RESOLUCION
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGB"
scene.render.film_transparent = False
scene.view_settings.view_transform = "AgX" if "AgX" in [
    i.identifier for i in scene.view_settings.bl_rna.properties["view_transform"].enum_items
] else "Filmic"
scene.view_settings.look = "None"

rendered = {}
if RENDERIZAR_VISTAS:
    for fname, cam, _, guides in VIEWS:
        for f2, o in LABELS.items():
            o.hide_render = f2 != fname
        for g in ALL_GUIDES:
            g.hide_render = g not in guides
        scene.camera = cam
        path = os.path.join(OUT, fname + ".png")
        scene.render.filepath = path
        print("Renderizando", fname, "...")
        bpy.ops.render.render(write_still=True)
        rendered[fname] = path

    # Hoja de referencia: frontal | lateral | espalda | superior
    try:
        import numpy as np
        order = ["Z02_frontal", "Z02_lateral", "Z02_espalda", "Z02_superior"]
        tiles = []
        for f in order:
            img = bpy.data.images.load(rendered[f])
            w, h = img.size
            px = np.empty(w * h * 4, dtype=np.float32)
            img.pixels.foreach_get(px)
            tiles.append(px.reshape(h, w, 4))
            bpy.data.images.remove(img)
        sep = np.ones((tiles[0].shape[0], 6, 4), dtype=np.float32)
        sep[..., :3] = (0.05, 0.18, 0.22)
        row = [tiles[0]]
        for t in tiles[1:]:
            row += [sep, t]
        sheet = np.concatenate(row, axis=1)
        H, W = sheet.shape[:2]
        out = bpy.data.images.new("Z02_hoja", W, H)
        out.pixels.foreach_set(sheet.ravel())
        out.filepath_raw = os.path.join(OUT, "Z02_hoja_referencia.png")
        out.file_format = "PNG"
        out.save()
        print("Hoja de referencia guardada.")
    except Exception as e:
        print("No se pudo componer la hoja:", e)

# =====================================================
# IMÁGENES COMO REFERENCIA EN LA ESCENA (para modelar encima)
# =====================================================

if CREAR_REFERENCIAS:
    REFS = collection("Z02_REFERENCIAS")
    # archivo, posición, rotación, lado visible
    placements = [
        ("Z02_frontal", (0, 1.5, CZ), (90, 0, 0)),
        ("Z02_espalda", (0, -1.5, CZ), (90, 0, 180)),
        ("Z02_lateral", (-1.5, 0, CZ), (90, 0, 90)),
        ("Z02_superior", (0, 0, -0.5), (0, 0, 0)),
    ]
    for fname, loc, rot in placements:
        path = os.path.join(OUT, fname + ".png")
        if not os.path.exists(path):
            continue
        img = bpy.data.images.load(path, check_existing=True)
        e = bpy.data.objects.new("Ref_" + fname, None)
        e.empty_display_type = "IMAGE"
        e.data = img
        e.empty_display_size = ESCALA_ORTO
        e.empty_image_offset = (-0.5, -0.5)
        e.location = loc
        e.rotation_euler = [math.radians(a) for a in rot]
        e.empty_image_side = "FRONT"
        e.show_empty_image_perspective = False   # solo en vistas ortográficas
        e.use_empty_image_alpha = True
        e.color[3] = 0.5
        e.hide_select = True
        REFS.objects.link(e)

# =====================================================
# GUARDAR Y EXPORTAR
# =====================================================

scene.camera = [c for f, c, _, _ in VIEWS if f == "Z02_presentacion"][0]
for o in LABELS.values():
    o.hide_render = False

blend_file = os.path.join(OUT, "NEXUS_Z02.blend")
glb_file = os.path.join(OUT, "NEXUS_Z02.glb")
bpy.ops.wm.save_as_mainfile(filepath=blend_file)

if EXPORTAR_GLB:
    bpy.ops.object.select_all(action="DESELECT")
    body.select_set(True)
    rig.select_set(True)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.export_scene.gltf(filepath=glb_file, export_format="GLB",
                              use_selection=True, export_animations=False,
                              export_yup=True)

print("================================")
print("NEXUS Z02 GENERADO")
print("Triángulos:", tris)
print("BLEND:", blend_file)
print("GLB:", glb_file)
for f, p in rendered.items():
    print("PNG:", p)
print("================================")
