import json
from pathlib import Path
import sys

import bpy

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import config as cfg
from clearance import require


OUTPUT_BLEND_PATH = cfg.ROOT / 'rainy_twilight_train_bridge_multicam_1080p30.blend'
REPORT_PATH = cfg.PROOF_DIR / 'multicam_1080p30_preflight.json'
OUTPUT_SIZE = (1920, 1080)
OUTPUT_FPS = 30


def action_curves():
    for action in bpy.data.actions:
        if not action.layers and hasattr(action, 'fcurves'):
            yield from action.fcurves
        for layer in action.layers:
            for strip in layer.strips:
                require(strip.type == 'KEYFRAME', f'Unsupported action strip in {action.name}')
                for channelbag in strip.channelbags:
                    yield from channelbag.fcurves


def retime_actions(scale, frames):
    sample_times = [1 + (frame - 1) / scale for frame in frames]
    curves = list(action_curves())
    peak_error = 0.0
    for curve in curves:
        require(not curve.sampled_points, f'Sampled curve: {curve.data_path}')
        require(all(mod.type == 'CYCLES' and not mod.use_restricted_range for mod in curve.modifiers),
                f'Unsupported timing modifier: {curve.data_path}')
        before = [curve.evaluate(time) for time in sample_times]
        for key in curve.keyframe_points:
            for coordinate in (key.co, key.handle_left, key.handle_right):
                coordinate.x = 1 + (coordinate.x - 1) * scale
        curve.update()
        error = max(abs(curve.evaluate(frame) - original) for frame, original in zip(frames, before))
        require(error < 0.002, f'Retime changed {curve.data_path} by {error:g}')
        peak_error = max(peak_error, error)
    require(curves, 'No animation curves to retime')
    return len(curves), peak_error


def retime_cuts(scene, scale):
    markers = sorted(scene.timeline_markers, key=lambda marker: marker.frame)
    require(len(markers) == 9 and markers[0].frame == 1 and all(marker.camera for marker in markers),
            'Expected the nine bound cuts of the multicam film')
    for marker in markers:
        target = 1 + (marker.frame - 1) * scale
        require(target.is_integer(), f'Cut {marker.name} does not align with the output timebase')
        marker.frame = int(target)
    cuts = []
    for index, marker in enumerate(markers):
        end = markers[index + 1].frame - 1 if index < len(markers) - 1 else scene.frame_end
        frames = (marker.frame, end)
        marker.camera['Cut'] = frames
        cuts.append({'camera': marker.camera.name, 'shot': marker.name, 'frames': list(frames)})
    return cuts


def validate_timeline(scene, cuts, scale):
    train = scene.objects['S-402 / Car 01']
    for cut in cuts:
        for frame in range(cut['frames'][0], cut['frames'][1] + 1):
            scene.frame_set(frame)
            require(scene.camera.name == cut['camera'], f'Wrong camera at frame {frame}')
            expected = cfg.nose_at(1 + (frame - 1) / scale)
            require(abs(train.matrix_world.translation.y - expected) < 0.0001,
                    f'Train timing changed at frame {frame}')
    scene.frame_set(1)
    require(scene.camera.name == 'CAM_Hero', 'Opening camera changed')


def prepare():
    source = Path(bpy.data.filepath).resolve()
    require(bpy.app.background and source == cfg.MULTICAM_BLEND_PATH, 'Load the original multicam file in background Blender')
    scene = bpy.context.scene
    render = scene.render
    require((scene.frame_start, scene.frame_end, scene.frame_step) == (1, cfg.FPS * 30, 1), 'Source frame range changed')
    require(render.fps == cfg.FPS and render.fps_base == 1 and render.frame_map_old == render.frame_map_new,
            'Expected an unretimed 24 fps source')
    require(not render.use_sequencer and not scene.use_preview_range, 'Expected the full 3D scene timeline')
    require(render.engine == 'CYCLES' and scene.cycles.device == 'GPU', 'Expected the cloud Cycles GPU profile')
    require((render.image_settings.file_format, render.ffmpeg.format, render.ffmpeg.codec) == ('FFMPEG', 'MPEG4', 'H264'),
            'Expected an H.264 movie output')
    require(render.use_compositing and render.use_motion_blur, 'Missing compositor or shutter')
    require(all(mod.show_render for obj in scene.objects for mod in obj.modifiers), 'A render modifier is disabled')
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == 'VIEW_3D':
                area.spaces.active.shading.type = 'SOLID'

    scale = OUTPUT_FPS / render.fps
    frame_count = int(scene.frame_end * scale)
    curve_count, peak_error = retime_actions(scale, range(1, frame_count + 1))
    scene.frame_end = frame_count
    render.fps = OUTPUT_FPS
    render.ffmpeg.gopsize = OUTPUT_FPS
    render.resolution_x, render.resolution_y = OUTPUT_SIZE
    render.resolution_percentage = 100
    render.filepath = f'//renders/{OUTPUT_BLEND_PATH.stem}_'
    cuts = retime_cuts(scene, scale)
    validate_timeline(scene, cuts, scale)

    hero_frame = int(1 + (cfg.HERO_FRAME - 1) * scale)
    scene['Print'] = f'Camera cuts / 1–{frame_count}, 1920 × 1080. Mirrored print; type is pre-reversed.'
    scene['Motion'] = f'{OUTPUT_FPS} fps • {cfg.SPEED} m/s • {len(cuts)} camera angles • hero at {hero_frame}'
    bpy.ops.file.pack_all()
    external = [path for path in bpy.utils.blend_paths(absolute=True, packed=False) if path]
    require(not external, f'Unpacked files: {external}')

    log = bpy.data.texts['RenderBoy • preflight.json']
    report = json.loads(log.as_string())
    report['source_track_survey'] = report.pop('track_survey')
    report.update(file=OUTPUT_BLEND_PATH.name, source_file=source.name, output=list(OUTPUT_SIZE), fps=OUTPUT_FPS,
                  timeline=[1, frame_count], duration_seconds=frame_count / OUTPUT_FPS, hero_frame=hero_frame,
                  cuts=cuts, markers={marker.name: marker.frame for marker in scene.timeline_markers},
                  validated_camera_and_train_frames=frame_count, curves_retimed=curve_count,
                  max_curve_sample_error=peak_error, unpacked_paths=external, cloud_submitted=False)
    payload = json.dumps(report, ensure_ascii=False, indent=2) + '\n'
    log.clear()
    log.write(payload)
    require('FINISHED' in bpy.ops.wm.save_as_mainfile(filepath=str(OUTPUT_BLEND_PATH), compress=True), 'Save failed')
    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    REPORT_PATH.write_text(payload, encoding='utf-8')
    print(f'Prepared {OUTPUT_BLEND_PATH.name}: {frame_count} frames, {len(cuts)} cuts, {curve_count} curves', flush=True)


if __name__ == '__main__':
    prepare()
