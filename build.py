import argparse
import importlib
import os
from pathlib import Path
import sys
import time
import warnings

import bpy

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import config as cfg

PHASES = (
    ('01_scene_setup',),
    ('02_mountain_tunnel', '03_bridge_tracks', '04_hero_train'),
    ('05_city_skyline_props',),
    ('06_shaders_materials', '07_lighting_rain_fx'),
    ('08_camera_compositor_renderboy',),
)


def save(scene, stage):
    if stage == len(PHASES):
        output = cfg.blend_path()
    else:
        cfg.PROOF_DIR.mkdir(exist_ok=True, parents=True)
        output = cfg.PROOF_DIR / 'workprint.blend'
    scene.frame_set(1 if cfg.ANIMATED else cfg.FRAME)
    bpy.context.view_layer.update()
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.file.pack_all()
    missed = [path for path in bpy.utils.blend_paths(absolute=True, packed=False) if path and not os.path.exists(path)]
    if missed:
        raise RuntimeError('Unresolved resources: ' + repr(missed))
    if stage == len(PHASES):
        importlib.import_module(PHASES[-1][0]).preflight(scene)
    result = bpy.ops.wm.save_as_mainfile(filepath=str(output), compress=True, relative_remap=True)
    if 'FINISHED' not in result:
        raise RuntimeError(str(result))
    print(f'Saved {output} • {output.stat().st_size / 1048576:.2f} MiB', flush=True)


def build(stage=5, animated=False, multicam=False):
    if not bpy.app.background:
        raise RuntimeError('Use blender --background --factory-startup --python build.py to protect the active document.')
    start = time.perf_counter()
    if (animated or multicam) and stage != len(PHASES):
        raise ValueError('Animation requires the full scene, omit --stage or use --stage 5.')
    cfg.select_shot(animated, multicam)
    warnings.filterwarnings('ignore', category=DeprecationWarning)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = 'BLENDER_WORKBENCH'
    for phase in PHASES[:stage]:
        for module in phase:
            module_file = importlib.import_module(module)
            module_file.build(scene, stage)
            print(f'{module}  {len(bpy.data.objects):,} objects  {time.perf_counter()-start:.2f}s', flush=True)
        if phase == PHASES[1] and not cfg.ANIMATED:
            from clearance import inspect
            scene['Track survey'] = inspect(scene)
        if phase == PHASES[2] and cfg.MULTICAM:
            importlib.import_module('multicam_sets').build()
        if phase == PHASES[3] and cfg.ANIMATED:
            importlib.import_module('09_animation').build(scene)
    save(scene, stage)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--stage', type=int, choices=range(1, 6), default=5)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--animation', action='store_true')
    mode.add_argument('--multicam', action='store_true')
    args = parser.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
    build(args.stage, args.animation, args.multicam)
