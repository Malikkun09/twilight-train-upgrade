import importlib
from math import radians
from random import Random

import bpy
from mathutils import Vector

import config as cfg
from geometry import aim, attach
from node_tools import Graph
from palette import COLORS, rgb
from rain_fx import build_rain
from train_cab import skin


def blue_hour(scene):
    graph = Graph(scene.world,world=True)
    sky = importlib.import_module('01_scene_setup').nishita(graph.tree.nodes)
    direction = graph.coord('Generated')
    altitude = graph.scalar('ABSOLUTE',graph.channel(direction,2))
    indigo = graph.ramp(altitude,[(0,'7a423b'),(0.018,'694050'),(0.056,'414368'),(0.144,'2b3a55'),(0.504,'0d1829'),(1.0,'0d1829')],
                        'Last light under the storm','EASE')
    sky_energy = graph.tint(sky.outputs[0],0.037,'Extinction behind cloud')
    bounded = graph.vector('MINIMUM',sky_energy,(0.321,0.354,0.467),'Constrain solar radiance')
    blue = graph.mix(indigo,bounded,0.238,'Nishita through indigo rain','ADD')
    clouds = graph.noise(graph.vector('MULTIPLY',direction,(0.763,0.924,2.54)),5.27,4.2,0.614,'Storm front')
    envelope = graph.remap(clouds,0.0,1.0,0.586,1.367,'Overcast sky')
    camera = graph.shared('ShaderNodeLightPath').outputs['Is Camera Ray']
    radiance = graph.times(envelope,graph.remap(camera,0,1,1.0,4.983,'Visible sky behind rain'))
    tint = graph.tint(blue,radiance)
    background = graph.feed(graph.node('ShaderNodeBackground','Blue hour skylight'),{'Color':tint,'Strength':0.36})
    graph.finish(background)


def light(name, kind, location, energy, color, target=None, size=0.2, parent=None, spread=54, fog=1.0, gel=None):
    data = bpy.data.lights.new(name,kind)
    data.energy = energy
    if isinstance(color,(float,int)):
        data['CCT_kelvin'] = int(color)
        if hasattr(data,'use_temperature'):
            data.use_temperature = True
            data.temperature = color
            data.color = rgb(gel)[:3] if gel else (1.0,1.0,1.0)
        else:
            fallback = 'ff9e44' if color<2550 else 'ffb86c' if color<3400 else 'ffe0ac' if color<4200 else 'ffeace' if color<6200 else 'bddaff'
            data.color = rgb(gel or fallback)[:3]
    else:
        data.color = rgb(color)[:3]
    if hasattr(data,'volume_factor'):
        data.volume_factor = fog
    if kind=='AREA':
        data.shape = 'RECTANGLE'
        data.size, data.size_y = size
    elif kind=='SUN':
        data.angle = radians(size)
    else:
        data.shadow_soft_size = size
    if kind=='SPOT':
        data.spot_size = radians(spread)
        data.spot_blend = 0.45 if spread==38 else 0.639
    obj = attach(name,data,0,location,parent)
    if target is not None:
        aim(obj,target)
    return obj


def overcast():
    light('Sky / overcast slot • 8700 K','AREA',(-7.5,36.84,30.7),3610,8700,(0.0,23.4,16.42),(16.7,23.2),fog=0.22,gel='a7c7ff')
    light('Sky / cold rake over roof','AREA',(10.2,16.07,26.1),2930,9400,(0,21.0,17.34),(7.2,16.42),fog=0.18,gel='87acff')
    light('Sky / cloud break on cliff','AREA',(-3.84,-0.1,28.35),2630,8100,(1.3,-12.02,20.63),(10.4,9.21),fog=0.13,gel='9cb4fe')
    light('Sky / soft skylight direction','SUN',(-13,12,51),0.379,8800,(3,0,0),19,fog=0.29,gel='9dbbff')


def express(rng):
    motion = bpy.data.objects['Express • motion']
    for side, tag in ((-1,'L'),(1,'R')):
        pos_x,along,level = skin(side*1.018,1.612,0.309)
        origin = Vector((pos_x,cfg.TRAIN_FRONT+along,cfg.TOR+level))
        target = origin+Vector((side*0.894,18.8,-2.663))
        light('Headlight / '+tag+' • 4800 K','SPOT',origin,17800,4800,target,0.15,motion,38)
    for index,front in enumerate(cfg.CAR_FRONTS):
        center = front-(11.23 if index==0 else 10.01)
        power = (226,286,215,232)[index]
        temp = rng.randint(2780,3140)
        light(f'Car {index+1:02} / amber ceiling','AREA',(0,center,cfg.TOR+3.103),power,temp,
              (0,center,cfg.TOR+1.218),(1.419,15.04 if index==0 else 17.941),motion,fog=0.36)
        light(f'Car {index+1:02} / far wall strip','AREA',(1.182,center,cfg.TOR+2.914),power*0.186,2840,
              (-1.55,center,cfg.TOR+1.913),(15.06,0.184),motion,fog=0.179)
    light('Cab / instrument spill','AREA',(-0.335,30.82,16.709),4.38,'658fba',(-0.5,30.17,17.32),(0.84,0.181),motion,fog=0.03)


def tunnel(rng):
    for station in cfg.tunnel_lamps():
        for side in (-1,1):
            pos_x = cfg.BORE_X+side*(cfg.RADIUS-0.774)
            light('Kurose / sodium recess','POINT',(pos_x,station,16.919),rng.uniform(151,263),2200,size=0.196,fog=0.787)
    for side in (-1,1):
        mid_x = cfg.BORE_X+side*6.12
        light('Kurose / wet voussoir scrape','SPOT',(mid_x,-10.414,16.65),371,2330,(mid_x-side*1.624,-11.97,20.051),0.186,spread=63,fog=0.57)
    light('Kurose / dedication','AREA',(2.1,-10.817,23.339),28,2750,(2.1,-11.54,22.77),(3.072,0.14),fog=0.08)


def street_pools(rng):
    for index,(side,along) in enumerate(cfg.DECK_LAMPS):
        mid_x = cfg.BORE_X+side*5.07
        temp = (4000 if index%4==2 else 2400)+rng.randrange(-204,258)
        flux = rng.uniform(318,454)*(0.271 if index in (3,8) else 1)
        light('Span / pool '+str(index+1),'AREA',(mid_x,along,19.215),flux,temp,
              (mid_x-side*0.688,along+0.283,14.08),(0.675,0.21),fog=0.946)
    for side,along in cfg.STREET_LAMPS:
        pole = (-12.36 if side<0 else 13.834)-side*2.127
        light('Avenue / low sodium','AREA',(pole,along,6.878),rng.uniform(385,667),rng.randrange(2225,2690),
              (pole-side*0.867,along,0.08),(0.832,0.31),fog=0.658)
    for mid_x,along,aspect in cfg.SIGNALS:
        height = 17.404 if aspect=='Green' else 16.976
        light('Block / '+aspect,'POINT',(mid_x,along+0.514,height),6.05,COLORS[aspect],size=0.108,fog=0.96)
    for index,position in enumerate(cfg.TRAFFIC):
        car = bpy.data.objects[f'Avenue • car {index+1:02}']
        light('Road / dipped beams','SPOT',(0,2.434,0.774),226,4550,(0,7.61,0.058),0.159,car,62,0.318)
        light('Road / brake spill','AREA',(0,-2.431,0.752),12.32,'ff2524',(0,-3.234,0.113),(1.311,0.087),car,fog=0.15)


def marquee_bounce():
    for side,pos_x,along,level,width,height,legend,color,subline in cfg.NEON_BLADES:
        position = (pos_x-side*0.384,along,level)
        light('Neon / '+subline,'AREA',position,675 if color!='Neon gold' else 335,COLORS[color],(0,along+1.53,15.91),(width*0.75,height*0.836),fog=0.52)
    for mid_x,along,level,color,watts in ((15.91,17.4,18.55,'Neon ice',414),(-12.99,29.11,17.18,'Neon lilac',404),
                                          (-12.79,42.75,18.8,'Neon rose',477),(-12.78,20.61,16.3,'Neon ice',529)):
        light('City / reflected '+color,'AREA',(mid_x,along,level),watts,COLORS[color],(0,along-3.58,15.62),(4.57,2.2),fog=0.267)
    light('City / cold glass strip','AREA',(-8.92,26.8,20.464),438,'8cb4f5',(0.0,23.28,16.76),(11.64,1.87),fog=0.09)
    light('City / sunset return','AREA',(7.6,44.8,19.1),587,'f4816d',(0.0,29.4,16.23),(2.94,8.92),fog=0.261)


def multicam_lights():
    rear = bpy.data.objects['S-402 / Car 04']
    for side in (-1, 1):
        light('S-402 / red marker spill','POINT',(side*0.987,-20.269,1.576),6.34,'ff2625',size=0.121,parent=rear,fog=0.52)
    light('Kissa / cafe shade','AREA',(-14.716,76.464,24.657),24.8,2710,(-13.536,77.683,23.068),(0.73,0.51),fog=0.04)
    light('Kissa / reflected twilight','AREA',(-12.477,78.58,24.63),36.0,'77cbff',(-13.615,78,23.17),(2.36,1.15),fog=0.08)
    light('Minato / neon on street','AREA',(-16.979,112.532,4.533),108.2,'ff2a85',(-18.25,109.474,0.136),(0.53,1.99),fog=0.295)
    light('Minato / reflected shop window','AREA',(-13.23,108.046,4.89),368,'00bbff',(-4,110.6,11.8),(4.81,1.27),fog=0.23)
    light('Minato / wet truss','AREA',(-5.68,111.91,9.38),235,2520,(-3.6,110.26,12.43),(3.41,0.45),fog=0.27)
    for along in (66,96,126,156):
        light('Sky / breaks over Minato','AREA',(-3.8,along,29.12),2950,8700,(0,along+3.4,16.42),(15.47,23.9),fog=0.12,gel='95b9ff')
    for along, color in ((63,'ef4f82'),(77,'5fdfff'),(93,'f29644')):
        light('Minato / wheel rim','AREA',(5.87,along,16.36),285,color,(0,along+3.1,14.89),(3.23,1.56),fog=0.29)


def build(scene, stage):
    rng = Random(cfg.SEED+7)
    blue_hour(scene)
    overcast()
    express(rng)
    tunnel(rng)
    street_pools(rng)
    marquee_bounce()
    if cfg.MULTICAM:
        multicam_lights()
    build_rain(scene)
