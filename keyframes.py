import config as cfg


HANDLES = (0, cfg.SHOT_FRAMES + 1)
SAMPLES = range(HANDLES[0], HANDLES[1] + 1)


def curves(block):
    animation = block.animation_data
    action = animation.action
    if hasattr(action, 'fcurves'):
        return action.fcurves
    return action.layers[0].strips[0].channelbag(animation.action_slot).fcurves


def finish_keys(block, loop=False):
    for curve in curves(block):
        for point in curve.keyframe_points:
            point.interpolation = 'LINEAR'
        if loop:
            curve.modifiers.new('CYCLES')
        curve.update()


def travel(obj, location_at):
    obj.animation_data_clear()
    for frame in HANDLES:
        obj.location = location_at(frame)
        obj.keyframe_insert(data_path='location', frame=frame)
    finish_keys(obj)


def loop_offset(obj, cycle, phase, offsets):
    obj.animation_data_clear()
    for fraction, offset in offsets:
        obj.location = offset
        obj.keyframe_insert(data_path='location', frame=cycle*fraction-phase)
    finish_keys(obj, loop=True)
