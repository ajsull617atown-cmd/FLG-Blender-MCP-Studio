bl_info = {
    "name": "FLG Red Pipefitter Studio",
    "author": "FLG-OS Factory",
    "version": (2, 5, 0),
    "blender": (3, 6, 0),
    "location": "View3D > Sidebar (N) > FLG Studio",
    "description": "FLG-branded pipefitting CAD, materials, media rendering, and training foundation",
    "category": "3D View",
}

import bpy, bmesh, blf, gpu, math, os, sqlite3, time, hashlib
from gpu_extras.batch import batch_for_shader

_hud_handle = None

def apply_flg_dark_cad_theme():
    prefs = bpy.context.preferences
    theme = prefs.themes[0]
    v3d = theme.view_3d
    v3d.space.gradients.high_gradient = (0.09, 0.035, 0.035)
    v3d.space.gradients.gradient = (0.025, 0.018, 0.022)
    v3d.space.gradients.background_type = 'LINEAR'
    v3d.grid = (0.48, 0.16, 0.13, 0.35)
    v3d.wire = (1.0, 0.24, 0.12)
    v3d.object_active = (1.0, 0.20, 0.08)
    v3d.object_selected = (0.92, 0.12, 0.08)
    ui = theme.user_interface
    ui.wcol_regular.inner = (0.10, 0.055, 0.055, 0.95)
    ui.wcol_tool.inner = (0.17, 0.07, 0.065, 0.95)
    ui.wcol_menu_back.inner = (0.055, 0.025, 0.03, 0.98)

def get_or_make_cad_mat(name, col, met=0.92, rough=0.24, emit=(0,0,0,1), estr=0.0, alpha=1.0):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mt = bpy.data.materials.new(name=name)
    mt.use_nodes = True
    bsdf = mt.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (min(col[0],0.85), min(col[1],0.85), min(col[2],0.85), 1.0)
        bsdf.inputs["Metallic"].default_value = met
        bsdf.inputs["Roughness"].default_value = min(max(rough, 0.05), 0.85)
        if "Emission Color" in bsdf.inputs: bsdf.inputs["Emission Color"].default_value = emit
        if "Emission Strength" in bsdf.inputs: bsdf.inputs["Emission Strength"].default_value = min(max(estr, 0.0), 2.2)
        if "Alpha" in bsdf.inputs: bsdf.inputs["Alpha"].default_value = alpha
    if alpha < 1.0 and hasattr(mt, "blend_method"):
        mt.blend_method = 'BLEND'
    return mt

def draw_flg_cad_hud():
    region = bpy.context.region
    if not region: return
    w, h = region.width, region.height
    shader = gpu.shader.from_builtin('UNIFORM_COLOR')
    gpu.state.blend_set('ALPHA')

    # Top & Bottom Dark Telemetry Bars matching Reference Screenshots
    bars = [
        ((0, h - 42), (w, h - 42), (w, h), (0, h), (0.03, 0.05, 0.08, 0.88)),
        ((0, 0), (w, 0), (w, 34), (0, 34), (0.03, 0.05, 0.08, 0.90)),
    ]
    for p1, p2, p3, p4, rgba in bars:
        batch = batch_for_shader(shader, 'TRIS', {"pos": [p1, p2, p3, p1, p3, p4]})
        shader.bind()
        shader.uniform_float("color", rgba)
        batch.draw(shader)

    fid = 0
    blf.size(fid, 15)
    blf.color(fid, 1.0, 0.24, 0.12, 1.0)
    blf.position(fid, 18, h - 27, 0)
    blf.draw(fid, "FLG RED PIPEFITTER STUDIO  |  CAD + MEDIA WORKSPACE")

    blf.size(fid, 12)
    blf.color(fid, 1.0, 0.62, 0.18, 1.0)
    blf.position(fid, max(w - 310, 420), h - 26, 0)
    blf.draw(fid, "TRAINING STATUS: NOT EVALUATED")

    blf.color(fid, 0.88, 0.92, 0.96, 1.0)
    blf.position(fid, 18, 11, 0)
    objs = len(bpy.context.scene.objects)
    scene = bpy.context.scene
    blf.draw(fid, f"SCENE OBJECTS: {objs}  |  ENGINE: {scene.render.engine}  |  FRAME: {scene.frame_current}")
    gpu.state.blend_set('NONE')

def _link_bmesh(name, bm, mat=None, loc=(0,0,0), rot=(0,0,0)):
    mesh = bpy.data.meshes.new(name + "_Mesh")
    bm.to_mesh(mesh); bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.location, obj.rotation_euler = loc, rot
    if mat: obj.data.materials.append(mat)
    bpy.context.scene.collection.objects.link(obj)
    return obj

class FLG_OT_AddPipeSpool(bpy.types.Operator):
    bl_idname = "flg.add_pipe_spool"
    bl_label = "Spawn Pipe Spool + M8 Flanges"
    bl_options = {'REGISTER', 'UNDO'}
    def execute(self, context):
        m_cu = get_or_make_cad_mat("Cu_102_Copper", (0.76, 0.44, 0.24), 0.95, 0.22)
        m_br = get_or_make_cad_mat("C36000_Brass", (0.78, 0.54, 0.18), 0.95, 0.24)
        m_ss = get_or_make_cad_mat("Stainless_304", (0.62, 0.66, 0.70), 0.94, 0.26)
        bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=48, radius1=0.14, radius2=0.14, depth=1.6)
        _link_bmesh("Pipe_Spool_Cu102", bm, m_cu, (0, 0, 0.95), (0, math.radians(90), 0))
        for side, sx in (("A", -0.82), ("B", 0.82)):
            bm_f = bmesh.new(); bmesh.ops.create_cone(bm_f, cap_ends=True, segments=48, radius1=0.26, radius2=0.26, depth=0.07)
            _link_bmesh(f"Pipe_Flange_{side}", bm_f, m_br, (sx, 0, 0.95), (0, math.radians(90), 0))
            for b in range(8):
                ang = b * (math.pi / 4.0)
                bm_b = bmesh.new(); bmesh.ops.create_cone(bm_b, cap_ends=True, segments=6, radius1=0.018, radius2=0.018, depth=0.11)
                _link_bmesh(f"Bolt_M8_{side}_{b}", bm_b, m_ss, (sx, math.cos(ang)*0.20, 0.95+math.sin(ang)*0.20), (0, math.radians(90), 0))
        return {'FINISHED'}

class FLG_OT_AddCryoReservoir(bpy.types.Operator):
    bl_idname = "flg.add_cryo_reservoir"
    bl_label = "Spawn -40°C Cryo Spiral Reservoir"
    bl_options = {'REGISTER', 'UNDO'}
    def execute(self, context):
        m_ss = get_or_make_cad_mat("Stainless_304", (0.62, 0.66, 0.70), 0.94, 0.26)
        m_gl = get_or_make_cad_mat("Borosilicate_Glass", (0.75, 0.88, 0.95), 0.05, 0.12, alpha=0.35)
        m_cy = get_or_make_cad_mat("Cryo_Coolant_Cyan", (0.05, 0.72, 0.85), 0.1, 0.14, (0.05, 0.82, 1.0, 1.0), 2.0)
        for z, nm in ((0.18, "Cryo_Cap_Bot"), (1.82, "Cryo_Cap_Top")):
            bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=64, radius1=0.62, radius2=0.62, depth=0.18)
            _link_bmesh(nm, bm, m_ss, (0, 0, z))
        bm_g = bmesh.new(); bmesh.ops.create_cone(bm_g, cap_ends=False, segments=64, radius1=0.56, radius2=0.56, depth=1.50)
        _link_bmesh("Borosilicate_Chamber", bm_g, m_gl, (0, 0, 1.0))
        for i in range(28):
            t = i / 27.0; ang = t * 4.0 * math.pi
            bm_s = bmesh.new(); bmesh.ops.create_icosphere(bm_s, subdivisions=2, radius=0.075)
            _link_bmesh(f"Cryo_Vortex_{i}", bm_s, m_cy, (math.cos(ang)*0.24, math.sin(ang)*0.24, 0.35 + t*1.30))
        return {'FINISHED'}

class FLG_OT_BridgePipeLoops(bpy.types.Operator):
    bl_idname = "flg.bridge_pipe_loops"
    bl_label = "Bridge Edge Loops (Cuts=8, Smooth=0.72)"
    bl_options = {'REGISTER', 'UNDO'}
    def execute(self, context):
        obj = context.active_object
        if obj and obj.type == 'MESH' and context.mode == 'EDIT_MESH':
            bpy.ops.mesh.bridge_edge_loops(number_cuts=8, smoothness=0.72, interpolation='SURFACE')
            self.report({'INFO'}, "FLG-OS CAD: Bridged edge loops (Cuts=8, Smoothness=0.72)")
        else:
            self.report({'WARNING'}, "Select 2 edge loops in Edit Mode first")
        return {'FINISHED'}


class FLG_OT_CreateMaterial(bpy.types.Operator):
    bl_idname = "flg.create_studio_material"
    bl_label = "Build FLG PBR Material"
    bl_options = {'REGISTER', 'UNDO'}

    preset: bpy.props.EnumProperty(
        name="Finish",
        items=(
            ('RED_STEEL', "FLG Red Steel", "Painted industrial steel"),
            ('STAINLESS', "Stainless Steel", "Brushed stainless finish"),
            ('COPPER', "Pipe Copper", "Warm copper finish"),
            ('SAFETY_YELLOW', "Safety Yellow", "High-visibility equipment finish"),
        ),
        default='RED_STEEL',
    )

    def execute(self, context):
        presets = {
            'RED_STEEL': ("FLG_Red_Steel", (0.52, 0.035, 0.025, 1.0), 0.72, 0.3),
            'STAINLESS': ("FLG_Stainless", (0.52, 0.58, 0.62, 1.0), 0.88, 0.24),
            'COPPER': ("FLG_Copper", (0.62, 0.24, 0.09, 1.0), 0.82, 0.28),
            'SAFETY_YELLOW': ("FLG_Safety_Yellow", (0.95, 0.48, 0.015, 1.0), 0.28, 0.32),
        }
        name, color, metallic, roughness = presets[self.preset]
        material = bpy.data.materials.get(name) or bpy.data.materials.new(name=name)
        material.use_nodes = True
        nodes = material.node_tree.nodes
        links = material.node_tree.links
        nodes.clear()
        output = nodes.new("ShaderNodeOutputMaterial")
        output.location = (520, 40)
        shader = nodes.new("ShaderNodeBsdfPrincipled")
        shader.location = (260, 40)
        shader.inputs["Base Color"].default_value = color
        shader.inputs["Metallic"].default_value = metallic
        shader.inputs["Roughness"].default_value = roughness
        noise = nodes.new("ShaderNodeTexNoise")
        noise.location = (-500, -120)
        noise.inputs["Scale"].default_value = 180.0
        noise.inputs["Detail"].default_value = 2.0
        bump = nodes.new("ShaderNodeBump")
        bump.location = (0, -100)
        bump.inputs["Strength"].default_value = 0.12
        bump.inputs["Distance"].default_value = 0.025
        links.new(noise.outputs["Fac"], bump.inputs["Height"])
        links.new(bump.outputs["Normal"], shader.inputs["Normal"])
        links.new(shader.outputs["BSDF"], output.inputs["Surface"])
        material.diffuse_color = color
        if context.active_object and context.active_object.data and hasattr(context.active_object.data, "materials"):
            slots = context.active_object.data.materials
            if slots:
                slots[0] = material
            else:
                slots.append(material)
        self.report({'INFO'}, f"Created {name}; assign it to any selected mesh.")
        return {'FINISHED'}


class FLG_OT_RenderStill(bpy.types.Operator):
    bl_idname = "flg.render_still"
    bl_label = "Render Training Photo"
    bl_options = {'REGISTER'}

    def execute(self, context):
        scene = context.scene
        scene.render.image_settings.file_format = 'PNG'
        scene.render.image_settings.color_mode = 'RGBA'
        scene.render.filepath = scene.flg_still_output
        os.makedirs(os.path.dirname(bpy.path.abspath(scene.render.filepath)) or ".", exist_ok=True)
        bpy.ops.render.render(write_still=True)
        return {'FINISHED'}


class FLG_OT_RenderMovie(bpy.types.Operator):
    bl_idname = "flg.render_movie"
    bl_label = "Render Training Clip"
    bl_options = {'REGISTER'}

    def execute(self, context):
        scene = context.scene
        scene.render.image_settings.file_format = 'FFMPEG'
        scene.render.ffmpeg.format = 'MPEG4'
        scene.render.ffmpeg.codec = 'H264'
        scene.render.filepath = scene.flg_movie_output
        os.makedirs(os.path.dirname(bpy.path.abspath(scene.render.filepath)) or ".", exist_ok=True)
        bpy.ops.render.render(animation=True)
        return {'FINISHED'}


class FLG_PT_SmartCadPanel(bpy.types.Panel):
    bl_label = "FLG Red Pipefitter Studio"
    bl_idname = "FLG_PT_smart_cad"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = 'FLG Studio'
    def draw(self, context):
        col = self.layout.column(align=True)
        col.label(text="PIPEFITTING ASSEMBLIES:")
        col.operator("flg.add_pipe_spool", icon='MOD_SCREW')
        col.operator("flg.add_cryo_reservoir", icon='META_CAPSULE')
        col.separator()
        col.label(text="REAL MESH EDITING (EDIT MODE):")
        col.operator("flg.bridge_pipe_loops", icon='MOD_BEVEL')
        col.separator()
        col.label(text="PBR MATERIAL GENERATOR:")
        col.operator_menu_enum("flg.create_studio_material", "preset", text="Create / Assign Finish", icon='MATERIAL')
        col.separator()
        col.label(text="IMAGE + MOVIE RENDERING:")
        col.operator("flg.render_still", icon='RENDER_STILL')
        col.prop(context.scene, "flg_still_output", text="Still path")
        col.operator("flg.render_movie", icon='RENDER_ANIMATION')
        col.prop(context.scene, "flg_movie_output", text="Movie path")
        col.label(text="Set camera, scene, and frame range in Blender.")
        col.separator()
        box = self.layout.box()
        box.label(text="TRAINING FOUNDATION")
        box.label(text="1. Pipe, fitting, and material identification")
        box.label(text="2. Spool layout, offsets, and cut-length math")
        box.label(text="3. Assembly review and measurement practice")
        box.label(text="4. Visual documentation and job review")
        box.label(text="Draft learning aid; not an approved course or license.")

_classes = (
    FLG_OT_AddPipeSpool,
    FLG_OT_AddCryoReservoir,
    FLG_OT_BridgePipeLoops,
    FLG_OT_CreateMaterial,
    FLG_OT_RenderStill,
    FLG_OT_RenderMovie,
    FLG_PT_SmartCadPanel,
)

def register():
    global _hud_handle
    for c in _classes: bpy.utils.register_class(c)
    bpy.types.Scene.flg_still_output = bpy.props.StringProperty(
        name="Still Output",
        description="Render path without an extension",
        subtype='FILE_PATH',
        default="//renders/FLG_Training_Still",
    )
    bpy.types.Scene.flg_movie_output = bpy.props.StringProperty(
        name="Movie Output",
        description="Render path without an extension",
        subtype='FILE_PATH',
        default="//renders/FLG_Training_Clip",
    )
    apply_flg_dark_cad_theme()
    if _hud_handle is None:
        _hud_handle = bpy.types.SpaceView3D.draw_handler_add(draw_flg_cad_hud, (), 'WINDOW', 'POST_PIXEL')

def unregister():
    global _hud_handle
    if _hud_handle is not None:
        bpy.types.SpaceView3D.draw_handler_remove(_hud_handle, 'WINDOW')
        _hud_handle = None
    for c in reversed(_classes): bpy.utils.unregister_class(c)
    del bpy.types.Scene.flg_movie_output
    del bpy.types.Scene.flg_still_output

if __name__ == "__main__":
    register()
