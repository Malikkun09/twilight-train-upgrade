COLORS = {
    'Basalt': '383f4a', 'Shale': '474957', 'Oxide seam': '584b48', 'Rift': '252b36',
    'Moss': '3d4a2b', 'Bracken': '4c6241', 'Leaf': '829151', 'Lichen': '87955a',
    'Cedar': '20433b', 'Bark': '49392d', 'Concrete': '7c8290', 'Portal': 'a5a49d',
    'Keystone': 'bdbbae', 'Liner': '454951', 'Shadow': '10141e', 'Pitch': '121922',
    'Deck': '737b86', 'Asphalt': '374150', 'Grout': '424651', 'Pavers': '677081',
    'Chalk': 'cdc1a2', 'Seep': '473e3a', 'Runoff': '85401f', 'Rust': '66341f',
    'Viaduct': '435763', 'Marine steel': '36424f', 'Flange': '57697b', 'Zinc': '858f98',
    'Bolts': 'a0a6a5', 'Rail web': '633c30', 'Rail head': 'bdc9cf', 'Copper': '956748',
    'Catenary': '373c43', 'Ballast': '514b4c', 'Stone ash': '766a68', 'Stone blue': '505661',
    'Stone umber': '594641', 'Stone coal': '302c2f', 'Oil': '272329', 'Sleeper': '898278',
    'Cable': '181f27', 'Porcelain': '556861', 'Safety': 'f0b444', 'White paint': 'e6e5d9',
    'Enamel': 'e4e8e8', 'Pearl': 'bdc9d1', 'Satin': '8999aa', 'Gunmetal': '38444e',
    'Pacific': '0a3449', 'Cyan line': '03b5c0', 'Vermilion': 'f26739', 'Midnight': '101e30',
    'Mask': '091524', 'Seal': '21242d', 'Glass': '213849', 'Windshield': '173344',
    'Cab side': '284353', 'Fogged glass': '6a7176', 'Mirror': 'a8c1cb', 'Grille': '121926',
    'Tread': '97999e', 'Axle': '38363b', 'Brake': '433f41', 'Graphite': '262933',
    'Ceramic': 'b0a89b', 'Seat': '922f32', 'Head cloth': 'dbc6a4', 'Vinyl': '584d4c',
    'Cabin': 'd3b88d', 'Canvas': 'b29a80', 'Interior light': 'ffcb82', 'Dawn': 'ffe6be',
    'Headlight': 'fff6dc', 'DRL': 'e1faff', 'Marker': 'ff8622', 'Tail': 'ff2625',
    'Matrix': 'ffbd49', 'Green': '00ff88', 'Signal amber': 'ffac18', 'Sodium': 'ffb652',
    'Tube': 'fff1bb', 'LED': 'bdeaff', 'Beacon': 'ff2838', 'Indigo': '374457',
    'Facade A': '354a65', 'Facade B': '515b71', 'Facade C': '586371', 'Facade D': '454453',
    'Cladding': '788295', 'Stone tile': '948379', 'Tile slate': '4a5768', 'Terrace': '9b928b',
    'Glass rail': '416477', 'Roof': '51515c', 'Mullion': '2b3748', 'Tin': '8a8e96',
    'Awning': 'c24834', 'Blue steel': '355d79', 'Plum': '8e284d', 'Jet': '222436',
    'Poster': '0b3054', 'Neon ice': '00e5ff', 'Neon rose': 'ff2a85', 'Neon red': 'ff3b30',
    'Neon gold': 'ffd000', 'Neon paper': 'fff5e3', 'Neon lilac': 'a785ff',
    'Office warm': 'ffbe7f', 'Office cold': 'b2def8', 'Office dark': '263851',
    'Glass car': '172739', 'Car red': 'a72830', 'Car silver': '8a95a8', 'Taxi': 'eea826',
    'Street': 'd6d5c6', 'Puddle': '637a8f', 'Ripples': '91acc2', 'Rain': 'bdd2eb',
    'Rain glints': 'eadfc2', 'Spray': 'bbcadd', 'Downpour': 'a8bed8', 'Mist': 'b2bfd8',
    'Seafoam': '68b5a4', 'Cloth piping': '582734', 'Ochre': 'da7c30', 'Ivory': 'ddd6bc',
    'Walnut': '88462c', 'Espresso': '361609', 'Milk': 'f9e4ba', 'Celadon': '497e79',
    'Cafe pane': 'a6becf', 'Teak': 'ba7543',
}


def rgb(value):
    if not isinstance(value, str):
        return value
    digits = value.lstrip('#')
    srgb = (int(digits[index:index + 2], 16) / 255 for index in range(0, 6, 2))
    return tuple(channel / 12.92 if channel <= 0.04045 else ((channel + 0.055) / 1.055) ** 2.4 for channel in srgb) + (1.0,)
