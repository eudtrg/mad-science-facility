# Pack 64 monochrome video frames into off-map MTXM tiles and reveal via 65536B MASK (Ice tileset ERA 6).
# Each frame covers 20x12 tiles (80x48 luminance grid); each tile is matched by 4x4 block brightness.
from eudplib import *
import os
import struct
import zlib

FRAMES_DIR = "frames"
FRAMES_BIN = "frames_64.bin"
TABLE_FILE = "tile_brightness.txt"

WIDE = 1280                     # Stride width = 20 * 64 frames
HIGH = 51                       # Virtual height while video is active
ROW = 7                         # First tile row of off-map video strip (WIDE * ROW >= w * h)
SPARE = 56                      # Hidden in-map row registering unique film tiles at load time

COLS, ROWS = 20, 12
GRID_W, GRID_H = COLS * 4, ROWS * 4


def decode_png(path):
    """Decode an 8-bit non-interlaced PNG into (width, height, grayscale row bytes)."""
    with open(path, "rb") as f:
        data = f.read()
    assert data[:8] == b"\x89PNG\r\n\x1a\n", path + " : not a valid PNG"
    p, packed, palette = 8, b"", b""
    while p < len(data):
        size, kind = struct.unpack(">I4s", data[p : p + 8])
        body = data[p + 8 : p + 8 + size]
        if kind == b"IHDR":
            w, h, depth, color, _, _, lace = struct.unpack(">IIBBBBB", body)
            assert depth == 8 and lace == 0, path + " : requires 8-bit non-interlaced PNG"
        elif kind == b"PLTE":
            palette = body
        elif kind == b"IDAT":
            packed += body
        p += size + 12
    step = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}[color]
    raw = zlib.decompress(packed)
    old, rows = bytearray(w * step), []
    for y in range(h):
        at = y * (w * step + 1)
        way, line = raw[at], bytearray(raw[at + 1 : at + 1 + w * step])
        for i in range(len(line)):
            a = line[i - step] if i >= step else 0
            b = old[i]
            c = old[i - step] if i >= step else 0
            if way == 1:
                line[i] = (line[i] + a) & 255
            elif way == 2:
                line[i] = (line[i] + b) & 255
            elif way == 3:
                line[i] = (line[i] + (a + b) // 2) & 255
            elif way == 4:
                pa, pb, pc = abs(b - c), abs(a - c), abs(a + b - 2 * c)
                line[i] = (line[i] + (a if pa <= pb and pa <= pc else b if pb <= pc else c)) & 255
        old = line
        if color in (0, 4):
            rows.append(line[::step])
        else:
            if color == 3:
                rgb = [palette[3 * v : 3 * v + 3] for v in line]
            else:
                rgb = [line[x : x + 3] for x in range(0, len(line), step)]
            rows.append(bytes((r * 299 + g * 587 + b * 114) // 1000 for r, g, b in rgb))
    return w, h, rows


def shrink_png(path):
    """Downsample a PNG to an 80x48 luminance matrix."""
    w, h, rows = decode_png(path)
    assert w >= GRID_W and h >= GRID_H, path + " : image must be at least 80x48"
    out = []
    for y in range(GRID_H):
        part = rows[y * h // GRID_H : (y + 1) * h // GRID_H]
        line = []
        for x in range(GRID_W):
            x1, x2 = x * w // GRID_W, (x + 1) * w // GRID_W
            line.append(sum(sum(r[x1:x2]) for r in part) // (len(part) * (x2 - x1)))
        out.append(line)
    return out


def load_frames(base_dir):
    """Load 80x48 luminance frames from custom frames/*.png if present, else bundled frames_64.bin."""
    png_dir = os.path.join(base_dir, FRAMES_DIR)
    if os.path.isdir(png_dir):
        names = sorted(n for n in os.listdir(png_dir) if n.lower().endswith(".png"))
        if names:
            return [shrink_png(os.path.join(png_dir, n)) for n in names]

    bin_path = os.path.join(base_dir, FRAMES_BIN)
    with open(bin_path, "rb") as f:
        blob = f.read()
    assert blob[:4] == b"SCRV", bin_path + " : invalid frame bundle header"
    count, gw, gh = struct.unpack("<HHH", blob[4:10])
    assert gw == GRID_W and gh == GRID_H, bin_path + " : expected 80x48 luminance frames"
    raw = zlib.decompress(blob[10:])
    frame_bytes = GRID_W * GRID_H
    assert len(raw) == count * frame_bytes, bin_path + " : frame payload size mismatch"
    frames = []
    for k in range(count):
        base = k * frame_bytes
        frames.append([list(raw[base + y * GRID_W : base + (y + 1) * GRID_W]) for y in range(GRID_H)])
    return frames


BASE_DIR = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else "."

tiles = []                                      # (sum_luma, chroma_penalty, tile_id, luma_16)
with open(os.path.join(BASE_DIR, TABLE_FILE), encoding="utf-8") as f:
    for text in f:
        if text.strip() and not text.startswith("#"):
            word = text.split()
            light = [int(x) for x in word[2:]]
            tiles.append((sum(light), int(word[1]) * 400, int(word[0], 16), light))
picked = {}


def pick(light):
    """Select the Ice tileset megatile minimizing chroma penalty + 4x4 L2 luminance error."""
    key = tuple(v // 16 for v in light)
    if key not in picked:
        q = [v * 16 + 8 if 0 < v < 15 else v * 17 for v in key]
        total, best, tile = sum(q), 1 << 60, 0
        for mean, cost, value, t in tiles:
            if (mean - total) * (mean - total) // 16 + cost < best:
                far = cost + sum((a - b) * (a - b) for a, b in zip(q, t))
                if far < best:
                    best, tile = far, value
        picked[key] = tile
    return picked[key]


chk = GetChkTokenized()
w, h = struct.unpack("<HH", chk.getsection("DIM "))
base = list(struct.unpack("<%dH" % (w * h), chk.getsection("MTXM")))
frames = load_frames(BASE_DIR)
scenes = len(frames)

assert chk.getsection("ERA ")[0] % 8 == 6, "Ice tileset (ERA 6) required"
assert 0 < scenes * COLS <= WIDE, "Too many video frames for WIDE"
assert max(w, h) in (64, 96, 128), "Longest map edge must be 64, 96, or 128 for minimap safety"
assert WIDE * HIGH <= 65536 and HIGH >= ROW + ROWS
assert WIDE * ROW >= w * h, "Film strip must start after original map tiles"
assert (HIGH - 1) * w + WIDE - 1 < w * h, "Exceeds minimap table bounds: reduce WIDE or HIGH"
assert (h - 13) * WIDE + w + 8 <= 65536, "Exceeds bottom-edge viewport bounds: reduce WIDE"

dark = pick([0] * 16)
table = base + [dark] * (WIDE * HIGH - w * h)
for k, picture in enumerate(frames):
    for r in range(ROWS):
        for c in range(COLS):
            light = [picture[r * 4 + j][c * 4 + i] for j in range(4) for i in range(4)]
            table[WIDE * (ROW + r) + COLS * k + c] = pick(light)

# Register every unique film tile once inside an off-screen in-map row so load-time tile prep includes it.
spare = sorted(set(table) - set(base))
assert len(spare) <= w * (h - SPARE), "Too many unique tiles for SPARE row"
table[SPARE * w : SPARE * w + len(spare)] = spare

chk.setsection("MTXM", struct.pack("<%dH" % len(table), *table))
chk.setsection("MASK", bytes(65536))            # Pre-explore all 65536 tile slots including off-map film
print("terrain-video packed:", scenes, "frames,", len(spare), "unique spare tiles")
