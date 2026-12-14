"""Aero Fighters 2. Original DMD drawings, indexed by the confirmed selection."""
from PIL import Image, ImageDraw


# RAM order, not the order of the selection grid.
MODELS = ("F-14", "F-15", "RAFALE", "YF-23", "A-10", "FRS2", "FS-X", "F-117")
GRID = (7, 4, 6, 1, 0, 3, 2, 5)
PALETTES = (
    "17233b 334e71 567ca0 88aac7 c3e4ed f7ffff",
    "472337 78445a b27580 e9aaa6 ffdbcf fff6ea",
    "462134 874026 c37328 f1ae3b ffe294 fff9df",
    "0a1f2c 133846 21596a 418793 89c1be d5fff1",
    "11272d 1e423d 35685b 729478 b6c699 edf8d3",
    "0b263e 11485a 158092 32b8c2 a0ece3 f1ffff",
    "10193f 1f3378 3058b0 578ae0 abcfff ffffff",
    "190d2c 2f174c 512977 80469e c182d2 f7daff",
)

# Leading root, leading tip, trailing tip, trailing root. Distances from centre.
WINGS = (
    (95, 29, 15, 54, 51), (94, 51, 35, 38, 48),
    (91, 28, 19, 24, 49), (105, 50, 48, 16, 44),
    (87, 80, 63, 53, 65), (87, 49, 37, 49, 43),
    (90, 51, 41, 46, 41), (139, 5, 5, 27, 46),
)


def aircraft(model):
    """Draw on a native pixel grid. The scene scales this once per aircraft."""
    im = Image.new("RGBA", (145, 135))
    d = ImageDraw.Draw(im)
    ink = "#090b19"
    low, shade, mid, light, edge, glint = ["#" + c for c in PALETTES[model].split()]
    for sign in (-1, 1):
        def coords(points):
            return [(x, 67 + y * sign) for x, y in points]

        def poly(color, *pts, border=None):
            d.polygon(coords(pts), fill=color, outline=border)

        def line(color, *pts):
            d.line(coords(pts), fill=color)

        front, tip, aft, root, span = WINGS[model]
        face = light if sign < 0 else mid
        if model == 7:
            # One folded, serrated flying wing with a recessed centre.
            poly(shade, (142, 0), (4, 46), (27, 17), (17, 10), (28, 0), border=ink)
            poly(mid, (134, 2), (9, 43), (46, 17))
            poly(face, (135, 2), (43, 18), (89, 8))
            poly(low, (12, 41), (45, 19), (27, 19))
            poly(low, (46, 18), (93, 7), (67, 5), (21, 12))
            poly(shade, (100, 8), (62, 16), (82, 16))
            line(edge, (8, 44), (133, 2))
            line(light, (25, 30), (57, 19), (80, 16))
            line(ink, (22, 38), (27, 31), (39, 27))
            line(low, (19, 38), (41, 22), (54, 18))
            line(light, (21, 37), (42, 22))
            line(shade, (54, 17), (56, 22), (73, 16))
            line(glint, (38, 34), (57, 27))
            line(edge, (22, 31), (29, 26), (32, 25))
            poly(shade, (51, 26), (58, 21), (65, 19), (62, 22))
            poly(mid, (26, 13), (46, 8), (67, 8), (48, 11))
            line(ink, (28, 14), (39, 12), (57, 11))
            line(edge, (31, 13), (38, 12))
            for x in range(33, 45, 3):
                line(low, (x, 9), (x + 2, 11))
            line(light, (88, 12), (112, 5))
            poly(mid, (35, 11), (4, 30), (9, 18), (24, 7), border=ink)
            line(edge, (5, 28), (32, 11))
            poly(ink, (75, 12), (88, 8), (79, 5), (67, 8))
            for x in range(71, 81, 3):
                line(shade, (x, 8), (x + 2, 10))
            continue

        poly(face, (front, 6), (tip, span), (aft, span), (root, 6), border=ink)
        poly(shade, (aft + 1, span - 1), (root + 1, 8), (root + 12, 8), (aft + 6, span - 1))
        line(edge, (tip, span - 1), (front - 2, 6))
        line(glint, (tip + 2, span - 2), (tip + (front - tip) // 3, span - (span - 6) // 3))
        line(low, (aft + 5, span - 1), (root + 11, 9))
        line(mid if sign < 0 else shade, (tip - 2, span - 3), (front - 11, 9))
        poly(mid if sign < 0 else shade, (root + 12, 10), (front - 13, 10),
             ((root + aft) // 2 + 8, span // 2))
        line(edge, (root + 14, 11), (front - 15, 11))
        for i in (0.32, 0.62, 0.87):
            y = round(6 + i * (span - 6))
            x = round(root + i * (aft - root))
            end = round(front + i * (tip - front))
            line(shade, (x, y), (end - 3, y))
            line(edge, (x + 2, y + 1), (x + 5, y + 1))
        line(ink, (aft - 2, span), (tip + 2, span))
        line("#ff6642" if sign < 0 else "#75ffdf", (tip - 4, span - 1), (tip, span - 1))
        if model == 2:
            poly(face, (109, 5), (86, 24), (82, 23), (89, 5), border=ink)
            line(edge, (107, 6), (86, 23))
        elif model == 4:
            poly(face, (34, 3), (25, 26), (9, 26), (8, 4), border=ink)
            poly(edge, (7, 25), (29, 25), (24, 22), (6, 22), border=low)
            for y in (32, 44, 54):
                line(low, (61, y), (80, y))
                line(edge, (66, y + 1), (78, y + 1))
        else:
            reach = 33 if model == 3 else 24 if model in (0, 1) else 18
            poly(mid, (44, 5), (16, reach), (2, reach), (8, 6), border=ink)
            line(edge, (16, reach - 1), (41, 6))
            line(shade, (6, reach - 2), (13, 7))
            line(light, (7, reach - 2), (14, 7))
        if model in (0, 1, 3, 4):
            y = (10, 7, 0, 10, 14)[model]
            start, end = (26, 59) if model == 4 else (6, 82)
            poly(mid, (start, y - 4), (end, y - 5), (end - 6, y + 6),
                 (start, y + 5), border=ink)
            line(edge, (start + 3, y + 2), (end - 4, y + 2))
            line(shade, (start + 4, y + 4), (end - 6, y + 4))
            for x in (start + 4, start + 7, end - 11, end - 9):
                line(low, (x, y - 3), (x, y + 4))
            poly(ink, (end, y - 4), (end - 4, y + 5), (end - 7, y + 5), (end - 5, y - 4))
            line(glint, (end, y - 4), (end - 4, y + 5))
            if model != 4:
                poly(light, (8, y + 7), (42, y), (31, y - 1), (10, y + 2), border=low)
                line(glint, (10, y + 6), (36, y + 1))
        elif model == 5:
            poly(low, (72, 4), (92, 12), (87, 15), (53, 9), (50, 5))
            line(edge, (91, 12), (74, 12), (56, 8))
        elif model == 6:
            line(edge, (43, 39), (52, 39))
            poly("#cb2847", (65, 24), (64, 21), (61, 20), (58, 23), (61, 26))

    def body(color, *pts):
        d.polygon([(x, 67 + y) for x, y in pts], fill=color)

    start = 25 if model == 7 else 5
    nose = 136 if model in (4, 5) else 144
    body(ink, (start, -4), (72, -10), (100, -8), (nose, -1), (nose, 1),
         (100, 8), (72, 10), (start, 4))
    body(shade, (start + 1, -3), (72, -9), (99, -7), (nose - 2, 0),
         (100, 7), (72, 9), (start + 1, 3))
    body(light, (start + 2, -2), (76, -8), (102, -6), (nose - 3, 0), (68, 2))
    body(mid, (start + 2, 1), (68, 2), (nose - 5, 0), (74, 6))
    if model == 7:
        body(low, (25, 0), (73, 1), (99, 6), (57, 6))
        body(edge, (45, -2), (79, -7), (98, -6))
        body(mid, (34, 1), (71, 1), (79, 5), (54, 4))
        body(shade, (76, 1), (86, 2), (93, 5), (82, 5))
        d.line([(51, 68), (70, 68), (79, 71)], fill=light)
        d.line([(66, 64), (73, 66), (79, 66)], fill=glint)
    elif model in (2, 5, 6):
        body(low, (3, 1), (19, -4), (59, 0), (32, 3))
        body(edge, (4, 0), (20, -3), (48, 0))
    d.line([(51, 66), (87, 64)], fill=edge)
    for x in (54, 58, 63, 70):
        d.line([(x, 69), (x + 2, 71)], fill=low)
    # Frameless dark canopy and reflected sky.
    x = 95 if model in (4, 5) else 85
    body(ink, (x - 3, 0), (x + 3, -6), (106, -6), (119, 0), (106, 6), (x + 3, 5))
    body("#194062", (x, 0), (x + 6, -4), (105, -4), (114, 0), (104, 3), (x + 7, 3))
    body("#6ecbeb", (x + 3, -1), (x + 7, -4), (104, -4), (110, -1), (102, -2))
    d.line([(104, 63), (100, 66)], fill="#fbffff", width=2)
    d.line([(104, 69), (110, 67)], fill="#397f9d")
    d.line([(92, 68), (97, 69)], fill="#618a9e")
    d.line([(116, 68), (130, 68)], fill=low)
    if model == 0:
        d.line([(96, 62), (94, 71)], fill=ink, width=2)
    d.line([(116, 64), (nose - 4, 67)], fill=glint)
    return im.crop(im.getbbox())
