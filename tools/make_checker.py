"""生成 64x64 棋盘格 PNG（无第三方依赖），用于验证最近邻纹理采样。

用法：
    python tools/make_checker.py <输出路径> [格子数] [像素尺寸]
默认输出：D:/GameDev/cathedral-demo/godot/assets/checker_nearest.png
"""
import struct
import sys
import zlib

W = H = 64
CELLS = 8
OUT = r"D:/GameDev/cathedral-demo/godot/assets/checker_nearest.png"

args = [a for a in sys.argv[1:]]
if args:
    OUT = args[0]
if len(args) > 1:
    CELLS = int(args[1])
if len(args) > 2:
    W = H = int(args[2])


def px(x, y):
    c = ((x * CELLS) // W + (y * CELLS) // H) % 2
    if c == 0:
        return (222, 214, 198)  # 暖白石材
    return (58, 46, 42)         # 深褐石材


raw = bytearray()
for y in range(H):
    raw.append(0)  # filter type 0
    for x in range(W):
        r, g, b = px(x, y)
        raw.extend((r, g, b, 255))


def chunk(tag, data):
    return (
        struct.pack(">I", len(data))
        + tag
        + data
        + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
    )


png = b"\x89PNG\r\n\x1a\n"
png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 6, 0, 0, 0))
png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
png += chunk(b"IEND", b"")

with open(OUT, "wb") as f:
    f.write(png)

print("WROTE %s (%dx%d, %d cells)" % (OUT, W, H, CELLS))
