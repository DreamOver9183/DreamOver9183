"""Generate a rich 50-frame pure-CSS ASCII SVG animation of Taipei 101 New Year 2027 fireworks."""

from __future__ import annotations

import html
import random
from pathlib import Path

W = 96
H = 38
CX = 48
NUM_FRAMES = 50
FRAME_DUR = 0.20
TOTAL_DUR = NUM_FRAMES * FRAME_DUR  # 10.0s

FONT_SIZE = 13
TEXT_X = 34
TEXT_Y0 = 54.0
LINE_H = 15.6

SVG_W = 820
SVG_H = 650

# Short 1-2 char CSS class names to keep 50-frame SVG compact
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
    # Left Xinyi district silhouettes
    left_buildings = [
        (1, 5, 30),
        (5, 9, 27),
        (9, 13, 29),
        (13, 18, 26),
        (18, 22, 31),
    ]
    # Right silhouettes (skip cols 75..83 which is Nan Shan Plaza)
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
    # Sloped crown rows 25..28, body rows 29..34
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
) -> None:
    # Pulsing aviation beacon at spire tip (row 9)
    if spire_lit:
        put(chars, cols, 9, CX, "*", "ww")
    else:
        beacon_cls = "r" if (frame % 4 in (0, 1)) else "rd"
        put(chars, cols, 9, CX, "*", beacon_cls)

    # Spire & Observatory (rows 10..14)
    for r, text in SPIRE_LINES:
        c0 = CX - len(text) // 2
        for i, ch in enumerate(text):
            c = c0 + i
            if spire_lit:
                cls = "ww" if ch in ("|", "#") else "wg"
            elif spine_pulse_row is not None and abs(r - spine_pulse_row) <= 1 and ch in ("|", "#"):
                cls = "wg"
            elif ch == ":":
                cls = "w" if (frame + r + c) % 5 != 0 else "wg"
            elif ch == "#":
                cls = "wg"
            else:
                cls = "th"
            put(chars, cols, r, c, ch, cls)

    # 8 bamboo segments (1 = bottom rows 29-30, 8 = top rows 15-16)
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
                elif ch == "#":
                    cls = "wg" if (frame + s) % 3 == 0 else "w"
                elif ch == ":":
                    # Subtle twinkling LED facade
                    cls = "wg" if (frame + s * 3 + c) % 13 == 0 else "w"
                elif is_spine:
                    cls = "th"
                else:
                    cls = "t"
                put(chars, cols, r, c, ch, cls)

    # 4-row flared pedestal base (rows 31..34)
    for r, text in BASE_LINES:
        c0 = CX - len(text) // 2
        for i, ch in enumerate(text):
            c = c0 + i
            if spine_pulse_row is not None and abs(r - spine_pulse_row) <= 1 and ch in ("|", "["):
                cls = "wg"
            elif ch in ("=", ":"):
                cls = "w" if (frame + c) % 7 != 0 else "wg"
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
    side_filter: int | None = None,  # -1 = left only, 1 = right only, None = both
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
            put(chars, cols, top_r - 1, start_c + side * 3, "*" if side == 1 else "*", primary)
            put(chars, cols, bot_r, start_c + side * 1, "*" if side == 1 else "*", secondary)
            put(chars, cols, bot_r + 1, start_c + side * 2, "\\" if side == 1 else "/", primary)

    elif age == 1:
        # Fast upward-arcing fan jets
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
        # Huge lush fan plume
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
            # Crisp glowing tips at outer edge
            tip_c = start_c + side * (max_d - 1)
            for dr in (-1, 0, 1):
                put(chars, cols, top_r + dr, tip_c + rng.choice([0, side]), rng.choice(["*", "+"]), "ww")

    elif age == 3:
        # Secondary crackle sub-bursts + sparks curving downward
        max_d = 33 if intense else 29
        for side, start_c in sides:
            # 2 crisp crackle bursts in outer zone
            for center_d, center_dr in ((max_d - 12, -1), (max_d - 5, 1)):
                cc = start_c + side * center_d
                cr = top_r + center_dr
                put(chars, cols, cr, cc, "*", "ww")
                put(chars, cols, cr, cc - 1, "+", secondary)
                put(chars, cols, cr, cc + 1, "+", secondary)
                put(chars, cols, cr - 1, cc, ".", primary)
                put(chars, cols, cr + 1, cc, ":", primary)
            # General sparkling plume beginning to droop
            for _ in range(34 if intense else 24):
                d = rng.randint(6, max_d)
                dr = rng.choice([-2, -1, 0, 1, 1, 2])
                ch = rng.choice(["*", "+", ":", ".", ",", "'"])
                cls = primary if ch in ("*", "+") else (secondary if ch == ":" else dim)
                put(chars, cols, top_r + dr, start_c + side * d, ch, cls)

    elif age == 4:
        # Weeping-willow drooping trails
        max_d = 34 if intense else 30
        for side, start_c in sides:
            for _ in range(28 if intense else 18):
                d = rng.randint(8, max_d)
                dr = rng.choice([0, 1, 1, 2, 2, 3])
                ch = rng.choice(["|", ":", ".", "'", ","])
                cls = primary if (ch == "|" and rng.random() < 0.4) else dim
                put(chars, cols, top_r + dr, start_c + side * d, ch, cls)

    elif age == 5:
        # Delicate lingering stardust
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
    # Rising trail
    if start_f <= frame < burst_f:
        prog = (frame - start_f + 1) / (burst_f - start_f + 1)
        head_r = round(start_r + (burst_r - start_r) * prog)
        put(chars, cols, head_r, col, "^", "ww")
        for tr in range(1, 4):
            rr = head_r + tr
            if rr <= start_r:
                put(chars, cols, rr, col, "|" if tr == 1 else ":", primary if tr == 1 else dim)
    # Expanding starburst / double-ring peony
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
    # Keep fountain in rows 4..9 so it sits right below the banner (rows 1..3)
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
    drops: list[tuple[int, int, str, str]],
) -> None:
    t = frame - 42
    if t < 0:
        return
    ratio = max(0.0, 1.0 - max(0, t - 1) / 6.5)
    visible = int(len(drops) * ratio)
    for idx in range(visible):
        base_r, c, ch, cls = drops[idx]
        r = base_r + t
        if 4 <= r < 35:
            # Don't overwrite solid center of Taipei 101
            if 10 <= r <= 34 and (CX - 6 <= c <= CX + 6):
                continue
            if t <= 2:
                out_ch, out_cls = ch, cls
            elif t <= 4:
                out_ch = ":" if ch == "|" else ch
                out_cls = "gd" if cls in ("g", "ww", "o") else ("cd" if cls == "c" else "rd")
            else:
                out_ch = "." if idx % 2 == 0 else "'"
                out_cls = "gd" if cls in ("g", "ww", "o") else "sd"
            put(chars, cols, r, c, out_ch, out_cls)


def build_footer(chars: list[list[str]], cols: list[list[str]], frame: int) -> None:
    # Fill 10-slot progress bar
    if frame <= 7:
        filled = 1 + frame // 4
        phase = "COUNTDOWN...        "
    elif frame <= 23:
        layer = (frame - 8) // 2 + 1
        filled = 2 + (layer * 4) // 8
        phase = f"LAYER-BY-LAYER {layer}/8  "
    elif frame <= 31:
        filled = 7 + (frame - 24) // 6
        phase = "SPIRE & SPIRAL SHOW "
    elif frame <= 41:
        filled = 10
        phase = "GRAND FINALE 2027!! "
    else:
        filled = 10
        phase = "HAPPY NEW YEAR 2027 "

    bar_char = "=" if frame >= 42 else "#"
    bar = bar_char * filled + "-" * (10 - filled)
    left = "  TAIPEI 101 NYE "
    yr = "2027"
    mid = f" | [{bar}] "
    right = " | @DreamOver9183"
    line = left + yr + mid + phase + right

    put_raw(chars, cols, 37, 0, line, "f")
    put_raw(chars, cols, 37, len(left), yr, "fa")
    # Highlight progress bar fill
    bar_start = len(left) + len(yr) + 4
    put_raw(chars, cols, 37, bar_start, bar_char * filled, "c" if frame < 32 else "fa")


def build_frame(
    frame: int,
    stars: list[tuple[int, int, int, str]],
    drops: list[tuple[int, int, str, str]],
) -> tuple[list[list[str]], list[list[str]]]:
    chars, cols = new_grid()

    # 1. Backdrop sky elements (moon, stars, Xinyi skyline)
    draw_moon(chars, cols)
    draw_stars(chars, cols, frame, stars)
    draw_skyline(chars, cols, frame)

    # 2. Compute tower illumination states
    firing_left: dict[int, int] = {}
    firing_right: dict[int, int] = {}
    spine_pulse_row: int | None = None
    spire_lit = False

    # Act 1: Rising LED energy pulse
    if 0 <= frame <= 7:
        spine_pulse_row = 34 - frame * 3

    # Act 2: Bottom-to-top layer-by-layer (f8..f22)
    for s in range(1, 9):
        launch_f = 8 + (s - 1) * 2
        age = frame - launch_f
        if 0 <= age <= 5:
            firing_left[s] = age
            firing_right[s] = age

    # Act 3: Criss-cross spiral wave descending (f24..f31)
    spiral_events: list[tuple[int, int, int]] = []  # (launch_f, seg, side)
    for i in range(8):
        seg = 8 - i
        side = -1 if i % 2 == 0 else 1
        lf = 24 + i
        spiral_events.append((lf, seg, side))
        age = frame - lf
        if 0 <= age <= 4:
            if side == -1:
                firing_left[seg] = min(firing_left.get(seg, 9), age)
            else:
                firing_right[seg] = min(firing_right.get(seg, 9), age)

    # Act 4: Two-wave Grand Finale
    wave1_ages: dict[int, int] = {}
    wave2_ages: dict[int, int] = {}
    if 32 <= frame <= 39:
        for s in range(1, 9):
            a1 = frame - (32 + (0 if s % 2 == 1 else 1))
            if 0 <= a1 <= 5:
                wave1_ages[s] = a1
                if a1 in (0, 1):
                    firing_left[s] = a1
                    firing_right[s] = a1
    if 36 <= frame <= 43:
        for s in range(1, 9):
            a2 = frame - (36 + (0 if s in (1, 2, 7, 8) else 1))
            if 0 <= a2 <= 5:
                wave2_ages[s] = a2
                if a2 in (0, 1):
                    firing_left[s] = a2
                    firing_right[s] = a2

    if frame in (24, 25, 26, 32, 33, 36, 37):
        spire_lit = True

    # 3. Draw Taipei 101 tower
    draw_tower(chars, cols, frame, firing_left, firing_right, spine_pulse_row, spire_lit)

    # 4. Act 1 — Big 3-row ASCII Countdown + welcome rockets
    if frame <= 7:
        digit = 3 if frame <= 1 else (2 if frame <= 3 else (1 if frame <= 5 else 0))
        d_cls = "ww" if frame in (6, 7) else "wg"
        for i, row_txt in enumerate(COUNTDOWN_ART[digit]):
            put_centered(chars, cols, 4 + i, row_txt, d_cls)
        if frame in (6, 7):
            put_centered(chars, cols, 3, "*   .   *   .   *", "g")
            put_centered(chars, cols, 7, "*   .   *   .   *", "o")

    # Welcome launch rockets from left/right skyline
    draw_rocket_and_burst(chars, cols, frame, 4, 7, 16, 25, 11, "g", "ww", "gd", seed=101)
    draw_rocket_and_burst(chars, cols, frame, 4, 7, 80, 24, 11, "c", "ww", "cd", seed=102)

    # 5. Act 2 — Signature Bottom-to-Top Layer-by-Layer Parabolic Fireworks
    for s in range(8, 0, -1):
        launch_f = 8 + (s - 1) * 2
        age = frame - launch_f
        if 0 <= age <= 5:
            draw_segment_firework(chars, cols, s, age, seed=1000 + s * 97 + age * 13)

    # High-altitude rockets during Act 2
    draw_rocket_and_burst(chars, cols, frame, 12, 15, 15, 25, 7, "m", "ww", "md", seed=201, double_ring=True)
    draw_rocket_and_burst(chars, cols, frame, 16, 19, 81, 24, 7, "e", "g", "ed", seed=202, double_ring=True)

    # 6. Act 3 — Spire Palm Fountain, Criss-Cross Spiral Wave & Double-Ring Peonies
    if 24 <= frame <= 31:
        draw_spire_fountain(chars, cols, frame - 24, seed=2400 + frame * 31)
    for lf, seg, side in spiral_events:
        age = frame - lf
        if 0 <= age <= 4:
            draw_segment_firework(
                chars, cols, seg, age, seed=3000 + seg * 71 + age * 19, side_filter=side
            )

    draw_starburst(chars, cols, 5, 19, frame - 24, "c", "ww", "cd", seed=3101, double_ring=True)
    draw_starburst(chars, cols, 5, 77, frame - 24, "r", "g", "rd", seed=3102, double_ring=True)
    draw_starburst(chars, cols, 9, 10, frame - 26, "g", "ww", "gd", seed=3103)
    draw_starburst(chars, cols, 9, 86, frame - 26, "p", "c", "pd", seed=3104)

    # 7. Act 4 — GRAND FINALE Two-Wave All-Layers Cascade
    for s in range(8, 0, -1):
        a1 = wave1_ages.get(s)
        if a1 is not None:
            draw_segment_firework(chars, cols, s, a1, seed=4000 + s * 53 + a1 * 17, intense=True)
        a2 = wave2_ages.get(s)
        if a2 is not None:
            draw_segment_firework(
                chars, cols, s, a2, seed=5000 + s * 61 + a2 * 23, color_override=("g", "ww", "gd"), intense=True
            )

    if 32 <= frame <= 39:
        draw_spire_fountain(chars, cols, frame - 32, seed=4500 + frame * 17)
        draw_starburst(chars, cols, 5, 16, frame - 32, "g", "ww", "gd", seed=4601, double_ring=True)
        draw_starburst(chars, cols, 5, 80, frame - 32, "m", "ww", "md", seed=4602, double_ring=True)
        draw_starburst(chars, cols, 9, 27, frame - 33, "e", "g", "ed", seed=4603)
        draw_starburst(chars, cols, 9, 69, frame - 33, "o", "ww", "od", seed=4604)

    if 36 <= frame <= 43:
        draw_spire_fountain(chars, cols, frame - 36, seed=5500 + frame * 29)
        draw_starburst(chars, cols, 6, 13, frame - 36, "g", "ww", "gd", seed=5601, double_ring=True)
        draw_starburst(chars, cols, 6, 83, frame - 36, "g", "ww", "gd", seed=5602, double_ring=True)

    # 8. Act 5 — Golden Weeping-Willow Rain
    if 42 <= frame <= 49:
        draw_willow_rain(chars, cols, frame, drops)

    # 9. Framed Glowing Banner (Acts 3, 4, early Act 5)
    if 24 <= frame <= 46:
        top_txt = ". * .  ===========================  . * ."
        mid_txt = " * *   *  HAPPY NEW YEAR  2 0 2 7  *   * "
        bot_txt = ". * .  ====   TAIPEI  1 0 1   ====  . * ."
        if frame % 2 == 0:
            b1, b2, b3 = "g", "ww", "c"
        else:
            b1, b2, b3 = "c", "wg", "g"
        put_centered(chars, cols, 1, top_txt, b1)
        put_centered(chars, cols, 2, mid_txt, b2)
        put_centered(chars, cols, 3, bot_txt, b3)
    elif frame == 47:
        put_centered(chars, cols, 1, ". . .  ---------------------------  . . .", "gd")
        put_centered(chars, cols, 2, "  .    *  HAPPY NEW YEAR  2 0 2 7  *    .", "gd")
        put_centered(chars, cols, 3, ". . .  ----   TAIPEI  1 0 1   ----  . . .", "cd")

    # 10. Horizon line (row 35) & dynamic waterfront reflection band (row 36)
    active_colors = ["gd", "cd", "rd", "md", "ed", "od"]
    is_show = 7 <= frame <= 44
    for c in range(W):
        put_raw(chars, cols, 35, c, "=" if (is_show and (frame + c) % 5 == 0) else "-", "h")
        if is_show and (frame * 3 + c) % 4 != 0:
            # Mirror glow stronger near tower and firework zones
            refl_cls = active_colors[(c // 8 + frame) % len(active_colors)]
            if 36 <= frame <= 42:
                refl_cls = "g" if (c + frame) % 3 == 0 else "gd"
            rch = "~" if (c + frame) % 2 == 0 else ("=" if c % 5 == 0 else ".")
            put_raw(chars, cols, 36, c, rch, refl_cls)
        elif (c + frame) % 6 == 0:
            put_raw(chars, cols, 36, c, ".", "sd")

    # 11. Live Animated Telemetry Footer (row 37)
    build_footer(chars, cols, frame)

    return chars, cols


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
        # Skip wrapping pure leading whitespace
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

    return f'    <text x="{TEXT_X}" y="{y:.1f}" xml:space="preserve">{"".join(parts)}</text>'


def generate_all_frames() -> list[tuple[list[list[str]], list[list[str]]]]:
    star_rng = random.Random(202701)
    stars: list[tuple[int, int, int, str]] = []
    while len(stars) < 55:
        r = star_rng.randint(0, 24)
        c = star_rng.randint(1, W - 2)
        if r >= 8 and CX - 10 <= c <= CX + 10:
            continue
        if 1 <= r <= 5 and 4 <= c <= 10:  # Keep moon area clear
            continue
        stars.append((r, c, star_rng.randint(0, 11), star_rng.choice([".", ".", "+", "*"])))

    drop_rng = random.Random(101202701)
    drops: list[tuple[int, int, str, str]] = []
    for _ in range(135):
        base_r = drop_rng.randint(3, 22)
        c = drop_rng.randint(2, W - 3)
        ch = drop_rng.choice(["|", ":", ".", ".", "'", ",", "*"])
        cls = drop_rng.choice(["g", "g", "g", "o", "c", "r", "ww"])
        drops.append((base_r, c, ch, cls))

    return [build_frame(f, stars, drops) for f in range(NUM_FRAMES)]


def build_svg(frames: list[tuple[list[list[str]], list[list[str]]]]) -> str:
    cls_css = "\n".join(f"    .{k} {{ fill: {v}; }}" for k, v in PALETTE.items())
    delay_css = "\n".join(
        f"    .f{f} {{ animation-delay: {f * FRAME_DUR:.2f}s; }}" for f in range(NUM_FRAMES)
    )
    pct = 100.0 / NUM_FRAMES  # 2.0%

    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {SVG_W} {SVG_H}" width="{SVG_W}" height="{SVG_H}" role="img" aria-label="Taipei 101 New Year 2027 Fireworks ASCII Animation">',
        "  <defs>",
        '    <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">',
        '      <stop offset="0%" stop-color="#050812" />',
        '      <stop offset="60%" stop-color="#0a1226" />',
        '      <stop offset="100%" stop-color="#121e38" />',
        "    </linearGradient>",
        '    <radialGradient id="glow" cx="50%" cy="62%" r="48%">',
        '      <stop offset="0%" stop-color="#f59e0b" stop-opacity="0.16" />',
        '      <stop offset="45%" stop-color="#3b82f6" stop-opacity="0.09" />',
        '      <stop offset="100%" stop-color="#050812" stop-opacity="0" />',
        "    </radialGradient>",
        "  </defs>",
        "  <style>",
        "    .bg { fill: url(#sky); stroke: #30363d; stroke-width: 1.5; }",
        "    .gl { fill: url(#glow); }",
        "    .tb { fill: #161b22; }",
        "    .dv { stroke: #30363d; stroke-width: 1; }",
        "    .tt {",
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
        "    .fr {",
        "      opacity: 0;",
        f"      animation: p {TOTAL_DUR:.1f}s steps(1, end) infinite;",
        "    }",
        delay_css,
        "    @keyframes p {",
        "      0% { opacity: 1; }",
        f"      {pct:.1f}% {{ opacity: 0; }}",
        "      100% { opacity: 0; }",
        "    }",
        "  </style>",
        "",
        f'  <rect class="bg" x="1" y="1" width="{SVG_W - 2}" height="{SVG_H - 2}" rx="12" />',
        f'  <rect class="gl" x="2" y="33" width="{SVG_W - 4}" height="{SVG_H - 35}" rx="11" />',
        f'  <path class="tb" d="M 13 1.75 H {SVG_W - 13} A 11.25 11.25 0 0 1 {SVG_W - 1.75} 13 V 32 H 1.75 V 13 A 11.25 11.25 0 0 1 13 1.75 Z" />',
        f'  <line class="dv" x1="1" y1="32" x2="{SVG_W - 1}" y2="32" />',
        '  <circle cx="20" cy="16" r="5" fill="#ff5f56" />',
        '  <circle cx="36" cy="16" r="5" fill="#ffbd2e" />',
        '  <circle cx="52" cy="16" r="5" fill="#27c93f" />',
        f'  <text class="tt" x="{SVG_W // 2}" y="20">taipei101@newyear2027 - ~/fireworks-show.sh</text>',
        "",
    ]

    for f_idx, (chars, cols) in enumerate(frames):
        lines.append(f'  <g class="fr f{f_idx}">')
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
