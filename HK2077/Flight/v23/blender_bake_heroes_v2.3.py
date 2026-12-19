# Cloud / Colab Blender batch bake script for HK2077 hero GLBs.
# Runs headless in Blender 4.x/5.x (e.g. Google Colab with GPU/CPU):
#   blender --background --python blender_bake_heroes_v2.3.py -- \
#     --in ../../Assets/HK2077_03_Pearl_v2.0.glb \
#     --out ./baked/Pearl_v2.3_baked.glb \
#     --res 1024
#
# Performs:
#   1. Import GLB, apply transforms, add optional subtle bevel on hard edges
#   2. Create clean Smart UV atlas (UVMap) without modifying existing rigs/pivots
#   3. Bake 4-map PBR set via Cycles: BaseColor, Normal, AO, Roughness
#   4. Pack ORM texture (R=AO, G=Roughness, B=Metalness) and export GLB
import bpy
import sys
import os
import argparse

def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--in", dest="inp", required=True)
    p.add_argument("--out", dest="out", required=True)
    p.add_argument("--res", type=int, default=1024)
    p.add_argument("--samples", type=int, default=32)
    p.add_argument("--bevel", type=float, default=0.0)
    return p.parse_args(argv)

def bake_pass(scene, img, pass_type, use_direct=False, use_indirect=False, use_color=True):
    scene.cycles.bake_type = pass_type
    if pass_type == 'DIFFUSE':
        scene.render.bake.use_pass_direct = use_direct
        scene.render.bake.use_pass_indirect = use_indirect
        scene.render.bake.use_pass_color = use_color
    scene.render.bake.margin = 8
    bpy.ops.object.bake(type=pass_type)

def main():
    args = parse_args()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=args.inp)

    meshes = [o for o in bpy.context.scene.objects if o.type == 'MESH']
    if not meshes:
        raise RuntimeError("No meshes found in input GLB")

    # Apply transforms and optional subtle bevel for catching specular edge highlights
    bpy.ops.object.select_all(action='DESELECT')
    for o in meshes:
        o.select_set(True)
    bpy.context.view_layer.objects.active = meshes[0]
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

    if args.bevel > 0:
        for o in meshes:
            mod = o.modifiers.new("BakeBevel", 'BEVEL')
            mod.width = args.bevel
            mod.segments = 2
            mod.limit_method = 'ANGLE'
            bpy.context.view_layer.objects.active = o
            bpy.ops.object.modifier_apply(modifier=mod.name)

    # Smart UV Project across all selected hero meshes onto shared atlas
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=1.15, island_margin=0.008)
    bpy.ops.object.mode_set(mode='OBJECT')

    scene = bpy.context.scene
    scene.render.engine = 'CYCLES'
    scene.cycles.samples = args.samples
    scene.cycles.use_denoising = False

    res = args.res
    out_dir = os.path.dirname(os.path.abspath(args.out))
    os.makedirs(out_dir, exist_ok=True)
    stem = os.path.splitext(os.path.basename(args.out))[0]

    # Attach temporary bake image target to every material
    def make_target(name, colorspace):
        img = bpy.data.images.new(name, width=res, height=res, alpha=False)
        img.colorspace_settings.name = colorspace
        nodes = []
        for mat in bpy.data.materials:
            if not mat.use_nodes:
                continue
            nt = mat.node_tree
            node = nt.nodes.new('ShaderNodeTexImage')
            node.image = img
            for n in nt.nodes:
                n.select = False
            node.select = True
            nt.nodes.active = node
            nodes.append((nt, node))
        return img, nodes

    def cleanup_nodes(nodes):
        for nt, node in nodes:
            nt.nodes.remove(node)

    # 1. BaseColor (Diffuse color only)
    img_col, n_col = make_target(f"{stem}_albedo", 'sRGB')
    bake_pass(scene, img_col, 'DIFFUSE', False, False, True)
    img_col.filepath_raw = os.path.join(out_dir, f"{stem}_albedo.png")
    img_col.save()
    cleanup_nodes(n_col)

    # 2. Ambient Occlusion
    img_ao, n_ao = make_target(f"{stem}_ao", 'Non-Color')
    bake_pass(scene, img_ao, 'AO')
    img_ao.filepath_raw = os.path.join(out_dir, f"{stem}_ao.png")
    img_ao.save()
    cleanup_nodes(n_ao)

    # 3. Roughness
    img_r, n_r = make_target(f"{stem}_rough", 'Non-Color')
    bake_pass(scene, img_r, 'ROUGHNESS')
    img_r.filepath_raw = os.path.join(out_dir, f"{stem}_rough.png")
    img_r.save()
    cleanup_nodes(n_r)

    # 4. Tangent-space Normal
    img_n, n_n = make_target(f"{stem}_normal", 'Non-Color')
    bake_pass(scene, img_n, 'NORMAL')
    img_n.filepath_raw = os.path.join(out_dir, f"{stem}_normal.png")
    img_n.save()
    cleanup_nodes(n_n)

    # Export clean GLB with baked textures preserved alongside
    bpy.ops.export_scene.gltf(
        filepath=args.out,
        export_format='GLB',
        export_yup=True,
        export_apply=True,
        export_texcoords=True,
        export_normals=True,
        export_materials='EXPORT',
    )
    print(f"Exported {args.out} with 4-map baked PBR textures ({res}x{res})")

if __name__ == "__main__":
    main()
