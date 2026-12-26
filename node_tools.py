from collections import defaultdict

import bpy

from palette import rgb


def assign(tree, socket, value):
    if isinstance(value,bpy.types.NodeSocket):
        tree.links.new(value,socket)
    elif value is not None:
        if socket.type=='RGBA':
            value = rgb(value) if isinstance(value,str) else (value,value,value,1) if isinstance(value,(float,int)) else value
        socket.default_value = value


def arrange(tree, terminal):
    columns = {}
    sources = defaultdict(list)
    for link in tree.links:
        sources[link.to_node].append(link.from_node)

    def place(node, column):
        if columns.get(node,-1)>=column:
            return
        columns[node] = column
        for source in sources[node]:
            place(source,column+1)

    place(terminal,0)
    heights = {'BSDF_PRINCIPLED':880, 'TEX_NOISE':540, 'TEX_VORONOI':540, 'VALTORGB':322, 'VOLUME_PRINCIPLED':510,
               'NEW_GEOMETRY':345, 'TEX_COORD':297, 'TEX_SKY':435, 'LIGHT_PATH':438, 'TEX_WHITE_NOISE':258}
    for node in list(tree.nodes):
        if node not in columns:
            tree.nodes.remove(node)
    occupied = defaultdict(float)
    for node in columns:
        column = columns[node]
        node.location = (440-274*column,200-occupied[column])
        if node.type not in ('BSDF_PRINCIPLED','VALTORGB'):
            node.width = 210
        occupied[column] += heights.get(node.type, 153+25*sum(sock.enabled and not sock.hide for sock in node.inputs))
    for node, column in columns.items():
        if column>1:
            node.location.y += (occupied[column]-460)*0.38


class Graph:
    def __init__(self, owner, world=False):
        self.owner = owner
        owner.use_nodes = True
        self.tree = owner.node_tree
        self.tree.nodes.clear()
        self.output = self.node('ShaderNodeOutputWorld' if world else 'ShaderNodeOutputMaterial','Final / '+owner.name)
        self.cache = {}

    def node(self, kind, label='', **properties):
        node = self.tree.nodes.new(kind)
        node.label = label
        for key,value in properties.items():
            setattr(node,key,value)
        return node

    def shared(self, kind):
        if kind not in self.cache:
            self.cache[kind] = self.node(kind)
        return self.cache[kind]

    def feed(self, node, values):
        for slot, value in values.items():
            if isinstance(slot,str) and slot not in node.inputs:
                if slot in ('Lacunarity','Thin Wall','Filter Width'):
                    continue
                raise KeyError(node.name+' / '+slot)
            assign(self.tree,node.inputs[slot],value)
        return node.outputs[0]

    def finish(self, surface, slot='Surface'):
        assign(self.tree,self.output.inputs[slot],surface)
        arrange(self.tree,self.output)

    def coord(self, source='Object'):
        return self.shared('ShaderNodeTexCoord').outputs[source]

    def geometry(self, source='Position'):
        return self.shared('ShaderNodeNewGeometry').outputs[source]

    def channel(self, vector, channel):
        if vector not in self.cache:
            node = self.node('ShaderNodeSeparateXYZ')
            self.feed(node,{0:vector})
            self.cache[vector] = node
        return self.cache[vector].outputs[channel]

    def scalar(self, operation, first, other=None, third=None, label='', clamp=False):
        return self.feed(self.node('ShaderNodeMath',label,operation=operation,use_clamp=clamp),{0:first,1:other,2:third})

    def times(self, first, other, label=''):
        return self.scalar('MULTIPLY',first,other,label=label)

    def plus(self, first, other, label=''):
        return self.scalar('ADD',first,other,label=label)

    def remap(self, value, lower, upper, low=0.0, high=1.0, label='', smooth=False):
        node = self.node('ShaderNodeMapRange',label,clamp=True)
        if smooth:
            node.interpolation_type = 'SMOOTHSTEP'
        return self.feed(node,{0:value,1:lower,2:upper,3:low,4:high})

    def vector(self, operation, first, other=None, label=''):
        node = self.node('ShaderNodeVectorMath',label,operation=operation)
        self.feed(node,{0:rgb(first)[:3] if isinstance(first,str) else first,3 if operation=='SCALE' else 1:other})
        return node.outputs[1 if operation in ('DISTANCE','LENGTH','DOT_PRODUCT') else 0]

    def tint(self, color, value, label=''):
        return self.vector('SCALE',color,value,label)

    def mix(self, first, other, factor, label='', blend='MIX'):
        node = self.node('ShaderNodeMixRGB', label, blend_type=blend)
        return self.feed(node,{0:factor,1:first,2:other})

    def ramp(self, factor, stops, label='', mode='LINEAR'):
        node = self.node('ShaderNodeValToRGB',label)
        ramp = node.color_ramp
        ramp.interpolation = mode
        for index,(position,value) in enumerate(stops):
            tick = ramp.elements[index] if index<2 else ramp.elements.new(position)
            tick.position = position
            tick.color = rgb(value) if isinstance(value,str) else (value,value,value,1) if isinstance(value,(float,int)) else value
        return self.feed(node,{0:factor})

    def noise(self, vector, scale, detail=3.5, rough=0.58, label='', warp=0.0):
        noise = self.node('ShaderNodeTexNoise',label or f'FBM • {scale:g} / m')
        if hasattr(noise,'noise_type'):
            noise.noise_type = 'FBM'
        if hasattr(noise,'normalize'):
            noise.normalize = False
        self.feed(noise,{'Vector':vector,'Scale':scale,'Detail':detail,'Roughness':rough,'Lacunarity':2.09,'Distortion':warp})
        return self.remap(noise.outputs[0],-0.69,0.69,label='Signed FBM to mask')

    def voronoi(self, vector, scale, label='', edge=False):
        cells = self.node('ShaderNodeTexVoronoi',label)
        cells.feature = 'DISTANCE_TO_EDGE' if edge else 'F1'
        cells.voronoi_dimensions = '3D'
        return self.feed(cells,{'Vector':vector,'Scale':scale,'Randomness':0.97})

    def bump(self, height, amount, distance, normal=None, label=''):
        return self.feed(self.node('ShaderNodeBump',label),{'Height':height,'Strength':amount,'Distance':distance,'Normal':normal})

    def ao(self, radius=0.27, local=True):
        node = self.node('ShaderNodeAmbientOcclusion','Contact darkening',samples=3)
        node.only_local = local
        self.feed(node,{'Distance':radius})
        return node.outputs['AO']

    def film(self, color, metallic, rough, coat, coat_rough, normal=None, coat_normal=None, emission=None, strength=0, ior=1.5, glass=False):
        node = self.node('ShaderNodeBsdfPrincipled','Water film • 1.333' if not glass else 'Laminated safety glass')
        node.width = 253
        values = {'Base Color':color, 'Metallic':metallic, 'Roughness':rough, 'Coat Weight':coat,
                  'Coat Roughness':coat_rough,'Coat IOR':1.333,'IOR':ior,'Specular IOR Level':0.5,
                  'Normal':normal, 'Coat Normal':coat_normal if coat_normal is not None else normal,
                  'Emission Color':emission,'Emission Strength':strength}
        if glass:
            values['Transmission Weight'] = 0.92
            values['Thin Wall'] = True
        return self.feed(node,values)

    def clear_shadow(self, shader, tint='fafcff'):
        clear = self.feed(self.node('ShaderNodeBsdfTransparent','No refractive shadow noise'),{0:tint})
        ray = self.shared('ShaderNodeLightPath').outputs['Is Shadow Ray']
        return self.feed(self.node('ShaderNodeMixShader','Direct light passes through'),{0:ray,1:shader,2:clear})

    def sampling(self, mode='NONE'):
        if hasattr(self.owner,'cycles') and hasattr(self.owner.cycles,'emission_sampling'):
            self.owner.cycles.emission_sampling = mode
