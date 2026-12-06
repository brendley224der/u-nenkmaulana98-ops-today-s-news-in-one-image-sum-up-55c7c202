#!/usr/bin/env python3
"""The Monday Globe — front page for Monday 7 December 2026.

Pure stdlib Python (zlib + struct only for the PNG encoder). No network,
no image libraries, no external files. Writes one 1024x1024 PNG.
All news was researched from live reporting on 7 Dec 2026 and is sourced
and dated on the page; weekend items are clearly marked as background.
"""
import os
import struct
import sys
import zlib

W, H = 1024, 1024

PAPER = (246, 241, 227)
INK = (20, 20, 20)
RED = (163, 18, 18)
NAVY = (27, 58, 92)
GREY = (90, 86, 76)
LIGHT = (232, 226, 208)
SKY = (178, 205, 224)
SEA = (46, 92, 130)
SEA2 = (30, 68, 100)
SAND = (214, 196, 150)
GOLD = (176, 138, 40)
GREEN = (46, 110, 62)
WHITE = (255, 255, 255)

# ---------------------------------------------------------------- font ----
# 5x7 bitmap font, '#' = on. Rows top to bottom.
FONT = {
' ': [".....",".....",".....",".....",".....",".....","....."],
'A': [".###.","#...#","#...#","#####","#...#","#...#","#...#"],
'B': ["####.","#...#","#...#","####.","#...#","#...#","####."],
'C': [".####","#....","#....","#....","#....","#....",".####"],
'D': ["####.","#...#","#...#","#...#","#...#","#...#","####."],
'E': ["#####","#....","#....","####.","#....","#....","#####"],
'F': ["#####","#....","#....","####.","#....","#....","#...."],
'G': [".####","#....","#....","#.###","#...#","#...#",".###."],
'H': ["#...#","#...#","#...#","#####","#...#","#...#","#...#"],
'I': [".###.","..#..","..#..","..#..","..#..","..#..",".###."],
'J': ["..###","...#.","...#.","...#.","...#.","#..#.",".##.."],
'K': ["#...#","#..#.","#.#..","##...","#.#..","#..#.","#...#"],
'L': ["#....","#....","#....","#....","#....","#....","#####"],
'M': ["#...#","##.##","#.#.#","#.#.#","#...#","#...#","#...#"],
'N': ["#...#","##..#","##..#","#.#.#","#..##","#..##","#...#"],
'O': [".###.","#...#","#...#","#...#","#...#","#...#",".###."],
'P': ["####.","#...#","#...#","####.","#....","#....","#...."],
'Q': [".###.","#...#","#...#","#...#","#.#.#","#..#.",".##.#"],
'R': ["####.","#...#","#...#","####.","#.#..","#..#.","#...#"],
'S': [".####","#....","#....",".###.","....#","#...#",".####"],
'T': ["#####","..#..","..#..","..#..","..#..","..#..","..#.."],
'U': ["#...#","#...#","#...#","#...#","#...#","#...#",".###."],
'V': ["#...#","#...#","#...#","#...#","#...#",".#.#.","..#.."],
'W': ["#...#","#...#","#...#","#.#.#","#.#.#","##.##","#...#"],
'X': ["#...#","#...#",".#.#.","..#..",".#.#.","#...#","#...#"],
'Y': ["#...#","#...#",".#.#.","..#..","..#..","..#..","..#.."],
'Z': ["#####","....#","...#.","..#..",".#...","#....","#####"],
'a': [".....",".....",".####","....#",".####","#...#",".###."],
'b': ["#....","#....","####.","#...#","#...#","#...#","####."],
'c': [".....",".....",".####","#....","#....","#....",".####"],
'd': ["....#","....#",".####","#...#","#...#","#...#",".####"],
'e': [".....",".....",".###.","#...#","#####","#....",".###."],
'f': ["..##.",".#..#",".#...",".###.",".#...",".#...",".#..."],
'g': [".....",".....",".####","#...#","#...#",".####","....#",".###."],
'h': ["#....","#....","####.","#...#","#...#","#...#","#...#"],
'i': ["..#..",".....",".##..","..#..","..#..","..#..",".###."],
'j': ["...#.",".....","..##.","...#.","...#.","...#.","...#.","##..."],
'k': ["#....","#....","#..#.","#.#..","##...","#.#..","#..#."],
'l': [".##..","..#..","..#..","..#..","..#..","..#..",".###."],
'm': [".....",".....","##.#.","#.#.#","#.#.#","#.#.#","#.#.#"],
'n': [".....",".....","####.","#...#","#...#","#...#","#...#"],
'o': [".....",".....",".###.","#...#","#...#","#...#",".###."],
'p': [".....",".....","####.","#...#","#...#","####.","#....","#...."],
'q': [".....",".....",".####","#...#","#...#",".####","....#","....#"],
'r': [".....",".....","#.##.","##..#","#....","#....","#...."],
's': [".....",".....",".####","#....",".###.","....#","####."],
't': [".#...",".#...",".###.",".#...",".#...",".#..#","..##."],
'u': [".....",".....","#...#","#...#","#...#","#...#",".###."],
'v': [".....",".....","#...#","#...#","#...#",".#.#.","..#.."],
'w': [".....",".....","#...#","#...#","#.#.#","#.#.#",".#.#."],
'x': [".....",".....","#...#",".#.#.","..#..",".#.#.","#...#"],
'y': [".....",".....","#...#","#...#","#...#",".####","....#",".###."],
'z': [".....",".....","#####","...#.","..#..",".#...","#####"],
'0': [".###.","#..##","#.#.#","##..#","#...#","#...#",".###."],
'1': ["..#..",".##..","..#..","..#..","..#..","..#..",".###."],
'2': [".###.","#...#","....#","...#.","..#..",".#...","#####"],
'3': ["####.","....#","....#",".###.","....#","....#","####."],
'4': ["...#.","..##.",".#.#.","#..#.","#####","...#.","...#."],
'5': ["#####","#....","####.","....#","....#","#...#",".###."],
'6': [".###.","#....","#....","####.","#...#","#...#",".###."],
'7': ["#####","....#","...#.","...#.","..#..","..#..","..#.."],
'8': [".###.","#...#","#...#",".###.","#...#","#...#",".###."],
'9': [".###.","#...#","#...#",".####","....#","....#",".##.."],
'.': [".....",".....",".....",".....",".....",".##..",".##.."],
',': [".....",".....",".....",".....",".##..",".##..",".#..."],
"'": ["..#..","..#..",".#...",".....",".....",".....","....."],
'"': [".#.#.",".#.#.",".#.#.",".....",".....",".....","....."],
'-': [".....",".....",".....",".###.",".....",".....","....."],
':': [".....",".##..",".##..",".....",".##..",".##..","....."],
';': [".....",".##..",".##..",".....",".##..",".##..",".#..."],
'/': ["....#","....#","...#.","...#.","..#..","..#..",".#..."],
'(': ["...#.","..#..",".#...",".#...",".#...","..#..","...#."],
')': [".#...","..#..","...#.","...#.","...#.","..#..",".#..."],
'?': [".###.","#...#","....#","...#.","..#..",".....","..#.."],
'!': ["..#..","..#..","..#..","..#..","..#..",".....","..#.."],
'&': [".###.","#...#","#.#..",".#...","#.#.#","#..#.",".##.#"],
'%': ["##..#","##.#.","...#.","..#..",".#...","#..##","#..##"],
'$': ["..#..",".####","#.#.#",".###.","..#.#",".####","..#.."],
'+': [".....","..#..","..#..",".###.","..#..","..#..","....."],
'=': [".....",".....",".###.",".....",".###.",".....","....."],
'*': [".....",".#.#.","..#..",".###.","..#..",".#.#.","....."],
'_': [".....",".....",".....",".....",".....",".....","#####"],
'[': [".###.",".#...",".#...",".#...",".#...",".#...",".###."],
']': [".###.","...#.","...#.","...#.","...#.","...#.",".###."],
'<': ["...#.","..#..",".#...","#....",".#...","..#..","...#."],
'>': [".#...","..#..","...#.","....#","...#.","..#..",".#..."],
'@': [".###.","#...#","#.###","#.#.#","#.###","#....",".###."],
'~': [".....",".....",".##.#","#.#.#",".....",".....","....."],
'^': ["..#..",".#.#.",".....",".....",".....",".....","....."],
'`': [".#...",".#...","..#..",".....",".....",".....","....."],
'|': ["..#..","..#..","..#..","..#..","..#..","..#..","..#.."],
'\\': ["#....",".#...",".#...","..#..","..#..","...#.","...#."],
}
# normalise any 8-row glyphs to 7 rows (drop the last row)
for _k, _v in list(FONT.items()):
    if len(_v) > 7:
        FONT[_k] = _v[:7]

# ---------------------------------------------------------------- canvas --
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg * (w * h))

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i+3] = bytes(c)

    def rect(self, x, y, w, h, c):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.set(xx, yy, c)

    def hline(self, x, y, w, c, t=1):
        self.rect(x, y, w, t, c)

    def vline(self, x, y, h, c, t=1):
        self.rect(x, y, t, h, c)

    def line(self, x0, y0, x1, y1, c):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        while True:
            self.set(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x0 += sx
            if e2 < dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, c):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                    self.set(xx, yy, c)

    def poly(self, pts, c):
        # scanline fill
        ys = [p[1] for p in pts]
        for y in range(min(ys), max(ys) + 1):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                for x in range(int(xs[i]), int(xs[i + 1]) + 1):
                    self.set(x, y, c)

    # ---- text ----
    def text(self, x, y, s, scale=2, c=INK):
        cx = x
        for ch in s:
            g = FONT.get(ch, FONT['?'])
            for r in range(7):
                row = g[r]
                for cc in range(5):
                    if row[cc] == '#':
                        self.rect(cx + cc * scale, y + r * scale, scale, scale, c)
            cx += 6 * scale
        return cx

    def text_w(self, s, scale=2):
        return len(s) * 6 * scale - scale

    def wrap(self, s, maxw, scale=2):
        words = s.split(' ')
        lines, cur = [], ''
        for wd in words:
            trial = (cur + ' ' + wd).strip()
            if self.text_w(trial, scale) <= maxw or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = wd
        if cur:
            lines.append(cur)
        return lines

    def para(self, x, y, s, maxw, scale=2, c=INK, lh=None):
        if lh is None:
            lh = 9 * scale
        for ln in self.wrap(s, maxw, scale):
            self.text(x, y, ln, scale, c)
            y += lh
        return y

# ---------------------------------------------------------------- png ------
def write_png(cv, path):
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)  # filter none
        raw += cv.px[y * stride:(y + 1) * stride]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(typ, data):
        out = struct.pack('>I', len(data)) + typ + data
        out += struct.pack('>I', zlib.crc32(typ + data) & 0xffffffff)
        return out

    ihdr = struct.pack('>IIBBBBB', W, H, 8, 2, 0, 0, 0)
    png = b'\x89PNG\r\n\x1a\n'
    png += chunk(b'IHDR', ihdr)
    png += chunk(b'IDAT', comp)
    png += chunk(b'IEND', b'')
    with open(path, 'wb') as f:
        f.write(png)
    return len(png)

# ------------------------------------------------------------- drawing -----
def draw_jet_scene(cv, x, y, w, h):
    """F-16 over the Strait of Hormuz + rescue drone boat."""
    cv.rect(x, y, w, h, SKY)
    cv.circle(x + w - 70, y + 34, 22, (240, 214, 130))          # sun
    cv.rect(x, y + h - 58, w, 58, SEA)                          # sea
    cv.rect(x, y + h - 58, w, 3, SEA2)
    cv.rect(x, y + h - 34, w, 2, (120, 170, 200))
    cv.rect(x, y + h - 16, w, 2, (120, 170, 200))
    # jet silhouette (side view, nose right)
    jx, jy = x + 40, y + 60
    cv.poly([(jx, jy + 18), (jx + 150, jy + 6), (jx + 205, jy + 16),
             (jx + 150, jy + 22), (jx + 60, jy + 26)], (52, 58, 66))
    cv.poly([(jx + 70, jy + 6), (jx + 105, jy - 22), (jx + 118, jy + 8)], (52, 58, 66))
    cv.poly([(jx + 130, jy + 22), (jx + 150, jy + 34), (jx + 128, jy + 24)], (52, 58, 66))
    cv.poly([(jx + 150, jy + 22), (jx + 168, jy + 32), (jx + 146, jy + 24)], (52, 58, 66))
    cv.rect(jx + 8, jy + 20, 26, 4, (240, 120, 40))             # flame
    # drone boat
    bx, by = x + w - 150, y + h - 52
    cv.poly([(bx, by), (bx + 90, by), (bx + 78, by + 16), (bx + 12, by + 16)], (230, 230, 225))
    cv.rect(bx + 42, by - 18, 5, 18, (60, 60, 60))
    cv.rect(bx + 30, by - 24, 30, 6, (200, 60, 40))
    cv.text(x + 8, y + h - 78, "STRAIT OF HORMUZ", 1, WHITE)
    cv.text(x + 8, y + 8, "ILLUSTRATION", 1, NAVY)

def draw_scam_scene(cv, x, y, w, h):
    cv.rect(x, y, w, h, (226, 232, 238))
    # phone + handcuffs motif
    cv.rect(x + 30, y + 8, 46, 56, (30, 34, 40))
    cv.rect(x + 35, y + 14, 36, 36, (150, 200, 230))
    cv.text(x + 37, y + 28, "120", 2, NAVY)
    cv.circle(x + 124, y + 34, 14, (90, 90, 95))
    cv.circle(x + 124, y + 34, 8, (226, 232, 238))
    cv.circle(x + 168, y + 50, 14, (90, 90, 95))
    cv.circle(x + 168, y + 50, 8, (226, 232, 238))
    cv.line(x + 137, y + 41, x + 155, y + 45, (90, 90, 95))
    cv.text(x + 12, y + h - 14, "RAID: 120 ARRESTED", 1, NAVY)

def draw_g20_scene(cv, x, y, w, h):
    cv.rect(x, y, w, h, (232, 226, 208))
    # two flags on poles + sun
    cv.circle(x + w - 40, y + 22, 14, GOLD)
    for i, (c1, c2) in enumerate([((0, 120, 70), (255, 255, 255)),
                                  ((200, 40, 40), (255, 255, 255))]):
        px = x + 30 + i * 100
        cv.vline(px, y + 12, 56, (70, 60, 50), 4)
        cv.rect(px + 4, y + 14, 62, 16, c1)
        cv.rect(px + 4, y + 30, 62, 16, c2)
        cv.rect(px + 4, y + 46, 62, 16, c1)

def draw_rate_scene(cv, x, y, w, h):
    cv.rect(x, y, w, h, (226, 236, 226))
    # rising bar chart, scaled to the scene height
    base = y + h - 20
    maxbh = h - 40
    bars = [int(b * maxbh / 80) for b in (22, 34, 30, 48, 62, 80)]
    for i, bh in enumerate(bars):
        bx = x + 18 + i * 34
        cv.rect(bx, base - bh, 24, bh, GREEN if i == 5 else NAVY)
    cv.line(x + 14, base - maxbh, x + 14 + 6 * 34, base - maxbh - 4, RED)
    cv.text(x + 12, y + h - 16, "REPO  5.5% -> 6.0%", 1, RED)

def draw_sport_scene(cv, x, y, w, h):
    cv.rect(x, y, w, h, (30, 90, 50))
    cv.circle(x + 52, y + h // 2, 27, WHITE)
    cy = y + h // 2
    cv.poly([(x + 30, cy - 12), (x + 74, cy - 12), (x + 68, cy - 2),
             (x + 36, cy - 2)], (30, 90, 50))
    cv.poly([(x + 36, cy + 4), (x + 68, cy + 4), (x + 74, cy + 14),
             (x + 30, cy + 14)], (30, 90, 50))
    cv.text(x + 100, y + 16, "CANADA 3 - 1", 2, WHITE)
    cv.text(x + 100, y + 42, "JAMAICA", 2, WHITE)
    cv.text(x + 100, y + 66, "CHAMPIONS", 2, GOLD)

# ----------------------------------------------------------------- page ----
def build():
    cv = Canvas(W, H, PAPER)
    M = 28  # margin
    # --- masthead ---
    title = "THE MONDAY GLOBE"
    tw = cv.text_w(title, 5)
    cv.text((W - tw) // 2, 18, title, 5, INK)
    cv.hline(M, 62, W - 2 * M, INK, 2)
    dateline = "MONDAY  7  DECEMBER  2026  -  WORLD NEWS IN ONE PAGE"
    dw = cv.text_w(dateline, 2)
    cv.text((W - dw) // 2, 72, dateline, 2, RED)
    cv.hline(M, 96, W - 2 * M, INK, 4)
    cv.hline(M, 102, W - 2 * M, INK, 1)

    # --- lead story ---
    y = 116
    cv.text(M, y, "LEAD  -  MIDDLE EAST", 2, RED)
    y += 22
    head = "U.S. PROBES FRIENDLY FIRE IN F-16 LOSS OFF IRAN"
    y = cv.para(M, y, head, 640, 4, INK, 36)
    y += 6
    body = ("Washington is investigating whether friendly fire brought down the "
            "F-16 near the Strait of Hormuz on Friday, U.S. officials say. "
            "The pilot ejected and was rescued by a drone boat.")
    y = cv.para(M, y, body, 640, 2, INK, 18)
    y += 6
    cv.text(M, y, "Source: The Wall Street Journal, Mon 7 Dec 2026", 2, GREY)
    y += 16
    # lead illustration, right of the text
    draw_jet_scene(cv, 700, 116, 296, 180)
    y = max(y, 116 + 180 + 8)
    cv.hline(M, y, W - 2 * M, INK, 2)
    y += 14

    # --- row 2: three stories ---
    cols = [
        ("SRI LANKA BUSTS SCAM RING",
         "Police arrested 120 people in a crackdown on Chinese-backed scam "
         "centres, officials said.",
         "Source: Reuters, Mon 7 Dec 2026", draw_scam_scene),
        ("TRUMP INVITES TINUBU, RUTO",
         "Trump invited Nigeria's Tinubu and Kenya's Ruto to the G20 summit "
         "in Miami, 14-15 Dec.",
         "Source: ThisDay, Mon 7 Dec 2026", draw_g20_scene),
        ("INDIA'S BANK HIKES RATE",
         "The Reserve Bank of India raised its repo rate by 50 basis points "
         "to 6% to fight inflation.",
         "Source: Hindustan Times, Mon 7 Dec 2026", draw_rate_scene),
    ]
    cw = (W - 2 * M - 2 * 20) // 3
    row_top = y
    row_bottom = y
    for i, (hd, bd, src, scene) in enumerate(cols):
        x = M + i * (cw + 20)
        cv.text(x, row_top, "WORLD", 2, RED)
        yy = cv.para(x, row_top + 20, hd, cw, 3, INK, 28)
        scene(cv, x, yy + 4, cw, 80)
        yy = yy + 4 + 80 + 8
        yy = cv.para(x, yy, bd, cw, 2, INK, 18)
        cv.text(x, yy + 4, src, 1, GREY)
        row_bottom = max(row_bottom, yy + 4 + 9)
        if i < 2:
            cv.vline(x + cw + 10, row_top, row_bottom - row_top, LIGHT, 2)
    cv.hline(M, row_bottom + 8, W - 2 * M, INK, 2)
    y = row_bottom + 8 + 14

    # --- row 3: sport + europe ---
    hw = (W - 2 * M - 20) // 2
    row_top = y
    row_bottom = y
    # sport
    x = M
    cv.text(x, row_top, "SPORT", 2, RED)
    yy = cv.para(x, row_top + 20, "CANADA WIN CONCACAF CROWN", hw, 3, INK, 28)
    draw_sport_scene(cv, x, yy + 4, hw, 88)
    yy = yy + 4 + 88 + 8
    yy = cv.para(x, yy, "Canada beat Jamaica 3-1 for a third CONCACAF "
                 "women's title. India U-19 women swept England 5-0.",
                 hw, 2, INK, 18)
    cv.text(x, yy + 4, "Source: The Daily Jagran, Mon 7 Dec 2026", 1, GREY)
    row_bottom = max(row_bottom, yy + 4 + 9)
    # europe
    x = M + hw + 20
    cv.text(x, row_top, "EUROPE & ELECTIONS", 2, RED)
    yy = cv.para(x, row_top + 20, "LE PEN MEETS MELONI IN ROME", hw, 3, INK, 28)
    yy = cv.para(x, yy + 6, "Le Pen and Meloni meet in Rome on political "
                 "cooperation. Gambia votes as Barrow seeks a third term. "
                 "Berlin hosts finance ministers on private capital.",
                 hw, 2, INK, 18)
    cv.text(x, yy + 4, "Sources: Reuters diary / France 24, Mon 7 Dec 2026", 1, GREY)
    row_bottom = max(row_bottom, yy + 4 + 9)
    cv.vline(M + hw + 10, row_top, row_bottom - row_top, LIGHT, 2)
    cv.hline(M, row_bottom + 8, W - 2 * M, INK, 2)
    y = row_bottom + 8 + 14

    # --- weekend in brief (background) ---
    cv.text(M, y, "THE WEEKEND, IN BRIEF  -  BACKGROUND", 2, NAVY)
    y += 20
    items = [
        ("GAZA  -  SUN 6 DEC", "Israel killed Hamas military chief in Gaza; "
         "six dead. (Reuters)"),
        ("BONDI  -  SUN 6 DEC", "Thousands marked the first anniversary of "
         "the Bondi attack. (Reuters)"),
        ("LONDON  -  SAT 5 DEC", "MI6 chief: 600,000+ Russian troops killed; "
         "AI warning. (CNN)"),
        ("FUJIAN  -  SAT 5 DEC", "Truck fire in the Jikeng tunnel killed 26 "
         "bus passengers. (Xinhua)"),
    ]
    bw = (W - 2 * M - 20) // 2
    for i, (hd, bd) in enumerate(items):
        x = M + (i % 2) * (bw + 20)
        yy = y + (i // 2) * 54
        cv.text(x, yy, hd, 2, RED)
        cv.para(x, yy + 18, bd, bw, 2, INK, 18)
    y = y + 2 * 54 + 6

    # --- footer ---
    cv.hline(M, y, W - 2 * M, INK, 2)
    cv.text(M, y + 8, "Sources: WSJ - Reuters - NPR - AP - ThisDay - Hindustan Times - "
            "Xinhua - DOL OIG. All stories dated Mon 7 Dec 2026 unless marked.",
            1, GREY)
    assert y + 8 + 9 <= H, "page overflow"
    return cv

def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "/output/entry.png"
    if not os.path.isdir(os.path.dirname(out) or "."):
        out = "entry.png"
    cv = build()
    n = write_png(cv, out)
    print(f"wrote {out} ({n} bytes)")

if __name__ == "__main__":
    main()
