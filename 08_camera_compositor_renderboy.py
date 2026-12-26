import json
from collections import Counter
from math import degrees

import bpy

import config as cfg
from clearance import require
from grade import compositor


CYCLES_SETTINGS = {
    'device':'GPU', 'use_adaptive_sampling':True, 'adaptive_threshold':0.015, 'samples':512,
    'use_denoising':True, 'denoiser':'OPENIMAGEDENOISE', 'denoising_input_passes':'RGB_ALBEDO_NORMAL',
    'max_bounces':8, 'diffuse_bounces':3, 'glossy_bounces':4, 'transmission_bounces':6,
    'volume_bounces':1, 'transparent_max_bounces':8, 'sample_clamp_direct':10.0,
    'sample_clamp_indirect':5.0, 'caustics_reflective':False, 'caustics_refractive':False,
    'volume_step_rate':1.5, 'volume_max_steps':128, 'use_light_tree':True,
}


def cycles_profile():
    if cfg.ANIMATED:
        return dict(CYCLES_SETTINGS, samples=192, adaptive_threshold=0.025)
    return CYCLES_SETTINGS


def output_format(render):
    output = render.image_settings
    if cfg.ANIMATED:
        if hasattr(output, 'media_type'):
            output.media_type = 'VIDEO'
        output.file_format = 'FFMPEG'
        render.ffmpeg.format = 'MPEG4'
        render.ffmpeg.codec = 'H264'
        render.ffmpeg.constant_rate_factor = 'PERC_LOSSLESS'
        render.ffmpeg.ffmpeg_preset = 'GOOD'
        render.ffmpeg.gopsize = cfg.FPS
        render.ffmpeg.audio_codec = 'NONE'
        output.color_mode = 'RGB'
        output.color_depth = '8'
        render.filepath = '//renders/' + cfg.blend_path().stem + '_'
    else:
        output.file_format = 'PNG'
        output.color_mode = 'RGBA'
        output.color_depth = '16'
        output.compression = 28
        render.filepath = '//renders/rainy_twilight_train_bridge_'


def build(scene, stage):
    scene.camera = bpy.data.objects['CAM_Hero']
    for data in bpy.data.cameras:
        data.dof.use_dof = True
        if not cfg.MULTICAM:
            data.dof.focus_object = bpy.data.objects['Focus_Train_Nose']
            data.dof.aperture_fstop = 3.5 if data.name=='CAM_Hero' else 5.6
        data.dof.aperture_blades = 7
    if not cfg.ANIMATED:
        scene.frame_set(cfg.FRAME)
        scene.timeline_markers.new('Hero still • cloud frame 2',frame=cfg.FRAME)
    for obj in scene.objects:
        for modifier in obj.modifiers:
            modifier.show_render = True
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                area.spaces.active.shading.type = 'SOLID'
    scene.view_settings.view_transform = 'AgX'
    scene.view_settings.look = 'AgX - Medium High Contrast'
    scene.view_settings.exposure = 0.0
    scene.view_settings.gamma = 1.0
    scene.render.resolution_x,scene.render.resolution_y = cfg.RESOLUTION
    scene.render.resolution_percentage = 100
    output_format(scene.render)
    scene.render.use_file_extension = True
    scene.render.film_transparent = False
    scene.render.use_sequencer = False
    scene.render.use_motion_blur = True
    scene.render.motion_blur_shutter = 0.35
    if hasattr(scene.render,'motion_blur_position'):
        scene.render.motion_blur_position = 'CENTER'
    scene.render.engine = 'CYCLES'
    for setting,value in cycles_profile().items():
        setattr(scene.cycles,setting,value)
    compositor(scene)
    scene['Print'] = 'CAM_Hero / frame 2 only. The print is mirrored in compositing; type is pre-reversed.'
    scene['Local protection'] = 'Use SOLID. No local Cycles preview or render. Farm submission requires approval.'
    scene['Motion'] = '60 fps • 13.8 m/s • 94% tracking • frame 2 centred shutter'
    if cfg.ANIMATED:
        scene['Print'] = f'CAM_Hero / frames 1–{cfg.SHOT_FRAMES}. Final image mirrored by compositor; type is pre-reversed.'
        scene['Motion'] = f'{cfg.FPS} fps • {cfg.SPEED} m/s • uninterrupted tracking shot • hero at {cfg.HERO_FRAME}'
    if cfg.MULTICAM:
        scene['Print'] = f'Camera cuts / 1–{cfg.SHOT_FRAMES}. Mirrored print; type is pre-reversed.'
        scene['Motion'] = f'{cfg.FPS} fps • {cfg.SPEED} m/s • {len(scene.timeline_markers)} camera angles • hero at {cfg.HERO_FRAME}'


def preflight(scene):
    require(scene.render.engine=='CYCLES','Wrong engine')
    profile = cycles_profile()
    for setting,value in profile.items():
        actual = getattr(scene.cycles,setting)
        require(abs(actual-value)<0.00001 if type(value) is float else actual==value,setting+' mismatch')
    require(scene.camera.name=='CAM_Hero' and scene.camera.data.dof.focus_object.name=='Focus_Train_Nose','Camera lock failed')
    expected = (1, 1, cfg.SHOT_FRAMES) if cfg.ANIMATED else (cfg.FRAME, 1, 3)
    require((scene.frame_current,scene.frame_start,scene.frame_end)==expected,'Frame range changed')
    require(scene.render.use_motion_blur and abs(scene.render.motion_blur_shutter-0.35)<0.00001,'Shutter not set')
    require((scene.render.resolution_x,scene.render.resolution_y)==cfg.RESOLUTION and scene.render.resolution_percentage==100,'Output size')
    output = scene.render.image_settings
    if cfg.ANIMATED:
        require((output.file_format,scene.render.ffmpeg.format,scene.render.ffmpeg.codec)==('FFMPEG','MPEG4','H264'),'Video format')
        require(scene.render.fps==cfg.FPS and scene.render.fps_base==1.0 and scene.frame_step==1,'Animation time base')
        require(scene['Track survey']['checked_frames']==cfg.SHOT_FRAMES,'Incomplete animation checks')
    else:
        require((output.file_format,output.color_mode,output.color_depth)==('PNG','RGBA','16'),'File format')
    require(set(scene.collection.children.keys())==set(cfg.COLLECTIONS),'Collections changed')
    require(all(modifier.show_render for obj in scene.objects for modifier in obj.modifiers),'Disabled modifier')
    require(all(area.spaces.active.shading.type=='SOLID' for screen in bpy.data.screens for area in screen.areas if area.type=='VIEW_3D'),'Viewport protection')
    require(all(not obj.hide_render for obj in scene.objects),'Hidden geometry')
    require(all(not obj.is_missing for obj in bpy.data.objects),'Broken object dependency')
    external = [path for path in bpy.utils.blend_paths(absolute=True,packed=False) if path]
    require(not external,'External resources: '+repr(external))
    tree = scene.compositing_node_group if hasattr(scene,'compositing_node_group') else scene.node_tree
    require(scene.render.use_compositing and tree is not None,'Missing compositor')
    require(any(node.bl_idname in ('NodeGroupOutput','CompositorNodeComposite') and node.inputs[0].is_linked for node in tree.nodes),'No composite output')
    for owner in list(bpy.data.materials)+[scene.world]:
        require(owner.node_tree is not None and len(owner.node_tree.nodes)>3,'Missing network: '+owner.name)
        require(any(node.type in ('OUTPUT_MATERIAL','OUTPUT_WORLD') and (node.inputs['Surface'].is_linked or node.inputs['Volume'].is_linked) for node in owner.node_tree.nodes),'Disconnected network: '+owner.name)
    require(all(link.is_valid for nodes in [tree,scene.world.node_tree]+[item.node_tree for item in bpy.data.materials] for link in nodes.links),'Invalid node link')
    require(all(not node.inputs['Volume'].is_linked for node in scene.world.node_tree.nodes if node.type=='OUTPUT_WORLD'),'Unbounded world volume')
    spotlights = [lamp for lamp in bpy.data.lights if lamp.name.startswith('Headlight /')]
    require(len(spotlights)==2 and all(15000<=lamp.energy<=35000 and abs(degrees(lamp.spot_size)-38)<0.01 for lamp in spotlights),'Headlights not armed')
    report = {
        'file':cfg.blend_path().name, 'blender':bpy.app.version_string, 'engine':scene.render.engine,
        'settings':profile, 'output':list(cfg.RESOLUTION), 'format':'MP4 H.264' if cfg.ANIMATED else 'PNG RGBA 16', 'camera':scene.camera.name,
        'frame':scene.frame_current, 'timeline':[scene.frame_start,scene.frame_end], 'motion_blur':True,
        'print_flip_x':cfg.MIRROR_PRINT, 'track_survey':scene['Track survey'].to_dict(),
        'objects':dict(Counter(obj.type for obj in scene.objects)), 'collections':{child.name:len(child.objects) for child in scene.collection.children},
        'unique_mesh_faces':sum(len(mesh.polygons) for mesh in bpy.data.meshes), 'materials':len(bpy.data.materials),
        'packed_fonts':[font.name for font in bpy.data.fonts if font.packed_file], 'unpacked_paths':external,
        'disabled_modifiers':0, 'invalid_links':0, 'local_viewports':'SOLID', 'cloud_submitted':False,
    }
    if cfg.ANIMATED:
        report.update(fps=cfg.FPS, duration_seconds=cfg.SHOT_FRAMES/cfg.FPS, hero_frame=cfg.HERO_FRAME,
                      markers={item.name:item.frame for item in scene.timeline_markers})
    if cfg.MULTICAM:
        from multicam import cuts
        report['cuts'] = []
        for shot, last in cuts():
            camera = bpy.data.objects[shot.name]
            require(any(item.camera==camera and item.frame==shot.first for item in scene.timeline_markers), 'Unbound cut: '+shot.name)
            require(camera.data.dof.use_dof and camera.data.dof.aperture_blades==7, 'Optics: '+shot.name)
            report['cuts'].append({'camera':shot.name, 'shot':shot.title, 'frames':[shot.first,last],
                                   'lens_mm':round(camera.data.lens,2), 'f_stop':round(camera.data.dof.aperture_fstop,2),
                                   'coach':shot.coach or None})
        require(len(report['cuts'])==len(scene.timeline_markers)==len(bpy.data.cameras),'Camera list mismatch')
    payload = json.dumps(report,ensure_ascii=False,indent=2)+'\n'
    cfg.PROOF_DIR.mkdir(parents=True,exist_ok=True)
    filename = 'animation_preflight.json' if cfg.ANIMATED else 'preflight.json'
    if cfg.MULTICAM:
        filename = 'multicam_preflight.json'
    (cfg.PROOF_DIR/filename).write_text(payload,encoding='utf-8')
    log = bpy.data.texts.get('RenderBoy • preflight.json') or bpy.data.texts.new('RenderBoy • preflight.json')
    log.clear()
    log.write(payload)
    print('Preflight OK:',report['objects'],report['materials'],'materials.',flush=True)
