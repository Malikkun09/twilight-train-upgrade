import bpy
from math import pi, cos, sin, radians

import config as cfg
from geometry import anchor, attach, box, Batch, aim, seq, translate_frames
from palette import rgb


def solid_view(scene):
    def style(shading):
        shading.type = 'SOLID'
        shading.light = 'STUDIO'
        shading.studio_light = 'paint.sl'
        shading.color_type = 'MATERIAL'
        shading.show_object_outline = False
        shading.show_cavity = True
        shading.cavity_type = 'BOTH'
        shading.curvature_ridge_factor = 1.3
        shading.curvature_valley_factor = 1.3
        shading.cavity_ridge_factor = 1.3
        shading.cavity_valley_factor = 1.35
        shading.show_shadows = False
        shading.show_specular_highlight = True
        shading.background_type = 'WORLD'
    style(scene.display.shading)
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type != 'VIEW_3D':
                continue
            space = area.spaces.active
            style(space.shading)
            space.clip_start = 0.05
            space.clip_end = 1550
            space.overlay.show_overlays = False
            space.region_3d.view_perspective = 'CAMERA'
            space.region_3d.view_camera_zoom = 15
            space.camera = scene.camera


def cameras(scene, focus):
    for name, position, target, lens in (
        ('CAM_Hero', cfg.EYE, cfg.AIM, cfg.FOCAL),
        (cfg.ALT_CAMERA, (6.38, -8.7, 18.75), (-0.8, 35, 17.9), 34),
        ('CAM_Viaduct', (-11.63, 49.1, 5.18), (1.2, 19, 9.81), 24),
        ('CAM_Overture', (-13.63, 48.14, 21.36), (0.54, 20.7, 14.97), 29),
        ('CAM_Detail', (-5.2, 43.15, 16.66), (0.0, 31.39, 16.68), 44),
    ):
        if cfg.MULTICAM and name != 'CAM_Hero':
            continue
        data = bpy.data.cameras.new(name)
        data.lens = lens
        data.sensor_width = 36
        data.clip_start = 0.05
        data.clip_end = 1500
        data.passepartout_alpha = 1.0
        data.dof.focus_object = focus
        data.dof.aperture_fstop = 3.5
        data.dof.aperture_blades = 7
        cam = attach(name, data, 0, position)
        aim(cam, target)
        if name == 'CAM_Hero':
            scene.camera = cam
            translate_frames(cam, (0, cfg.TRAVEL * 0.94, 0))


def nishita(nodes):
    sky = nodes.new('ShaderNodeTexSky')
    sky.location = (-510, 140)
    sky.label = 'Nishita • 3° • storm front'
    try:
        sky.sky_type = 'NISHITA'
    except TypeError:
        sky.sky_type = 'SINGLE_SCATTERING'
    sky.sun_disc = False
    sky.sun_elevation = radians(3)
    sky.sun_rotation = radians(118)
    sky.air_density = 2.0
    if hasattr(sky, 'dust_density'):
        sky.dust_density = 3.0
    else:
        sky.aerosol_density = 3.0
    return sky


def twilight(scene):
    world = bpy.data.worlds.new('Ame • last blue light')
    scene.world = world
    world.color = rgb('6f85a6')[:3]
    world.use_nodes = True
    nodes = world.node_tree.nodes
    nodes.clear()
    sky = nishita(nodes)
    mix = nodes.new('ShaderNodeMixRGB')
    mix.location = (-220, 80)
    mix.inputs[0].default_value = 0.025
    mix.inputs[1].default_value = rgb('2b3a55')
    background = nodes.new('ShaderNodeBackground')
    background.location = (10, 80)
    background.inputs['Strength'].default_value = 0.36
    output = nodes.new('ShaderNodeOutputWorld')
    output.location = (240, 80)
    world.node_tree.links.new(sky.outputs[0], mix.inputs[2])
    world.node_tree.links.new(mix.outputs[0], background.inputs[0])
    world.node_tree.links.new(background.outputs[0], output.inputs['Surface'])


def blockout():
    box('01 • approach deck', 2, (2.1, 36.5, 13.39), (12.7, 97, 1.22), 'Deck', 0.09)
    track = Batch()
    for track_x in cfg.TRACKS:
        track.box((track_x, 36.5, 14.155), (3.28, 97, 0.31), 'Ballast')
        for along in seq(-11.7, 85, cfg.SLEEPER_PITCH):
            track.box((track_x, along, 14.34), (2.62, 0.24, 0.17), 'Sleeper')
        for side in (-1, 1):
            track.box((track_x + side * cfg.RAIL_OFFSET, 36.5, cfg.TOR - 0.09), (0.07, 97, 0.18), 'Rail head')
    track.finish('01 • survey of running lines', 2, 0.009, 1)
    arch = Batch()
    for index in range(32):
        start, end = pi * index/32 + 0.002, pi * (index+1)/32 - 0.002
        arch.loft([[(cfg.BORE_X + radius*cos(ang), depth, cfg.SPRING + radius*sin(ang))
                    for ang, radius in ((start, cfg.RADIUS), (start, 6.82), (end, 6.82), (end, cfg.RADIUS))] for depth in (-12, -14)], 'Portal')
    for side in (-1, 1):
        arch.box((2.1 + 6.3 * side, -13, 15.15), (1.04, 2, 2.54), 'Portal')
    arch.finish('01 • twin bore outline', 1, 0.024)
    box('01 • bore shadow', 1, (2.1, -15.8, 17.6), (13, 0.25, 10), 'Shadow', 0.16)
    box('01 • western crag', 1, (-23, -40, 31), (38, 50, 62), 'Basalt', 1.3)
    box('01 • ridge', 1, (-13, -47, 36), (54, 50, 72), 'Shale', 2)
    for index, front in enumerate(cfg.CAR_FRONTS):
        obj = box(f'01 • formation {index+1:02}', 3, (0, front-10, cfg.TOR+2.25), (cfg.CAR_WIDTH, 20, 3.2), 'Pearl', 0.46, segments=5)
        obj.parent = bpy.data.objects['Express • motion']
        bands = Batch()
        bands.box((0, front-10, cfg.TOR+2.52), (2.97, 19.8, 1.14), 'Pacific')
        bands.box((0, front-10, cfg.TOR+1.65), (2.97, 19.9, 0.19), 'Cyan line')
        bands.box((0, front-10, cfg.TOR+0.49), (2.45, 18.4, 0.7), 'Axle')
        bands.finish('01 • glass belt', 3, 0.08, 2, parent=obj.parent)
    towers = Batch()
    for index, (mid_x, mid_y, height) in enumerate(((23, 11, 47), (39, 1, 73), (30, -24, 24), (46, -45, 29), (66, -98, 34), (82, -120, 71), (130, -207, 50), (-32, 29, 51))):
        towers.box((mid_x, mid_y, height/2), (12, 13, height), 'Facade ' + 'ABCD'[index%4])
    towers.finish('01 • city volumes', 4, 0.21)


def build(scene, stage):
    scene.name = '雨線  /  The Rain Line'
    scene.unit_settings.system = 'METRIC'
    scene.unit_settings.length_unit = 'METERS'
    scene.unit_settings.scale_length = 1
    scene.render.resolution_x, scene.render.resolution_y = cfg.RESOLUTION
    scene.render.resolution_percentage = 100
    scene.render.fps = 60
    scene.frame_start = 1
    scene.frame_end = 3
    scene.frame_set(cfg.FRAME)
    for index, title in enumerate(cfg.COLLECTIONS):
        category = bpy.data.collections.new(title)
        scene.collection.children.link(category)
        category.color_tag = f'COLOR_{(5, 3, 4, 1, 6, 7, 2)[index]:02}'
    train = anchor('Express • motion', 3)
    translate_frames(train, (0, cfg.TRAVEL, 0))
    focus = anchor('Focus_Train_Nose', 0, (-0.62, cfg.TRAIN_FRONT - 0.44, cfg.TOR + 2.57), train)
    cameras(scene, focus)
    twilight(scene)
    solid_view(scene)
    if stage == 1:
        blockout()
    scene.frame_set(cfg.FRAME)
