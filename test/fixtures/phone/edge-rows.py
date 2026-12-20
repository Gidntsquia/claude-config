#!/usr/bin/env python3
"""edge-rows.py <png>...: per picture one line, `<name> <W>x<H> top=<blank|ink> bottom=<blank|ink>`. A row is blank when
every pixel in it has one colour: a picture that ends through a text line or another picture has ink on that row.
python3 stdlib (zlib), 8-bit RGB or RGBA, not interlaced."""

import os, struct, sys, zlib


def rows(path):
    b = open(path, "rb").read()
    pos, idat, w, h, bpp = 8, [], 0, 0, 0
    while pos < len(b):
        n, kind = struct.unpack(">I4s", b[pos : pos + 8])
        data = b[pos + 8 : pos + 8 + n]
        pos += 12 + n
        if kind == b"IHDR":
            w, h, depth, ctype, _, _, lace = struct.unpack(">IIBBBBB", data)
            if depth != 8 or ctype not in (2, 6) or lace:
                raise SystemExit(f"{path}: not an 8-bit RGB(A) PNG")
            bpp = 3 if ctype == 2 else 4
        elif kind == b"IDAT":
            idat.append(data)
    raw = zlib.decompress(b"".join(idat))
    stride = w * bpp
    prev, out = bytearray(stride), {}
    for y in range(h):
        f = raw[y * (stride + 1)]
        cur = bytearray(raw[y * (stride + 1) + 1 : (y + 1) * (stride + 1)])
        if f == 1:
            for i in range(bpp, stride):
                cur[i] = (cur[i] + cur[i - bpp]) & 255
        elif f == 2:
            for i in range(stride):
                cur[i] = (cur[i] + prev[i]) & 255
        elif f == 3:
            for i in range(stride):
                cur[i] = (cur[i] + (((cur[i - bpp] if i >= bpp else 0) + prev[i]) >> 1)) & 255
        elif f == 4:
            for i in range(stride):
                a = cur[i - bpp] if i >= bpp else 0
                c = prev[i - bpp] if i >= bpp else 0
                up = prev[i]
                p = a + up - c
                pa, pb, pc = abs(p - a), abs(p - up), abs(p - c)
                cur[i] = (cur[i] + (a if pa <= pb and pa <= pc else up if pb <= pc else c)) & 255
        if y in (0, h - 1):
            out[y] = bytes(cur)
        prev = cur
    blank = lambda r: all(r[i : i + bpp] == r[:bpp] for i in range(0, stride, bpp))  # noqa: E731
    return w, h, blank(out[0]), blank(out[h - 1])


for path in sys.argv[1:]:
    w, h, top, bottom = rows(path)
    print(f"{os.path.basename(path)} {w}x{h} top={'blank' if top else 'ink'} bottom={'blank' if bottom else 'ink'}")
