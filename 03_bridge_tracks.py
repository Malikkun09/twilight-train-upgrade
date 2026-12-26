from math import ceil, pi, sin, cos
from random import Random

import config as cfg
from geometry import Batch, linked, seq, lettering


def structure():
    girders, bearings, works, skyline = Batch(), Batch(), Batch(), Batch()
    for station in seq(cfg.PORTAL, cfg.BRIDGE_END - 1, 24.25):
        mid = station+12.125
        girders.box((2.1, mid, 13.66), (12.6, 24.23, 0.68), 'Deck')
        girders.box((2.1, mid, 13.29), (12.33, 24.212, 0.18), 'Grout')
        for pos_x in (-2.81, 0, 4.2, 7.01):
            girders.box((pos_x, mid, 12.18), (0.43, 24.18, 2.1), 'Viaduct')
            girders.box((pos_x, mid, 11.08), (0.84, 24.18, 0.19), 'Flange')
        for offset in seq(0.22, 24.23, 3.396):
            girders.box((2.1, station+offset, 12.06), (11.42, 0.29, 1.67), 'Marine steel')
        for side in (-1, 1):
            pos_x = 2.1 + side*5.75
            girders.box((pos_x, mid, 12.24), (0.16, 24.17, 2.36), 'Viaduct')
            for level in (11.03, 13.25):
                girders.box((pos_x, mid, level), (0.72, 24.19, 0.155), 'Flange')
            for index in range(9):
                along = station + 0.12 + 3*index
                works.box((pos_x+side*0.16, along, 12.16), (0.29, 0.15, 2.09), 'Flange')
                for level in (11.37, 12.93):
                    works.box((pos_x+side*0.244, along, level), (0.14, 0.58, 0.48), 'Marine steel')
                if index < 8:
                    height_a, height_b = (11.23, 13.12) if index % 2 else (13.12, 11.23)
                    works.beam((pos_x+side*0.23, along, height_a), (pos_x+side*0.23, along+2.95, height_b), 0.145, 0.17, 'Viaduct')
                    works.beam((pos_x+side*0.321, along, height_a), (pos_x+side*0.321, along+2.95, height_b), 0.052, 0.245, 'Flange')
    for along in seq(12.25, cfg.BRIDGE_END, 24.25):
        bearings.slab((2.1, along, 0.58), (5.24, 4.78, 1.16), 0.46, 'Concrete')
        bearings.slab((2.1, along, 4.62), (4.52, 3.7, 8.41), 0.56, 'Concrete')
        bearings.loft([[(2.1+dx*radius, along+dy*1.83, level) for dx, dy in ((-1,-1),(1,-1),(1,1),(-1,1))] for radius, level in ((1.94, 7.33),(5.86, 9.68),(5.86, 10.42))], 'Concrete')
        for pos_x in (-2.81, 0, 4.2, 7.01):
            for level, width, key in ((10.51, 1.03, 'Grout'), (10.67, 0.81, 'Seal'), (10.875, 0.91, 'Flange')):
                bearings.box((pos_x, along, level), (width, 1.33, 0.213), key)
        for side in (-1, 1):
            bearings.box((2.1+side*2.221, along, 4.64), (0.13, 1.32, 6.72), 'Grout')
            bearings.box((2.1+side*2.32, along, 1.55), (0.074, 1.26, 0.39), 'Safety')
            bearings.box((2.1+side*2.32, along, 1.85), (0.074, 1.26, 0.15), 'Pitch')
    length = 450 - cfg.BRIDGE_END
    center = cfg.BRIDGE_END + length / 2
    skyline.box((2.1, center, 13.55), (12.6, length, 0.90), 'Deck')
    for along in seq(cfg.BRIDGE_END + 24.25, 450, 24.25):
        skyline.slab((2.1, along, 5.44), (4.06, 3.43, 10.88), 0.49, 'Concrete', steps=2)
        skyline.box((2.1, along, 10.92), (11.4, 3.82, 1.15), 'Concrete')
    for side in (-1, 1):
        skyline.box((2.1+side*4.49, center, 12.15), (1.73, length, 2.26), 'Viaduct')
        for level in (14.2, 15.1):
            skyline.box((2.1+side*6, center, level), (0.18, length, 0.17), 'Zinc')
        for along in seq(cfg.BRIDGE_END, 450, 3.85):
            skyline.box((2.1+side*6, along, 14.56), (0.11, 0.11, 1.12), 'Viaduct')
    girders.finish('Span K04 • prestressed deck and I girders', 2, 0.036)
    bearings.finish('Hammerhead piers • elastomeric bearings', 2, 0.032, 3)
    works.finish('Warren truss • gussets and stiffeners', 2, 0.017)
    skyline.finish('Elevated approach to Minato • km 0.450', 2, 0.046, 1)


def catwalk(rng):
    plates, hardware, pipes, stains, fence = Batch(), Batch(), Batch(), Batch(), Batch()
    for side in (-1, 1):
        edge = 2.1+side*6.17
        outer = 2.1+side*6.30
        walkway = 2.1+side*5.34
        plates.box((edge, 36.5, 14.095), (0.245, 97, 0.19), 'Concrete')
        plates.box((2.1+side*4.26, 36.5, 14.135), (0.38, 97, 0.27), 'Viaduct')
        for along in seq(-12, 84.8, 1.94):
            plates.box((walkway, along+0.97, 14.046), (1.48, 1.923, 0.092), 'Deck')
            plates.box((2.1+side*4.26, along+0.97, 14.28), (0.424, 1.924, 0.06), 'Zinc')
            plates.box((edge, along, 14.206), (0.21, 0.24, 0.055), 'Rust')
            fence.box((edge, along, 14.677), (0.059, 0.062, 0.981), 'Zinc')
            for offset in (-0.077, 0.077):
                hardware.rod((edge, along+offset, 14.21), (edge, along+offset, 14.258), 0.023, 'Bolts', 6)
        for height, thickness in ((14.44, 0.016), (14.71, 0.016), (14.96, 0.018), (15.18, 0.031)):
            fence.rod((edge, -12, height), (edge, 85, height), thickness, 'Flange' if thickness < 0.03 else 'Zinc', 8)
        for rise, radius, key in ((12.24, 0.135, 'Rust'), (12.6, 0.076, 'Copper'), (12.82, 0.046, 'Marine steel')):
            mid_x = outer + side*0.12
            pipes.rod((mid_x, -12, rise), (mid_x, 85, rise), radius, key, 12)
            for along in seq(-11.99, 85, 4.85):
                pipes.rod((mid_x, along, rise), (mid_x, along+0.13, rise), radius+0.026, 'Flange')
        for along in seq(-11.99, 85, 4.85):
            plates.box((outer+side*0.11, along, 12.69), (0.115, 0.08, 1.52), 'Marine steel')
            plates.box((outer+side*0.084, along, 12.04), (0.56, 0.081, 0.091), 'Marine steel')
            pipes.pipe([(edge, along+0.48, 14.02), (outer+side*0.125, along+0.48, 13.92), (outer+side*0.21, along+0.48, 13.78), (outer+side*0.21, along+0.48, 13.11)], 0.069, 'Zinc')
        for along in seq(-11.83, 84.9, 0.482):
            for level in (11.045, 13.21, 13.79):
                outer_x = edge+side*(-0.074 if level < 13.4 else 0.13)
                hardware.rod((outer_x, along, level), (outer_x + side*0.046, along, level), 0.033, 'Bolts', 6)
                end = rng.uniform(0.086, 0.54)
                depth = outer_x+side*0.02 if level > 13.4 else 2.1+side*5.836
                stains.polygon([(depth, along-0.044, level), (depth, along+0.044, level), (depth, along+0.013, level-end*0.6), (depth, along-0.002, level-end)], 'Runoff' if level < 13.4 else rng.choice(['Chalk','Seep','Seep']))
        for start in seq(-12, 82, 8):
            for offset in (0, 0.08, 0.135):
                pipes.pipe([(outer+side*0.119, start+step, 13.6+offset-0.31*sin(step*pi/8)) for step in range(9)], 0.022, 'Cable', 6)
    kit = (plates.finish('Walkways • kerbs, cable lids and brackets', 2, 0.011, 2),
           hardware.finish('Anchors • oxidised hex bolts', 2, 0.003, 1),
           pipes.finish('Alongside • mains, conduits and runoff spouts', 6, 0.004, 1, angle=47),
           fence.finish('Inspection railing • four tube guard', 2, 0.004, 1, angle=49),
           stains.finish('Deposits • iron oxide and efflorescence', 2))
    if cfg.MULTICAM:
        for assembly in kit:
            linked(assembly, assembly.name, (0, 97, 0))


def steelways():
    running, rolled, trackbed, pads = Batch(), Batch(), Batch(), Batch()
    for track_x in cfg.TRACKS:
        for side in (-1, 1):
            center = track_x + side*cfg.RAIL_OFFSET
            for start, finish in ((cfg.BORE_END, 85), (85, 450)):
                span, length = (start+finish)*0.5, finish-start
                running.box((center, span, cfg.TOR-0.012), (cfg.HEAD_WIDTH, length, 0.024), 'Rail head')
                profile = [(-0.073, -0.18), (0.073, -0.18), (0.073, -0.16), (0.013, -0.143), (0.009, -0.056),
                           (0.033, -0.041), (0.035, -0.024), (-0.035, -0.024), (-0.033,-0.041), (-0.009,-0.056), (-0.013,-0.143), (-0.073,-0.16)]
                rolled.loft([[(center+offset, along, cfg.TOR+rise) for offset, rise in profile] for along in (finish, start)], 'Rail web')
        trackbed.loft([[(track_x+offset, along, 14+relief) for offset, relief in ((-1.99,0), (1.99,0), (1.63,0.329), (0.54,0.335), (0,0.315), (-0.54,0.335), (-1.63,0.329))] for along in (450,cfg.BORE_END)], 'Ballast')
        for along in seq(cfg.BORE_END+0.3, 449.98, cfg.SLEEPER_PITCH):
            pads.slab((track_x, along, 14.33), (2.66, 0.246, 0.18), 0.033, 'Sleeper', steps=1)
            if (cfg.ANIMATED or -14.2 < along) and along < (cfg.BRIDGE_END if cfg.MULTICAM else 72):
                for side in (-1, 1):
                    pads.box((track_x+side*cfg.RAIL_OFFSET, along, 14.43), (0.356, 0.238, 0.02), 'Seal')
    running.finish('Ground and polished crown • 1435 mm inside gauge', 2, 0.0054, 3)
    rolled.finish('Rails • rolled foot, web and fillets', 2, 0.0034)
    trackbed.finish('Crushed basalt • oil-stained shoulders', 2, 0.044)
    pads.finish('Prestressed sleepers • 650 mm centres', 2, 0.006, 1)
    anchors = Batch()
    for index in range(5):
        for side in (-1, 1):
            for offset in (-1, 1):
                center = cfg.RAIL_OFFSET*side
                along = index*cfg.SLEEPER_PITCH
                anchors.rod((center+offset*0.132, along, 14.437), (center+offset*0.132, along, 14.50), 0.029, 'Rust', 6)
                anchors.pipe([(center+offset*dx, along+dy, 14+rise) for dx, dy, rise in ((0.045,-0.061,0.459), (0.083,-0.079,0.494), (0.143,-0.061,0.486),(0.151,0.06,0.486), (0.08,0.085,0.494),(0.045,0.063,0.459))], 0.011, 'Rail web', 5)
    template = anchors.finish('E-clips • 01', 2, position=(0, -13.45, 0))
    for track_x in cfg.TRACKS:
        for along in seq(-13.45, 127 if cfg.MULTICAM else 65, 3.25):
            if track_x or along > -13.449:
                linked(template, 'E-clips', (track_x, along, 0))


def ballast(rng):
    prototypes = []
    for variant in range(2):
        scatter = Batch()
        for index in range(1450):
            mid_x = rng.uniform(-1.92, 1.92)
            mid_y = rng.uniform(-1.625, 1.625)
            if abs(mid_y - round(mid_y/cfg.SLEEPER_PITCH)*cfg.SLEEPER_PITCH) < 0.126 and abs(mid_x) < 1.36:
                continue
            width = rng.uniform(0.021, 0.066)
            depth = width * rng.uniform(0.56, 1.41)
            level = 14.324 - max(0, abs(mid_x)-1.63)*0.88 - max(0, 0.52-abs(mid_x))*0.029
            level += rng.uniform(-0.006, 0.021)
            angle = rng.random()*pi
            facets = rng.choice([4,5,6])
            color = rng.choice(['Stone ash','Stone blue','Stone umber','Stone coal','Stone blue']) if abs(mid_x) > 0.34 else rng.choice(['Stone coal','Oil','Stone umber'])
            rings = []
            for rise, size in ((-0.42, 0.78), (0.2, 1.0), (0.68, 0.49)):
                points = []
                for corner in range(facets):
                    theta = corner*2*pi/facets+angle+rng.uniform(-0.25,0.25)
                    points.append((mid_x+cos(theta)*width*size, mid_y+sin(theta)*depth*size, level+width*(rise+rng.uniform(-0.19,0.19))))
                rings.append(points)
            scatter.loft(rings, color)
        prototypes.append(scatter.finish('Aggregate • cut field ' + str(variant+1), 2, position=(cfg.TRACKS[variant], -8.9, 0)))
    for track_x in cfg.TRACKS:
        for along in seq(-5.65, 103 if cfg.MULTICAM else 48, 3.25):
            linked(rng.choice(prototypes), 'Aggregate • rotated instance', (track_x, along, 0), rotation=rng.choice([0, pi]))


def overhead():
    supports, pipes, contact, truss, stains = Batch(), Batch(), Batch(), Batch(), Batch()
    for index, along in enumerate(seq(cfg.GANTRY_START, 450, cfg.GANTRY_PITCH)):
        for direction in (-1, 1):
            mid_x = cfg.BORE_X + direction*5.22
            supports.box((mid_x, along, 14.25), (0.68, 0.66, 0.322), 'Concrete')
            supports.box((mid_x, along, 14.46), (0.57, 0.58, 0.112), 'Rust')
            if along < (cfg.BRIDGE_END if cfg.MULTICAM else 100):
                for flange in (-1, 1):
                    supports.box((mid_x, along+flange*0.143, 18.28), (0.27, 0.029, 7.56), 'Flange')
                    for bolt_x in (-0.207, 0.207):
                        pipes.rod((mid_x+bolt_x, along+flange*0.21, 14.51), (mid_x+bolt_x, along+flange*0.21, 14.59), 0.043, 'Bolts', 6)
                        stains.polygon([(mid_x+bolt_x-0.03,along+flange*0.331,14.41),(mid_x+bolt_x+0.035,along+flange*0.331,14.41),(mid_x+bolt_x,along+flange*0.331,14.105)], 'Runoff')
                supports.box((mid_x, along, 18.28), (0.038, 0.275, 7.56), 'Viaduct')
                for height in (14.72, 15.03, 15.34):
                    supports.box((mid_x, along, height), (0.273, 0.318, 0.104), 'Safety')
                for level in seq(16, 21.85, 0.43):
                    pipes.rod((mid_x+direction*0.19, along, level),(mid_x, along, level),0.021,'Zinc', 6)
                supports.box((mid_x, along + 0.185, 16.22), (0.36, 0.055, 0.51), 'Enamel')
                lettering('Mast ID', f'K\n{index+1:02}', 2, (mid_x, along+0.221, 16.22), 0.22, 'Pitch', edition='narrow')
            else:
                supports.box((mid_x, along, 18.28), (0.23, 0.28, 7.56), 'Viaduct')
            truss.beam((mid_x, along, 20.56), (mid_x-direction*1.36, along, 21.54), 0.093, 0.13, 'Flange')
        for level in (21.52, 22.0):
            supports.box((2.1, along, level), (10.48, 0.287, 0.086), 'Flange')
        for step in range(20):
            left = -3.12 + 0.522*step
            bottom, top = (21.52,22) if step%2 else (22,21.52)
            truss.beam((left,along,bottom),(left+0.522,along,top),0.058,0.062,'Viaduct')
        for track_x in cfg.TRACKS:
            pipes.rod((track_x,along,21.50),(track_x,along,21.056),0.045,'Zinc')
            for level in seq(21.145,21.48,0.068):
                pipes.rod((track_x,along,level),(track_x,along,level+0.048),0.106,'Porcelain',8,0.063)
            direction = 1 if track_x else -1
            pipes.rod((track_x+direction*1.44,along,21.5),(track_x+direction*1.44,along,20.206),0.027,'Zinc',8)
            pipes.rod((track_x+direction*1.44,along,20.22),(track_x,along,cfg.CONTACT+0.015),0.019,'Zinc',8)
    approach_spans = ceil((cfg.GANTRY_START - cfg.BORE_END) / cfg.GANTRY_PITCH)
    for track_x in cfg.TRACKS:
        for start in seq(cfg.GANTRY_START - approach_spans * cfg.GANTRY_PITCH, 442, cfg.GANTRY_PITCH):
            messenger = []
            wire = []
            for step in range(13):
                ratio = step/12
                along = start+ratio*cfg.GANTRY_PITCH
                top = 21.08-0.574*4*ratio*(1-ratio)
                height = cfg.contact_height(along)
                messenger.append((track_x, along, top))
                wire.append((track_x, along, height+0.009))
                if step%2 == 0 and step < 12:
                    contact.rod((track_x,along,height+0.009),(track_x,along,top),0.0058,'Catenary',5)
            contact.pipe(messenger,0.0125,'Catenary',7)
            contact.pipe(wire,0.009,'Copper',8)
        for direction in (-1,1):
            pos_x = cfg.BORE_X + direction * (5.23 + track_x*0.046)
            for start in seq(cfg.GANTRY_START,420,25):
                contact.pipe([(pos_x, start+step*2.5, 21.8-0.8*sin(step*pi/10)-track_x*0.105) for step in range(11)], 0.017,'Cable',6)
    supports.finish('Portal gantries • 25 m centres', 2, 0.008)
    pipes.finish('Insulator stacks and registration arms', 2, 0.004, 1, angle=50)
    truss.finish('Galvanized overhead lattice', 2, 0.005, 1)
    contact.finish('Messenger • sagged contact wire and droppers', 2)
    stains.finish('Mast feet • oxide bleed', 2)


def lamp_posts():
    hardware, caps = Batch(), Batch()
    for index, (side, along) in enumerate(cfg.DECK_LAMPS):
        mid_x = 2.1 + side*6.09
        hardware.rod((mid_x,along,14.14), (mid_x,along,14.92),0.115,'Marine steel',12,0.087)
        hardware.rod((mid_x,along,14.92), (mid_x,along,18.64),0.071,'Zinc',12,0.044)
        hardware.pipe([(mid_x-side*0.72*(1-cos(step*pi/16)),along,18.64+0.72*sin(step*pi/16)) for step in range(9)],0.043,'Zinc',8)
        caps.slab((mid_x-side*1.02,along,19.36), (0.79,0.318,0.14),0.14,'Viaduct')
        caps.slab((mid_x-side*1.02,along,19.28), (0.67,0.298,0.072),0.113,'Tube' if index%4==2 else 'Sodium')
    hardware.finish('Swan-neck deck lanterns',2,0.006,1,angle=48)
    caps.finish('Rain hoods • sodium and retrofit LED',2,0.014,2)


def build(scene, stage):
    rng = Random(cfg.SEED + 2)
    structure()
    catwalk(rng)
    steelways()
    ballast(rng)
    overhead()
    lamp_posts()
