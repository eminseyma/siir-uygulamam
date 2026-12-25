#!/usr/bin/env python3
"""Adana kebap ve arabaşı yemek çizimleri: python3 tools/food_build.py (çıktı: bunny/)."""
import os
from PIL import Image, ImageDraw

OUT = (110, 52, 62, 255)
DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'bunny')


def outline(im):
    """dolu piksellerin çevresine 1px koyu çizgi"""
    src = im.copy().load(); px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            if src[x, y][3]:
                continue
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nx, ny = x + dx, y + dy
                if 0 <= nx < im.width and 0 <= ny < im.height and src[nx, ny][3] > 200:
                    px[x, y] = OUT
                    break
    return im


def adana():
    im = Image.new('RGBA', (36, 26), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    # lavaş
    d.ellipse([2, 12, 33, 23], fill=(244, 214, 160, 255))
    d.ellipse([5, 13, 30, 20], fill=(252, 230, 184, 255))
    for x, y in [(8, 20), (14, 21), (22, 21), (28, 18), (6, 17)]:
        d.point((x, y), fill=(206, 160, 100, 255))
    # şiş
    d.line([(1, 14), (34, 10)], fill=(176, 184, 196, 255))
    d.point((34, 10), fill=(230, 236, 244, 255))
    # kıyma (boğum boğum)
    for i, x in enumerate(range(6, 27, 5)):
        y = 9 - (i + 1) // 2
        d.ellipse([x, y, x + 6, y + 6], fill=(158, 74, 48, 255))
        d.line([(x + 2, y + 1), (x + 4, y + 1)], fill=(204, 112, 66, 255))
        d.point((x + 3, y + 4), fill=(96, 40, 30, 255)); d.point((x + 5, y + 3), fill=(230, 80, 60, 255))
    # közlenmiş domates ve biber
    d.ellipse([3, 17, 9, 22], fill=(232, 76, 64, 255)); d.point((5, 18), fill=(255, 160, 140, 255))
    d.line([(22, 19), (30, 17)], fill=(92, 156, 70, 255), width=3); d.point((31, 16), fill=(60, 110, 48, 255))
    d.point((15, 19), fill=(92, 156, 70, 255)); d.point((17, 18), fill=(232, 76, 64, 255))
    return outline(im)


def arabasi():
    im = Image.new('RGBA', (36, 28), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    # kâse
    d.pieslice([2, 5, 27, 27], 0, 180, fill=(96, 150, 214, 255))
    d.rectangle([9, 25, 20, 26], fill=(72, 118, 180, 255))
    d.line([(4, 20), (25, 20)], fill=(236, 244, 255, 255))
    for x in (7, 12, 17, 22):
        d.point((x, 22), fill=(236, 244, 255, 255))
    d.ellipse([2, 11, 27, 21], fill=(236, 244, 255, 255))
    # çorba
    d.ellipse([4, 13, 25, 19], fill=(214, 92, 44, 255))
    d.ellipse([6, 13, 20, 16], fill=(234, 122, 56, 255))
    for x, y in [(9, 16), (14, 15), (19, 17), (12, 18)]:
        d.rectangle([x, y, x + 1, y], fill=(255, 230, 170, 255))  # tavuk
    for x, y in [(8, 14), (17, 14), (21, 15), (15, 17)]:
        d.point((x, y), fill=(120, 40, 30, 255))  # biber
    im = outline(im); d = ImageDraw.Draw(im)
    # hamur parçaları (küp küp)
    for x, y in [(27, 21), (23, 22), (29, 17)]:
        d.rectangle([x, y, x + 5, y + 4], fill=OUT)
        d.rectangle([x + 1, y + 1, x + 4, y + 3], fill=(255, 250, 236, 255))
        d.line([(x + 1, y + 3), (x + 4, y + 3)], fill=(226, 212, 186, 255))
    # buhar
    for x in (9, 15, 21):
        for i, (dx, y) in enumerate([(0, 9), (1, 8), (1, 7), (0, 6), (0, 5), (1, 4)]):
            d.point((x + dx, y - (2 if x == 15 else 0)), fill=(196, 176, 200, 255))
    return im


for name, fn in (('food_adana', adana), ('food_arabasi', arabasi)):
    fn().save(os.path.join(DIR, name + '.png'), optimize=True)
    print(name, Image.open(os.path.join(DIR, name + '.png')).size)
