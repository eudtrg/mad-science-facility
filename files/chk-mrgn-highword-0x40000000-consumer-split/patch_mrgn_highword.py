# -*- coding: utf-8 -*-
"""scenario.chk의 MRGN(5100B)에 상위워드(0x40/0x20) 패킹 로케이션 2슬롯을 기록하고 검증한다.

MRGN 255개 슬롯(각 20B: left, top, right, bottom, stringId, elev) 가운데
미사용 슬롯 2개(Location 10..11, 0-based index 9..10)에 아레나 [1000..1200]의
최상위 바이트를 패킹해 기록한다.
- Location 10 (slot 9,  Split0x40):  (0x400003E8, 0x400003E8, 0x400004B0, 0x400004B0, elev=0)
  -> 32비트 중심 0xC000044C(-1073740724, 하위16b=1100)으로 소비자 동시 분화
- Location 11 (slot 10, Unlock0x20): (0x200003E8, 0x200003E8, 0x200004B0, 0x200004B0, elev=0)
  -> MoveLocation 1회로 상위워드 0x20 제거 후 정상 아레나 복구

euddraft 플러그인으로 쓸 때 (build.eds에서 [main.eps]보다 위에 둔다):
    [patch_mrgn_highword.py]

따로 쓸 때:
    python patch_mrgn_highword.py input.scx output.scx
    python patch_mrgn_highword.py --check output.scx
"""

from __future__ import annotations

import struct

CHK_ARCHIVE_NAME = "staredit\\scenario.chk"

MRGN_SIZE = 5100
MRGN_SLOTS = 255
MRGN_ENTRY_SIZE = 20
RESERVED_SLOTS = frozenset((0, 1, 2, 3, 63))  # Location 1..4 및 Anywhere(64) 보호

ARENA_MIN = 1000  # 0x03E8
ARENA_MAX = 1200  # 0x04B0
ARENA_CENTER = (ARENA_MIN + ARENA_MAX) // 2  # 1100 (0x044C)

MRGN_SPECS: tuple[dict[str, int | str], ...] = (
    {
        "slot": 9,   # Location 10 (1-based)
        "name": "Split0x40",
        "high_byte": 0x40,
        "left": 0x40000000 | ARENA_MIN,    # 0x400003E8
        "top": 0x40000000 | ARENA_MIN,     # 0x400003E8
        "right": 0x40000000 | ARENA_MAX,   # 0x400004B0
        "bottom": 0x40000000 | ARENA_MAX,  # 0x400004B0
        "string_id": 0,
        "elev": 0x0000,
    },
    {
        "slot": 10,  # Location 11 (1-based)
        "name": "Unlock0x20",
        "high_byte": 0x20,
        "left": 0x20000000 | ARENA_MIN,    # 0x200003E8
        "top": 0x20000000 | ARENA_MIN,     # 0x200003E8
        "right": 0x20000000 | ARENA_MAX,   # 0x200004B0
        "bottom": 0x20000000 | ARENA_MAX,  # 0x200004B0
        "string_id": 0,
        "elev": 0x0000,
    },
)


def _signed32(v: int) -> int:
    v &= 0xFFFFFFFF
    return v - 0x100000000 if v >= 0x80000000 else v


def _center32(a: int, b: int) -> int:
    """x86 32비트 가산 후 부호 있는 2 나눗셈 (짝수 합이므로 SAR 1과 일치)."""
    s = _signed32((a + b) & 0xFFFFFFFF)
    return int(s / 2)


def validate_mrgn_spec(spec: dict[str, int | str]) -> None:
    """빌드 타임 안전 가드: 슬롯 충돌, 짝수 합, 상위워드 짝수 합, 하위 16비트 중심 보존을 검증한다."""
    slot = int(spec["slot"])
    high_byte = int(spec["high_byte"])
    left = int(spec["left"])
    top = int(spec["top"])
    right = int(spec["right"])
    bottom = int(spec["bottom"])
    string_id = int(spec["string_id"])
    elev = int(spec["elev"])

    if not (0 <= slot < MRGN_SLOTS):
        raise ValueError(f"MRGN 슬롯 범위 오류(0..254): {slot}")
    if slot in RESERVED_SLOTS:
        raise ValueError(f"기본 예약 슬롯(Location 1..4, Anywhere) 덮어쓰기 금지: slot={slot}")
    if not (0 <= string_id <= 0xFFFF):
        raise ValueError(f"slot {slot} string_id 범위 오류: {string_id}")
    if elev != 0:
        raise ValueError(f"slot {slot} elev 플래그는 0x0000이어야 한다: 0x{elev:04X}")

    for label, val in (("left", left), ("top", top), ("right", right), ("bottom", bottom)):
        if (val >> 24) & 0xFF != high_byte:
            raise ValueError(
                f"slot {slot} {label} 최상위 바이트 불일치: 0x{(val >> 24) & 0xFF:02X} != 0x{high_byte:02X}"
            )

    low_l, low_t, low_r, low_b = left & 0xFFFF, top & 0xFFFF, right & 0xFFFF, bottom & 0xFFFF
    hi_l, hi_t, hi_r, hi_b = (left >> 16) & 0xFFFF, (top >> 16) & 0xFFFF, (right >> 16) & 0xFFFF, (bottom >> 16) & 0xFFFF

    if not (0 <= low_l < low_r <= 2048 and 0 <= low_t < low_b <= 2048):
        raise ValueError(f"slot {slot} 하위 16비트 아레나 경계 오류: ({low_l}, {low_t}, {low_r}, {low_b})")

    # 치명 가드 1: 하위 16비트 짝수 합 & 상위워드 짝수 합 강제 (비트 15 누수 방지)
    if (low_l + low_r) % 2 != 0 or (low_t + low_b) % 2 != 0:
        raise ValueError(
            f"slot {slot} 하위 좌표 합이 짝수가 아니다: L+R={low_l + low_r}, T+B={low_t + low_b}"
        )
    if ((hi_l + hi_r) & 1) != 0 or ((hi_t + hi_b) & 1) != 0:
        raise ValueError(
            f"slot {slot} 상위워드 합이 짝수가 아니다: 0x{hi_l:04X}+0x{hi_r:04X}, 0x{hi_t:04X}+0x{hi_b:04X}"
        )

    cx = _center32(left, right)
    cy = _center32(top, bottom)
    if (cx & 0xFFFF) != (low_l + low_r) // 2 or (cy & 0xFFFF) != (low_t + low_b) // 2:
        raise ValueError(
            f"slot {slot} 32비트 중심 하위 16비트 왜곡 감지: cx=0x{cx & 0xFFFFFFFF:08X}, cy=0x{cy & 0xFFFFFFFF:08X}"
        )
    if high_byte == 0x40 and not (cx < 0 and cy < 0):
        raise ValueError(f"slot {slot} 0x40 분화 슬롯 중심이 음수가 아니다: ({cx}, {cy})")
    if high_byte == 0x20 and not (cx > 0 and cy > 0):
        raise ValueError(f"slot {slot} 0x20 해제 슬롯 중심이 양수가 아니다: ({cx}, {cy})")


def _scan_chunks(raw: bytes) -> tuple[list[tuple[int, bytes, int]], int]:
    """앞에서부터 CHK 청크를 읽고 (목록, 끝 오프셋)을 반환한다."""
    chunks: list[tuple[int, bytes, int]] = []
    off = 0
    size = len(raw)
    while off + 8 <= size:
        name = raw[off : off + 4]
        (length,) = struct.unpack_from("<I", raw, off + 4)
        if off + 8 + length > size:
            break
        chunks.append((off, name, length))
        off += 8 + length
    return chunks, off


def _last_section(raw: bytes, name: bytes) -> bytes:
    chunks, _ = _scan_chunks(raw)
    found = [raw[off + 8 : off + 8 + length] for off, n, length in chunks if n == name]
    if not found:
        raise ValueError(f"CHK에 {name.decode('ascii')} 청크가 없다")
    return found[-1]


def patch_mrgn_section(body: bytes, specs: tuple[dict[str, int | str], ...] = MRGN_SPECS) -> bytes:
    """5100바이트 MRGN 청크의 대상 슬롯 2개에 상위워드 패킹 좌표를 기록한다."""
    if len(body) != MRGN_SIZE:
        raise ValueError(f"MRGN 길이가 {len(body)}B다 ({MRGN_SIZE}B여야 한다)")
    buf = bytearray(body)
    for spec in specs:
        validate_mrgn_spec(spec)
        slot = int(spec["slot"])
        struct.pack_into(
            "<IIIIHH",
            buf,
            slot * MRGN_ENTRY_SIZE,
            int(spec["left"]),
            int(spec["top"]),
            int(spec["right"]),
            int(spec["bottom"]),
            int(spec["string_id"]),
            int(spec["elev"]),
        )
    return bytes(buf)


def patch_chk_mrgn(raw: bytes, specs: tuple[dict[str, int | str], ...] = MRGN_SPECS) -> bytes:
    """scenario.chk 전체 바이트열에서 MRGN 청크를 패치한다."""
    chunks, end = _scan_chunks(raw)
    parts: list[bytes] = []
    saw_mrgn = False
    for off, name, length in chunks:
        body = raw[off + 8 : off + 8 + length]
        if name == b"MRGN":
            patched_body = patch_mrgn_section(body, specs)
            parts.append(b"MRGN" + struct.pack("<I", len(patched_body)) + patched_body)
            saw_mrgn = True
        else:
            parts.append(raw[off : off + 8 + length])

    if not saw_mrgn:
        raise ValueError("CHK에 MRGN 청크가 없다")
    if end < len(raw):
        parts.append(raw[end:])
    return b"".join(parts)


def verify_chk_mrgn(raw: bytes, specs: tuple[dict[str, int | str], ...] = MRGN_SPECS) -> dict[str, object]:
    """CHK의 MRGN(5100B) 크기, 비난독화 보존, 상위워드 2슬롯 원시 바이트, 좌상단 평지 타일을 검증한다."""
    chunks, end = _scan_chunks(raw)
    if not chunks:
        raise ValueError("CHK에 유효한 청크가 없다")
    if end < len(raw) and (len(raw) - end) < 8:
        raise ValueError(f"CHK가 {end}B에서 비정상 절단됐다 (전체 {len(raw)}B)")

    mrgn = _last_section(raw, b"MRGN")
    if len(mrgn) != MRGN_SIZE:
        raise ValueError(f"MRGN 길이 오류: {len(mrgn)}B != {MRGN_SIZE}B")

    # Location 1..4(slot 0..3) 및 Anywhere(slot 63) 비난독화·보존 확인 (난독화 키 0 검증)
    for rslot in (0, 1, 2, 3):
        rl, rt, rr, rb, _, _ = struct.unpack_from("<iiiiHH", mrgn, rslot * MRGN_ENTRY_SIZE)
        if not (0 <= rl < rr <= 8192 and 0 <= rt < rb <= 8192):
            raise ValueError(
                f"MRGN slot {rslot} (Location {rslot + 1}) 비정상/난독화 감지: ({rl}, {rt}, {rr}, {rb})"
            )

    any_l, any_t, any_r, any_b, _, _ = struct.unpack_from("<iiiiHH", mrgn, 63 * MRGN_ENTRY_SIZE)
    if not (any_l == 0 and any_t == 0 and 0 < any_r <= 8192 and 0 < any_b <= 8192):
        raise ValueError(f"Anywhere(slot 63) 경계 손상 또는 난독화 감지: ({any_l}, {any_t}, {any_r}, {any_b})")

    # 좌상단 6x6 타일 건설 가능 평지 확인 (Badlands 0x20/0x30 평지)
    dim_w, dim_h = struct.unpack("<HH", _last_section(raw, b"DIM "))
    mtxm = _last_section(raw, b"MTXM")
    tiles = struct.unpack(f"<{len(mtxm) // 2}H", mtxm)
    corner_tiles = sorted({tiles[y * dim_w + x] for y in range(6) for x in range(6)})
    if not set(corner_tiles).issubset({0x20, 0x30}):
        raise ValueError(f"좌상단 6x6 타일에 비평지 타일 감지: {[hex(t) for t in corner_tiles]}")

    rows: list[str] = []
    for spec in specs:
        validate_mrgn_spec(spec)
        slot = int(spec["slot"])
        off = slot * MRGN_ENTRY_SIZE
        got = struct.unpack_from("<IIIIHH", mrgn, off)
        exp = (
            int(spec["left"]),
            int(spec["top"]),
            int(spec["right"]),
            int(spec["bottom"]),
            int(spec["string_id"]),
            int(spec["elev"]),
        )
        if got != exp:
            raise ValueError(f"MRGN slot {slot} (Location {slot + 1}) 불일치: got={got}, expected={exp}")

        exp_raw = struct.pack("<IIIIHH", *exp)
        got_raw = mrgn[off : off + MRGN_ENTRY_SIZE]
        if got_raw != exp_raw:
            raise ValueError(f"MRGN slot {slot} 원시 바이트 불일치: {got_raw.hex()} != {exp_raw.hex()}")

        l_val, t_val, r_val, b_val, _, elev = got
        cx = _center32(l_val, r_val)
        cy = _center32(t_val, b_val)
        rows.append(
            f"loc{slot + 1}({spec['name']}, slot={slot}): "
            f"hex=(0x{l_val:08X}, 0x{t_val:08X}, 0x{r_val:08X}, 0x{b_val:08X}) "
            f"low16=({l_val & 0xFFFF}..{r_val & 0xFFFF}, {t_val & 0xFFFF}..{b_val & 0xFFFF}) "
            f"center32=({cx}, {cy})[0x{cx & 0xFFFFFFFF:08X}] elev=0x{elev:04X}"
        )

    return {
        "chk_size": len(raw),
        "mrgn_size": len(mrgn),
        "anywhere": (any_l, any_t, any_r, any_b),
        "corner_tiles": [f"0x{t:02X}" for t in corner_tiles],
        "rows": rows,
    }


def _extract_chk(mpq) -> tuple[bytes, int]:
    raw = mpq.extract_file(CHK_ARCHIVE_NAME)
    if len(raw) > 1200:
        return bytes(raw), 0
    mpq.set_file_locale(0x409)
    try:
        return bytes(mpq.extract_file(CHK_ARCHIVE_NAME)), 0x409
    finally:
        mpq.set_file_locale(0)


def patch_scx_file(src_path: str, dst_path: str) -> dict[str, object]:
    """src 맵의 scenario.chk MRGN에 상위워드 패킹 2슬롯을 구워 dst로 저장한다."""
    import os
    import shutil
    import tempfile

    from eudplib.bindings._rust import mpqapi

    if os.path.abspath(src_path) != os.path.abspath(dst_path):
        shutil.copyfile(src_path, dst_path)

    mpq = mpqapi.MPQ.open(dst_path)
    raw, locale = _extract_chk(mpq)
    patched = patch_chk_mrgn(raw)
    info = verify_chk_mrgn(patched)

    fd, tmp_path = tempfile.mkstemp(suffix=".chk")
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(patched)
        mpq.set_file_locale(locale)
        mpq.add_file(CHK_ARCHIVE_NAME, tmp_path)
        mpq.set_file_locale(0)
        mpq.compact()
    finally:
        os.unlink(tmp_path)
    del mpq
    return info


def check_scx_file(path: str) -> dict[str, object]:
    """맵 파일의 scenario.chk에서 MRGN(5100B) 상위워드 2슬롯 바이트 무결성을 검증한다."""
    from eudplib.bindings._rust import mpqapi

    raw, locale = _extract_chk(mpqapi.MPQ.open(path))
    info = verify_chk_mrgn(raw)
    info["locale"] = locale
    return info


def _install_euddraft_hook() -> None:
    """euddraft 빌드 시 MRGN(5100B) 상위워드 2슬롯을 주입하고 MRGN 난독화 키를 0으로 고정해 원형 보존을 검증한다."""
    try:
        from eudplib import GetChkTokenized
        from eudplib.maprw.injector import apply_injector as _ai
    except ImportError:
        return
    try:
        chk = GetChkTokenized()
    except Exception:
        return
    if chk is None:
        return

    # 1) SaveMap/apply_injector 이전에 MRGN 청크에 상위워드 2슬롯을 직접 주입한다.
    orig_mrgn = chk.getsection("MRGN")
    chk.setsection("MRGN", patch_mrgn_section(orig_mrgn))

    # 2) apply_injector의 5100B MRGN 가산 난독화 키를 0으로 고정해
    #    built.scx CHK의 MRGN 바이트와 런타임 0x58DC60 적재값이 100% 일치하도록 보장한다.
    _ai.urandom = lambda n: bytes(n)

    # 3) 최종 직렬화 CHK에서 MRGN(5100B) 무손실·비난독화 보존을 즉시 검증한다.
    if getattr(chk.savechk, "verifies_mrgn_highword", False):
        return
    orig_savechk = chk.savechk

    def savechk_verify_mrgn() -> bytes:
        raw = orig_savechk()
        verify_chk_mrgn(raw)
        return raw

    savechk_verify_mrgn.verifies_mrgn_highword = True
    chk.savechk = savechk_verify_mrgn


if __name__ != "__main__":
    _install_euddraft_hook()


if __name__ == "__main__":
    import argparse

    ap = argparse.ArgumentParser(description="scenario.chk MRGN(5100B) 상위워드 0x40/0x20 로케이션 패처와 검증기")
    ap.add_argument("input", nargs="?", help="원본 .scx/.scm")
    ap.add_argument("output", nargs="?", help="저장할 .scx/.scm")
    ap.add_argument("--check", metavar="MAP", help="MRGN(5100B) 및 상위워드 2슬롯 바이트 무결성 검증")
    args = ap.parse_args()

    if args.check:
        info = check_scx_file(args.check)
        print(
            f"OK  {args.check}: locale=0x{info['locale']:x}, "
            f"MRGN={info['mrgn_size']}B, CHK={info['chk_size']}B, "
            f"Anywhere={info['anywhere']}, TopLeft6x6={info['corner_tiles']}"
        )
        for row in info["rows"]:
            print(f"    {row}")
    elif args.input and args.output:
        info = patch_scx_file(args.input, args.output)
        print(
            f"OK  {args.output}: MRGN={info['mrgn_size']}B, CHK={info['chk_size']}B, "
            f"Anywhere={info['anywhere']}, TopLeft6x6={info['corner_tiles']}"
        )
        for row in info["rows"]:
            print(f"    {row}")
    else:
        ap.error("input output 두 경로를 주거나 --check MAP을 써야 한다")
