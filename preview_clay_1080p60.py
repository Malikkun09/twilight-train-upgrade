"""Gray clay / modelling preview for the 1080p60 multicam film (Workbench SOLID).

Run in a separate background process, Workbench engine chosen before this script:

  blender -b --factory-startup --threads 1 --gpu-backend opengl \
    rainy_twilight_train_bridge_multicam_1080p60.blend -E BLENDER_WORKBENCH \
    --python-exit-code 1 --python preview_clay_1080p60.py \
    -o "/path/shot_####" -a

Outputs un-mirrored PNG frames (compositor disabled); flip once with ffmpeg:
  -vf 'hflip,scale=out_color_matrix=bt709,format=yuv420p'
"""

import bpy


scene = bpy.context.scene
if not bpy.app.background or scene.render.engine != 'BLENDER_WORKBENCH':
    raise RuntimeError('Use a separate background process with -E BLENDER_WORKBENCH before this script.')
if not scene.timeline_markers or not all(marker.camera for marker in scene.timeline_markers):
    raise RuntimeError('Open the multicam file with bound camera cuts.')
if (scene.frame_start, scene.frame_end) != (1, 1800) or scene.render.fps != 60:
    raise RuntimeError('Expected the 60 fps, 1800-frame multicam 1080p60 file.')

scene.render.use_compositing = False
if hasattr(scene, 'compositor_effects'):
    scene.compositor_effects.clear()
elif hasattr(scene, 'compositing_node_group'):
    scene.compositing_node_group = None
scene.render.use_sequencer = False
scene.render.use_motion_blur = False
scene.render.resolution_x, scene.render.resolution_y = 1920, 1080
scene.render.resolution_percentage = 100
scene.render.use_file_extension = True
scene.render.use_persistent_data = False
image = scene.render.image_settings
if hasattr(image, 'media_type'):
    image.media_type = 'IMAGE'
image.file_format = 'PNG'
image.color_mode = 'RGB'
image.color_depth = '8'
image.compression = 12
scene.view_settings.view_transform = 'Standard'
scene.view_settings.look = 'None'
scene.display.render_aa = '8'
shading = scene.display.shading
shading.type = 'SOLID'
shading.light = 'STUDIO'
shading.color_type = 'SINGLE'
shading.single_color = (0.8, 0.8, 0.8)
shading.show_shadows = False
shading.show_object_outline = False
shading.show_cavity = True
shading.show_specular_highlight = True
shading.background_type = 'VIEWPORT'
shading.background_color = (0.12, 0.125, 0.135)
markers = sorted(scene.timeline_markers, key=lambda item: -item.frame)
panes, aggregate, curtains = [], [], []
for obj in scene.objects:
    for modifier in obj.modifiers:
        if not modifier.show_viewport:
            modifier.show_render = False
    if obj.name.startswith(('Rain • bounded', 'Wheel wash • soft', 'Kissa / rain-streaked')):
        obj.hide_render = True
    elif obj.name.startswith(('Glazing • recessed', '01 • raked windscreen')):
        panes.append(obj)
    elif obj.name.startswith(('Aggregate •', 'E-clips')):
        aggregate.append(obj)
    elif obj.name.startswith('Downpour /'):
        action = obj.animation_data.action
        curves = action.fcurves if hasattr(action, 'fcurves') else action.layers[0].strips[0].channelbag(obj.animation_data.action_slot).fcurves
        curtains.append((obj, curves.find('location', index=2), obj.location.y))


def visibility(active, *_args):
    frame = active.frame_current
    angle = next(marker.camera.name for marker in markers if marker.frame <= frame)
    for pane in panes:
        pane.hide_render = (angle == 'CAM_Driver' if pane.name.startswith('01') else angle == 'CAM_Saloon')
    for section in aggregate:
        section.hide_render = not (angle == 'CAM_Bogie' and 52 < section.location.y < 103)
    for sheet, height, station in curtains:
        rise = height.evaluate(frame)
        visible = -8 < rise < 24 and angle not in ('CAM_Driver', 'CAM_Saloon', 'CAM_Kissa')
        if angle in ('CAM_Hero', 'CAM_Flyby'):
            visible = visible and station == 0
        elif angle == 'CAM_Underpass':
            visible = visible and station == 77 and '03 •' not in sheet.name
        elif angle == 'CAM_Skyline':
            visible = visible and 2 < rise < 56 and '02 •' in sheet.name
        else:
            visible = visible and station < 154 and '01 •' not in sheet.name
        sheet.hide_render = not visible


bpy.app.handlers.frame_change_pre.append(visibility)
scene.frame_set(scene.frame_start)
print('CLAY preview only • 1920 × 1080 • 60 fps • 1800 frames • gray single color • mirror the PNGs at assembly', flush=True)
