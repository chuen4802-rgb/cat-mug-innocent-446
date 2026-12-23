#!/usr/bin/env python3
"""The Cat Clearly Did Not Knock Over That Mug.

Pure-stdlib procedural illustration: a wide-eyed, perfectly innocent tabby
sits bolt upright on a kitchen table beside a toppled mug and a spreading
coffee puddle. Rendered with scanline shape fills + 1px edge blending,
written as a 1024x1024 PNG to /output/entry.png.
"""
import math
import os
import struct
import zlib

W = H = 1024
buf = bytearray(W * H * 3)


def clamp(v, a=0, b=255):
    return a if v < a else b if v > b else int(v)


def mix(c1, c2, t):
    return tuple(clamp(c1[i] + (c2[i] - c1[i]) * t) for i in range(3))


def span(y, x0, x1, color):
    if y < 0 or y >= H:
        return
    x0 = max(0, int(x0)); x1 = min(W - 1, int(x1))
    if x1 < x0:
        return
    i = (y * W + x0) * 3
    buf[i:i + (x1 - x0 + 1) * 3] = bytes(color) * (x1 - x0 + 1)


def blend_px(x, y, color, a):
    if 0 <= x < W and 0 <= y < H and a > 0:
        i = (y * W + x) * 3
        ia = 1.0 - a
        buf[i] = clamp(buf[i] * ia + color[0] * a)
        buf[i + 1] = clamp(buf[i + 1] * ia + color[1] * a)
        buf[i + 2] = clamp(buf[i + 2] * ia + color[2] * a)


def blend_span(y, x0, x1, color, a):
    if y < 0 or y >= H:
        return
    x0 = max(0, int(x0)); x1 = min(W - 1, int(x1))
    ia = 1.0 - a
    base = (y * W) * 3
    for x in range(x0, x1 + 1):
        i = base + x * 3
        buf[i] = clamp(buf[i] * ia + color[0] * a)
        buf[i + 1] = clamp(buf[i + 1] * ia + color[1] * a)
        buf[i + 2] = clamp(buf[i + 2] * ia + color[2] * a)


def ellipse(cx, cy, rx, ry, color, alpha=1.0, rot=0.0):
    if rot == 0.0:
        for y in range(int(cy - ry), int(cy + ry) + 1):
            t = (y - cy) / ry
            if abs(t) > 1:
                continue
            dx = rx * math.sqrt(1 - t * t)
            if alpha >= 1.0:
                span(y, cx - dx, cx + dx, color)
                # 1px soft edge
                blend_px(int(cx - dx) - 1, y, color, 0.45)
                blend_px(int(cx + dx) + 1, y, color, 0.45)
            else:
                blend_span(y, cx - dx, cx + dx, color, alpha)
    else:
        cr, sr = math.cos(rot), math.sin(rot)
        R = int(max(rx, ry)) + 2
        for y in range(int(cy - R), int(cy + R) + 1):
            for x in range(int(cx - R), int(cx + R) + 1):
                dx, dy = x - cx, y - cy
                u = (dx * cr + dy * sr) / rx
                v = (-dx * sr + dy * cr) / ry
                d = u * u + v * v
                if d <= 1.0:
                    blend_px(x, y, color, alpha * min(1.0, (1.0 - math.sqrt(d)) * 14 + 0.25))


def polygon(pts, color, alpha=1.0):
    ys = [p[1] for p in pts]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        xs = []
        n = len(pts)
        for i in range(n):
            x1, y1 = pts[i]; x2, y2 = pts[(i + 1) % n]
            if (y1 <= y < y2) or (y2 <= y < y1):
                xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            if alpha >= 1.0:
                span(y, xs[i], xs[i + 1], color)
            else:
                blend_span(y, xs[i], xs[i + 1], color, alpha)


def capsule(x1, y1, x2, y2, r, color, alpha=1.0, r2=None):
    steps = max(2, int(math.hypot(x2 - x1, y2 - y1) / 3))
    for s in range(steps + 1):
        t = s / steps
        rr = r if r2 is None else r + (r2 - r) * t
        ellipse(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, rr, rr, color, alpha)


def bezier(p0, p1, p2, p3, r, color, alpha=1.0, r2=None):
    prev = p0
    for s in range(1, 61):
        t = s / 60
        mt = 1 - t
        x = mt**3 * p0[0] + 3 * mt * mt * t * p1[0] + 3 * mt * t * t * p2[0] + t**3 * p3[0]
        y = mt**3 * p0[1] + 3 * mt * mt * t * p1[1] + 3 * mt * t * t * p2[1] + t**3 * p3[1]
        rr = r if r2 is None else r + (r2 - r) * t
        capsule(prev[0], prev[1], x, y, rr, color, alpha)
        prev = (x, y)


def rounded_rect(x0, y0, x1, y1, r, color, alpha=1.0):
    if alpha >= 1.0:
        for y in range(y0, y1 + 1):
            span(y, x0, x1, color)
    else:
        for y in range(y0, y1 + 1):
            blend_span(y, x0, x1, color, alpha)
    # (corners kept square-ish behind frames; radius used for inner glow)
    _ = r


# ---------------------------------------------------------------- palette
WALL_TOP = (250, 228, 196)
WALL_BOT = (243, 205, 165)
TABLE_TOP = (176, 118, 72)
TABLE_BOT = (128, 80, 46)
FUR = (238, 154, 74)
FUR_DARK = (205, 113, 45)
FUR_DEEP = (172, 86, 34)
CREAM = (255, 240, 219)
PINK = (244, 150, 152)
COFFEE = (74, 42, 24)
COFFEE_LT = (112, 70, 38)
MUG = (66, 140, 160)
MUG_DARK = (44, 104, 124)

# ---------------------------------------------------------------- background
for y in range(H):
    if y < 618:
        c = mix(WALL_TOP, WALL_BOT, y / 618)
    else:
        c = mix(TABLE_TOP, TABLE_BOT, (y - 618) / 406)
    span(y, 0, W - 1, c)

# subtle wall tiles (backsplash band)
for y in range(470, 618):
    if (y - 470) % 37 == 0:
        blend_span(y, 0, W - 1, (255, 250, 238), 0.35)
for x in range(0, W, 74):
    for y in range(470, 618):
        blend_px(x, y, (255, 250, 238), 0.28)
blend_span(617, 0, W - 1, (90, 55, 30), 0.55)
blend_span(618, 0, W - 1, (255, 226, 190), 0.35)

# window, upper left, with morning light
rounded_rect(64, 58, 372, 448, 18, (255, 252, 244))
rounded_rect(86, 80, 350, 426, 12, (196, 226, 232))
for y in range(80, 427):  # sky gradient
    span(y, 86, 350, mix((172, 216, 232), (252, 236, 196), (y - 80) / 346))
ellipse(288, 150, 46, 46, (255, 236, 170), 0.4)     # sun glow
ellipse(288, 150, 38, 38, (255, 224, 130))          # sun
ellipse(150, 150, 52, 20, (255, 255, 255), 0.85)    # clouds
ellipse(196, 138, 40, 17, (255, 255, 255), 0.85)
ellipse(150, 300, 70, 22, (255, 255, 255), 0.55)
polygon([(86, 426), (86, 356), (180, 318), (268, 352), (350, 330), (350, 426)],
        (150, 196, 150))                            # distant hills
span(246, 86, 350, (255, 252, 244))
for y in range(80, 427):
    span(y, 214, 222, (255, 252, 244))
for y in range(242, 252):
    span(y, 86, 350, (255, 252, 244))
rounded_rect(52, 448, 384, 468, 6, (238, 220, 196))  # sill
# plant on sill
polygon([(318, 448), (356, 448), (350, 412), (324, 412)], (196, 104, 70))
for ang, ln in ((-0.9, 52), (-0.45, 66), (0.0, 74), (0.45, 62), (0.9, 48)):
    bezier((337, 414), (337 + math.sin(ang) * ln * 0.4, 414 - ln * 0.6),
           (337 + math.sin(ang) * ln * 0.8, 414 - ln * 0.9),
           (337 + math.sin(ang) * ln, 414 - ln), 6, (84, 156, 92), r2=3)

# shelf with jars, upper right (kept clear of the cat's ears)
rounded_rect(742, 128, 986, 144, 4, (150, 98, 58))
for jx, jc, jh in ((768, (214, 120, 92), 58), (828, (120, 168, 140), 72), (896, (232, 190, 110), 52)):
    rounded_rect(jx, 128 - jh, jx + 44, 128, 8, jc)
    rounded_rect(jx + 4, 128 - jh - 10, jx + 40, 128 - jh, 4, (120, 80, 52))
    blend_span(128 - jh + 12, jx + 6, jx + 12, (255, 255, 255), 0.45)

# warm light wash from window across table
polygon([(372, 448), (760, 618), (1024, 760), (1024, 1024), (420, 1024), (180, 700)],
        (255, 226, 170), 0.13)

# table planks + grain
for py in (700, 792, 892):
    blend_span(py, 0, W - 1, (84, 50, 26), 0.5)
    blend_span(py + 2, 0, W - 1, (255, 214, 170), 0.18)
for gx, gy, gl in ((120, 660, 180), (560, 668, 220), (80, 752, 260), (700, 756, 240),
                   (180, 850, 200), (820, 852, 170), (60, 950, 300), (640, 962, 280)):
    capsule(gx, gy, gx + gl, gy + 4, 2, (96, 58, 32), 0.35)

# ---------------------------------------------------------------- coffee puddle (foreground left)
ellipse(330, 918, 300, 66, (60, 34, 18), 0.35)      # soft shadow under spill
puddle = [(70, 896), (150, 852), (300, 838), (452, 856), (540, 892),
          (520, 934), (400, 962), (210, 966), (96, 942)]
polygon(puddle, COFFEE)
ellipse(310, 902, 238, 52, COFFEE)
ellipse(150, 884, 90, 34, COFFEE)
ellipse(470, 900, 84, 30, COFFEE)
ellipse(310, 894, 200, 40, COFFEE_LT, 0.55)         # lighter centre
# glossy reflections
bezier((140, 884), (230, 862), (360, 860), (452, 884), 7, (255, 240, 214), 0.5, r2=4)
bezier((180, 922), (270, 940), (380, 938), (446, 916), 5, (255, 240, 214), 0.35, r2=3)
ellipse(238, 888, 34, 8, (255, 246, 226), 0.65)
# drips trailing toward viewer + splash droplets
capsule(300, 950, 286, 992, 13, COFFEE, r2=8)
ellipse(282, 1000, 16, 10, COFFEE)
capsule(452, 936, 492, 972, 10, COFFEE, r2=6)
for dx, dy, dr in ((96, 812, 10), (150, 788, 7), (520, 820, 9), (566, 862, 6),
                   (60, 862, 7), (486, 786, 6), (392, 806, 6), (210, 820, 5)):
    ellipse(dx, dy, dr, dr * 0.8, COFFEE)
    ellipse(dx - dr * 0.3, dy - dr * 0.3, dr * 0.35, dr * 0.25, (255, 240, 214), 0.7)

# ---------------------------------------------------------------- toppled mug (lying on its side, mouth toward puddle)
ellipse(262, 852, 168, 30, (60, 34, 18), 0.4)       # mug shadow
# handle: clear loop standing proud of the upper side
bezier((206, 700), (196, 618), (300, 600), (322, 682), 18, MUG_DARK)
bezier((206, 700), (196, 618), (300, 600), (322, 682), 11, MUG)
bezier((212, 690), (210, 632), (288, 618), (310, 678), 5, (140, 196, 210), 0.6)
# body: shallow-lying cylinder, base left, mouth lower-right
capsule(168, 748, 348, 806, 84, MUG_DARK)
capsule(172, 742, 348, 800, 80, MUG)
# belly highlight + underside shade along the cylinder
capsule(190, 706, 356, 762, 24, (140, 196, 210), 0.5)
capsule(186, 792, 340, 846, 20, MUG_DARK, 0.5)
# cream band near the mouth + paw-print motif
capsule(316, 732, 336, 848, 10, (255, 240, 219), 0.9)
ellipse(252, 772, 18, 15, (255, 240, 219), 0.95, rot=0.3)
for px, py in ((220, 752), (244, 740), (270, 742), (286, 760)):
    ellipse(px, py, 8, 10, (255, 240, 219), 0.95, rot=0.3)
# base disc (far end, left)
ellipse(168, 748, 34, 80, MUG_DARK, rot=0.31)
ellipse(162, 744, 22, 62, (96, 162, 182), rot=0.31)
ellipse(158, 730, 9, 34, (170, 214, 226), 0.7, rot=0.31)
# mouth rim + coffee surface inside, tilted toward viewer
ellipse(356, 806, 42, 84, (255, 246, 232), rot=0.31)
ellipse(360, 808, 32, 70, COFFEE, rot=0.31)
ellipse(352, 786, 13, 30, COFFEE_LT, 0.8, rot=0.31)
ellipse(346, 768, 6, 15, (255, 240, 214), 0.8, rot=0.31)
# last drip leaving the lip
capsule(384, 866, 390, 894, 7, COFFEE, r2=4)
ellipse(391, 902, 8, 10, COFFEE)

# (steam omitted: at this scale it read as a stray stroke, not vapour)

# ---------------------------------------------------------------- the cat (right, bolt upright, innocent)
CX = 688
ellipse(CX, 962, 262, 44, (60, 34, 18), 0.38)       # contact shadow

# tail wrapped neatly around the front paws along the table (drawn later,
# over the haunches); here only the part emerging behind the left haunch
bezier((CX - 196, 884), (CX - 268, 892), (CX - 292, 928), (CX - 252, 952),
       30, FUR_DARK, r2=27)

# haunches + pear body
ellipse(CX - 168, 862, 104, 118, FUR)
ellipse(CX + 168, 862, 104, 118, FUR)
ellipse(CX, 726, 216, 252, FUR)
ellipse(CX, 726, 216, 252, FUR_DARK, 0.0)
# gentle side shading (kept faint so no hard ellipse edges show)
ellipse(CX + 162, 740, 70, 190, FUR_DARK, 0.16)
ellipse(CX - 178, 700, 40, 168, (255, 196, 130), 0.2)
# cream chest bib, tapering before it reaches the legs
ellipse(CX, 676, 100, 142, CREAM)
ellipse(CX, 596, 74, 80, CREAM)
# tabby stripes hugging the flank silhouette
for sx, sy in ((-204, 652), (-214, 722), (-206, 792), (204, 652), (214, 722), (206, 792)):
    capsule(CX + sx, sy, CX + sx * 0.86, sy + 22, 10, FUR_DEEP, 0.65, r2=5)

# front legs: pressed together, paws perfectly aligned (nothing to see here)
for lx in (CX - 54, CX + 54):
    capsule(lx, 736, lx, 916, 46, FUR)
    capsule(lx - 18, 762, lx - 18, 896, 11, (255, 196, 130), 0.4)
    ellipse(lx, 938, 52, 30, FUR)
    ellipse(lx, 932, 47, 24, CREAM)
    for tx in (-19, 0, 19):                          # toe lines
        capsule(lx + tx, 920, lx + tx, 942, 3, FUR_DEEP, 0.65)
capsule(CX, 764, CX, 910, 4, FUR_DEEP, 0.5)         # centre seam

# tail wrapped around the front, cream tip resting by the paws
bezier((CX - 252, 952), (CX - 140, 986), (CX + 60, 990), (CX + 168, 958),
       27, FUR_DARK, r2=23)
bezier((CX - 250, 946), (CX - 140, 978), (CX + 58, 982), (CX + 164, 952),
       21, FUR, r2=17)
for tx, ty in ((CX - 196, 962), (CX - 118, 976), (CX - 34, 980), (CX + 52, 978)):
    capsule(tx, ty - 11, tx + 6, ty + 10, 7, FUR_DEEP, 0.55)
ellipse(CX + 162, 954, 25, 18, CREAM, rot=-0.4)     # cream tail tip

# head (slight tilt of innocence via asymmetric ear height)
HY = 392
polygon([(CX - 150, HY - 96), (CX - 168, HY - 238), (CX - 44, HY - 158)], FUR)   # left ear
polygon([(CX + 150, HY - 96), (CX + 176, HY - 226), (CX + 44, HY - 158)], FUR)   # right ear
polygon([(CX - 138, HY - 122), (CX - 148, HY - 208), (CX - 72, HY - 152)], PINK)
polygon([(CX + 140, HY - 120), (CX + 156, HY - 198), (CX + 72, HY - 152)], PINK)
ellipse(CX, HY, 178, 158, FUR)
ellipse(CX - 126, HY - 30, 56, 100, (255, 200, 138), 0.28)   # window-side light
ellipse(CX + 134, HY + 6, 48, 96, FUR_DARK, 0.2)
# cheek fluff, tucked into the head silhouette
ellipse(CX - 150, HY + 80, 44, 52, FUR)
ellipse(CX + 150, HY + 80, 44, 52, FUR)
# cream muzzle
ellipse(CX, HY + 88, 92, 62, CREAM)
ellipse(CX - 44, HY + 74, 48, 40, CREAM)
ellipse(CX + 44, HY + 74, 48, 40, CREAM)
# forehead tabby M stripes
for ox, ln in ((-64, 52), (-22, 66), (22, 66), (64, 52)):
    capsule(CX + ox, HY - 148, CX + ox * 0.82, HY - 148 + ln, 10, FUR_DEEP, 0.8, r2=5)
# cheek stripes
for sx in (-1, 1):
    capsule(CX + sx * 168, HY + 30, CX + sx * 118, HY + 44, 9, FUR_DEEP, 0.7, r2=5)
    capsule(CX + sx * 164, HY + 72, CX + sx * 120, HY + 80, 8, FUR_DEEP, 0.6, r2=4)

# HUGE innocent eyes, pupils dilated, locked on the viewer
for sx in (-1, 1):
    ex = CX + sx * 74
    ey = HY - 6
    ellipse(ex, ey, 47, 54, (255, 252, 246))                       # sclera hint
    ellipse(ex, ey + 2, 42, 50, (96, 168, 96))                     # green iris
    ellipse(ex, ey + 2, 42, 50, (64, 128, 70), 0.0)
    ellipse(ex, ey - 14, 34, 30, (140, 204, 130), 0.65)            # iris light
    ellipse(ex, ey + 4, 25, 34, (26, 22, 20))                      # dilated pupil
    ellipse(ex - 13, ey - 18, 11, 13, (255, 255, 255))             # catchlight
    ellipse(ex + 14, ey + 20, 6, 7, (255, 255, 255), 0.9)          # second sparkle
    # upper lid line, raised brows of pure innocence
    bezier((ex - 46, ey - 34), (ex - 20, ey - 62), (ex + 22, ey - 62),
           (ex + 46, ey - 34), 6, FUR_DEEP)
    bezier((ex - 40, ey - 84), (ex - 12, ey - 100), (ex + 20, ey - 98),
           (ex + 42, ey - 82), 5, FUR_DEEP, 0.75)

# tiny pink nose + small, closed, butter-wouldn't-melt mouth
polygon([(CX - 17, HY + 62), (CX + 17, HY + 62), (CX, HY + 80)], (232, 110, 122))
ellipse(CX - 6, HY + 66, 6, 4, (255, 200, 204), 0.9)
capsule(CX, HY + 80, CX, HY + 90, 3, (150, 84, 70))
bezier((CX, HY + 90), (CX - 14, HY + 104), (CX - 30, HY + 102), (CX - 38, HY + 92),
       4, (150, 84, 70))
bezier((CX, HY + 90), (CX + 14, HY + 104), (CX + 30, HY + 102), (CX + 38, HY + 92),
       4, (150, 84, 70))
# blush
ellipse(CX - 116, HY + 70, 30, 16, (248, 168, 150), 0.5)
ellipse(CX + 116, HY + 70, 30, 16, (248, 168, 150), 0.5)
# whiskers, fanned wide and trembling slightly
for sx in (-1, 1):
    for wy, tilt in ((HY + 58, -26), (HY + 76, -4), (HY + 94, 20)):
        bezier((CX + sx * 52, wy), (CX + sx * 130, wy + tilt * 0.4),
               (CX + sx * 196, wy + tilt * 0.8), (CX + sx * 248, wy + tilt),
               3, (255, 250, 240), 0.95, r2=1)

# one incriminating coffee paw-print trail from puddle toward the cat
for px, py, s in ((548, 948, 1.0), (596, 922, 0.9)):
    ellipse(px, py, 15 * s, 12 * s, COFFEE, 0.85, rot=0.5)
    for ox, oy in ((-16, -12), (-5, -18), (7, -18), (17, -11)):
        ellipse(px + ox * s, py + oy * s, 6 * s, 8 * s, COFFEE, 0.85, rot=0.5)

# gentle vignette
for y in range(H):
    for x in range(0, W, 4):
        d = math.hypot(x - 512, y - 500) / 760
        if d > 0.82:
            a = min(0.16, (d - 0.82) * 0.55)
            for xx in range(x, min(x + 4, W)):
                blend_px(xx, y, (70, 40, 22), a)

# ---------------------------------------------------------------- write PNG
raw = bytearray()
for y in range(H):
    raw.append(0)
    raw += buf[y * W * 3:(y + 1) * W * 3]


def chunk(tag, data):
    c = struct.pack(">I", len(data)) + tag + data
    return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)


png = (b"\x89PNG\r\n\x1a\n"
       + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
       + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
       + chunk(b"IEND", b""))

os.makedirs("/output", exist_ok=True)
with open("/output/entry.png", "wb") as f:
    f.write(png)
print("wrote /output/entry.png", len(png), "bytes")
