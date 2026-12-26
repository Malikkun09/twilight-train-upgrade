from pathlib import Path
from math import floor

ROOT = Path(__file__).resolve().parent
OUTPUT_BLEND_PATH = ROOT / 'rainy_twilight_train_bridge.blend'
ANIMATION_BLEND_PATH = ROOT / 'rainy_twilight_train_bridge_animated.blend'
MULTICAM_BLEND_PATH = ROOT / 'rainy_twilight_train_bridge_multicam.blend'
PROOF_DIR = ROOT / 'proof'
COLLECTIONS = (
    '00_Camera_Lights', '01_Mountain_Tunnel', '02_Bridge_Tracks',
    '03_Hero_Train', '04_City_Skyline', '05_Rain_Atmosphere', '06_Props_Storytelling',
)
RESOLUTION = (2560, 1080)
FRAME = 2
ANIMATED = False
MULTICAM = False
FPS = 24
SHOT_FRAMES = 8 * FPS
HERO_FRAME = 177
SPEED = 7.5
SEED = 4721
DECK = 14.0
TRACKS = (0.0, 4.2)
GAUGE = 1.435
HEAD_WIDTH = 0.070
RAIL_OFFSET = (GAUGE + HEAD_WIDTH) / 2
TOR = DECK + 0.62
SLEEPER_PITCH = 0.65
PORTAL = -12.0
BRIDGE_END = 85.0
STILL_BORE_END = -69.0
BORE_END = STILL_BORE_END
BORE_X = 2.1
SPRING = 16.42
RADIUS = 5.78
TRAIN_FRONT = 32.0
CAR_LENGTH = 20.0
CAR_GAP = 0.6
CAR_WIDTH = 2.95
CAR_HEIGHT = 3.85
CAR_FRONTS = tuple(TRAIN_FRONT - (CAR_LENGTH + CAR_GAP) * index for index in range(4))
TRAVEL = 0.23
GANTRY_START = -7.0
GANTRY_PITCH = 25.0
CONTACT = TOR + 5.40
PANTO_Y = (16.0, -25.2)
SPAN_LAMPS = tuple((side, along) for side in (-1, 1) for along in ((-3.25, 21.75, 46.75, 71.75, 96.75) if side == -1 else (2, 26.47, 51.47, 76.47, 101.47)))
DECK_LAMPS = SPAN_LAMPS
EYE = (-10.45, 48.86, 17.62)
AIM = (0.0, 22.98, 16.99)
FOCAL = 50.0
MIRROR_PRINT = True
ALT_CAMERA = 'CAM_Citybound'
NEON_BLADES = (
    (1, 16.75, 11.90, 18.42, 1.57, 6.54, '東雲旅館', 'Neon rose', 'SHINONOME'),
    (1, 16.75, 7.41, 17.83, 1.21, 5.72, '珈琲店', 'Neon gold', 'KISSA'),
    (1, 16.75, 32.08, 16.02, 1.63, 7.13, '青山電気', 'Neon ice', 'A O Y A M A'),
    (-1, -13.72, 12.86, 14.97, 1.61, 6.20, '中央書店', 'Neon ice', 'C H U O'),
    (-1, -13.72, 34.83, 13.26, 1.97, 7.76, '三日月', 'Neon rose', 'MIKAZUKI'),
    (1, 16.75, 54.28, 18.26, 1.81, 8.33, '東都百貨店', 'Neon red', 'T O T O'),
    (-1, -13.72, 83.10, 16.74, 1.49, 6.82, '銀星写真', 'Neon gold', 'G I N S E I'),
)
SIGNALS = ((-3.09, 3.05, 'Green'), (7.23, 31.2, 'Signal amber'), (-3.09, 67.3, 'Green'))
STREET_LAMPS = tuple((side, along) for side in (-1, 1) for along in range(6 if side == -1 else 16,145,22))
TRAFFIC = ((-9.35, 3, 1), (-5.8, 11, 1), (-2.43, 17, 1), (7.23, 5, -1), (10.86, 23, -1),
           (-9.35, 28, 1), (-5.8, 34, 1), (-2.43, 41, 1), (7.23, 38, -1),(10.86, 46, -1),
           (-9.35, 53, 1), (-2.43, 63, 1), (7.23, 61, -1), (10.86, 76, -1),(-5.8, 92, 1), (7.23, 100, -1))


def contact_height(along):
    span = (along - GANTRY_START) / GANTRY_PITCH
    ratio = span - floor(span)
    return CONTACT - 0.048 * 4 * ratio * (1 - ratio)


def nose_at(frame):
    return TRAIN_FRONT + (frame - HERO_FRAME) * SPEED / FPS


def tunnel_lamps():
    return reversed(range(-16, int(BORE_END), -12))


def blend_path():
    if MULTICAM:
        return MULTICAM_BLEND_PATH
    return ANIMATION_BLEND_PATH if ANIMATED else OUTPUT_BLEND_PATH


def select_shot(animated, multicam=False):
    global ANIMATED, MULTICAM, SHOT_FRAMES, BORE_END, BRIDGE_END, DECK_LAMPS
    MULTICAM = multicam
    ANIMATED = animated or multicam
    SHOT_FRAMES = (30 if multicam else 8) * FPS
    BRIDGE_END = 182.0 if multicam else 85.0
    DECK_LAMPS = SPAN_LAMPS
    if multicam:
        DECK_LAMPS += tuple((side, start + step * GANTRY_PITCH) for side, start in ((-1, 121.75), (1, 126.47)) for step in range(3))
    BORE_END = STILL_BORE_END
    if ANIMATED:
        rear = nose_at(0) - (TRAIN_FRONT - CAR_FRONTS[-1]) - CAR_LENGTH
        while BORE_END > rear - 8:
            BORE_END -= 5 * SLEEPER_PITCH
