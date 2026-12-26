from dataclasses import dataclass
from math import cos, pi, radians, sin
from typing import Callable

import bpy
from mathutils import Vector

import config as cfg
from geometry import attach
from keyframes import finish_keys


def smooth(fraction):
    amount = min(1, max(0, fraction))
    return amount * amount * (3 - 2 * amount)


def compose(eye, target, focus=None):
    position = Vector(eye)
    direction = Vector(target) - position
    return position, direction.to_track_quat('-Z', 'Y'), focus or direction.length


def cab(fraction):
    sweep = smooth(fraction)
    bounce = 0.004 * sin(12 * pi * fraction)
    eye = (-0.46 + 0.23 * sweep, -1.83 + 0.17 * fraction, 2.533 + 0.05 * sweep + bounce)
    return compose(eye, (0.92 - sweep, 11, 0.51 + 1.12 * sweep), 6.1)


def aisle(fraction):
    push = 0.55 * fraction + 0.45 * smooth(fraction)
    turn = smooth((fraction - 0.23) / 0.84)
    eye = Vector((-0.067 + 0.232 * turn + 0.013 * sin(fraction * 4 * pi),
                  -15.84 + 5.13 * push, 2.521 + 0.069 * turn + 0.006 * sin(fraction * 8 * pi)))
    yaw = radians(3.5 + 59.5 * turn)
    direction = Vector((sin(yaw), cos(yaw), -0.078 + 0.038 * turn))
    return compose(eye, eye + direction, 4.2 - 1.7 * sin(pi * turn) + 4.5 * turn)


def cafe(fraction):
    move = smooth(fraction)
    pan = smooth((fraction + 0.04) / 1.1)
    eye = (-15.052 + 0.348 * move, 77.52 + 0.493 * fraction, 24.272 + 0.124 * move)
    target = (0, 72.35 + 10.22 * pan, 15.91 + 1.008 * move)
    rack = smooth((fraction - 0.06) / 0.29)
    distance = 1 / ((1 - rack) / 1.855 + rack / 16.48)
    return compose(eye, target, distance)


def underpass(fraction):
    crane = 0.36 * fraction + 0.64 * smooth(fraction)
    tilt = smooth((fraction + 0.025) / 0.55)
    eye = (-22.4 + 3.65 * crane, 111.01 - 1.13 * crane, 0.67 + 3.46 * crane)
    target = (-3.21 + 1.71 * tilt, 107.08 + 7.61 * crane, 4.03 + 10.11 * tilt + 1.36 * crane)
    return compose(eye, target)


def running_gear(fraction):
    move = 0.35 * fraction + 0.65 * smooth(fraction)
    eye = (2.74 - 0.44 * move, -7.15 + 1.71 * move, 0.259 + 0.152 * move)
    return compose(eye, (1.06, -4.69 + 1.19 * move, 0.504 + 0.075 * move))


def departure(fraction):
    move = 0.29 * fraction + 0.71 * smooth(fraction)
    eye = (5.64 - 2.07 * move, -21.11 - 12.6175 * fraction, 2.25 - 0.94 * move)
    return compose(eye, (0.27, -17.03 - 2.76 * move, 2.116 - 0.405 * move))


def skyline(fraction):
    lift = 0.53 * fraction + 0.47 * smooth(fraction)
    eye = (7.92 - 30.92 * lift, 64.71 - 19.71 * lift, 24.05 + 44.95 * lift)
    target = (1.08 + 1.32 * lift, 91.56 + 51.44 * lift, 17.86 - 0.98 * lift)
    return compose(eye, target)


@dataclass(frozen=True)
class Shot:
    first: int
    name: str
    title: str
    lens: float
    stop: float
    pose: Callable = None
    coach: int = 0


SHOTS = (
    Shot(1, 'CAM_Hero', 'Kurose / keluar terowongan', 50, 3.5),
    Shot(73, 'CAM_Driver', 'Sudut masinis / A7', 15.8, 6.3, cab, 1),
    Shot(133, 'CAM_Flyby', 'S-402 / tiga perempat', 50, 3.5),
    Shot(193, 'CAM_Saloon', 'Gerbong 02 / lorong ke jendela', 18, 4.5, aisle, 2),
    Shot(289, 'CAM_Kissa', 'Kedai kopi / lantai delapan', 26, 4.0, cafe),
    Shot(385, 'CAM_Underpass', 'Jalan bawah / mendongak', 24, 5.6, underpass),
    Shot(481, 'CAM_Bogie', 'Roda / percikan air', 23, 4.0, running_gear, 4),
    Shot(541, 'CAM_Departure', 'Lampu ekor / arah pelabuhan', 27, 4.0, departure, 4),
    Shot(601, 'CAM_Skyline', 'Minato / naik di atas kota', 29, 7.1, skyline),
)


def cuts():
    for index, shot in enumerate(SHOTS):
        last = SHOTS[index + 1].first - 1 if index + 1 < len(SHOTS) else cfg.SHOT_FRAMES
        yield shot, last


def shot_at(frame):
    return next(shot for shot in reversed(SHOTS) if frame >= shot.first)


def camera_for(shot):
    camera = bpy.data.objects.get(shot.name)
    if camera is None:
        camera = attach(shot.name, bpy.data.cameras.new(shot.name), 0)
    if shot.coach:
        camera.parent = bpy.data.objects[f'S-402 / Car {shot.coach:02}']
    data = camera.data
    data.sensor_width = 36
    data.sensor_fit = 'HORIZONTAL'
    data.lens = shot.lens
    data.clip_start, data.clip_end = 0.025, 1500
    data.passepartout_alpha = 1.0
    data.dof.use_dof = True
    data.dof.aperture_fstop = shot.stop
    data.dof.aperture_blades = 7
    if not shot.pose:
        data.dof.focus_object = bpy.data.objects['Focus_Train_Nose']
    elif shot.pose in (departure, skyline):
        data.dof.focus_object = bpy.data.objects['Focus_Red_Markers']
    camera.rotation_mode = 'QUATERNION'
    camera.animation_data_clear()
    return camera


def bind_cameras(scene, tracking_pose):
    for index, (shot, last) in enumerate(cuts(), 1):
        camera = camera_for(shot)
        previous = None
        for frame in range(shot.first - 1, last + 2):
            if shot.pose:
                fraction = (frame - shot.first) / (last - shot.first)
                position, rotation, focus = shot.pose(fraction)
                if not camera.data.dof.focus_object:
                    camera.data.dof.focus_distance = focus
                    camera.data.keyframe_insert(data_path='dof.focus_distance', frame=frame)
            else:
                position, rotation = tracking_pose(frame)
            if previous is not None and rotation.dot(previous) < 0:
                rotation.negate()
            camera.location = position
            camera.rotation_quaternion = rotation
            camera.keyframe_insert(data_path='location', frame=frame)
            camera.keyframe_insert(data_path='rotation_quaternion', frame=frame)
            previous = rotation
        finish_keys(camera)
        if camera.data.animation_data:
            finish_keys(camera.data)
        camera['Cut'] = (shot.first, last)
        marker = scene.timeline_markers.new(f'{index:02}  {shot.title}', frame=shot.first)
        marker.camera = camera
    scene.frame_set(1)
    scene.camera = bpy.data.objects[SHOTS[0].name]
