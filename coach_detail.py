from math import cos, pi, sin

import bpy

from geometry import Batch, anchor, circle, lettering, ring_rect, seq
from keyframes import finish_keys


def driving_desk(car):
    panel, gauges = Batch(), Batch()
    panel.slab((0, -1.01, 2.044), (2.07, 0.32, 0.13), 0.09, 'Graphite')
    panel.slab((-0.094, -1.038, 2.177), (1.73, 0.226, 0.204), 0.045, 'Gunmetal', 'Y')
    panel.slab((-0.094, -1.048, 2.29), (1.761, 0.244, 0.036), 0.046, 'Seal')
    for pos_x, width in ((-0.553, 0.369), (-0.094, 0.421), (0.42, 0.382)):
        gauges.slab((pos_x, -1.153, 2.176), (width, 0.019, 0.178), 0.019, 'Seal', 'Y')
        gauges.slab((pos_x, -1.164, 2.176), (width - 0.024, 0.006, 0.156), 0.014, 'Midnight', 'Y')
        for edge in (-1, 1):
            for height in (2.101, 2.25):
                gauges.rod((pos_x + edge * (width / 2 - 0.01), -1.161, height),
                           (pos_x + edge * (width / 2 - 0.01), -1.165, height), 0.003, 'Mirror', 8)
    for step in range(37):
        angle = pi * (0.03 + step * 0.94 / 36)
        def tick(radius):
            return (-0.553 + radius * cos(angle), -1.169, 2.13 + radius * sin(angle))
        color = 'Vermilion' if step < 5 else 'Cyan line' if step < 29 else 'Neon ice'
        gauges.rod(tick(0.088 if step % 6 == 0 else 0.098), tick(0.109), 0.0019, color, 6)
    for level, hue, length in ((2.224, 'Neon ice', 0.198), (2.205, 'Safety', 0.341), (2.186, 'Enamel', 0.294)):
        gauges.box((-0.278 + length / 2, -1.169, level), (length, 0.003, 0.006), hue)
    for column in range(7):
        for row in range(2):
            pos_x = -0.827 + 0.205 * column
            level = 2.078 - 0.041 * row
            gauges.slab((pos_x, -1.179, level), (0.166, 0.022, 0.036), 0.006, 'Grille', 'Y', 2)
            for switch in range(4):
                shade = ('Safety', 'Seafoam', 'Signal amber', 'Ceramic', 'Seal')[(switch + row * 3 + column) % 5]
                gauges.slab((pos_x - 0.055 + switch * 0.037, -1.194, level), (0.028, 0.017, 0.021), 0.004, shade, 'Y', 2)
    for text, pos_x, level, size, color in (
        ('27', -0.553, 2.158, 0.066, 'Tube'), ('km/h', -0.553, 2.121, 0.021, 'Cyan line'),
        ('A7    /    SHINKO', -0.091, 2.146, 0.046, 'Matrix'), ('S - 4 0 2', 0.417, 2.207, 0.052, 'Cyan line'),
        ('AUTO    /    04', 0.419, 2.145, 0.039, 'Tube'),
    ):
        lettering('Desk / instruments', text, 3, (pos_x, -1.171, level), size, color, '-Y', 'display', car, depth=0.0005)
    for side in (-1, 1):
        panel.pipe([(side * 0.925, -1.088, 2.037), (side * 0.944, -1.241, 2.16),
                    (side * 0.944, -1.244, 2.224)], 0.019, 'Mirror')
        panel.rod((side * 0.88, -1.244, 2.237), (side * 1.014, -1.244, 2.237), 0.032, 'Seal', 14)
    panel.finish('Driver / padded binnacle and throttle', 3, 0.004, 2, parent=car)
    gauges.finish('Driver / speedometer and pilot lamps', 3, 0.0009, 2, parent=car)


def saloon(car):
    trim, seats, shelves, travel = Batch(), Batch(), Batch(), Batch()
    for side in (-1, 1):
        for index, station in enumerate(seq(-16.55, -5.7, 0.938)):
            for offset in (0.623, 1.097):
                pos_x = side * offset
                seats.slab((pos_x, station - 0.311, 1.885), (0.373, 0.036, 0.513), 0.073, 'Cloth piping', 'Y', 3)
                seats.slab((pos_x, station - 0.335, 1.981), (0.327, 0.023, 0.246), 0.042, 'Ivory', 'Y', 3)
                seats.slab((pos_x, station - 0.354, 2.095), (0.081, 0.023, 0.027), 0.009, 'Gunmetal', 'Y', 2)
                seats.slab((pos_x, station - 0.336, 1.734), (0.312, 0.022, 0.128), 0.034, 'Seat', 'Y', 2)
                seats.box((pos_x, station - 0.348, 1.781), (0.301, 0.018, 0.011), 'Cloth piping')
                if (index + side) % 4 == 1:
                    seats.box((pos_x, station - 0.349, 1.809), (0.217, 0.004, 0.064), 'Head cloth')
                    seats.box((pos_x, station - 0.352, 1.828), (0.189, 0.003, 0.012), 'Pacific')
            for offset in (0.41, 0.857, 1.306):
                seats.slab((side * offset, station, 1.776), (0.061, 0.476, 0.066), 0.026, 'Graphite', 'X', 2)
                seats.box((side * offset, station + 0.091, 1.692), (0.036, 0.066, 0.154), 'Satin')
        trim.box((side * 0.338, -10.02, 1.219), (0.018, 19.52, 0.002), 'Safety')
        trim.box((side * 0.45, -10.02, 3.185), (0.052, 19.46, 0.022), 'Ivory')
        for offset in (0.122, 0.165, 0.208):
            trim.box((side * offset, -10.02, 3.19), (0.017, 19.46, 0.014), 'Gunmetal')
        for station in seq(-18.99, -0.6, 1.52):
            trim.box((0, station, 3.19), (1.542, 0.034, 0.019), 'Ivory')
        for level in (1.861, 1.907):
            trim.box((side * 1.362, -9.998, level), (0.027, 14.56, 0.026), 'Ivory')
        for station in seq(-16.982, -2.72, 2.016):
            shelves.pipe([(side * 1.364, station, 2.874), (side * 0.952, station, 2.874),
                          (side * 0.913, station, 2.923), (side * 0.913, station, 3.14)], 0.016, 'Satin', 10)
        for offset in (0.929, 1.034, 1.129, 1.224, 1.318):
            shelves.rod((side * offset, -17.059, 2.874), (side * offset, -2.9, 2.874), 0.014, 'Mirror', 8)
        shelves.box((side * 0.939, -9.979, 2.921), (0.028, 14.157, 0.066), 'Satin')
        for along in (-17.15, -2.926):
            shelves.pipe([(side * 1.328, along, 1.21), (side * 0.492, along, 1.339),
                          (side * 0.492, along, 2.348), (side * 0.592, along, 2.563),
                          (side * 1.348, along, 2.59)], 0.022, 'Satin')
    for side, station, color in ((1, -4.34, 'Ochre'), (-1, -8.16, 'Poster'), (1, -15.39, 'Plum')):
        travel.slab((side * 1.106, station, 3.008), (0.288, 0.582, 0.238), 0.063, color, 'X')
        for shift in (-0.166, 0.166):
            travel.slab((side * 1.106, station + shift, 3.008), (0.302, 0.031, 0.244), 0.056, 'Seal', 'Y')
        travel.pipe([(side * 0.96, station + delta, 3.01 + rise) for delta, rise in
                     ((-0.081, 0), (-0.068, 0.059), (0.068, 0.059), (0.081, 0))], 0.013, 'Seal')
    trim.slab((0, -0.144, 2.367), (0.913, 0.056, 1.102), 0.143, 'Seal', 'Y')
    trim.slab((0, -0.176, 2.367), (0.854, 0.016, 1.045), 0.121, 'Office dark', 'Y')
    trim.slab((0, -0.16, 3.015), (1.23, 0.102, 0.231), 0.049, 'Pitch', 'Y')
    trim.slab((-0.85, -0.11, 2.604), (0.261, 0.045, 0.289), 0.049, 'Pacific', 'Y')
    trim.box((0, -0.141, 1.612), (1.166, 0.017, 0.044), 'Safety')
    lettering('Saloon / next stop', 'A7    /    SHINKO', 3, (0, -0.215, 3.015), 0.156, 'Matrix', '-Y', 'display', car)
    lettering('Saloon / coach', '02', 3, (-0.85, -0.137, 2.604), 0.189, 'Tube', '-Y', 'display', car)
    trim.finish('Car 02 / aisle strips, vents and connecting door', 3, 0.003, 2, parent=car)
    seats.finish('Car 02 / tray latches, armrests and pockets', 3, 0.004, 2, parent=car)
    shelves.finish('Car 02 / overhead racks and partitions', 3, 0.003, 1, parent=car)
    travel.finish('Car 02 / carry-on cases', 3, 0.007, 2, parent=car)


def sway_straps():
    handles = bpy.data.objects['Saloon • strap handles and grab poles']
    handles.shape_key_add(name='Suspended')
    for axis, period, amplitude in ((0, 51, 0.053), (1, 37, 0.029)):
        key = handles.shape_key_add(name=('Sway / lateral', 'Sway / travel')[axis], from_mix=False)
        key.slider_min = -1
        for point in key.data:
            if abs(abs(point.co.x) - 0.668) > 0.04:
                continue
            station = round((point.co.y + 16.75) / 0.545)
            weight = 0.84 + 0.16 * sin(1.79 * station + point.co.x)
            point.co[axis] += max(0, 3.032 - point.co.z) * amplitude * weight
        for step in range(17):
            key.value = sin(step * pi / 8 + axis * 0.78)
            key.keyframe_insert(data_path='value', frame=period * step / 16)
    finish_keys(handles.data.shape_keys, loop=True)


def tail(car):
    panel, fittings, lights = Batch(), Batch(), Batch()
    panel.slab((0, -20.02, 2.377), (2.814, 0.057, 2.686), 0.436, 'Enamel', 'Y', 8)
    panel.slab((0, -20.052, 2.665), (2.651, 0.034, 1.662), 0.332, 'Mask', 'Y', 8)
    for level, height, color in ((1.57, 0.212, 'Pacific'), (1.746, 0.055, 'Cyan line'), (1.4, 0.032, 'Vermilion')):
        panel.box((0, -20.056, level), (2.814, 0.022, height), color)
    panel.slab((0, -20.062, 2.236), (0.942, 0.058, 2.164), 0.144, 'Gunmetal', 'Y')
    panel.slab((0, -20.094, 2.21), (0.877, 0.021, 2.106), 0.123, 'Pacific', 'Y')
    panel.slab((0, -20.106, 2.54), (0.706, 0.016, 0.939), 0.104, 'Office dark', 'Y')
    panel.slab((0, -20.117, 3.126), (0.741, 0.022, 0.179), 0.037, 'Mask', 'Y')
    lettering('Tail / destination', 'A7   SHINKO', 3, (0, -20.132, 3.126), 0.112, 'Matrix', '-Y', 'display', car)
    lettering('Tail / fleet', 'S - 4 0 2', 3, (0, -20.112, 1.79), 0.088, 'Ivory', '-Y', 'display', car)
    panel.slab((0, -19.738, 0.921), (2.552, 0.659, 0.362), 0.16, 'Graphite', 'Y')
    fittings.slab((0, -20.087, 0.768), (0.504, 0.382, 0.246), 0.067, 'Axle', 'Y')
    fittings.slab((0, -20.292, 0.768), (0.377, 0.035, 0.143), 0.042, 'Grille', 'Y')
    for side in (-1, 1):
        pos_x = side * 0.866
        panel.slab((pos_x, -20.074, 2.666), (0.663, 0.016, 1.104), 0.112, 'Office dark', 'Y')
        fittings.pipe([(pos_x + dx, -20.086, 2.666 + dz) for dx, dz in ring_rect(0.679, 1.119, 0.122)],
                      0.018, 'Seal', 8, True)
        for level in seq(2.303, 3.045, 0.115):
            fittings.box((pos_x, -20.085, level), (0.644, 0.006, 0.004), 'Gunmetal')
        fittings.rod((side * 0.436, -20.156, 1.863), (side * 0.436, -20.156, 2.352), 0.018, 'Mirror')
        for height in (1.863, 2.352):
            fittings.rod((side * 0.436, -20.083, height), (side * 0.436, -20.156, height), 0.021, 'Satin')
        for slot in range(2):
            center = side * (0.873 + slot * 0.238)
            for along, radius, key in ((-20.089, 0.115, 'Gunmetal'), (-20.113, 0.091, 'Seal'), (-20.133, 0.071, 'Tail')):
                lights.rod((center, along + 0.025, 1.572), (center, along, 1.572), radius, key, 24)
            lights.pipe([(center + dx, -20.13, 1.572 + dz) for dx, dz in circle(0.091, 20)], 0.009, 'Tail', 6, True)
        lights.slab((side * 1.058, -20.083, 3.227), (0.318, 0.024, 0.044), 0.022, 'Tail', 'Y')
        fittings.pipe([(side * (0.39 + 0.049 * step), -20.05, 0.84 - 0.351 * sin(pi * step / 9))
                       for step in range(10)], 0.036, 'Cable')
    panel.finish('Tail / wrapped end shield and vestibule door', 3, 0.007, 2, parent=car)
    fittings.finish('Tail / jumper hoses, coupler, dark glass', 3, 0.003, 2, parent=car)
    lights.finish('Tail / paired red marker optics', 3, 0.0018, 2, parent=car)
    anchor('Focus_Red_Markers', 0, (0, -20.134, 2.025), car)


def dress_train():
    driving_desk(bpy.data.objects['S-402 / Car 01'])
    saloon(bpy.data.objects['S-402 / Car 02'])
    sway_straps()
    tail(bpy.data.objects['S-402 / Car 04'])
