# -*- coding: utf-8 -*-
"""scenario.chk UNIT 청크에 상호 relation_serial로 묶은 테란 본체와 애드온 쌍을 넣는다.

맵 로더는 착지한 테란 건물 가운데 relation_serial이 0이 아닌 것만 대기열에 넣고,
서로의 serial을 가리키는 두 건물이 원판 애드온 조합이면 본체 CUnit+0xC0에 애드온을 꽂는다.
좌표, 거리, 지형, 소유자는 보지 않으므로 우주 공허 건너편이나 맵 대각선 끝에 놓인
애드온도 그대로 붙는다. 애드온 소유자는 본체 소유자로 맞춰진다.

넣는 레코드 (serial 1000 이상, 30개):
    1001..1010  시연 1~3막 (공허 건너 384px 원격 도킹 5쌍)
    2001..2012  추가 점검 (맵 대각선 2,000px 이상 원판 6쌍, 2008은 CHK P2 소유)
    3001..3008  음성 대조군 4쌍 (단방향 2쌍, 비원판 조합 1쌍, 이륙 본체 1쌍)

euddraft 플러그인으로 쓸 때 (build.eds에서 [main.eps]보다 위에 둔다):
    [build_remote_addon.py]

따로 쓸 때:
    python build_remote_addon.py input.scx output.scx
    python build_remote_addon.py --check output.scx
"""

from __future__ import annotations

import struct

CHK_ARCHIVE_NAME = "staredit\\scenario.chk"
UNIT_ENTRY_SIZE = 36
UNIT_FMT = "<IHHHHHHBBBBIHHII"
START_LOCATION_ID = 214
MANAGED_SERIAL_MIN = 1000

REL_ADDON_LINK = 0x0400  # relationFlags: 애드온 링크
STATE_LIFTED = 0x0004    # validStateFlags, stateFlags 공통 bit 2: 이륙(In-Transit)

UID_CC = 106
UID_COMSAT = 107
UID_SILO = 108
UID_FACTORY = 113
UID_STARPORT = 114
UID_CONTROL_TOWER = 115
UID_SCIENCE_FACILITY = 116
UID_COVERT_OPS = 117
UID_PHYSICS_LAB = 118
UID_MACHINE_SHOP = 120

P1 = 0
P2 = 1

# 원판 본체 -> 애드온 6쌍 (unitreq.dat 기준)
VANILLA_ADDON_PAIRS = {
    (UID_CC, UID_COMSAT),
    (UID_CC, UID_SILO),
    (UID_FACTORY, UID_MACHINE_SHOP),
    (UID_STARPORT, UID_CONTROL_TOWER),
    (UID_SCIENCE_FACILITY, UID_COVERT_OPS),
    (UID_SCIENCE_FACILITY, UID_PHYSICS_LAB),
}

# 상호 링크 쌍: (본체 serial, 본체 uid, x, y, 소유자, 애드온 serial, 애드온 uid, x, y, 소유자)
# 4x3 건물은 (tx*32, ty*32+16), 2x2 건물은 (tx*32, ty*32)로 타일에 맞춘다.
LINKED_PAIRS = [
    # 1막: 서쪽 본진 팩토리 <-> 동쪽 섬 머신샵
    (1001, UID_FACTORY, 832, 464, P1, 1002, UID_MACHINE_SHOP, 1216, 480, P1),
    # 2막: 서쪽 본진 CC 2기 <-> 동쪽 섬 컴샛, 핵 사일로
    (1003, UID_CC, 832, 912, P1, 1004, UID_COMSAT, 1216, 928, P1),
    (1005, UID_CC, 832, 1040, P1, 1006, UID_SILO, 1216, 1056, P1),
    # 3막: 이륙용 팩토리, 애드온 파괴용 팩토리 <-> 동쪽 섬 머신샵
    (1007, UID_FACTORY, 832, 1424, P1, 1008, UID_MACHINE_SHOP, 1216, 1440, P1),
    (1009, UID_FACTORY, 832, 1552, P1, 1010, UID_MACHINE_SHOP, 1216, 1568, P1),
    # 추가 점검: 좌상단 본체 <-> 우하단 애드온, 원판 6쌍
    (2001, UID_CC, 128, 112, P1, 2002, UID_COMSAT, 1920, 1920, P1),
    (2003, UID_CC, 288, 112, P1, 2004, UID_SILO, 1824, 1920, P1),
    (2005, UID_FACTORY, 448, 112, P1, 2006, UID_MACHINE_SHOP, 1728, 1920, P1),
    (2007, UID_STARPORT, 128, 240, P1, 2008, UID_CONTROL_TOWER, 1920, 1824, P2),
    (2009, UID_SCIENCE_FACILITY, 288, 240, P1, 2010, UID_COVERT_OPS, 1824, 1824, P1),
    (2011, UID_SCIENCE_FACILITY, 448, 240, P1, 2012, UID_PHYSICS_LAB, 1728, 1824, P1),
]

# 음성 대조군: (serial, uid, x, y, relation_serial, 이륙 여부). 두 줄이 한 쌍이다.
NEGATIVE_PAIRS = [
    # 단방향: 본체만 애드온을 가리킨다
    ((3001, UID_FACTORY, 128, 1776, 3002, False), (3002, UID_MACHINE_SHOP, 1920, 128, 0, False)),
    # 단방향: 애드온만 본체를 가리킨다
    ((3003, UID_FACTORY, 288, 1776, 0, False), (3004, UID_MACHINE_SHOP, 1824, 128, 3003, False)),
    # 비원판 조합: 팩토리 <-> 컴샛
    ((3005, UID_FACTORY, 448, 1776, 3006, False), (3006, UID_COMSAT, 1728, 128, 3005, False)),
    # 이륙한 본체
    ((3007, UID_FACTORY, 128, 1904, 3008, True), (3008, UID_MACHINE_SHOP, 1632, 128, 3007, False)),
]

EXPECTED_START_LOCATIONS = 2


def pack_unit(serial: int, x: int, y: int, uid: int, owner: int, relation_serial: int, lifted: bool = False) -> bytes:
    """CHK UNIT 레코드 36바이트 하나를 만든다."""
    state = STATE_LIFTED if lifted else 0
    return struct.pack(
        UNIT_FMT,
        serial, x, y, uid,            # +0x00 serial, +0x04 x, +0x06 y, +0x08 unit id
        REL_ADDON_LINK, state, 0,     # +0x0A relationFlags, +0x0C validStateFlags, +0x0E validUnitProps
        owner, 100, 100, 100,         # +0x10 owner, +0x11 hp %, +0x12 shield %, +0x13 energy %
        0, 0, state, 0,               # +0x14 resource, +0x18 hangar, +0x1A stateFlags, +0x1C unused
        relation_serial,              # +0x20 relation serial
    )


def build_managed_records() -> bytes:
    """주입할 30개 레코드를 serial 순서대로 이어 붙인다."""
    out: list[bytes] = []
    for ps, pu, px, py, po, as_, au, ax, ay, ao in LINKED_PAIRS:
        out.append(pack_unit(ps, px, py, pu, po, as_))
        out.append(pack_unit(as_, ax, ay, au, ao, ps))
    for parent, addon in NEGATIVE_PAIRS:
        for serial, uid, x, y, rel, lifted in (parent, addon):
            out.append(pack_unit(serial, x, y, uid, P1, rel, lifted))
    return b"".join(out)


def iter_units(unit_section: bytes):
    for off in range(0, len(unit_section) - UNIT_ENTRY_SIZE + 1, UNIT_ENTRY_SIZE):
        yield struct.unpack_from(UNIT_FMT, unit_section, off)


def strip_managed(unit_section: bytes) -> bytes:
    """serial이 MANAGED_SERIAL_MIN 이상인 레코드를 뺀다. 여러 번 돌려도 결과가 같도록 먼저 비운다."""
    keep: list[bytes] = []
    for off in range(0, len(unit_section) - UNIT_ENTRY_SIZE + 1, UNIT_ENTRY_SIZE):
        (serial,) = struct.unpack_from("<I", unit_section, off)
        if serial < MANAGED_SERIAL_MIN:
            keep.append(unit_section[off : off + UNIT_ENTRY_SIZE])
    return b"".join(keep)


def inject_into_unit_section(unit_section: bytes) -> bytes:
    if len(unit_section) % UNIT_ENTRY_SIZE != 0:
        raise ValueError(f"UNIT 청크 길이 {len(unit_section)}가 36의 배수가 아니다")
    return strip_managed(unit_section) + build_managed_records()


def _scan_chunks(raw: bytes) -> tuple[list[tuple[int, bytes, int]], int]:
    """앞에서부터 청크를 읽다가 파일 끝을 넘는 청크를 만나면 멈춘다. ([(오프셋, 이름, 길이)], 멈춘 오프셋)"""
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


def inject_into_chk(raw: bytes) -> bytes:
    """모든 UNIT 청크에서 관리 레코드를 지우고, 첫 번째 비어 있지 않은 UNIT 청크 끝에 30개를 붙인다.

    청크 순서와 범위를 넘는 말단 바이트는 그대로 둔다.
    """
    chunks, stop = _scan_chunks(raw)
    parts: list[bytes] = []
    injected = False
    for off, name, length in chunks:
        body = raw[off + 8 : off + 8 + length]
        if name == b"UNIT" and length > 0:
            body = strip_managed(body)
            if not injected:
                body = inject_into_unit_section(body)
                injected = True
            parts.append(b"UNIT" + struct.pack("<I", len(body)) + body)
        else:
            parts.append(raw[off : off + 8 + length])
    if not injected:
        raise ValueError("유닛이 들어 있는 UNIT 청크가 없다")
    parts.append(raw[stop:])
    return b"".join(parts)


def _unit_sections(raw: bytes) -> list[bytes]:
    chunks, _ = _scan_chunks(raw)
    return [raw[off + 8 : off + 8 + n] for off, name, n in chunks if name == b"UNIT" and n > 0]


def verify_unit_records(raw: bytes) -> dict[str, int]:
    """CHK의 UNIT 레코드를 직접 풀어 시작 위치 2개, 상호 링크 11쌍, 음성 대조군 4쌍을 확인한다."""
    sections = _unit_sections(raw)
    if not sections:
        raise ValueError("유닛이 들어 있는 UNIT 청크가 없다")
    records = [rec for sec in sections for rec in iter_units(sec)]
    by_serial: dict[int, tuple] = {}
    for rec in records:
        if rec[0] >= MANAGED_SERIAL_MIN:
            if rec[0] in by_serial:
                raise ValueError(f"serial {rec[0]}이 두 번 들어 있다")
            by_serial[rec[0]] = rec

    starts = [rec for rec in records if rec[3] == START_LOCATION_ID]
    if len(starts) != EXPECTED_START_LOCATIONS:
        raise ValueError(f"Start Location이 {len(starts)}개다 ({EXPECTED_START_LOCATIONS}개여야 한다)")

    def need(serial: int) -> tuple:
        if serial not in by_serial:
            raise ValueError(f"serial {serial} 레코드가 없다")
        return by_serial[serial]

    max_gap = 0
    for ps, pu, px, py, po, as_, au, ax, ay, ao in LINKED_PAIRS:
        p, a = need(ps), need(as_)
        if (p[1], p[2], p[3], p[7]) != (px, py, pu, po) or (a[1], a[2], a[3], a[7]) != (ax, ay, au, ao):
            raise ValueError(f"{ps} <-> {as_} 좌표, 종류, 소유자가 다르다")
        if p[15] != as_ or a[15] != ps:
            raise ValueError(f"{ps} <-> {as_} relation_serial이 서로를 가리키지 않는다 ({p[15]}, {a[15]})")
        if p[4] != REL_ADDON_LINK or a[4] != REL_ADDON_LINK:
            raise ValueError(f"{ps} <-> {as_} relationFlags가 0x0400이 아니다")
        if (p[5] | p[13] | a[5] | a[13]) & STATE_LIFTED:
            raise ValueError(f"{ps} <-> {as_} 중 이륙 상태가 있다")
        if (pu, au) not in VANILLA_ADDON_PAIRS:
            raise ValueError(f"{ps} <-> {as_} 조합 ({pu}, {au})이 원판 애드온 쌍이 아니다")
        max_gap = max(max_gap, int(((ax - px) ** 2 + (ay - py) ** 2) ** 0.5))

    one_way = mismatched = lifted = 0
    for parent, addon in NEGATIVE_PAIRS:
        p, a = need(parent[0]), need(addon[0])
        for rec, (serial, uid, x, y, rel, lift) in ((p, parent), (a, addon)):
            if (rec[1], rec[2], rec[3], rec[15]) != (x, y, uid, rel):
                raise ValueError(f"대조군 serial {serial} 레코드가 다르다")
            if bool(rec[13] & STATE_LIFTED) != lift or bool(rec[5] & STATE_LIFTED) != lift:
                raise ValueError(f"대조군 serial {serial} 이륙 플래그가 다르다")
        if (p[15] == 0) != (a[15] == 0):
            one_way += 1
        elif (p[3], a[3]) not in VANILLA_ADDON_PAIRS:
            mismatched += 1
        elif p[13] & STATE_LIFTED:
            lifted += 1
    if (one_way, mismatched, lifted) != (2, 1, 1):
        raise ValueError(f"음성 대조군 구성이 다르다 (단방향 {one_way}, 오매칭 {mismatched}, 이륙 {lifted})")

    managed = len(LINKED_PAIRS) * 2 + len(NEGATIVE_PAIRS) * 2
    if len(by_serial) != managed:
        raise ValueError(f"serial 1000 이상 레코드가 {len(by_serial)}개다 ({managed}개여야 한다)")
    return {
        "records": len(records),
        "starts": len(starts),
        "linked": len(LINKED_PAIRS),
        "one_way": one_way,
        "mismatched": mismatched,
        "lifted": lifted,
        "max_gap": max_gap,
    }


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


def patch_scx_file(src_path: str, dst_path: str) -> dict[str, int]:
    import os
    import shutil
    import tempfile

    from eudplib.bindings._rust import mpqapi

    if os.path.abspath(src_path) != os.path.abspath(dst_path):
        shutil.copyfile(src_path, dst_path)

    mpq = mpqapi.MPQ.open(dst_path)
    raw, locale = _extract_chk(mpq)
    patched = inject_into_chk(raw)
    summary = verify_unit_records(patched)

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
    return summary


def check_scx_file(path: str) -> dict[str, int]:
    from eudplib.bindings._rust import mpqapi

    raw, _ = _extract_chk(mpqapi.MPQ.open(path))
    return verify_unit_records(raw)


def _install_euddraft_hook() -> None:
    """euddraft가 CHK를 저장할 때 관리 레코드 30개를 넣도록 savechk를 감싼다."""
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
    if getattr(chk.savechk, "injects_remote_addon", False):
        return
    orig_savechk = chk.savechk

    def savechk_with_remote_addon() -> bytes:
        patched = inject_into_chk(orig_savechk())
        verify_unit_records(patched)
        return patched

    savechk_with_remote_addon.injects_remote_addon = True
    chk.savechk = savechk_with_remote_addon


def _format_summary(s: dict[str, int]) -> str:
    return (
        f"UNIT {s['records']}개 (Start Location {s['starts']}, 상호 링크 {s['linked']}쌍, "
        f"대조군 단방향 {s['one_way']} + 오매칭 {s['mismatched']} + 이륙 {s['lifted']}), "
        f"최장 링크 {s['max_gap']}px"
    )


if __name__ != "__main__":
    _install_euddraft_hook()


if __name__ == "__main__":
    import argparse

    ap = argparse.ArgumentParser(description="scenario.chk UNIT에 원격 애드온 상호 링크 레코드를 넣는다")
    ap.add_argument("input", nargs="?", help="원본 .scx/.scm")
    ap.add_argument("output", nargs="?", help="저장할 .scx/.scm")
    ap.add_argument("--check", metavar="MAP", help="UNIT 레코드 링크가 그대로 들어 있는지만 확인")
    args = ap.parse_args()

    if args.check:
        print(f"OK  {args.check}: {_format_summary(check_scx_file(args.check))}")
    elif args.input and args.output:
        print(f"OK  {args.output}: {_format_summary(patch_scx_file(args.input, args.output))}")
    else:
        ap.error("input output 두 경로를 주거나 --check MAP을 써야 한다")
