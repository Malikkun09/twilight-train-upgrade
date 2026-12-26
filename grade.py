import bpy

import config as cfg


def canvas(scene):
    scene.use_nodes = True
    if hasattr(scene,'compositor_effects') or hasattr(scene,'compositing_node_group'):
        tree = bpy.data.node_groups.new('Rain Line / optical finish','CompositorNodeTree')
        tree.interface.new_socket(name='Image',in_out='OUTPUT',socket_type='NodeSocketColor')
        if hasattr(scene,'compositor_effects'):
            scene.compositor_effects.clear()
            tree.allow_usage_in_scene_compositor_effect = True
            effect = scene.compositor_effects.new('Rain Line • print')
            effect.node_group = tree
            effect.enable_for_render = True
            effect.enable_for_preview = False
        else:
            scene.compositing_node_group = tree
        final = tree.nodes.new('NodeGroupOutput')
        final.is_active_output = True
    else:
        tree = scene.node_tree
        tree.nodes.clear()
        final = tree.nodes.new('CompositorNodeComposite')
    return tree,final


def optical_flare(tree):
    glow = tree.nodes.new('CompositorNodeGlare')
    glow.label = 'Halation • 1.8 / 128 px / 35%'
    if 'Type' in glow.inputs:
        glow.inputs['Type'].default_value = 'Fog Glow'
        glow.inputs['Quality'].default_value = 'High'
    else:
        glow.glare_type = 'FOG_GLOW'
        glow.quality = 'HIGH'
    if 'Threshold' in glow.inputs:
        glow.inputs['Threshold'].default_value = 1.8
        glow.inputs['Size'].default_value = 2**7/min(cfg.RESOLUTION)
        glow.inputs['Strength'].default_value = 0.35
        glow['legacy_size'] = 7
        glow['legacy_mix'] = -0.65
    else:
        glow.threshold = 1.8
        glow.size = 7
        glow.mix = -0.65
    lens = tree.nodes.new('CompositorNodeLensdist')
    lens.label = 'Full frame • optical fringe'
    lens.inputs['Distortion' if 'Distortion' in lens.inputs else 'Distort'].default_value = -0.005
    lens.inputs['Dispersion'].default_value = 0.008
    if 'Fit' in lens.inputs:
        lens.inputs['Fit'].default_value = True
    elif hasattr(lens,'use_fit'):
        lens.use_fit = True
    return glow,lens


def balance(tree):
    node = tree.nodes.new('CompositorNodeColorBalance')
    node.label = 'Cool blacks • warm shoulder'
    for key, tint in (('Lift',(0.994,1.003,1.011)),('Gamma',(0.998,1.003,1.009)),('Gain',(1.026,1.007,0.985))):
        if key in node.inputs:
            socket = next(sock for sock in node.inputs if sock.name==key and sock.type=='RGBA')
            socket.default_value = (*tint,1.0)
        else:
            setattr(node,key.lower(),tint)
    return node


def vignette(tree):
    ellipse = tree.nodes.new('CompositorNodeEllipseMask')
    ellipse.location = (172,-358)
    ellipse.label = 'Gate • ellipse'
    if 'Size' in ellipse.inputs:
        ellipse.inputs['Size'].default_value = (1.041,0.496)
        ellipse.inputs['Position'].default_value = (0.522,0.504)
    else:
        ellipse.width = 1.041
        ellipse.height = 0.496
        ellipse.x,ellipse.y = 0.522,0.504
    soft = tree.nodes.new('CompositorNodeBlur')
    soft.location = (407,-358)
    soft.label = 'Feather corners'
    if 'Type' in soft.inputs:
        soft.inputs['Type'].default_value = 'Gaussian'
    else:
        soft.filter_type = 'GAUSS'
    if soft.inputs.get('Size') and soft.inputs['Size'].type=='VECTOR':
        soft.inputs['Size'].default_value = (329,239)
    else:
        soft.size_x,soft.size_y = 329,239
    tree.links.new(ellipse.outputs[0],soft.inputs[0])
    if bpy.app.version>=(5,0,0):
        layer = tree.nodes.new('ShaderNodeMix')
        layer.data_type = 'RGBA'
        layer.blend_type = 'MULTIPLY'
        layer.inputs[0].default_value = 0.163
        layer.clamp_result = False
        tree.links.new(soft.outputs[0],layer.inputs[7])
        image_input, image_output = layer.inputs[6],layer.outputs[2]
    else:
        layer = tree.nodes.new('CompositorNodeMixRGB')
        layer.blend_type = 'MULTIPLY'
        layer.inputs[0].default_value = 0.163
        tree.links.new(soft.outputs[0],layer.inputs[2])
        image_input,image_output = layer.inputs[1],layer.outputs[0]
    layer.label = 'Lens falloff • 16.3%'
    layer.location = (687,140)
    return image_input,image_output


def compositor(scene):
    scene.render.use_compositing = True
    tree,final = canvas(scene)
    render_layers = tree.nodes.new('CompositorNodeRLayers')
    render_layers.scene = scene
    render_layers.layer = scene.view_layers[0].name
    chain = [render_layers]
    if cfg.MIRROR_PRINT:
        mirror = tree.nodes.new('CompositorNodeFlip')
        mirror.label = 'Print orientation • tunnel left'
        if 'Flip X' in mirror.inputs:
            mirror.inputs['Flip X'].default_value = True
            mirror.inputs['Flip Y'].default_value = False
        else:
            mirror.axis = 'X'
        chain.append(mirror)
    chain.extend(optical_flare(tree))
    chain.append(balance(tree))
    for index,node in enumerate(chain):
        node.location = (-706+index*271,140)
        node.width = 224
        if index:
            tree.links.new(chain[index-1].outputs[0],node.inputs['Image'])
    vignette_input,vignette_output = vignette(tree)
    tree.links.new(chain[-1].outputs[0],vignette_input)
    final.location = (940,140)
    final.label = 'Animation / H.264' if cfg.ANIMATED else 'Beauty / 16-bit PNG'
    tree.links.new(vignette_output,final.inputs[0])
    return tree
