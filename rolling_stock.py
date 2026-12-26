from math import pi, cos, sin

from geometry import Batch, circle, linked, seq
import config as cfg


WHEEL_RADIUS = 0.425
BOGIE_CENTERS = (-4.45, -16.67)


def wheelset():
    steel = Batch()
    steel.rod((-1.16,0,0),(1.16,0,0),0.104,'Axle',16)
    for side in (-1,1):
        profile = [(0.659,0.092),(0.659,0.389),(0.674,0.438),(0.686,0.453),(0.702,0.452),
                   (0.716,0.425),(0.823,0.425),(0.841,0.41),(0.844,0.363),(0.812,0.339),
                   (0.799,0.243),(0.845,0.165),(0.917,0.133),(0.919,0.086)]
        profiles = [[(side*pos_x,off_y,off_z) for off_y,off_z in circle(radius,32)] for pos_x,radius in profile]
        keys = tuple('Tread' if 3 <= index <= 6 else 'Brake' if index < 10 else 'Axle' for index in range(len(profile)-1))
        steel.loft(profiles if side>0 else profiles[::-1], keys if side>0 else keys[::-1],False,True)
        steel.rod((side*0.826,0,0),(side*0.88,0,0),0.303,'Axle',24)
        steel.rod((side*0.88,0,0),(side*0.891,0,0),0.283,'Brake',24)
        for radius in (0.182,0.276,0.351):
            steel.pipe([(side*(0.892 if radius < 0.31 else 0.835),off_y,off_z) for off_y,off_z in circle(radius,24)],0.009,'Satin',5,True)
        for off_y,off_z in circle(0.235,10):
            steel.rod((side*0.89,off_y,off_z),(side*0.907,off_y,off_z),0.019,'Graphite',6)
    axle = steel.finish('Wheelset • both 850 mm forged treads',3,0.002,1,angle=54)
    for frame in (1,2,3):
        axle.rotation_euler.x = -(frame-2)*cfg.TRAVEL/WHEEL_RADIUS
        axle.keyframe_insert(data_path='rotation_euler', index=0, frame=frame)
    return axle


def truck():
    frame, coils = Batch(), Batch()
    frame.slab((0,0,0.683),(2.41,0.51,0.318),0.087,'Axle')
    for side in (-1,1):
        frame.slab((side*1.03,0,0.576),(0.203,2.715,0.33),0.094,'Axle','X')
        frame.slab((side*1.17,0,0.56),(0.117,1.62,0.245),0.082,'Brake','X')
        for level in (0.751,0.823,0.895):
            frame.rod((side*0.847,0,level),(side*0.847,0,level+0.087),0.319,'Seal',16)
        for direction in (-1,1):
            off_y = 1.088*direction
            frame.slab((side*1.15,off_y,0.443),(0.25,0.376,0.331),0.067,'Gunmetal','X')
            frame.rod((side*1.26,off_y,0.435),(side*1.31,off_y,0.435),0.147,'Graphite',12)
            frame.rod((side*1.31,off_y,0.435),(side*1.34,off_y,0.435),0.089,'Brake',12)
            for dy,dz in circle(0.111,6):
                frame.rod((side*1.31,off_y+dy,0.435+dz),(side*1.335,off_y+dy,0.435+dz),0.017,'Bolts',6)
            for level in (0.388,0.926):
                frame.box((side*1.154,direction*0.621,level),(0.236,0.31,0.064),'Axle')
            coils.pipe([(side*1.162+0.095*cos(step*pi/5),direction*0.632+0.095*sin(step*pi/5),0.421+step*0.00845) for step in range(57)],0.018,'Brake',6)
            frame.rod((side*1.287,off_y*0.21,0.435),(side*1.287,off_y*0.536,0.976),0.026,'Zinc')
            frame.rod((side*1.287,off_y*0.21,0.435),(side*1.287,off_y*0.377,0.733),0.05,'Gunmetal')
            coils.pipe([(side*1.22,off_y*1.23,0.68),(side*1.292,off_y*1.095,0.59),(side*1.34,off_y*0.64,0.28),(side*1.292,off_y*0.3,0.246),(side*1.182,off_y*0.05,0.594)],0.021,'Cable',6)
    return frame.finish('Bogie • journals, bolster and dampers',3,0.007,1,angle=48), coils.finish('Bogie • spring pack and brake line',3)


def equipment():
    boxes, cooling, interior = Batch(), Batch(), Batch()
    for mid_y, length in ((-6.87,1.154),(-8.96,2.55),(-11.77,2.87),(-14.113,1.418)):
        boxes.slab((0,mid_y,0.674),(2.382,length,0.614),0.094,'Gunmetal')
        boxes.slab((0,mid_y,0.348),(2.326,length*0.966,0.094),0.067,'Axle')
        for side in (-1,1):
            for offset in (-0.25,0.25):
                boxes.slab((side*1.204,mid_y+length*offset,0.685),(0.061,length*0.48,0.505),0.041,'Graphite','X',2)
                for level in seq(0.548,0.856,0.059):
                    boxes.box((side*1.244,mid_y+length*offset,level),(0.028,length*0.398,0.017),'Brake')
                boxes.box((side*1.239,mid_y+length*(offset-0.085),0.466),(0.009,0.099,0.048),'Safety')
    for mid_y in (-6.61,-11.601):
        cooling.slab((0,mid_y,3.921),(1.892,3.648,0.219),0.21,'Satin')
        cooling.slab((0,mid_y,4.058),(1.811,3.42,0.166),0.136,'Pearl')
        for side in (-1,1):
            cooling.slab((side*0.91,mid_y,4.045),(0.03,3.1,0.15),0.061,'Grille','X')
            for step in range(27):
                cooling.box((side*0.941,mid_y-1.47+0.113*step,4.044),(0.02,0.024,0.143),'Flange')
            cooling.rod((0,mid_y+side*0.744,4.122),(0,mid_y+side*0.744,4.18),0.647,'Gunmetal',24)
            for radius in (0.183,0.365,0.527,0.606):
                interior.pipe([(dx,mid_y+side*0.744+dy,4.194) for dx,dy in circle(radius,20)],0.014,'Zinc',5,True)
            for dx,dy in circle(0.606,10):
                interior.rod((0,mid_y+side*0.744,4.195),(dx,mid_y+side*0.744+dy,4.195),0.008,'Zinc',5)
    return (boxes.finish('Underframe • brake compressor & inverters',3,0.005,1),
            cooling.finish('Roof • twin HVAC and ventilation fins',3,0.006,2),
            interior.finish('Roof • fan guards',3))


def pantograph(parent, front, location):
    along = location-front
    base = Batch()
    for side in (-1,1):
        for offset in (-1.11,1.11):
            for step in range(4):
                bottom = 3.831+step*0.046
                base.rod((side*0.493,along+offset,bottom),(side*0.493,along+offset,bottom+0.046),0.101,'Porcelain',10,0.056)
        base.box((side*0.493,along,4.047),(0.109,2.51,0.078),'Gunmetal')
    base.box((0,along+0.52,4.103),(1.201,0.18,0.125),'Graphite')
    base.finish('Collector • isolators and roof rails',3,0.008,1,parent=parent,angle=54)
    assembly = Batch()
    height = cfg.contact_height(location)-cfg.TOR-4.103
    for side in (-1,1):
        assembly.beam((side*0.399,0.52,0.0),(side*0.314,-1.139,0.59),0.062,0.084,'Vermilion')
        assembly.rod((side*0.403,0.663,0.0),(side*0.334,-0.456,0.459),0.022,'Zinc')
        assembly.rod((side*0.314,-1.139,0.59),(side*0.171,0,height-0.169),0.034,'Gunmetal')
        assembly.rod((side*0.456,-1.139,0.59),(0,-1.139,0.59),0.06,'Flange')
        assembly.rod((side*0.314,-0.91,0.52),(side*0.239,0,height-0.212),0.016,'Copper')
        assembly.rod((side*0.206,0,height-0.184),(side*0.206,0,height-0.024),0.03,'Graphite')
        assembly.box((0,side*0.094,height-0.024),(1.421,0.091,0.048),'Graphite')
        assembly.pipe([(side*0.637,0,height-0.044),(side*0.724,0,height-0.044),(side*0.827,0,height-0.086),(side*0.941,0,height-0.221)],0.022,'Copper')
    assembly.box((0,0,height-0.071),(1.49,0.232,0.054),'Flange')
    obj = assembly.finish('Pantograph • live contact shoe',3,0.004,1,(0,along,4.103),parent,angle=48)
    for frame in (1,2,3):
        obj.scale.z = (cfg.contact_height(location+cfg.TRAVEL*(frame-2))-cfg.TOR-4.103)/height
        obj.keyframe_insert(data_path='scale',index=2,frame=frame)


def fit_running_gear(cars):
    wheel = wheelset()
    frame, coils = truck()
    mechanical = equipment()
    for index, parent in enumerate(cars):
        for gear in mechanical:
            if index:
                linked(gear,gear.name,(0,0,0),parent)
            else:
                gear.parent = parent
        for bogie_id, mid_y in enumerate(BOGIE_CENTERS):
            for part in (frame,coils):
                if index or bogie_id:
                    linked(part,part.name,(0,mid_y,0),parent)
                else:
                    part.parent = parent
                    part.location.y = mid_y
            for direction in (-1,1):
                position = (0,mid_y+direction*1.088,WHEEL_RADIUS)
                if index or bogie_id or direction == 1:
                    linked(wheel,'Wheelset • flanged tire',position,parent)
                else:
                    wheel.parent = parent
                    wheel.location = position
        if index in (0,2):
            pantograph(parent,cfg.CAR_FRONTS[index],cfg.PANTO_Y[index//2])
