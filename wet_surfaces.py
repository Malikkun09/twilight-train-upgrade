import config as cfg
from palette import COLORS


def concrete(graph, name):
    point = graph.geometry()
    road = name == 'Asphalt'
    coarse = graph.noise(point,1.32,5.7,0.61,'Cement • aggregate veins')
    pores = graph.noise(point,142 if road else 67.0,3.6,0.68,'Aggregate • open pores')
    tone = graph.plus(graph.times(coarse,0.58),graph.times(pores,0.42))
    mix = graph.remap(tone,0.14,0.89,0.48,1.11,'Cured mortar')
    albedo = graph.tint(COLORS[name],mix)
    occlusion = graph.remap(graph.ao(0.295),0.0,1.0,0.52,1.0)
    base = graph.tint(albedo,occlusion,'Joint recesses')
    vertical = graph.vector('MULTIPLY',point,(1.0,1.0,0.079),'Gravity streaks')
    streak = graph.noise(vertical,5.6,4,0.61,warp=0.128)
    stain = graph.ramp(streak,[(0.24,'58483f'),(0.48,'9e9690'),(0.83,'e6ddcf')],'Soot • lime efflorescence')
    upright = graph.remap(graph.channel(graph.geometry('Normal'),2),0.39,0.935)
    leak = graph.times(graph.scalar('SUBTRACT',1,upright),0.369)
    base = graph.mix(base,stain,leak,'Rain washed mineral salts','MULTIPLY')
    pooling = graph.noise(point,0.374 if road else 0.493,2.3,0.48,'Low spots • rain basin',0.211)
    mask = graph.ramp(pooling,[(0.483,0.0),(0.539,1.0)],'Standing water • edge','EASE')
    pool = graph.times(mask,upright,'Only horizontal surfaces')
    base = graph.tint(base,graph.remap(pool,0,1,0.907,0.559),'Saturation darkens the stone')
    roughness = graph.remap(pool,0,1,0.296 if road else 0.354,0.024,'Water vs porous concrete')
    coat = graph.remap(pool,0,1,0.49,1)
    sheen = graph.remap(pool,0,1,0.165,0.022)
    bump = graph.bump(pores,graph.remap(pool,0,1,0.42,0.014),0.0049,label='Dry asperities / submerged')
    wind = graph.noise(point,29,2,0.48,'Capillary waves')
    ripple = graph.bump(wind,0.097,0.00086,bump,'Surface tension')
    return graph.film(base,0.063 if road else 0,roughness,coat,sheen,bump,ripple)


def ballast(graph, name):
    point = graph.geometry()
    across = graph.channel(point,0)
    offset = graph.scalar('MINIMUM',graph.scalar('ABSOLUTE',across),graph.scalar('ABSOLUTE',graph.plus(across,-4.2)))
    dust = graph.remap(offset,0.097,0.719,0.32,1,'Brake dust at centreline')
    grains = graph.voronoi(point,21.79,'Ballast • shattered chips',True)
    grit = graph.noise(point,59.2,4,0.62,'Crushed stone')
    hue = graph.tint(COLORS[name],graph.remap(grit,0.24,0.76,0.34,1.13))
    pits = graph.remap(grains,0.0,0.163,0.335,1.0,'Interstices')
    surface = graph.bump(graph.times(pits,grit),0.59,0.024 if name=='Ballast' else 0.0044)
    tint = graph.tint(hue,graph.times(pits,dust))
    return graph.film(tint,0.044,graph.remap(grit,0,1,0.267,0.547),0.638,0.143,surface)


def rock(graph, name):
    position = graph.geometry()
    strata = graph.vector('MULTIPLY',position,(0.63,0.74,2.8),'Splitting planes')
    grain = graph.noise(strata,1.43,6.1,0.679,'Tilted sediment and slate',0.245)
    cracks = graph.voronoi(strata,1.159,'Weathered fault edges',True)
    mineral = graph.ramp(cracks,[(0.003,0.091),(0.043,0.71),(0.153,1.0)],'Fissures')
    tint = {'Shale':'373f4a','Rift':'1a2026','Oxide seam':'494037','Basalt':'252a30'}[name]
    base = graph.mix('14171a',tint,grain,'Blue basalt')
    base = graph.tint(base,mineral)
    face = graph.channel(graph.geometry('Normal'),2)
    slope = graph.remap(face,0.119,0.79,0,1,'Moist, upward-facing ledges',True)
    patch = graph.noise(position,2.03,4.9,0.58,'Lichen colonies')
    moss = graph.remap(graph.times(slope,patch),0.132,0.53,0.0,0.96)
    moss_color = graph.mix('1b2e1a','425533',grain)
    albedo = graph.mix(base,moss_color,moss,'Moss in wet fractures')
    fault = graph.bump(graph.times(grain,mineral),0.71,0.068,label='Fracture relief')
    micro = graph.noise(position,48.3,3.33,0.578,'Granular schist')
    normal = graph.bump(micro,0.38,0.0082,fault)
    return graph.film(albedo,0.045,graph.remap(grain,0,1,0.18,0.38),0.75,0.123,normal)


def steel(graph, name):
    position = graph.coord()
    if name in ('Rail head','Tread'):
        scratches = graph.vector('MULTIPLY',position,(1,0.0052,0.37),'Longitudinal wear • +Y')
        wear = graph.noise(scratches,524,2.45,0.472,'Ground and polished steel')
        albedo = graph.mix('6f7a85','d8dce2',wear)
        rough = graph.remap(wear,0,1,0.12,0.22)
        return graph.film(albedo,1.0,rough,0.614,0.068,graph.bump(wear,0.157,0.0002))
    macro = graph.noise(position,3.39,5.0,0.65,'Flaking primer',0.176)
    corrosion = graph.noise(position,85,3.2,0.593,'Red oxide')
    mask = graph.plus(graph.times(macro,0.654),graph.times(corrosion,0.346))
    pocket = graph.remap(graph.ao(0.121),0,1,0.294,0,'Trapped moisture')
    corner = graph.remap(graph.geometry('Pointiness'),0.29,0.65,0.155,-0.034,'Exposed edges')
    threshold = 0.39 if name in ('Rust','Rail web') else 0.754 if name in ('Zinc','Bolts','Copper') else 0.661
    coverage = graph.remap(graph.plus(graph.plus(mask,corner),pocket),threshold,threshold+0.118,label='Paint loss',smooth=True)
    rust = graph.mix('4a2511','6e3416',corrosion,'Oxide inclusions')
    coat = graph.tint(COLORS[name],graph.remap(macro,0,1,0.479,1.065))
    albedo = graph.mix(coat,rust,coverage)
    relief = graph.bump(graph.times(corrosion,graph.plus(coverage,0.119)),0.47,0.0028)
    return graph.film(albedo,graph.remap(coverage,0,1,0.807,0.17),graph.remap(coverage,0,1,0.247,0.506),0.732,0.117,relief)


def carriage(graph,name):
    local = graph.coord()
    grime = graph.noise(local,3.9,4.1,0.62,'Brake soot and overspray')
    height = graph.channel(graph.geometry(),2)
    dirt = graph.remap(height,14.97,16.789,0.46,0.056,'Lower valance • track dust',True)
    base = graph.mix(COLORS[name],'292728',graph.times(dirt,grime))
    streak_position = graph.vector('MULTIPLY',local,(1.1,1.1,0.053),'Vertical water runnels')
    tracks = graph.noise(streak_position,32,3.17,0.54,'Water tracks',0.142)
    narrow = graph.remap(tracks,0.542,0.836,0.0,1.0)
    base = graph.tint(base,graph.remap(narrow,0,1,0.982,0.836))
    flecks = graph.noise(local,301.4,2,0.46,'Brushed mica')
    normal = graph.bump(flecks,0.116,0.000076)
    rivulets = graph.bump(narrow,0.323,0.00067,normal,'Runoff in the top coat')
    metal = 0.834 if name in ('Satin','Pearl','Mirror','Gunmetal') else 0.15
    rough = graph.remap(flecks,0.0,1.0,0.162,0.286)
    return graph.film(base,metal,rough,0.948,graph.remap(tracks,0,1,0.112,0.034),normal,rivulets)


def wiper_coverage(graph, local):
    flattened = graph.vector('MULTIPLY',local,(1.0,0.0,1.08))
    cleaned = 0.0
    for pivot in (-0.83,0.139):
        delta = graph.vector('SUBTRACT',flattened,(pivot,0.0,1.939*1.08))
        distance = graph.vector('LENGTH',delta)
        inner = graph.remap(distance,0.198,0.312,0,1,'Inner blade limit',True)
        outer = graph.remap(distance,1.302,1.405,1,0,'Outer blade limit',True)
        angle = graph.scalar('ARCTAN2',graph.channel(delta,0),graph.channel(delta,2))
        sector = graph.times(graph.remap(angle,-0.564,-0.497),graph.remap(angle,0.966,1.047,1,0))
        cleaned = graph.scalar('MAXIMUM',cleaned,graph.times(sector,graph.times(inner,outer)),label='Twin wiper sweep')
    return graph.remap(cleaned,0,1,1.0,0.085,'Swept area stays clear')


def sliding_drops(graph,local,name):
    from keyframes import finish_keys
    value = graph.node('ShaderNodeValue','Rain / drainage in seconds').outputs[0]
    for frame in (0,cfg.SHOT_FRAMES+1):
        value.default_value = frame/cfg.FPS
        value.keyframe_insert(data_path='default_value',frame=frame)
    finish_keys(graph.tree)
    motion = (0.0,0.029,0.102) if name=='Glass' else (0.0,-0.047,0.117) if name=='Windshield' else (0.0,0.0,0.072)
    travel = graph.vector('ADD',local,graph.vector('SCALE',motion,value),'Run down the pane')
    cells = graph.voronoi(graph.vector('MULTIPLY',travel,(1,1,0.58)),39.1,'Moving beads')
    runoff = graph.remap(cells,0.013,0.192,1,0,'Water tension',True)
    paths = graph.noise(graph.vector('MULTIPLY',local,(1,1,0.051)),15.74,2.1,0.57,'Drainage channels')
    return graph.times(runoff,graph.remap(paths,0.495,0.752))


def glazing(graph,name):
    local = graph.coord()
    cell = graph.voronoi(graph.vector('MULTIPLY',local,(1,1,0.842)),61.61,'Rain droplets • F1')
    beads = graph.ramp(cell,[(0.002,1),(0.119,0.724),(0.207,0.0)],'Water meniscus','EASE')
    freckles = graph.noise(local,16.68,3.6,0.63,'Scattered drops')
    wet = graph.times(beads,graph.remap(freckles,0.297,0.576,0.0,1))
    flow = graph.noise(graph.vector('MULTIPLY',local,(1.0,1.0,0.056)),44,3,0.54,'Trailing water')
    tracks = graph.remap(flow,0.69,0.898,0.0,0.31)
    drops = graph.plus(wet,tracks)
    if cfg.MULTICAM and name in ('Glass','Cafe pane','Windshield'):
        drops = graph.scalar('MAXIMUM',drops,sliding_drops(graph,local,name))
    if name=='Windshield':
        drops = graph.times(drops,wiper_coverage(graph,local))
    edge = 0.0
    if name=='Glass':
        uv = graph.node('ShaderNodeAttribute','Pane • metric border',attribute_name='pane coordinates').outputs['Vector']
        absolute = graph.vector('ABSOLUTE',uv)
        maximum = graph.scalar('MAXIMUM',graph.channel(absolute,0),graph.channel(absolute,1))
        edge = graph.times(graph.remap(maximum,0.364,0.496,0,1,'Condensation at rubber seal',True),freckles)
    normal = graph.bump(drops,0.726,0.00173,label='Individual beads and runs')
    fog = graph.mix('e3f0f9','c6cdd8',edge)
    rough = graph.plus(graph.remap(freckles,0,1,0.022,0.048),graph.times(edge,0.208))
    surface = graph.film(fog,0.0,rough,0.813,0.031,normal,ior=1.52,glass=True)
    if cfg.MULTICAM and name in ('Cafe pane','Windshield','Glass'):
        direct = graph.feed(graph.node('ShaderNodeBsdfTransparent','Clear sight through thin panes'), {0:'f6fbff'})
        amount = graph.remap(drops,0,0.43,0.26 if name=='Cafe pane' else 0.58,0.98)
        surface = graph.feed(graph.node('ShaderNodeMixShader','Preserve city reflections at the beads'),{0:amount,1:direct,2:surface})
    return graph.clear_shadow(surface)


def cafe(graph,name):
    point = graph.coord()
    if name in ('Walnut', 'Teak'):
        coordinate = graph.vector('MULTIPLY',point,(1.0,0.061,1.45),'Quarter-sawn hardwood')
        pattern = graph.noise(coordinate,32,4.4,0.56,'Oiled grain',0.213)
        normal = graph.bump(pattern,0.184,0.00082)
        color = graph.tint(COLORS[name],graph.remap(pattern,0.13,0.856,0.347,1.23))
        return graph.film(color,0.0,0.37,0.73,0.177,normal)
    ceramic = name in ('Celadon','Ivory')
    pattern = graph.noise(point,214 if ceramic else 69,3,0.593,'Fired glaze' if ceramic else 'Crema')
    color = graph.tint(COLORS[name],graph.remap(pattern,0.1,0.935,0.78,1.08))
    roughness = graph.remap(pattern,0,1,0.118 if ceramic else 0.035,0.211)
    return graph.film(color,0,roughness,0.72,0.091,graph.bump(pattern,0.139,0.00017))
