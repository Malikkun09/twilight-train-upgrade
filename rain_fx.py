from math import ceil, sin, cos, pi, radians, tan
from random import Random

import bpy
from mathutils import Vector

import config as cfg
from geometry import Batch, box, linked, seq, translate_frames
from keyframes import finish_keys, loop_offset, travel
from rolling_stock import BOGIE_CENTERS


class RainField:
    def __init__(self, generator):
        self.rng = generator
        self.geometry = Batch()
        self.transparency = []

    def streak(self, center, length, radius, material, direction=None):
        rng = self.rng
        if direction is None:
            direction = Vector((tan(radians(rng.uniform(8,12))),rng.uniform(-0.047,0.022),-1)).normalized()
        half = direction*(length*0.5)
        side = Vector((0.913,0.401,rng.uniform(-0.074,0.074)))*radius
        ridge = Vector((-0.44,0.87,0))*radius*rng.uniform(0.14,0.762)
        start, end = center-half, center+half
        row = self.geometry.points([start,center-side-half*0.37,center+ridge-half*0.37,center+side-half*0.37,
                                    center-side*0.861+half*0.56,center+ridge+half*0.56,center+side*0.861+half*0.56,end])
        for face in ((0,1,2),(0,2,3),(1,4,5,2),(2,5,6,3),(4,7,5),(5,7,6)):
            self.geometry.face([row[index] for index in face],material,True)
        power = rng.uniform(0.284,0.954)
        self.transparency.extend((0.0,power*0.58,power,power*0.713,power*0.65,power*0.967,power*0.693,0.0))

    def finish(self, title, speed, parent=None):
        obj = self.geometry.finish(title,5,parent=parent)
        falloff = obj.data.attributes.new('falloff','FLOAT','POINT')
        falloff.data.foreach_set('value',self.transparency)
        obj.visible_shadow = False
        obj.visible_diffuse = False
        obj.visible_volume_scatter = False
        obj.visible_glossy = False
        if speed is not None:
            translate_frames(obj,speed)
        return obj


def rain_curtains(rng):
    height = 28.0 if cfg.MULTICAM else 22.4
    base = -4.0 if cfg.MULTICAM else 5.0
    ceiling = 62.0 if cfg.MULTICAM else 31.0
    strips = (
        ('01 • near lens', 3100, (-16, 1.6), (9, 56), 7.76, 9.1, 0.64, 'Rain'),
        ('02 • track and portal', 6830, (-16, 23), (-11.43, 56), 8.33, 10.2, 1.0, 'Rain'),
        ('03 • headlight corridor', 3690, (-4.72, 8.53), (-11.43, 51), 9.11, 9.7, 0.91, 'Rain glints'),
    )
    if cfg.MULTICAM:
        strips = (
            ('01 • near lens', 4480, (-26.3, 7.3), (-0.5, 76.5), 7.76, 9.1, 0.64, 'Rain'),
            ('02 • track and portal', 8870, (-26, 23), (-11.43, 65.57), 8.33, 10.2, 1.0, 'Rain'),
            ('03 • headlight corridor', 4230, (-4.72, 8.53), (-11.43, 65.57), 9.11, 9.7, 0.91, 'Rain glints'),
        )
    for tag, count, width, depth, speed, angle, scale, shade in strips:
        wind = tan(radians(angle))
        field = RainField(rng)
        for index in range(count):
            level = rng.uniform(base, base + height)
            center = Vector((rng.uniform(*width) - wind*(level - 17), rng.uniform(*depth), level))
            if tag.startswith('03') and index % 4 == 0:
                side, mid_x, along, mid_z, sign_width, sign_height, *rest = rng.choice(cfg.NEON_BLADES)
                center.x = mid_x - side*rng.uniform(0.3, 2.8) - wind*(level - mid_z)
                center.y = along + rng.uniform(-sign_width, sign_width)
            direction = Vector((wind + rng.uniform(-0.015, 0.015), 0, -1)).normalized()
            field.streak(center, rng.uniform(0.049, 0.171)*scale, rng.uniform(0.00131, 0.00444)*scale, shade, direction)
        title = 'Downpour / ' + tag
        master = field.finish(title, None)
        master.visible_transmission = cfg.MULTICAM
        copies = ceil((speed * cfg.SHOT_FRAMES / cfg.FPS + ceiling - base) / height)
        velocity = Vector((wind, 0, -1))
        for block in range(3 if cfg.MULTICAM else 1):
            shift = Vector((0, block * (depth[1] - depth[0]), 0))
            for index in reversed(range(copies)):
                sheet = linked(master, title, (0, 0, 0)) if index or block else master
                travel(sheet, lambda frame: shift + velocity * ((frame-1)*speed/cfg.FPS - height*index))


def camera_rain(scene,rng):
    scene.frame_set(cfg.FRAME)
    camera = scene.camera.matrix_world
    for name, count, low, high, size, speed in (
        ('01 • near lens',734,3.8,15.75,0.666,0.112),
        ('02 • track and portal',6950,15.2,70.12,1.0,0.137),
    ):
        field = RainField(rng)
        for index in range(count):
            depth = rng.uniform(low,high)
            center = camera @ Vector((rng.uniform(-0.398,0.398)*depth,rng.uniform(-0.175,0.185)*depth,-depth))
            if (center.y<=-11.5 and abs(center.x-2.1)<6.31) or center.z<0.02:
                continue
            if abs(center.x)<1.505 and center.y<32.05 and cfg.TOR<center.z<cfg.TOR+4.17:
                continue
            field.streak(center,rng.uniform(0.049,0.176)*size,rng.uniform(0.00119,0.00471)*size,'Rain')
        field.finish('Downpour / '+name,(speed*0.174,-0.002,-speed))


def pools_of_light(rng):
    lights = RainField(rng)
    for index in range(2022):
        ahead = rng.uniform(0.07,14.9)
        center = Vector((rng.choice((-1,1))+rng.uniform(-1,1)*(0.36+0.284*ahead),cfg.TRAIN_FRONT+ahead,max(14.11,16.262-0.134*ahead)+rng.uniform(-1.24,1.987)))
        if center.z > 14.139:
            lights.streak(center,rng.uniform(0.038,0.173),rng.uniform(0.00102,0.00336),'Rain glints')
    for side,along in cfg.DECK_LAMPS:
        if along>50:
            continue
        for particle in range(219):
            pos_x = 2.1+side*5.07+rng.uniform(-1.57,1.57)
            if abs(pos_x)<1.56 and along<32:
                continue
            center = Vector((pos_x,along+rng.uniform(-1.77,1.78),rng.uniform(14.25,19.71)))
            lights.streak(center,rng.uniform(0.036,0.162),rng.uniform(0.00133,0.004748),'Rain glints')
    for side,mid_x,along,height,width,length,*rest in cfg.NEON_BLADES:
        for particle in range(151):
            center = Vector((mid_x-side*rng.uniform(0.233,2.139),along+rng.uniform(-width,width),height+rng.uniform(-length/2,length/2)))
            lights.streak(center,rng.uniform(0.062,0.223),rng.uniform(0.002,0.0041),'Rain glints')
    lights.finish('Downpour / 03 • light cones and marquees',(0.024,-0.002,-0.141))


def water_surface(rng):
    films = Batch()
    groups = 7 if cfg.ANIMATED else 1
    waves = [(Batch(), RainField(rng), []) for index in range(groups)]
    for side in (-1,1):
        for step in range(46):
            along = -10.93+step*1.94+rng.uniform(-0.152,0.152)
            mid_x = 2.1+side*5.337+rng.uniform(-0.166,0.166)
            radius, length = rng.uniform(0.166,0.423),rng.uniform(0.322,0.701)
            surface = 14.0935
            outline = []
            for index in range(31):
                theta = index*2*pi/31
                factor = rng.uniform(0.843,1.139)
                outline.append((mid_x+radius*factor*cos(theta),along+length*factor*sin(theta),surface))
            films.polygon(outline,'Puddle')
            for splash in range(rng.randrange(2,6)):
                rings, crown, centers = waves[(step+3*splash) % groups]
                first = len(rings.verts)
                epicenter = Vector((mid_x+radius*rng.uniform(-0.436,0.436),along+length*rng.uniform(-0.503,0.503),surface+0.0016))
                size = rng.uniform(0.022,0.117)
                start = rng.uniform(0,pi)
                for ring in (size,size*0.64):
                    rings.pipe([epicenter+Vector((ring*cos(start+angle),ring*sin(start+angle),0.00082*sin(5*angle))) for angle in seq(0,5.82,0.412)],0.00155,'Ripples',4)
                centers.append((first, len(rings.verts), epicenter))
                if rng.random()<0.43:
                    for index in range(6):
                        off_x,off_y = cos(index*pi/3),sin(index*pi/3)
                        direction = Vector((off_x,off_y,rng.uniform(0.788,1.912))).normalized()
                        crown.streak(epicenter+Vector((off_x*0.021,off_y*0.021,rng.uniform(0.011,0.056))),rng.uniform(0.008,0.022),0.0019,'Spray',direction)
    films.finish('Crown splash • irregular puddle islands',5)
    for phase, (rings, crown, centers) in enumerate(waves):
        crests = rings.finish('Crown splash • paired broken capillaries',5)
        spray = crown.finish('Crown splash • upward drops', None if cfg.ANIMATED else (0.002,0.001,0.0159))
        if not cfg.ANIMATED:
            continue
        crests.shape_key_add(name='Full ring')
        impact = crests.shape_key_add(name='Impact radius')
        for first, last, origin in centers:
            for index in range(first, last):
                vertex = impact.data[index]
                vertex.co.xy = origin.xy.lerp(vertex.co.xy, 0.18)
        cycle = 11 + phase % 4
        delay = phase * 2.37
        for fraction, amount in ((0, 1), (0.82, 0), (1, 1)):
            impact.value = amount
            impact.keyframe_insert(data_path='value', frame=cycle*fraction-delay)
        finish_keys(crests.data.shape_keys, loop=True)
        loop_offset(crests, cycle, delay, ((0, (0,0,-0.007)), (0.12, (0,0,0.001)), (0.49, (0,0,0)),
                                           (0.82, (0,0,-0.007)), (1, (0,0,-0.007))))
        loop_offset(spray, cycle, delay, ((0, (0,0,-0.082)), (0.18, (0,0,0.011)), (0.27, (0,0,0.015)),
                                          (0.56, (0,0,-0.082)), (1, (0,0,-0.082))))


def wheel_wash(rng, hidden):
    motion = bpy.data.objects['Express • motion']
    sprays = [RainField(rng) for index in range(5 if cfg.ANIMATED else 1)]
    for front in (cfg.CAR_FRONTS if cfg.MULTICAM else cfg.CAR_FRONTS[:2]):
        for local in BOGIE_CENTERS:
            along = front+local
            for side in (-1,1):
                mist = box('Wheel wash • soft local envelope',5,(side*1.015,along-0.631,cfg.TOR+0.187),(1.26,4.26,0.702),'Mist',0.0,motion)
                hidden.append(mist)
                for axle in (-1,1):
                    for index in range(72):
                        behind = rng.uniform(0.04,1.39)
                        point = Vector((side*(0.785+behind*rng.uniform(0.054,0.469)),along+axle*1.088-behind,cfg.TOR+rng.uniform(-0.028,0.408)*behind))
                        direction = Vector((side*rng.random()*0.78,-1,rng.uniform(-0.23,0.6))).normalized()
                        sprays[index % len(sprays)].streak(point,rng.uniform(0.018,0.081),rng.uniform(0.0011,0.0036),'Spray',direction)
    for phase, spray in enumerate(sprays):
        burst = spray.finish('Wheel wash • ballast spray', None if cfg.ANIMATED else (0.0,-0.177,0.031),motion)
        if cfg.ANIMATED:
            loop_offset(burst, 10.7, 2.14*phase, ((0, (0,0.4,-1.21)), (0.2, (0,0.27,-0.25)), (0.39, (0,0,0.012)),
                                                  (0.57, (0,-0.25,0.04)), (0.89, (0,-0.668,-1.21)), (1, (0,0.4,-1.21))))


def build_rain(scene):
    rng = Random(cfg.SEED+51)
    volume = box('Rain • bounded atmosphere / not a world volume',5,(46.4,17.36,79.8),(262,516,168),'Downpour',0.0)
    hidden = [volume]
    if cfg.ANIMATED:
        rain_curtains(rng)
    else:
        camera_rain(scene,rng)
        pools_of_light(rng)
    water_surface(rng)
    wheel_wash(rng,hidden)
    bpy.context.view_layer.update()
    for obj in hidden:
        obj.display_type = 'WIRE'
        obj.hide_set(True)
        obj.hide_render = False
    if cfg.MULTICAM:
        for obj in bpy.data.collections[cfg.COLLECTIONS[5]].objects:
            if obj.name.startswith('Downpour /'):
                obj.hide_set(True)
    scene.frame_set(cfg.FRAME)
