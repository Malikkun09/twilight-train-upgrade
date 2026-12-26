from math import pi, cos, sin, radians, sqrt
from random import Random

from mathutils import Vector, Matrix, noise

import config as cfg
from geometry import Batch, lettering, seq


def arc(theta, radius, depth):
    return (cfg.BORE_X + radius * cos(theta), depth, cfg.SPRING + radius * sin(theta))


def arch(mesh, key, inner, outer, back, front, angle_a=0, angle_b=pi, steps=48):
    mesh.loft([[arc(theta, radius, depth) for radius, depth in ((inner, front), (inner, back), (outer, back), (outer, front))]
               for theta in (angle_a + (angle_b-angle_a)*index/steps for index in range(steps + 1))], key)


def cavern():
    shell, ribs, recess, ducts = Batch(), Batch(), Batch(), Batch()
    inner, far, mouth = cfg.RADIUS, cfg.BORE_END, cfg.PORTAL
    length = mouth - far
    center = (mouth + far) / 2
    arch(shell, 'Liner', inner, inner + 0.67, far, mouth - 0.85)
    for side in (-1, 1):
        wall = cfg.BORE_X + side * inner
        shell.box((wall + side*0.34, center, 15.21), (0.68, length, 2.42), 'Liner')
        shell.box((wall - side*0.34, center, 14.3), (0.68, length, 0.6), 'Concrete')
        shell.box((wall - side*0.72, center, 14.61), (0.12, length, 0.19), 'Safety')
        for level in (14.88, 15.03, 15.22, 15.59, 16.16):
            ducts.rod((wall - side*0.135, far, level), (wall - side*0.135, mouth, level), 0.052 if level < 15.2 else 0.035, 'Copper' if level == 15.59 else 'Cable')
        for along in seq(far + 1.5, mouth - 0.7, 2.4):
            ribs.box((wall - side*0.088, along, 15.52), (0.175, 0.057, 1.62), 'Viaduct')
        for along in cfg.tunnel_lamps():
            lamp_x = wall - side*0.33
            recess.box((lamp_x, along, 16.92), (0.34, 1.85, 0.33), 'Marine steel')
            recess.slab((lamp_x - side*0.187, along, 16.89), (0.052, 1.61, 0.145), 0.069, 'Sodium', 'X')
            for offset in (-0.58, 0.0, 0.58):
                recess.box((lamp_x - side*0.22, along+offset, 16.89), (0.02, 0.03, 0.16), 'Zinc')
    for along in seq(far + 4, mouth - 1.5, 4.8):
        arch(ribs, 'Grout', inner - 0.065, inner + 0.015, along - 0.12, along + 0.12, steps=36)
    for off_x in cfg.TRACKS:
        for along in seq(far+4, mouth, 12.5):
            roof = cfg.SPRING + sqrt(inner**2 - (cfg.BORE_X-off_x)**2)
            ribs.box((off_x, along, roof-0.08), (0.52, 0.28, 0.24), 'Marine steel')
            ducts.rod((off_x, along, roof), (off_x, along, cfg.CONTACT+0.02), 0.035, 'Porcelain')
    shell.box((2.1, center, 13.65), (13.4, length, 0.7), 'Concrete')
    shell.box((2.1, far-0.31, 17.6), (14.2, 0.65, 11.4), 'Shadow')
    shell.finish(f'Kurose • {length:g} m sealed tunnel liner', 1, 0.036, 2)
    ribs.finish('Liner ribs • maintenance recesses', 1, 0.012, 2)
    recess.finish('Caged sodium egress strips / 12 m', 1, 0.012)
    ducts.finish('Bore • service lines and insulated droppers', 1, 0.004, 1)


def stonework(rng):
    trim, blocks, wings, services = Batch(), Batch(), Batch(), Batch()
    wet = Batch()
    arch(trim, 'Grout', 5.67, 7.11, -14.88, -11.95, steps=76)
    arch(trim, 'Keystone', 5.63, 5.83, -12.56, -11.67, steps=76)
    arch(trim, 'Concrete', 6.78, 7.09, -13.37, -11.53, steps=76)
    arch(trim, 'Grout', 6.685, 6.78, -12.37, -11.61, steps=76)
    arch(trim, 'Zinc', 7.04, 7.16, -13.44, -11.55, steps=76)
    for index in range(35):
        start, end = index*pi/35 + 0.0018, (index+1)*pi/35 - 0.0018
        arch(blocks, 'Keystone' if index % 7 == 3 else 'Portal', 5.84, 6.71, -12.5, -11.72 + rng.uniform(-0.035, 0.035), start, end, 4)
        for offset in (0.023, 0.064):
            theta = start + offset
            services.rod(arc(theta, 6.51, -11.76), arc(theta, 6.51, -11.65), 0.035, 'Rust', 8)
        for drip in range(5):
            theta = rng.uniform(start, end)
            mid_x, depth, top = arc(theta, 6.67, -11.63)
            runoff = rng.uniform(0.08, 0.84)
            width = rng.uniform(0.009, 0.064)
            wet.polygon([(mid_x-width, depth, top), (mid_x+width, depth, top), (mid_x+width*0.35, depth, top-0.62*runoff),
                         (mid_x, depth, top-runoff), (mid_x-0.5*width, depth, top-runoff*0.35)], 'Seep' if rng.random() < 0.76 else 'Chalk')
    for direction in (-1, 1):
        pivot = cfg.BORE_X + direction*6.34
        trim.box((pivot, -13.02, 15.20), (1.42, 2.09, 2.42), 'Grout')
        for index in range(4):
            blocks.box((pivot, -12.47, 14.29 + 0.6*index), (1.42, 1.5, 0.579), 'Portal')
        for level, height in ((14.16, 0.31), (16.32, 0.18), (16.51, 0.095)):
            blocks.box((pivot, -12.36, level), (1.61, 1.74, height), 'Keystone')
        spin = Matrix.Rotation(-direction*radians(20), 3, 'Z')
        for index in range(4):
            pos_x = pivot + direction * (1.03 + index*0.766)
            pos_y = -10.97 + 2.102*index
            top = 18.68 - 0.8*index
            wings.box((pos_x, pos_y, top/2), (1.07, 2.214, top), 'Concrete', spin)
            wings.box((pos_x, pos_y, top + 0.076), (1.24, 2.248, 0.155), 'Portal', spin)
            for drop in range(3):
                services.rod((pos_x, pos_y, top - 1.2 - drop*1.21), (pos_x - direction*0.62, pos_y+0.227, top-1.25-drop*1.21), 0.083, 'Grout', 10)
        services.pipe([(pivot+direction*0.51, -11.34, 13.92), (pivot+direction*0.51, -11.34, 16.4), (pivot+direction*0.63, -11.35, 17.12), (pivot+direction*0.49, -11.48, 18.4)], 0.071, 'Copper')
        for level in (14.3, 15.61, 16.73):
            services.rod((pivot+direction*0.51, -11.34, level), (pivot+direction*0.51, -11.34, level+0.081), 0.094, 'Zinc')
        for level in (14.23, 16.73, 17.14, 17.55, 17.96):
            blocks.box((pivot+direction*0.035, -11.65, level), (0.47, 0.23, 0.09), 'Pitch')
    wings.box((2.1, -14.1, 6.79), (17.2, 4.2, 13.58), 'Concrete')
    blocks.box((2.1, -11.56, 22.86), (3.14, 0.38, 0.98), 'Keystone')
    blocks.box((2.1, -11.325, 22.86), (2.91, 0.108, 0.801), 'Pacific')
    for offset in (-0.353, 0.353):
        blocks.box((2.1, -11.255, 22.86+offset), (2.78, 0.03, 0.018), 'Safety')
    lettering('Tunnel dedication • KUROSE', '黒 瀬 隧 道', 1, (2.1, -11.25, 22.925), 0.40, 'Chalk', edition='jp', depth=0.014)
    lettering('Tunnel mileage • K04', 'K U R O S E     /     0 4', 1, (2.1, -11.249, 22.587), 0.144, 'Safety', edition='narrow', depth=0.005)
    for mid_x in (0.38, 3.82):
        services.beam((mid_x, -11.71, 23.28), (mid_x, -11.07, 23.45), 0.05, 0.05, 'Marine steel')
        services.box((mid_x, -11.07, 23.36), (0.49, 0.24, 0.115), 'Marine steel')
        services.box((mid_x, -11.07, 23.28), (0.41, 0.17, 0.048), 'Tube')
    trim.finish('Portal • projecting cornice and drip bead', 1, 0.024, 2)
    blocks.finish('Portal • 35 voussoirs and impost blocks', 1, 0.016, 3)
    wings.finish('Splayed retaining wings • expansion joints', 1, 0.052, 3)
    services.finish('Portal • weep holes, spouts and anchors', 1, 0.005, 1)
    wet.finish('Portal • lime leaching and soot wash', 1)


def ridge(rng):
    crag, rock = Batch(), Batch()
    previous = None
    for band in range(45):
        fade = (band / 44)**1.46
        row = []
        for index in range(109):
            theta = pi * index / 108
            reach = 1 / sqrt((cos(theta)/(12.8 if theta < pi/2 else 46))**2 + (sin(theta)/62)**2)
            radius = 6.64 + (reach - 6.64) * fade
            mid_x = cfg.BORE_X + radius * cos(theta)
            level = cfg.SPRING + radius * sin(theta)
            grain = noise.fractal(Vector((mid_x * 0.32, (level - 0.26*mid_x)*1.36, fade*3.9)), 0.9, 2.1, 4)
            slab = noise.noise(Vector((mid_x*0.21, level*0.17, 3.1)))
            thickness = min(1, (radius-6.64)*0.95)
            depth = -13.17 - 15.4*fade + thickness*(1.48*grain+1.72*slab+rng.uniform(-0.36, 0.36))
            row.append((mid_x + grain*0.69*thickness, depth, level + thickness*(slab*0.74 + grain*0.39)))
        current = crag.points(row)
        if previous:
            for index in range(len(row)-1):
                tint = rng.choices(['Basalt', 'Shale', 'Rift', 'Oxide seam'], [62, 22, 12, 4])[0]
                crag.face([previous[index], previous[index+1], current[index+1]], tint)
                crag.face([previous[index], current[index+1], current[index]], tint)
        previous = current
    for band in range(1, 17):
        row = []
        for index in range(109):
            mid_x, depth, level = crag.verts[44*109 + index]
            factor = sin(pi * band/18)
            row.append((mid_x-6.5*factor, depth-2.48*band, level+factor*(12 + rng.uniform(-3, 3))-max(0, band-11)*3.5))
        current = crag.points(row)
        crag.bridge(previous, current, 'Basalt', False)
        previous = current
    crag.finish('Cleft ridge • 70–93 m rain-cut strata', 1, 0.018, 1, angle=45)
    for sign in (-1, 1):
        for step in range(15):
            pos_x = cfg.BORE_X + sign * (7.7 + step * (0.32 if sign == 1 else 1.73))
            rock.slab((pos_x, -40.6, 8.12), (1.9 + rng.random(), 34 + 15*rng.random(), 17.1+rng.random()*1.2), 0.72, 'Basalt', steps=2)
    for index in range(235):
        theta = rng.uniform(0.0, pi)
        flank = rng.uniform(0.0, 1.0)
        reach = 1 / sqrt((cos(theta)/(12.4 if theta < pi/2 else 34))**2 + (sin(theta)/45)**2)
        radius = 7.45 + (reach-7.45)*flank**1.75
        mid_x, depth, level = arc(theta, radius, -13.04 - 12*flank**1.75)
        length = rng.uniform(0.66, 2.48) * min(1, (radius-6.7)*0.62)
        height = rng.uniform(0.24, 1.4)
        layers = []
        for rise, width in ((-height, 0.51), (-height*0.44, 1.05), (height*0.47, 0.88), (height*0.71, 0.56)):
            points = []
            for step in range(7):
                angle = 2*pi*step/7
                dx = length*cos(angle)*width*rng.uniform(0.79, 1.23)
                points.append((mid_x + dx + rise*0.35, depth + 1.6*sin(angle)*width, level + rise + 0.35*dx + rng.uniform(-0.12, 0.12)))
            layers.append(points)
        base = rng.choice(['Shale', 'Basalt', 'Basalt', 'Rift'])
        rock.loft(layers, ('Rift', base, 'Moss' if rng.random() < 0.22 else base))
    rock.finish('Split slate • ledges, faults and seams', 1, 0.025, 1, angle=37)


def growth(rng):
    vegetation, drift = Batch(), Batch()
    for index in range(172):
        theta = rng.uniform(0.04, pi - 0.03)
        radius = 7.19 + rng.uniform(0.0, 0.54)
        mid_x, depth, level = arc(theta, radius, -11.72 - (radius-7.19)*2.38)
        if abs(mid_x - cfg.BORE_X) < 1.74:
            continue
        length = rng.uniform(0.14, 1.12) * (0.65 + sin(4.5*theta)**2)
        start = Vector((mid_x, depth-0.35, level))
        end = Vector((mid_x+rng.uniform(-0.18, 0.18), -11.26, level-length))
        curve = [start.lerp(end, step/5) + Vector((rng.uniform(-0.045, 0.045), 0.33*sin(step*pi/5), 0)) for step in range(6)]
        vegetation.pipe(curve, 0.008, 'Bark', sides=4)
        for step in range(14):
            center = curve[step//3].lerp(curve[step//3+1], (step%3)/3)
            size = rng.uniform(0.027, 0.095)
            side = (-1 if step%2 else 1) * size
            drift.polygon([center, center+Vector((side*0.7, size*0.23, size*0.24)), center+Vector((1.39*side, size, -size*0.77)), center+Vector((side*0.43, size*0.83, -size*0.92))], rng.choice(['Leaf', 'Bracken', 'Moss', 'Cedar']))
    for step in range(108):
        theta = rng.uniform(0.03, pi-0.03)
        mid_x, depth, level = arc(theta, 7.12, rng.uniform(-13.12, -11.59))
        for blade in range(11):
            base = Vector((mid_x + rng.uniform(-0.12, 0.12), depth + rng.uniform(-0.08, 0.08), level))
            tip = base + Vector((rng.uniform(-0.21, 0.21), rng.uniform(-0.22, 0.22), rng.uniform(0.09, 0.48)))
            drift.polygon([base, base.lerp(tip, 0.52)+Vector((-0.028, 0, 0.07)), tip, base.lerp(tip, 0.52)+Vector((0.028, 0, 0.04))], rng.choice(['Moss', 'Lichen', 'Leaf']))
    vegetation.finish('Rain garden • trailing ivy', 1)
    drift.finish('Wet sedge • curled leaves and ferns', 1)


def build(scene, stage):
    rng = Random(cfg.SEED + 1)
    cavern()
    stonework(rng)
    ridge(rng)
    growth(rng)
