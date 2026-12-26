import bpy


scene = bpy.context.scene
if not bpy.app.background or scene.render.engine != 'BLENDER_WORKBENCH':
    raise RuntimeError('Use a separate background process with -E BLENDER_WORKBENCH before this script.')
if not scene.timeline_markers or not all(marker.camera for marker in scene.timeline_markers):
    raise RuntimeError('Open the multicam file with bound camera cuts.')

scene.render.use_compositing = False
if hasattr(scene, 'compositor_effects'):
    scene.compositor_effects.clear()
elif hasattr(scene, 'compositing_node_group'):
    scene.compositing_node_group = None
scene.render.use_sequencer = False
scene.render.use_motion_blur = False
scene.render.resolution_x, scene.render.resolution_y = 768, 324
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
scene.display.shading.type = 'SOLID'
scene.display.shading.show_shadows = False
scene.display.shading.show_object_outline = False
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
            visible = 2 < rise < 56 and '02 •' in sheet.name
        else:
            visible = visible and station < 154 and '01 •' not in sheet.name
        sheet.hide_render = not visible


bpy.app.handlers.frame_change_pre.append(visibility)
scene.frame_set(scene.frame_start)
print('SOLID preview only • 768 × 324 • mirror the PNGs at assembly', flush=True)
