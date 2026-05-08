"""
================================================================================
  BLENDER PYTHON RENDER TEMPLATE
  For scientific figures — designed to be filled in with AI assistance
================================================================================

HOW TO USE
----------
1. Open Blender → go to the "Scripting" tab at the top
2. Paste this entire file into the text editor
3. Fill in each section (or ask an AI to fill it for you — see prompts below)
4. Press "Run Script"
5. Use Render > Render Image (F12) to produce the final output

ASKING AI FOR HELP
------------------
The most effective approach: show AI the relevant function and say:
  "I am using Blender 4.x bpy API. Fill in [function name] so that it creates
   [describe what you want]. The helpers get_or_create_material() and
   rgba_srgb_to_linear() are already defined above."

================================================================================
"""

import bpy
import math

# ─── GLOBAL CONSTANTS ─────────────────────────────────────────────────────────
# Put all tunable values here so you can change them in one place.
# AI tip: "Define a constant at the top for [size / color / count]."

# Example color — RGBA in sRGB space (0–1), converted to linear below
COLOR_PRIMARY  = (0.2, 0.5, 0.9, 1.0)
COLOR_SECONDARY = (0.9, 0.9, 0.9, 1.0)


# ─── HELPERS ────────────────────────────────────────────────────────────
# Blender's shader nodes expect linear color values, not sRGB.
# Always pass sRGB colors through rgba_srgb_to_linear() before using them.

def srgb_to_linear(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

def rgba_srgb_to_linear(rgba):
    r, g, b, a = rgba
    return (srgb_to_linear(r), srgb_to_linear(g), srgb_to_linear(b), a)

def get_or_create_material(name: str) -> bpy.types.Material:
    """Return an existing material by name, or create a new one."""
    mat = bpy.data.materials.get(name)
    if mat is None:
        mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    return mat

# ─── SCENE MANAGEMENT ─────────────────────────────────────────────────────────

def clear_scene():
    # Delete all objects without needing a viewport context
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)

    # Delete orphaned meshes, curves, lights, cameras, etc.
    for block in list(bpy.data.meshes):
        if block.users == 0:
            bpy.data.meshes.remove(block)
    for block in list(bpy.data.lights):
        if block.users == 0:
            bpy.data.lights.remove(block)
    for block in list(bpy.data.cameras):
        if block.users == 0:
            bpy.data.cameras.remove(block)
    for block in list(bpy.data.materials):
        if block.users == 0:
            bpy.data.materials.remove(block)


# ─── ENVIRONMENT SETUP ────────────────────────────────────────────────────────
# AI tip: "Rewrite setup_environment() so the camera shows a [front /
#          isometric / top-down] view of an object that fits in [W×D×H] units."

def setup_environment():
    scn = bpy.context.scene

    # Transparent background — good for inserting into papers / slides
    scn.render.film_transparent = True

    # CYCLES = ray-traced (realistic glass, metal, refraction)
    # EEVEE  = real-time (fast, limited refraction)
    scn.render.engine = 'CYCLES'
    scn.cycles.samples = 256   # low sample count for fast preview

    # ── Lights ────────────────────────────────────────────────────────────────
    # Key light: directional sun from above
    bpy.ops.object.light_add(type='SUN', location=(50, 50, 100))
    sun = bpy.context.active_object
    sun.data.energy = 3.0

    # Fill light: large soft area light
    bpy.ops.object.light_add(type='AREA', location=(-5, -5, 6))
    area = bpy.context.active_object
    area.data.size   = 15.0
    area.data.energy = 1500.0

    # ── Camera ────────────────────────────────────────────────────────────────
    # TODO: adjust location and rotation_euler to frame your object.
    # Ask AI: "Place the camera so a [W×D×H] object at the origin is fully
    #          visible from a 3/4 isometric angle."
    bpy.ops.object.camera_add(location=(-2.1, -4.4, 3.9))
    cam = bpy.context.active_object
    scn.camera = cam
    cam.rotation_euler = (
        math.radians(55.8),
        0,
        math.radians(-25.8)
    )


# ─── MATERIALS ────────────────────────────────────────────────────────────────
# Add one block per material. All materials are created before any objects.
# AI tip: "Add a material inside create_materials() that looks like
#          [matte plastic / brushed steel / frosted glass / amber resin].
#          Use the Principled BSDF node."

def create_materials():

    # ── Example: blue glossy plastic ──────────────────────────────────────────
    mat = get_or_create_material("Body")
    nt  = mat.node_tree
    nt.nodes.clear()

    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = rgba_srgb_to_linear(COLOR_PRIMARY)
    bsdf.inputs["Roughness"].default_value  = 0.2   # 0 = mirror, 1 = matte
    bsdf.inputs["Metallic"].default_value   = 0.0

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    # ── Example: clear glass ──────────────────────────────────────────────────
    mat2 = get_or_create_material("Glass")
    nt2  = mat2.node_tree
    nt2.nodes.clear()

    bsdf2 = nt2.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf2.inputs["Transmission Weight"].default_value = 1.0
    bsdf2.inputs["IOR"].default_value       = 1.45   # glass ≈ 1.45
    bsdf2.inputs["Roughness"].default_value = 0.0

    out2 = nt2.nodes.new("ShaderNodeOutputMaterial")
    nt2.links.new(bsdf2.outputs["BSDF"], out2.inputs["Surface"])

    # ── Add more materials below ───────────────────────────────────────────────
    # TODO: add your own materials here


# ─── OBJECT FUNCTIONS ─────────────────────────────────────────────────────────
# One function = one logical part of your figure.
# Always return the object so build_device() can position it.
# AI tip: "Write a function create_X() that makes [describe shape and size].
#          Apply the material named 'Y'. Return the Blender object."
#
# Available primitives:
#   primitive_plane_add      → flat surface / background
#   primitive_cube_add       → box / rectangular block
#   primitive_cylinder_add   → tube / rod / column
#   primitive_uv_sphere_add  → sphere
#   primitive_torus_add      → donut / ring
#   primitive_cone_add       → cone / funnel tip
#   primitive_circle_add     → flat ring / disc (no fill)

def create_base_plane(location=(0, 0, -3), size=20):
    """Background / ground plane."""
    bpy.ops.mesh.primitive_plane_add(size=size, location=location)
    obj = bpy.context.active_object
    mat = bpy.data.materials.get("Body")
    if mat:
        obj.data.materials.append(mat)
    return obj


def create_example_cylinder(location=(0, 0, 0), radius=0.5, depth=2.0):
    """Example cylindrical part with smooth shading."""
    bpy.ops.mesh.primitive_cylinder_add(
        radius=radius,
        depth=depth,
        location=location,
        vertices=64   # more vertices = smoother circle
    )
    obj = bpy.context.active_object
    mat = bpy.data.materials.get("Glass")
    if mat:
        obj.data.materials.append(mat)
    bpy.ops.object.shade_smooth_by_angle(angle=30 * (3.14159 / 180))
    return obj


# TODO: replace the examples above with your own object functions

# ─── MAIN ASSEMBLY ────────────────────────────────────────────────────────────
# Place your objects here and set their final positions.
# AI tip: "Assemble these parts in build_device(): [X] should sit on top of
#          [Y], centered, with a 0.1 unit gap."

def build_device():
    # Background
    base = create_base_plane(location=(0, 0, -3), size=20)

    # Main part
    body = create_example_cylinder(location=(0, 0, 0), radius=0.5, depth=2.0)

    # Adjust positions after creation
    body.location.z = 1.0

    # Parenting example (child follows parent's transforms):
    # child_obj.parent = parent_obj

    # TODO: replace with your own assembly


# ─── RENDER QUALITY ───────────────────────────────────────────────────────────
# Call with final=False while iterating (fast), final=True for publication.

def set_render_quality(final=True):
    scn = bpy.context.scene
    scn.render.engine = 'CYCLES'

    # Resolution
    scn.render.resolution_x          = 4000
    scn.render.resolution_y          = 3000
    scn.render.resolution_percentage = 100

    # File format: 16-bit PNG with alpha (good for scientific figures)
    scn.render.image_settings.file_format  = 'PNG'
    scn.render.image_settings.color_mode   = 'RGBA'
    scn.render.image_settings.color_depth  = '16'

    c = scn.cycles
    if final:
        c.samples               = 1024    # high quality, slow
        c.use_adaptive_sampling = True
        c.adaptive_threshold    = 0.008
    else:
        c.samples               = 256     # fast preview
        c.use_adaptive_sampling = True
        c.adaptive_threshold    = 0.03

    # Denoising (graceful across Blender versions)
    for attr, val in [("use_denoising", True), ("denoiser", 'OPENIMAGEDENOISE')]:
        if hasattr(c, attr):
            setattr(c, attr, val)

    # Extra light bounces — important for glass and refractive materials
    if hasattr(c, "max_bounces"):          c.max_bounces          = 12
    if hasattr(c, "transmission_bounces"): c.transmission_bounces = 12

# ─── RUN ──────────────────────────────────────────────────────────────────────
clear_scene()
setup_environment()
set_render_quality(final=False)   # <-- change to True for final render
create_materials()
build_device()

# ── To save a render to disk, uncomment these lines: ──────────────────────────
# bpy.context.scene.render.filepath = "/path/to/output/my_figure.png"
# bpy.ops.render.render(write_still=True)

# or simply press F12 and save.
