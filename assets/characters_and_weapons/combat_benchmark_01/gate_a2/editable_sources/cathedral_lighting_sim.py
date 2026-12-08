r"""
Gate A2 Offline Cathedral V7 Lighting & HD-2D Environment Composition Simulator.
STRICT DISCLOSURE:
  Cathedral V7 Godot project is NOT mounted on the local host (C:\ or D:\).
  Every scene rendered by this module is an EXPLICITLY LABELED offline composition / mock-up
  targeting the exact Cathedral V7 CAM B reference scale (~134.5px character screen height at
  1600x900 viewport, ~14.9% frame height) and evaluating all 5 mandatory lighting modes
  from Gate A2 Section 17.2:
    1. unlit_base
    2. neutral_white
    3. warm_candlelight
    4. cool_architectural_shadow
    5. mixed_gothic
"""
import math
from PIL import Image, ImageDraw, ImageFilter

def clamp(v: float, lo: float = 0.0, hi: float = 255.0) -> int:
    return int(max(lo, min(hi, round(v))))

def render_cathedral_backdrop(width: int, height: int, mode: str = "mixed_gothic") -> Image.Image:
    """
    Procedurally paints a grounded, atmospheric dark Gothic cathedral nave backdrop
    (pointed vaulted arches, fluted stone piers, recessed lancet windows, flagstones,
    wrought-iron candle stands, subtle volumetric shafts) calibrated for each lighting mode.
    """
    palettes = {
        "unlit_base": {
            "wall_top": (32, 34, 40),
            "wall_bot": (26, 28, 34),
            "pillar": (42, 45, 52),
            "pillar_hi": (56, 60, 70),
            "window": (48, 52, 62),
            "floor_a": (36, 38, 44),
            "floor_b": (28, 30, 36),
            "beam": None,
            "candle": False,
        },
        "neutral_white": {
            "wall_top": (44, 46, 50),
            "wall_bot": (34, 36, 40),
            "pillar": (58, 60, 66),
            "pillar_hi": (84, 88, 94),
            "window": (118, 122, 128),
            "floor_a": (52, 54, 58),
            "floor_b": (40, 42, 46),
            "beam": (210, 214, 220, 22),
            "candle": False,
        },
        "warm_candlelight": {
            "wall_top": (26, 18, 16),
            "wall_bot": (34, 22, 16),
            "pillar": (44, 29, 22),
            "pillar_hi": (88, 56, 32),
            "window": (38, 28, 26),
            "floor_a": (48, 32, 22),
            "floor_b": (32, 21, 16),
            "beam": (255, 168, 86, 28),
            "candle": True,
        },
        "cool_architectural_shadow": {
            "wall_top": (14, 19, 28),
            "wall_bot": (11, 15, 23),
            "pillar": (22, 29, 42),
            "pillar_hi": (44, 58, 80),
            "window": (74, 96, 128),
            "floor_a": (20, 26, 38),
            "floor_b": (14, 19, 28),
            "beam": (122, 158, 212, 30),
            "candle": False,
        },
        "mixed_gothic": {
            "wall_top": (15, 20, 30),
            "wall_bot": (22, 19, 24),
            "pillar": (26, 32, 44),
            "pillar_hi": (56, 66, 86),
            "window": (82, 108, 142),
            "floor_a": (34, 30, 34),
            "floor_b": (20, 22, 30),
            "beam": (132, 168, 222, 28),
            "candle": True,
        },
    }
    p = palettes[mode]
    img = Image.new("RGBA", (width, height), (*p["wall_top"], 255))
    draw = ImageDraw.Draw(img, "RGBA")

    horizon_y = int(height * 0.72)

    # Vertical background wall gradient
    for y in range(horizon_y):
        t = y / max(1, horizon_y)
        r = clamp(p["wall_top"][0] * (1 - t) + p["wall_bot"][0] * t)
        g = clamp(p["wall_top"][1] * (1 - t) + p["wall_bot"][1] * t)
        b = clamp(p["wall_top"][2] * (1 - t) + p["wall_bot"][2] * t)
        draw.line([(0, y), (width, y)], fill=(r, g, b, 255))

    if mode != "unlit_base":
        # Gothic arched bays & recessed lancet windows
        n_bays = 3
        bay_w = width / n_bays
        beam_layer = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        bdraw = ImageDraw.Draw(beam_layer, "RGBA")
        for i in range(n_bays):
            bx = int(i * bay_w)
            cx = int((i + 0.5) * bay_w)
            win_w = int(bay_w * 0.34)
            win_top = int(height * 0.14)
            win_bot = int(height * 0.54)
            # Outer arch recess
            draw.rectangle([cx - win_w // 2 - 12, win_top + 28, cx + win_w // 2 + 12, win_bot + 10], fill=(10, 12, 18, 120))
            # Lancet window glow
            draw.pieslice([cx - win_w // 2, win_top, cx + win_w // 2, win_top + win_w], 180, 360, fill=(*p["window"], 175))
            draw.rectangle([cx - win_w // 2, win_top + win_w // 2, cx + win_w // 2, win_bot], fill=(*p["window"], 175))
            # Mullion tracery
            draw.rectangle([cx - 3, win_top + 12, cx + 3, win_bot], fill=(*p["pillar"], 255))
            draw.rectangle([cx - win_w // 2, (win_top + win_bot) // 2, cx + win_w // 2, (win_top + win_bot) // 2 + 4], fill=(*p["pillar"], 255))

            # Soft volumetric light beam diagonal from window (blurred for atmospheric HD-2D look!)
            if p["beam"]:
                poly = [
                    (cx - win_w // 2, win_bot),
                    (cx + win_w // 2, win_bot),
                    (cx + win_w // 2 - int(width * 0.14), height),
                    (cx - win_w // 2 - int(width * 0.18), height),
                ]
                bdraw.polygon(poly, fill=(p["beam"][0], p["beam"][1], p["beam"][2], 42))

        if p["beam"]:
            beam_layer = beam_layer.filter(ImageFilter.GaussianBlur(radius=22))
            img = Image.alpha_composite(img, beam_layer)
            draw = ImageDraw.Draw(img, "RGBA")

        # Fluted Gothic stone piers between bays
        pier_w = max(24, int(width * 0.06))
        for i in range(n_bays + 1):
            px = int(i * bay_w) - pier_w // 2
            draw.rectangle([px, 0, px + pier_w, horizon_y + 12], fill=(*p["pillar"], 255))
            # Fluting highlights
            draw.rectangle([px + 4, 0, px + 9, horizon_y + 12], fill=(*p["pillar_hi"], 160))
            draw.rectangle([px + pier_w - 8, 0, px + pier_w - 3, horizon_y + 12], fill=(8, 10, 14, 150))
            # Pier plinth
            draw.rectangle([px - 8, horizon_y - 16, px + pier_w + 8, horizon_y + 14], fill=(*p["pillar_hi"], 210))

        # Horizontal stone course lines on back wall
        for y in range(20, horizon_y, 28):
            draw.line([(0, y), (width, y)], fill=(8, 10, 14, 50), width=1)

    # Cathedral stone flagstone floor (perspective grid matching CAM B elevated 3/4 oblique)
    draw.rectangle([0, horizon_y, width, height], fill=(*p["floor_b"], 255))
    rows = 7
    for r_idx in range(rows):
        t0 = (r_idx / rows) ** 1.55
        t1 = ((r_idx + 1) / rows) ** 1.55
        y0 = int(horizon_y + t0 * (height - horizon_y))
        y1 = int(horizon_y + t1 * (height - horizon_y))
        col = p["floor_a"] if (r_idx % 2 == 0) else p["floor_b"]
        draw.rectangle([0, y0, width, y1], fill=(*col, 255))
        draw.line([(0, y0), (width, y0)], fill=(10, 11, 15, 130), width=1)

    if mode != "unlit_base":
        # Perspective tile seams
        vp_x = width // 2
        for k in range(-8, 9):
            x_bot = vp_x + int(k * width * 0.14)
            x_top = vp_x + int(k * width * 0.055)
            draw.line([(x_top, horizon_y), (x_bot, height)], fill=(10, 12, 16, 110), width=1)

    # Warm candle stand & soft warm radial glow on left-foreground for Warm / Mixed Gothic
    if p["candle"]:
        glow_layer = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        gdraw = ImageDraw.Draw(glow_layer, "RGBA")
        cx_candle = int(width * 0.18)
        cy_candle = int(horizon_y - height * 0.14)
        # Candle stand iron post
        draw.rectangle([cx_candle - 3, cy_candle + 8, cx_candle + 3, horizon_y + 18], fill=(18, 16, 20, 255))
        draw.rectangle([cx_candle - 14, cy_candle + 6, cx_candle + 14, cy_candle + 11], fill=(28, 22, 20, 255))
        # Wax candles
        for dx in (-9, 0, 9):
            draw.rectangle([cx_candle + dx - 2, cy_candle - 6, cx_candle + dx + 2, cy_candle + 6], fill=(214, 198, 168, 255))
            draw.ellipse([cx_candle + dx - 3, cy_candle - 13, cx_candle + dx + 3, cy_candle - 5], fill=(255, 228, 145, 255))
        # Radial warm aura
        max_r = int(width * 0.45)
        for rad in range(max_r, 10, -14):
            alpha = int(14 * (1.0 - rad / max_r) ** 1.6)
            gdraw.ellipse([cx_candle - rad, cy_candle - rad, cx_candle + rad, cy_candle + rad], fill=(255, 164, 74, alpha))
        glow_layer = glow_layer.filter(ImageFilter.GaussianBlur(radius=14))
        img = Image.alpha_composite(img, glow_layer)

    return img.convert("RGB")

def apply_sprite_lighting(sprite: Image.Image, mode: str) -> Image.Image:
    """
    Applies physically inspired per-pixel HD-2D lighting response (directional key + rim +
    ambient fill) WITHOUT blurring pixels or altering alpha silhouette.
    """
    src = sprite.convert("RGBA")
    if mode == "unlit_base":
        return src.copy()

    w, h = src.size
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    sp = src.load()
    op = out.load()

    # Lighting parameters per mode: (ambient_rgb, key_rgb, key_dir_xy, rim_rgb, rim_side)
    # key_dir_xy: direction light travels FROM: (-1, -0.4) means from left-top
    configs = {
        "neutral_white": {
            "mult": (1.02, 1.02, 1.03),
            "add": (4, 4, 5),
            "left_rim": (18, 18, 20),
            "right_rim": (10, 10, 12),
            "top_rim": (20, 20, 22),
            "shadow_bias": 0.96,
        },
        "warm_candlelight": {
            "mult": (1.16, 0.97, 0.78),
            "add": (14, 6, -4),
            "left_rim": (68, 42, 16),
            "right_rim": (-10, -10, -6),
            "top_rim": (28, 18, 8),
            "shadow_bias": 0.88,
        },
        "cool_architectural_shadow": {
            "mult": (0.80, 0.90, 1.12),
            "add": (-4, 2, 14),
            "left_rim": (8, 14, 26),
            "right_rim": (34, 50, 74),
            "top_rim": (26, 38, 60),
            "shadow_bias": 0.84,
        },
        "mixed_gothic": {
            "mult": (1.03, 0.96, 0.98),
            "add": (6, 3, 6),
            "left_rim": (64, 38, 14),      # Warm candlelight from left-front
            "right_rim": (28, 44, 70),     # Cool moonlight/stone fill from right-back
            "top_rim": (24, 32, 46),       # High clerestory cool skylight
            "shadow_bias": 0.90,
        },
    }
    cfg = configs[mode]

    # Compute pixel-accurate 1px silhouette edge detection for crisp HD-2D rim lighting
    for y in range(h):
        for x in range(w):
            r, g, b, a = sp[x, y]
            if a == 0:
                continue

            lum = (0.2126 * r + 0.7152 * g + 0.0722 * b) / 255.0
            # Metallic/specular proxy: high-luminance cool/neutral pixels catch sharper rim light
            is_metallic_hi = 1.35 if (lum > 0.45 and abs(r - b) < 35) else 0.9

            # Detect exposed edges (left, right, top) for directional rim catch
            left_edge = (x == 0 or sp[x - 1, y][3] == 0) or (x > 1 and sp[x - 2, y][3] == 0)
            right_edge = (x == w - 1 or sp[x + 1, y][3] == 0) or (x < w - 2 and sp[x + 2, y][3] == 0)
            top_edge = (y == 0 or sp[x, y - 1][3] == 0)

            # Subtle horizontal shading gradient matching light direction
            nx = (x / max(1, w - 1))  # 0=left, 1=right
            if mode == "warm_candlelight":
                grad = 1.10 - 0.24 * nx
            elif mode == "cool_architectural_shadow":
                grad = 0.88 + 0.18 * nx
            elif mode == "mixed_gothic":
                grad = 1.04 - 0.08 * nx
            else:
                grad = 1.0

            nr = r * cfg["mult"][0] * grad + cfg["add"][0]
            ng = g * cfg["mult"][1] * grad + cfg["add"][1]
            nb = b * cfg["mult"][2] * grad + cfg["add"][2]

            if left_edge:
                nr += cfg["left_rim"][0] * is_metallic_hi
                ng += cfg["left_rim"][1] * is_metallic_hi
                nb += cfg["left_rim"][2] * is_metallic_hi
            if right_edge:
                nr += cfg["right_rim"][0] * is_metallic_hi
                ng += cfg["right_rim"][1] * is_metallic_hi
                nb += cfg["right_rim"][2] * is_metallic_hi
            if top_edge:
                nr += cfg["top_rim"][0] * is_metallic_hi
                ng += cfg["top_rim"][1] * is_metallic_hi
                nb += cfg["top_rim"][2] * is_metallic_hi

            op[x, y] = (clamp(nr), clamp(ng), clamp(nb), a)

    return out

def composite_with_ground_shadow(bg_rgb: Image.Image, sprite_rgba: Image.Image, foot_x: int, foot_y: int, scale: float = 1.0, mode: str = "mixed_gothic") -> Image.Image:
    """
    Composites a pixel sprite onto a Cathedral backdrop at exact foot pivot (foot_x, foot_y)
    using NEAREST scaling (zero blurry bilinear smear) + soft grounded HD-2D shadow ellipse.
    """
    canvas = bg_rgb.convert("RGBA")
    lit = apply_sprite_lighting(sprite_rgba, mode)

    if abs(scale - 1.0) > 1e-4:
        nw = max(1, int(round(lit.width * scale)))
        nh = max(1, int(round(lit.height * scale)))
        lit = lit.resize((nw, nh), Image.Resampling.NEAREST)

    # Locate bottom-most opaque pixel in scaled sprite for exact foot-to-floor grounding
    bbox = lit.getbbox()
    if bbox is None:
        return canvas.convert("RGB")
    eff_w = bbox[2] - bbox[0]
    cx_sprite = (bbox[0] + bbox[2]) // 2
    bottom_y = bbox[3]

    # Ground shadow ellipse (skip for unlit_base)
    if mode != "unlit_base":
        sh = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
        sd = ImageDraw.Draw(sh, "RGBA")
        rx = max(12, int(eff_w * 0.42))
        ry = max(5, int(eff_w * 0.12))
        offset_x = 8 if mode in ("warm_candlelight", "mixed_gothic") else (-6 if mode == "cool_architectural_shadow" else 0)
        sd.ellipse([foot_x + offset_x - rx, foot_y - ry, foot_x + offset_x + rx, foot_y + ry], fill=(6, 7, 10, 145))
        sh = sh.filter(ImageFilter.GaussianBlur(radius=4))
        canvas = Image.alpha_composite(canvas, sh)

    paste_x = foot_x - cx_sprite
    paste_y = foot_y - bottom_y
    canvas.alpha_composite(lit, dest=(paste_x, paste_y))
    return canvas.convert("RGB")
