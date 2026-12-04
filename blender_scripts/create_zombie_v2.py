
import bpy
import math
import os
from mathutils import Vector

# =====================================================
# BOROJO APOCALYPSE - BIOHAZARD Z01 V2
# Blender 5.3
# =====================================================

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "zombie_z01_v2")
os.makedirs(OUT, exist_ok=True)

# Limpiar escena
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)

# Colecciones
def collection(name):
    c = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(c)
    return c

CHAR = collection("Z01_CHARACTER")
PREVIEW = collection("Z01_PREVIEW")

def move(obj, col=CHAR):
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)
    return obj

# =====================================================
# MATERIALES
# =====================================================

def material(name, color, metallic=0, roughness=0.5,
             emission=None, strength=0):

    m = bpy.data.materials.new(name)
    m.diffuse_color = (*color, 1)

    m.use_nodes = True

    bsdf = m.node_tree.nodes.get("Principled BSDF")

    bsdf.inputs["Base Color"].default_value = (*color, 1)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness

    if emission:
        # Compatibilidad Blender 3.5 y 5.x
        emission_socket = (
            bsdf.inputs.get("Emission Color")
            or bsdf.inputs.get("Emission")
        )

        strength_socket = bsdf.inputs.get("Emission Strength")

        if emission_socket:
            emission_socket.default_value = (*emission, 1)

        if strength_socket:
            strength_socket.default_value = strength

    return m



def organic_skin(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True

    nodes = m.node_tree.nodes
    links = m.node_tree.links

    bsdf = nodes.get("Principled BSDF")

    bsdf.inputs["Roughness"].default_value = 0.72
    bsdf.inputs["Subsurface Weight"].default_value = 0.12

    noise = nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 7
    noise.inputs["Detail"].default_value = 5
    noise.inputs["Roughness"].default_value = 0.8

    ramp = nodes.new("ShaderNodeValToRGB")

    ramp.color_ramp.elements[0].position = 0.25
    ramp.color_ramp.elements[0].color = (
        0.015, 0.045, 0.018, 1
    )

    ramp.color_ramp.elements[1].position = 0.75
    ramp.color_ramp.elements[1].color = (
        0.24, 0.38, 0.12, 1
    )

    links.new(
        noise.outputs["Fac"],
        ramp.inputs["Fac"]
    )

    links.new(
        ramp.outputs["Color"],
        bsdf.inputs["Base Color"]
    )

    bump = nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.22
    bump.inputs["Distance"].default_value = 0.07

    links.new(
        noise.outputs["Fac"],
        bump.inputs["Height"]
    )

    links.new(
        bump.outputs["Normal"],
        bsdf.inputs["Normal"]
    )

    return m

#SKIN = material("Mutant_Skin", (.12,.27,.10), roughness=.85)
SKIN = organic_skin("Z01_Organic_Infected_Skin")
DARK = material("Dark_Mutation", (.025,.065,.035), roughness=.9)
ARMOR = material("Cyber_Armor", (.018,.035,.065), .85,.25)
STEEL = material("Armor_Steel", (.22,.30,.34), .9,.22)
CLOTH = material("Torn_Fabric", (.025,.035,.04), roughness=.95)
GREEN = material("Radioactive_Eyes", (.1,1,.01),
                 emission=(.1,1,.01), strength=6)
CYAN = material("Energy_Core", (.0,.55,1),
                metallic=.3, emission=(0,.55,1), strength=5)
RED = material("Warning_Lights", (1,.01,.02),
               emission=(1,.01,.02), strength=4)
BLACK = material("Claws", (.005,.008,.012), .7,.2)

# =====================================================
# GEOMETRÍA
# =====================================================

def sphere(name, loc, scale, mat, segments=20):
    bpy.ops.mesh.primitive_uv_sphere_add(
        segments=segments, ring_count=12, location=loc
    )
    o = bpy.context.object
    o.name = name
    o.scale = scale
    o.data.materials.append(mat)

    for p in o.data.polygons:
        p.use_smooth = True

    return move(o)

def box(name, loc, dimensions, mat, bevel=.05):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.object
    o.name = name
    o.dimensions = dimensions

    bpy.ops.object.transform_apply(
        location=False, rotation=False, scale=True
    )

    if bevel:
        b = o.modifiers.new("Rounded_Edges", "BEVEL")
        b.width = bevel
        b.segments = 2
        o.modifiers.new("Weighted_Normals", "WEIGHTED_NORMAL")

    o.data.materials.append(mat)
    return move(o)

def rod(name, a, b, radius, mat):
    a, b = Vector(a), Vector(b)
    d = b-a

    bpy.ops.mesh.primitive_cylinder_add(
        vertices=12,
        radius=radius,
        depth=d.length,
        location=(a+b)/2
    )

    o = bpy.context.object
    o.name = name
    o.rotation_mode = "QUATERNION"
    o.rotation_quaternion = d.to_track_quat("Z","Y")
    o.data.materials.append(mat)

    for p in o.data.polygons:
        p.use_smooth = True

    return move(o)

def ring(name, loc, radius, mat):
    bpy.ops.mesh.primitive_torus_add(
        major_radius=radius,
        minor_radius=.012,
        major_segments=24,
        minor_segments=8,
        location=loc
    )
    o = bpy.context.object
    o.name = name
    o.data.materials.append(mat)
    return move(o)

# =====================================================
# PIERNAS
# =====================================================

for s, side in [(-1,"L"),(1,"R")]:
    x=s*.19

    sphere("Thigh_"+side,(x,0,.80),(.19,.20,.39),SKIN)
    sphere("Knee_"+side,(x,-.02,.46),(.16,.17,.15),DARK)
    sphere("Shin_"+side,(x,0,.22),(.14,.16,.27),SKIN)

    box("Boot_"+side,(x,-.12,.09),(.30,.46,.18),ARMOR)

    box("Knee_Plate_"+side,(x,-.17,.46),(.23,.09,.18),STEEL)

    # Protectores de pierna
    box("Shin_Armor_"+side,(x,-.13,.22),(.20,.08,.28),ARMOR)

# =====================================================
# TORSO
# =====================================================

sphere("Pelvis",(0,0,1.02),(.34,.21,.21),CLOTH)
sphere("Abdomen",(0,0,1.29),(.32,.20,.27),SKIN)
sphere("Torso",(0,0,1.51),(.43,.24,.35),SKIN)

box("Chest_Armor",(0,-.19,1.53),(.74,.13,.36),ARMOR,.10)

# Hombros y brazos
for s,side in [(-1,"L"),(1,"R")]:
    x=s

    sphere("Shoulder_"+side,(x*.48,0,1.70),(.23,.23,.22),DARK)

    box("Shoulder_Plate_"+side,(x*.49,-.10,1.73),
        (.34,.32,.16),STEEL)

    sphere("UpperArm_"+side,(x*.57,0,1.43),(.15,.16,.28),SKIN)
    sphere("Elbow_"+side,(x*.60,0,1.18),(.14,.15,.13),DARK)
    sphere("Forearm_"+side,(x*.61,0,.99),(.13,.15,.23),SKIN)

    box("Forearm_Guard_"+side,(x*.61,-.12,1.00),
        (.24,.12,.29),ARMOR)

    sphere("Hand_"+side,(x*.61,-.04,.78),(.13,.12,.14),DARK)

    for i in range(4):
        offset=(i-1.5)*.065
        rod("Claw_"+side+"_"+str(i),
            (x*.61+offset,-.06,.76),
            (x*.61+offset,-.13,.63),
            .018,BLACK)

# =====================================================
# CABEZA MUTANTE
# =====================================================

rod("Neck",(0,0,1.69),(0,0,1.82),.13,DARK)

sphere("Head",(0,-.01,1.96),(.25,.23,.29),SKIN)
sphere("Jaw",(0,-.13,1.80),(.20,.14,.10),DARK)

for s in [-1,1]:
    sphere("Cheek_"+str(s),(s*.17,-.14,1.91),
           (.09,.09,.10),DARK)

    sphere("Eye_"+str(s),(s*.105,-.22,1.99),
           (.052,.035,.04),GREEN)

    ring("Eye_Ring_"+str(s),(s*.105,-.21,1.99),.063,STEEL)

# Boca
box("Mouth",(0,-.249,1.84),(.15,.025,.035),BLACK,.005)

for i in range(6):
    x=(i-2.5)*.024
    box("Teeth_"+str(i),(x,-.267,1.85),
        (.016,.01,.025),STEEL,.003)

# Cráneo tecnológico
box("Forehead_Plate",(0,-.04,2.18),
    (.35,.23,.09),ARMOR)

for s in [-1,1]:
    rod("Antenna_"+str(s),
        (s*.15,0,2.19),
        (s*.19,0,2.30),.015,CYAN)

# =====================================================
# NÚCLEO ENERGÉTICO
# =====================================================

sphere("Energy_Core",(0,-.29,1.52),(.105,.04,.105),CYAN)
ring("Core_Ring",(0,-.28,1.52),.14,STEEL)

for s in [-1,1]:
    rod("Energy_Circuit_"+str(s),
        (s*.08,-.28,1.64),
        (s*.23,-.27,1.55),.012,CYAN)

# Cinturón
box("Belt",(0,-.17,1.05),(.67,.14,.10),STEEL)
box("Belt_Light",(0,-.25,1.05),(.12,.035,.07),CYAN)

# Tubos biotecnológicos
for s in [-1,1]:
    rod("Bio_Tube_"+str(s),
        (s*.28,.02,1.57),
        (s*.42,.02,1.23),.022,CYAN)

    sphere("Tube_Connector_"+str(s),
           (s*.42,.02,1.23),(.05,.05,.05),RED)

# Mochila
box("Cyber_Backpack",(0,.24,1.50),(.34,.20,.38),ARMOR)

for s in [-1,1]:
    rod("Back_Exhaust_"+str(s),
        (s*.12,.32,1.60),
        (s*.12,.46,1.72),.04,CYAN)

# =====================================================
# ESQUELETO HUMANOIDE
# =====================================================

bpy.ops.object.armature_add(location=(0,0,0))
rig=bpy.context.object
rig.name="Z01_Armature"
move(rig)

bpy.ops.object.mode_set(mode="EDIT")

root=rig.data.edit_bones[0]
root.name="Root"

def bone(name,head,tail,parent):
    b=rig.data.edit_bones.new(name)
    b.head=head
    b.tail=tail
    if parent:
        b.parent=rig.data.edit_bones[parent]
    return b

bone("Spine",(0,0,.95),(0,0,1.35),"Root")
bone("Chest",(0,0,1.35),(0,0,1.68),"Spine")
bone("Neck",(0,0,1.68),(0,0,1.83),"Chest")
bone("Head",(0,0,1.83),(0,0,2.10),"Neck")

for s,side in [(-1,"L"),(1,"R")]:
    bone("UpperArm_"+side,(s*.40,0,1.66),
         (s*.59,0,1.20),"Chest")
    bone("Forearm_"+side,(s*.59,0,1.20),
         (s*.61,0,.90),"UpperArm_"+side)
    bone("Hand_"+side,(s*.61,0,.90),
         (s*.61,0,.73),"Forearm_"+side)

    bone("Thigh_"+side,(s*.19,0,1.05),
         (s*.19,0,.48),"Root")
    bone("Shin_"+side,(s*.19,0,.48),
         (s*.19,0,.15),"Thigh_"+side)

bpy.ops.object.mode_set(mode="OBJECT")

# =====================================================
# PREVISUALIZACIÓN
# =====================================================

def light(name,loc,power,color,size):
    bpy.ops.object.light_add(type="AREA",location=loc)
    o=bpy.context.object
    o.name=name
    o.data.energy=power
    o.data.color=color
    o.data.shape="DISK"
    o.data.size=size
    o.rotation_euler=(Vector((0,0,1.1))-o.location).to_track_quat("-Z","Y").to_euler()
    return move(o,PREVIEW)

light("Key_Light",(4,-5,5),800,(.35,.65,1),4)
light("Green_Fill",(-4,-3,3),500,(.1,1,.3),3)
light("Blue_Rim",(0,3,4),900,(0,.3,1),3)

bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.02))
ground=bpy.context.object
ground.name="Preview_Ground"
ground.data.materials.append(
    material("Ground_Material",(.01,.015,.025),.5,.5)
)
move(ground,PREVIEW)

# =====================================================
# CÁMARA DE PRESENTACIÓN
# =====================================================

scene = bpy.context.scene

bpy.ops.object.camera_add(
    location=(3.7, -7, 2.9)
)

camera = bpy.context.object
camera.name = "Preview_Camera"

camera.rotation_euler = (
    Vector((0, 0, 1.1)) - camera.location
).to_track_quat("-Z", "Y").to_euler()

camera.data.lens = 55

move(camera, PREVIEW)

# Asignar cámara activa
scene.camera = camera
camera.data.type = "PERSP"

# Verificación
if scene.camera is None:
    raise RuntimeError("No se pudo asignar la cámara")

print("Cámara activa:", scene.camera.name)

scene.render.engine = "BLENDER_EEVEE"

# Resolución optimizada para ASUS VivoBook
scene.render.resolution_x = 900
scene.render.resolution_y = 1200
scene.render.resolution_percentage = 75

scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGBA"

# Calidad de salida
scene.render.film_transparent = False

# Color e iluminación ambiental
scene.world.color = (0.015, 0.02, 0.04)

# Configuración de color
scene.view_settings.view_transform = "Standard"
scene.view_settings.look = "Medium High Contrast"
scene.view_settings.exposure = 0
scene.view_settings.gamma = 1

# Guardar render
scene.render.filepath = os.path.join(
    OUT,
    "BIOHAZARD_Z01.png"
)

print("Motor de render:", scene.render.engine)
print("Resolución:", scene.render.resolution_x,
      "x", scene.render.resolution_y)


# Glow
# =====================================================
# COMPOSITOR - COMPATIBILIDAD BLENDER 5.3
# =====================================================

try:
    scene.use_nodes = True

    tree = getattr(scene, "node_tree", None)

    if tree is not None:
        nodes = tree.nodes
        nodes.clear()

        rl = nodes.new("CompositorNodeRLayers")

        glow = nodes.new("CompositorNodeGlare")
        glow.glare_type = "FOG_GLOW"

        if hasattr(glow, "quality"):
            glow.quality = "MEDIUM"

        if hasattr(glow, "threshold"):
            glow.threshold = 1.5

        comp = nodes.new("CompositorNodeComposite")

        tree.links.new(
            rl.outputs["Image"],
            glow.inputs["Image"]
        )

        tree.links.new(
            glow.outputs["Image"],
            comp.inputs["Image"]
        )

        print("Compositor configurado.")

    else:
        print("Compositor no disponible: se omite Glow.")

except Exception as error:
    print("Aviso de compositor:", error)
    print("Continuando sin Glow.")






# =====================================================
# EXPORTACIÓN
# =====================================================




# Ocultar objetos de presentación para exportar.
# Seleccionar solamente geometría y esqueleto.
bpy.ops.object.select_all(action="DESELECT")

for obj in CHAR.objects:
    if obj.type in {"MESH","ARMATURE"}:
        obj.select_set(True)

bpy.context.view_layer.objects.active=rig

blend_file=os.path.join(OUT,"BIOHAZARD_Z01.blend")
glb_file=os.path.join(OUT,"BIOHAZARD_Z01.glb")

bpy.ops.wm.save_as_mainfile(filepath=blend_file)

bpy.ops.export_scene.gltf(
    filepath=glb_file,
    export_format="GLB",
    use_selection=True,
    export_animations=False
)

# Render
bpy.ops.object.select_all(action="DESELECT")
bpy.ops.render.render(write_still=True)

print("================================")
print("BIOHAZARD Z01 GENERADO")
print("BLEND:",blend_file)
print("GLB:",glb_file)
print("================================")
