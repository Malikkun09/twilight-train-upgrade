import bpy

import config as cfg
from geometry import material
from node_tools import Graph
from palette import COLORS
import wet_surfaces as wet


OUTPUT_RADIANCE = {
    'Headlight':94.0, 'DRL':27.0, 'Marker':9.2, 'Tail':8.4, 'Matrix':5.1, 'Green':31.0,
    'Signal amber':18.7, 'Tube':14.5, 'Interior light':4.32, 'Sodium':22.0, 'Beacon':12,
    'Neon ice':7.3, 'Neon rose':9.8, 'Neon red':8.1, 'Neon gold':6.32, 'Neon lilac':6.17,
    'Neon paper':3.64, 'Office warm':2.67, 'Office cold':2.02, 'Dawn':3.8,
}


def facade(graph, name):
    pitch = {'A':1.643,'B':2.163,'C':1.984,'D':1.473}[name[-1]]
    point = graph.geometry()
    horizontal = graph.plus(graph.channel(point,0),graph.channel(point,1))
    column = graph.times(horizontal,1/pitch)
    floor = graph.times(graph.channel(point,2),1/3.2,'Floor to floor • 3.2 m')
    across = graph.scalar('FRACT',column)
    vertical = graph.scalar('FRACT',floor)
    jamb = graph.scalar('ABSOLUTE',graph.plus(across,-0.5))
    lite = graph.scalar('LESS_THAN',jamb,0.454)
    sill = graph.times(graph.scalar('GREATER_THAN',vertical,0.186),graph.scalar('LESS_THAN',vertical,0.914))
    normal = graph.scalar('ABSOLUTE',graph.channel(graph.geometry('Normal'),2))
    visible = graph.times(graph.times(lite,sill),graph.scalar('LESS_THAN',normal,0.29),'Recessed glazing only')
    unit = graph.node('ShaderNodeCombineXYZ','Hash a pair of bays as a room')
    wall_id = graph.scalar('FLOOR',graph.times(graph.channel(point,1),0.042))
    graph.feed(unit,{0:graph.scalar('FLOOR',graph.times(column,0.5)),1:graph.scalar('FLOOR',floor),2:wall_id})
    rooms = graph.node('ShaderNodeTexWhiteNoise','Occupancy • by room')
    graph.feed(rooms,{0:unit.outputs[0]})
    selection = rooms.outputs[0]
    variation = rooms.outputs[1]
    hue = graph.ramp(selection,[(0.0,'000000'),(0.4,'ffc185'),(0.75,'c8e1fb'),(0.95,'62ceff')],
                     'Off 40% • warm 35% • cool 20% • TV 5%','CONSTANT')
    brightness = graph.remap(graph.channel(variation,1),0,1,2,8,'Room output / W')
    shade = graph.remap(graph.channel(variation,2),0,1,0.386,1.315,'Roll-down blind height')
    blinds = graph.remap(graph.scalar('SUBTRACT',shade,vertical),-0.013,0.022,0.117,1)
    strip = graph.scalar('FRACT',graph.times(vertical,14.0))
    venetian = graph.remap(strip,0.0,0.231,0.629,1)
    room = graph.noise(graph.vector('MULTIPLY',point,(2.31,2.31,0.631)),1.07,1.34,0.49,'Obscured desks and partitions')
    partitions = graph.remap(room,0.13,0.689,0.074,0.87)
    furnishing = graph.times(graph.times(partitions,venetian),blinds)
    lit = graph.tint(hue,graph.times(furnishing,visible),'Room light behind blinds')
    base = graph.mix('151d2b',COLORS[name],visible,'Spandrel and curtain wall')
    normal = graph.bump(visible,0.362,0.021,label='Mullion relief')
    graph.sampling()
    return graph.film(base,0.412,graph.remap(room,0,1,0.059,0.147),0.738,0.073,normal,emission=lit,strength=brightness,ior=1.52)


def practical(graph, name):
    coordinate = graph.coord()
    lens = graph.noise(coordinate,62.3,2.36,0.471,'Diffuser grain')
    amount = graph.remap(lens,0,1,0.847,1.02)
    if name=='Matrix':
        horizontal = graph.channel(coordinate,0)
        rise = graph.channel(coordinate,1)
        diodes = graph.times(graph.scalar('SINE',graph.times(horizontal,395)),graph.scalar('SINE',graph.times(rise,395)))
        amount = graph.times(amount,graph.remap(diodes,-0.79,0.47,0.313,1.04))
    if name in ('Office cold','Office warm'):
        variation = graph.noise(coordinate,1.7,2.45,0.55,'Frosted pane and curtains')
        amount = graph.times(amount,graph.remap(variation,0.1,0.77,0.22,1.0))
    source = graph.tint(COLORS[name],amount)
    graph.sampling()
    result = graph.film(graph.tint(source,0.46),0.096,0.223,0.633,0.089,graph.bump(lens,0.18,0.00034),
                        emission=source,strength=OUTPUT_RADIANCE[name])
    if name=='Beacon':
        power = result.node.inputs['Emission Strength']
        for frame, energy in ((1,2.7),(2,12.6),(3,8.2),(26,0.23),(45,0.2),(61,2.7),(62,12.6)):
            power.default_value = energy
            power.keyframe_insert(data_path='default_value',frame=frame)
    return result


def general(graph,name):
    fabric = name in ('Canvas','Cabin','Head cloth','Vinyl','Seat','Bark','Cloth piping','Ochre')
    leaf = name in ('Leaf','Moss','Bracken','Cedar','Lichen')
    rubber = name in ('Cable','Seal','Graphite','Axle','Brake','Grille','Pitch','Shadow')
    glass = name in ('Office dark','Glass car','Glass rail')
    surface = graph.coord()
    pattern = graph.noise(surface,23 if leaf else 134 if fabric else 6.7,3.61,0.594,'Age variations')
    detail = graph.noise(surface,124 if rubber else 48.19,2.4,0.65,'Wet microtexture')
    brightness = graph.remap(pattern,0,1,0.504 if not fabric else 0.673,1.122)
    albedo = graph.tint(COLORS[name],brightness)
    roughness = graph.remap(detail,0,1,0.064 if glass else 0.281,0.153 if glass else 0.54)
    base_normal = graph.bump(detail,0.12 if glass else 0.276,0.00009 if glass else 0.00142)
    coat = 0.056 if fabric else 0.23 if rubber else 0.81
    metal = 0 if leaf or fabric or rubber else 0.213
    finish = graph.film(albedo,metal,roughness,coat,0.192 if rubber else 0.097,base_normal,ior=1.52 if glass else 1.467)
    if name in ('Runoff','Seep','Chalk'):
        blend = graph.remap(pattern,0.12,0.812,0.151,0.598)
        return graph.feed(graph.node('ShaderNodeMixShader','Weathering opacity'),{0:blend,1:graph.node('ShaderNodeBsdfTransparent').outputs[0],2:finish})
    return finish


def outdoors(graph):
    world = graph.geometry()
    point = graph.node('ShaderNodeTexCoord','Follow the train envelope',object=bpy.data.objects['Express • motion']).outputs['Object']
    def interval(vector, axis, lower, upper):
        value = graph.channel(vector,axis)
        return graph.times(graph.scalar('GREATER_THAN',value,lower),graph.scalar('LESS_THAN',value,upper))
    cabin = graph.times(interval(point,0,-1.51,1.51),interval(point,1,cfg.CAR_FRONTS[-1]-20.16,cfg.TRAIN_FRONT+0.024))
    cabin = graph.times(cabin,interval(point,2,cfg.TOR+0.91,cfg.TOR+3.87),'Dry passenger compartment')
    room = graph.times(interval(world,0,-15.32,-13.278),interval(world,1,74.9,81.1))
    room = graph.times(room,interval(world,2,22.38,25.68),'Window bay')
    under = graph.times(interval(world,0,-4.2,8.4),graph.scalar('LESS_THAN',graph.channel(world,2),14.0),'Bridge shadow')
    return graph.scalar('SUBTRACT',1,graph.plus(graph.plus(cabin,room),under),clamp=True)


def drops(graph,name):
    seed = graph.coord()
    wind = graph.noise(seed,18.5,1.75,0.47,'Surface tension')
    relief = graph.bump(wind,0.184,0.00049)
    if name in ('Puddle','Ripples'):
        tint = graph.tint('273341',graph.remap(wind,0.0,1.0,0.249,0.578))
        return graph.film(tint,0.278,0.019,1,0.021,relief,ior=1.333)
    edge = graph.node('ShaderNodeAttribute','Softly tapered drops',attribute_name='falloff').outputs[2]
    weight = graph.times(edge,{'Rain':0.296,'Rain glints':0.531,'Spray':0.374}[name])
    if cfg.MULTICAM and name!='Spray':
        weight = graph.times(weight,outdoors(graph))
    water = graph.film(graph.tint(COLORS[name],0.29),0.24,0.148,1,0.068,relief,ior=1.333)
    transparent = graph.node('ShaderNodeBsdfTransparent','Water • camera transparency').outputs[0]
    return graph.feed(graph.node('ShaderNodeMixShader','Catch only reflected and direct light'),{0:weight,1:transparent,2:water})


def volume(graph,name):
    node = graph.node('ShaderNodeVolumePrincipled','Forward scattering • local volume')
    if name=='Downpour':
        noise = graph.noise(graph.geometry(),0.041,2.7,0.48,'Broken rain front')
        density = graph.remap(noise,0.056,0.93,0.004,0.008,'Extinction / m')
        distance = graph.shared('ShaderNodeCameraData').outputs['View Distance']
        fade = graph.remap(distance,3.8,52.0,0.388,1.0,'Keep the cab sharp',True)
        density = graph.times(density,fade)
        anisotropy = 0.676
    else:
        generated = graph.coord('Generated')
        radius = graph.vector('DISTANCE',generated,(0.5,0.5,0.5))
        cloud = graph.noise(graph.coord(),3.03,2.82,0.602,'Aerated wheel wash')
        density = graph.times(graph.remap(radius,0.069,0.493,0.274,0.0,smooth=True),cloud)
        anisotropy = 0.628
    return graph.feed(node,{'Color':COLORS[name],'Density':density,'Density Attribute':'','Anisotropy':anisotropy})


RECIPES = {
    wet.concrete: ('Concrete','Deck','Portal','Keystone','Liner','Asphalt','Sleeper','Pavers','Grout','Terrace'),
    wet.rock: ('Basalt','Shale','Rift','Oxide seam'),
    wet.ballast: ('Ballast','Stone ash','Stone umber','Stone coal','Stone blue','Oil'),
    wet.steel: ('Viaduct','Rust','Rail web','Rail head','Tread','Zinc','Bolts','Flange','Copper','Marine steel','Catenary'),
    wet.carriage: ('Pearl','Enamel','Pacific','Satin','Vermilion','Cyan line','Mask','Gunmetal','Mirror','Midnight'),
    wet.glazing: ('Glass','Cab side','Windshield','Cafe pane'),
    wet.cafe: ('Walnut','Teak','Celadon','Espresso','Milk','Ivory'),
    practical: tuple(OUTPUT_RADIANCE),
    facade: ('Facade A','Facade B','Facade C','Facade D'),
    drops: ('Puddle','Ripples','Rain','Rain glints','Spray'),
    volume: ('Mist','Downpour'),
}


def build(scene, stage):
    for key in RECIPES[drops]+RECIPES[volume]:
        material(key)
    for owner in list(bpy.data.materials):
        key = owner.name
        shader = next((factory for factory,names in RECIPES.items() if key in names),general)
        graph = Graph(owner)
        graph.finish(shader(graph,key),'Volume' if shader==volume else 'Surface')
