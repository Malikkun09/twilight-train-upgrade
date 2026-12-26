from math import sqrt, sin, cos, pi, atan, asin

import bmesh
from mathutils import Matrix, Vector, Quaternion

import config as cfg
from geometry import Batch, circle, lettering, ring_rect

PROFILE = (
    (0.37, 0.691, 1.054), (0.44, 0.538, 1.18), (0.54, 0.393, 1.27), (0.73, 0.198, 1.352),
    (0.95, 0.067, 1.412), (1.05, 0.029, 1.44), (1.14, 0.006, 1.453), (1.22, 0.0, 1.46),
    (1.45, 0.028, 1.466), (1.68, 0.077, 1.468), (1.83, 0.119, 1.466), (1.97, 0.174, 1.463),
    (3.11, 0.633, 1.438), (3.29, 0.712, 1.421), (3.43, 0.798, 1.387), (3.52, 0.887, 1.342),
    (3.63, 1.031, 1.245), (3.72, 1.181, 1.124), (3.80, 1.375, 0.947), (3.85, 1.572, 0.70),
)
GLAZING = ((1.915, 0.656), (1.934, 0.733), (1.971, 0.795), (2.028, 0.847), (2.106, 0.875),
           (2.203, 0.888), (2.57, 0.878), (2.91, 0.856), (3.09, 0.829), (3.175, 0.799),
           (3.245, 0.741), (3.283, 0.657), (3.296, 0.526))
CABIN_END = -2.82
COACH_ROOF = [(1.46,3.26),(1.46,3.384),(1.437,3.498),(1.392,3.587),(1.322,3.678),
              (1.187,3.762),(1.038,3.816),(0.84,3.85)]


def blend_profile(level):
    for left, right in zip(PROFILE, PROFILE[1:]):
        if level <= right[0]:
            ratio = (level-left[0])/(right[0]-left[0])
            return tuple(left[index]+ratio*(right[index]-left[index]) for index in (1,2))
    return PROFILE[-1][1:]


def skin(mid_x, level, offset=0.0):
    setback, width = blend_profile(level)
    unit = min(1, abs(mid_x / width))
    bend = 0.128*unit**2 + 0.15*unit**8 + 0.348*(1-sqrt(max(0, 1-unit*unit)))
    return (mid_x, -setback-bend+offset, level)


def patch(mesh, coords, key, offset, thickness, rim=None):
    area = sum(pos_x*coords[(index+1)%len(coords)][1] - level*coords[(index+1)%len(coords)][0] for index, (pos_x,level) in enumerate(coords))
    if area > 0:
        coords.reverse()
    center = sum((Vector(point) for point in coords),Vector((0,0)))/len(coords)
    edge = []
    for index, point in enumerate(coords):
        start, end = Vector(point), Vector(coords[(index+1)%len(coords)])
        count = 1+int((end-start).length/0.045)
        edge.extend(start.lerp(end,step/count) for step in range(count))
    contour = [skin(*point,offset) for point in edge]
    outer = [skin(*point,offset+thickness) for point in edge]
    rows = [contour,outer]
    for step in range(1,9):
        rows.append([skin(*point.lerp(center,step/9),offset+thickness) for point in edge])
    mesh.loft(rows,key,False,True)
    mesh.polygon(rows[-1],key)
    if rim:
        mesh.pipe(outer, 0.009, rim, 7, True)


def transverse(mesh, low, high, key, count=48, offset=0.0):
    rows = []
    for level in (low, high):
        width = blend_profile(level)[1]
        rows.append([skin(width*cos(pi*step/count), level, offset) for step in range(count+1)])
    mesh.loft(rows, key, False, True, False)


def curved_glazing(body, glass, molding):
    rows, edges = [], []
    for level, ratio in GLAZING:
        edge = blend_profile(level)[1]*ratio
        rows.append([skin(edge*(1-index/20), level, 0.0006) for index in range(41)])
        edges.append(edge)
    glass.loft(rows, 'Windshield', False, True, False)
    outline = rows[0] + [row[-1] for row in rows[1:-1]] + rows[-1][::-1] + [row[0] for row in rows[-2:0:-1]]
    molding.pipe([(pos_x, depth+0.005, level) for pos_x, depth, level in outline], 0.032, 'Seal', 9, True)
    molding.pipe([(pos_x*1.018, depth+0.012, 2.6+(level-2.6)*1.036) for pos_x, depth, level in outline], 0.007, 'Gunmetal', 7, True)
    for side in (-1, 1):
        rows = []
        for level, ratio in GLAZING:
            width = blend_profile(level)[1]
            values = [skin(side*width*sin(asin(ratio)+(pi/2-asin(ratio))*index/12), level) for index in range(13)]
            rows.append(values if side < 0 else values[::-1])
        body.loft(rows, 'Mask', False, True, False)


def side_point(side, along, level, offset=0.0):
    width = blend_profile(level)[1]
    begin = skin(width, level)[1]
    ratio = max(0, min(1, (along-begin) / (CABIN_END-begin)))
    end_width = 1.46
    for (wide,low), (narrow,high) in zip(COACH_ROOF,COACH_ROOF[1:]):
        if low <= level <= high:
            end_width = wide + (narrow-wide)*(level-low)/(high-low)
            break
    return (side*(width*(1-ratio)+end_width*ratio+offset), along, level)


def cab_flank(body, glass, trim, side):
    for start, end, key in ((0.37, 0.54, 'Gunmetal'), (0.54, 0.95, 'Pacific'), (0.95, 1.05, 'Graphite'),
                            (1.05, 1.14, 'Enamel'), (1.14, 1.45, 'Enamel'), (1.45,1.68,'Enamel'),
                            (1.68,1.84,'Enamel'),(1.84,1.915,'Pacific'), (1.915,1.97,'Mask'),
                            (3.125,3.29,'Mask'),(3.29,3.43,'Enamel'),(3.43,3.52,'Enamel'),
                            (3.52,3.63,'Enamel'),(3.63,3.72,'Enamel'),(3.72,3.80,'Pearl'),(3.80,3.85,'Pearl')):
        strips = []
        for level in (start, end):
            edge = skin(side*blend_profile(level)[1],level)
            pair = [edge,side_point(side, CABIN_END, level)]
            strips.append(pair[::-1] if side > 0 else pair)
        body.loft(strips, key, False, True, False)
    lights = [(1.97,-1.135,-2.39), (1.99,-1.056,-2.48), (2.056,-1.006,-2.536), (2.16,-1.025,-2.551),
              (2.91,-1.365,-2.551), (3.029,-1.442,-2.54), (3.098,-1.552,-2.47), (3.125,-1.68,-2.355)]
    runs = []
    for level, forward, rear in lights:
        runs.append([skin(side*blend_profile(level)[1],level), side_point(side,forward,level), side_point(side,rear,level),side_point(side,CABIN_END,level)])
    for index in range(3):
        rows = [row[index:index+2] if side < 0 else row[index:index+2][::-1] for row in runs]
        panel = glass if index == 1 else body
        panel.loft(rows, 'Cab side' if index == 1 else 'Mask', False, True, False)
    trim.pipe([row[1] for row in runs]+[row[2] for row in reversed(runs)], 0.021, 'Seal', 8, True)
    for level, width, key in ((1.56, 0.24, 'Pacific'), (1.744, 0.058, 'Cyan line'), (1.402, 0.029, 'Vermilion')):
        strips = []
        for index in range(9):
            ratio = index/8
            slope = -0.27*ratio**2
            strip = []
            for delta in range(7):
                rise = level+slope+(delta/6-0.5)*width
                begin = skin(side*blend_profile(rise)[1],rise,0.009)[1]
                strip.append(side_point(side, CABIN_END+(begin-CABIN_END)*ratio, rise, 0.006))
            strips.append(strip)
        body.loft(strips if side < 0 else strips[::-1],key,False,True,False)
    trim.slab((side*1.465,-2.716,2.46), (0.016,0.043,1.146), 0.018, 'Gunmetal', 'X')
    for offset in range(7):
        trim.box((side*1.45,-2.65+0.068*offset,1.199),(0.042,0.023,0.2),'Grille')
    trim.rod((side*1.43,-1.67,3.142),(side*1.428,-2.44,3.142),0.024,'Gunmetal',8)


def shell(parent):
    body, molding, glass, lower = Batch(), Batch(), Batch(), Batch()
    profile = ((0.37, 'Gunmetal'), (0.44,'Gunmetal'), (0.54, 'Pacific'), (0.73,'Pacific'), (0.95,'Mask'),
               (1.05, 'Enamel'), (1.14,'Enamel'), (1.22,'Enamel'), (1.45,'Enamel'), (1.68,'Enamel'),
               (1.83, 'Mask'), (1.915,None), (3.296,'Mask'), (3.375,'Enamel'), (3.43,'Enamel'),
               (3.52, 'Enamel'), (3.63,'Enamel'), (3.72,'Pearl'), (3.80,'Pearl'), (3.85,None))
    for (level, key), (next_level, _) in zip(profile,profile[1:]):
        if key:
            transverse(body, level, next_level, key)
    for side in (-1,1):
        cab_flank(body, glass, molding, side)
        for level, width, key in ((1.56,0.24,'Pacific'), (1.744,0.058,'Cyan line'), (1.402,0.029,'Vermilion')):
            rows = []
            for index in range(33):
                ratio = index/32
                height = level - 0.27 - 0.22*ratio + 0.046*ratio**3
                limits = []
                for delta in range(7):
                    rise = height + width*(delta/6-0.5)*(1-0.48*ratio)
                    limits.append(skin(side*(blend_profile(rise)[1]+0.005)*cos(ratio*pi/2),rise,0.009))
                rows.append(limits)
            body.loft(rows if side < 0 else rows[::-1],key,False,True,False)
    curved_glazing(body, glass, molding)
    for level, key in ((0.37,'Gunmetal'),(3.85,'Pearl')):
        width = blend_profile(level)[1]
        points = [skin(width*cos(pi*index/48),level) for index in range(49)]
        points.extend([side_point(-1,CABIN_END,level),side_point(1,CABIN_END,level)])
        body.polygon(points if level>3 else points[::-1],key)
    lower.slab((0,-1.68,1.31),(2.6,2.14,0.28),0.19,'Graphite')
    lower.slab((0,-1.16,1.79),(2.41,1.43,0.32),0.21,'Grille')
    lower.slab((0,-1.21,1.965),(2.09,1.23,0.065),0.13,'Mask')
    for offset in (-0.59,0.08,0.53):
        lower.slab((offset,-0.89,2.028),(0.3,0.21,0.117),0.028,'Gunmetal')
    lower.slab((-0.54,-2.088,2.17),(0.59,0.24,0.983),0.103,'Graphite','Y')
    lower.slab((-0.54,-2.031,2.739),(0.47,0.211,0.262),0.062,'Seal','Y')
    lower.box((0,-2.737,2.295),(2.79,0.087,2.21),'Gunmetal')
    lower.slab((0,-2.681,2.614),(0.526,0.034,0.81),0.067,'Cab side','Y')
    shell_obj = body.finish('01 • compound cab loft / wraparound mask',3,0.003,2,parent=parent,angle=43)
    welded = bmesh.new()
    welded.from_mesh(shell_obj.data)
    bmesh.ops.remove_doubles(welded,verts=list(welded.verts),dist=0.000008)
    welded.normal_update()
    welded.to_mesh(shell_obj.data)
    welded.free()
    pane = glass.finish('01 • raked windscreen and cab quarter lights',3,parent=parent)
    pane['single_surface'] = 'thin laminated glazing'
    molding.finish('01 • EPDM windscreen seal and drip molding',3,0.002,1,parent=parent,angle=52)
    lower.finish('01 • driving desk, bulkhead and seat',3,0.017,2,parent=parent)


def headlights(parent):
    housings, luminous, features = Batch(), Batch(), Batch()
    for side in (-1,1):
        outline = [(0.502,1.665),(0.551,1.73),(1.255,1.858),(1.356,1.863),(1.381,1.792),
                   (1.317,1.54),(1.208,1.466),(0.694,1.458),(0.58,1.533)]
        patch(housings, [(side*pos_x,level) for pos_x,level in outline],'Mask',0.009,0.024,'Gunmetal')
        line = [(0.589,1.672), (0.696,1.706), (0.89,1.735), (1.096,1.773), (1.292,1.805), (1.329,1.799), (1.331,1.763)]
        luminous.pipe([skin(side*pos_x, level, 0.055) for pos_x,level in line],0.019,'DRL',9)
        for lamp, level, diameter in ((0.885,1.597,0.166),(1.132,1.611,0.188)):
            center = Vector(skin(side*lamp,level,0.049))
            outward = Vector((side*0.195,1,0.038)).normalized()
            for start, finish, factor, key in ((-0.033,0.004,0.623,'Gunmetal'),(0.004,0.028,0.545,'Mirror'),(0.028,0.033,0.446,'Mask'),(0.033,0.043,0.361,'Headlight')):
                luminous.rod(center+start*outward, center+finish*outward, diameter*factor,key,24)
            luminous.pipe([tuple(center+0.037*outward+Vector((dx,-side*0.195*dx,dz))) for dx,dz in circle(diameter*0.436,24)],0.007,'DRL',6,True)
        for index in range(3):
            center = Vector(skin(side*(0.667+0.032*index),1.606,0.047))
            luminous.rod(center, center+Vector((side*0.003,0.024,0)),0.012,'Marker',8)
        marker = [(1.096,3.342),(1.231,3.306),(1.305,3.246),(1.324,3.213)]
        housings.pipe([skin(side*pos_x,level,0.026) for pos_x,level in marker],0.044,'Graphite',8)
        luminous.pipe([skin(side*pos_x,level,0.063) for pos_x,level in marker],0.018,'Marker',8)
        for level in (0.717,0.758,0.799,0.84,0.881):
            features.pipe([skin(side*(0.677+index*0.107),level+0.005*index,0.011) for index in range(6)],0.0145,'Grille',6)
        for pos_x in (0.636,1.239):
            rivet = Vector(skin(side*pos_x,0.926,0.003))
            features.rod(rivet, rivet+Vector((0,0.021,0)),0.022,'Bolts',8)
        features.pipe([skin(side*pos_x, level, 0.01) for pos_x,level in ((0.58,1.055),(0.601,0.926),(0.591,0.773),(0.536,0.647),(0.47,0.526))],0.009,'Seal',6)
    patch(features, ring_offset(0,0.879,0.874,0.267,0.071),'Mask',0.012,0.021,'Flange')
    for level in (0.818,0.871,0.924):
        features.box((0,skin(0,level)[1]+0.052,level),(0.74,0.023,0.018),'Gunmetal')
    patch(features,ring_offset(0,0.56,0.47,0.182,0.032),'Gunmetal',0.019,0.049,'Seal')
    features.slab((0,-0.33,0.57),(0.296,0.082,0.102),0.023,'Grille','Y')
    for side in (-1,1):
        for row in range(2):
            badge = [(0.006,1.441+row*0.095), (0.195+0.088*row,1.553+row*0.102), (0.277+row*0.056,1.646+row*0.074), (0.053,1.566+row*0.082)]
            patch(features,[(side*pos_x,level) for pos_x,level in badge],'Pacific' if row==0 else 'Cyan line',0.012,0.01)
    lettering('Fleet • S-402', 'S - 4 0 2', 3, (0,0.022,1.382),0.085,'Pacific',edition='display',parent=parent)
    housings.finish('01 • sculpted lamp bezels',3,0.003,2,parent=parent,angle=45)
    luminous.finish('01 • twin projectors, DRLs and corners',3,0.0018,1,parent=parent,angle=48)
    features.finish('01 • pilot, cooling vanes and swift crest',3,0.002,1,parent=parent,angle=48)


def ring_offset(mid_x, level, width, height, radius):
    return [(mid_x+dx,level+dz) for dx,dz in ring_rect(width,height,radius,5)]


def destination(parent):
    sign = Batch()
    pitch = atan(0.406)
    spin = Matrix.Rotation(pitch, 3, 'X')
    sign.box((0,-0.676,3.125),(1.868,0.154,0.274),'Mask',spin)
    sign.box((-0.692,-0.596,3.15),(0.396,0.015,0.216),'Pacific',spin)
    sign.box((-0.45,-0.591,3.153),(0.009,0.011,0.184),'Dawn',spin)
    sign.finish('01 • route matrix hood',3,0.006,2,parent=parent)
    for title, text, mid_x, level, size, key, edition in (
        ('Line','A7',-0.693,3.15,0.212,'Neon ice','display'),
        ('Terminus','新 港',-0.157,3.153,0.254,'Matrix','jp'),
        ('Express','SHINKO',0.508,3.153,0.204,'Matrix','narrow'),
    ):
        lettering('01 • '+title, text, 3, (mid_x,-0.578,level), size, key, edition=edition, parent=parent, tilt=pitch, spacing=1.04)


def wipers(parent):
    for index, (mid_x, extension) in enumerate(((-0.83,0.432),(0.139,0.463))):
        base = Vector(skin(mid_x,1.939,0.049))
        tool = Batch()
        tool.rod((0,-0.055,0),(0,0.032,0),0.053,'Gunmetal',16)
        tool.rod((0,0.032,0),(0,0.04,0),0.027,'Bolts',8)
        for extra in (-0.019,0.019):
            arm = [Vector(skin(mid_x+extension*ratio+extra,1.938+ratio*0.688,0.084))-base for ratio in (0.0,0.45,1.0)]
            tool.pipe(arm,0.011,'Grille',7)
        for offset, width, key in ((0.032,0.017,'Seal'),(0.056,0.011,'Gunmetal')):
            blade = [Vector(skin(mid_x+extension+0.279*ratio,2.626+0.422*ratio,offset))-base for ratio in (-1,-0.64,0,0.64,1)]
            tool.pipe(blade,width,key,7)
        tool.rod(blade[2],arm[-1],0.032,'Gunmetal',8)
        obj = tool.finish(f'Wiper {index+1} • articulated sweep',3,0.001,1,base,parent,50)
        obj.rotation_mode = 'QUATERNION'
        for frame in (1,2,3):
            obj.rotation_quaternion = Quaternion((0,1,0.407),0.029*(frame-2))
            obj.keyframe_insert(data_path='rotation_quaternion',frame=frame)


def build_cab(parent):
    shell(parent)
    headlights(parent)
    destination(parent)
    wipers(parent)
