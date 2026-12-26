from math import atan2, cos, hypot, pi, radians, sin

import bpy
from mathutils import Vector

import config as cfg
from clearance import inspect
from keyframes import HANDLES, SAMPLES, finish_keys, travel
from rolling_stock import WHEEL_RADIUS
from train_cab import skin


def ease(amount):
    amount = min(1.0, max(0.0, amount))
    return amount * amount * (3 - 2 * amount)


def offset(frame):
    return cfg.nose_at(frame) - cfg.TRAIN_FRONT


def camera_pose(frame):
    ratio = (frame - 1) / (cfg.HERO_FRAME - 1)
    swing = ease((ratio - 0.38) / 0.82) / ease(0.62 / 0.82)
    pos_x = -0.82 - 2.2 * ratio + (cfg.EYE[0] + 3.02) * swing
    pos_y = 24.65 + 7 * ratio + (cfg.EYE[1] - 31.65) * ratio**2
    pos_z = 17.07 + (cfg.EYE[2] - 17.07) * ratio - 0.43 * sin(2 * pi * ratio)
    position = Vector((pos_x, pos_y, pos_z))
    front = Vector((0, cfg.nose_at(frame), cfg.TOR + cfg.CAR_HEIGHT / 2))
    hero_delta = Vector(cfg.AIM) - Vector(cfg.EYE)
    reference = Vector((0, cfg.TRAIN_FRONT, front.z)) - Vector(cfg.EYE)
    yaw_bias = atan2(reference.x, -reference.y) - atan2(hero_delta.x, -hero_delta.y)
    pitch_bias = atan2(hero_delta.z, hero_delta.xy.length) - atan2(reference.z, reference.xy.length)
    bearing = front - position
    yaw = atan2(bearing.x, -bearing.y) + radians(2.58) * (1 - ease(ratio)) - yaw_bias * ease(ratio)
    pitch = atan2(bearing.z, bearing.xy.length) + radians(2.25) * (1 - ease(ratio)) + pitch_bias * ease(ratio)
    direction = Vector((sin(yaw) * cos(pitch), -cos(yaw) * cos(pitch), sin(pitch)))
    return position, direction.to_track_quat('-Z', 'Y')


def dolly(camera):
    camera.animation_data_clear()
    camera.rotation_mode = 'QUATERNION'
    previous = None
    for frame in SAMPLES:
        camera.location, rotation = camera_pose(frame)
        if previous is not None and rotation.dot(previous) < 0:
            rotation.negate()
        camera.rotation_quaternion = rotation
        camera.keyframe_insert(data_path='location', frame=frame)
        camera.keyframe_insert(data_path='rotation_quaternion', frame=frame)
        previous = rotation
    finish_keys(camera)


def wheel_drive(wheels):
    drive = wheels[0]
    for wheel in wheels:
        wheel.animation_data_clear()
    for frame in HANDLES:
        drive.rotation_euler.x = -offset(frame) / WHEEL_RADIUS
        drive.keyframe_insert(data_path='rotation_euler', index=0, frame=frame)
    finish_keys(drive)
    for wheel in wheels[1:]:
        animation = wheel.animation_data_create()
        animation.action = drive.animation_data.action
        if hasattr(animation, 'action_slot'):
            animation.action_slot = drive.animation_data.action_slot


def collector(shoe):
    shoe.animation_data_clear()
    along = shoe.parent.location.y + shoe.location.y
    hinge = shoe.parent.location.z + shoe.location.z
    height = max(vertex.co.z for vertex in shoe.data.vertices)
    for frame in SAMPLES:
        shoe.scale.z = (cfg.contact_height(along + offset(frame)) - hinge) / height
        shoe.keyframe_insert(data_path='scale', index=2, frame=frame)
    finish_keys(shoe)


def wiper_sweep(arm, delay):
    arm.animation_data_clear()
    arm.rotation_quaternion.identity()
    pivot = arm.location
    original = [vertex.co.copy() for vertex in arm.data.vertices]
    for stop in range(9):
        angle = radians(-40 + 7.5 * stop)
        key = arm.shape_key_add(name=f'Glass arc {stop:02}', from_mix=False)
        key.interpolation = 'KEY_LINEAR'
        for vertex, point in zip(key.data, original):
            radius = hypot(point.x, 1.08 * point.z)
            if radius < 0.105:
                continue
            scale = 0.746
            lateral = scale * (point.x * cos(angle) + 1.08 * point.z * sin(angle))
            rise = scale * (point.z * cos(angle) - point.x * sin(angle) / 1.08)
            depth = skin(pivot.x + lateral, pivot.z + rise)[1]
            original_depth = skin(pivot.x + point.x, pivot.z + point.z)[1]
            vertex.co = (lateral, point.y + depth - original_depth, rise)
    keys = arm.data.shape_keys
    keys.use_relative = False
    for frame in range(33):
        fraction = min(1.0, frame / 29)
        keys.eval_time = keys.key_blocks[-1].frame * (0.5 + 0.5 * cos(2 * pi * fraction))
        keys.keyframe_insert(data_path='eval_time', frame=frame - delay)
    finish_keys(keys, loop=True)


def commuter():
    train = bpy.data.collections[cfg.COLLECTIONS[3]].objects
    travel(train['Express • motion'], lambda frame: (0, offset(frame), 0))
    wheel_drive([obj for obj in train if obj.name.startswith('Wheelset')])
    for obj in train:
        if obj.name.startswith('Pantograph'):
            collector(obj)
        elif obj.name.startswith('Wiper'):
            wiper_sweep(obj, 2 if obj.name.startswith('Wiper 1') else 3)


def city():
    for index, (mid_x, along, sign) in enumerate(cfg.TRAFFIC):
        car = bpy.data.objects[f'Avenue • car {index+1:02}']
        step = (7.73 + abs(mid_x) * 0.319) / cfg.FPS
        if cfg.MULTICAM:
            step *= 0.48
        start = 1 if sign > 0 else cfg.SHOT_FRAMES
        travel(car, lambda frame: (mid_x, along + sign * (frame - start) * step, 0))
    beacon = bpy.data.materials['Beacon'].node_tree
    beacon.animation_data_clear()
    lamp = next(node for node in beacon.nodes if node.type == 'BSDF_PRINCIPLED')
    power = lamp.inputs['Emission Strength']
    for frame, watts in ((0, 0.21), (3, 0.21), (5, 13.1), (7, 10.3), (12, 0.49), (18, 0.21), (33, 0.21)):
        power.default_value = watts
        power.keyframe_insert(data_path='default_value', frame=frame)
    finish_keys(beacon, loop=True)


def build(scene):
    scene.render.fps = cfg.FPS
    scene.render.fps_base = 1.0
    scene.frame_start = 1
    scene.frame_end = cfg.SHOT_FRAMES
    scene.frame_step = 1
    scene.sync_mode = 'FRAME_DROP'
    scene.frame_set(cfg.FRAME)
    scene.timeline_markers.clear()
    commuter()
    city()
    if cfg.MULTICAM:
        from multicam import bind_cameras
        bind_cameras(scene, camera_pose)
    else:
        for name, frame in (('01 / Approach', 1), ('02 / Portal', 37), ('03 / K17', 85),
                            ('04 / Over the avenue', 128), ('05 / Hero', cfg.HERO_FRAME), ('Out', cfg.SHOT_FRAMES)):
            scene.timeline_markers.new(name, frame=frame)
        dolly(scene.camera)
    for action in list(bpy.data.actions):
        if not action.users:
            bpy.data.actions.remove(action)
    scene.frame_set(1)
    scene['Track survey'] = inspect(scene)
