#!/usr/bin/env python3
"""Gökçe'nin odası: piksel sanat sahne üreticisi (180x170 sanat pikseli, 2x gösterilir)."""
import math, random, os, sys
from PIL import Image, ImageDraw, ImageChops

BUN = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'bunny') + '/'
W, H = 180, 170
OUT = (140, 72, 98, 255)
WOOD = (232, 196, 160, 255)
WOODD = (201, 152, 105, 255)


def C(r, g, b, a=255): return (r, g, b, a)


def lerp(a, b, t): return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3)) + (255,)


def lighten(c, t): return tuple(int(c[i] + (255 - c[i]) * t) for i in range(3)) + (255,)


def darken(c, t): return tuple(int(c[i] * (1 - t)) for i in range(3)) + (255,)


THEMES = {
    'pink': dict(w1=C(255, 214, 230), w2=C(255, 234, 243), stripe=.07, wains=C(255, 226, 238), rail=C(255, 247, 251), fA=C(233, 189, 142), fB=C(201, 152, 105),
                 rug=C(249, 168, 196), rug2=C(242, 125, 164), cur1=C(245, 154, 184), cur2=C(236, 118, 160), blanket=C(196, 168, 238), bed=C(249, 168, 196), bed2=C(255, 214, 228),
                 hill1=C(205, 190, 235), hill2=C(184, 160, 226), sky1=C(191, 230, 255), sky2=C(234, 247, 255)),
    'sakura': dict(w1=C(255, 226, 234), w2=C(255, 244, 247), stripe=.05, wains=C(255, 236, 241), rail=C(255, 252, 253), fA=C(244, 220, 184), fB=C(222, 190, 148),
                   rug=C(236, 96, 118), rug2=C(255, 236, 240), cur1=C(255, 250, 252), cur2=C(255, 224, 233), blanket=C(255, 190, 208), bed=C(255, 200, 214), bed2=C(255, 233, 239),
                   hill1=C(224, 214, 238), hill2=C(205, 196, 226), sky1=C(206, 232, 255), sky2=C(245, 250, 255)),
    'sky': dict(w1=C(196, 210, 255), w2=C(228, 236, 255), stripe=.05, wains=C(220, 228, 255), rail=C(246, 249, 255), fA=C(238, 228, 214), fB=C(206, 190, 170),
                rug=C(183, 163, 240), rug2=C(232, 224, 255), cur1=C(190, 170, 245), cur2=C(166, 142, 232), blanket=C(150, 170, 245), bed=C(190, 200, 255), bed2=C(232, 236, 255),
                hill1=C(200, 214, 245), hill2=C(176, 190, 236), sky1=C(176, 214, 255), sky2=C(238, 248, 255)),
    'garden': dict(w1=C(198, 234, 208), w2=C(232, 247, 234), stripe=.06, wains=C(214, 238, 220), rail=C(248, 255, 248), fA=C(222, 184, 134), fB=C(188, 148, 102),
                   rug=C(150, 205, 160), rug2=C(212, 240, 214), cur1=C(255, 243, 200), cur2=C(246, 224, 160), blanket=C(255, 196, 150), bed=C(255, 214, 160), bed2=C(255, 238, 205),
                   hill1=C(176, 222, 170), hill2=C(140, 200, 140), sky1=C(180, 228, 255), sky2=C(236, 250, 255)),
}

DIG = {'0': '111101101101111', '1': '010110010010111', '2': '111001111100111', '3': '111001111001111', '4': '101101111001001', '5': '111100111001111',
       '6': '111100111101111', '7': '111001001001001', '8': '111101111101111', '9': '111101111001111', 'E': '111100110100111', 'S': '011100010001110'}
HEART5 = ['01010', '11111', '11111', '01110', '00100']
HEART7 = ['0110110', '1111111', '1111111', '0111110', '0011100', '0001000']


class Scene:
    def __init__(self, theme='pink', mode='day', lvl=99, bunny='front', outfit='classic', day_num=24, seed=3, petals=False, extra=None):
        self.P = THEMES[theme]
        self.theme, self.mode, self.lvl, self.bunny, self.outfit, self.day_num = theme, mode, lvl, bunny, outfit, day_num
        self.night = mode == 'night'
        self.im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.im)
        self.em = Image.new('L', (W, H), 0)
        self.de = ImageDraw.Draw(self.em)
        self.rnd = random.Random(seed)
        self.petals = petals

    # ---------- ilkel çizim ----------
    def R(self, x, y, w, h, c, e=0):
        self.d.rectangle([x, y, x + w - 1, y + h - 1], fill=c)
        self.de.rectangle([x, y, x + w - 1, y + h - 1], fill=255 if e else 0)

    def px(self, x, y, c, e=0):
        if 0 <= x < W and 0 <= y < H:
            self.d.point((x, y), fill=c); self.de.point((x, y), fill=255 if e else 0)

    def box(self, x, y, w, h, fill, out=OUT, e=0):
        """1px dış çizgili, köşeleri yuvarlak kutu."""
        self.R(x, y, w, h, out, e)
        self.R(x + 1, y + 1, w - 2, h - 2, fill, e)
        for (cx, cy) in [(x, y), (x + w - 1, y), (x, y + h - 1), (x + w - 1, y + h - 1)]:
            self.px(cx, cy, (0, 0, 0, 0)) if False else None

    def rbox(self, x, y, w, h, fill, out=OUT, r=3, e=0):
        self.d.rounded_rectangle([x, y, x + w - 1, y + h - 1], radius=r, fill=out)
        self.d.rounded_rectangle([x + 1, y + 1, x + w - 2, y + h - 2], radius=max(r - 1, 0), fill=fill)
        self.de.rounded_rectangle([x, y, x + w - 1, y + h - 1], radius=r, fill=255 if e else 0)

    def ell(self, x0, y0, x1, y1, fill, out=None, e=0):
        if out is not None:
            self.d.ellipse([x0 - 1, y0 - 1, x1 + 1, y1 + 1], fill=out)
        self.d.ellipse([x0, y0, x1, y1], fill=fill)
        self.de.ellipse([x0 - (1 if out else 0), y0 - (1 if out else 0), x1 + (1 if out else 0), y1 + (1 if out else 0)], fill=255 if e else 0)

    def poly(self, pts, fill, e=0):
        self.d.polygon(pts, fill=fill); self.de.polygon(pts, fill=255 if e else 0)

    def line(self, pts, c, w=1, e=0):
        self.d.line(pts, fill=c, width=w); self.de.line(pts, fill=255 if e else 0, width=w)

    def pat(self, x, y, rows, c, e=0, s=1):
        for j, row in enumerate(rows):
            for i, ch in enumerate(row):
                if ch == '1':
                    self.R(x + i * s, y + j * s, s, s, c, e)

    def text(self, x, y, s, c, sc=1, e=0):
        cx = x
        for ch in s:
            g = DIG[ch]
            rows = [g[i * 3:(i + 1) * 3] for i in range(5)]
            self.pat(cx, y, rows, c, e, sc)
            cx += 4 * sc

    def heart(self, x, y, c, big=False, e=0):
        self.pat(x, y, HEART7 if big else HEART5, c, e)

    def shadow(self, x0, y0, x1, y1, a=60):
        lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(lay).ellipse([x0, y0, x1, y1], fill=(70, 30, 60, a))
        self.im.alpha_composite(lay)

    # ---------- zemin ----------
    def wall(self):
        P = self.P
        for y in range(0, 108):
            c = lerp(P['w1'], P['w2'], y / 108)
            self.R(0, y, W, 1, c)
            lc = lighten(c, P['stripe'] * 2)
            for x in range(0, W, 14):
                self.R(x, y, 7, 1, lc)
        # lambri
        self.R(0, 82, W, 26, P['wains'])
        self.R(0, 80, W, 3, P['rail'])
        self.R(0, 83, W, 1, darken(P['wains'], .1))
        pc = darken(P['wains'], .08)
        for x in range(5, W, 30):
            self.R(x, 88, 22, 1, pc); self.R(x, 104, 22, 1, pc); self.R(x, 88, 1, 17, pc); self.R(x + 21, 88, 1, 17, pc)
        # süpürgelik
        self.R(0, 108, W, 5, P['rail']); self.R(0, 112, W, 1, darken(P['wains'], .18))

    def floor(self):
        P = self.P
        self.R(0, 113, W, H - 113, P['fB'])
        rr = random.Random(7)
        for r in range(0, 8):
            y = 113 + r * 8
            off = (r % 2) * 18
            for x in range(-18 + off, W, 36):
                v = rr.uniform(-.05, .05)
                c = lighten(P['fA'], v) if v > 0 else darken(P['fA'], -v)
                self.R(x + 1, y + 1, 35, 7, c)
                self.R(x + 3, y + 3, 10, 1, lighten(c, .12))
        # duvar dibi gölgesi
        lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(lay).rectangle([0, 113, W, 118], fill=(90, 40, 70, 46))
        self.im.alpha_composite(lay)

    # ---------- pencere ----------
    def window(self, curtains=True, box=True):
        P = self.P
        x0, x1 = 70, 111
        d = self.d
        # çerçeve
        self.ell(x0, 14, x1, 56, OUT); self.R(x0 - 1, 35, 43, 53, OUT)
        self.ell(x0 + 1, 15, x1 - 1, 55, P['rail']); self.R(x0, 35, 41, 52, P['rail'])
        # cam maskesi
        gm = Image.new('L', (W, H), 0)
        g = ImageDraw.Draw(gm)
        g.ellipse([x0 + 3, 18, x1 - 3, 52], fill=255); g.rectangle([x0 + 3, 35, x1 - 3, 83], fill=255)
        sky = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        sd = ImageDraw.Draw(sky)
        n = self.night
        top = C(27, 29, 74) if n else P['sky1']
        bot = C(66, 52, 130) if n else P['sky2']
        for y in range(16, 84):
            sd.line([(0, y), (W, y)], fill=lerp(top, bot, (y - 16) / 68))
        if n:
            for (sx, sy, t) in [(80, 24, 1), (100, 22, 0), (86, 40, 0), (103, 36, 1), (78, 56, 0), (96, 50, 0), (106, 62, 0), (82, 70, 1)]:
                sd.point((sx, sy), fill=(255, 255, 255, 255))
                if t:
                    sd.point((sx - 1, sy), fill=(255, 255, 255, 200)); sd.point((sx + 1, sy), fill=(255, 255, 255, 200)); sd.point((sx, sy - 1), fill=(255, 255, 255, 200)); sd.point((sx, sy + 1), fill=(255, 255, 255, 200))
            # hilal ay
            sd.ellipse([94, 26, 107, 39], fill=(255, 243, 196, 255)); sd.ellipse([98, 24, 110, 36], fill=lerp(top, bot, .15))
        else:
            sd.ellipse([96, 24, 107, 35], fill=(255, 211, 90, 90)); sd.ellipse([98, 26, 105, 33], fill=(255, 211, 90, 255))
            for (cx, cy) in [(80, 46)]:
                sd.ellipse([cx, cy, cx + 14, cy + 6], fill=(255, 255, 255, 255)); sd.ellipse([cx + 5, cy - 4, cx + 16, cy + 4], fill=(255, 255, 255, 255))
        # tepeler
        hc1 = darken(P['hill1'], .35) if n else P['hill1']
        hc2 = darken(P['hill2'], .45) if n else P['hill2']
        for x in range(x0, x1 + 1):
            y1 = 64 + int(5 * math.sin((x - 70) / 9.0))
            y2 = 72 + int(4 * math.sin((x - 70) / 6.0 + 2))
            sd.line([(x, y1), (x, 83)], fill=hc1); sd.line([(x, y2), (x, 83)], fill=hc2)
        if self.theme == 'sakura':
            self._sakura_view(sd)
        if self.theme == 'garden':
            self._garden_view(sd)
        if self.theme == 'sky':
            self._sky_view(sd)
        self.im.paste(sky, (0, 0), gm)
        self.em.paste(255 if n else 0, (0, 0), gm)
        # kayıtlar
        self.R(90, 18, 2, 66, P['rail'] if False else C(255, 247, 251)); self.R(x0 + 3, 52, 36, 2, C(255, 247, 251))
        self.R(89, 18, 1, 66, darken(C(255, 247, 251), .12)); self.R(x0 + 3, 54, 36, 1, darken(C(255, 247, 251), .12))
        # denizlik
        self.rbox(66, 84, 50, 6, WOOD, r=2)
        self.R(68, 85, 46, 1, lighten(WOOD, .4))
        if box:
            self.flowerbox()
        if curtains:
            self.curtains()

    def _sakura_view(self, sd):
        for (x, y, r) in [(76, 30, 6), (84, 24, 5), (100, 28, 6), (90, 36, 6), (106, 44, 5), (78, 46, 5), (96, 48, 5)]:
            sd.ellipse([x - r, y - r, x + r, y + r], fill=(255, 183, 206, 255))
            sd.ellipse([x - r + 2, y - r + 2, x + r - 3, y + r - 3], fill=(255, 210, 225, 255))
        sd.line([(70, 58), (84, 50), (96, 40)], fill=(140, 90, 90, 255), width=2)
        for (x, y) in [(88, 60), (80, 66), (102, 58)]:
            sd.point((x, y), fill=(255, 190, 210, 255))

    def _garden_view(self, sd):
        for (x, y) in [(76, 62), (96, 58)]:
            sd.line([(x, y), (x, y + 10)], fill=(90, 160, 90, 255), width=1)
            sd.ellipse([x - 3, y - 3, x + 3, y + 3], fill=(255, 205, 70, 255)); sd.ellipse([x - 1, y - 1, x + 1, y + 1], fill=(160, 90, 50, 255))

    def _sky_view(self, sd):
        for (x, y) in [(74, 30), (100, 60)]:
            sd.ellipse([x, y, x + 16, y + 6], fill=(255, 255, 255, 255)); sd.ellipse([x + 4, y - 4, x + 14, y + 3], fill=(255, 255, 255, 255))

    def flowerbox(self):
        # havuç bahçesi
        gl, gd = C(124, 192, 138), C(79, 143, 96)
        for cx in (80, 91, 102):
            self.line([(cx, 77), (cx - 4, 68)], gd); self.line([(cx, 77), (cx, 66)], gl); self.line([(cx, 77), (cx + 4, 68)], gd)
            self.px(cx - 4, 67, gl); self.px(cx, 65, gd); self.px(cx + 4, 67, gl)
        self.rbox(74, 76, 36, 9, WOODD, r=2)
        self.R(75, 77, 34, 2, C(120, 78, 60))
        for cx in (78, 89, 100):
            self.R(cx, 76, 4, 2, C(255, 150, 50)); self.R(cx + 1, 78, 2, 1, C(255, 150, 50))
        self.px(95, 73, C(255, 143, 171)); self.px(94, 73, C(255, 143, 171)); self.px(96, 73, C(255, 143, 171)); self.px(95, 72, C(255, 143, 171)); self.px(95, 74, C(255, 143, 171)); self.px(95, 73, C(255, 217, 90))

    def curtains(self):
        P = self.P
        self.R(53, 10, 78, 2, C(141, 90, 115))
        for cx in (52, 131):
            self.ell(cx - 1, 9, cx + 2, 12, C(214, 170, 80), out=OUT)
        for side in ('L', 'R'):
            x0 = 58 if side == 'L' else 112
            wd = 12
            for y in range(13, 87):
                w = wd if y < 40 else (wd - 3 if y < 54 else wd - 3 + (y - 54) // 9)
                w = min(w, 14)
                xs = x0 if side == 'L' else x0 + wd - w + (14 - 12 if False else 0)
                if side == 'R':
                    xs = x0 + wd - w
                for i in range(w):
                    x = xs + i
                    c = P['cur1'] if ((i + (y // 14)) % 4) < 2 else P['cur2']
                    self.px(x, y, c)
                self.px(xs - 1, y, OUT); self.px(xs + w, y, OUT)
            # etek ucu
            hy = 86
            for i in range(14):
                x = (x0 + i) if side == 'L' else (x0 - 2 + i)
            self.R(x0 - 1 if side == 'L' else x0 - 2, 87, 14 if side == 'L' else 15, 1, OUT)
            # bağ
            bx = x0 if side == 'L' else x0 + 2
            self.R(bx - 1, 51, 11, 3, C(255, 243, 196)); self.R(bx - 1, 50, 11, 1, OUT); self.R(bx - 1, 54, 11, 1, OUT)
            self.heart(bx + 3, 49, C(238, 95, 134))

    # ---------- eşyalar ----------
    def clock(self):
        cx, cy = 24, 19
        self.ell(cx - 7, cy - 7, cx + 7, cy + 7, C(255, 247, 251), out=OUT)
        for (dx, dy) in [(0, -5), (5, 0), (0, 5), (-5, 0)]:
            self.px(cx + dx, cy + dy, C(201, 122, 153))
        if self.night:
            self.line([(cx, cy), (cx - 3, cy + 3)], OUT); self.line([(cx, cy), (cx, cy - 4)], OUT)
        else:
            self.line([(cx, cy), (cx + 2, cy - 4)], OUT); self.line([(cx, cy), (cx + 3, cy + 1)], OUT)
        self.px(cx, cy, C(238, 95, 134))

    def shelf(self):
        self.R(4, 46, 54, 3, WOOD); self.R(4, 46, 54, 1, lighten(WOOD, .5)); self.R(4, 49, 54, 1, OUT)
        self.poly([(8, 50), (8, 56), (14, 50)], WOODD); self.poly([(48, 50), (48, 56), (54, 50)], WOODD)
        # öpücük kavanozu
        self.R(8, 28, 12, 3, C(238, 95, 134)); self.R(8, 27, 12, 1, OUT); self.R(8, 31, 12, 1, OUT)
        self.rbox(8, 31, 12, 15, C(232, 246, 255), r=3)
        for (hx, hy) in [(11, 41), (15, 38), (12, 35), (16, 42), (10, 37)]:
            self.heart(hx, hy, C(238, 95, 134))
        self.R(10, 33, 1, 4, C(255, 255, 255))
        # çerçeve 1 (kalp)
        self.rbox(23, 34, 10, 12, C(255, 255, 255), out=C(201, 122, 153), r=1)
        self.heart(25, 37, C(238, 95, 134), big=True)
        # çerçeve 2 (E ♥ Ş)
        self.rbox(35, 36, 15, 10, C(255, 255, 255), out=C(201, 122, 153), r=1)
        self.text(37, 38, 'E', C(238, 95, 134)); self.heart(41, 38, C(238, 95, 134)); self.text(47, 38, 'S', C(238, 95, 134))
        self.px(48, 43, C(238, 95, 134))   # Ş çengeli
        # saksı
        self.R(52, 41, 6, 5, C(222, 128, 100)); self.R(51, 40, 8, 1, OUT)
        for pts in ([(55, 40), (51, 33), (54, 34)], [(55, 40), (55, 31), (57, 36)], [(55, 40), (59, 33), (58, 37)]):
            self.poly(pts, C(110, 186, 128))
        # şapka kutusu
        self.rbox(10, 54, 19, 8, C(201, 167, 238), r=2); self.R(11, 57, 17, 1, C(255, 143, 171))
        self.heart(17, 50, C(255, 143, 171))

    def wardrobe(self):
        self.R(4, 60, 38, 3, C(214, 120, 156)); self.R(4, 59, 38, 1, OUT)
        self.rbox(6, 62, 34, 52, C(240, 170, 196), r=1)
        for dx in (8, 24):
            self.rbox(dx, 66, 15, 44, C(255, 218, 232), out=C(200, 110, 150), r=1)
        self.heart(12, 82, C(238, 95, 134), big=True)
        # askı
        self.line([(31, 84), (31, 86)], OUT); self.line([(27, 90), (31, 86), (35, 90)], OUT); self.line([(27, 90), (35, 90)], OUT)
        self.R(22, 86, 2, 4, C(255, 217, 90)); self.R(23, 86, 2, 4, C(255, 217, 90))
        self.R(6, 114, 3, 4, OUT); self.R(37, 114, 3, 4, OUT)
        self.R(8, 73, 1, 8, C(255, 255, 255))

    def arcade(self):
        self.shadow(38, 112, 62, 120, 50)
        self.R(42, 118, 3, 2, OUT); self.R(55, 118, 3, 2, OUT)
        self.rbox(41, 66, 18, 52, C(184, 162, 255), r=2)
        self.R(42, 68, 16, 7, C(255, 143, 171)); self.R(42, 71, 16, 1, C(255, 217, 90))
        self.pat(44, 69, ['01010', '11111', '01110', '00100'], C(255, 255, 255)); self.pat(50, 69, ['01010', '11111', '01110', '00100'], C(255, 217, 90), s=1)
        self.R(44, 76, 12, 12, OUT)
        self.R(45, 77, 10, 10, C(35, 28, 80), e=1)
        # ekran: tavşan + havuç
        self.R(46, 80, 1, 3, C(255, 255, 255), 1); self.R(48, 80, 1, 3, C(255, 255, 255), 1); self.R(45, 83, 5, 3, C(255, 255, 255), 1)
        self.R(52, 83, 2, 3, C(255, 160, 60), 1); self.R(52, 82, 2, 1, C(120, 220, 140), 1)
        self.R(44, 90, 12, 6, C(150, 128, 235))
        self.R(47, 88, 1, 3, C(238, 238, 255)); self.ell(46, 86, 48, 88, C(238, 95, 134))
        self.ell(51, 91, 52, 92, C(255, 217, 90)); self.ell(54, 91, 55, 92, C(255, 143, 171))
        self.R(46, 99, 8, 9, C(150, 128, 235)); self.R(48, 101, 4, 1, OUT); self.R(47, 104, 6, 2, C(255, 217, 90))

    def calendar(self):
        x, y = 130, 14
        self.R(x + 1, y + 2, 24, 32, C(215, 168, 189))
        self.R(x, y, 24, 32, OUT); self.R(x + 1, y + 1, 22, 30, C(255, 253, 251))
        self.R(x + 1, y + 1, 22, 8, C(238, 95, 134))
        self.R(x + 5, y - 2, 2, 5, OUT); self.R(x + 17, y - 2, 2, 5, OUT)
        s = str(self.day_num)
        self.text(x + 12 - (len(s) * 4 - 1) * 2 // 1 // 1 + 0, y + 13, s, C(75, 42, 59), sc=2) if False else self.text(x + 5, y + 13, s, C(75, 42, 59), sc=2)
        self.heart(x + 10, y + 25, C(238, 95, 134))

    def nightstand(self):
        self.shadow(120, 114, 146, 121, 46)
        self.R(126, 116, 2, 4, OUT); self.R(138, 116, 2, 4, OUT)
        self.rbox(122, 94, 22, 23, WOOD, r=2)
        self.R(124, 104, 18, 1, WOODD); self.rbox(126, 107, 14, 7, lighten(WOOD, .3), out=WOODD, r=1); self.R(132, 110, 2, 2, C(214, 170, 80))
        # lamba
        self.R(131, 86, 3, 8, C(141, 90, 115)); self.R(128, 92, 9, 2, C(141, 90, 115))
        self.poly([(127, 74), (138, 74), (143, 87), (122, 87)], C(255, 233, 168) if not self.night else C(255, 229, 143), e=1)
        self.R(122, 87, 22, 1, C(227, 184, 79), e=1)
        self.R(128, 76, 2, 9, C(255, 247, 214), e=1)
        # kitap yığını
        self.R(137, 92, 5, 2, C(150, 128, 235)); self.R(138, 90, 4, 2, C(255, 143, 171))

    def canopy(self):
        P = self.P
        # tül
        lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        ld = ImageDraw.Draw(lay)
        ld.polygon([(149, 64), (177, 64), (180, 113), (145, 113)], fill=(226, 206, 252, 185))
        for x in (151, 156, 161, 166, 171, 176):
            ld.line([(x, 66), (x + (x - 163) // 5, 112)], fill=(196, 168, 240, 170))
        self.im.alpha_composite(lay)
        self.ell(148, 54, 176, 76, (0, 0, 0, 0)) if False else None
        # halka
        self.d.arc([147, 52, 177, 82], 180, 360, fill=C(214, 170, 80), width=2)
        self.d.arc([146, 51, 178, 83], 180, 360, fill=OUT, width=1)
        self.R(146, 66, 2, 3, C(214, 170, 80)); self.R(176, 66, 2, 3, C(214, 170, 80))
        # yıldızlar
        for (sx, sy) in [(154, 78), (166, 90), (160, 100), (172, 74), (150, 96)]:
            self.pat(sx, sy, ['010', '111', '010'], C(255, 243, 196), e=1)
        self.pat(158, 56, ['00100', '01110', '11111', '01110', '00100'], C(255, 217, 90), e=1)

    def string_lights(self, on=True):
        cols = [C(255, 217, 90), C(255, 143, 171), C(201, 167, 238), C(127, 220, 192)]
        pts = []
        for x in range(0, W):
            seg = x % 60
            y = 2 + int(7 * math.sin(math.pi * seg / 60))
            pts.append((x, y))
        for (x, y) in pts:
            self.px(x, y, C(141, 90, 115))
        self.bulbs = []
        for i, x in enumerate(range(6, W, 15)):
            y = pts[x][1]
            c = cols[i % 4]
            self.px(x, y + 1, OUT); self.R(x - 1, y + 2, 3, 3, c, e=1); self.px(x, y + 5, c, e=1)
            self.bulbs.append((x, y + 3, c))

    def bowl(self):
        self.shadow(22, 150, 52, 158, 50)
        self.ell(26, 143, 49, 154, C(246, 196, 83), out=C(201, 154, 46))
        self.ell(28, 142, 47, 147, C(214, 160, 50), out=C(201, 154, 46))
        # havuçlar
        for (cx, cy, fl) in [(32, 142, 1), (38, 140, 0), (43, 142, 1)]:
            self.poly([(cx - 2, cy), (cx + 2, cy), (cx + (2 if fl else -2), cy - 8 + (1 if fl else 0))], C(255, 150, 50)) if False else None
            self.line([(cx, cy), (cx + (3 if fl else -3), cy - 7)], C(255, 150, 50), w=2)
            self.px(cx + (3 if fl else -3), cy - 8, C(120, 220, 140)); self.px(cx + (2 if fl else -2), cy - 9, C(80, 170, 100)); self.px(cx + (4 if fl else -4), cy - 9, C(80, 170, 100))

    def rug(self):
        P = self.P
        tmp = Image.new('RGBA', (112, 100), (0, 0, 0, 0))
        td = ImageDraw.Draw(tmp)
        def heart(cx, cy, s, col):
            td.ellipse([cx - s, cy - s, cx, cy + s * 0.2], fill=col); td.ellipse([cx, cy - s, cx + s, cy + s * 0.2], fill=col)
            td.polygon([(cx - s - 1, cy - s * 0.3), (cx + s + 1, cy - s * 0.3), (cx, cy + s * 1.85)], fill=col)
        heart(56, 36, 33, P['rug2'])
        heart(56, 38, 29, P['rug'])
        heart(56, 41, 22, lighten(P['rug'], .12) if self.theme != 'sakura' else P['rug2'])
        tmp = tmp.resize((112, 43), Image.NEAREST)
        # kesikli kenar
        self.im.alpha_composite(tmp, (18, 125))

    def bed(self, sleeping=False):
        P = self.P
        self.shadow(94, 154, 182, 164, 50)
        self.rbox(97, 130, 83, 28, P['bed'], r=12)
        self.rbox(101, 133, 76, 20, P['bed2'], out=darken(P['bed'], .2), r=9)
        for x in range(106, 176, 8):
            self.R(x, 154, 4, 1, lighten(P['bed'], .35))
        # yastık
        self.rbox(103, 134, 22, 13, C(255, 243, 248), out=darken(P['bed'], .25), r=5)
        self.pat(110, 138, ['00100', '01100', '01110', '01100', '00100'], C(255, 217, 90)) if False else self.pat(111, 138, ['0110', '1100', '1100', '1100', '0110'], C(255, 217, 90))
        if not sleeping:
            self.rbox(128, 137, 47, 15, P['blanket'], out=darken(P['blanket'], .35), r=5)
            for x in range(132, 172, 8):
                self.heart(x, 141, lighten(P['blanket'], .6))
            self.R(130, 147, 43, 1, darken(P['blanket'], .15))

    def paste_bunny(self, name, x, y, flip=False):
        s = Image.open(BUN + name + '.png').convert('RGBA')
        if flip:
            s = s.transpose(Image.FLIP_LEFT_RIGHT)
        self.im.alpha_composite(s, (x, y - s.height))
        self.de.rectangle([x, y - s.height, x + s.width, y], fill=0)
        return s

    # ---------- tema süsleri ----------
    def theme_decor(self):
        if False:
            # köşeden sarkan sakura dalı
            self.line([(0, 22), (14, 30), (30, 36), (44, 38)], C(140, 90, 90), w=2)
            self.line([(14, 30), (20, 40)], C(140, 90, 90))
            for (x, y) in [(8, 26), (18, 32), (28, 36), (38, 38), (22, 42), (12, 34), (34, 32), (44, 41)]:
                self.ell(x - 2, y - 2, x + 2, y + 2, C(255, 183, 206)); self.px(x, y, C(255, 236, 241))
        if self.theme == 'sky':
            for (x, y) in [(6, 22), (132, 56), (150, 24), (112, 4)]:
                pass
            for (x, y, s) in [(142, 54, 1), (10, 10, 1), (150, 10, 0)]:
                self.ell(x, y + 4, x + 22, y + 10, C(255, 255, 255)); self.ell(x + 5, y, x + 16, y + 8, C(255, 255, 255))
            for (x, y) in [(52, 20), (122, 6), (172, 42), (6, 36)]:
                self.pat(x, y, ['010', '111', '010'], C(255, 255, 255))
        if self.theme == 'garden':
            # sarmaşık
            lc, ld = C(110, 186, 128), C(79, 143, 96)
            for sx, dirn in ((2, 1), (176, -1)):
                y = 0
                x = sx
                while y < 70:
                    self.px(x, y, ld); self.px(x + dirn, y, ld)
                    if y % 9 == 4:
                        self.ell(x + dirn * 2 - 1, y - 1, x + dirn * 2 + 2, y + 2, lc)
                        self.px(x + dirn * 2, y, lighten(lc, .4))
                    y += 1
                    x += int(math.sin(y / 6.0) * 0.9 + 0.5) if False else 0
                    if y % 7 == 0:
                        x += dirn
            for (x, y) in [(150, 60), (24, 6)]:
                pass

    def petals_layer(self):
        rr = random.Random(11)
        for _ in range(16):
            x, y = rr.randint(0, W - 3), rr.randint(20, 150)
            self.R(x, y, 2, 1, C(255, 190, 210)); self.px(x + 1, y + 1, C(255, 170, 196))

    # ---------- render ----------
    def render(self):
        L = self.lvl
        self.wall()
        self.floor()
        if L >= 10:
            self.string_lights()
            self.clock()
        if L >= 15:
            self.shelf()
        if L >= 25 and self.theme != 'pink':
            pass
        self.theme_decor()
        self.window(curtains=L >= 5, box=L >= 25)
        if L >= 15:
            self.arcade()
        if L >= 5:
            self.wardrobe()
        if L >= 10:
            self.calendar(); self.nightstand()
        if L >= 25:
            self.canopy()
        if L >= 5:
            self.rug()
        self.bowl()
        sleeping = self.bunny == 'sleep'
        self.bed(sleeping)
        if self.bunny == 'front':
            self.shadow(56, 150, 96, 158, 70)
            self.paste_bunny('front' if self.outfit == 'classic' else 'o_%s/front' % self.outfit, 55, 157)
        elif self.bunny == 'sit':
            self.shadow(54, 150, 100, 158, 70)
            self.paste_bunny('sit', 52, 157)
        elif self.bunny == 'sleep':
            self.paste_bunny('sleep' if self.outfit == 'classic' else 'o_%s/sleep' % self.outfit, 101, 154)
            for (x, y, s) in [(160, 118, 2), (167, 110, 1)]:
                self.pat(x, y, ['111', '001', '010', '100', '111'][:5], C(201, 167, 238), e=1) if s == 2 else self.pat(x, y, ['11', '01', '10', '11'], C(201, 167, 238), e=1)
        if self.petals or self.theme == 'sakura':
            self.petals_layer()
        return self.finish()

    def finish(self):
        im = self.im
        if self.night:
            em = self.em
            # kararma
            tint = Image.new('RGBA', (W, H), (0, 0, 0, 0))
            px = im.load(); ep = em.load(); tp = tint.load()
            for y in range(H):
                for x in range(W):
                    r, g, b, a = px[x, y]
                    if a and not ep[x, y]:
                        px[x, y] = (int(r * .50), int(g * .46), int(b * .74), a)
            # ışıklar (bantlı parıltı)
            glow = Image.new('RGBA', (W, H), (0, 0, 0, 0))
            gd = ImageDraw.Draw(glow)
            for (cx, cy, rad, col, al) in [(133, 82, 34, (255, 214, 120), 14), (133, 82, 22, (255, 220, 130), 18), (133, 82, 11, (255, 230, 150), 26)]:
                gd.ellipse([cx - rad, cy - rad, cx + rad, cy + rad], fill=col + (al,))
            if self.lvl >= 10:
                for (bx, by, c) in self.bulbs:
                    gd.ellipse([bx - 5, by - 5, bx + 5, by + 5], fill=c[:3] + (38,))
                    gd.ellipse([bx - 3, by - 3, bx + 3, by + 3], fill=c[:3] + (60,))
            if self.lvl >= 15:
                gd.ellipse([36, 74, 66, 100], fill=(160, 140, 255, 34))
            # ay ışığı huzmesi
            gd.polygon([(76, 86), (106, 86), (128, 150), (70, 150)], fill=(190, 190, 255, 12))
            im.alpha_composite(glow)
        return im


def save(name, **kw):
    s = Scene(**kw)
    img = s.render()
    img.save(os.path.join(OUTD, name + '.png'))
    return img


OUTD = os.environ.get('OUTD', '/tmp/room_out')
os.makedirs(OUTD, exist_ok=True)

if __name__ == '__main__':
    save('day', theme='pink', mode='day', bunny='front')
    save('night', theme='pink', mode='night', bunny='sleep')
    for t in ('sakura', 'sky', 'garden'):
        save('theme_' + t, theme=t, mode='day', bunny='front')
    for l in (1, 5, 10, 15, 25):
        save('lvl_%d' % l, theme='pink', mode='day', lvl=l, bunny='front')
    print('ok')
