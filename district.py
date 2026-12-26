from random import Random

from mathutils import Matrix

import config as cfg
from geometry import Batch, seq, lettering, circle


def shell(buildings, crowns, fittings, mid_x, mid_y, width, depth, height, style, rng):
    paint = 'Facade ' + 'ABCD'[style]
    shade = ('Mullion','Cladding','Tile slate','Blue steel')[style]
    setback = height*0.18 if style in (1,3) else 0
    lower = height-setback
    buildings.slab((mid_x,mid_y,lower*0.5),(width,depth,lower),0.41 if style != 2 else width*0.16,paint,steps=3)
    if setback:
        buildings.slab((mid_x,mid_y,lower+setback*0.5),(width*0.759,depth*0.82,setback),0.84,paint,steps=3)
        crowns.box((mid_x,mid_y,lower),(width+0.27,depth+0.27,0.73),shade)
    roof_x, roof_y = (width*0.759,depth*0.82) if setback else (width,depth)
    roof_height = rng.uniform(1.9,3.9)
    crowns.slab((mid_x,mid_y,height),(roof_x+0.26,roof_y+0.26,0.87),0.56,shade,steps=2)
    crowns.box((mid_x,mid_y,height+roof_height/2),(roof_x*0.565,roof_y*0.677,roof_height),'Roof')
    if style==3:
        for panel in range(3):
            crowns.box((mid_x,mid_y,height+0.84+panel*1.27),(roof_x*0.812,roof_y*0.92,0.36),'Office cold' if panel==1 else 'Mullion')
    if style==2:
        fittings.rod((mid_x,mid_y,height+roof_height),(mid_x,mid_y,height+roof_height+0.26),roof_x*0.36,'Tin',16)
        fittings.pipe([(mid_x+dx,mid_y+dy,height+roof_height+0.29) for dx,dy in circle(roof_x*0.294,24)],0.092,'Safety',5,True)
        for side in (-1,1):
            crowns.box((mid_x+side*roof_x*0.076,mid_y,height+roof_height+0.29),(0.39,roof_y*0.24,0.06),'White paint')
        crowns.box((mid_x,mid_y,height+roof_height+0.29),(roof_x*0.152,0.42,0.06),'White paint')
    if style in (1,3) or rng.random()<0.35:
        rise = height+roof_height
        top = rise+rng.uniform(3.1,14.8)
        target = (mid_x-0.26*width+rng.uniform(-0.177,0.177),mid_y+rng.uniform(-0.21,0.21),top)
        fittings.rod((mid_x-0.26*width,mid_y,rise-2.91),target,0.22,'Zinc',7,0.075)
        fittings.rod(target,(target[0],target[1],top+0.42),0.173,'Beacon',8)
    for side in (-1,1):
        for delta in (-0.29,0.29):
            crowns.box((mid_x+side*(width/2),mid_y+delta*depth,lower/2),(0.32,0.57,lower-0.19),shade)
            if style != 2:
                crowns.box((mid_x+delta*width,mid_y+side*(depth/2),lower/2),(0.57,0.32,lower-0.19),shade)
    for level in seq(12.8,lower-2.2,12.8 if style==1 else 22.4):
        crowns.slab((mid_x,mid_y,level),(width+0.32,depth+0.32,0.376),width*0.16 if style==2 else 0.421,shade,steps=2)


def skyline(rng):
    towers, crowns, fittings = Batch(), Batch(), Batch()
    for row in range(10):
        for column in range(-6,7):
            mid_x = 2.1+column*30.9+rng.uniform(-2.34,2.34)
            mid_y = 153+row*28.4+rng.uniform(-2.9,2.9)
            height = rng.randrange(60,211)
            if column==0:
                continue
            shell(towers,crowns,fittings,mid_x,mid_y,rng.uniform(15.5,24.8),rng.uniform(14.1,20.9),height,rng.randrange(4),rng)
    towers.finish('Minato • 120 towers / 140–420 m',4,0.09,2)
    crowns.finish('Minato • fins, parapets and stepped crowns',4,0.083,1)
    fittings.finish('Minato • helidecks, beacons and aerials',4,0.016,1,angle=53)
    skyline, cornices, spires = Batch(), Batch(), Batch()
    for row in range(8):
        for column in range(5+row//2):
            mid_x = 27+column*20.9+row*5.8+rng.uniform(-1.5,1.5)
            mid_y = -89-row*28.8+rng.uniform(-4,4)
            height = rng.uniform(20,34)+row*rng.uniform(2.4,6.85)
            if column>row//2+1 and rng.random()<0.42:
                height += rng.uniform(24,90)
            if (mid_x-cfg.EYE[0])/(cfg.EYE[1]-mid_y)<0.584:
                height = min(height,13.24+(cfg.EYE[1]-mid_y)*(0.043,0.075,0.059,0.061,0.048)[(column+row)%5])
            shell(skyline,cornices,spires,mid_x,mid_y,rng.uniform(10,16.7),rng.uniform(10,18.2),height,rng.randrange(4),rng)
    for mid_x,mid_y,width,depth,height,style in ((26,-29,11,14,18.4,1),(42,-32,15,15,24.2,0),(33,-58,17,15,20.3,2),
                                               (32,-9,13,15,29.7,3),(59,-37,11,12,45.6,2),(54,-64,14,16,24.2,1),
                                               (83,-59,16,14,41.8,3),(24,-7,3.8,13,15.2,2)):
        shell(skyline,cornices,spires,mid_x,mid_y,width,depth,height,style,rng)
    skyline.finish('Kurose gorge • skyline return beyond east crag',4,0.081,2)
    cornices.finish('Gorge towers • setbacks and light bars',4,0.046,1)
    spires.finish('Gorge towers • roof silhouettes',4,0.017,1,angle=52)


def apartment_detail(side, wall_x, mid_y, depth, floors, rng, ledges, trim, details, windows):
    for storey in range(1, floors):
        level = storey*3.2
        ledges.box((wall_x-side*0.483,mid_y,level+0.04),(1.06,depth-0.19,0.163),'Terrace')
        for bay in range(4):
            along = mid_y+(bay-1.5)*depth*0.232
            backlight = rng.choices(['Office dark','Office warm','Office cold','Facade C'],[4,3,1,1])[0]
            windows.box((wall_x-side*0.036,along,level+1.392),(0.103,depth*0.19,2.41),'Mullion')
            for half in (-1,1):
                windows.box((wall_x-side*0.102,along+half*depth*0.046,level+1.38),(0.028,depth*0.087,2.254),backlight)
            if rng.random()<0.62:
                trim.box((wall_x-side*0.129,along+0.041*depth,level+1.92),(0.022,depth*0.091,rng.uniform(0.54,1.29)),'Canvas')
            for offset in (-0.091,0.0,0.091):
                trim.box((wall_x-side*0.141,along+offset*depth,level+1.41),(0.06,0.043,2.34),'Tin')
            if (storey+bay)%3==0:
                ledges.box((wall_x-side*0.327,along-0.67,level+2.678),(0.569,0.921,0.561),'Cladding')
                details.rod((wall_x-side*0.604,along-0.771,level+2.684),(wall_x-side*0.643,along-0.771,level+2.684),0.231,'Grille',12)
                for slot in range(5):
                    trim.box((wall_x-side*0.647,along-0.758,level+2.528+slot*0.079),(0.022,0.512,0.021),'Tin')
            if bay%2==1 and storey%4!=1:
                ledges.box((wall_x-side*0.57,along,level+0.51),(0.244,0.812,0.801),'Tile slate')
                trim.box((wall_x-side*0.695,along,level+0.58),(0.036,0.742,0.469),'Cedar')
        for column in range(6):
            trim.box((wall_x-side*0.956,mid_y+depth*(column/5-0.5)*0.956,level+0.644),(0.061,0.066,1.15),'Mullion')
        for rise in (0.34,1.19):
            trim.box((wall_x-side*0.956,mid_y,level+rise),(0.069,depth-0.49,0.066),'Tin')
        windows.box((wall_x-side*0.912,mid_y,level+0.74),(0.044,depth-0.571,0.78),'Glass rail')


def escape(side, wall, along, count, stairs, rails):
    for step in range(1,count):
        height = step*3.2
        mid_x = wall-side*1.34
        stairs.box((mid_x,along,height),(2.72,1.45,0.174),'Marine steel')
        for offset in (-0.575,0.575):
            for edge in (-1,1):
                rails.rod((mid_x+edge*1.21,along+offset,height),(mid_x+edge*1.21,along+offset,height+1.102),0.023,'Zinc',6)
            rails.rod((mid_x+1.21,along+offset,height+1.102),(mid_x-1.21,along+offset,height+1.102),0.023,'Zinc',6)
        if step==count-1:
            continue
        direction = (-1)**step
        for index in range(16):
            stairs.box((mid_x+direction*(1.133-0.151*index),along,height+0.201*index),(0.188,1.099,0.067),'Viaduct')
        for offset in (-0.555,0.555):
            for rise in (0.0,1.1):
                rails.rod((mid_x+direction*1.21,along+offset,height+rise),(mid_x-direction*1.21,along+offset,height+3.21+rise),0.028,'Zinc',6)


def office_detail(side, wall, along, depth, stories, trim, windows):
    rng = Random(cfg.SEED + int(along * 10) + side)
    pitch = 1.643
    bay = int((wall + along) // pitch)
    for column in range(bay - 6, bay + 7):
        position = column * pitch - wall
        if abs(position - along) < depth / 2:
            trim.box((wall - side * 0.084, position, (stories + 1) * 1.6), (0.159, 0.071, (stories - 1) * 3.2), 'Mullion')
        center = position + pitch / 2
        if abs(center - along) + pitch / 2 > depth / 2:
            continue
        for floor in range(1, stories):
            top = floor * 3.2 + 2.912
            trim.box((wall - side * 0.027, center, top - 0.548), (0.073, pitch - 0.069, 0.038), 'Mullion')
            if rng.random() < 0.34:
                height = rng.uniform(0.193, 0.846)
                trim.box((wall - side * 0.071, center, top - height / 2), (0.017, pitch - 0.155, height), 'Cladding')
            if rng.random() < 0.28:
                hue = rng.choice(('Office warm', 'Office cold', 'Office warm', 'Office dark'))
                windows.box((wall - side * 0.008, center, top - 1.461), (0.013, pitch - 0.148, 1.772), hue)
                trim.box((wall - side * 0.036, center, top - 1.461), (0.069, 0.041, 1.772), 'Mullion')


def waterfront(rng):
    walls, ledges, trim, ducts, streetfront, windows, stairs = (Batch() for group in range(7))
    for side in (-1,1):
        wall = 18.2 if side==1 else -15.22
        center = wall+side*7.26
        for unit in range(6):
            along = 13.26+unit*21.6
            stories = (10,14,9,13,6,11)[unit] + (1 if side<0 else 0)
            depth = 16.38
            height = 3.2*stories
            apartment = unit%2==0
            walls.box((center,along,height*0.5),(14.52,depth,height),'Stone tile' if apartment else 'Facade A')
            if apartment:
                apartment_detail(side,wall,along,depth,stories,rng,ledges,trim,ducts,windows)
            elif cfg.MULTICAM:
                office_detail(side,wall,along,depth,stories,trim,windows)
            for level in seq(3.2,height,3.2):
                for offset in (-1,1):
                    ledges.box((center,along+offset*depth/2,level),(14.64,0.348,0.243),'Cladding')
                if not apartment:
                    ledges.box((wall-side*0.182,along,level),(0.478,depth+0.113,0.201),'Tile slate')
            for offset in (-1,1):
                for drain in (0.438,0.455):
                    ducts.rod((wall-side*1.067,along+offset*depth*drain,0.19),(wall-side*1.067,along+offset*depth*drain,height),0.072,'Copper',8)
                for delta in range(6):
                    window_x = center + (delta-2.5)*2.4
                    ledges.box((window_x,along+offset*(depth/2+0.066),height*0.5),(0.167,0.251,height),'Cladding')
                    if apartment:
                        windows.box((window_x+0.592,along+offset*(depth/2+0.025),height*0.5),(1.078,0.048,height-0.231),'Facade D')
            if unit in (0,1,3):
                escape(side,wall,along+depth/2-0.809,stories,stairs,ducts)
            for offset in (-6.1,-2.04,2.04,6.1):
                tint = rng.choice(['Awning','Blue steel','Plum','Pacific'])
                streetfront.box((wall-side*0.101,along+offset,1.45),(0.21,3.73,2.83),'Office cold' if rng.random()<0.3 else 'Office warm')
                streetfront.box((wall-side*0.771,along+offset,2.831),(1.61,3.93,0.117),tint,Matrix.Rotation(-0.215*side,3,'Y'))
                streetfront.box((wall-side*1.49,along+offset,2.581),(0.18,3.93,0.31),tint)
                for support in (-1.75,0,1.75):
                    trim.box((wall-side*0.246,along+offset+support,1.28),(0.087,0.094,2.56),'Mullion')
            for shift in (-0.35,0.35):
                wall_x = center+shift*14.52
                ledges.box((wall_x,along,height+0.473),(0.23,depth,0.96),'Stone tile')
                for station in range(3):
                    ledges.box((wall_x,along-3.1*station,height+0.563),(1.522,2.14,rng.uniform(1.026,1.217)),'Tin',Matrix.Rotation(rng.uniform(-0.044,0.044),3,'Z'))
            if apartment:
                for dx,dy in circle(1.49,5):
                    ducts.rod((center+dx,along+dy,height),(center+dx,along+dy,height+2.21),0.103,'Marine steel')
                ducts.rod((center,along,height+2.19),(center,along,height+5.652),1.884,'Rust',22)
                ducts.rod((center,along,height+5.65),(center,along,height+6.36),2.001,'Roof',22,0.15)
                for rise in (2.45,3.27,4.193,5.32):
                    ducts.pipe([(center+dx,along+dy,height+rise) for dx,dy in circle(1.893,22)],0.046,'Zinc',6,True)
    walls.finish('Shinkō • ceramic apartments and offices',4,0.142,3)
    ledges.finish('Shinkō • balconies, corbels and AC compressors',4,0.028,2)
    trim.finish('Shinkō • ventilation, blinds and balustrades',4,0.007,1)
    ducts.finish('Shinkō • cisterns, downpipes and fan casings',4,0.006,1,angle=58)
    streetfront.finish('Market • shops and pitched canvas awnings',4,0.028)
    windows.finish('Shinkō • sliding screens and lit apartments',4,0.007,1)
    stairs.finish('Shinkō • fire stairs and landings',4,0.012,1)
    second, roofs, spires = Batch(), Batch(), Batch()
    for side in (-1,1):
        for block in range(6):
            shell(second,roofs,spires,side*rng.uniform(43,47),14.4+21.85*block,rng.uniform(13.3,18.01),rng.uniform(13.4,17.85),rng.uniform(33.2,97),rng.randrange(4),rng)
    second.finish('Outer blocks • two deep',4,0.083,2)
    roofs.finish('Outer blocks • band courses',4,0.04)
    spires.finish('Outer blocks • antennas',4,0.018,1,angle=55)


def neon():
    supports, lenses = Batch(), Batch()
    for side, pos_x, along, level, width, height, legend, color, subline in cfg.NEON_BLADES:
        back = 18.2 if side>0 else -15.22
        for offset in (-0.369,0.369):
            supports.box(((pos_x+back)*0.5,along,level+height*offset),(abs(pos_x-back),0.162,0.171),'Rust')
        supports.slab((pos_x,along,level),(0.394,width,height),0.176,'Jet','X')
        for direction in (-1,1):
            lenses.box((pos_x-side*0.208,along+direction*width*0.439,level),(0.041,0.032,height*0.963),color)
            lenses.box((pos_x-side*0.208,along,level+direction*height*0.477),(0.041,width*0.886,0.03),color)
        facing = '-X' if side==1 else 'X'
        size = min(1.41*width,height*1.296/len(legend))
        for index, glyph in enumerate(legend):
            level_text = level + 0.11 + ((len(legend)-1)*0.5-index)*(height-1.013)/len(legend)
            lettering('Marquee • '+subline, glyph,4,(pos_x-side*0.243,along,level_text),size,color,facing,'jp',depth=0.037)
        lettering('Marquee • roman',subline,4,(pos_x-side*0.244,along,level-height*0.42),min(0.31,width*0.179),'Neon paper',facing,'narrow',depth=0.016)
    for side, wall, along, level, title, accent in ((1,16.482,17.86,18.46,'SORA','Neon ice'),(-1,-13.52,29.11,17.18,'NIJI','Neon lilac'),
                                                   (1,16.47,73.25,18.51,'BEAT','Neon rose'),(-1,-13.6,60.51,20.931,'MORI','Neon gold')):
        supports.slab((wall,along,level),(0.276,6.121,2.508),0.15,'Poster','X')
        for corner in (-1,1):
            supports.box((wall+side*0.787,along+corner*2.602,level),(1.477,0.26,0.21),'Viaduct')
        facing = '-X' if side>0 else 'X'
        lettering('Metro • '+title,title,4,(wall-side*0.174,along+side*0.95,level+0.117),1.391,accent,facing,'display',depth=0.022,spacing=1.069)
        for radius in (0.443,0.655,0.857):
            lenses.pipe([(wall-side*0.174,along-side*1.91+dy,level+dz) for dy,dz in circle(radius,32)],0.042,accent,6,True)
        lenses.box((wall-side*0.18,along+side*0.843,level-0.669),(0.054,3.462,0.065),accent)
    supports.finish('Signage • steel cabinets and outrigger brackets',4,0.028,2)
    lenses.finish('Signage • bent neon and illuminated rules',4,0.011,1,angle=55)


def build_district():
    rng = Random(cfg.SEED+4)
    skyline(rng)
    waterfront(rng)
    neon()
