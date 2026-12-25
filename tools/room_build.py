#!/usr/bin/env python3
"""Uygulamadaki oda görsellerini üretir: python3 tools/room_build.py (çıktı: room/).
Tabanlarda hareketli parçalar (saat kolları, takvim sayısı, kavanoz kalpleri, mama, havuçlar, yatak) yoktur;
onları index.html üstüne çizer."""
import os, sys
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('OUTD', '/tmp/room_out')
from room_art import Scene, THEMES, C, OUT, W, H, lighten, darken, WOOD, WOODD

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'room')


class Base(Scene):
    lamp_on = True

    def clock(self):
        cx, cy = 24, 19
        self.ell(cx - 7, cy - 7, cx + 7, cy + 7, C(255, 247, 251), out=OUT)
        for (dx, dy) in [(0, -5), (5, 0), (0, 5), (-5, 0)]:
            self.px(cx + dx, cy + dy, C(201, 122, 153))

    def text(self, *a, **k):
        if self._cal:
            return
        super().text(*a, **k)

    _cal = False

    def calendar(self):
        self._cal = True
        super().calendar()
        self._cal = False

    def shelf(self):
        super().shelf()
        # kavanozu boşalt (kalpler uygulamada borca göre çizilir)
        self.rbox(8, 31, 12, 15, C(232, 246, 255), r=3)
        self.R(10, 33, 1, 4, C(255, 255, 255))

    def flowerbox(self):
        self.rbox(74, 76, 36, 9, WOODD, r=2)
        self.R(75, 77, 34, 2, C(120, 78, 60))

    def nightstand(self):
        super().nightstand()
        if not self.lamp_on:
            self.poly([(127, 74), (138, 74), (143, 87), (122, 87)], C(214, 184, 150))
            self.R(122, 87, 22, 1, C(170, 135, 90))
            self.R(128, 76, 2, 9, C(228, 206, 176))
            self.R(137, 92, 5, 2, C(150, 128, 235)); self.R(138, 90, 4, 2, C(255, 143, 171))

    def bowl(self):
        self.shadow(22, 150, 52, 158, 50)
        self.ell(26, 143, 49, 154, C(246, 196, 83), out=C(201, 154, 46))
        self.ell(28, 142, 47, 147, C(214, 160, 50), out=C(201, 154, 46))

    def bed(self, sleeping=False):
        pass

    def finish(self):
        if self.night and not self.lamp_on:
            im, ep = self.im.load(), self.em.load()
            for y in range(H):
                for x in range(W):
                    r, g, b, a = im[x, y]
                    if a and not ep[x, y]:
                        im[x, y] = (int(r * .40), int(g * .37), int(b * .64), a)
            glow = Image.new('RGBA', (W, H), (0, 0, 0, 0))
            gd = ImageDraw.Draw(glow)
            for (bx, by, c) in self.bulbs:
                gd.ellipse([bx - 5, by - 5, bx + 5, by + 5], fill=c[:3] + (38,))
                gd.ellipse([bx - 3, by - 3, bx + 3, by + 3], fill=c[:3] + (60,))
            gd.ellipse([36, 74, 66, 100], fill=(160, 140, 255, 34))
            gd.polygon([(76, 86), (106, 86), (128, 150), (70, 150)], fill=(190, 190, 255, 12))
            self.im.alpha_composite(glow)
            return self.im
        return super().finish()


def tint(im):
    px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = px[x, y]
            px[x, y] = (int(r * .50), int(g * .46), int(b * .74), a)
    return im


def save(im, name):
    im.save(os.path.join(ROOT, name + '.png'), optimize=True)


def main():
    os.makedirs(ROOT, exist_ok=True)
    for t in THEMES:
        for kind, mode, lamp in (('day', 'day', True), ('night', 'night', True), ('off', 'night', False)):
            s = Base(theme=t, mode=mode, lvl=99, bunny='none')
            s.lamp_on = lamp
            save(s.render(), '%s_%s' % (t, kind))
        # yatak: [gündüz, gündüz uyurken (battaniyesiz), gece, gece uyurken]
        strip = Image.new('RGBA', (85 * 4, 38), (0, 0, 0, 0))
        for i, (night, sleeping) in enumerate([(0, 0), (0, 1), (1, 0), (1, 1)]):
            s = Scene(theme=t, mode='day')
            s.bed(bool(sleeping))
            fr = s.im.crop((95, 128, 180, 166))
            strip.paste(tint(fr) if night else fr, (85 * i, 0))
        save(strip, 'bed_' + t)
    # havuç bahçesi: 10 büyüme adımı (sütun), gündüz/gece (satır); kare = x72..112, y62..80
    gl, gd, org = C(124, 192, 138), C(79, 143, 96), C(255, 150, 50)
    g = Image.new('RGBA', (400, 36), (0, 0, 0, 0))
    for n in range(10):
        s = Scene()
        for i, cx in enumerate((80, 91, 102)):
            st = max(0, min(3, n - 3 * i))
            if st == 1:
                s.line([(cx, 75), (cx, 73)], gl); s.px(cx - 1, 72, gd); s.px(cx + 1, 72, gd)
            elif st == 2:
                s.line([(cx, 75), (cx - 3, 70)], gd); s.line([(cx, 75), (cx, 69)], gl); s.line([(cx, 75), (cx + 3, 70)], gd)
            elif st == 3:
                s.line([(cx, 75), (cx - 4, 68)], gd); s.line([(cx, 75), (cx, 65)], gl); s.line([(cx, 75), (cx + 4, 68)], gd)
                s.px(cx - 4, 67, gl); s.px(cx, 64, gd); s.px(cx + 4, 67, gl)
                s.R(cx - 2, 76, 5, 2, org); s.R(cx - 1, 78, 3, 1, org); s.px(cx, 79, org)
        fr = s.im.crop((72, 62, 112, 80))
        g.paste(fr, (40 * n, 0))
        g.paste(tint(fr.copy()), (40 * n, 18))
    save(g, 'garden')
    print('ok', len(os.listdir(ROOT)))


if __name__ == '__main__':
    main()
