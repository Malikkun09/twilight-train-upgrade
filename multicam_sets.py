from math import cos, pi, sin
from random import Random

import bpy
from mathutils import Matrix, Vector

import config as cfg
from coach_detail import dress_train
from district import shell
from geometry import Batch, circle, lettering, seq


def bay_window():
    walls, window, glass = Batch(), Batch(), Batch()
    base = 22.4
    walls.slab((-14.25, 78, base), (2.21, 6.33, 0.192), 0.116, 'Tile slate')
    walls.slab((-14.25, 78, base + 3.2), (2.21, 6.33, 0.208), 0.116, 'Tile slate')
    walls.box((-13.297, 78, base + 0.32), (0.131, 6.206, 0.642), 'Walnut')
    walls.box((-13.509, 78, 23.012), (0.51, 6.2, 0.081), 'Teak')
    walls.box((-13.704, 78, 22.936), (0.036, 6.16, 0.107), 'Walnut')
    for side in (-1, 1):
        walls.box((-14.21, 78 + side * 3.064, 24), (2.04, 0.161, 3.1), 'Walnut')
    posts = (75, 76.442, 79.255, 81)
    for station in posts:
        window.box((-13.282, station, 24.23), (0.112, 0.071, 2.49), 'Mullion')
        window.box((-13.356, station, 24.23), (0.073, 0.091, 2.49), 'Walnut')
        for sign in (-1, 1):
            window.box((-13.289, station + 0.042 * sign, 24.23), (0.046, 0.017, 2.49), 'Seal')
    for level in (23.071, 24.894, 25.429):
        window.box((-13.292, 78, level), (0.151, 6.02, 0.058), 'Walnut')
        window.box((-13.359, 78, level + 0.023), (0.071, 6.02, 0.009), 'Copper')
    for left, right in zip(posts, posts[1:]):
        glass.polygon([(-13.278, position, level) for position, level in
                       ((left, 23.07), (right, 23.07), (right, 25.45), (left, 25.45))], 'Cafe pane')
    for level in seq(24.484, 25.46, 0.074):
        window.box((-13.408, 78, level), (0.094, 6.01, 0.012), 'Teak', Matrix.Rotation(0.32, 3, 'Y'))
    for along in (76.609, 79.157):
        for shift in (0, 0.018):
            window.rod((-13.424, along + shift, 23.645), (-13.424, along + shift, 25.46), 0.0031, 'Canvas', 6)
        window.rod((-13.424, along, 23.594), (-13.424, along, 23.656), 0.015, 'Copper', 10, 0.009)
    walls.finish('Kissa / eighth-floor counter and bay', 4, 0.009, 3)
    window.finish('Kissa / timber casements and slatted blind', 4, 0.0028, 2)
    glass.finish('Kissa / rain-streaked picture window', 4)


def coffee():
    cup, books, garden = Batch(), Batch(), Batch()
    top = 23.0525
    origin = Vector((-13.559, 77.33, top))
    def revolution(part, base, curve, material):
        part.loft([[base + Vector((dx, dy, height)) for dx, dy in circle(radius, 48)]
                   for radius, height in curve], material, True, True)
    revolution(cup, origin, ((0.06, 0), (0.099, 0.011), (0.1, 0.016), (0.076, 0.014), (0.049, 0.009)), 'Ivory')
    revolution(cup, origin, ((0.036, 0.009), (0.038, 0.019), (0.049, 0.024), (0.054, 0.065),
                             (0.053, 0.106), (0.052, 0.11), (0.048, 0.11), (0.047, 0.025)), 'Celadon')
    revolution(cup, origin, ((0.047, 0.096), (0.048, 0.102)), 'Espresso')
    for radius, rise, key in ((0.051, 0.11, 'Ivory'), (0.053, 0.099, 'Ivory'), (0.045, 0.102, 'Ochre')):
        cup.pipe([origin + Vector((dx, dy, rise)) for dx, dy in circle(radius, 40)], 0.0016, key, 6, True)
    cup.pipe([origin + Vector((0, -0.049 - 0.034 * sin(step * pi / 20), 0.064 + 0.027 * cos(step * pi / 20)))
              for step in range(21)], 0.0076, 'Celadon', 9)
    cup.polygon([origin + Vector((0.00151 * (13 * cos(angle) - 5 * cos(2 * angle) - 2 * cos(3 * angle) - cos(4 * angle)),
                                0.024 * sin(angle) ** 3, 0.1024)) for angle in seq(0, 2 * pi, pi / 20)], 'Milk')
    for index, color in enumerate(('Walnut', 'Seafoam', 'Plum')):
        spin = Matrix.Rotation((0.087, -0.155, 0.237)[index], 3, 'Z')
        for level, height, shade in ((0.002, 0.004, color), (0.021, 0.034, 'Head cloth'), (0.04, 0.004, color)):
            books.box((-13.568, 76.764, top + 0.042 * index + level), (0.269, 0.206, height), shade, spin)
    books.slab((-13.612, 78.115, top + 0.014), (0.205, 0.148, 0.028), 0.014, 'Poster')
    books.slab((-13.605, 78.115, top + 0.015), (0.199, 0.151, 0.02), 0.012, 'Canvas')
    for index in range(5):
        books.box((-13.63 + index * 0.012, 78.117, top + 0.0285), (0.004, 0.075, 0.001), 'Safety')
    books.rod((-13.667, 78.193, top + 0.032), (-13.538, 78.153, top + 0.036), 0.006, 'Copper')
    rng = Random(cfg.SEED + 12)
    for along in (76.334, 79.171):
        pot = Vector((-13.572, along, top))
        revolution(garden, pot, ((0.078, 0), (0.117, 0.141), (0.12, 0.161)), 'Ivory')
        revolution(garden, pot, ((0.112, 0.161), (0.112, 0.162)), 'Espresso')
        for index in range(26):
            theta = 2 * pi * index / 26
            root = pot + Vector((0, 0, 0.156))
            spread = Vector((cos(theta), sin(theta), 0)) * rng.uniform(0.142, 0.329)
            lateral = Vector((-sin(theta), cos(theta), 0)) * rng.uniform(0.027, 0.065)
            peak = root + Vector((0, 0, rng.uniform(0.17, 0.461))) + spread * 0.34
            garden.rod(root, peak, 0.0032, 'Cedar', 6)
            frond = []
            for step in range(8):
                fraction = step / 7
                center = peak + spread * 0.669 * fraction + Vector((0, 0, 0.041 * sin(pi * fraction) - 0.106 * fraction**2))
                width = sin(pi * fraction) * 0.977 + 0.024
                frond.append([center + sign * lateral * width + Vector((0, 0, 0.013 * width * abs(sign))) for sign in (-1, 0, 1)])
            garden.loft(frond, rng.choice(('Leaf', 'Bracken', 'Cedar')), False, True, False)
    cup.finish('Kissa / stoneware and flat white', 6, 0.0005, 2, angle=55)
    books.finish('Kissa / paperbacks and sketchbook', 6, 0.0011, 2)
    garden.finish('Kissa / window ferns', 6, 0.001, 1, angle=54)


def cross_street():
    details, signs = Batch(), Batch()
    for side in (-1, 1):
        along = 110.46 + side * 2.371
        details.box((-23.45, along, 0.071), (16.02, 0.484, 0.142), 'Pavers')
        for station in seq(-30.5, -16, 2.16):
            details.box((station, along - side * 0.263, 0.003), (1.416, 0.082, 0.006), 'Street')
        for station in (-22.821, -18.29, -15.94):
            details.rod((station, along, 0.143), (station, along, 0.959), 0.069, 'Flange', 12)
            details.rod((station, along, 0.827), (station, along, 0.918), 0.073, 'Safety', 12)
        for step in range(3):
            mid_x = -17.8 + step * 0.212
            details.rod((mid_x, along + side * 0.143, 0.15), (mid_x, along + side * 0.143, 16.92), 0.067, 'Tin', 9)
        sign_y = along - side * 0.205
        shade, text = ('Neon rose', '食堂') if side == 1 else ('Neon ice', '新港')
        signs.slab((-16.746, sign_y, 4.718), (0.141, 0.693, 2.36), 0.12, 'Jet', 'X')
        for edge in (-1, 1):
            signs.box((-16.825, sign_y + edge * 0.3, 4.718), (0.014, 0.022, 2.26), shade)
            details.box((-16.743, along + side * 0.082, 4.718 + edge * 0.887), (0.107, 0.459, 0.061), 'Flange')
        lettering('Minato / cross street', '\n'.join(text), 4, (-16.83, sign_y, 4.718), 0.681, shade, '-X', 'jp', depth=0.009)
    for index in range(6):
        details.box((-14.966 + 0.642 * index, 110.46, 0.138), (0.259, 3.023, 0.012), 'Street')
    details.finish('Minato / service alley and crossing', 4, 0.007, 2)
    signs.finish('Minato / corner lights', 4, 0.009, 2)


def harbor():
    rng = Random(cfg.SEED + 13)
    blocks, roofs, masts = Batch(), Batch(), Batch()
    for index in range(11):
        shell(blocks, roofs, masts, 2.1 + (index - 5) * 32, rng.uniform(470, 496),
              rng.uniform(17, 26), rng.uniform(19, 31), rng.uniform(77, 194), index % 4, rng)
    blocks.finish('Harbor / skyline beyond the line', 4, 0.13, 1)
    roofs.finish('Harbor / setbacks', 4, 0.087, 1)
    masts.finish('Harbor / antennas and beacons', 4, 0.012, 1)


def build():
    dress_train()
    bay_window()
    coffee()
    cross_street()
    harbor()
    bpy.context.view_layer.update()
    for obj in bpy.data.objects:
        if obj.name.startswith(('01 • raked windscreen', 'Glazing • recessed passenger', 'Kissa / rain-streaked')):
            obj.hide_set(True)
