import bpy
from math import pi, sin, cos, radians
from mathutils import Matrix, Vector
from pathlib import Path

import config as cfg
from palette import COLORS, rgb


def material(title):
    result = bpy.data.materials.get(title)
    if result is None:
        result = bpy.data.materials.new(title)
        result.diffuse_color = rgb(COLORS[title])
    return result


def attach(name, data, layer, position=(0, 0, 0), parent=None):
    obj = bpy.data.objects.new(name, data)
    bpy.data.collections[cfg.COLLECTIONS[layer]].objects.link(obj)
    if parent:
        obj.parent = parent
    obj.location = position
    return obj


def anchor(name, layer, position=(0, 0, 0), parent=None, radius=0.22):
    obj = attach(name, None, layer, position, parent)
    obj.empty_display_type = 'PLAIN_AXES'
    obj.empty_display_size = radius
    return obj


def aim(obj, target):
    obj.rotation_euler = (Vector(target) - obj.location).to_track_quat('-Z', 'Y').to_euler()


def chamfer(obj, amount, segments=2, angle=28):
    if amount > 0:
        bevel = obj.modifiers.new('Wet catchlight • edge radius', 'BEVEL')
        bevel.width = amount
        bevel.segments = segments
        bevel.limit_method = 'ANGLE'
        bevel.angle_limit = radians(angle)
        bevel.harden_normals = True
        bevel.use_clamp_overlap = True
        bevel.show_render = True
        if cfg.ANIMATED and len(obj.data.polygons) > 600:
            bevel.show_viewport = False
    return obj


def linked(original, title, position, parent=None, rotation=0.0):
    obj = original.copy()
    obj.name = title
    original.users_collection[0].objects.link(obj)
    obj.parent = parent
    obj.location = position
    obj.rotation_euler.z = rotation
    return obj


def ring_rect(width, height, radius, steps=4):
    half_width, half_height = width / 2, height / 2
    radius = min(radius, half_width * 0.999, half_height * 0.999)
    result = []
    for index, (sign_x, sign_y) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
        for step in range(steps + 1):
            theta = pi / 2 * (index + step / steps)
            result.append((sign_x * (half_width - radius) + radius * cos(theta),
                           sign_y * (half_height - radius) + radius * sin(theta)))
    return result


def circle(radius, count=12):
    return [(radius * cos(2 * pi * index / count), radius * sin(2 * pi * index / count)) for index in range(count)]


def seq(start, end, step):
    return (start + step * index for index in range(1 + int((end - start) / step + 0.00001)))


class Batch:
    def __init__(self):
        self.verts = []
        self.faces = []
        self.slots = {}
        self.indices = []
        self.smooth = []

    def face(self, indices, key, smooth=False):
        self.faces.append(tuple(indices))
        self.indices.append(self.slots.setdefault(key, len(self.slots)))
        self.smooth.append(smooth)

    def points(self, coords):
        start = len(self.verts)
        self.verts.extend(coords)
        return list(range(start, len(self.verts)))

    def polygon(self, coords, key, smooth=False):
        self.face(self.points(coords), key, smooth)

    def bridge(self, row_a, row_b, key, cyclic=True, smooth=False, flip=False):
        for index in range(len(row_a) if cyclic else len(row_a) - 1):
            other = (index + 1) % len(row_a)
            quad = (row_a[index], row_a[other], row_b[other], row_b[index])
            self.face(quad[::-1] if flip else quad, key[index] if isinstance(key, list) else key, smooth)

    def loft(self, contours, key, caps=True, smooth=False, cyclic=True):
        prev = None
        for index, contour in enumerate(contours):
            row = self.points(contour)
            if index:
                surface = key[index - 1] if isinstance(key, tuple) else key
                self.bridge(prev, row, surface, cyclic, smooth)
            elif caps:
                self.face(row[::-1], key[0] if isinstance(key, tuple) else key)
            prev = row
        if caps:
            self.face(prev, key[-1] if isinstance(key, tuple) else key)

    def box(self, center, size, key, rot=None):
        mid_x, mid_y, mid_z = center
        half_x, half_y, half_z = (dim * 0.5 for dim in size)
        offset = len(self.verts)
        corners = ((-half_x, -half_y), (half_x, -half_y), (half_x, half_y), (-half_x, half_y))
        if rot is None:
            self.verts.extend((mid_x + dx, mid_y + dy, mid_z + dz) for dz in (-half_z, half_z) for dx, dy in corners)
        else:
            origin = Vector(center)
            self.verts.extend(origin + rot @ Vector((dx, dy, dz)) for dz in (-half_z, half_z) for dx, dy in corners)
        for face in ((3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
            self.face(tuple(offset + vertex for vertex in face), key)

    def beam(self, start, end, width, depth, key):
        direction = Vector(end) - Vector(start)
        rot = direction.to_track_quat('Z', 'Y').to_matrix()
        self.box((Vector(start) + Vector(end)) * 0.5, (width, depth, direction.length), key, rot)

    def slab(self, center, size, radius, key, axis='Z', steps=4):
        mid_x, mid_y, mid_z = center
        dim_x, dim_y, dim_z = size
        if axis == 'Z':
            shape = ring_rect(dim_x, dim_y, radius, steps)
            contours = [[(mid_x + dx, mid_y + dy, mid_z + dz) for dx, dy in shape] for dz in (-dim_z/2, dim_z/2)]
        elif axis == 'X':
            shape = ring_rect(dim_y, dim_z, radius, steps)
            contours = [[(mid_x + dx, mid_y + dy, mid_z + dz) for dy, dz in shape] for dx in (-dim_x/2, dim_x/2)]
        else:
            shape = ring_rect(dim_x, dim_z, radius, steps)
            contours = [[(mid_x + dx, mid_y + dy, mid_z + dz) for dx, dz in shape] for dy in (dim_y/2, -dim_y/2)]
        self.loft(contours, key, smooth=True)

    def rod(self, start, end, radius, key, sides=10, radius_end=None, caps=True, smooth=True):
        direction = Vector(end) - Vector(start)
        rotation = direction.to_track_quat('Z', 'Y').to_matrix()
        unit_x = rotation.col[0]
        unit_y = rotation.col[1]
        shape = [unit_x * dx + unit_y * dy for dx, dy in circle(1, sides)]
        radius_end = radius if radius_end is None else radius_end
        self.loft([[Vector(point) + offset * size for offset in shape] for point, size in ((start, radius), (end, radius_end))], key, caps, smooth)

    def pipe(self, coords, radius, key, sides=8, close=False):
        path = [Vector(point) for point in coords]
        last = len(path) - 1
        prev = None
        for index, point in enumerate(path):
            tangent = (path[(index + 1) % len(path) if close else min(index + 1, last)] - path[index - 1 if close else max(index - 1, 0)]).normalized()
            if index == 0:
                axis = tangent.orthogonal().normalized()
            axis = (axis - tangent * axis.dot(tangent)).normalized()
            normal = tangent.cross(axis)
            row = self.points([point + axis * dx + normal * dy for dx, dy in circle(radius, sides)])
            if index:
                self.bridge(prev, row, key, smooth=True)
            else:
                first = row
            prev = row
        if close:
            self.bridge(prev, first, key, smooth=True)
        else:
            self.face(first[::-1], key)
            self.face(prev, key)

    def finish(self, name, layer, bevel=0.0, segments=2, position=(0, 0, 0), parent=None, angle=28):
        if not self.faces:
            raise ValueError('Empty geometry: ' + name)
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(self.verts, [], self.faces, shade_flat=False)
        for key in self.slots:
            mesh.materials.append(material(key))
        mesh.polygons.foreach_set('material_index', self.indices)
        mesh.polygons.foreach_set('use_smooth', self.smooth)
        mesh.update()
        obj = attach(name, mesh, layer, position, parent)
        return chamfer(obj, bevel, segments, angle)


def box(name, layer, center, size, key, bevel=0.025, parent=None, segments=2):
    part = Batch()
    part.box((0, 0, 0), size, key)
    return part.finish(name, layer, bevel, segments, center, parent)


def typeface(edition):
    paths = {
        'jp': '/usr/share/fonts/noto-cjk/NotoSansCJK-Bold.ttc',
        'display': '/usr/share/fonts/Fira_Sans/FiraSans-Bold.ttf',
        'narrow': '/usr/share/fonts/gsfonts/NimbusSansNarrow-Bold.otf',
    }
    path = Path(paths[edition])
    if path.exists():
        return bpy.data.fonts.load(str(path), check_existing=True)
    return bpy.data.fonts.get('Bfont Regular') or bpy.data.fonts[0]


def lettering(title, text, layer, pos, height, key, normal='Y', edition='display', parent=None, tilt=0, depth=0.002, spacing=1.0):
    font = bpy.data.curves.new(title, 'FONT')
    font.body = text
    font.align_x = 'CENTER'
    font.align_y = 'CENTER'
    font.font = typeface(edition)
    font.size = height
    font.space_character = spacing
    font.space_line = 1.06
    font.extrude = depth
    font.bevel_depth = depth * 0.24
    font.bevel_resolution = 1
    font.resolution_u = 4
    font.materials.append(material(key))
    obj = attach(title, font, layer, pos, parent)
    spin = {'Y': pi, '-Y': 0, '-X': -pi/2, 'X': pi/2}[normal]
    obj.rotation_euler = (pi / 2 - tilt, 0, spin)
    obj.scale.x = -1 if cfg.MIRROR_PRINT else 1
    return obj


def translate_frames(obj, movement, center=None):
    base = Vector(center) if center is not None else obj.location.copy()
    for frame in (1, 2, 3):
        obj.location = base + Vector(movement) * (frame - cfg.FRAME)
        obj.keyframe_insert(data_path='location', frame=frame)
    obj.location = base
