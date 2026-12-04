
import bpy
import math
import os
import random
from mathutils import Vector

# ==========================================================
# BIOHAZARD WORLD V3
# INFINITE APOCALYPSE HIGHWAY
# Blender 5.x
# ==========================================================

random.seed(2026)

ROOT = os.path.dirname(bpy.data.filepath) or os.getcwd()
OUT = os.path.join(ROOT, "BIOHAZARD_WORLD_V3")
os.makedirs(OUT, exist_ok=True)

LENGTH = 40
ROAD_WIDTH = 14
ROAD_EDGE = 7

# ==========================================================
# CLEAN SCENE
# ==========================================================

bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)

COL = bpy.data.collections.new("BIOHAZARD_WORLD_V3")
bpy.context.scene.collection.children.link(COL)


def move(obj):
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    COL.objects.link(obj)
    return obj


# ==========================================================
# MATERIALS
# ==========================================================

def make_material(name, color, metallic=0,
                  roughness=.6, emission=None,
                  emission_strength=0):

    m = bpy.data.materials.new(name)
    m.diffuse_color = (*color, 1)
    m.use_nodes = True

    bs = m.node_tree.nodes.get("Principled BSDF")

    bs.inputs["Base Color"].default_value = (*color, 1)
    bs.inputs["Metallic"].default_value = metallic
    bs.inputs["Roughness"].default_value = roughness

    if emission:
        socket = (
            bs.inputs.get("Emission Color")
            or bs.inputs.get("Emission")
        )

        if socket:
            socket.default_value = (*emission, 1)

        strength = bs.inputs.get("Emission Strength")
        if strength:
            strength.default_value = emission_strength

    return m


ASPHALT = make_material(
    "PBR_Dark_Asphalt",
    (.055, .065, .07), .08, .88
)

CONCRETE = make_material(
    "Old_Concrete",
    (.19, .20, .19), .05, .92
)

METAL = make_material(
    "Rusty_Metal",
    (.12, .15, .15), .8, .48
)

BLACK_METAL = make_material(
    "Black_Industrial_Metal",
    (.012, .023, .028), .8, .35
)

GLASS = make_material(
    "Broken_Dark_Glass",
    (.015, .045, .065), .75, .2
)

BLUE_GLASS = make_material(
    "Blue_Window",
    (.015, .09, .13), .5, .25,
    (.005, .12, .25), 1.5
)

CYAN = make_material(
    "Cyan_Neon",
    (.0, .45, .65), .2, .3,
    (.0, .65, 1), 4
)

PURPLE = make_material(
    "Purple_Neon",
    (.35, .025, .30), .1, .3,
    (.8, .01, .55), 3
)

GREEN = make_material(
    "Bioluminescent_Green",
    (.025, .3, .10), .1, .5,
    (.02, .8, .20), 3
)

BARK = make_material(
    "Mutant_Tree_Bark",
    (.065, .052, .035), .0, .95
)

LEAVES = make_material(
    "Mutant_Leaves",
    (.025, .14, .07), .0, .9
)

LEAVES_LIGHT = make_material(
    "Mutant_Leaves_Light",
    (.055, .24, .10), .0, .85
)

ROCK = make_material(
    "Road_Rubble",
    (.12, .13, .13), .0, .95
)

WHITE = make_material(
    "Road_Paint",
    (.8, .82, .76), .0, .85
)

YELLOW = make_material(
    "Warning_Yellow",
    (.65, .38, .04), .1, .8
)


# ==========================================================
# PROCEDURAL ASPHALT
# ==========================================================

nodes = ASPHALT.node_tree.nodes
links = ASPHALT.node_tree.links
bs = nodes.get("Principled BSDF")

noise = nodes.new("ShaderNodeTexNoise")
noise.inputs["Scale"].default_value = 95
noise.inputs["Detail"].default_value = 5
noise.inputs["Roughness"].default_value = .85

ramp = nodes.new("ShaderNodeValToRGB")

ramp.color_ramp.elements[0].color = (
    .012, .018, .022, 1
)

ramp.color_ramp.elements[1].color = (
    .12, .14, .15, 1
)

links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
links.new(ramp.outputs["Color"], bs.inputs["Base Color"])

bump = nodes.new("ShaderNodeBump")
bump.inputs["Strength"].default_value = .28
bump.inputs["Distance"].default_value = .025

links.new(noise.outputs["Fac"], bump.inputs["Height"])
links.new(bump.outputs["Normal"], bs.inputs["Normal"])


# ==========================================================
# GEOMETRY HELPERS
# ==========================================================

def cube(name, loc, dims, mat, bevel=0):

    bpy.ops.mesh.primitive_cube_add(
        size=1,
        location=loc
    )

    obj = bpy.context.object
    obj.name = name
    obj.dimensions = dims

    bpy.ops.object.transform_apply(
        location=False,
        rotation=False,
        scale=True
    )

    if bevel:
        mod = obj.modifiers.new("Rounded_Edges", "BEVEL")
        mod.width = bevel
        mod.segments = 2

        obj.modifiers.new(
            "Weighted_Normals",
            "WEIGHTED_NORMAL"
        )

    obj.data.materials.append(mat)
    return move(obj)


def sphere(name, loc, scale, mat):

    bpy.ops.mesh.primitive_uv_sphere_add(
        segments=16,
        ring_count=12,
        location=loc
    )

    obj = bpy.context.object
    obj.name = name
    obj.scale = scale
    obj.data.materials.append(mat)

    for p in obj.data.polygons:
        p.use_smooth = True

    return move(obj)


def cylinder(name, loc, radius, depth, mat):

    bpy.ops.mesh.primitive_cylinder_add(
        vertices=12,
        radius=radius,
        depth=depth,
        location=loc
    )

    obj = bpy.context.object
    obj.name = name
    obj.data.materials.append(mat)

    for p in obj.data.polygons:
        p.use_smooth = True

    return move(obj)


def rod(name, a, b, radius, mat):

    a = Vector(a)
    b = Vector(b)
    direction = b-a

    bpy.ops.mesh.primitive_cylinder_add(
        vertices=10,
        radius=radius,
        depth=direction.length,
        location=(a+b)/2
    )

    obj = bpy.context.object
    obj.name = name

    obj.rotation_mode = "QUATERNION"
    obj.rotation_quaternion = direction.to_track_quat(
        "Z", "Y"
    )

    obj.data.materials.append(mat)
    return move(obj)


def cone(name, loc, radius, depth, mat):

    bpy.ops.mesh.primitive_cone_add(
        vertices=10,
        radius1=radius,
        radius2=.025,
        depth=depth,
        location=loc
    )

    obj = bpy.context.object
    obj.name = name
    obj.data.materials.append(mat)

    return move(obj)


# ==========================================================
# ROAD
# ==========================================================

cube(
    "Main_Asphalt_Road",
    (0, 0, -.12),
    (ROAD_WIDTH, LENGTH, .24),
    ASPHALT,
    .035
)

# Concrete shoulders
for side in [-1, 1]:

    cube(
        "Concrete_Shoulder",
        (side*7.8, 0, -.10),
        (1.6, LENGTH, .20),
        CONCRETE,
        .04
    )

    # Outer white line
    cube(
        "White_Road_Line",
        (side*6.8, 0, .012),
        (.12, LENGTH, .025),
        WHITE
    )

    # Safety barrier
    cube(
        "Road_Safety_Barrier",
        (side*8.65, 0, .30),
        (.30, LENGTH, .65),
        CONCRETE,
        .09
    )

    # Metal railing
    cube(
        "Metal_Railing",
        (side*8.45, 0, .72),
        (.10, LENGTH, .12),
        METAL,
        .025
    )

    # Reflectors
    for y in range(-18, 20, 4):

        cube(
            "Cyan_Road_Reflector",
            (side*8.38, y, .82),
            (.06, .18, .12),
            CYAN,
            .02
        )


# Center dashed lines
for y in range(-18, 20, 6):

    cube(
        "White_Center_Marking",
        (0, y, .018),
        (.14, 2.5, .025),
        WHITE,
        .015
    )


# ==========================================================
# ROAD CRACKS
# ==========================================================

for i in range(35):

    x = random.uniform(-6, 6)
    y = random.uniform(-19, 19)

    obj = cube(
        "Asphalt_Crack",
        (x, y, .006),
        (.018, random.uniform(.3, 1.3), .009),
        BLACK_METAL
    )

    obj.rotation_euler.z = random.uniform(-.7, .7)


# ==========================================================
# BUILDINGS
# ==========================================================

def building(x, y, height, index):

    width = random.uniform(4.5, 7)
    depth = random.uniform(5, 8)

    cube(
        "Abandoned_Building",
        (x, y, height/2),
        (width, depth, height),
        CONCRETE,
        .12
    )

    # Dark facade facing road
    direction = -1 if x > 0 else 1

    cube(
        "Building_Facade",
        (x+direction*(width/2+.025), y, height/2),
        (.07, depth, height),
        BLACK_METAL
    )

    # Windows
    for z in range(2, int(height)-1, 3):

        for row in range(3):

            yy = y + (row-1)*depth*.27

            if random.random() < .22:
                continue

            window_mat = random.choice([
                GLASS, GLASS, BLUE_GLASS
            ])

            cube(
                "Building_Window",
                (
                    x+direction*(width/2+.07),
                    yy,
                    z
                ),
                (.035, depth*.20, 1.35),
                window_mat,
                .025
            )

    # Structural beams
    for yy in [-depth/2, depth/2]:

        rod(
            "Building_Structural_Beam",
            (x, y+yy, 0),
            (x, y+yy, height),
            .08,
            METAL
        )

    # Rooftop antennas
    rod(
        "Building_Antenna",
        (x, y, height),
        (x, y, height+2.5),
        .045,
        METAL
    )

    sphere(
        "Building_Antenna_Light",
        (x, y, height+2.5),
        (.12, .12, .12),
        CYAN
    )

    # Broken rooftop machinery
    for i in range(3):

        cube(
            "Rooftop_Machinery",
            (
                x+random.uniform(-1, 1),
                y+random.uniform(-1, 1),
                height+.3
            ),
            (1, 1, .6),
            BLACK_METAL,
            .08
        )

    # Neon advertising panel
    if index % 2 == 0:

        cube(
            "Abandoned_Neon_Sign",
            (
                x+direction*(width/2+.13),
                y,
                height*.65
            ),
            (.07, 2.0, .55),
            PURPLE,
            .025
        )


# Buildings outside the road
for i in range(8):

    side = -1 if i % 2 == 0 else 1

    x = side*random.uniform(12, 17)
    y = -17 + (i//2)*12

    building(
        x,
        y,
        random.uniform(13, 26),
        i
    )


# ==========================================================
# MUTANT TREES
# ==========================================================

def tree(x, y, scale=1):

    height = random.uniform(4.5, 6.5)*scale

    top = (
        x+random.uniform(-.6, .6)*scale,
        y,
        height
    )

    rod(
        "Organic_Tree_Trunk",
        (x, y, .1),
        top,
        .22*scale,
        BARK
    )

    # Branches
    for i in range(4):

        side = random.choice([-1, 1])
        z = random.uniform(2.5, 4.5)*scale

        rod(
            "Tree_Branch",
            (x, y, z),
            (
                x+side*random.uniform(.7, 1.5)*scale,
                y,
                z+random.uniform(.6, 1.5)*scale
            ),
            .095*scale,
            BARK
        )

    # Organic canopy
    for i in range(8):

        dx = random.uniform(-1.3, 1.3)*scale
        dy = random.uniform(-1, 1)*scale
        dz = random.uniform(-.4, 1.2)*scale

        size = random.uniform(.6, 1.1)*scale

        sphere(
            "Organic_Tree_Canopy",
            (top[0]+dx, top[1]+dy, height+dz),
            (size*1.2, size, size*.9),
            random.choice([LEAVES, LEAVES_LIGHT])
        )

    # Bio-luminescent spores
    for i in range(3):

        sphere(
            "Bio_Spore",
            (
                top[0]+random.uniform(-1, 1),
                y,
                height+random.uniform(0, 1)
            ),
            (.07, .07, .07),
            GREEN
        )


for i in range(12):

    side = -1 if i % 2 == 0 else 1

    tree(
        side*random.uniform(10, 14),
        random.uniform(-19, 19),
        random.uniform(.8, 1.25)
    )


# ==========================================================
# ALIEN VEGETATION
# ==========================================================

def plant(x, y, scale=1):

    for i in range(4):

        angle = math.tau*i/4

        end = (
            x+math.cos(angle)*.7*scale,
            y+math.sin(angle)*.7*scale,
            .9*scale
        )

        rod(
            "Mutant_Leaf",
            (x, y, .1),
            end,
            .11*scale,
            LEAVES_LIGHT
        )

    cone(
        "Bio_Plant_Flower",
        (x, y, 1.1*scale),
        .22*scale,
        .6*scale,
        GREEN
    )


for i in range(26):

    side = random.choice([-1, 1])

    plant(
        side*random.uniform(9.2, 12),
        random.uniform(-19, 19),
        random.uniform(.7, 1.3)
    )


# ==========================================================
# ROCKS AND RUBBLE
# ==========================================================

for i in range(38):

    side = random.choice([-1, 1])

    sphere(
        "Concrete_Rubble",
        (
            side*random.uniform(9, 12),
            random.uniform(-19, 19),
            .15
        ),
        (
            random.uniform(.2, .65),
            random.uniform(.2, .7),
            random.uniform(.15, .4)
        ),
        ROCK
    )


# ==========================================================
# INDUSTRIAL PIPES
# ==========================================================

for side in [-1, 1]:

    rod(
        "Industrial_Pipeline",
        (side*10, -20, 1.3),
        (side*10, 20, 1.3),
        .11,
        METAL
    )

    rod(
        "Energy_Pipeline",
        (side*10.12, -20, 1.3),
        (side*10.12, 20, 1.3),
        .025,
        CYAN
    )


# ==========================================================
# ROAD LIGHTS
# ==========================================================

for side in [-1, 1]:

    for y in [-15, 0, 15]:

        x = side*8.0

        cylinder(
            "Road_Lamp_Pole",
            (x, y, 2.1),
            .055,
            4.2,
            METAL
        )

        rod(
            "Road_Lamp_Arm",
            (x, y, 4.1),
            (x-side*.9, y, 4.1),
            .045,
            METAL
        )

        sphere(
            "Road_Lamp_LED",
            (x-side*.9, y, 4.05),
            (.12, .12, .08),
            CYAN
        )


# ==========================================================
# EXPORT
# ==========================================================

bpy.ops.object.select_all(action="DESELECT")

for obj in COL.objects:
    if obj.type == "MESH":
        obj.select_set(True)

blend_path = os.path.join(
    OUT, "BIOHAZARD_WORLD_V3.blend"
)

glb_path = os.path.join(
    OUT, "BIOHAZARD_WORLD_V3.glb"
)

# Save complete Blender project
bpy.ops.wm.save_as_mainfile(
    filepath=blend_path
)

# Export only environment meshes
bpy.ops.export_scene.gltf(
    filepath=glb_path,
    export_format="GLB",
    use_selection=True,
    export_apply=True
)

print("-----------------------------------")
print("BIOHAZARD WORLD V3 CREATED")
print("BLEND:", blend_path)
print("GLB:", glb_path)
print("-----------------------------------")
