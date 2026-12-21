# -*- coding: utf-8 -*-
"""scenario.chk 맨 끝에 빈 UNIT 청크 8바이트("UNIT" + 길이 0)를 붙인다.

앞쪽 UNIT 청크가 유닛을 깔고 본진 초기 화면을 정한 뒤, 끝의 빈 UNIT 청크가
8인 시작 위치 표만 (0, 0)으로 덮는다. 플레이어는 본진에서, 관전자와 리플레이는
(0, 0)에서 시작하고 F2..F4도 같은 곳을 가리킨다.

euddraft 플러그인으로 쓸 때 (build.eds에서 [main.eps]보다 위에 둔다):
    [append_empty_unit.py]

따로 쓸 때:
    python append_empty_unit.py input.scx output.scx
    python append_empty_unit.py --check output.scx
"""

from __future__ import annotations

import struct

EMPTY_UNIT_CHUNK = b"UNIT\x00\x00\x00\x00"

CHK_ARCHIVE_NAME = "staredit\\scenario.chk"
UNIT_ENTRY_SIZE = 36
START_LOCATION_ID = 214
ACTIVE_OWNERS = (5, 6)  # 컴퓨터, 사람
USER_SELECTABLE_RACE = 5


def _scan_chunks(raw: bytes) -> tuple[list[tuple[int, bytes, int]], int]:
    """앞에서부터 청크를 읽는다. 파일 끝을 넘는 청크를 만나면 그 앞에서 멈춘다.

    반환값은 ([(오프셋, 이름, 길이), ...], 멈춘 오프셋)이다.
    """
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


def count_start_locations(unit_section: bytes) -> int:
    count = 0
    for off in range(0, len(unit_section) - UNIT_ENTRY_SIZE + 1, UNIT_ENTRY_SIZE):
        (unit_id,) = struct.unpack_from("<H", unit_section, off + 8)
        if unit_id == START_LOCATION_ID:
            count += 1
    return count


def validate_side_not_user_selectable(ownr: bytes, side: bytes) -> None:
    """활성 슬롯(컴퓨터, 사람)의 종족이 5(User Selectable)면 막는다.

    시작 위치 표가 (0, 0)인 상태에서 종족 선택 슬롯은 (0, 0)에 본진 건물과 일꾼 4기를 받는다.
    """
    if len(ownr) < 8 or len(side) < 8:
        raise ValueError("OWNR, SIDE 청크는 최소 8바이트여야 한다")
    bad = [p + 1 for p in range(8) if ownr[p] in ACTIVE_OWNERS and side[p] == USER_SELECTABLE_RACE]
    if bad:
        slots = ", ".join(f"P{p}" for p in bad)
        raise ValueError(f"활성 슬롯 {slots}의 SIDE가 5(User Selectable)다. 종족을 고정해야 한다")


def append_empty_unit_to_chk(raw: bytes) -> bytes:
    """정상 청크열 끝에 EMPTY_UNIT_CHUNK를 붙인 새 CHK를 돌려준다.

    파일 끝을 넘는 말단 청크(편집기 차단용 가짜 청크 포함)는 버린다.
    이미 있는 빈 UNIT 청크는 지우고 맨 끝에 하나만 다시 붙이므로 여러 번 돌려도 결과가 같다.
    """
    chunks, _ = _scan_chunks(raw)
    parts: list[bytes] = []
    unit_count = 0
    for off, name, length in chunks:
        if name == b"UNIT":
            if length == 0:
                continue
            unit_count += 1
        parts.append(raw[off : off + 8 + length])
    if unit_count == 0:
        raise ValueError("유닛이 들어 있는 UNIT 청크가 없다")
    parts.append(EMPTY_UNIT_CHUNK)
    return b"".join(parts)


def verify_chk_has_trailing_empty_unit(raw: bytes) -> tuple[int, int]:
    """CHK가 끝까지 정확히 읽히고, UNIT 청크가 (유닛 있음, 맨 끝 빈 청크) 2개인지 확인한다.

    반환값은 (첫 UNIT 청크 길이, CHK 전체 길이)다.
    """
    chunks, end = _scan_chunks(raw)
    if end != len(raw):
        raise ValueError(f"CHK가 {end}바이트에서 끊긴다 (전체 {len(raw)}바이트)")
    units = [(off, length) for off, name, length in chunks if name == b"UNIT"]
    if len(units) != 2:
        raise ValueError(f"UNIT 청크가 {len(units)}개다 (2개여야 한다)")
    (_, unit1_len), (unit2_off, unit2_len) = units
    if unit1_len == 0 or unit1_len % UNIT_ENTRY_SIZE != 0:
        raise ValueError(f"첫 UNIT 청크 길이 {unit1_len}이 잘못됐다")
    if unit2_len != 0 or unit2_off != len(raw) - 8 or raw[-8:] != EMPTY_UNIT_CHUNK:
        raise ValueError("마지막 8바이트가 빈 UNIT 청크가 아니다")
    return unit1_len, len(raw)


def _check_map_rules(raw: bytes) -> None:
    validate_side_not_user_selectable(_last_section(raw, b"OWNR"), _last_section(raw, b"SIDE"))
    units = [raw[off + 8 : off + 8 + n] for off, name, n in _scan_chunks(raw)[0] if name == b"UNIT" and n > 0]
    if not units or count_start_locations(units[0]) == 0:
        raise ValueError("UNIT 청크에 Start Location이 1개 이상 있어야 한다")


def _extract_chk(mpq) -> tuple[bytes, int]:
    raw = mpq.extract_file(CHK_ARCHIVE_NAME)
    if len(raw) > 1200:
        return bytes(raw), 0
    # 보호된 맵은 진짜 CHK를 영어 로캘(0x409)에 둔다.
    mpq.set_file_locale(0x409)
    try:
        return bytes(mpq.extract_file(CHK_ARCHIVE_NAME)), 0x409
    finally:
        mpq.set_file_locale(0)


def patch_scx_file(src_path: str, dst_path: str) -> tuple[int, int]:
    """src 맵의 scenario.chk 끝에 빈 UNIT 청크를 붙여 dst로 저장한다."""
    import os
    import shutil
    import tempfile

    from eudplib.bindings._rust import mpqapi

    if os.path.abspath(src_path) != os.path.abspath(dst_path):
        shutil.copyfile(src_path, dst_path)

    mpq = mpqapi.MPQ.open(dst_path)
    raw, locale = _extract_chk(mpq)
    _check_map_rules(raw)
    patched = append_empty_unit_to_chk(raw)
    result = verify_chk_has_trailing_empty_unit(patched)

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
    return result


def check_scx_file(path: str) -> tuple[int, int]:
    from eudplib.bindings._rust import mpqapi

    raw, _ = _extract_chk(mpqapi.MPQ.open(path))
    _check_map_rules(raw)
    return verify_chk_has_trailing_empty_unit(raw)


def _install_euddraft_hook() -> None:
    """euddraft가 CHK를 저장할 때 빈 UNIT 청크를 붙이도록 savechk를 감싼다."""
    try:
        from eudplib import GetChkTokenized
    except ImportError:
        return
    try:
        chk = GetChkTokenized()
    except Exception:
        return
    if chk is None:
        return

    validate_side_not_user_selectable(chk.getsection("OWNR"), chk.getsection("SIDE"))
    if count_start_locations(chk.getsection("UNIT")) == 0:
        raise ValueError("UNIT 청크에 Start Location이 1개 이상 있어야 한다")

    if getattr(chk.savechk, "appends_empty_unit", False):
        return
    orig_savechk = chk.savechk

    def savechk_with_empty_unit() -> bytes:
        patched = append_empty_unit_to_chk(orig_savechk())
        verify_chk_has_trailing_empty_unit(patched)
        return patched

    savechk_with_empty_unit.appends_empty_unit = True
    chk.savechk = savechk_with_empty_unit


if __name__ != "__main__":
    _install_euddraft_hook()


if __name__ == "__main__":
    import argparse

    ap = argparse.ArgumentParser(description="scenario.chk 끝에 빈 UNIT 청크 8바이트를 붙인다")
    ap.add_argument("input", nargs="?", help="원본 .scx/.scm")
    ap.add_argument("output", nargs="?", help="저장할 .scx/.scm")
    ap.add_argument("--check", metavar="MAP", help="빈 UNIT 청크가 맨 끝에 붙었는지만 확인")
    args = ap.parse_args()

    if args.check:
        unit1_len, total = check_scx_file(args.check)
        print(f"OK  {args.check}: UNIT #1 {unit1_len // UNIT_ENTRY_SIZE}개 ({unit1_len}B), 끝 8B 빈 UNIT, CHK {total}B")
    elif args.input and args.output:
        unit1_len, total = patch_scx_file(args.input, args.output)
        print(f"OK  {args.output}: UNIT #1 {unit1_len // UNIT_ENTRY_SIZE}개 ({unit1_len}B) + 빈 UNIT 8B, CHK {total}B")
    else:
        ap.error("input output 두 경로를 주거나 --check MAP을 써야 한다")
