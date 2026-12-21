# Build-time terrain packer for realtime-terrain-swap:
# 1) Converts the 64x256 source map (4 vertical 64x64 themes) to DIM=64x128 (max side 128 ->
#    1x minimap renderer that never walks Game+0xE4 stride into uninitialized MegatileMap heap).
# 2) Keeps rows 0..63 (tiles 0..4095) as base Grass so restoring 64x128 renders cleanly.
# 3) Interleaves rows 16..31 of the 4 themes (source rows 43..58) into tiles 4096..8191
#    (stride 256, height 32, strictly in-map) so ground combat, walkability, and CreateUnit stay valid.
# 4) Appends an 8-scene off-map wave extension (stride 512, height 32) at rows 16..31
#    (tiles 8192..16383, zero padding) using only tiles already registered inside 0..8191.
# 5) Expands CHK MASK to 65536 zero bytes so off-map tiles stay bright with 0 revealers.
from eudplib import *
import struct

INMAP_SCENES = 4
OFFMAP_SCENES = 8
OUT_W = 64
OUT_H = 128
PLAY_START_ROW = 16
PLAY_END_ROW = 32       # rows 16..31 (16 rows = 512px > 384px viewport)
SRC_START_ROW = 43      # rich artwork band rows 43..58 in each 64-row theme
START_LOC_Y = 768       # center of rows 18..29 (1632 - 864)

chk = GetChkTokenized()
w, h = struct.unpack("<HH", chk.getsection("DIM "))
assert w == 64 and h == 256, "Expected 64x256 source map"

tiles = struct.unpack("<%dH" % (w * h), chk.getsection("MTXM"))
src_rows = h // INMAP_SCENES  # 64 rows per source theme


def scene_row(scene_idx, y):
    top = (scene_idx * src_rows + y) * w
    return list(tiles[top : top + w])


# 1) Base Grass rows 0..63 (tiles 0..4095) for clean 64x128 restore
base_rows = []
for y in range(64):
    if PLAY_START_ROW <= y < PLAY_END_ROW:
        base_rows += scene_row(0, SRC_START_ROW + (y - PLAY_START_ROW))
    else:
        base_rows += scene_row(0, y)
assert len(base_rows) == 4096

# 2) In-map 4-theme row interleave (rows 16..31 at stride 256 -> tiles 4096..8191)
inmap_interleave = []
for y in range(PLAY_START_ROW, PLAY_END_ROW):
    sy = SRC_START_ROW + (y - PLAY_START_ROW)
    for k in range(INMAP_SCENES):
        inmap_interleave += scene_row(k, sy)

inmap = base_rows + inmap_interleave
assert len(inmap) == OUT_W * OUT_H  # 8192 tiles (100% in-map)

# 3) Off-map 8-scene wave extension (rows 16..31 at stride 512 -> tiles 8192..16383, 0 padding)
offmap = []
for y in range(PLAY_START_ROW, PLAY_END_ROW):
    sy = SRC_START_ROW + (y - PLAY_START_ROW)
    s0 = scene_row(0, sy)
    s1 = scene_row(1, sy)
    s2 = scene_row(2, sy)
    s3 = scene_row(3, sy)
    s4 = [s2[(x + 4) % w] if ((x + y) & 4) == 0 else s3[x] for x in range(w)]
    s5 = [s1[x] if ((x // 4 + y // 3) & 1) == 0 else s2[x] for x in range(w)]
    s6 = [s0[x] if ((x + y * 2) & 4) == 0 else s2[(x + 8) % w] for x in range(w)]
    s7 = [s3[(x + 2) % w] if ((x // 3 + y // 2) & 1) == 0 else s1[x] for x in range(w)]
    offmap += s0 + s1 + s2 + s3 + s4 + s5 + s6 + s7

full_tiles = inmap + offmap
assert len(full_tiles) == PLAY_END_ROW * OUT_W * OFFMAP_SCENES  # 16384 tiles (32768B <= 131072B)
assert set(offmap).issubset(set(inmap))

# 4) Filter UNIT section to 64x128 bounds (y < 4096) and align Start Locations to y=768
raw_unit = chk.getsection("UNIT")
out_units = bytearray()
for off in range(0, len(raw_unit), 36):
    rec = bytearray(raw_unit[off : off + 36])
    serial, ux, uy, uid = struct.unpack_from("<IHHH", rec, 0)
    if uid == 214:
        struct.pack_into("<H", rec, 6, START_LOC_Y)
        out_units += rec
    elif uy < OUT_H * 32:
        out_units += rec

chk.setsection("DIM ", struct.pack("<HH", OUT_W, OUT_H))
chk.setsection("UNIT", bytes(out_units))
chk.setsection("MTXM", struct.pack("<%dH" % len(full_tiles), *full_tiles))
chk.setsection("MASK", bytes(65536))
