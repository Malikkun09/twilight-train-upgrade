import bpy
from math import hypot
from mathutils import Vector
from mathutils.bvhtree import BVHTree

import config as cfg
from rolling_stock import BOGIE_CENTERS, WHEEL_RADIUS
from train_cab import CABIN_END


def require(condition, detail):
    if not condition:
        raise RuntimeError(detail)


def fixed_obstacles(scene):
    vertices, faces = [], []
    names = ('Wayside', 'Swan-neck', 'Portal gantries', 'Inspection railing', 'Rain hoods',
             'Portal •', 'Caged sodium', 'Splayed retaining', 'Glazing • illuminated')
    for obj in scene.objects:
        if obj.type != 'MESH' or not obj.name.startswith(names):
            continue
        start = len(vertices)
        vertices.extend(obj.matrix_world @ vertex.co for vertex in obj.data.vertices)
        faces.extend(tuple(index+start for index in face.vertices) for face in obj.data.polygons)
    return BVHTree.FromPolygons(vertices, faces)


def camera_sets(scene):
    from multicam import SHOTS
    result = {}
    for shot in SHOTS:
        camera = scene.objects[shot.name]
        if not camera.parent and camera.name!='CAM_Kissa':
            continue
        vertices, faces = [], []
        for obj in scene.objects:
            if obj.type!='MESH':
                continue
            if camera.parent:
                if obj.parent != camera.parent or obj.name.startswith(('Wheelset', 'Wiper', 'Pantograph')):
                    continue
                transform = obj.matrix_local
            else:
                if not obj.name.startswith('Kissa /'):
                    continue
                transform = obj.matrix_world
            start = len(vertices)
            vertices.extend(transform @ vertex.co for vertex in obj.data.vertices)
            faces.extend(tuple(index+start for index in face.vertices) for face in obj.data.polygons)
        result[camera.name] = BVHTree.FromPolygons(vertices, faces)
    return result


def check_cut(scene, frame, sets):
    from multicam import shot_at
    shot = shot_at(frame)
    camera = scene.camera
    require(camera.name==shot.name, f'Wrong camera at {frame}: {camera.name}')
    require(abs(camera.data.lens-shot.lens)<0.001 and camera.data.dof.use_dof, 'Lens not configured: '+camera.name)
    if shot.coach:
        require(camera.parent==scene.objects[f'S-402 / Car {shot.coach:02}'], 'Lost camera mount: '+camera.name)
    if camera.name in sets:
        distance = sets[camera.name].find_nearest(camera.location)[3]
        require(distance>camera.data.clip_start+0.02, f'Obstructed lens at {frame}: {distance}')
    if camera.name in ('CAM_Departure','CAM_Skyline'):
        point = camera.matrix_world.inverted() @ scene.objects['Focus_Red_Markers'].matrix_world.translation
        factor = camera.data.lens / (-point.z * camera.data.sensor_width)
        extent = factor * max(abs(point.x), abs(point.y) * cfg.RESOLUTION[0] / cfg.RESOLUTION[1])
        require(point.z<0 and extent<0.48, f'Tail outside camera at {frame}: {extent}')
    return shot.pose is not None


def check_shot(scene, frame, obstacles, sets):
    camera = scene.camera
    origin = camera.matrix_world.translation
    inverse = camera.matrix_world.inverted()
    nose = bpy.data.objects['S-402 / Car 01'].matrix_world.translation
    require(abs(nose.y-cfg.nose_at(frame)) < 0.0001, f'Train timing at {frame}')
    if cfg.MULTICAM and check_cut(scene, frame, sets):
        return 1.0
    if frame == cfg.HERO_FRAME:
        require((origin-Vector(cfg.EYE)).length<0.001, 'Hero dolly mark missed')
        target = inverse @ Vector(cfg.AIM)
        require(target.xy.length<0.0005, 'Hero lens direction changed')
    for point in ((-1.02,-0.31,1.612),(1.02,-0.31,1.612),(0,-0.39,2.56)):
        ray = nose + Vector(point) - origin
        hit = obstacles.ray_cast(origin,ray.normalized(),ray.length)[0]
        require(hit is None, f'Obstructed cab at frame {frame}: {hit}')
    margin = 1.0
    for point in ((-1.42,-0.39,1.68),(1.42,-0.39,1.68),(0,-1.571,3.85),(0,-0.687,0.37)):
        local = inverse @ (nose + Vector(point))
        require(local.z < 0, 'Train behind camera')
        factor = camera.data.lens / (-local.z * camera.data.sensor_width)
        margin = min(margin, 0.5-abs(factor*local.x), 0.5-abs(factor*local.y)*cfg.RESOLUTION[0]/cfg.RESOLUTION[1])
    require(margin>0.022, f'Cab clipped at frame {frame}: {margin}')
    return margin


def inspect(scene):
    train = bpy.data.collections[cfg.COLLECTIONS[3]].objects
    meshes = [obj for obj in train if obj.type == 'MESH']
    tires = [obj for obj in meshes if obj.name.startswith('Wheelset')]
    pans = [obj for obj in meshes if obj.name.startswith('Pantograph')]
    rail = next(obj for obj in bpy.data.collections[cfg.COLLECTIONS[2]].objects if obj.name.startswith('Ground and polished'))
    gauge = 2*min(abs(vertex.co.x) for vertex in rail.data.vertices)
    top = max(vertex.co.z for vertex in rail.data.vertices)
    require(len(tires)==16 and len(pans)==2, 'Missing axle or overhead pickup')
    require(abs(gauge-cfg.GAUGE)<0.00001 and abs(top-cfg.TOR)<0.00001, 'Track datum error')
    require(BOGIE_CENTERS[0]+1.088+WHEEL_RADIUS < CABIN_END, 'Cab skirt touches first wheelset')
    minimum = 100.0
    shoe_error = 0.0
    tire_error = 0.0
    frames = range(1, cfg.SHOT_FRAMES+1) if cfg.ANIMATED else (1,2,3)
    obstacles = fixed_obstacles(scene) if cfg.ANIMATED else None
    sets = camera_sets(scene) if cfg.MULTICAM else None
    margin = 1.0
    for frame in frames:
        scene.frame_set(frame)
        if cfg.ANIMATED:
            margin = min(margin, check_shot(scene, frame, obstacles, sets))
        for tire in tires:
            tire_error = max(tire_error,abs(tire.matrix_world.translation.z-WHEEL_RADIUS-top))
            if cfg.ANIMATED:
                slip = tire.rotation_euler.x*WHEEL_RADIUS + cfg.nose_at(frame)-cfg.TRAIN_FRONT
                require(abs(slip)<0.0001, f'Wheel speed mismatch at frame {frame}')
        for shoe in pans:
            position = shoe.matrix_world.translation
            contact = max((shoe.matrix_world @ vertex.co).z for vertex in shoe.data.vertices)
            shoe_error = max(shoe_error,abs(contact-cfg.contact_height(position.y)))
        if cfg.ANIMATED and frame not in (1,37,85,128,cfg.HERO_FRAME,cfg.SHOT_FRAMES):
            continue
        for obj in meshes:
            transform = obj.matrix_world
            for vertex in obj.data.vertices:
                pos_x,along,level = transform @ vertex.co
                if along > -11.48:
                    continue
                gap = 5.63 - hypot(pos_x-cfg.BORE_X,max(0,level-cfg.SPRING))
                minimum = min(gap,minimum)
                require(along>cfg.BORE_END and level>cfg.DECK, obj.name+' outside bore length/deck')
    scene.frame_set(1 if cfg.ANIMATED else cfg.FRAME)
    require(minimum>0.35, 'Bore intrusion')
    require(tire_error<0.0001 and shoe_error<0.002, 'Rolling or overhead datum lost')
    stats = {'rail_gauge_m':round(gauge,4), 'tire_error_mm':round(tire_error*1000,3), 'shoe_error_mm':round(shoe_error*1000,3),
             'bore_min_clearance_m':round(minimum,3), 'cars':len(cfg.CAR_FRONTS),'axles':len(tires),'pantographs':len(pans)}
    if cfg.ANIMATED:
        rear = cfg.nose_at(1) - len(cfg.CAR_FRONTS)*cfg.CAR_LENGTH - (len(cfg.CAR_FRONTS)-1)*cfg.CAR_GAP
        require(rear-cfg.BORE_END > 1, 'Train tail intersects the end wall')
        stats.update(checked_frames=len(frames), cab_min_frame_margin=round(margin,4), bore_end_m=cfg.BORE_END,
                     tail_clearance_m=round(rear-cfg.BORE_END,3), front_start_m=cfg.nose_at(1),
                     front_end_m=cfg.nose_at(cfg.SHOT_FRAMES), speed_m_s=cfg.SPEED)
        if cfg.MULTICAM:
            stats.update(checked_camera_bindings=len(frames), lens_clearance_sets=sorted(sets),
                         bridge_detail_end_m=cfg.BRIDGE_END)
    print(f'Clearance 1..{frames[-1]} •',stats,flush=True)
    return stats
