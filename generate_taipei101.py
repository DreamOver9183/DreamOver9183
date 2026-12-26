"""Generate a 100-frame (20.0s) pure-CSS SVG animation of Taipei 101 New Year 2027 fireworks
followed by dual unfurling crimson-and-gold hanging scrolls displaying 新年快樂 / 萬事如意.
"""

from __future__ import annotations

import html
import random
from pathlib import Path

W = 96
H = 38
CX = 48
NUM_FRAMES = 100
FRAME_DUR = 0.20
TOTAL_DUR = NUM_FRAMES * FRAME_DUR  # 20.0s

FONT_SIZE = 13
TEXT_X = 34
TEXT_Y0 = 54.0
LINE_H = 15.6

SVG_W = 820
SVG_H = 650

# Short 1-2 char CSS class names to keep the 100-frame SVG compact
PALETTE = {
    "t": "#6e9bd1",   # tower steel blue
    "th": "#9ecbff",  # tower bright highlight edge
    "w": "#67e8f9",   # tower cyan window
    "wg": "#fde047",  # tower gold / firing glow
    "ww": "#ffffff",  # white-hot flash
    "g": "#fde047",   # bright gold
    "gd": "#ca8a04",  # dim gold ember
    "r": "#fb7185",   # crimson / rose
    "rd": "#be123c",  # dim crimson
    "c": "#22d3ee",   # bright cyan
    "cd": "#0e7490",  # dim cyan
    "m": "#e879f9",   # magenta
    "md": "#a21caf",  # dim magenta
    "e": "#4ade80",   # emerald
    "ed": "#15803d",  # dim emerald
    "o": "#fb923c",   # coral-orange
    "od": "#c2410c",  # dim orange
    "p": "#a78bfa",   # violet / royal purple
    "pd": "#6d28d9",  # dim violet
    "s": "#e2e8f0",   # bright star
    "sd": "#64748b",  # dim star
    "k": "#3b4758",   # skyline outline
    "kw": "#fbbf24",  # warm skyline lit window
    "kl": "#38bdf8",  # cool skyline lit window
    "f": "#8b949e",   # footer text
    "fa": "#fde047",  # footer accent
    "h": "#475569",   # horizon line
}

# 8 bamboo segments (1 = bottom at rows 29-30, 8 = top at rows 15-16)
SEG_COLORS = [
    ("g", "o", "gd"),    # Seg 1: Gold
    ("r", "ww", "rd"),   # Seg 2: Crimson
    ("c", "ww", "cd"),   # Seg 3: Cyan
    ("g", "wg", "gd"),   # Seg 4: Warm Gold
    ("m", "c", "md"),    # Seg 5: Magenta
    ("e", "g", "ed"),    # Seg 6: Emerald
    ("o", "g", "od"),    # Seg 7: Coral-Orange
    ("p", "ww", "pd"),   # Seg 8: Royal Violet
]

SPIRE_LINES = [
    (10, "|"),
    (11, "/|\\"),
    (12, "/|#|\x5c"),
    (13, "_|===|_"),
    (14, "|::#::|"),
]

BASE_LINES = [
    (31, "/[==:[|]:==]\\"),
    (32, "/[===:[|]:===]\\"),
    (33, "/[====:[|]:====]\\"),
    (34, "/[=====:[|]:=====]\\"),
]

COUNTDOWN_ART = {
    5: ["|===", "===.", "==='"],
    4: ["|  |", "'==|", "   |"],
    3: ["===.", " ==|", "==='"],
    2: ["===.", ".=='", "|==="],
    1: [" /| ", "  | ", " _|_"],
    0: [".==.  |", "|  |  |", "'=='  *"],
}

MOON_ART = [
    (2, 5, " .-'"),
    (3, 5, "(   "),
    (4, 5, " '-."),
]

SCROLL_LEFT_CHARS = ["新", "年", "快", "樂"]
SCROLL_RIGHT_CHARS = ["萬", "事", "如", "意"]
SCROLL_CHAR_YS = [188, 260, 332, 404]
SCROLL_LEFT_CX = 166
SCROLL_RIGHT_CX = 654
TASSEL_SWAY = [-5, -2, 0, 2, 5, 2, 0, -2]


def new_grid() -> tuple[list[list[str]], list[list[str]]]:
    return [[" "] * W for _ in range(H)], [[""] * W for _ in range(H)]


def put(chars: list[list[str]], cols: list[list[str]], r: int, c: int, ch: str, cls: str) -> None:
    if 0 <= r < H - 3 and 0 <= c < W:
        chars[r][c] = ch
        cols[r][c] = cls


def put_raw(chars: list[list[str]], cols: list[list[str]], r: int, c: int, text: str, cls: str) -> None:
    if 0 <= r < H:
        for i, ch in enumerate(text):
            cc = c + i
            if 0 <= cc < W:
                chars[r][cc] = ch
                cols[r][cc] = cls


def put_centered(chars: list[list[str]], cols: list[list[str]], r: int, text: str, cls: str) -> None:
    start = CX - len(text) // 2
    for i, ch in enumerate(text):
        put(chars, cols, r, start + i, ch, cls)


def draw_moon(chars: list[list[str]], cols: list[list[str]]) -> None:
    for r, c0, text in MOON_ART:
        for i, ch in enumerate(text):
            if ch != " ":
                put(chars, cols, r, c0 + i, ch, "g")


def draw_stars(
    chars: list[list[str]],
    cols: list[list[str]],
    frame: int,
    stars: list[tuple[int, int, int, str]],
) -> None:
    for r, c, phase, ch in stars:
        t = (frame + phase) % 12
        if t == 0:
            put(chars, cols, r, c, "*" if ch == "+" else "+", "s")
        elif t in (1, 2, 3, 4, 5, 6):
            put(chars, cols, r, c, ch, "sd")
        elif t in (7, 8):
            put(chars, cols, r, c, ".", "sd")


def draw_skyline(chars: list[list[str]], cols: list[list[str]], frame: int) -> None:
    left_buildings = [
        (1, 5, 30),
        (5, 9, 27),
        (9, 13, 29),
        (13, 18, 26),
        (18, 22, 31),
    ]
    right_buildings = [
        (84, 89, 28),
        (89, 94, 30),
    ]
    for b_idx, (c0, c1, top_r) in enumerate(left_buildings + right_buildings):
        for r in range(top_r, 35):
            for c in range(c0, c1):
                if r == top_r:
                    put(chars, cols, r, c, "_", "k")
                elif c == c0 or c == c1 - 1:
                    put(chars, cols, r, c, "|", "k")
                else:
                    h_val = (r * 31 + c * 17 + b_idx * 13) % 19
                    if h_val < 5:
                        blink = (frame + r + c + b_idx) % 11
                        if blink == 0:
                            put(chars, cols, r, c, " ", "k")
                        else:
                            put(chars, cols, r, c, "." if h_val % 2 == 0 else ":", "kw" if h_val < 3 else "kl")
                    else:
                        put(chars, cols, r, c, " ", "k")

    # Taipei Nan Shan Plaza (distinctive slanted-roof tower on right, cols 75..83)
    for i, r in enumerate(range(25, 29)):
        left_edge = 79 - i
        right_edge = 83
        put(chars, cols, r, left_edge, "/", "k")
        put(chars, cols, r, right_edge, "|", "k")
        for c in range(left_edge + 1, right_edge):
            if (frame + r + c) % 7 < 2:
                put(chars, cols, r, c, ".", "kl")
    for r in range(29, 35):
        put(chars, cols, r, 75, "|", "k")
        put(chars, cols, r, 83, "|", "k")
        for c in range(76, 83):
            h_val = (r * 23 + c * 11) % 13
            if h_val < 4 and (frame + r * 2 + c) % 9 != 0:
                put(chars, cols, r, c, ":" if h_val == 0 else ".", "kw" if c % 2 == 0 else "kl")


def draw_tower(
    chars: list[list[str]],
    cols: list[list[str]],
    frame: int,
    firing_left: dict[int, int],
    firing_right: dict[int, int],
    spine_pulse_row: int | None,
    spire_lit: bool,
    festive_glow: bool = False,
) -> None:
    if spire_lit:
        put(chars, cols, 9, CX, "*", "ww")
    else:
        beacon_cls = "g" if (festive_glow and frame % 2 == 0) else ("r" if (frame % 4 in (0, 1)) else "rd")
        put(chars, cols, 9, CX, "*", beacon_cls)

    for r, text in SPIRE_LINES:
        c0 = CX - len(text) // 2
        for i, ch in enumerate(text):
            c = c0 + i
            if spire_lit:
                cls = "ww" if ch in ("|", "#") else "wg"
            elif spine_pulse_row is not None and abs(r - spine_pulse_row) <= 1 and ch in ("|", "#"):
                cls = "wg"
            elif ch == ":":
                cls = "wg" if (festive_glow and (frame + r) % 2 == 0) else ("w" if (frame + r + c) % 5 != 0 else "wg")
            elif ch == "#":
                cls = "wg"
            else:
                cls = "th"
            put(chars, cols, r, c, ch, cls)

    for s in range(1, 9):
        top_r = 31 - 2 * s
        bot_r = 32 - 2 * s
        top_txt = "\\==[::|#|::]==/"
        bot_txt = "\\|:::[|]:::|/"
        age_l = firing_left.get(s)
        age_r = firing_right.get(s)

        for r, text in ((top_r, top_txt), (bot_r, bot_txt)):
            c0 = CX - len(text) // 2
            mid = len(text) // 2
            for i, ch in enumerate(text):
                c = c0 + i
                side_age = age_l if i < mid else (age_r if i > mid else min(
                    [a for a in (age_l, age_r) if a is not None], default=None
                ))
                is_eave = i in (0, 1, 2, len(text) - 3, len(text) - 2, len(text) - 1)
                is_spine = ch in ("|", "#") and abs(c - CX) <= 1

                if side_age == 0:
                    cls = "ww" if is_eave else "wg"
                elif side_age == 1:
                    cls = "wg" if (is_eave or ch in (":", "=", "#")) else "th"
                elif spine_pulse_row is not None and abs(r - spine_pulse_row) <= 1 and is_spine:
                    cls = "wg"
                elif festive_glow and ch in (":", "#"):
                    cls = "wg" if (frame + s + c) % 3 == 0 else "w"
                elif ch == "#":
                    cls = "wg" if (frame + s) % 3 == 0 else "w"
                elif ch == ":":
                    cls = "wg" if (frame + s * 3 + c) % 13 == 0 else "w"
                elif is_spine:
                    cls = "th"
                else:
                    cls = "t"
                put(chars, cols, r, c, ch, cls)

    for r, text in BASE_LINES:
        c0 = CX - len(text) // 2
        for i, ch in enumerate(text):
            c = c0 + i
            if spine_pulse_row is not None and abs(r - spine_pulse_row) <= 1 and ch in ("|", "["):
                cls = "wg"
            elif ch in ("=", ":"):
                cls = "wg" if (festive_glow and (frame + c) % 4 == 0) else ("w" if (frame + c) % 7 != 0 else "wg")
            elif ch == "|":
                cls = "th"
            else:
                cls = "t"
            put(chars, cols, r, c, ch, cls)


def draw_segment_firework(
    chars: list[list[str]],
    cols: list[list[str]],
    seg: int,
    age: int,
    seed: int,
    color_override: tuple[str, str, str] | None = None,
    intense: bool = False,
    side_filter: int | None = None,
) -> None:
    if age < 0 or age > 5:
        return
    rng = random.Random(seed)
    top_r = 31 - 2 * seg
    bot_r = 32 - 2 * seg
    primary, secondary, dim = color_override if color_override else SEG_COLORS[seg - 1]
    left_eave = CX - 8   # col 40
    right_eave = CX + 8  # col 56

    sides = ((-1, left_eave), (1, right_eave))
    if side_filter is not None:
        sides = tuple(item for item in sides if item[0] == side_filter)

    if age == 0:
        for side, start_c in sides:
            flash = "<<<*" if side == -1 else "*>>>"
            for i, ch in enumerate(flash):
                c = start_c + side * i
                put(chars, cols, top_r, c, ch, "ww" if i == 0 else primary)
            put(chars, cols, top_r - 1, start_c + side * 1, "/" if side == 1 else "\\", "ww")
            put(chars, cols, top_r - 1, start_c + side * 3, "*", primary)
            put(chars, cols, bot_r, start_c + side * 1, "*", secondary)
            put(chars, cols, bot_r + 1, start_c + side * 2, "\\" if side == 1 else "/", primary)

    elif age == 1:
        reach = 19 if intense else 16
        for side, start_c in sides:
            for d in range(reach):
                c = start_c + side * d
                arc = -1 if d >= 6 else 0
                if d >= 13:
                    arc = -2 if intense else -1
                if d < 3:
                    ch, cls = "=", "ww"
                elif d < 8:
                    ch, cls = "=" if d % 2 == 0 else "-", secondary
                elif d < reach - 2:
                    ch, cls = "~" if d % 2 == 0 else "-", primary
                else:
                    ch, cls = "*", "ww"
                put(chars, cols, top_r + arc, c, ch, cls)
                if d >= 3 and d % 2 == 0:
                    up_ch = "/" if side == 1 else "\\"
                    dn_ch = "\\" if side == 1 else "/"
                    put(chars, cols, top_r + arc - 1, c, up_ch if d < 9 else "*", primary)
                    put(chars, cols, bot_r + (0 if d < 10 else 1), c, dn_ch if d < 9 else "+", secondary)
            for _ in range(7 if intense else 5):
                d = rng.randint(4, reach + 2)
                dr = rng.choice([-2, -1, 0, 1])
                put(chars, cols, top_r + dr, start_c + side * d, rng.choice(["*", "+", "."]), secondary)

    elif age == 2:
        max_d = 30 if intense else 26
        for side, start_c in sides:
            for d in range(2, max_d):
                c = start_c + side * d
                if d < 9:
                    if rng.random() < 0.72:
                        put(chars, cols, top_r, c, rng.choice(["~", "=", "-", "."]), dim)
                    if rng.random() < 0.45:
                        put(chars, cols, top_r - 1, c, rng.choice(["+", "~", "."]), primary)
                elif d < 20:
                    for dr in (-2, -1, 0, 1):
                        if rng.random() < (0.88 if dr in (-1, 0) else 0.62):
                            ch = rng.choice(["*", "+", "@", "#", "~", "o"])
                            cls = primary if rng.random() < 0.68 else secondary
                            put(chars, cols, top_r + dr, c, ch, cls)
                else:
                    for dr in (-3, -2, -1, 0, 1, 2):
                        if rng.random() < (0.72 if abs(dr) <= 1 else 0.42):
                            ch = rng.choice(["*", "+", "o", ".", "'"])
                            cls = "ww" if rng.random() < 0.18 else (secondary if (d + dr) % 3 == 0 else primary)
                            put(chars, cols, top_r + dr, c, ch, cls)
            tip_c = start_c + side * (max_d - 1)
            for dr in (-1, 0, 1):
                put(chars, cols, top_r + dr, tip_c + rng.choice([0, side]), rng.choice(["*", "+"]), "ww")

    elif age == 3:
        max_d = 33 if intense else 29
        for side, start_c in sides:
            for center_d, center_dr in ((max_d - 12, -1), (max_d - 5, 1)):
                cc = start_c + side * center_d
                cr = top_r + center_dr
                put(chars, cols, cr, cc, "*", "ww")
                put(chars, cols, cr, cc - 1, "+", secondary)
                put(chars, cols, cr, cc + 1, "+", secondary)
                put(chars, cols, cr - 1, cc, ".", primary)
                put(chars, cols, cr + 1, cc, ":", primary)
            for _ in range(34 if intense else 24):
                d = rng.randint(6, max_d)
                dr = rng.choice([-2, -1, 0, 1, 1, 2])
                ch = rng.choice(["*", "+", ":", ".", ",", "'"])
                cls = primary if ch in ("*", "+") else (secondary if ch == ":" else dim)
                put(chars, cols, top_r + dr, start_c + side * d, ch, cls)

    elif age == 4:
        max_d = 34 if intense else 30
        for side, start_c in sides:
            for _ in range(28 if intense else 18):
                d = rng.randint(8, max_d)
                dr = rng.choice([0, 1, 1, 2, 2, 3])
                ch = rng.choice(["|", ":", ".", "'", ","])
                cls = primary if (ch == "|" and rng.random() < 0.4) else dim
                put(chars, cols, top_r + dr, start_c + side * d, ch, cls)

    elif age == 5:
        max_d = 35 if intense else 31
        for side, start_c in sides:
            for _ in range(12 if intense else 8):
                d = rng.randint(10, max_d)
                dr = rng.choice([1, 2, 2, 3, 4])
                put(chars, cols, top_r + dr, start_c + side * d, rng.choice([".", "'"]), dim)


def draw_rocket_and_burst(
    chars: list[list[str]],
    cols: list[list[str]],
    frame: int,
    start_f: int,
    burst_f: int,
    col: int,
    start_r: int,
    burst_r: int,
    primary: str,
    secondary: str,
    dim: str,
    seed: int,
    double_ring: bool = False,
) -> None:
    if start_f <= frame < burst_f:
        prog = (frame - start_f + 1) / (burst_f - start_f + 1)
        head_r = round(start_r + (burst_r - start_r) * prog)
        put(chars, cols, head_r, col, "^", "ww")
        for tr in range(1, 4):
            rr = head_r + tr
            if rr <= start_r:
                put(chars, cols, rr, col, "|" if tr == 1 else ":", primary if tr == 1 else dim)
    elif burst_f <= frame <= burst_f + 6:
        draw_starburst(chars, cols, burst_r, col, frame - burst_f, primary, secondary, dim, seed, double_ring)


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
    double_ring: bool = False,
) -> None:
    if age < 0 or age > 6:
        return
    rng = random.Random(seed)
    rays = [
        (0, 1.0, "-"),
        (0, -1.0, "-"),
        (-1.0, 0, "|"),
        (1.0, 0, "|"),
        (-0.7, 0.78, "/"),
        (-0.7, -0.78, "\\"),
        (0.7, 0.78, "\\"),
        (0.7, -0.78, "/"),
        (-0.38, 0.92, "*"),
        (-0.38, -0.92, "*"),
        (0.38, 0.92, "*"),
        (0.38, -0.92, "*"),
    ]
    if age == 0:
        put(chars, cols, center_r, center_c, "@", "ww")
    elif age == 1:
        put(chars, cols, center_r, center_c, "*", "ww")
        for dr, dc, ch in rays[:8]:
            put(chars, cols, center_r + round(dr * 1.3), center_c + round(dc * 2.6), ch, primary)
    elif age == 2:
        put(chars, cols, center_r, center_c, "+", "ww")
        for idx, (dr, dc, ch) in enumerate(rays):
            r1 = center_r + round(dr * 1.6)
            c1 = center_c + round(dc * 3.4)
            put(chars, cols, r1, c1, ch if idx < 8 else ".", secondary if double_ring else primary)
            r2 = center_r + round(dr * 3.0)
            c2 = center_c + round(dc * 6.4)
            put(chars, cols, r2, c2, "*" if idx % 2 == 0 else "+", primary)
    elif age == 3:
        for idx, (dr, dc, _) in enumerate(rays):
            r_out = center_r + round(dr * 3.8) + 1
            c_out = center_c + round(dc * 8.2)
            put(chars, cols, r_out, c_out, rng.choice(["*", "+", "o"]), primary if idx % 2 == 0 else secondary)
            if double_ring:
                r_in = center_r + round(dr * 2.0) + 1
                c_in = center_c + round(dc * 4.4)
                put(chars, cols, r_in, c_in, "+" if idx % 2 == 0 else "*", "ww" if idx % 4 == 0 else secondary)
            else:
                put(chars, cols, center_r + round(dr * 2.5), center_c + round(dc * 5.2), ".", dim)
    elif age == 4:
        for dr, dc, _ in rays:
            r = center_r + round(dr * 4.2) + 2
            c = center_c + round(dc * 9.2)
            put(chars, cols, r, c, rng.choice([":", ".", ",", "'"]), dim)
            if double_ring:
                r2 = center_r + round(dr * 2.6) + 2
                c2 = center_c + round(dc * 5.6)
                put(chars, cols, r2, c2, ".", primary)
    elif age == 5:
        for _ in range(10 if double_ring else 6):
            put(chars, cols, center_r + rng.randint(1, 6), center_c + rng.randint(-10, 10), rng.choice([".", "'"]), dim)
    elif age == 6:
        for _ in range(4):
            put(chars, cols, center_r + rng.randint(2, 6), center_c + rng.randint(-9, 9), ".", dim)


def draw_spire_fountain(
    chars: list[list[str]],
    cols: list[list[str]],
    age: int,
    seed: int,
) -> None:
    if age < 0 or age > 7:
        return
    rng = random.Random(seed)
    if age == 0:
        put(chars, cols, 8, CX, "|", "ww")
        put(chars, cols, 7, CX, "*", "ww")
        put(chars, cols, 8, CX - 1, "\\", "g")
        put(chars, cols, 8, CX + 1, "/", "g")
    elif age in (1, 2, 3):
        top = 4 if age >= 2 else 5
        for r in range(top, 9):
            put(chars, cols, r, CX, "|" if r > top else "*", "ww")
            spread = (9 - r) * (2 if age >= 2 else 1) + (2 if age == 3 else 0)
            for s in (-1, 1):
                for d in range(1, spread + 1):
                    if d == spread or rng.random() < 0.62:
                        if r == top:
                            ch = "*" if d % 2 == 0 else "~"
                        else:
                            ch = "/" if s == 1 else "\\"
                            if d > spread - 2:
                                ch = "*"
                        cls = "ww" if (r == top and d <= 2) else ("g" if rng.random() < 0.68 else "o")
                        put(chars, cols, r, CX + s * d, ch, cls)
    else:
        count = max(6, 22 - age * 2)
        for _ in range(count):
            r = rng.randint(4, 8) + min(3, age - 3)
            c = CX + rng.randint(-13, 13)
            ch = rng.choice(["*", "+", ":", ".", "'"])
            cls = "g" if (age < 6 and ch in ("*", "+")) else "gd"
            put(chars, cols, r, c, ch, cls)


def draw_willow_rain(
    chars: list[list[str]],
    cols: list[list[str]],
    frame: int,
    start_f: int,
    drops: list[tuple[int, int, str, str]],
) -> None:
    t = frame - start_f
    if t < 0:
        return
    ratio = max(0.0, 1.0 - max(0, t - 1) / 4.8)
    visible = int(len(drops) * ratio)
    for idx in range(visible):
        base_r, c, ch, cls = drops[idx]
        r = base_r + t
        if 4 <= r < 35:
            if 10 <= r <= 34 and (CX - 6 <= c <= CX + 6):
                continue
            if t <= 1:
                out_ch, out_cls = ch, cls
            elif t <= 3:
                out_ch = ":" if ch == "|" else ch
                out_cls = "gd" if cls in ("g", "ww", "o") else ("cd" if cls == "c" else "rd")
            else:
                out_ch = "." if idx % 2 == 0 else "'"
                out_cls = "gd" if cls in ("g", "ww", "o") else "sd"
            put(chars, cols, r, c, out_ch, out_cls)


def draw_scroll_sparkles(
    chars: list[list[str]],
    cols: list[list[str]],
    frame: int,
) -> None:
    # Subtle golden twinkling sparkles framing the unfurled scrolls & Taipei 101
    if not (74 <= frame <= 95):
        return
    points = [
        (7, 29), (8, 67), (10, 32), (10, 64),
        (13, 28), (13, 68), (16, 30), (16, 66),
        (20, 29), (20, 67), (24, 30), (24, 66),
        (7, 7), (12, 6), (18, 7), (23, 8),
        (7, 89), (12, 90), (18, 89), (23, 88),
        (5, 42), (5, 54), (6, 38), (6, 58),
    ]
    for i, (r, c) in enumerate(points):
        phase = (frame + i * 3) % 6
        if phase == 0:
            put(chars, cols, r, c, "*", "ww")
        elif phase in (1, 2):
            put(chars, cols, r, c, "+" if i % 2 == 0 else "*", "g")
        elif phase == 3:
            put(chars, cols, r, c, ".", "gd")


def get_scroll_state(frame: int) -> tuple[int, int, bool] | None:
    """Return (top_y, h_scroll, show_lintel) for frames 67..98, or None."""
    if frame < 67 or frame > 98:
        return None
    if frame == 67:
        return 58, 0, False
    if frame == 68:
        return 122, 0, False
    if frame == 69:
        return 116, 0, False
    if 70 <= frame <= 79:
        return 116, 31 * (frame - 69), frame >= 72
    if 80 <= frame <= 94:
        return 116, 310, True
    if frame == 95:
        return 116, 220, True
    if frame == 96:
        return 116, 110, False
    if frame == 97:
        return 116, 0, False
    return 54, 0, False  # frame 98


def render_scroll_svg(cx: int, chars: list[str], top_y: int, h_scroll: int, frame: int) -> list[str]:
    out: list[str] = []
    # Hanging cords connecting titlebar bottom (y=32) to top roller
    out.append(f'    <line x1="{cx - 32}" y1="32" x2="{cx}" y2="{top_y - 10}" class="sc"/>')
    out.append(f'    <line x1="{cx + 32}" y1="32" x2="{cx}" y2="{top_y - 10}" class="sc"/>')
    out.append(f'    <line x1="{cx}" y1="{top_y - 10}" x2="{cx}" y2="{top_y}" class="sc"/>')
    out.append(f'    <circle cx="{cx}" cy="{top_y - 10}" r="3.5" fill="#f59e0b"/>')

    # Crimson parchment & double gold border
    if h_scroll > 0:
        py = top_y + 12
        out.append(f'    <rect x="{cx - 50}" y="{py}" width="100" height="{h_scroll}" class="sp"/>')
        if h_scroll > 14:
            out.append(f'    <rect x="{cx - 44}" y="{py + 6}" width="88" height="{h_scroll - 12}" class="si"/>')

        # Progressive calligraphy reveal — only render when parchment covers the glyph + margin
        parchment_bot = py + h_scroll
        for ch, cy in zip(chars, SCROLL_CHAR_YS):
            if parchment_bot >= cy + 16:
                out.append(f'    <text x="{cx}" y="{cy}" class="cjk">{ch}</text>')

    # Top roller (mahogany body + gold end-caps)
    out.append(f'    <rect x="{cx - 64}" y="{top_y}" width="128" height="12" rx="5" class="sr"/>')
    out.append(f'    <rect x="{cx - 64}" y="{top_y}" width="10" height="12" rx="3" class="se"/>')
    out.append(f'    <rect x="{cx + 54}" y="{top_y}" width="10" height="12" rx="3" class="se"/>')

    # Bottom roller
    by = top_y + 12 + h_scroll
    out.append(f'    <rect x="{cx - 64}" y="{by}" width="128" height="12" rx="5" class="sr"/>')
    out.append(f'    <rect x="{cx - 64}" y="{by}" width="10" height="12" rx="3" class="se"/>')
    out.append(f'    <rect x="{cx + 54}" y="{by}" width="10" height="12" rx="3" class="se"/>')

    # Golden swaying tassel beneath bottom roller
    dx = TASSEL_SWAY[frame % len(TASSEL_SWAY)]
    ty0 = by + 12
    ky = ty0 + 12
    ty1 = ty0 + 32
    out.append(f'    <line x1="{cx}" y1="{ty0}" x2="{cx + dx}" y2="{ky}" class="sc"/>')
    out.append(f'    <circle cx="{cx + dx}" cy="{ky}" r="3.5" fill="#f59e0b"/>')
    out.append(f'    <line x1="{cx + dx}" y1="{ky + 2}" x2="{cx + dx - 5}" y2="{ty1}" class="st"/>')
    out.append(f'    <line x1="{cx + dx}" y1="{ky + 2}" x2="{cx + dx}" y2="{ty1 + 2}" class="st"/>')
    out.append(f'    <line x1="{cx + dx}" y1="{ky + 2}" x2="{cx + dx + 5}" y2="{ty1}" class="st"/>')

    return out


def render_lintel_svg() -> list[str]:
    # Top horizontal plaque (橫批) centered above Taipei 101
    return [
        '    <line x1="340" y1="32" x2="340" y2="46" class="sc"/>',
        '    <line x1="480" y1="32" x2="480" y2="46" class="sc"/>',
        '    <rect x="278" y="46" width="264" height="46" rx="6" class="sp"/>',
        '    <rect x="284" y="52" width="252" height="34" rx="4" class="si"/>',
        '    <text x="410" y="77" class="cjk-h">恭 賀 新 禧  2027</text>',
    ]


def build_footer(chars: list[list[str]], cols: list[list[str]], frame: int) -> None:
    if frame <= 11:
        filled = 1 + frame // 6
        phase = "COUNTDOWN...        "
    elif frame <= 35:
        layer = (frame - 12) // 3 + 1
        filled = 2 + (layer * 4) // 8
        phase = f"LAYER-BY-LAYER {layer}/8  "
    elif frame <= 47:
        filled = 7 + (frame - 36) // 8
        phase = "SPIRE & SPIRAL SHOW "
    elif frame <= 61:
        filled = 9 + (frame >= 54)
        phase = "GRAND FINALE 2027!! "
    elif frame <= 66:
        filled = 10
        phase = "GOLDEN WILLOW RAIN  "
    else:
        filled = 10
        phase = "HAPPY NEW YEAR 2027 "

    bar_char = "=" if frame >= 67 else "#"
    bar = bar_char * filled + "-" * (10 - filled)
    left = "  TAIPEI 101 NYE "
    yr = "2027"
    mid = f" | [{bar}] "
    right = " | @DreamOver9183"
    line = left + yr + mid + phase + right

    put_raw(chars, cols, 37, 0, line, "f")
    put_raw(chars, cols, 37, len(left), yr, "fa")
    bar_start = len(left) + len(yr) + 4
    put_raw(chars, cols, 37, bar_start, bar_char * filled, "c" if frame < 48 else "fa")


def build_frame(
    frame: int,
    stars: list[tuple[int, int, int, str]],
    drops: list[tuple[int, int, str, str]],
) -> tuple[list[list[str]], list[list[str]], list[str]]:
    chars, cols = new_grid()

    # 1. Backdrop sky elements
    draw_moon(chars, cols)
    draw_stars(chars, cols, frame, stars)
    draw_skyline(chars, cols, frame)

    # 2. Compute tower lighting states
    firing_left: dict[int, int] = {}
    firing_right: dict[int, int] = {}
    spine_pulse_row: int | None = None
    spire_lit = False
    festive_glow = 70 <= frame <= 95

    # Act 1: Rising LED energy pulse across frames 0..11
    if 0 <= frame <= 11:
        spine_pulse_row = 34 - frame * 2

    # Act 2: Slower bottom-to-top layer-by-layer (3 frames per segment, f12..f33)
    for s in range(1, 9):
        launch_f = 12 + (s - 1) * 3
        age = frame - launch_f
        if 0 <= age <= 5:
            firing_left[s] = age
            firing_right[s] = age

    # Act 3: Descending criss-cross spiral (f36..f43) + ascending double-ripple (f44..f47)
    spiral_events: list[tuple[int, int, int]] = []
    for i in range(8):
        seg = 8 - i
        side = -1 if i % 2 == 0 else 1
        lf = 36 + i
        spiral_events.append((lf, seg, side))
        age = frame - lf
        if 0 <= age <= 4:
            if side == -1:
                firing_left[seg] = min(firing_left.get(seg, 9), age)
            else:
                firing_right[seg] = min(firing_right.get(seg, 9), age)

    for step in range(4):
        lf = 44 + step
        s_a = 1 + step * 2
        s_b = 2 + step * 2
        side_a = -1 if step % 2 == 0 else 1
        side_b = -side_a
        spiral_events.append((lf, s_a, side_a))
        spiral_events.append((lf, s_b, side_b))
        age = frame - lf
        if 0 <= age <= 4:
            if side_a == -1:
                firing_left[s_a] = min(firing_left.get(s_a, 9), age)
                firing_right[s_b] = min(firing_right.get(s_b, 9), age)
            else:
                firing_right[s_a] = min(firing_right.get(s_a, 9), age)
                firing_left[s_b] = min(firing_left.get(s_b, 9), age)

    # Act 4: Extended 3-wave Grand Finale (f48..f61)
    wave1_ages: dict[int, int] = {}
    wave2_ages: dict[int, int] = {}
    wave3_ages: dict[int, int] = {}
    if 48 <= frame <= 54:
        for s in range(1, 9):
            a1 = frame - (48 + (0 if s % 2 == 1 else 1))
            if 0 <= a1 <= 5:
                wave1_ages[s] = a1
                if a1 in (0, 1):
                    firing_left[s] = a1
                    firing_right[s] = a1
    if 52 <= frame <= 58:
        for s in range(1, 9):
            a2 = frame - (52 + (0 if s in (1, 3, 5, 7) else 1))
            if 0 <= a2 <= 5:
                wave2_ages[s] = a2
                if a2 in (0, 1):
                    firing_left[s] = a2
                    firing_right[s] = a2
    if 56 <= frame <= 62:
        for s in range(1, 9):
            a3 = frame - (56 + (0 if s in (1, 2, 7, 8) else 1))
            if 0 <= a3 <= 5:
                wave3_ages[s] = a3
                if a3 in (0, 1):
                    firing_left[s] = a3
                    firing_right[s] = a3

    if frame in (36, 37, 38, 48, 49, 52, 53, 56, 57, 58):
        spire_lit = True

    # 3. Draw Taipei 101 tower
    draw_tower(chars, cols, frame, firing_left, firing_right, spine_pulse_row, spire_lit, festive_glow)

    # 4. Act 1 — Extended Countdown 5..4..3..2..1..0! + welcome rockets
    if frame <= 11:
        digit = max(0, 5 - frame // 2)
        d_cls = "ww" if frame in (10, 11) else "wg"
        for i, row_txt in enumerate(COUNTDOWN_ART[digit]):
            put_centered(chars, cols, 4 + i, row_txt, d_cls)
        if frame in (10, 11):
            put_centered(chars, cols, 3, "*   .   *   .   *", "g")
            put_centered(chars, cols, 7, "*   .   *   .   *", "o")

    draw_rocket_and_burst(chars, cols, frame, 8, 11, 16, 25, 11, "g", "ww", "gd", seed=101)
    draw_rocket_and_burst(chars, cols, frame, 8, 11, 80, 24, 11, "c", "ww", "cd", seed=102)

    # 5. Act 2 — Layer-by-layer parabolic fireworks (reverse order so lower flashes stay crisp)
    for s in range(8, 0, -1):
        launch_f = 12 + (s - 1) * 3
        age = frame - launch_f
        if 0 <= age <= 5:
            draw_segment_firework(chars, cols, s, age, seed=1000 + s * 97 + age * 13)

    # 3 high-altitude double-ring sky rockets during Act 2
    draw_rocket_and_burst(chars, cols, frame, 14, 17, 15, 25, 7, "m", "ww", "md", seed=201, double_ring=True)
    draw_rocket_and_burst(chars, cols, frame, 20, 23, 81, 24, 7, "e", "g", "ed", seed=202, double_ring=True)
    draw_rocket_and_burst(chars, cols, frame, 26, 29, 20, 25, 6, "c", "ww", "cd", seed=203, double_ring=True)

    # 6. Act 3 — Spire Palm Fountain, Double Criss-Cross Spiral & Aerial Peonies
    if 36 <= frame <= 43:
        draw_spire_fountain(chars, cols, frame - 36, seed=2400 + frame * 31)
    for lf, seg, side in spiral_events:
        age = frame - lf
        if 0 <= age <= 4:
            draw_segment_firework(
                chars, cols, seg, age, seed=3000 + seg * 71 + age * 19 + lf, side_filter=side
            )

    draw_starburst(chars, cols, 5, 19, frame - 36, "c", "ww", "cd", seed=3101, double_ring=True)
    draw_starburst(chars, cols, 5, 77, frame - 36, "r", "g", "rd", seed=3102, double_ring=True)
    draw_starburst(chars, cols, 9, 10, frame - 39, "g", "ww", "gd", seed=3103)
    draw_starburst(chars, cols, 9, 86, frame - 39, "p", "c", "pd", seed=3104)

    # 7. Act 4 — 3-Wave GRAND FINALE (reverse segment order so flashes stay crisp)
    for s in range(8, 0, -1):
        a1 = wave1_ages.get(s)
        if a1 is not None:
            draw_segment_firework(chars, cols, s, a1, seed=4000 + s * 53 + a1 * 17, intense=True)
        a2 = wave2_ages.get(s)
        if a2 is not None:
            w2_col = ("r", "ww", "rd") if s % 2 == 1 else ("c", "ww", "cd")
            draw_segment_firework(
                chars, cols, s, a2, seed=4500 + s * 47 + a2 * 19, color_override=w2_col, intense=True
            )
        a3 = wave3_ages.get(s)
        if a3 is not None:
            draw_segment_firework(
                chars, cols, s, a3, seed=5000 + s * 61 + a3 * 23, color_override=("g", "ww", "gd"), intense=True
            )

    if 48 <= frame <= 55:
        draw_spire_fountain(chars, cols, frame - 48, seed=4600 + frame * 17)
        draw_starburst(chars, cols, 5, 16, frame - 48, "g", "ww", "gd", seed=4601, double_ring=True)
        draw_starburst(chars, cols, 5, 80, frame - 48, "m", "ww", "md", seed=4602, double_ring=True)
        draw_starburst(chars, cols, 9, 27, frame - 49, "e", "g", "ed", seed=4603)
        draw_starburst(chars, cols, 9, 69, frame - 49, "o", "ww", "od", seed=4604)

    if 52 <= frame <= 58:
        draw_starburst(chars, cols, 6, 22, frame - 52, "c", "ww", "cd", seed=5101, double_ring=True)
        draw_starburst(chars, cols, 6, 74, frame - 52, "r", "ww", "rd", seed=5102, double_ring=True)

    if 56 <= frame <= 63:
        draw_spire_fountain(chars, cols, frame - 56, seed=5500 + frame * 29)
        draw_starburst(chars, cols, 6, 13, frame - 56, "g", "ww", "gd", seed=5601, double_ring=True)
        draw_starburst(chars, cols, 6, 83, frame - 56, "g", "ww", "gd", seed=5602, double_ring=True)

    # 8. Act 5 — Golden Willow Rain Fade-Out (f62..f66)
    if 62 <= frame <= 66:
        draw_willow_rain(chars, cols, frame, 62, drops)

    # 9. Framed ASCII Banner (f36..f66, dims on f65..f66 before scrolls drop)
    if 36 <= frame <= 64:
        top_txt = ". * .  ===========================  . * ."
        mid_txt = " * *   *  HAPPY NEW YEAR  2 0 2 7  *   * "
        bot_txt = ". * .  ====   TAIPEI  1 0 1   ====  . * ."
        b1, b2, b3 = ("g", "ww", "c") if frame % 2 == 0 else ("c", "wg", "g")
        put_centered(chars, cols, 1, top_txt, b1)
        put_centered(chars, cols, 2, mid_txt, b2)
        put_centered(chars, cols, 3, bot_txt, b3)
    elif frame in (65, 66):
        put_centered(chars, cols, 1, ". . .  ---------------------------  . . .", "gd")
        put_centered(chars, cols, 2, "  .    *  HAPPY NEW YEAR  2 0 2 7  *    .", "gd")
        put_centered(chars, cols, 3, ". . .  ----   TAIPEI  1 0 1   ----  . . .", "cd")

    # 10. Sparkles around scrolls in Act 6
    draw_scroll_sparkles(chars, cols, frame)

    # 11. Horizon line (row 35) & dynamic waterfront reflection band (row 36)
    active_colors = ["gd", "cd", "rd", "md", "ed", "od"]
    is_show = 11 <= frame <= 66
    for c in range(W):
        put_raw(chars, cols, 35, c, "=" if (is_show and (frame + c) % 5 == 0) else "-", "h")
        if is_show and (frame * 3 + c) % 4 != 0:
            refl_cls = active_colors[(c // 8 + frame) % len(active_colors)]
            if 56 <= frame <= 64:
                refl_cls = "g" if (c + frame) % 3 == 0 else "gd"
            rch = "~" if (c + frame) % 2 == 0 else ("=" if c % 5 == 0 else ".")
            put_raw(chars, cols, 36, c, rch, refl_cls)
        elif festive_glow and (c + frame) % 3 == 0:
            put_raw(chars, cols, 36, c, "~" if c % 2 == 0 else ".", "gd")
        elif (c + frame) % 6 == 0:
            put_raw(chars, cols, 36, c, ".", "sd")

    # 12. Live Animated Telemetry Footer (row 37)
    build_footer(chars, cols, frame)

    # 13. Act 6 SVG Overlay — Dual Hanging Scrolls & Top Horizontal Lintel Plaque
    overlays: list[str] = []
    sc_state = get_scroll_state(frame)
    if sc_state is not None:
        top_y, h_scroll, show_lintel = sc_state
        overlays.extend(render_scroll_svg(SCROLL_LEFT_CX, SCROLL_LEFT_CHARS, top_y, h_scroll, frame))
        overlays.extend(render_scroll_svg(SCROLL_RIGHT_CX, SCROLL_RIGHT_CHARS, top_y, h_scroll, frame))
        if show_lintel:
            overlays.extend(render_lintel_svg())

    return chars, cols, overlays


def render_row_svg(r: int, row_chars: list[str], row_cols: list[str]) -> str:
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
        if row_chars[i] == " " and cls == "":
            j = i + 1
            while j < end and row_chars[j] == " " and row_cols[j] == "":
                j += 1
            parts.append(" " * (j - i))
            i = j
            continue

        j = i + 1
        while j < end:
            if row_cols[j] == cls:
                j += 1
            elif row_chars[j] == " ":
                k = j
                while k < end and row_chars[k] == " ":
                    k += 1
                if k < end and row_cols[k] == cls:
                    j = k
                else:
                    break
            else:
                break
        seg_text = html.escape("".join(row_chars[i:j]), quote=False)
        if cls:
            parts.append(f'<tspan class="{cls}">{seg_text}</tspan>')
        else:
            parts.append(seg_text)
        i = j

    return f'    <text x="{TEXT_X}" y="{y:.1f}" class="a">{"".join(parts)}</text>'


def generate_all_frames() -> list[tuple[list[list[str]], list[list[str]], list[str]]]:
    star_rng = random.Random(202702)
    stars: list[tuple[int, int, int, str]] = []
    while len(stars) < 55:
        r = star_rng.randint(0, 24)
        c = star_rng.randint(1, W - 2)
        if r >= 8 and CX - 10 <= c <= CX + 10:
            continue
        if 1 <= r <= 5 and 4 <= c <= 10:
            continue
        stars.append((r, c, star_rng.randint(0, 11), star_rng.choice([".", ".", "+", "*"])))

    drop_rng = random.Random(101202702)
    drops: list[tuple[int, int, str, str]] = []
    for _ in range(135):
        base_r = drop_rng.randint(3, 22)
        c = drop_rng.randint(2, W - 3)
        ch = drop_rng.choice(["|", ":", ".", ".", "'", ",", "*"])
        cls = drop_rng.choice(["g", "g", "g", "o", "c", "r", "ww"])
        drops.append((base_r, c, ch, cls))

    return [build_frame(f, stars, drops) for f in range(NUM_FRAMES)]


def build_svg(frames: list[tuple[list[list[str]], list[list[str]], list[str]]]) -> str:
    cls_css = "\n".join(f"    .{k} {{ fill: {v}; }}" for k, v in PALETTE.items())
    delay_css = "\n".join(
        f"    .f{f} {{ animation-delay: {f * FRAME_DUR:.2f}s; }}" for f in range(NUM_FRAMES)
    )
    pct = 100.0 / NUM_FRAMES  # 1.0%

    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {SVG_W} {SVG_H}" width="{SVG_W}" height="{SVG_H}" xml:space="preserve" role="img" aria-label="Taipei 101 New Year 2027 Fireworks and Scrolls Animation">',
        "  <defs>",
        '    <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">',
        '      <stop offset="0%" stop-color="#050812"/>',
        '      <stop offset="60%" stop-color="#0a1226"/>',
        '      <stop offset="100%" stop-color="#121e38"/>',
        "    </linearGradient>",
        '    <radialGradient id="glow" cx="50%" cy="62%" r="48%">',
        '      <stop offset="0%" stop-color="#f59e0b" stop-opacity="0.16"/>',
        '      <stop offset="45%" stop-color="#3b82f6" stop-opacity="0.09"/>',
        '      <stop offset="100%" stop-color="#050812" stop-opacity="0"/>',
        "    </radialGradient>",
        '    <linearGradient id="parch" x1="0" y1="0" x2="1" y2="0">',
        '      <stop offset="0%" stop-color="#7f1d1d"/>',
        '      <stop offset="50%" stop-color="#b91c1c"/>',
        '      <stop offset="100%" stop-color="#7f1d1d"/>',
        "    </linearGradient>",
        "  </defs>",
        "  <style>",
        "    .bg { fill: url(#sky); stroke: #30363d; stroke-width: 1.5; }",
        "    .gl { fill: url(#glow); }",
        "    .tb { fill: #161b22; }",
        "    .dv { stroke: #30363d; stroke-width: 1; }",
        "    .tt { font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace; font-size: 12px; fill: #8b949e; text-anchor: middle; }",
        f"    .a {{ font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace; font-size: {FONT_SIZE}px; white-space: pre; }}",
        "    .sp { fill: url(#parch); stroke: #f59e0b; stroke-width: 2; }",
        "    .si { fill: none; stroke: #fde047; stroke-width: 1; opacity: 0.78; }",
        "    .sr { fill: #78350f; stroke: #451a03; stroke-width: 0.8; }",
        "    .se { fill: #f59e0b; }",
        "    .sc { stroke: #fbbf24; stroke-width: 1.8; fill: none; }",
        "    .st { stroke: #fde047; stroke-width: 2; stroke-linecap: round; }",
        '    .cjk { font-family: "Noto Serif TC", "PMingLiU", "PingFang TC", "Microsoft JhengHei", "Hiragino Mincho ProN", serif; font-size: 44px; font-weight: 700; fill: #fde047; text-anchor: middle; stroke: #78350f; stroke-width: 0.6; }',
        '    .cjk-h { font-family: "Noto Serif TC", "PMingLiU", "PingFang TC", "Microsoft JhengHei", "Hiragino Mincho ProN", serif; font-size: 22px; font-weight: 700; fill: #fde047; text-anchor: middle; }',
        cls_css,
        "    .fr { opacity: 0; animation: p " + f"{TOTAL_DUR:.1f}" + "s steps(1, end) infinite; }",
        delay_css,
        "    @keyframes p { 0% { opacity: 1; } " + f"{pct:.1f}%" + " { opacity: 0; } 100% { opacity: 0; } }",
        "  </style>",
        "",
        f'  <rect class="bg" x="1" y="1" width="{SVG_W - 2}" height="{SVG_H - 2}" rx="12"/>',
        f'  <rect class="gl" x="2" y="33" width="{SVG_W - 4}" height="{SVG_H - 35}" rx="11"/>',
        f'  <path class="tb" d="M 13 1.75 H {SVG_W - 13} A 11.25 11.25 0 0 1 {SVG_W - 1.75} 13 V 32 H 1.75 V 13 A 11.25 11.25 0 0 1 13 1.75 Z"/>',
        f'  <line class="dv" x1="1" y1="32" x2="{SVG_W - 1}" y2="32"/>',
        '  <circle cx="20" cy="16" r="5" fill="#ff5f56"/>',
        '  <circle cx="36" cy="16" r="5" fill="#ffbd2e"/>',
        '  <circle cx="52" cy="16" r="5" fill="#27c93f"/>',
        f'  <text class="tt" x="{SVG_W // 2}" y="20">taipei101@newyear2027 - ~/fireworks-2027.sh</text>',
        "",
    ]

    for f_idx, (chars, cols, overlays) in enumerate(frames):
        lines.append(f'  <g class="fr f{f_idx}">')
        for r in range(H):
            row_svg = render_row_svg(r, chars[r], cols[r])
            if row_svg:
                lines.append(row_svg)
        lines.extend(overlays)
        lines.append("  </g>")

    lines.append("</svg>")
    return "\n".join(lines) + "\n"


def main() -> None:
    out_path = Path(__file__).resolve().parent / "taipei101-fireworks.svg"
    frames = generate_all_frames()
    svg_text = build_svg(frames)
    out_path.write_text(svg_text, encoding="utf-8")
    size_kb = out_path.stat().st_size / 1024
    print(f"Generated {out_path.name}: {NUM_FRAMES} frames ({TOTAL_DUR:.1f}s), {size_kb:.1f} KB")


if __name__ == "__main__":
    main()
