from math import sin, pi
from random import Random

import bpy

import config as cfg
from geometry import Batch, anchor, lettering, linked, seq, ring_rect
from train_cab import build_cab, CABIN_END, COACH_ROOF
from rolling_stock import fit_running_gear


class Windows:
    def __init__(self):
        self.seals, self.panes = Batch(), Batch()
        self.coords = []

    def opening(self, side, along, level, width, height, radius, offset=0.0):
        frame = []
        for inset, thickness, fillet in ((0,1.457,0.008),(0.009,1.471,0.021),(0.039,1.472,radius-0.023),
                                         (0.064,1.452,radius),(0.065,1.401,radius)):
            shape = ring_rect(width-2*inset,height-2*inset,fillet,6)
            if side < 0:
                shape.reverse()
            frame.append([(side*(thickness+offset),along+dy,level+dz) for dy,dz in shape])
        self.seals.loft(frame,('Pacific','Mask','Seal','Gunmetal'),False,True)
        self.panes.polygon([(side*(1.443+offset),along+dy,level+dz) for dy,dz in shape],'Glass')
        self.coords.extend((dy/(width-0.13),dz/(height-0.13),0.0) for dy,dz in shape)

    def finish(self, parent):
        self.seals.finish('Glazing • chamfered stops and seals',3,0.0016,1,parent=parent,angle=43)
        obj = self.panes.finish('Glazing • recessed passenger lights',3,parent=parent)
        attr = obj.data.attributes.new('pane coordinates','FLOAT_VECTOR','POINT')
        attr.data.foreach_set('vector',[value for vector in self.coords for value in vector])


def roof(parent, start, end):
    crown, details = Batch(), Batch()
    contour = COACH_ROOF + [(-pos_x,level) for pos_x,level in COACH_ROOF[::-1]]
    crown.loft([[(pos_x,along,level) for pos_x,level in contour] for along in (start,end)],'Pearl',True,True)
    length = start-end
    center = (start+end)/2
    for side in (-1,1):
        details.box((side*1.415,center,3.538),(0.063,length,0.052),'Satin')
        details.box((side*1.431,center,3.489),(0.046,length,0.033),'Gunmetal')
        details.box((side*1.462,center,3.283),(0.016,length,0.038),'Cyan line')
        details.box((side*1.465,center,3.217),(0.014,length,0.029),'Pacific')
        for pos_x in (0.618,0.764,0.898):
            details.box((side*pos_x,center,3.849),(0.036,length,0.047),'Satin')
    crown.finish('Coach • rolled roof shoulder',3,0.011,2,parent=parent)
    details.finish('Coach • gutter, standing seams and pinstripe',3,0.004,2,parent=parent)


def belt(panel, side, rear, front, key='Enamel', recessed=False):
    center = (rear+front)/2
    length = front-rear
    offset = -0.018 if recessed else 0.0
    for level, height, thickness, mid_x, paint in (
        (1.49,0.87,0.082,1.412,key), (1.56,0.24,0.016,1.458,'Pacific'),
        (1.744,0.058,0.016,1.458,'Cyan line'), (1.402,0.029,0.016,1.458,'Vermilion'),
        (1.164,0.037,0.014,1.454,'Satin'), (1.900,0.066,0.021,1.455,'Pacific')):
        panel.box((side*(mid_x+offset),center,level),(thickness,length,height),paint)


def sliding_doors(side, along, walls, panel, glass, trim):
    for direction in (-1,1):
        center = along + direction*0.398
        belt(panel,side,center-0.387,center+0.387,'Pearl',True)
        glass.opening(side,center,2.535,0.556,1.121,0.095,-0.018)
        for edge in (-1,1):
            panel.box((side*1.39,center+0.332*edge,2.534),(0.096,0.109,1.175),'Pearl')
        panel.box((side*1.393,center,3.149),(0.085,0.773,0.112),'Satin')
        panel.box((side*1.39,center,1.945),(0.088,0.771,0.069),'Satin')
        trim.box((side*1.447,along+direction*0.04,2.129),(0.014,0.014,1.945),'Safety')
        panel.box((side*1.421,along+direction*0.791,2.109),(0.055,0.029,2.07),'Seal')
        panel.box((side*1.435,along+direction*0.81,2.137),(0.072,0.03,2.213),'Satin')
    trim.box((side*1.438,along,2.132),(0.037,0.026,2.108),'Seal')
    panel.box((side*1.408,along,3.223),(0.087,1.653,0.064),'Gunmetal')
    panel.box((side*1.426,along,1.023),(0.093,1.642,0.091),'Gunmetal')
    trim.box((side*1.471,along,1.04),(0.008,1.59,0.033),'Safety')
    for pos_x, radius, key in ((1.422,0.054,'Seal'),(1.462,0.029,'Safety')):
        trim.rod((side*pos_x,along+0.686,1.801),(side*(pos_x+0.01),along+0.686,1.801),radius,key,12)
    walls.box((side*1.416,along,3.255),(0.08,1.65,0.04),'Pearl')
    trim.slab((side*1.459,along+0.715,3.322),(0.021,0.115,0.053),0.024,'Marker','X')
    trim.slab((side*1.458,along-0.895,2.707),(0.028,0.139,0.184),0.021,'Pacific','X')


def sides(parent, index, rng):
    start = CABIN_END if index == 0 else -0.046
    end = -cfg.CAR_LENGTH + 0.046
    center = (end+start)/2
    length = start-end
    roof(parent,start,end)
    walls, panel, interior, trim = Batch(), Batch(), Batch(), Batch()
    glass = Windows()
    front, back = (-4.424 if index == 0 else -1.864), -18.158
    walls.box((0,center,1.068),(2.83,length,0.23),'Gunmetal')
    interior.box((0,center,1.198),(2.727,length,0.04),'Vinyl')
    interior.box((0,center,3.232),(2.763,length,0.076),'Cabin')
    for along in ((end,) if index == 0 else (start,end)):
        walls.slab((0,along,2.365),(2.87,0.092,2.797),0.32,'Satin','Y')
        interior.slab((0,along+(0.065 if along==end else -0.065),2.247),(1.22,0.035,2.019),0.093,'Gunmetal','Y')
    for side in (-1,1):
        trim.box((side*1.425,center,1.008),(0.06,length,0.072),'Graphite')
        for gate in (front,back):
            sliding_doors(side,gate,walls,panel,glass,trim)
        for rear,forward in ((end,back-0.827),(back+0.827,front-0.827),(front+0.827,start)):
            belt(panel,side,rear,forward)
            walls.box((side*1.412,(rear+forward)/2,3.201),(0.094,forward-rear,0.149),'Enamel')
        windows = 6 if index==0 else 7
        low = back+1.073
        pitch = (front-1.073-low)/windows
        for window in range(windows):
            along = low+pitch*(window+0.5)
            glass.opening(side,along,2.531,pitch-0.133,1.201,0.135)
            if window:
                panel.box((side*1.414,along-pitch*0.5,2.531),(0.086,0.136,1.203),'Pacific')
            if window in (1,4):
                trim.box((side*1.456,along,2.867),(0.018,pitch-0.217,0.023),'Mask')
            if rng.random() < 0.74:
                amount = rng.uniform(0.05,0.335)
                interior.box((side*1.31,along,3.118-amount/2),(0.026,pitch-0.116,amount),'Canvas')
                interior.rod((side*1.315,along-pitch*0.466,3.117-amount),(side*1.315,along+pitch*0.466,3.117-amount),0.012,'Satin',6)
            if rng.random()<0.59:
                for fold in range(4):
                    interior.rod((side*1.298,along+pitch*0.43-fold*0.048,1.976),(side*1.298,along+pitch*0.43-fold*0.048,3.14),0.031,'Canvas',6)
        for point_a,point_b in ((end,back-0.819),(back+0.825,low+0.066),(low+pitch*windows-0.066,front-0.825),(front+0.819,start)):
            panel.box((side*1.413,(point_a+point_b)/2,2.531),(0.099,point_b-point_a,1.203),'Pacific')
        for along in (start-0.164,end+0.164):
            panel.box((side*1.464,along,2.146),(0.012,0.017,2.229),'Gunmetal')
        trim.slab((side*1.458,front-1.971,3.351),(0.026,1.285,0.189),0.061,'Mask','X')
        trim.slab((side*1.46,start-0.436,2.767),(0.026,0.347,0.29),0.056,'Cyan line','X')
        if index<3:
            facing = '-X' if side<0 else 'X'
            lettering('Route • local', 'A7  /  SHINKO',3,(side*1.474,front-1.971,3.351),0.137,'Matrix',facing,'narrow',parent)
            lettering('Car ID',f'{index+1:02}',3,(side*1.475,start-0.436,2.767),0.209,'Mask',facing,'display',parent)
            lettering('Coach • railway titling','S  /  R     S H I N K O',3,(side*1.468,front-2.097,1.272),0.139,'Pacific',facing,'display',parent)
        for bay in (front-2.25,front-5.65,back+1.45):
            for gap in (0.0,0.139,0.277):
                trim.box((side*1.458,bay+gap,1.106),(0.016,0.082,0.04),'Gunmetal')
        interior.box((side*0.867,center,3.165),(0.192,length-0.492,0.052),'Interior light')
        interior.rod((side*0.668,back+0.24,3.026),(side*0.668,front-0.24,3.026),0.016,'Mirror',8)
    walls.finish('Car body • floor pan, end shields and cantrail',3,0.012,2,parent=parent)
    panel.finish('Coach • sliding leaves and belt line',3,0.004,2,parent=parent)
    trim.finish('Coach • gaps, thresholds, buttons and destination boxes',3,0.002,1,parent=parent,angle=48)
    interior.finish('Cabin • sun shades, floor and light troughs',3,0.005,1,parent=parent,angle=50)
    glass.finish(parent)


def saloon():
    seats, straps = Batch(), Batch()
    for side in (-1,1):
        for station in seq(-16.55,-5.7,0.938):
            seats.box((side*0.875,station,1.345),(0.753,0.384,0.254),'Vinyl')
            for pos_x in (0.623,1.097):
                seats.slab((side*pos_x,station,1.545),(0.439,0.524,0.165),0.085,'Seat',steps=2)
                seats.slab((side*pos_x,station-0.234,1.924),(0.44,0.137,0.819),0.114,'Seat','Y',steps=3)
                seats.slab((side*pos_x,station-0.224,2.272),(0.332,0.15,0.186),0.046,'Head cloth','Y',steps=2)
        for station in seq(-16.75,-5.4,0.545):
            straps.rod((side*0.668,station,3.032),(side*0.668,station,2.747),0.013,'Seal',6)
            straps.pipe([(side*0.668,station+off_y,level) for off_y,level in ((0,2.771),(-0.092,2.617),(-0.084,2.597),(0.084,2.597),(0.092,2.617))],0.012,'Ceramic',6,True)
        for station in (-17.04,-13.29,-8.88,-5.465):
            straps.rod((side*0.518,station,1.192),(side*0.518,station,3.234),0.018,'Zinc',8)
    return seats.finish('Saloon • paired seats and antimacassars',3,0.011,1),straps.finish('Saloon • strap handles and grab poles',3)


def intercar():
    link, hoses = Batch(), Batch()
    link.slab((0,-20.3,2.316),(2.113,0.604,2.574),0.241,'Grille','Y')
    for index in range(7):
        link.slab((0,-20.057-index*0.081,2.322),(2.327,0.052,2.741),0.302,'Seal','Y')
    link.box((0,-20.3,0.791),(0.492,0.766,0.34),'Axle')
    for side in (-1,1):
        hoses.pipe([(side*0.764,-20-ratio*0.06,1.067-0.514*sin(ratio*pi/10)) for ratio in range(11)],0.043,'Cable',7)
    return link.finish('Intercar • concertina gangway',3,0.011,2), hoses.finish('Intercar • jumper cables',3)


def build(scene, stage):
    rng = Random(cfg.SEED+3)
    motion = bpy.data.objects['Express • motion']
    cars = []
    furnishings = saloon()
    bellows = intercar()
    for index, along in enumerate(cfg.CAR_FRONTS):
        parent = anchor(f'S-402 / Car {index+1:02}',3,(0,along,cfg.TOR),motion)
        parent['clearance_m'] = (cfg.CAR_WIDTH,cfg.CAR_LENGTH,cfg.CAR_HEIGHT)
        cars.append(parent)
        if not index:
            build_cab(parent)
        sides(parent,index,rng)
        for kit in furnishings+(bellows if index<3 else ()):
            if index:
                linked(kit,kit.name,(0,0,0),parent)
            else:
                kit.parent = parent
    fit_running_gear(cars)
    scene.frame_set(cfg.FRAME)
