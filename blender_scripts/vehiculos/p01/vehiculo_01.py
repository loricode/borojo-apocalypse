
import bpy
import math
import os
from mathutils import Vector, Matrix

# ==========================================
# PROJECT VELOCITY P01
# FUTURISTIC PETROLEUM BLUE SUPERCAR
# Blender 5.x
# ==========================================

ROOT = os.path.dirname(bpy.data.filepath) or os.getcwd()
OUT = os.path.join(ROOT, "VELOCITY_P01")
os.makedirs(OUT, exist_ok=True)

# Limpiar escena
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)

# Colección
COL = bpy.data.collections.new("VELOCITY_P01")
bpy.context.scene.collection.children.link(COL)

def move(obj):
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    COL.objects.link(obj)
    return obj

# ==========================================
# MATERIALES
# ==========================================

def mat(name, color, metallic=0, rough=.4,
        emission=None, strength=0):

    m = bpy.data.materials.new(name)
    m.diffuse_color = (*color, 1)
    m.use_nodes = True

    bs = m.node_tree.nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value = (*color, 1)
    bs.inputs["Metallic"].default_value = metallic
    bs.inputs["Roughness"].default_value = rough

    bs.inputs["Coat Weight"].default_value = .65
    bs.inputs["Coat Roughness"].default_value = .2

    if emission:
        bs.inputs["Emission Color"].default_value = (*emission, 1)
        bs.inputs["Emission Strength"].default_value = strength

    return m

BODY = mat("Petroleum_Blue_Metallic",
           (.012, .16, .19), .88, .22)

BODY_LIGHT = mat("Blue_Highlights",
                 (.025, .29, .34), .85, .2)

DARK = mat("Carbon_Black",
           (.008, .014, .022), .65, .28)

GLASS = mat("Dark_Blue_Glass",
            (.008, .035, .052), .75, .12)

RUBBER = mat("Tire_Rubber",
             (.009, .012, .015), .05, .85)

METAL = mat("Titanium",
            (.30, .39, .43), .92, .23)

CYAN = mat("Cyan_LED",
           (.0, .65, 1), .3, .2,
           (.0, .75, 1), 5)

RED = mat("Rear_LED",
          (.8, .005, .025), .3, .2,
          (1, .0, .015), 4)

WHITE = mat("Headlight_White",
            (.8, .95, 1), .2, .2,
            (.6, .9, 1), 4)

# ==========================================
# GEOMETRÍA
# ==========================================

def bevel_box(name, loc, dims, material, bevel=.08):

    bpy.ops.mesh.primitive_cube_add(
        size=1, location=loc
    )

    o = bpy.context.object
    o.name = name
    o.dimensions = dims

    bpy.ops.object.transform_apply(
        location=False,
        rotation=False,
        scale=True
    )

    if bevel:
        b = o.modifiers.new("Smooth_Body_Edges", "BEVEL")
        b.width = bevel
        b.segments = 5

        o.modifiers.new(
            "Weighted_Normals",
            "WEIGHTED_NORMAL"
        )

    o.data.materials.append(material)
    return move(o)


def sphere(name, loc, scale, material):

    bpy.ops.mesh.primitive_uv_sphere_add(
        segments=32,
        ring_count=20,
        location=loc
    )

    o = bpy.context.object
    o.name = name
    o.scale = scale

    bpy.ops.object.transform_apply(
        location=False,
        rotation=False,
        scale=True
    )

    o.data.materials.append(material)

    for p in o.data.polygons:
        p.use_smooth = True

    return move(o)


def cylinder(name, loc, radius, depth, material,
             rotation=(0, 0, 0)):

    bpy.ops.mesh.primitive_cylinder_add(
        vertices=48,
        radius=radius,
        depth=depth,
        location=loc,
        rotation=rotation
    )

    o = bpy.context.object
    o.name = name
    o.data.materials.append(material)

    for p in o.data.polygons:
        p.use_smooth = True

    return move(o)


def mesh_object(name, vertices, faces, material):

    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(vertices, [], faces)
    mesh.materials.append(material)
    mesh.update()

    obj = bpy.data.objects.new(name, mesh)
    COL.objects.link(obj)

    for p in mesh.polygons:
        p.use_smooth = True

    return obj


def rod(name, a, b, radius, material):

    a = Vector(a)
    b = Vector(b)
    d = b-a

    bpy.ops.mesh.primitive_cylinder_add(
        vertices=16,
        radius=radius,
        depth=d.length,
        location=(a+b)/2
    )

    o = bpy.context.object
    o.name = name
    o.rotation_mode = "QUATERNION"
    o.rotation_quaternion = d.to_track_quat("Z", "Y")
    o.data.materials.append(material)

    return move(o)


# ==========================================
# CARROCERÍA PRINCIPAL
# Frente del vehículo = -Z
# ==========================================

# Base inferior deportiva
bevel_box(
    "Main_Chassis",
    (0, .60, 0),
    (1.92, .42, 3.65),
    DARK,
    .20
)

# Carrocería central
bevel_box(
    "Main_Body",
    (0, .78, 0),
    (2.05, .42, 3.45),
    BODY,
    .24
)

# Capó delantero
bevel_box(
    "Front_Hood",
    (0, .98, -1.12),
    (1.85, .16, 1.12),
    BODY_LIGHT,
    .16
)

# Punta delantera
bevel_box(
    "Front_Nose",
    (0, .72, -1.78),
    (1.72, .25, .30),
    BODY,
    .12
)

# Frontal inferior
bevel_box(
    "Front_Splitter",
    (0, .47, -1.85),
    (1.90, .09, .38),
    DARK,
    .045
)

# ==========================================
# CABINA CON PARABRISAS INCLINADO
# ==========================================

# Base trapezoidal
v = [
    (-.78, .94, -1.00),
    (.78, .94, -1.00),
    (.78, .94, 1.02),
    (-.78, .94, 1.02),

    (-.61, 1.62, -.30),
    (.61, 1.62, -.30),
    (.61, 1.62, .55),
    (-.61, 1.62, .55)
]

faces = [
    (0, 3, 2, 1),
    (4, 5, 6, 7),
    (0, 1, 5, 4),
    (1, 2, 6, 5),
    (2, 3, 7, 6),
    (3, 0, 4, 7)
]

cabin = mesh_object(
    "Aerodynamic_Cabin",
    v,
    faces,
    GLASS
)

bevel = cabin.modifiers.new(
    "Cabin_Soft_Edges",
    "BEVEL"
)
bevel.width = .045
bevel.segments = 4

cabin.modifiers.new(
    "Cabin_Normals",
    "WEIGHTED_NORMAL"
)

# Techo
bevel_box(
    "Sports_Roof",
    (0, 1.64, .14),
    (1.24, .10, .85),
    BODY,
    .13
)

# Pilares de cabina
for s in [-1, 1]:

    rod(
        "Front_Pillar",
        (s*.77, .98, -.96),
        (s*.61, 1.61, -.30),
        .045,
        BODY
    )

    rod(
        "Rear_Pillar",
        (s*.77, .98, .97),
        (s*.61, 1.61, .55),
        .055,
        BODY
    )

# ==========================================
# GUARDABARROS Y RUEDAS
# ==========================================

for s in [-1, 1]:

    for z in [-1.12, 1.12]:

        # Neumático
        cylinder(
            "Sport_Tire",
            (s*1.00, .42, z),
            .40,
            .25,
            RUBBER,
            (0, math.pi/2, 0)
        )

        # Rin metálico
        cylinder(
            "Alloy_Rim",
            (s*1.135, .42, z),
            .265,
            .035,
            METAL,
            (0, math.pi/2, 0)
        )

        # Centro del rin
        cylinder(
            "Wheel_Hub",
            (s*1.16, .42, z),
            .085,
            .045,
            CYAN,
            (0, math.pi/2, 0)
        )

        # Detalles de rin
        for i in range(5):

            a = math.tau * i / 5
            x1 = s * 1.16
            x2 = s * 1.165

            rod(
                "Wheel_Spoke",
                (x1, .42 + math.sin(a)*.09,
                 z + math.cos(a)*.09),
                (x2, .42 + math.sin(a)*.23,
                 z + math.cos(a)*.23),
                .018,
                DARK
            )

        # Guardabarros superior
        sphere(
            "Wheel_Arch",
            (s*.94, .73, z),
            (.18, .48, .59),
            BODY
        )

# ==========================================
# FALDONES LATERALES
# ==========================================

for s in [-1, 1]:

    bevel_box(
        "Side_Skirt",
        (s*.96, .52, 0),
        (.16, .16, 1.65),
        DARK,
        .055
    )

    bevel_box(
        "Side_LED",
        (s*1.045, .65, 0),
        (.025, .035, 1.15),
        CYAN,
        .012
    )

# ==========================================
# FAROS DELANTEROS
# ==========================================

for s in [-1, 1]:

    # Faro principal
    bevel_box(
        "Front_LED",
        (s*.66, .86, -1.83),
        (.53, .085, .055),
        CYAN,
        .035
    )

    # Luz blanca interior
    bevel_box(
        "Headlight_Inner",
        (s*.66, .80, -1.84),
        (.32, .025, .025),
        WHITE,
        .01
    )

# Parrilla frontal
bevel_box(
    "Front_Grille",
    (0, .59, -1.84),
    (.82, .16, .045),
    DARK,
    .035
)

# Detalles de capó
for s in [-1, 1]:

    rod(
        "Hood_Contour",
        (s*.35, 1.075, -1.55),
        (s*.48, 1.075, -.68),
        .012,
        METAL
    )

# ==========================================
# PARTE TRASERA
# ==========================================

# Alerón
bevel_box(
    "Rear_Spoiler",
    (0, 1.26, 1.72),
    (2.05, .085, .30),
    DARK,
    .045
)

for s in [-1, 1]:

    rod(
        "Spoiler_Support",
        (s*.58, .95, 1.57),
        (s*.58, 1.25, 1.72),
        .045,
        METAL
    )

    # Luces traseras
    bevel_box(
        "Rear_LED",
        (s*.63, .85, 1.77),
        (.53, .065, .035),
        RED,
        .025
    )

# Difusor
bevel_box(
    "Rear_Diffuser",
    (0, .48, 1.72),
    (1.45, .20, .30),
    DARK,
    .05
)

# Tubos de escape
for s in [-1, 1]:

    cylinder(
        "Exhaust",
        (s*.48, .53, 1.89),
        .095,
        .10,
        METAL,
        (math.pi/2, 0, 0)
    )

# ==========================================
# DETALLES FUTURISTAS
# ==========================================

# Líneas de energía del capó
for s in [-1, 1]:

    bevel_box(
        "Hood_Energy_Line",
        (s*.12, 1.075, -1.25),
        (.025, .012, .65),
        CYAN,
        .01
    )

# Emblema frontal
sphere(
    "Front_Emblem",
    (0, .79, -1.88),
    (.09, .07, .025),
    CYAN
)

# Retrovisores
for s in [-1, 1]:

    rod(
        "Mirror_Support",
        (s*.70, 1.10, -.62),
        (s*.98, 1.14, -.62),
        .035,
        DARK
    )

    sphere(
        "Mirror",
        (s*1.02, 1.15, -.62),
        (.13, .065, .19),
        BODY
    )

# ==========================================
# ORIGEN DEL VEHÍCULO
# ==========================================

# Todos los componentes quedan dentro de una
# colección exportable. No incluir cámaras.



rotation_fix = (
    Matrix.Rotation(math.pi, 4, 'Z') @
    Matrix.Rotation(math.pi / 2, 4, 'X')
)

for obj in COL.objects:
    if obj.type == "MESH":
        obj.matrix_world = rotation_fix @ obj.matrix_world

print("Orientación del vehículo corregida")

# Seleccionar geometría
bpy.ops.object.select_all(action="DESELECT")

for obj in COL.objects:
    if obj.type == "MESH":
        obj.select_set(True)

# Guardar blend
blend_path = os.path.join(
    OUT,
    "VELOCITY_P01.blend"
)

glb_path = os.path.join(
    OUT,
    "VELOCITY_P01.glb"
)

bpy.ops.wm.save_as_mainfile(
    filepath=blend_path
)

# Exportar GLB
bpy.ops.export_scene.gltf(
    filepath=glb_path,
    export_format="GLB",
    use_selection=True
)

print("===================================")
print("VELOCITY P01 GENERADO")
print("BLEND:", blend_path)
print("GLB:", glb_path)
print("===================================")
