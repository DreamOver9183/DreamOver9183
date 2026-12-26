"""Generate a 40-frame pure-CSS ASCII SVG animation of Taipei 101 New Year 2027 fireworks."""

from __future__ import annotations

import html
import math
import random
from pathlib import Path

W = 84
H = 32
CX = 42
NUM_FRAMES = 40
FRAME_DUR = 0.20
TOTAL_DUR = NUM_FRAMES * FRAME_DUR  # 8.0s

FONT_SIZE = 13
TEXT_X = 26
TEXT_Y0 = 54.0
LINE_H = 15.5

SVG_W = 720
SVG_H = 560

# CSS color classes (pure dark-sky terminal palette, high contrast on #070b14-#10192d)
PALETTE = {
    "tw": "#6e9bd1",    # tower steel blue
    "tw_hi": "#9ecbff", # tower bright edges
    "win": "#7dd3fc",   # lit cyan windows
    "win_g": "#fde047", # lit gold / firing segment windows
    "win_w": "#ffffff", # white-hot flash
    "sky": "#484f58",   # dim skyline
    "sky_w": "#30363d", # darker skyline fill
    "star": "#cbd5e1",  # soft white star
    "star_d": "#64748b",# dim star
    "gold": "#fde047",  # primary gold
    "gold_d": "#ca8a04",# dim gold ember
    "crim": "#fb7185",  # crimson / rose
    "crim_d": "#be123c",# dim crimson
    "cyan": "#22d3ee",  # bright cyan
    "cyan_d": "#0e7490",# dim cyan
    "mag": "#e879f9",   # magenta
    "mag_d": "#a21caf", # dim magenta
    "emr": "#4ade80",   # emerald
    "emr_d": "#15803d", # dim emerald
    "org": "#fb923c",   # coral-orange
    "org_d": "#c2410c", # dim orange
    "wht": "#f8fafc",   # crisp white flash/text
    "grd": "#475569",   # horizon line
    "ftr": "#8b949e",   # footer text
    "ftr_a": "#fde047", # footer accent
}

# 8 bamboo segments (1 = bottom at rows 25-26, 8 = top at rows 11-12)
SEG_COLORS = [
    ("gold", "org", "gold_d"),   # Seg 1: Gold
    ("crim", "wht", "crim_d"),   # Seg 2: Crimson
    ("cyan", "wht", "cyan_d"),   # Seg 3: Cyan
    ("gold", "win_g", "gold_d"), # Seg 4: Warm Gold
    ("mag", "cyan", "mag_d"),    # Seg 5: Magenta
    ("emr", "gold", "emr_d"),    # Seg 6: Emerald
    ("org", "gold", "org_d"),    # Seg 7: Coral-Orange
    ("gold", "wht", "gold_d"),   # Seg 8: Royal Gold
]

SPIRE_LINES = [
    (6, "|"),
    (7, "/|\\"),
    (8, "/|#|\x5c"),
    (9, "_|===|_"),
    (10, "|::|::|"),
]

BASE_LINES = [
    (27, "/[==|||==]\\"),
    (28, "/[===|||===]\\"),
    (29, "/[====|||====]\\"),
]


def new_grid() -> tuple[list[list[str]], list[list[str]]]:
    chars = [[" "] * W for _ in range(H)]
    cols = [[""] * W for _ in range(H)]
    return chars, cols


def put(chars: list[list[str]], cols: list[list[str]], r: int, c: int, ch: str, cls: str) -> None:
    if 0 <= r < H - 2 and 0 <= c < W:
        chars[r][c] = ch
        cols[r][c] = cls


def put_raw(chars: list[list[str]], cols: list[list[str]], r: int, c: int, text: str, cls: str) -> None:
    if 0 <= r < H:
        for i, ch in enumerate(text):
            cc = c + i
            if 0 <= cc < W:
                chars[r][cc] = ch
                cols[r][cc] = cls


def put_centered(
    chars: list[list[str]],
    cols: list[list[str]],
    r: int,
    text: str,
    cls: str,
    allow_footer: bool = False,
) -> None:
    start = CX - len(text) // 2
    if allow_footer:
        put_raw(chars, cols, r, start, text, cls)
    else:
        for i, ch in enumerate(text):
            put(chars, cols, r, start + i, ch, cls)


def draw_skyline(chars: list[list[str]], cols: list[list[str]]) -> None:
    left_buildings = [
        (2, 5, 27),
        (5, 8, 25),
        (8, 12, 26),
        (12, 16, 28),
    ]
    right_buildings = [
        (68, 72, 27),
        (72, 76, 24),
        (76, 79, 26),
        (79, 82, 28),
    ]
    for c0, c1, top_r in left_buildings + right_buildings:
        for r in range(top_r, 30):
            for c in range(c0, c1):
                if r == top_r:
                    put(chars, cols, r, c, "_", "sky")
                elif c == c0 or c == c1 - 1:
                    put(chars, cols, r, c, "|", "sky")
                elif (r + c) % 2 == 0 and r > top_r:
                    put(chars, cols, r, c, ".", "sky_w")
                else:
                    put(chars, cols, r, c, " ", "sky_w")


def draw_stars(
    chars: list[list[str]],
    cols: list[list[str]],
    frame: int,
    stars: list[tuple[int, int, int, str]],
) -> None:
    for r, c, phase, ch in stars:
        t = (frame + phase) % 10
        if t == 0:
            put(chars, cols, r, c, "*" if ch == "+" else "+", "star")
        elif t in (1, 2, 3, 4, 5):
            put(chars, cols, r, c, ch, "star_d")
        elif t in (6, 7):
            put(chars, cols, r, c, ".", "star_d")


def draw_tower(
    chars: list[list[str]],
    cols: list[list[str]],
    firing_ages: dict[int, int],
    spine_pulse_row: int | None,
    spire_lit: bool,
) -> None:
    # Spire & observatory
    for r, text in SPIRE_LINES:
        c0 = CX - len(text) // 2
        for i, ch in enumerate(text):
            c = c0 + i
            if spire_lit:
                cls = "win_w" if ch in ("|", "#") else "win_g"
            elif spine_pulse_row is not None and abs(r - spine_pulse_row) <= 1 and ch in ("|", "#"):
                cls = "win_g"
            elif ch == ":":
                cls = "win"
            elif ch == "#":
                cls = "win_g"
            else:
                cls = "tw_hi"
            put(chars, cols, r, c, ch, cls)

    # 8 inverted-trapezoid bamboo segments (1=bottom, 8=top)
    for s in range(1, 9):
        top_r = 27 - 2 * s
        bot_r = 28 - 2 * s
        top_txt = "\\=[::|||::]=/"
        bot_txt = "\\|::|||::|/"
        age = firing_ages.get(s)

        for r, text in ((top_r, top_txt), (bot_r, bot_txt)):
            c0 = CX - len(text) // 2
            for i, ch in enumerate(text):
                c = c0 + i
                is_eave = i in (0, 1, len(text) - 2, len(text) - 1)
                is_spine = ch == "|" and abs(c - CX) <= 1
                if age == 0:
                    cls = "win_w" if is_eave else "win_g"
                elif age == 1:
                    cls = "win_g" if (is_eave or ch in (":", "=")) else "tw_hi"
                elif spine_pulse_row is not None and abs(r - spine_pulse_row) <= 1 and is_spine:
                    cls = "win_g"
                elif ch == ":":
                    cls = "win"
                elif is_spine:
                    cls = "tw_hi"
                else:
                    cls = "tw"
                put(chars, cols, r, c, ch, cls)

    # Flared pedestal base
    for r, text in BASE_LINES:
        c0 = CX - len(text) // 2
        for i, ch in enumerate(text):
            c = c0 + i
            if spine_pulse_row is not None and abs(r - spine_pulse_row) <= 1 and ch == "|":
                cls = "win_g"
            elif ch == "=":
                cls = "win"
            else:
                cls = "tw"
            put(chars, cols, r, c, ch, cls)


def draw_segment_firework(
    chars: list[list[str]],
    cols: list[list[str]],
    seg: int,
    age: int,
    seed: int,
    intense: bool = False,
) -> None:
    if age < 0 or age > 4:
        return
    rng = random.Random(seed)
    top_r = 27 - 2 * seg
    bot_r = 28 - 2 * seg
    primary, secondary, dim = SEG_COLORS[seg - 1]
    left_eave = CX - 7   # col 35
    right_eave = CX + 7  # col 49

    if age == 0:
        # Bright muzzle flash right at both eaves
        for side, start_c in ((-1, left_eave), (1, right_eave)):
            flash = "<<<*" if side == -1 else "*>>>"
            for i, ch in enumerate(flash):
                c = start_c - i if side == -1 else start_c + i
                cls = "win_w" if i == 0 else primary
                put(chars, cols, top_r, c, ch, cls)
            put(chars, cols, bot_r, start_c + side, "*" if side == 1 else "*", secondary)
            put(chars, cols, top_r - 1, start_c + side * 2, "/" if side == 1 else "\\", "win_w")
            put(chars, cols, bot_r + 1, start_c + side * 2, "\\" if side == 1 else "/", primary)

    elif age == 1:
        # High-speed outward jets fanning slightly up/down
        reach = 15 if intense else 13
        for side, start_c in ((-1, left_eave), (1, right_eave)):
            for d in range(0, reach):
                c = start_c + side * d
                if d < 3:
                    ch, cls = "=", "win_w"
                elif d < 7:
                    ch, cls = "-" if d % 2 == 0 else "=", secondary
                elif d < reach - 2:
                    ch, cls = "~" if d % 2 == 0 else "-", primary
                else:
                    ch, cls = "*", "win_w"
                put(chars, cols, top_r, c, ch, cls)
                if d >= 2 and d % 2 == 0:
                    up_ch = "/" if side == 1 else "\\"
                    dn_ch = "\\" if side == 1 else "/"
                    if d <= 9:
                        put(chars, cols, top_r - 1, c, up_ch if d < 6 else "*", primary)
                        put(chars, cols, bot_r, c, dn_ch if d < 6 else "+", secondary)
                    else:
                        put(chars, cols, top_r - 2 if rng.random() > 0.45 else top_r - 1, c, "*", primary)
                        put(chars, cols, bot_r + 1, c, "+", dim)
            # Extra tail sparkles
            for _ in range(5):
                d = rng.randint(4, reach + 1)
                dr = rng.choice([-2, -1, 0, 1])
                put(chars, cols, top_r + dr, start_c + side * d, rng.choice([".", "*", "+"]), secondary)

    elif age == 2:
        # Full wide blooming plume
        max_d = 24 if intense else 21
        for side, start_c in ((-1, left_eave), (1, right_eave)):
            for d in range(2, max_d):
                c = start_c + side * d
                if d < 8:
                    if rng.random() < 0.7:
                        put(chars, cols, top_r, c, rng.choice(["~", "-", "."]), dim)
                    if rng.random() < 0.45:
                        put(chars, cols, top_r - 1, c, rng.choice(["+", "."]), primary)
                elif d < 16:
                    for dr in (-2, -1, 0, 1):
                        if rng.random() < (0.85 if dr in (-1, 0) else 0.55):
                            ch = rng.choice(["*", "+", "~", "o", "."])
                            cls = primary if rng.random() < 0.65 else secondary
                            put(chars, cols, top_r + dr, c, ch, cls)
                else:
                    for dr in (-2, -1, 0, 1, 2):
                        if rng.random() < 0.55:
                            ch = rng.choice(["*", "+", ".", "'"])
                            cls = secondary if (d + dr) % 3 == 0 else primary
                            put(chars, cols, top_r + dr, c, ch, cls)
            # Crisp burst tips at outer edge
            tip_c = start_c + side * (max_d - 1)
            for dr in (-1, 0, 1):
                put(chars, cols, top_r + dr, tip_c + rng.choice([0, side]), rng.choice(["*", "+"]), "win_w")

    elif age == 3:
        # Gravity-drooping glittering embers
        max_d = 27 if intense else 24
        for side, start_c in ((-1, left_eave), (1, right_eave)):
            for _ in range(26 if intense else 20):
                d = rng.randint(5, max_d)
                dr = rng.choice([-1, 0, 1, 1, 2, 2])
                ch = rng.choice([".", ",", "'", "*", "+"])
                cls = primary if ch in ("*", "+") else dim
                put(chars, cols, top_r + dr, start_c + side * d, ch, cls)

    elif age == 4:
        # Faint lingering stardust shifted further down
        max_d = 28 if intense else 25
        for side, start_c in ((-1, left_eave), (1, right_eave)):
            for _ in range(11 if intense else 8):
                d = rng.randint(8, max_d)
                dr = rng.choice([1, 2, 2, 3])
                ch = rng.choice([".", "'", ","])
                put(chars, cols, top_r + dr, start_c + side * d, ch, dim)


def draw_starburst(
    chars: list[list[str]],
    cols: list[list[str]],
    center_r: int,
    center_c: int,
    age: int,
    primary: str,
    secondary: str,
    dim: str,
    seed: int,
) -> None:
    if age < 0 or age > 5:
        return
    rng = random.Random(seed)
    # 12 radial directions adjusted slightly for terminal character aspect ratio (~2:1)
    rays = [
        (0, 1.0, "-"),
        (0, -1.0, "-"),
        (-1.0, 0, "|"),
        (1.0, 0, "|"),
        (-0.7, 0.75, "/"),
        (-0.7, -0.75, "\\"),
        (0.7, 0.75, "\\"),
        (0.7, -0.75, "/"),
        (-0.4, 0.92, "*"),
        (-0.4, -0.92, "*"),
        (0.4, 0.92, "*"),
        (0.4, -0.92, "*"),
    ]
    if age == 0:
        put(chars, cols, center_r, center_c, "*", "win_w")
    elif age == 1:
        put(chars, cols, center_r, center_c, "*", "win_w")
        for dr, dc, ch in rays[:8]:
            r = center_r + round(dr * 1.3)
            c = center_c + round(dc * 2.5)
            put(chars, cols, r, c, ch, primary)
    elif age == 2:
        put(chars, cols, center_r, center_c, "+", secondary)
        for idx, (dr, dc, ch) in enumerate(rays):
            for step in (1, 2):
                r = center_r + round(dr * step * 1.5)
                c = center_c + round(dc * step * 3.1)
                if step == 1:
                    put(chars, cols, r, c, ch if idx < 8 else ".", primary)
                else:
                    put(chars, cols, r, c, "*" if idx % 2 == 0 else "+", secondary if idx % 3 == 0 else primary)
    elif age == 3:
        for idx, (dr, dc, _) in enumerate(rays):
            r = center_r + round(dr * 3.4) + 1
            c = center_c + round(dc * 7.2)
            put(chars, cols, r, c, rng.choice(["*", "+", "o"]), primary if idx % 2 == 0 else secondary)
            r2 = center_r + round(dr * 2.4)
            c2 = center_c + round(dc * 5.0)
            put(chars, cols, r2, c2, ".", dim)
    elif age == 4:
        for dr, dc, _ in rays:
            r = center_r + round(dr * 3.8) + 2
            c = center_c + round(dc * 8.4)
            put(chars, cols, r, c, rng.choice([".", "'", ","]), dim)
    elif age == 5:
        for _ in range(6):
            r = center_r + rng.randint(1, 5)
            c = center_c + rng.randint(-9, 9)
            put(chars, cols, r, c, ".", dim)


def draw_spire_eruption(
    chars: list[list[str]],
    cols: list[list[str]],
    age: int,
    seed: int,
) -> None:
    if age < 0 or age > 7:
        return
    rng = random.Random(seed)
    if age == 0:
        put(chars, cols, 5, CX, "|", "win_w")
        put(chars, cols, 4, CX, "*", "win_w")
        put(chars, cols, 5, CX - 1, "\\", "gold")
        put(chars, cols, 5, CX + 1, "/", "gold")
    elif age in (1, 2, 3):
        top = 2 if age >= 2 else 3
        for r in range(top, 6):
            put(chars, cols, r, CX, "|" if r > top else "*", "win_w")
            spread = (6 - r) * (2 if age >= 2 else 1)
            for s in (-1, 1):
                for d in range(1, spread + 1):
                    if d == spread or rng.random() < 0.6:
                        ch = "/" if (s == 1 and r > top) else ("\\" if (s == -1 and r > top) else "*")
                        cls = "gold" if rng.random() < 0.7 else "win_w"
                        put(chars, cols, r, CX + s * d, ch, cls)
    else:
        count = max(4, 16 - age * 2)
        for _ in range(count):
            r = rng.randint(2, 6) + (age - 3)
            c = CX + rng.randint(-10, 10)
            ch = rng.choice(["*", "+", ".", "'"])
            cls = "gold" if age < 6 and ch in ("*", "+") else "gold_d"
            put(chars, cols, r, c, ch, cls)


def draw_ember_rain(
    chars: list[list[str]],
    cols: list[list[str]],
    frame: int,
    drops: list[tuple[int, int, str, str]],
) -> None:
    # frames 31..39: rain downward and gradually fade out
    t = frame - 31
    if t < 0:
        return
    active_ratio = max(0.0, 1.0 - max(0, t - 2) / 7.0)
    visible_count = int(len(drops) * active_ratio)
    for idx in range(visible_count):
        base_r, c, ch, cls = drops[idx]
        r = base_r + t
        if 3 <= r < 29:
            # Skip overwriting the solid center of the tower
            if 6 <= r <= 29 and (CX - 5 <= c <= CX + 5):
                continue
            final_cls = cls if t <= 3 else (
                "gold_d" if cls in ("gold", "win_w", "org") else "cyan_d" if cls == "cyan" else "crim_d"
            )
            final_ch = ch if t <= 4 else rng_dim_char(ch, idx)
            put(chars, cols, r, c, final_ch, final_cls)


def rng_dim_char(ch: str, idx: int) -> str:
    if ch in ("*", "+"):
        return "." if idx % 2 == 0 else "'"
    return "."


def build_frame(
    frame: int,
    stars: list[tuple[int, int, int, str]],
    rain_drops: list[tuple[int, int, str, str]],
) -> tuple[list[list[str]], list[list[str]]]:
    chars, cols = new_grid()

    # 1. Background sky stars & distant Xinyi skyline
    draw_stars(chars, cols, frame, stars)
    draw_skyline(chars, cols)

    # 2. Compute active firework states & tower lighting
    firing_ages: dict[int, int] = {}
    spine_pulse_row: int | None = None
    spire_lit = False

    # Act 1: Power-up pulse rising up tower spine (frames 0..5)
    if 0 <= frame <= 5:
        spine_pulse_row = 28 - frame * 4

    # Act 2: Layer-by-layer launch bottom (Seg 1) -> top (Seg 8)
    for s in range(1, 9):
        launch_f = 6 + (s - 1) * 2
        age = frame - launch_f
        if 0 <= age <= 4:
            firing_ages[s] = age

    # Act 4: Grand finale simultaneous all-layers burst (frames 29..30 ripple)
    finale_ages: dict[int, int] = {}
    if 29 <= frame <= 35:
        for s in range(1, 9):
            ripple = 0 if s % 2 == 1 else 1
            f_age = frame - (29 + ripple)
            if 0 <= f_age <= 4:
                finale_ages[s] = f_age
                if f_age in (0, 1):
                    firing_ages[s] = f_age

    if frame in (22, 23, 24, 29, 30):
        spire_lit = True

    # 3. Draw Taipei 101 tower
    draw_tower(chars, cols, firing_ages, spine_pulse_row, spire_lit)

    # 4. Act 1 countdown badge
    if frame in (0, 1):
        put_centered(chars, cols, 3, "[ 3 ]", "win_g")
    elif frame in (2, 3):
        put_centered(chars, cols, 3, "[ 2 ]", "win_g")
    elif frame in (4, 5):
        put_centered(chars, cols, 3, "[ 1 ]", "win_w")

    # 5. Act 2 layer-by-layer fireworks
    for s in range(1, 9):
        launch_f = 6 + (s - 1) * 2
        age = frame - launch_f
        if 0 <= age <= 4:
            draw_segment_firework(chars, cols, s, age, seed=1000 + s * 97 + age * 13)

    # 6. Act 3 spire eruption & aerial starbursts
    if 22 <= frame <= 29:
        draw_spire_eruption(chars, cols, frame - 22, seed=2200 + frame * 31)
    if 23 <= frame <= 28:
        draw_starburst(chars, cols, 5, 17, frame - 23, "cyan", "win_w", "cyan_d", seed=3001)
        draw_starburst(chars, cols, 5, 67, frame - 23, "crim", "gold", "crim_d", seed=3002)
    if 25 <= frame <= 30:
        draw_starburst(chars, cols, 9, 10, frame - 25, "gold", "win_w", "gold_d", seed=3003)
        draw_starburst(chars, cols, 9, 74, frame - 25, "mag", "cyan", "mag_d", seed=3004)

    # 7. Act 4 grand finale bursts & ember rain
    if 29 <= frame <= 35:
        for s in range(1, 9):
            f_age = finale_ages.get(s)
            if f_age is not None:
                draw_segment_firework(chars, cols, s, f_age, seed=4000 + s * 53 + f_age * 17, intense=True)
        draw_spire_eruption(chars, cols, frame - 29, seed=4500 + frame * 19)
        draw_starburst(chars, cols, 5, 14, frame - 29, "gold", "win_w", "gold_d", seed=5001)
        draw_starburst(chars, cols, 5, 70, frame - 29, "gold", "win_w", "gold_d", seed=5002)
        draw_starburst(chars, cols, 8, 26, frame - 30, "emr", "gold", "emr_d", seed=5003)
        draw_starburst(chars, cols, 8, 58, frame - 30, "org", "win_w", "org_d", seed=5004)

    if 31 <= frame <= 38:
        draw_ember_rain(chars, cols, frame, rain_drops)

    # 8. Celebration banner (Act 3 & Act 4, fades in frame 37-38)
    if 23 <= frame <= 36:
        b_cls = "win_w" if frame % 2 == 0 else "win_g"
        sub_cls = "cyan" if frame % 2 == 0 else "gold"
        banner = "*  HAPPY NEW YEAR 2027  *"
        sub = "~ ~ ~  TAIPEI 101  ~ ~ ~"
        put_centered(chars, cols, 1, banner, b_cls)
        put_centered(chars, cols, 2, sub, sub_cls)
    elif frame == 37:
        put_centered(chars, cols, 1, ".  HAPPY NEW YEAR 2027  .", "gold_d")
        put_centered(chars, cols, 2, "- - -  TAIPEI 101  - - -", "cyan_d")

    # 9. Horizon line (row 30) with subtle colored reflection during fireworks
    has_fireworks = 6 <= frame <= 35
    for c in range(W):
        if has_fireworks and (frame + c) % 7 == 0:
            refl_cls = "gold_d" if (c % 2 == 0) else "cyan_d"
            put_raw(chars, cols, 30, c, "=", refl_cls)
        else:
            put_raw(chars, cols, 30, c, "-", "grd")

    # 10. Footer status bar (row 31)
    footer = "  TAIPEI 101  |  2027 NEW YEAR FIREWORKS  |  @DreamOver9183"
    put_raw(chars, cols, 31, 0, footer, "ftr")
    # Highlight "2027" in footer
    idx_2027 = footer.find("2027")
    if idx_2027 >= 0:
        put_raw(chars, cols, 31, idx_2027, "2027", "ftr_a")

    return chars, cols


def render_row_svg(r: int, row_chars: list[str], row_cols: list[str]) -> str:
    # Trim trailing whitespace
    end = len(row_chars)
    while end > 0 and row_chars[end - 1] == " ":
        end -= 1
    if end == 0:
        return ""

    y = TEXT_Y0 + r * LINE_H
    parts: list[str] = []
    i = 0
    while i < end:
        cls = row_cols[i]
        # Treat blank spaces as inheriting the active run when convenient to reduce tspans
        j = i + 1
        while j < end and (row_cols[j] == cls or (row_chars[j] == " " and cls != "")):
            # Stop inheriting if next non-space has a different class
            if row_chars[j] == " ":
                k = j
                while k < end and row_chars[k] == " ":
                    k += 1
                if k < end and row_cols[k] == cls:
                    j = k
                    continue
                break
            j += 1
        seg_text = html.escape("".join(row_chars[i:j]), quote=False)
        if cls:
            parts.append(f'<tspan class="{cls}">{seg_text}</tspan>')
        else:
            parts.append(seg_text)
        i = j

    return f'    <text x="{TEXT_X}" y="{y:.1f}" xml:space="preserve">{"".join(parts)}</text>'


def generate_all_frames() -> list[tuple[list[list[str]], list[list[str]]]]:
    star_rng = random.Random(2027)
    stars: list[tuple[int, int, int, str]] = []
    while len(stars) < 42:
        r = star_rng.randint(0, 22)
        c = star_rng.randint(1, W - 2)
        # Keep tower corridor free of stars
        if r >= 5 and CX - 9 <= c <= CX + 9:
            continue
        stars.append((r, c, star_rng.randint(0, 9), star_rng.choice([".", ".", "+", "*"])))

    rain_rng = random.Random(1012027)
    rain_drops: list[tuple[int, int, str, str]] = []
    for _ in range(90):
        base_r = rain_rng.randint(2, 18)
        c = rain_rng.randint(2, W - 3)
        ch = rain_rng.choice([".", ".", "'", ",", "*", "+"])
        cls = rain_rng.choice(["gold", "gold", "org", "cyan", "crim", "win_w"])
        rain_drops.append((base_r, c, ch, cls))

    return [build_frame(f, stars, rain_drops) for f in range(NUM_FRAMES)]


def build_svg(frames: list[tuple[list[list[str]], list[list[str]]]]) -> str:
    cls_css = "\n".join(f"    .{k} {{ fill: {v}; }}" for k, v in PALETTE.items())
    delay_css = "\n".join(
        f"    .f{f} {{ animation-delay: {f * FRAME_DUR:.2f}s; }}" for f in range(NUM_FRAMES)
    )
    pct = 100.0 / NUM_FRAMES  # 2.5%

    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {SVG_W} {SVG_H}" width="{SVG_W}" height="{SVG_H}" role="img" aria-label="Taipei 101 New Year 2027 Fireworks ASCII Animation">',
        "  <defs>",
        '    <linearGradient id="nightSky" x1="0" y1="0" x2="0" y2="1">',
        '      <stop offset="0%" stop-color="#070b14" />',
        '      <stop offset="65%" stop-color="#0b1324" />',
        '      <stop offset="100%" stop-color="#10192d" />',
        "    </linearGradient>",
        "  </defs>",
        "  <style>",
        "    .card-border { fill: url(#nightSky); stroke: #30363d; stroke-width: 1.5; }",
        "    .titlebar { fill: #161b22; }",
        "    .divider { stroke: #30363d; stroke-width: 1; }",
        "    .title-text {",
        "      font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;",
        "      font-size: 12px;",
        "      fill: #8b949e;",
        "      text-anchor: middle;",
        "    }",
        "    text {",
        "      font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;",
        f"      font-size: {FONT_SIZE}px;",
        "      white-space: pre;",
        "    }",
        cls_css,
        "    .frame {",
        "      opacity: 0;",
        f"      animation: play {TOTAL_DUR:.1f}s steps(1, end) infinite;",
        "    }",
        delay_css,
        "    @keyframes play {",
        "      0% { opacity: 1; }",
        f"      {pct:.2f}% {{ opacity: 0; }}",
        "      100% { opacity: 0; }",
        "    }",
        "  </style>",
        "",
        f'  <rect class="card-border" x="1" y="1" width="{SVG_W - 2}" height="{SVG_H - 2}" rx="12" />',
        f'  <path class="titlebar" d="M 13 1.75 H {SVG_W - 13} A 11.25 11.25 0 0 1 {SVG_W - 1.75} 13 V 32 H 1.75 V 13 A 11.25 11.25 0 0 1 13 1.75 Z" />',
        f'  <line class="divider" x1="1" y1="32" x2="{SVG_W - 1}" y2="32" />',
        '  <circle cx="20" cy="16" r="5" fill="#ff5f56" />',
        '  <circle cx="36" cy="16" r="5" fill="#ffbd2e" />',
        '  <circle cx="52" cy="16" r="5" fill="#27c93f" />',
        f'  <text class="title-text" x="{SVG_W // 2}" y="20">taipei101@newyear2027 - ~/fireworks.sh</text>',
        "",
    ]

    for f_idx, (chars, cols) in enumerate(frames):
        lines.append(f'  <g class="frame f{f_idx}">')
        for r in range(H):
            row_svg = render_row_svg(r, chars[r], cols[r])
            if row_svg:
                lines.append(row_svg)
        lines.append("  </g>")

    lines.append("</svg>")
    return "\n".join(lines) + "\n"


def main() -> None:
    out_path = Path(__file__).resolve().parent / "taipei101-fireworks.svg"
    frames = generate_all_frames()
    svg_text = build_svg(frames)
    out_path.write_text(svg_text, encoding="utf-8")
    size_kb = out_path.stat().st_size / 1024
    print(f"Generated {out_path.name}: {NUM_FRAMES} frames, {size_kb:.1f} KB")


if __name__ == "__main__":
    main()
