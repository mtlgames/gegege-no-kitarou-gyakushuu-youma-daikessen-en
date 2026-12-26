"""English graphics: redraws every picture of docs/re/graphics.md from the original archive and the fonts.

    python -X utf8 tools/gfx.py sheet OUT_DIR [NAME..]   before/after picture of every redraw (or the named ones)
    python -X utf8 tools/gfx.py check                    every redraw runs, changes pixels, and every survey row has one

build.py calls apply(entries). Nothing drawn is stored in the repo: labels sit on the game's own art.
Each redraw is a function in REDRAWS, keyed by the rows (images) it covers.
"""
import argparse
import os
import re
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
import entext  # noqa: E402
import sprites  # noqa: E402
from gfxlib import (Art, BRUSH, LOGO, SIGN, fill_grain, fill_smooth, fit, grow, lettering, over, place,  # noqa: E402
                    quantize)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLEAR = (0, 0, 0, 0)


def blank(w, h):
    return np.zeros((h, w, 4), np.uint8)


# 024: title screen
WHITE, BLUE, RED, ROSE = (255, 255, 255), (82, 90, 173), (115, 24, 24), (239, 189, 189)
TITLE_MENU = [  # frame of group 3, text, cell u, v, w, centre x (sprite coordinates), y
    (1, "New Game", 136, 0, 72, -29, 40), (2, "Continue", 136, 24, 72, -22, 64),
    (3, "Encyclopedia", 136, 48, 96, 86, 64), (4, "Options", 136, 72, 72, 86, 40),
    (5, "Sound", 0, 0, 64, 25, -96), (6, "Stereo", 0, 24, 56, -10, -71), (7, "Mono", 0, 48, 56, 56, -71),
    (8, "Rumble", 136, 96, 72, 25, -44), (9, "On", 0, 96, 32, -2, -23), (10, "Off", 32, 96, 40, 55, -23),
    (11, "Difficulty", 0, 120, 88, 25, 3), (12, "Easy", 0, 152, 56, -36, 33), (13, "Normal", 0, 176, 56, 25, 33),
    (14, "Hard", 64, 0, 72, 90, 33), (15, "OK", 56, 152, 48, 25, 61)]
TITLE_RED = {5, 8, 11, 15}


def logo_text(w, h, top_size, bottom_size, stroke):
    """'Counterattack!' over 'The Great Yokai Battle' in a w x h box: (fill, ink)."""
    top = fit("Counterattack!", LOGO, w, h, top_size, stroke)
    low = fit("The Great Yokai Battle", LOGO, w, h, bottom_size, stroke, narrow=0.6)
    return [np.maximum(a, b) for a, b in zip(place(top, w, h, valign="top"), place(low, w, h, valign="bottom"))]


def title(archive):
    art = Art(archive, 0, 24)
    cells = {f: (cell := art.frame(24, 3, f)[0], art.palette(cell[1][1])) for f, *_ in TITLE_MENU}
    for _, (at, r) in [(f, c[0]) for f, c in cells.items()]:
        art.put(r[0], r[2], r[3], np.zeros((r[5], r[4]), np.uint8))
    for f, text, u, v, w, cx, y in TITLE_MENU:
        (at, r), palette = cells[f]
        colors = (ROSE, RED) if f in TITLE_RED else (WHITE, BLUE)
        maps = place(fit(text, BRUSH, w, 24, 21, 1.0, line=True), w, 24)
        art.put(r[0], u, v, quantize(over(blank(w, 24), maps, *colors, cut=0.3), palette))
        art.record(24, at, u=u, v=v, w=w, h=24, x=cx - w // 2, y=y)

    # (c) line: only the first holder is Japanese; the rest moves right to make room
    (at2, r2), (at1, r1) = art.frame(24, 3, 0)
    line, rest = art.get(*[r1[0], *r1[2:6]]), 47
    maps = fit("Mizuki Pro", SIGN, 60, 14, 12.5, 1.0)
    shift = 12 + maps[0].shape[1] - rest
    new = np.zeros_like(line)
    new[:, :12] = line[:, :12]
    new[:, rest + shift:] = line[:, rest:-shift]
    if line[:, -shift:].any():
        raise ValueError("the copyright line does not fit its cell")
    label = over(blank(maps[0].shape[1], 16), place(maps, maps[0].shape[1], 16, dy=0), (231, 231, 231), (8, 8, 8))
    new[:, 12:rest + shift] = quantize(label, art.palette(r1[1]))
    art.put(r1[0], r1[2], r1[3], new)
    art.record(24, at1, x=r1[6] - shift // 2)
    art.record(24, at2, x=r2[6] - shift // 2 + shift)

    # white logo
    records = [r for _, r in art.frame(24, 5, 2)]
    w, h = 288, 64
    art.put_picture(records, over(blank(w, h), logo_text(w, h, 33, 27, 1.2), WHITE, (173, 165, 156)))
    records = [r for _, r in art.frame(24, 5, 11)]
    fill, ink = place(fit("GeGeGe no Kitaro", LOGO, 152, 23, 22, 1.6, narrow=0.6), 152, 40, valign="top")
    art.put_picture(records, over(blank(152, 40), (ink * (1 - fill), ink * (1 - fill)), (222, 222, 222), cut=0.45))
    records = [r for _, r in art.frame(24, 5, 3)]
    maps = place(fit("Press the START button!", BRUSH, 136, 16, 18, 0.6, narrow=0.6), 136, 24, valign="top")
    art.put_picture(records, over(blank(136, 24), maps, WHITE, (148, 140, 132)))

    # colour logo: take the old one off the moon, then letter it again
    records = [r for _, r in art.frame(24, 2, 0)]
    pic = art.picture(records)
    rgb = pic[..., :3].astype(int)
    red = (rgb[..., 0] > 70) & (rgb[..., 1] < 45) & (rgb[..., 2] < 70) & (pic[..., 3] > 0)
    black = (rgb.sum(2) < 90) & (pic[..., 3] > 0)
    mask = np.zeros(red.shape, bool)
    mask[34:72, 86:240] = (grow(red, 2) | black)[34:72, 86:240]
    mask[57:121, 14:308] |= grow(red, 5)[57:121, 14:308]
    clean = fill_smooth(pic, mask)
    maps = [np.zeros(mask.shape, np.float32) for _ in range(2)]
    for m, part in zip(maps, logo_text(292, 64, 33, 27, 2.2)):
        m[56:120, 14:306] = part
    shade = np.linspace(1.12, 0.72, 160)[:, None, None]
    clean = over(clean, maps, np.array([190, 6, 28]) * shade, (12, 4, 4), cut=0.4)
    head = [np.zeros(mask.shape, np.float32) for _ in range(2)]
    for m, part in zip(head, place(fit("GeGeGe no Kitaro", LOGO, 156, 30, 23, 1.6, narrow=0.6), 160, 32)):
        m[30:62, 83:243] = part
    art.put_picture(records, over(clean, head, (10, 6, 6), (196, 10, 30), cut=0.4))
    art.commit()


# 000: boss names, helper tiles, pause. The sprite records are in entry 3's first section (type 0xD), one per frame.
T_HUD, HUD = 0xD, 0xD                    # section type; texture page
BOSSES = [  # record offset, name, cell u, v, w (19 px high unless given)
    (0xA690, "Omukade", 100, 80, 68, 19), (0xA590, "Moryo", 148, 137, 40, 19), (0xA5B0, "Kaminari", 140, 118, 60, 19),
    (0xA5D0, "Hakusanbo", 88, 99, 72, 19), (0xA5F0, "Yuki-Otoko", 0, 176, 72, 16), (0xA610, "Yuki-Onna", 0, 192, 72, 16),
    (0xA630, "Gashadokuro", 0, 137, 84, 19), (0xA650, "Wanyudo", 0, 156, 64, 19), (0xA670, "Yagyo-san", 64, 156, 68, 19),
    (0xA6B0, "Tantanbo", 84, 137, 64, 19), (0xA6D0, "Futakuchi-Onna", 0, 80, 100, 19),
    (0xA6F0, "Kamaitachi", 0, 118, 72, 19), (0xA710, "Frankenstein", 0, 99, 88, 19),
    (0xA730, "Rafflesia", 132, 156, 64, 19), (0xA750, "Vampire Dracula", 56, 216, 106, 19), (0xA770, "Backbeard", 72, 118, 68, 19)]
TILES = [("Nuri", 0, 0), ("Ittan", 24, 0), ("Suna", 48, 0), ("Kona", 0, 24), ("Nezu", 24, 24), ("Neko", 48, 24),
         ("Tsuru", 8, 208)]    # Tsurube-Bi, in the Underground Cave


def hud(archive):
    art = Art(archive, 0, 3)
    old = [sprites.RECORD.unpack_from(art.table(3, T_HUD), b[0]) for b in BOSSES]
    for r in old:
        art.put(HUD, r[2], r[3], np.zeros((r[5], r[4]), np.uint8))
    for (at, name, u, v, w, h), r in zip(BOSSES, old):
        if art.get(HUD, u, v, w, h).any():
            raise ValueError(f"the cell of {name} covers another picture")
        maps = place(fit(name, BRUSH, w, h, 19, 0.9, narrow=0.6), w, h, align="right")
        art.label(HUD, r[1], u, v, over(blank(w, h), maps, WHITE, (24, 24, 24), cut=0.4))
        art.record(3, at, T_HUD, u=u, v=v, w=w, h=h, x=r[6] + r[4] - w, y=67)
    # the ring drawn over it curves up at the right: keep the "!" clear of it
    pause = place(fit("Break time!", BRUSH, 92, 32, 25, 0.7), 104, 32, dx=-5)
    art.label(HUD, 0x7FC0, 72, 40, over(blank(104, 32), pause, WHITE, (24, 24, 24), cut=0.4))
    for text, u, v in TILES:
        tile = art.rgba(HUD, 0x7FC2, u, v, 24, 24)
        inner = np.zeros((24, 24), bool)
        inner[4:19, 2:22] = True
        mask = grow((tile[..., :3].astype(int).sum(2) < 330) & inner, 1) & inner
        clean = fill_smooth(tile, mask)
        maps = place(fit(text, SIGN, 18, 14, 11, narrow=0.6), 24, 24, dy=-1)
        art.label(HUD, 0x7FC2, u, v, over(clean, maps, (8, 8, 8)))
    art.commit()


# 023: the 80th birthday seal on the logo screen
def seal(archive):
    art = Art(archive, 0, 23)
    r = art.frame(23, 2, 0)[0][1]
    pic = art.rgba(*r[:6])
    inside = pic[13:99, 8:101]
    inside[:] = (255, 255, 255, 255)
    red = tuple(int(c) for c in art.palette(r[1])[1][:3])
    for text, size, y, h in (("Celebrating", 18, 0, 19), ("Shigeru Mizuki's", 18, 19, 18), ("80th", 32, 37, 26),
                             ("Birthday", 20, 63, 21)):
        maps = place(fit(text, BRUSH, 88, h, size, narrow=0.6), 93, h)
        inside[y:y + h] = over(inside[y:y + h], maps, red)
    art.label(r[0], r[1], r[2], r[3], pic)
    art.commit()


# 055: the banner of Yokai Castle, three frames of a cloth in the wind
def banner(archive):
    art = Art(archive, 0, 55)
    fill, ink = lettering("Yokai Castle", BRUSH, 22, 0)
    maps = [np.rot90(m, -1) for m in place((fill, ink), 116, 24)]
    for f in range(3):
        r = next(r for _, r in art.frame(55, 1, f) if r[1] == 0x7942)
        pic = art.rgba(*r[:6])
        luma = pic[..., :3].astype(int).sum(2)
        zone = np.zeros(luma.shape, bool)
        zone[10:122, 7:31] = True
        solid = pic[..., 3] > 0
        edge = grow(~solid, 2)
        mask = grow((luma < 150) & solid & zone & ~edge, 1) & solid & zone & ~edge
        clean = fill_grain(pic, mask, axis=0)
        cell = [np.zeros(luma.shape, np.float32) for _ in range(2)]
        for m, part in zip(cell, maps):
            m[8:8 + part.shape[0], 5:5 + part.shape[1]] = part  # left of centre: the right edge is torn
            m[~solid] = 0
        art.label(r[0], r[1], r[2], r[3], over(clean, cell, (16, 8, 8)))
    art.commit()


# 068: Kitaro's house (menu plates, letters, helper plaques, orbs) and the map
WOOD = 0x16                              # texture page of the menu; free: u 96-183, v 0-111 and right of it down to 111
LETTERS = [  # frame of group 5, sender, cell u, v, w
    (62, "a Young Monk", 0, 208, 92), (63, "the Mountaineers", 0, 144, 104), (64, "the Mansion's Owner", 0, 160, 104),
    (65, "a Girl", 0, 128, 40), (66, "a Hunter", 104, 144, 56), (67, "a Coal Miner", 0, 240, 84),
    (68, "the Village Children", 0, 176, 104), (69, "a Villager", 0, 192, 48), (70, "a Woodcutter", 0, 224, 84)]
PLAQUES = [(31, "Suna-\nkake-\nBabaa"), (32, "Konaki\n-Jijii"), (33, "Nuri-\nkabe"), (34, "Ittan-\nMomen"),
           (35, "Neko-\nMusu-\nme"), (36, "Nezumi\n-Otoko")]
PLACES = {41: "Kitaro's House", 42: "Yokai World Graveyard", 43: "GeGeGe Forest", 44: "Thunder Rock Mountain",
          45: "Haunted Mansion", 46: "Eternal Snow Mountain", 47: "Ice Cave", 48: "Weeping Demon Graveyard",
          49: "Plain of Tears", 50: "Diamond Cave", 51: "Underground Cave", 52: "Hundredfoot Village", 53: "Spookwood",
          54: "Yokai Castle", 58: "Flying Yokai Castle"}
SIGNS = {1: 47, 2: 49, 3: 54}            # the same names once more, centred on a point
SHELVES = [(WOOD, 96, v, 152) for v in (24, 40, 56, 72)] + [(0x1A, 112, v, 104) for v in range(88, 168, 16)] + \
          [(0x19, 176, v, 72) for v in range(120, 216, 16)] + [(WOOD, 96, 88, 88), (0x1A, 56, 240, 192)]
SCROLL_W, SCROLL_X = 150, 18


def clean_wood(pic, zone, axis, limit, spread=1):
    """Take dark brush strokes off a wooden board."""
    inner = np.zeros(pic.shape[:2], bool)
    x0, y0, x1, y1 = zone
    inner[y0:y1, x0:x1] = True
    mask = grow((pic[..., :3].astype(int).sum(2) < limit) & inner, spread) & inner
    return fill_grain(pic, mask, axis)


def house_menu(art):
    (_, plate), = art.frame(68, 5, 0)
    clut = plate[1]
    board = clean_wood(art.rgba(*plate[:6]), (13, 4, 74, 19), 1, 330, 2)
    art.label(WOOD, clut, plate[2], plate[3],
              over(board, place(fit("Mailbox", BRUSH, 54, 16, 16.5), 88, 24), (16, 8, 8)))
    for frame, text, u, v in ((1, "Go Out", 192, 208), (2, "Save", 104, 112), (30, "Friends", 104, 128)):
        y = art.frame(68, 5, frame)[1][1][7]
        label = over(board, place(fit(text, BRUSH, 54, 16, 16.5), 88, 24), (16, 8, 8))[4:20, 16:72]
        art.label(WOOD, clut, u, v, label)
        art.set_frame(68, 5, frame, [(WOOD, clut, u, v, 56, 16, plate[6] + 16, y + 4), (*plate[:7], y)])


def letters(art):
    clut = 0x78CD
    light, dark = (239, 239, 239), (41, 41, 41)
    for _, records in [(f, art.frame(68, 5, f)) for f, *_ in LETTERS]:
        for _, r in records:
            art.put(WOOD, r[2], r[3], np.zeros((r[5], r[4]), np.uint8))
    lead = fit("Letter from", BRUSH, 64, 16, 15, 0.7, line=True)
    lead_w = lead[0].shape[1]
    art.label(WOOD, clut, 40, 128, over(blank(64, 16), place(lead, 64, 16, align="left"), light, dark))
    for frame, sender, u, v, w in LETTERS:
        maps = place(fit(sender, BRUSH, w, 16, 15, 0.7, line=True), w, 16, align="left")
        art.label(WOOD, clut, u, v, over(blank(w, 16), maps, light, dark))
        art.set_frame(68, 5, frame, [(WOOD, clut, 40, 128, 64, 16, 0, -8), (WOOD, clut, u, v, w, 16, lead_w + 4, -8)])


def plaques(art):
    for frame, text in PLAQUES:
        (_, r), = art.frame(68, 5, frame)
        board = clean_wood(art.rgba(*r[:6]), (4, 11, 28, 61), 0, 200)
        maps = place(fit(text, BRUSH, 29, 46, 13, 0.8, spacing=0, narrow=0.85), 32, 64, dy=3)
        art.label(r[0], r[1], r[2], r[3], over(board, maps, (8, 8, 8), (206, 165, 132)))  # pale rim against the grain


def orbs(art):
    (_, ring), = art.frame(68, 5, 37)
    lit = [art.frame(68, 5, f)[0][1] for f in (38, 39, 40)]
    yy, xx = np.mgrid[:32, :32]
    disc = (yy - 15.5) ** 2 + (xx - 15.5) ** 2 < 13.5 ** 2
    spots = [(r[6] - ring[6], r[7] - ring[7]) for r in lit]
    frame = art.rgba(*ring[:6])
    for orb, color in (([art.rgba(*r[:6]) for r in lit], (255, 255, 255)),
                       ([frame[y:y + 32, x:x + 32].copy() for x, y in spots], (140, 140, 140))):
        stack = np.stack(orb)
        darkest = stack[..., :3].astype(int).sum(3).argmin(0)
        plain = np.take_along_axis(stack, darkest[None, ..., None], 0)[0]
        for n, pic in enumerate(orb):
            pic[disc] = plain[disc]
            maps = place(fit("123"[n], BRUSH, 24, 24, 25), 32, 32)
            orb[n] = over(pic, maps, color)
        if color == (255, 255, 255):
            for r, pic in zip(lit, orb):
                art.label(r[0], r[1], r[2], r[3], pic)
        else:
            for (x, y), pic in zip(spots, orb):
                frame[y:y + 32, x:x + 32] = pic
    art.label(ring[0], ring[1], ring[2], ring[3], frame)
    (_, r), = art.frame(68, 5, 41)
    maps = place(fit("Play Time", BRUSH, 64, 16, 16.5, 0.8), 64, 16)
    art.label(r[0], r[1], r[2], r[3], over(blank(64, 16), maps, (231, 231, 231), (24, 8, 115), cut=0.4))


def map_labels(art):
    """Place names on the map's scroll, which gets a longer piece of itself in the middle."""
    (_, r), = art.frame(68, 6, 57)
    scroll = art.rgba(*r[:6])
    grow_by = SCROLL_W - r[4]
    middle = scroll[:, 56 - grow_by // 2:56]
    scroll = np.concatenate([scroll[:, :56], middle[:, ::-1], middle, scroll[:, 56:]], axis=1)
    art.label(WOOD, r[1], 96, 0, scroll)
    for group in (6, 7):
        at, record = art.frame(68, group, 57)[0]
        art.record(68, at, tpage=WOOD, u=96, v=0, w=SCROLL_W, x=SCROLL_X)
    centre = 10 + (SCROLL_W - 18) // 2   # of the paper, without the roller at its right end
    room = [[*shelf] for shelf in SHELVES]
    maps = {f: fit(t, BRUSH, 126, 16, 15.5, narrow=0.66) for f, t in PLACES.items()}
    cells = {}
    for f in sorted(maps, key=lambda f: -maps[f][0].shape[1]):
        widest = max(s[3] for s in room)
        if maps[f][0].shape[1] + 2 > widest:
            maps[f] = fit(PLACES[f], BRUSH, widest - 2, 16, 15.5, narrow=0.66)
        w = maps[f][0].shape[1] + 2
        shelf = min((s for s in room if s[3] >= w), key=lambda s: s[3])
        tpage, u, v, left = shelf
        shelf[1], shelf[3] = u + w, left - w
        x = centre - w // 2
        paper = scroll[7:23, x:x + w]
        art.label(tpage, r[1], u, v, over(paper, place(maps[f], w, 16, dy=-1 if maps[f][0].shape[0] < 15 else 0), (8, 8, 8)))
        cells[f] = (tpage, u, v, w, SCROLL_X + x)
    for group in (6, 7):
        for f, (tpage, u, v, w, x) in cells.items():
            at, _ = art.frame(68, group, f)[0]
            art.record(68, at, tpage=tpage, u=u, v=v, w=w, x=x)
        for f, same in SIGNS.items():
            at, _ = art.frame(68, group, f)[0]
            tpage, u, v, w, _ = cells[same]
            art.record(68, at, tpage=tpage, u=u, v=v, w=w, x=-w // 2)


def house(archive):
    art = Art(archive, 0, 68)
    for step in (house_menu, letters, plaques, orbs, map_labels):
        step(art)
    # the same scroll painted into the picture of the house
    records = [r for _, r in art.frame(68, 4, 0)]
    pic = art.picture(records)
    zone = np.zeros(pic.shape[:2], bool)
    zone[207:225, 214:290] = True
    mask = grow((pic[..., :3].astype(int).sum(2) < 330) & zone, 1) & zone
    clean = fill_grain(pic, mask)
    maps = [np.zeros(zone.shape, np.float32) for _ in range(2)]
    for m, part in zip(maps, place(fit(PLACES[41], BRUSH, 76, 16, 16), 80, 16)):
        m[208:224, 212:292] = part
    art.put_picture(records, over(clean, maps, (8, 8, 8)))
    art.commit()


# 069: control help of the prologue, in the game's own English font
HELP = {0: ("Press this button to use", "the Chanchanko."),
        1: ("Hold this button to build up yokai power.", "Let go to use the Remote-Control Geta."),
        2: ("Hold this button to build up yokai power.", "Let go while holding L1 or R1", "to use the Finger Gun."),
        3: ("Hold this button to build up yokai power.", "Let go while holding L2 or R2", "to use the Electric Shock.")}


def pixel_text(text):
    """A line in the dialogue font: (fill, ink), ink one pixel wider all round."""
    fill = np.zeros((16, entext.width(text) + 2), np.float32)
    x = 1
    for char in text:
        width, rows = entext.FONT[char]
        for y, row in enumerate(rows):
            for bit in range(width):
                if row >> bit & 1:
                    fill[y + 2, x + bit] = 1
        x += width
    return fill, grow(fill > 0).astype(np.float32)


def controls(archive):
    art = Art(archive, 0, 69)
    page, clut = 0x1B, 0x7880
    cells = {}
    for lines in HELP.values():
        for line in lines:
            if line not in cells:
                fill, ink = pixel_text(line)
                v = 128 + 16 * len(cells)
                art.label(page, clut, 0, v, over(blank(fill.shape[1], 16), (fill, ink), (239, 239, 239), (16, 16, 16)))
                cells[line] = (v, fill.shape[1])
    old = art.frame(69, 2, 3) + art.frame(69, 2, 2) + art.frame(69, 2, 1) + art.frame(69, 2, 0)
    for _, r in old:
        if r[1] == clut:
            art.put(page, r[2], r[3], np.zeros((r[5], r[4]), np.uint8))
    for frame, lines in HELP.items():
        icon = art.frame(69, 2, frame)[-1][1]
        records = [icon]
        for n, line in enumerate(lines):
            v, w = cells[line]
            records.append((page, clut, 0, v, w, 16, icon[6] + (0 if n else 17), icon[7] + 16 * n))
        art.set_frame(69, 2, frame, records)
    art.commit()


# 077-085: encyclopedia
NAMES = [(2, "Kitaro"), (3, "Medama-\nOyaji"), (4, "Sunakake-\nBabaa"), (5, "Konaki-\nJijii"), (6, "Nurikabe"),
         (7, "Ittan-\nMomen"), (8, "Neko-\nMusume"), (9, "Nezumi-\nOtoko")]
BUTTONS = ["Kitaro", "Medama-Oyaji", "Sunakake-Babaa", "Konaki-Jijii", "Nurikabe", "Ittan-Momen", "Neko-Musume",
           "Nezumi-Otoko"]
PARTS = {  # entry: (group of its labels in entry 77, labels)
    78: (3, ["Yokai Aura Meter", "Medama-Oyaji's Bed", "Lungs", "Generator Sac", "Paralysis Device", "Yokai Snake",
             "Energy Sac"]),
    79: (5, ["Brain", "Hell TV", "Eye", "Ear Telephone", "Computer", "Heart-Shaped Heart", "Hand", "Claws"]),
    80: (7, ["Sand Machine Gun", "Sand Sprayers", "Sand Vessels", "Intestines"]),
    81: (9, ["Iron Head", "Vacuum Brain", "Weight-Changing Fluid", "Straw Cape", "Skin"]),
    82: (11, ["Eye", "Fog Generator", "Water Sac", "Skeleton", "Steam Tank", "Steam Vents"]),
    83: (13, ["Bony Tip", "Eye", "Air Control Function", "Fiber Membrane", "Body"]),
    84: (15, ["Cat Eyes", "Stomach", "Transformation Function"]),
    85: (17, ["Dreaming Function", "Curiosity Function", "Bad Breath Sac", "Tongue", "Teeth", "Heart", "Stomach",
              "Skin Disease"])}


def board_label(art, record, text, margin):
    w, h = record[4:6]
    board = clean_wood(art.rgba(*record[:6]), (margin, 5, w - margin - 5, 19), 1, 330, 2)
    # the cursor's flames stand on both ends of the board: they leave 20..86 of a friend's (104 px), 18..106 of a part's
    space, dx = (66, 1) if w == 104 else (88, -2)
    maps = place(fit(text, BRUSH, space, 17, 16, narrow=0.68), w, h, dx=dx)
    art.label(*record[:4], over(board, maps, (8, 8, 8)))


def encyclopedia(archive):
    art = Art(archive, 0, 77)
    # the title in the frame at the top right of the page
    records = [r for _, r in art.frame(77, 0, 0)]
    pic = art.picture(records)
    zone = np.zeros(pic.shape[:2], bool)
    zone[18:108, 253:279] = True
    mask = grow((pic[..., :3].astype(int).sum(2) < 330) & zone, 2) & zone
    clean = fill_smooth(pic, mask)
    maps = [np.zeros(zone.shape, np.float32) for _ in range(2)]
    for m, part in zip(maps, place(fit("Yokai\nEncyclopedia", BRUSH, 76, 28, 17, spacing=-3), 76, 28)):
        m[31:107, 252:280] = np.rot90(part, -1)     # below the letterbox of the body-part pages
    art.put_picture(records, over(clean, maps, (49, 49, 24)))
    # big names; the page of everybody reuses Kitaro's
    name = {f: art.frame(77, 0, f) for f, _ in NAMES}
    crowd = art.frame(77, 0, 10)
    for f, text in NAMES:
        (_, r), = name[f]
        maps = place(fit(text, BRUSH, r[4], r[5], 30 if "\n" not in text else 21, 1.0, spacing=-2, align="left"),
                     r[4], r[5], align="left")
        art.label(*r[:4], over(blank(*r[4:6]), maps, WHITE, (8, 8, 8), cut=0.4))
    (at, r), = [c for c in crowd if c[1][2] == 144]
    maps = place(fit("& Friends", BRUSH, 66, r[5], 30, 1.0, align="left"), r[4], r[5], align="left")
    art.label(*r[:4], over(blank(*r[4:6]), maps, WHITE, (8, 8, 8), cut=0.4))
    art.record(77, at, x=r[6] + 8)
    for f, text in enumerate(BUTTONS):
        board_label(art, art.frame(77, 1, f)[0][1], text, 14)
    art.commit()


def body_parts(entry):
    def draw(archive):
        art = Art(archive, 0, 77, entry)
        group, labels = PARTS[entry]
        for f, text in enumerate(labels):
            board_label(art, art.frame(77, group, f)[0][1], text, 14)
        art.commit()
    return draw


# 097: cards before and after the credits, and the text of the results screen (its records are in entries 123-128)
def ending(archive):
    art = Art(archive, 0, 97)
    page, clut = 0x17, 0x7800
    for f in (0, 1, 2, 4):
        for _, r in art.frame(97, 1, f):
            art.put(page, r[2], r[3], np.zeros((r[5], r[4]), np.uint8))

    def line(text, size, u, v, w, h, font=BRUSH):
        maps = fit(text, font, w, h, size, 0.8)
        width = maps[0].shape[1]
        art.label(page, clut, u, v, over(blank(width, h), place(maps, width, h), WHITE, (8, 8, 8), cut=0.4))
        return page, clut, u, v, width, h

    def centred(cell, y):
        return *cell, 32 - cell[4] // 2, y

    art.set_frame(97, 1, 0, [centred(line("Original Work", 18, 0, 0, 100, 20), -52),
                             centred(line("\u201cGeGeGe no Kitaro\u201d", 27, 0, 168, 200, 30), -24),
                             centred(line("Shigeru Mizuki", 24, 100, 112, 140, 26), 14)])
    art.set_frame(97, 1, 1, [centred(line("Developed by", 18, 100, 0, 100, 20), -34),
                             centred(line("Konami Computer Entertainment Japan", 22, 0, 200, 254, 24), -10)])
    art.set_frame(97, 1, 2, [centred(line("Produced by", 18, 100, 22, 100, 20), -34),
                             centred(line("Konami Corporation", 22, 0, 228, 200, 24), -10)])
    (at, r), = art.frame(97, 1, 4)
    end = line("The End", 34, 0, 112, 96, 36)
    art.record(97, at, w=end[4], h=36, x=176 - end[4], y=r[7] + 14)
    # (c) line: replace the holder's name
    small = next(r for _, r in art.frame(97, 1, 3) if r[4] == 184)
    pic = art.rgba(*small[:6])
    rows = np.nonzero(pic[..., 3].any(1))[0]
    gap = next(y for y in range(rows[0], 24) if not pic[y, :, 3].any() or y >= 13)
    pic[:gap, 22:] = 0
    maps = place(fit("Mizuki Pro", SIGN, 80, gap, 10.5, 0.7), 80, gap, align="left")
    pic[:gap, 22:102] = over(pic[:gap, 22:102], maps, WHITE, (8, 8, 8))
    art.label(*small[:4], pic)

    other = Art(archive, 0, 97, 98)      # the same street with other words on it; still Japanese at this point
    pair = other.picture([r for _, r in other.frame(97, 3, 0)])
    pair[pair[..., 3] == 0] = (0, 0, 0, 255)
    credit(art, [r for _, r in art.frame(97, 2, 0)], pair, CREDITS[97])
    art.commit()
    results(archive)


def end_picture(archive):
    """122: the last picture, with the sound of Kitaro's wooden sandals lettered down the grass ("karan koron").
    The same pixels are shown in grey and in colour (palette rows 481 and 482)."""
    art = Art(archive, 122)
    page, clut, x0, y0, w, h = 0x9A, 0x7880, 98, 90, 34, 64        # the lettering's surroundings
    pic = art.rgba(page, clut, x0, y0, w, h)
    rows, cols = np.mgrid[0:h, 0:w]
    path = np.abs(cols - (8.5 + (rows - 11) * 0.34)) <= 11      # the letters run down this line
    rgb = pic[..., :3].astype(int)
    letters = path & (rgb.sum(2) > 300) & (rgb.max(2) - rgb.min(2) < 45) & (rows >= 5) & (rows < 60)
    dirt = rows >= 50       # the path below the grass is grey-brown: only its white strokes are letters
    letters &= ~dirt | (rgb.sum(2) > 500)
    mask = grow(letters, 2) & path & (pic[..., 3] > 0)
    clean = pic.copy()
    for y, x in zip(*np.nonzero(mask)):     # clone the nearest clean texture along the grass (flat on the path)
        for dx, dy in ((9, -3), (-9, 3), (12, -4), (-12, 4), (15, 0), (-15, 0), (18, -6)):
            u, v = x + dx, y + (0 if dirt[y, x] else dy)
            if 0 <= u < w and 0 <= v < h and not mask[v, u] and pic[v, u, 3]:
                clean[y, x] = pic[v, u]
                break
    fill, ink = lettering("Clip clop", BRUSH, 12, 1.2, spacing=0)
    turned = [np.asarray(Image.fromarray((m * 255).astype(np.uint8)).rotate(-71, Image.BICUBIC, expand=True),
                         np.float32) / 255 for m in (fill, ink)]
    used = np.nonzero(turned[1] > 0.3)
    turned = [m[used[0].min():used[0].max() + 1, used[1].min():used[1].max() + 1] for m in turned]
    new = over(clean, place(turned, w, h), (225, 225, 228), (24, 24, 20), cut=0.45)
    def paint(x, y, old, painted):      # only the pixels the redraw touched get a new palette index
        changed = (painted != old).any(2)
        index = art.get(page, x, y, *old.shape[1::-1])
        index[changed] = quantize(painted, art.palette(clut, 8))[changed]
        art.put(page, x, y, index)

    paint(x0, y0, pic, new)

    # the yellow "ge" marks of his theme song along the path: each romanised where it stood
    x0, y0, w, h = 196, 86, 56, 72
    pic = art.rgba(page, clut, x0, y0, w, h)
    rgb = pic[..., :3].astype(int)
    yellow = (rgb[..., 0] > 150) & (rgb[..., 1] > 140) & (rgb[..., 0] - rgb[..., 2] > 35)
    zone = np.zeros((h, w), bool)
    marks = [(8, 4, 26, 20), (28, 13, 52, 32), (3, 27, 21, 47), (20, 32, 42, 50), (9, 52, 34, 69)]    # x0 y0 x1 y1
    for a, b, c, d in marks:
        zone[b:d, a:c] = True
    mask = grow(yellow & zone, 2) & zone & (pic[..., 3] > 0)
    clean = pic.copy()
    for y, x in zip(*np.nonzero(mask)):
        for dx, dy in ((-10, -3), (10, 3), (-14, 0), (14, 0), (0, 14), (0, -14), (-18, -5), (18, 5), (-22, 0)):
            u, v = x + dx, y + dy
            if 0 <= u < w and 0 <= v < h and not mask[v, u] and pic[v, u, 3]:
                clean[y, x] = pic[v, u]
                break
    fill, ink = lettering("Ge", BRUSH, 13, 1.2)
    turned = [np.asarray(Image.fromarray((m * 255).astype(np.uint8)).rotate(12, Image.BICUBIC, expand=True),
                         np.float32) / 255 for m in (fill, ink)]
    used = np.nonzero(turned[1] > 0.3)
    th, tw = used[0].max() + 1 - used[0].min(), used[1].max() + 1 - used[1].min()
    turned = [m[used[0].min():used[0].max() + 1, used[1].min():used[1].max() + 1] for m in turned]
    maps = [np.zeros((h, w), np.float32) for _ in range(2)]
    for a, b, c, d in marks:
        x, y = max(0, min(w - tw, (a + c - tw) // 2)), max(0, min(h - th, (b + d - th) // 2))
        for m, part in zip(maps, turned):
            np.maximum(m[y:y + th, x:x + tw], part, out=m[y:y + th, x:x + tw])
    paint(x0, y0, pic, over(clean, maps, (228, 222, 140), (24, 20, 14), cut=0.45))
    art.commit()


RESULTS = [  # label, cell u, v, w (frame 2.1)
    ("Difficulty", 0, 64, 88), ("Times Defeated", 0, 88, 96), ("Yokai Beaten", 0, 112, 96), ("Play Time", 0, 136, 88)]
STAMPS = {  # frame: text, its box x, y, w, h, outline of the Japanese to take out
    16: ("Keep\ntrying!", (31, 20, 40, 34),
         [(31, 17), (39, 17), (44, 13), (55, 15), (55, 22), (54, 52), (38, 52), (28, 56), (22, 55), (24, 46), (30, 43)]),
    17: ("Well\ndone!", (21, 21, 35, 32),
         [(38, 12), (57, 12), (57, 22), (51, 30), (49, 41), (40, 42), (36, 52), (33, 60), (24, 61), (22, 53), (28, 48),
          (30, 36), (35, 27)]),
    18: ("Superb\nwork!", (13, 12, 46, 36),
         [(26, 0), (45, 0), (58, 6), (58, 46), (28, 52), (24, 55), (17, 51), (17, 41), (24, 36)])}


def results(archive):
    art = Art(archive, 0, 97, 123)
    page, clut = 0xB, 0x7840
    white = lambda w, h, maps: over(blank(w, h), maps, WHITE, (8, 8, 8), cut=0.4)  # noqa: E731
    records = [r for _, r in art.frame(123, 2, 0)]
    for text, r in zip(("Thanks for playing", "to the end!"), records):  # one record per line, the second is narrow
        art.label(*r[:4], white(r[4], 32, place(fit(text, BRUSH, r[4], 32, 30, 1.2, line=True), r[4], 32)))
    for text, u, v, w in RESULTS:
        maps = place(fit(text, BRUSH, w, 24, 20, 1.0, line=True), w, 24, align="left")
        art.label(page, clut, u, v, white(w, 24, maps))
    for u, w in ((144, 16), (120, 24)):  # the counters after the numbers: English needs none
        art.put(page, u, 32, np.zeros((16, w), np.uint8))
    for f, text in ((2, "Easy"), (3, "Normal"), (4, "Hard")):
        (_, r), = art.frame(123, 2, f)
        art.label(*r[:4], white(r[4], r[5], place(fit(text, BRUSH, r[4], r[5], 20, 1.0, line=True), r[4], r[5])))
    for f, (text, (x, y, w, h), outline) in STAMPS.items():
        (_, r), = art.frame(123, 2, f)
        pic = art.rgba(*r[:6])
        old = Image.new("1", (r[4], r[5]))
        ImageDraw.Draw(old).polygon(outline, fill=1)
        pic[np.asarray(old)] = 0
        maps = place(fit(text, BRUSH, w, h, 19, 1.0, spacing=-4, narrow=0.6), w, h)
        pic[y:y + h, x:x + w] = over(pic[y:y + h, x:x + w], maps, (214, 90, 74), (8, 8, 8), cut=0.45)
        art.label(*r[:4], pic)
    art.commit()


# 097-121: credits, painted on pictures
def cast(*pairs):
    return [("pair", role, name) for role, name in pairs]


def staff(role, *names):
    return [("role", role)] + [("name", n) for n in names]


CREDITS = {
    97: staff("In Cooperation with", "Mizuki Productions"),
    98: [("title", "Voice Cast")],
    99: cast(("Kitaro", "Rica Matsumoto"), ("Medama-Oyaji", "Kazuo Kumakura")),
    100: cast(("Nezumi-Otoko", "Nachi Nozawa"), ("Sunakake-Babaa", "Junko Hori"), ("Konaki-Jijii", "Takanobu Hozumi")),
    101: cast(("Ittan-Momen", "Kenichi Ogata"), ("Nurikabe", "Kosei Tomita"), ("Neko-Musume", "Yuko Miyamura")),
    102: [("name", n) for n in ("Shozo Iizuka", "Koji Ishii", "Akio Otsuka", "Hiroshi Otake", "Harii Kaneko")],
    103: [("name", n) for n in ("Kiyoshi Kobayashi", "Gara Takashima", "Junko Takeuchi", "Taneko", "Ryo Naito")],
    104: [("name", n) for n in ("Kazuhiko Nishimatsu", "Takehiro Hasu", "Masashi Hirose", "Takeshi Maeda",
                                "Kunihisa Mori")] + [("role", "(in Japanese alphabetical order)")],
    105: [("title", "Staff")],
    106: staff("Executive Producers", "Motoyuki Yoshioka", "Satoshi Shimomura"),
    107: staff("Producer", "Takashi Shimomichi"),
    108: staff("Directors", "Kazunobu Uchida", "Hisatomo Tanaka"),
    109: staff("Production Assistance", "Aspect Corporation"),
    110: staff("Game Planning", "Kazuya Yamamoto"),
    111: staff("Sound Design", "Kayoko Matsushima"),
    112: staff("Graphics Supervisor", "Yoshihiko Nakamura"),
    113: staff("Background Design", "Makoto Saenma") + staff("System Design", "Takahiro Masuzawa"),
    114: staff("Character Design", "Teruaki Yoshinaga", "Mamoru Wakabayashi"),
    115: staff("Main Program", "Toshiaki Okamoto") + staff("Sub Program", "Masanori Kinoshita"),
    116: staff("Original Package Illustration", "Shigeru Mizuki"),
    117: staff("Casting Coordinator", "Masami Kida", "Nelke Planning Co., Ltd.") +
    staff("Voice Recording", "Toshihisa Furusawa"),
    118: staff("Product Design", "Mayu Sugiyama") + staff("Website", "Yuko Ishii", "Hiroaki Takahashi") +
    staff("Debugging", "Dreams Co., Ltd."),
    119: staff("Promotion", "Atsushi Yoshida", "Emiko Yokoshima"),
    120: staff("Special Thanks") + staff("Konami Corporation", "Kazumi Kitaue", "Ayako Minagawa") +
    staff("Konami Computer Entertainment Japan", "Noriyuki Sugimoto"),
    121: staff("Aspect Corporation", "Kazuyuki Oikawa", "Yukio Sato", "Kojiro Mikusa", "Hideyuki Nakazono")}
SIZES = {"title": 34, "role": 17, "name": 23, "pair": 20}
HALO = (12, 10, 10)


def white_text(pic):
    """The painted lettering of a credit picture with its soft edge."""
    rgb = pic[..., :3].astype(int)
    core = (rgb.min(2) > 205) & (rgb.max(2) - rgb.min(2) < 40)
    return grow(core, 3)


def credit(art, records, pair, lines):
    """Clean a credit picture (from the picture that shares its background, where that is clean) and letter it."""
    pic = art.picture(records)
    pic[pic[..., 3] == 0] = (0, 0, 0, 255)
    mask = white_text(pic)
    clean = pic.copy()
    left = mask
    if pair is not None:
        both = ~mask & ~white_text(pair)
        for c in range(3):
            slope, base = np.polyfit(pair[..., c][both].astype(float), pic[..., c][both].astype(float), 1)
            clean[..., c][mask] = (pair[..., c][mask] * slope + base).clip(0, 255)
        left = mask & white_text(pair)
    clean = fill_smooth(clean, left, 150)
    h, w = mask.shape
    tall = {kind: SIZES[kind] + 3 for kind in SIZES}
    gaps = sum(10 for n, line in enumerate(lines) if n and line[0] == "role" and lines[n - 1][0] == "name")
    total = sum(tall[line[0]] for line in lines) + gaps
    scale = min(1.0, (h - 14) / total)
    y = (h - total * scale) / 2
    maps = [np.zeros((h, w), np.float32) for _ in range(2)]
    for n, (kind, *texts) in enumerate(lines):
        if n and kind == "role" and lines[n - 1][0] == "name":
            y += 10 * scale
        step = tall[kind] * scale
        cells = [(texts[0], 8, w - 8, "center")] if kind != "pair" else \
            [(texts[0], 8, 146, "right"), (texts[1], 164, w - 8, "left")]
        for text, x0, x1, align in cells:
            fill, ink = lettering(text, BRUSH, SIZES[kind] * scale, 1.3, line=True)
            if ink.shape[1] > x1 - x0:
                raise ValueError(f"credit {text!r} is wider than its column")
            x = {"center": (x0 + x1 - ink.shape[1]) // 2, "right": x1 - ink.shape[1], "left": x0}[align]
            top = int(round(y))
            for m, part in zip(maps, (fill, ink)):
                box = m[top:top + part.shape[0], x:x + part.shape[1]]
                np.maximum(box, part[:box.shape[0]], out=box)
        y += step
    pic = over(clean, maps, (247, 247, 247), HALO)
    pic[(pic[..., :3].sum(2) == 0)] = CLEAR
    art.put_picture(records, pic)


def credits(archive):
    """Entries 98-121: 128 x 256 halfwords each, cut like groups 2 and 3 of entry 97 (left and right texture page)."""
    def load(entry):
        art = Art(archive, 0, 97, entry)
        return art, [r for _, r in art.frame(97, 3 if entry % 2 == 0 else 2, 0)]

    def shown(entry):
        art, records = load(entry)
        pic = art.picture(records)
        pic[pic[..., 3] == 0] = (0, 0, 0, 255)
        return pic

    before = {e: shown(e) for e in range(98, 122)}
    for entry in range(98, 122):
        art, records = load(entry)
        credit(art, records, before[entry ^ 1], CREDITS[entry])
        art.commit()


REDRAWS = [  # name, survey rows covered, function, sprite groups for the sheet
    ("hud", ("000_1",), hud, ()),
    ("seal", ("023_0",), seal, {2}),
    ("title", ("024_0", "024_1"), title, {2, 3}),
    ("banner", ("055_1",), banner, {1}),
    ("house", ("068_0", "068_1"), house, {4, 5, 6}),
    ("controls", ("069_0",), controls, {2}),
    ("encyclopedia", ("077_0",), encyclopedia, {0, 1}),
    *((f"parts{e}", (f"{e:03}_0",), body_parts(e), {PARTS[e][0]}) for e in PARTS),
    ("ending", ("097_0", "097_1"), ending, {1, 2}),
    ("credits", tuple(f"{e:03}_0" for e in range(98, 122)), credits, ()),
    ("end_picture", ("122_0",), end_picture, ()),
]


def apply(entries, only=None):
    """Redraw in place ([[(type, bytes)]] of the whole archive); returns it."""
    for name, _, draw, _ in REDRAWS:
        if not only or name in only:
            draw(entries)
    return entries


def survey():
    """{image: status} of the table in docs/re/graphics.md."""
    with open(os.path.join(ROOT, "docs", "re", "graphics.md"), encoding="utf-8") as f:
        rows = [line.split("|") for line in f if re.match(r"\| \d{3}_\d", line)]
    return {row[1].strip(): row[-2].strip() for row in rows}


def changed(old, new):
    """Images ('entry_section') whose bytes differ."""
    return {f"{i:03}_{j}" for i, (a, b) in enumerate(zip(old, new)) for j, (x, y) in enumerate(zip(a, b)) if x != y}


def pictures(archive, name):
    """The redraws no group of their own entry shows: HUD, results screen, credits."""
    out = []
    if name == "hud":
        vram = sprites.Vram([archive[0]])
        out = [vram.picture(HUD, clut, *rect) for clut, rect in ((0x7FC2, (0, 0, 72, 48)), (0x7FC0, (72, 40, 104, 32)),
                                                                 (0x7FC2, (8, 208, 48, 24)), (0x7FC7, (0, 72, 208, 168)))]
    elif name in ("credits", "ending"):
        for e in range(98, 122) if name == "credits" else (123,):
            art = Art(archive, 0, 97, e)
            for key in [(3 if e % 2 == 0 else 2, 0)] if e < 123 else [(2, f) for f in (0, 1, 2, 3, 4, 16, 17, 18)]:
                out.append(art.picture([r for _, r in art.frame(97 if e < 123 else 123, *key)]))
    return out


def compare(old, new, out, name, rows, groups):
    """Before/after sheets of the sprite groups a redraw covers."""
    for tag, archive in (("jp", old), ("en", new)):
        tiles = pictures(archive, name)
        if tiles:
            across = 4 if name == "credits" else 2
            w, h = max(t.shape[1] for t in tiles) + 4, max(t.shape[0] for t in tiles) + 4
            sheet = Image.new("RGB", (w * across, h * -(-len(tiles) // across)), (60, 40, 75))
            for n, tile in enumerate(tiles):
                pic = Image.fromarray(tile, "RGBA")
                back = Image.new("RGBA", pic.size, (0, 0, 0, 255) if name == "credits" else (90, 60, 110, 255))
                back.alpha_composite(pic)
                sheet.paste(back.convert("RGB"), (n % across * w, n // across * h))
            sheet.resize((sheet.width * 2, sheet.height * 2), Image.NEAREST).save(os.path.join(out, f"{name}_{tag}.png"))
    for entry in sorted({int(r[:3]) for r in rows}):
        for tag, archive in (("jp", old), ("en", new)):
            loaded = [archive[0]] + [archive[i] for i in ((77, entry) if 78 <= entry <= 85 else (entry,))]
            last = archive[77] if 78 <= entry <= 85 else archive[entry]
            if groups:
                sprites.sheet(loaded, last, os.path.join(out, f"{name}_{entry:03}_{tag}.png"), 660, 2,
                              sprites.DEEP.get(entry, ()), groups)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", choices=["sheet", "check"])
    ap.add_argument("out", nargs="?")
    ap.add_argument("names", nargs="*")
    args = ap.parse_args()
    old = sprites.load()
    new = apply([list(e) for e in old], args.names)
    if args.command == "sheet":
        os.makedirs(args.out, exist_ok=True)
        for name, rows, _, groups in REDRAWS:
            if not args.names or name in args.names:
                compare(old, new, args.out, name, rows, groups)
        return
    rows, done = survey(), changed(old, new)
    covered = {r for _, images, _, _ in REDRAWS for r in images}
    problems = [f"{r}: no redraw" for r in rows if r not in covered]
    problems += [f"{r}: redraw not in the survey" for r in covered if r not in rows]
    problems += [f"{r}: unchanged" for r in covered if r not in done]
    problems += [f"{r}: status {rows[r]!r}, expected 'EN'" for r in rows if not rows[r].startswith("EN")]
    problems += [f"{i}: size changed" for i in done
                 if len(old[int(i[:3])][int(i[4:])][1]) != len(new[int(i[:3])][int(i[4:])][1])]
    print("\n".join(problems) or f"{len(rows)} survey rows redrawn in English")
    sys.exit(bool(problems))


if __name__ == "__main__":
    main()
