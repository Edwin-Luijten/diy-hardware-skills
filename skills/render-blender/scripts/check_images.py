#!/usr/bin/env python3
"""Check rendered PNGs exist, have the expected size and aren't blank. Stdlib only.

Usage: python3 check_images.py [--size 1600x2400] render/exploded_view.png docs/step_*.png
Blank check: decodes the PNG (8-bit, non-interlaced) and fails if the luminance
standard deviation over every 4th row is below 2.5/255 — this tolerates Blender's
render dither noise. Exit 1 on any FAIL.
"""
import glob
import struct
import sys
import zlib


def png_info(path):
    with open(path, "rb") as f:
        data = f.read()
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("not a PNG")
    w, h, depth, ctype, _, _, interlace = struct.unpack(">IIBBBBB", data[16:29])
    idat, i = b"", 8
    while i < len(data):
        n, typ = struct.unpack(">I4s", data[i:i + 8])
        if typ == b"IDAT":
            idat += data[i + 8:i + 8 + n]
        i += 12 + n
    chans = {0: 1, 2: 3, 4: 2, 6: 4}.get(ctype)
    if depth != 8 or interlace or not chans:
        return w, h, None  # size check only
    raw = zlib.decompress(idat)
    stride, bpp = w * chans, chans
    prev = bytearray(stride)
    lum = []
    pos = 0
    for y in range(h):
        ft = raw[pos]
        line = bytearray(raw[pos + 1:pos + 1 + stride])
        pos += 1 + stride
        if ft == 1:
            for x in range(bpp, stride):
                line[x] = (line[x] + line[x - bpp]) & 255
        elif ft == 2:
            line = bytearray((a + b) & 255 for a, b in zip(line, prev))
        elif ft == 3:
            for x in range(stride):
                left = line[x - bpp] if x >= bpp else 0
                line[x] = (line[x] + ((left + prev[x]) >> 1)) & 255
        elif ft == 4:
            for x in range(stride):
                a = line[x - bpp] if x >= bpp else 0
                b = prev[x]
                c = prev[x - bpp] if x >= bpp else 0
                pa, pb, pc = abs(b - c), abs(a - c), abs(a + b - 2 * c)
                pr = a if pa <= pb and pa <= pc else (b if pb <= pc else c)
                line[x] = (line[x] + pr) & 255
        prev = line
        if y % 4 == 0:
            lum.extend(line[0:stride:chans] if chans < 3 else
                       ((line[k] * 3 + line[k + 1] * 6 + line[k + 2]) // 10 for k in range(0, stride, chans * 4)))
    mean = sum(lum) / len(lum)
    std = (sum((v - mean) ** 2 for v in lum) / len(lum)) ** 0.5 / 255
    return w, h, std


def main(argv):
    want = None
    if "--size" in argv:
        k = argv.index("--size")
        want = tuple(int(v) for v in argv[k + 1].lower().split("x"))
        argv = argv[:k] + argv[k + 2:]
    files = [f for p in argv for f in (sorted(glob.glob(p)) or [p])]
    if not files:
        print("usage: check_images.py [--size WxH] files...")
        return 2
    fails = 0
    for f in files:
        try:
            w, h, bpp = png_info(f)
        except FileNotFoundError:
            print(f"FAIL {f}: missing"); fails += 1; continue
        except Exception as e:
            print(f"FAIL {f}: {e}"); fails += 1; continue
        problems = []
        if want and (w, h) != want:
            problems.append(f"size {w}x{h}, want {want[0]}x{want[1]}")
        if bpp is not None and bpp < 2.5 / 255:
            problems.append(f"looks blank (luminance std {bpp:.4f})")
        print(f"{'FAIL' if problems else 'OK  '} {f}: {w}x{h} {'; '.join(problems)}")
        fails += bool(problems)
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
