from math import pi, cos, sin
from random import Random

import config as cfg
from district import build_district
from geometry import Batch, anchor, circle, linked, lettering, seq, translate_frames, ring_rect


def signals():
    posts, lights, controls = Batch(), Batch(), Batch()
    for index, (mid_x,along,aspect) in enumerate(cfg.SIGNALS):
        posts.box((mid_x,along,14.224),(0.623,0.629,0.27),'Concrete')
        posts.rod((mid_x,along,14.29),(mid_x,along,17.762),0.084,'Viaduct',12)
        posts.rod((mid_x,along,14.29),(mid_x,along,14.951),0.129,'Safety',12)
        posts.slab((mid_x,along+0.087,16.974),(0.717,0.218,1.699),0.35,'Enamel','Y')
        posts.slab((mid_x,along+0.207,16.974),(0.663,0.139,1.644),0.321,'Graphite','Y')
        for slot, shade in enumerate(('Tail','Signal amber','Green')):
            level = 16.555+slot*0.424
            for start, radius, key in ((0.24,0.209,'Gunmetal'),(0.299,0.161,'Seal'),(0.322,0.144,shade if aspect==shade else 'Mask')):
                lights.rod((mid_x,along+start,level),(mid_x,along+start+0.035,level),radius,key,24)
            cap = []
            for depth in (0.266,0.511):
                cap.append([(mid_x+0.213*cos(pi*step/16),along+depth,level+0.215*sin(pi*step/16)) for step in range(17)])
            lights.loft(cap,'Seal',False,True,False)
        controls.box((mid_x,along+0.144,15.928),(0.425,0.057,0.228),'Pitch')
        lettering('Block signal • number',f'K{17+index}',6,(mid_x,along+0.181,15.93),0.194,'Chalk',edition='display')
        for edge in (-1,1):
            posts.rod((mid_x+edge*0.183,along-0.237,14.28),(mid_x+edge*0.183,along-0.237,16.867),0.019,'Zinc',6)
        for rise in seq(14.404,16.82,0.267):
            posts.rod((mid_x-0.182,along-0.237,rise),(mid_x+0.182,along-0.237,rise),0.017,'Zinc',6)
    for index,(mid_x,along,speed) in enumerate(((-3.045,14.031,65),(7.307,6.513,45),(-3.235,55.923,80))):
        posts.rod((mid_x,along,14.12),(mid_x,along,15.836),0.045,'Zinc')
        for offset, radius, key in ((0,0.411,'Safety'),(0.031,0.374,'Pitch'),(0.051,0.342,'Chalk')):
            posts.rod((mid_x,along+offset,15.785),(mid_x,along+offset+0.027,15.785),radius,key,24)
        lettering('Permanent speed board',str(speed),6,(mid_x,along+0.095,15.785),0.526,'Pitch',edition='narrow')
    for index in range(8):
        mid_x = -2.832 if index%2==0 else 7.032
        along = (-6.36,4.41,15.18,27.95,43.21,49.73,58.26,69.03)[index]
        controls.box((mid_x,along,14.176),(0.762,1.287,0.183),'Concrete')
        controls.slab((mid_x,along,14.796),(0.562,1.095,1.121),0.047,'Viaduct')
        controls.box((mid_x,along,15.391),(0.66,1.197,0.096),'Zinc')
        for side in (-1,1):
            controls.box((mid_x+side*0.294,along,14.821),(0.023,0.959,0.952),'Tin')
            controls.box((mid_x+side*0.311,along+0.322,14.782),(0.025,0.042,0.184),'Cable')
            controls.box((mid_x+side*0.319,along-0.108,14.786),(0.014,0.223,0.141),'Safety')
            for slot in range(4):
                controls.box((mid_x+side*0.311,along,15.042+0.053*slot),(0.017,0.741,0.018),'Grille')
        posts.pipe([(mid_x,along+0.52,14.64),(mid_x,along+0.626,14.56),(mid_x,along+0.75,14.231),(mid_x,along+1.23,14.126)],0.035,'Cable',8)
    posts.finish('Wayside • signal ladders and speed boards',6,0.007,1,angle=49)
    lights.finish('Wayside • three aspect signals and hoods',6,0.004,1)
    controls.finish('Wayside • relay cases and terminal panels',6,0.005,1)


def thoroughfare():
    paving, kerb, paint, poles, fittings = Batch(), Batch(), Batch(), Batch(), Batch()
    paving.box((2.1,191.25,-0.221),(491,547.5,0.442),'Asphalt')
    for mid_x in (-11.313, -0.62, 4.87, 12.88):
        kerb.box((mid_x,217.5,0.088),(0.242,456,0.176),'Pavers')
    for mid_x in (-11.017,-0.899,5.164,12.612):
        paint.box((mid_x,217.51,0.003),(0.114,455.01,0.006),'Street')
    for mid_x in (-7.65,-4.152,9.086):
        for along in seq(-8.7,445,6.72):
            paint.box((mid_x,along,0.004),(0.144,3.452,0.008),'Street')
    for along in (1.12,45.71,88.23,131.4):
        for mid_x in list(seq(-10.9,-0.9,0.91))+list(seq(5.3,12.62,0.91)):
            paint.box((mid_x,along,0.007),(0.382,3.16,0.01),'Street')
    kerb.box((-13.436,218.5,0.066),(3.86,456,0.132),'Pavers')
    kerb.box((15.7,218.5,0.066),(5.5,456,0.132),'Pavers')
    for side, along in cfg.STREET_LAMPS:
        mid_x = -12.36 if side<0 else 13.834
        poles.rod((mid_x,along,0.11),(mid_x,along,0.926),0.191,'Gunmetal',10,0.135)
        poles.rod((mid_x,along,0.91),(mid_x,along,6.505),0.117,'Zinc',10,0.066)
        poles.pipe([(mid_x,along,6.432),(mid_x-side*0.166,along,6.726),(mid_x-side*0.621,along,6.967),(mid_x-side*1.82,along,7.075)],0.069,'Zinc',8)
        fittings.slab((mid_x-side*2.127,along,7.085),(1.033,0.453,0.193),0.184,'Viaduct')
        fittings.slab((mid_x-side*2.127,along,6.972),(0.924,0.378,0.081),0.126,'Sodium')
    paving.finish('Wet avenue • street datum 0.00 m',4,0.07)
    kerb.finish('Boulevard • concrete kerbs',4,0.024)
    paint.finish('Boulevard • reflections in crossing paint',4,0.002,1)
    poles.finish('Avenue • bent galvanized masts',4,0.009,1,angle=48)
    fittings.finish('Avenue • rain lenses',4,0.018,2)


def sedan(color, cab):
    shell, equipment = Batch(), Batch()
    shell.slab((0,0,0.592),(1.896,4.582,0.719),0.421,color,steps=5)
    shell.slab((0,0,0.34),(1.911,4.512,0.179),0.335,'Gunmetal')
    shell.loft([[(dx,center+dy,level) for dx,dy in ring_rect(width,length,0.228,3)] for width,length,level,center in ((1.785,3.44,0.916,-0.193),(1.437,2.186,1.496,-0.238))],'Glass car')
    shell.slab((0,-0.236,1.5),(1.45,2.253,0.102),0.226,color)
    for side in (-1,1):
        for offset in (-1.476,1.395):
            equipment.rod((side*0.73,offset,0.339),(side*0.951,offset,0.339),0.339,'Graphite',20)
            equipment.rod((side*0.954,offset,0.339),(side*0.97,offset,0.339),0.191,'Zinc',16)
        shell.beam((side*0.888,-0.123,0.909),(side*0.722,-0.123,1.509),0.103,0.109,'Jet')
        shell.slab((side*0.617,2.245,0.772),(0.476,0.121,0.143),0.059,'DRL','Y')
        shell.slab((side*0.693,-2.25,0.787),(0.455,0.121,0.17),0.061,'Tail','Y')
        shell.slab((side*0.937,0.836,1.035),(0.25,0.18,0.149),0.066,color)
    shell.slab((0,2.293,0.594),(0.903,0.046,0.219),0.062,'Grille','Y')
    shell.box((0,-2.308,0.601),(0.39,0.01,0.114),'Chalk')
    if cab:
        shell.slab((0,-0.152,1.643),(0.582,0.266,0.206),0.078,'Tube','Y')
    return shell.finish('Street traffic • taxi' if cab else 'Street traffic • sedan',6,0.014,2),equipment.finish('Street traffic • wet tires',6,0.008,1)


def vehicles(rng):
    library = {}
    for index, (mid_x,along,direction) in enumerate(cfg.TRAFFIC):
        car = anchor(f'Avenue • car {index+1:02}',6,(mid_x,along,0))
        car.rotation_euler.z = 0 if direction>0 else pi
        translate_frames(car,(0,direction*rng.uniform(0.19,0.302),0))
        color = ('Taxi','Jet','Car silver','Car red','Pearl')[index%5]
        if color not in library:
            library[color] = sedan(color,color=='Taxi')
            for part in library[color]:
                part.parent = car
        else:
            for part in library[color]:
                linked(part,part.name,(0,0,0),car)
        trail = Batch()
        for side in (-1,1):
            trail.rod((0.682*side,-2.322,0.79),(0.682*side,-rng.uniform(2.709,3.712),0.79),0.025,'Tail',6,0.002)
        trail.finish('Avenue • brake light streaks',6,parent=car)


def build(scene, stage):
    build_district()
    thoroughfare()
    vehicles(Random(cfg.SEED+5))
    signals()
    scene.frame_set(cfg.FRAME)
