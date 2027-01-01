# Copyright © 2026 김진욱 (Jinuk Kim). All rights reserved.  

import ctypes
import math
import os
import random
import sys
import pygame

# Windows 고해상도(DPI) 배율로 인한 화면 잘림/확대 방지
if sys.platform.startswith("win"):
    try:
        ctypes.windll.user32.SetProcessDPIAware()
    except Exception:
        pass

# 초기화 및 어떤 모니터든 실행 시 전체 화면 꽉 채우기
pygame.init()
pygame.mouse.set_visible(False)

screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
WIDTH, HEIGHT = screen.get_size()
pygame.display.set_caption("kjw christmas ontology loading on")
clock = pygame.time.Clock()

# 모니터 비율(가로/세로 모두 고려)에 맞춘 자동 스케일 계산
UI_SCALE = min(WIDTH / 800.0, HEIGHT / 900.0)
if WIDTH > HEIGHT:
    UI_SCALE = HEIGHT / 900.0

# 3D 오브젝트(트리, 선물, 눈사람, 산타) 전체 배율
SCENE_SCALE = UI_SCALE * 1.18
CENTER_Y = int(HEIGHT * 0.485)

# 매트릭스 스타일 문자셋 (가타카나 + 숫자 + 영문자 + 기호)
KATAKANA_FULL = list(
    "アイウエオカキクケコサシスセソタチツテトナニヌネノハヒフヘホマミムメモヤユヨラリルレロワヲン"
    "ガギグゲゴザジズゼゾダヂヅデドバビブベボパピプペポ"
)
KATAKANA_HALF = list("ｱｲｳｴｵｶｷｸｹｺｻｼｽｾｿﾀﾁﾂﾃﾄﾅﾆﾇﾈﾉﾊﾋﾌﾍﾎﾏﾐﾑﾒﾓﾔﾕﾖﾗﾘﾙﾚﾛﾜﾝ")
DIGITS_CHARS = list("0123456789")
ENGLISH_CHARS = list("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz")
SYMBOL_CHARS = list(":.=*+-<>|/\\[]{}()#$%&@!?")

# 실제 OS 폰트 파일 탐색
def find_japanese_font_path():
    direct_paths = [
        r"C:\Windows\Fonts\msgothic.ttc",
        r"C:\Windows\Fonts\YuGothM.ttc",
        r"C:\Windows\Fonts\YuGothR.ttc",
        r"C:\Windows\Fonts\meiryo.ttc",
        r"C:\Windows\Fonts\msmincho.ttc",
        r"C:\Windows\Fonts\malgun.ttf",
        r"C:\Windows\Fonts\gulim.ttc",
        r"C:\Windows\Fontsatang.ttc",
        "/System/Library/Fonts/ヒラギノ角ゴシック W4.ttc",
        "/System/Library/Fonts/Hiragino Sans GB.ttc",
        "/System/Library/Fonts/AppleSDGothicNeo.ttc",
        "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
        "/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc",
        "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc",
    ]
    for path in direct_paths:
        if os.path.exists(path):
            return path

    for name in pygame.font.get_fonts():
        if any(k in name for k in ("gothic", "meiryo", "mincho", "yu", "noto", "hiragino", "malgun", "gulim", "nanum", "cjk", "jp")):
            matched = pygame.font.match_font(name)
            if matched and os.path.exists(matched):
                try:
                    test_f = pygame.font.Font(matched, 18)
                    m = test_f.metrics("アイウ")
                    if m and all(x is not None for x in m):
                        return matched
                except Exception:
                    continue
    return None

FONT_PATH = find_japanese_font_path()

def make_font(size):
    if FONT_PATH:
        f = pygame.font.Font(FONT_PATH, size)
    else:
        f = pygame.font.SysFont("malgungothic", size)
    f.set_bold(True)
    return f

title_font = make_font(max(20, int(42 * UI_SCALE)))
rain_font = make_font(max(13, int(16 * UI_SCALE)))

# 두부(□) 글리프 판별 함수
def filter_valid_chars(font_obj, chars):
    tofu_bytes = pygame.image.tostring(font_obj.render("￿", False, (255, 255, 255)), "RGB")
    valid = []
    for ch in chars:
        m = font_obj.metrics(ch)
        if not m or m[0] is None:
            continue
        surf = font_obj.render(ch, False, (255, 255, 255))
        if pygame.image.tostring(surf, "RGB") != tofu_bytes:
            valid.append(ch)
    return valid

valid_kata = filter_valid_chars(rain_font, KATAKANA_HALF + KATAKANA_FULL)
valid_digits = filter_valid_chars(rain_font, DIGITS_CHARS)
valid_english = filter_valid_chars(rain_font, ENGLISH_CHARS)
valid_symbols = filter_valid_chars(rain_font, SYMBOL_CHARS)

# 떨어지는 비와 눈에서 가타카나 + 숫자 + 영문자가 균형 있게 랜덤 출현하도록 그룹별 풀 구성
CHAR_GROUPS = [g for g in (valid_kata, valid_digits, valid_english, valid_symbols) if g]
if not CHAR_GROUPS:
    CHAR_GROUPS = [list("0123456789ABCDEF")]

def pick_random_matrix_char():
    # 가타카나(35%), 숫자(30%), 영문자(25%), 기호(10%) 비율로 고르게 랜덤 선택
    r = random.random()
    if r < 0.35 and valid_kata:
        return random.choice(valid_kata)
    elif r < 0.65 and valid_digits:
        return random.choice(valid_digits)
    elif r < 0.90 and valid_english:
        return random.choice(valid_english)
    elif valid_symbols:
        return random.choice(valid_symbols)
    return random.choice(random.choice(CHAR_GROUPS))

MATRIX_CHARS = valid_kata + valid_digits + valid_english + valid_symbols
if not MATRIX_CHARS:
    MATRIX_CHARS = list("0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ")

UNIQUE_CHARS = list(set(MATRIX_CHARS + ["0", "1", "*", "+", ">", "=", "Y", "|", "@", "-"]))

# ==========================================
# 성능 최적화: 텍스트 Surface 사전 캐싱(Pre-rendering)
# ==========================================
particle_fonts = {sz: make_font(sz) for sz in range(6, 72)}

RAIN_GRADIENT_LEVELS = 16
rain_head_cache = {
    ch: rain_font.render(ch, True, (200, 255, 215)).convert_alpha()
    for ch in UNIQUE_CHARS
}
rain_tail_cache = {}
for lvl in range(RAIN_GRADIENT_LEVELS):
    ratio = max(0.05, (lvl + 1) / RAIN_GRADIENT_LEVELS)
    col = (0, int(165 * (ratio ** 1.4)), int(45 * (ratio ** 1.4)))
    for ch in UNIQUE_CHARS:
        rain_tail_cache[(ch, lvl)] = rain_font.render(ch, True, col).convert_alpha()

particle_surf_cache = {}

def get_cached_particle_surf(font_px, char, color):
    q_color = (color[0] & 0xF0, color[1] & 0xF0, color[2] & 0xF0)
    key = (font_px, char, q_color)
    surf = particle_surf_cache.get(key)
    if surf is None:
        surf = particle_fonts[font_px].render(char, True, q_color).convert_alpha()
        particle_surf_cache[key] = surf
    return surf

# ==========================================
# 1. 배경 매트릭스 디지털 레인(Digital Rain) 설정
# ==========================================
COL_WIDTH = max(14, int(18 * UI_SCALE))
NUM_COLS = WIDTH // COL_WIDTH + 2
rain_drops = []

for col in range(NUM_COLS):
    rain_drops.append({
        "x": col * COL_WIDTH,
        "y": random.uniform(-HEIGHT, HEIGHT),
        "speed": random.uniform(5.0, 12.0) * UI_SCALE,
        "length": random.randint(14, 34),
        "chars": [pick_random_matrix_char() for _ in range(40)],
    })

# CRT 모니터 느낌의 수평 스캔라인 오버레이
scanline_surf = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
for y in range(0, HEIGHT, 3):
    pygame.draw.line(scanline_surf, (0, 12, 4, 75), (0, y), (WIDTH, y), 1)
scanline_surf = scanline_surf.convert_alpha()

# ==========================================
# 2. 3D 오브젝트 파티클 데이터 생성 (트리/선물/눈사람/산타 문자는 고정)
# ==========================================
tree_particles = []      # 회전하는 트리 + 나무 몸통
gift_particles = []      # 고정된 선물 상자
snowman_particles = []   # 고정된 눈사람들
sleigh_particles = []    # 공전하는 산타 썰매 + 루돌프
falling_gifts = []       # 떨어지는 선물 꾸러미

# (A) 3D 트리 나뭇잎 & 오너먼트 (문자 고정)
num_particles = 1250
for i in range(num_particles):
    progress = i / num_particles
    y = -280 + progress * 540
    radius = progress * 220
    angle = progress * 35 * math.pi

    r_offset = radius + random.uniform(-12, 12)
    x = r_offset * math.cos(angle)
    z = r_offset * math.sin(angle)

    if random.random() < 0.14:
        color = (180, 255, 195)
        size = random.uniform(3.2, 4.4)
        is_glow = True
    else:
        g_val = random.randint(140, 255)
        color = (10, g_val, int(g_val * 0.35))
        size = random.uniform(1.8, 2.8)
        is_glow = False

    char = pick_random_matrix_char()
    tree_particles.append((x, y, z, color, size, random.uniform(0, math.pi * 2), is_glow, char))

# (B) 가운데 나무 몸통(Trunk)
for _ in range(300):
    ty = random.uniform(255, 345)
    t_angle = random.uniform(0, 2 * math.pi)
    t_radius = random.uniform(24, 34)
    tx = t_radius * math.cos(t_angle)
    tz = t_radius * math.sin(t_angle)
    t_color = (10, random.randint(85, 130), random.randint(35, 60))
    tree_particles.append((tx, ty, tz, t_color, random.uniform(2.0, 2.8), 0, False, random.choice(["0", "1"])))

# (C) 주변 선물 상자 생성 함수
def create_gift_box(cx, cz, width, height, depth, box_color, ribbon_color, yaw_deg=0):
    yaw = math.radians(yaw_deg)
    cos_y, sin_y = math.cos(yaw), math.sin(yaw)
    base_y = 345

    for _ in range(280):
        face = random.randint(0, 5)
        u = random.uniform(-0.5, 0.5)
        v = random.uniform(-0.5, 0.5)

        if face == 0:    lx, ly, lz = u * width, -height, v * depth
        elif face == 1:  lx, ly, lz = u * width, 0, v * depth
        elif face == 2:  lx, ly, lz = u * width, (v - 0.5) * height, depth / 2
        elif face == 3:  lx, ly, lz = u * width, (v - 0.5) * height, -depth / 2
        elif face == 4:  lx, ly, lz = width / 2, (v - 0.5) * height, u * depth
        else:            lx, ly, lz = -width / 2, (v - 0.5) * height, u * depth

        is_ribbon = False
        if face in (0, 1) and (abs(lx) < width * 0.14 or abs(lz) < depth * 0.14):
            is_ribbon = True
        elif face in (2, 3) and abs(lx) < width * 0.14:
            is_ribbon = True
        elif face in (4, 5) and abs(lz) < depth * 0.14:
            is_ribbon = True

        rx = lx * cos_y - lz * sin_y + cx
        rz = lx * sin_y + lz * cos_y + cz
        ry = base_y + ly

        color = ribbon_color if is_ribbon else box_color
        char = pick_random_matrix_char()
        gift_particles.append((rx, ry, rz, color, 2.4 if is_ribbon else 1.9, random.uniform(0, 6.28), is_ribbon, char))

create_gift_box(-135, 95,  68, 55, 68, (15, 175, 65),  (195, 255, 210), 25)
create_gift_box(135,  85,  78, 46, 62, (10, 150, 85),  (170, 255, 190), -20)
create_gift_box(-85, -85,  58, 68, 58, (20, 140, 55),  (210, 255, 215), 35)
create_gift_box(95,  -75,  62, 52, 62, (15, 190, 75),  (220, 255, 220), -30)

# (D) 3D 홀로그램 눈사람 생성 함수
def create_snowman(cx, cz, scale_factor=1.0, scarf_color=(180, 255, 195), yaw_deg=-25):
    yaw = math.radians(yaw_deg)
    cos_y, sin_y = math.cos(yaw), math.sin(yaw)
    base_y = 345

    def add_pt(lx, ly, lz, color, size, glow=False, char=None):
        sx_l = lx * scale_factor
        sy_l = ly * scale_factor
        sz_l = lz * scale_factor
        rx = sx_l * cos_y - sz_l * sin_y + cx
        rz = sx_l * sin_y + sz_l * cos_y + cz
        ry = base_y + sy_l
        p_size = max(1.5, size * (0.7 + 0.3 * scale_factor))
        c_char = char if char else pick_random_matrix_char()
        snowman_particles.append((rx, ry, rz, color, p_size, random.uniform(0, 6.28), glow, c_char))

    pt_scale = max(0.55, scale_factor)
    tiers = [
        (-36, 38, int(210 * pt_scale)),
        (-86, 28, int(160 * pt_scale)),
        (-125, 20, int(120 * pt_scale)),
    ]
    for cy, radius, count in tiers:
        for _ in range(count):
            theta = random.uniform(0, 2 * math.pi)
            phi = random.uniform(0, math.pi)
            r = radius * random.uniform(0.92, 1.02)
            lx = r * math.sin(phi) * math.cos(theta)
            ly = cy + r * math.cos(phi)
            lz = r * math.sin(phi) * math.sin(theta)
            c = (random.randint(70, 130), 255, random.randint(110, 170))
            add_pt(lx, ly, lz, c, random.uniform(2.0, 2.7), False)

    for _ in range(int(75 * pt_scale)):
        theta = random.uniform(0, 2 * math.pi)
        r = random.uniform(21, 25)
        add_pt(r * math.cos(theta), -106 + random.uniform(-3, 3), r * math.sin(theta), scarf_color, 2.5, True)
    for i in range(int(18 * pt_scale)):
        add_pt(14 + random.uniform(-2, 2), -104 + i * 1.1, 18 + random.uniform(-2, 2), scarf_color, 2.4, True)

    for _ in range(int(55 * pt_scale)):
        theta = random.uniform(0, 2 * math.pi)
        r = random.uniform(14, 27)
        add_pt(r * math.cos(theta), -143, r * math.sin(theta), (15, 120, 45), 2.2, False, "0")
    for _ in range(int(65 * pt_scale)):
        theta = random.uniform(0, 2 * math.pi)
        h = random.uniform(0, 22)
        add_pt(15 * math.cos(theta), -143 - h, 15 * math.sin(theta), (15, 120, 45), 2.2, False, "1")

    for i in range(14):
        t = i / 14
        add_pt(0, -125, 19 + t * 16, (210, 255, 140), 2.8 * (1 - t * 0.5), True, ">")

    add_pt(-7, -131, 18.5, (235, 255, 235), 3.2, True, "0")
    add_pt(7, -131, 18.5, (235, 255, 235), 3.2, True, "0")
    for by in (-94, -82, -70):
        add_pt(0, by, 27.5, (220, 255, 220), 2.8, True, "1")

    for i in range(16):
        t = i / 16
        add_pt(-25 - t * 26, -90 - t * 14, 0, (25, 165, 65), 2.1, False, "-")
        add_pt(25 + t * 26, -90 - t * 14, 0, (25, 165, 65), 2.1, False, "-")

create_snowman(285,  45,  scale_factor=1.15, scarf_color=(200, 255, 210), yaw_deg=-35)
create_snowman(235, 125,  scale_factor=0.65, scarf_color=(150, 255, 180), yaw_deg=-20)
create_snowman(-280, 55,  scale_factor=0.95, scarf_color=(200, 255, 210), yaw_deg=35)
create_snowman(-235, 135, scale_factor=0.58, scarf_color=(150, 255, 180), yaw_deg=25)

# (E) 산타 썰매 & 루돌프 사이버 편대
def build_santa_sleigh_and_reindeer():
    for _ in range(160):
        lx = random.uniform(-115, -68)
        lz = random.uniform(-16, 16)
        if random.random() < 0.45:
            ly = 8
        else:
            lz = random.choice([-16, 16])
            ly = random.uniform(-10, 8)
            if lx < -105:
                ly -= 6
        sleigh_particles.append((lx, ly, lz, (25, 225, 85), 2.2, random.uniform(0, 6.28), True, 0, pick_random_matrix_char()))

    for side in (-14, 14):
        for i in range(32):
            t = i / 31
            lx = -118 + t * 58
            ly = 15 - (8 if t > 0.82 else 0)
            sleigh_particles.append((lx, ly, side, (195, 255, 205), 2.3, 0, True, 0, "="))

    for _ in range(55):
        theta = random.uniform(0, 2 * math.pi)
        phi = random.uniform(0, math.pi)
        r = random.uniform(0, 12)
        sleigh_particles.append((
            -102 + r * math.sin(phi) * math.cos(theta),
            -6 + r * math.cos(phi),
            r * math.sin(phi) * math.sin(theta),
            (15, 170, 60), 2.2, 0, False, 0, random.choice(["0", "1"])
        ))

    for _ in range(65):
        theta = random.uniform(0, 2 * math.pi)
        ly = random.uniform(-18, 2)
        r = 10 * (1 - (-ly) / 28)
        sleigh_particles.append((-82 + r * math.cos(theta), ly, r * math.sin(theta), (80, 255, 120), 2.4, 0, True, 0, pick_random_matrix_char()))
    for _ in range(30):
        theta = random.uniform(0, 2 * math.pi)
        phi = random.uniform(0, math.pi)
        r = 6.5
        sleigh_particles.append((
            -82 + r * math.sin(phi) * math.cos(theta),
            -23 + r * math.cos(phi),
            r * math.sin(phi) * math.sin(theta),
            (180, 255, 195), 2.2, 0, False, 0, "0"
        ))
    for _ in range(25):
        sleigh_particles.append((
            -76 + random.uniform(-2, 3),
            -20 + random.uniform(0, 8),
            random.uniform(-5, 5),
            (225, 255, 230), 2.3, 0, True, 0, "1"
        ))
    sleigh_particles.append((-87, -33, 0, (240, 255, 240), 3.4, 0, True, 0, "*"))

    reindeer_configs = [
        (-25, -11, False, 0.0),
        (-25,  11, False, 1.5),
        (22,  -11, False, 3.0),
        (22,   11, False, 4.5),
        (68,    0, True,  0.8),
    ]

    for rx_base, rz_base, is_rudolph, phase_off in reindeer_configs:
        fur_color = (65, 245, 110) if is_rudolph else (25, 195, 75)
        for _ in range(48):
            lx = rx_base + random.uniform(-12, 12)
            ly = random.uniform(-4, 4)
            lz = rz_base + random.uniform(-4.5, 4.5)
            sleigh_particles.append((lx, ly, lz, fur_color, 2.0, phase_off, False, 1, pick_random_matrix_char()))
        for _ in range(22):
            t = random.uniform(0, 1)
            lx = rx_base + 11 + t * 6
            ly = -3 - t * 10
            lz = rz_base + random.uniform(-3, 3)
            sleigh_particles.append((lx, ly, lz, fur_color, 2.0, phase_off, False, 1, "1"))
        for side in (-2.5, 2.5):
            for h in range(4):
                sleigh_particles.append((rx_base + 14 - h * 0.6, -15 - h * 2.2, rz_base + side, (175, 255, 190), 1.9, phase_off, False, 1, "Y"))
        for lx_off in (-8, 8):
            for lz_off in (-3, 3):
                for d in range(4):
                    sleigh_particles.append((rx_base + lx_off, 4 + d * 2.5, rz_base + lz_off, (20, 155, 55), 1.8, phase_off + lx_off, False, 2, "|"))
        if is_rudolph:
            sleigh_particles.append((rx_base + 20, -12, rz_base, (235, 255, 235), 4.2, 0, True, 1, "@"))

    for i in range(40):
        t = i / 39
        lx = -75 + t * 155
        ly = -6 + math.sin(t * math.pi) * 4
        for side in (-8, 8):
            sleigh_particles.append((lx, ly, side * (1 - t * 0.7), (150, 255, 175), 1.5, 0, True, 0, "-"))

build_santa_sleigh_and_reindeer()

# (F) 떨어지는 3D 데이터 패킷(선물 꾸러미) 생성
GIFT_PALETTES = [
    ((15, 185, 65),  (210, 255, 220)),
    ((20, 220, 95),  (235, 255, 235)),
    ((10, 155, 55),  (180, 255, 195)),
]

def spawn_falling_gift(wx, wy, wz):
    box_color, ribbon_color = random.choice(GIFT_PALETTES)
    size = random.uniform(18, 25)
    half = size / 2
    local_pts = []

    for _ in range(80):
        face = random.randint(0, 5)
        u = random.uniform(-half, half)
        v = random.uniform(-half, half)
        if face == 0:    lx, ly, lz = u, -half, v
        elif face == 1:  lx, ly, lz = u, half, v
        elif face == 2:  lx, ly, lz = u, v, half
        elif face == 3:  lx, ly, lz = u, v, -half
        elif face == 4:  lx, ly, lz = half, v, u
        else:            lx, ly, lz = -half, v, u

        is_ribbon = False
        band = half * 0.28
        if face in (0, 1) and (abs(lx) < band or abs(lz) < band):
            is_ribbon = True
        elif face in (2, 3) and (abs(lx) < band or abs(ly) < band):
            is_ribbon = True
        elif face in (4, 5) and (abs(lz) < band or abs(ly) < band):
            is_ribbon = True

        c = ribbon_color if is_ribbon else box_color
        local_pts.append((lx, ly, lz, c, 2.3 if is_ribbon else 1.8, is_ribbon, random.choice(["0", "1"])))

    falling_gifts.append({
        "x": wx,
        "y": wy,
        "z": wz,
        "vy": random.uniform(1.6, 2.3),
        "vx": random.uniform(-0.35, 0.35),
        "vz": random.uniform(-0.35, 0.35),
        "rot_y": random.uniform(0, math.pi * 2),
        "rot_x": random.uniform(0, math.pi * 2),
        "vrot_y": random.uniform(-0.04, 0.04),
        "vrot_x": random.uniform(-0.03, 0.03),
        "landed": False,
        "life": 420,
        "pts": local_pts,
        "half": half,
    })

# (G) 꼭대기 별 (코어 데이터 노드 - 문자 고정)
star_particles = []
for _ in range(95):
    theta = random.uniform(0, 2 * math.pi)
    phi = random.uniform(0, math.pi)
    r = random.uniform(0, 18)
    sx = r * math.sin(phi) * math.cos(theta)
    sy = -305 + r * math.cos(phi)
    sz = r * math.sin(phi) * math.sin(theta)
    star_particles.append((sx, sy, sz, random.choice(["0", "1", "*"])))

# (H) 3D 전경 디지털 눈(Code Snow) 파티클 - 떨어지면서 가타카나+숫자+영문자가 랜덤 변경
aspect_ratio = WIDTH / HEIGHT
snow_spread_x = int(500 * max(1.0, aspect_ratio / (800 / 900)))
snow_count = int(200 * max(1.0, aspect_ratio / (800 / 900)))
snow_particles = []

for _ in range(snow_count):
    sx = random.uniform(-snow_spread_x, snow_spread_x)
    sy = random.uniform(-500, 500)
    sz = random.uniform(-350, 450)
    speed = random.uniform(1.8, 4.2)
    sway_phase = random.uniform(0, math.pi * 2)
    size = random.uniform(2.0, 3.6)
    snow_particles.append([sx, sy, sz, speed, sway_phase, size, pick_random_matrix_char()])

# 3D 좌표를 화면 2D 좌표로 투영하는 헬퍼 함수
def project_3d(wx, wy, wz, fov):
    scale = (fov / (fov + wz + 430)) * SCENE_SCALE
    sx = int(WIDTH / 2 + wx * scale)
    sy = int(CENTER_Y + wy * scale)
    return sx, sy, scale

# 매트릭스 잔상 효과를 위한 어두운 반투명 레이어
fade_surf = pygame.Surface((WIDTH, HEIGHT))
fade_surf.set_alpha(85)
fade_surf.fill((0, 6, 2))

# ==========================================
# 3. 메인 렌더링 루프
# ==========================================
rotation_angle = 0
sleigh_orbit_angle = 0
last_drop_ms = 0
running = True

while running:
    clock.tick(60)
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                running = False

    screen.blit(fade_surf, (0, 0))
    now_ms = pygame.time.get_ticks()

    # [1단계] 배경 매트릭스 코드 비(Digital Rain) 렌더링 - 가타카나+숫자+영문 랜덤 변환
    step_y = max(14, int(17 * UI_SCALE))
    for drop in rain_drops:
        drop["y"] += drop["speed"]
        drop_len = drop["length"]
        if drop["y"] - drop_len * step_y > HEIGHT:
            drop["y"] = random.uniform(-220, -20)
            drop["speed"] = random.uniform(5.0, 12.0) * UI_SCALE
            drop["length"] = random.randint(14, 34)
            drop_len = drop["length"]

        chars = drop["chars"]
        for _ in range(6):
            chars[random.randint(0, 39)] = pick_random_matrix_char()

        head_y = int(drop["y"])
        dx = drop["x"]
        for i in range(drop_len):
            cy = head_y - i * step_y
            if -step_y <= cy <= HEIGHT:
                if i == 0:
                    surf = rain_head_cache[pick_random_matrix_char()]
                else:
                    ch = chars[i % 40]
                    lvl = int((1.0 - (i / drop_len)) * (RAIN_GRADIENT_LEVELS - 1))
                    surf = rain_tail_cache[(ch, max(0, lvl))]
                screen.blit(surf, (dx, cy))

    rotation_angle += 0.022
    sleigh_orbit_angle += 0.018
    cos_a = math.cos(rotation_angle)
    sin_a = math.sin(rotation_angle)
    fov = 650

    render_list = []

    # (A) 트리 + 나무 몸통 투영 (글자 고정)
    for x, y, z, color, size, phase, is_glow, char in tree_particles:
        rx = x * cos_a - z * sin_a
        rz = x * sin_a + z * cos_a
        sx, sy, scale = project_3d(rx, y, rz, fov)

        if is_glow:
            twinkle = 0.72 + 0.28 * math.sin(now_ms * 0.01 + phase)
            c = (int(color[0] * twinkle), 255, int(color[2] * twinkle))
        else:
            c = color

        render_list.append((rz, sx, sy, c, size * scale, is_glow, char))

    # (B) 선물 상자 + 눈사람 투영 (글자 고정)
    for x, y, z, color, size, phase, is_glow, char in (gift_particles + snowman_particles):
        sx, sy, scale = project_3d(x, y, z, fov)
        if is_glow:
            twinkle = 0.78 + 0.22 * math.sin(now_ms * 0.01 + phase)
            c = (int(color[0] * twinkle), 255, int(color[2] * twinkle))
        else:
            c = color
        render_list.append((z, sx, sy, c, size * scale, is_glow, char))

    # (C) 산타 썰매 & 루돌프 투영 (글자 고정)
    orbit_rx = 300
    orbit_rz = 235
    cx_sleigh = orbit_rx * math.cos(sleigh_orbit_angle)
    cz_sleigh = orbit_rz * math.sin(sleigh_orbit_angle)
    cy_sleigh = -145 + math.sin(sleigh_orbit_angle * 2) * 28

    dx_dir = -orbit_rx * math.sin(sleigh_orbit_angle)
    dz_dir = orbit_rz * math.cos(sleigh_orbit_angle)
    heading = math.atan2(dz_dir, dx_dir)
    cos_h = math.cos(heading)
    sin_h = math.sin(heading)

    if now_ms - last_drop_ms > 1300 and len(falling_gifts) < 10:
        last_drop_ms = now_ms
        sack_x = cx_sleigh + (-100 * cos_h)
        sack_z = cz_sleigh + (-100 * sin_h)
        sack_y = cy_sleigh + 8
        spawn_falling_gift(sack_x, sack_y, sack_z)

    for lx, ly, lz, color, size, phase, is_glow, anim_type, char in sleigh_particles:
        anim_x = lx
        anim_y = ly
        if anim_type == 1:
            anim_y += math.sin(now_ms * 0.012 + phase) * 2.5
        elif anim_type == 2:
            anim_x += math.sin(now_ms * 0.018 + phase) * 3.5
            anim_y += math.cos(now_ms * 0.018 + phase) * 1.5

        wx = cx_sleigh + (anim_x * cos_h - lz * sin_h)
        wz = cz_sleigh + (anim_x * sin_h + lz * cos_h)
        wy = cy_sleigh + anim_y

        sx, sy, scale = project_3d(wx, wy, wz, fov)
        if is_glow:
            twinkle = 0.8 + 0.2 * math.sin(now_ms * 0.01 + phase)
            c = (int(color[0] * twinkle), 255, int(color[2] * twinkle))
        else:
            c = color
        render_list.append((wz, sx, sy, c, size * scale, is_glow, char))

    # (D) 떨어지는 선물 꾸러미 업데이트 및 투영 (글자 고정)
    active_gifts = []
    for g in falling_gifts:
        if not g["landed"]:
            g["x"] += g["vx"]
            g["y"] += g["vy"]
            g["z"] += g["vz"]
            g["vy"] += 0.035
            g["rot_y"] += g["vrot_y"]
            g["rot_x"] += g["vrot_x"]

            if g["y"] + g["half"] >= 345:
                g["y"] = 345 - g["half"]
                g["landed"] = True
                g["rot_x"] = 0.0
        else:
            g["life"] -= 1

        if g["life"] <= 0:
            continue
        active_gifts.append(g)

        fade_ratio = min(1.0, g["life"] / 60.0)
        cy_rot, sy_rot = math.cos(g["rot_y"]), math.sin(g["rot_y"])
        cx_rot, sx_rot = math.cos(g["rot_x"]), math.sin(g["rot_x"])

        for lx, ly, lz, color, size, is_glow, char in g["pts"]:
            y1 = ly * cx_rot - lz * sx_rot
            z1 = ly * sx_rot + lz * cx_rot
            x2 = lx * cy_rot - z1 * sy_rot
            z2 = lx * sy_rot + z1 * cy_rot

            wx = g["x"] + x2
            wy = g["y"] + y1
            wz = g["z"] + z2

            sx, sy, scale = project_3d(wx, wy, wz, fov)
            c = (int(color[0] * fade_ratio), int(color[1] * fade_ratio), int(color[2] * fade_ratio))
            render_list.append((wz, sx, sy, c, size * scale, is_glow, char))

    falling_gifts = active_gifts

    # (E) 3D 전경 디지털 눈(Code Snow) 투영 - 떨어지는 눈만 가타카나+숫자+영문자 랜덤 변경
    ticks = now_ms * 0.002
    for snow in snow_particles:
        snow[1] += snow[3]
        snow[0] += math.sin(ticks + snow[4]) * 0.35
        if random.random() < 0.65:
            snow[6] = pick_random_matrix_char()

        if snow[1] > 450:
            snow[1] = -500
            snow[0] = random.uniform(-snow_spread_x, snow_spread_x)
            snow[2] = random.uniform(-350, 450)

        sx, sy, scale = project_3d(snow[0], snow[1], snow[2], fov)
        brightness = max(110, min(255, int(235 * (scale / SCENE_SCALE))))
        snow_color = (int(brightness * 0.35), brightness, int(brightness * 0.5))
        render_list.append((snow[2], sx, sy, snow_color, snow[5] * scale, False, snow[6]))

    # [2단계] 깊이(Z축) 정렬 후 캐싱된 Surface로 초고속 렌더링
    render_list.sort(key=lambda item: item[0], reverse=True)

    for rz, sx, sy, c, s, is_glow, char in render_list:
        if 0 <= sx < WIDTH and 0 <= sy < HEIGHT:
            font_px = max(6, min(71, int(s * 4.5)))
            half_px = font_px >> 1

            if is_glow and font_px >= 11:
                glow_c = (c[0] // 3, c[1] // 2, c[2] // 3)
                g_surf = get_cached_particle_surf(font_px, char, glow_c)
                screen.blit(g_surf, (sx - half_px + 1, sy - half_px + 1))

            txt_surf = get_cached_particle_surf(font_px, char, c)
            screen.blit(txt_surf, (sx - half_px, sy - half_px))

    # [3단계] 꼭대기 별 (코어 데이터 노드 - 문자 고정)
    for sx_3d, sy_3d, sz_3d, char in star_particles:
        rx = sx_3d * cos_a - sz_3d * sin_a
        rz = sx_3d * sin_a + sz_3d * cos_a
        px, py, scale = project_3d(rx, sy_3d, rz, fov)
        font_px = max(7, min(71, int(13 * scale)))
        half_px = font_px >> 1
        star_surf = get_cached_particle_surf(font_px, char, (220, 255, 225))
        screen.blit(star_surf, (px - half_px, py - half_px))

    # [4단계] CRT 스캔라인 오버레이
    screen.blit(scanline_surf, (0, 0))

    # [5단계] 하단 매트릭스 네온 텍스트
    text_str = "> kjw christmas ontology loading on"
    pulse = 0.82 + 0.18 * math.sin(now_ms * 0.006)

    main_color = (int(190 * pulse), int(255 * pulse), int(205 * pulse))
    glow_color = (0, int(150 * pulse), int(45 * pulse))

    glow_surf = title_font.render(text_str, True, glow_color)
    main_surf = title_font.render(text_str, True, main_color)
    text_rect = main_surf.get_rect(center=(WIDTH // 2, HEIGHT - int(45 * UI_SCALE)))

    for dx, dy in [(-2, 0), (2, 0), (0, -2), (0, 2), (-2, -2), (2, 2), (-2, 2), (2, -2)]:
        screen.blit(glow_surf, text_rect.move(dx, dy))
    screen.blit(main_surf, text_rect)

    pygame.display.flip()

pygame.quit()
