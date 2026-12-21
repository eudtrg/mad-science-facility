# -*- coding: utf-8 -*-
"""THG2 저글링과 UNIT 저글링을 같은 P1 안에서 발업, 아드레날린 유무로 갈라 놓는다.

맵 로더는 섹션을 파일 순서와 상관없이 정해진 순서로 처리한다.
    ... -> THG2 -> MASK -> UNIx -> UPGx -> TECx -> PUNI -> PUPx -> PTEx -> UNIT
THG2 유닛은 PUPx가 P1 업그레이드를 올리기 전에 생기므로 발업, 아드레날린 비트 없이 태어나고,
UNIT 유닛은 그 뒤에 생기므로 두 비트를 받은 채 태어난다. 이 도구는 네 섹션을 이렇게 채운다.

    THG2: P1 저글링 6기, flags = 0 (스프라이트 전용 0x1000, 비활성 0x8000 금지)
    PUPx: P1 Metabolic Boost(27), Adrenal Glands(28), Ventral Sacs(24) = 시작 1, 최대 1, 개별 설정
    PTEx: P1 Burrowing(11), P2 Ensnare(17) = 사용 가능, 연구 완료, 개별 설정
    UNIT: Start Location 2개 + P1 저글링 4기 (원래 유닛은 비운다)

euddraft 플러그인으로 쓸 때 (build.eds에서 [main.eps]보다 위에 둔다):
    [build_thg2_split.py]

따로 쓸 때:
    python build_thg2_split.py input.scx output.scx
    python build_thg2_split.py --check output.scx
"""

from __future__ import annotations

import struct

CHK_ARCHIVE_NAME = "staredit\\scenario.chk"

PLAYER_COUNT = 12
UPGRADE_COUNT = 61
TECH_COUNT = 44

UID_ZERGLING = 37
UID_START_LOCATION = 214
P1 = 0
P2 = 1

UPG_VENTRAL_SACS = 24
UPG_METABOLIC_BOOST = 27
UPG_ADRENAL_GLANDS = 28
TECH_BURROWING = 11
TECH_ENSNARE = 17

THG2_ENTRY_SIZE = 10
THG2_FLAG_SPRITE = 0x1000
THG2_FLAG_DISABLED = 0x8000
UNIT_ENTRY_SIZE = 36

# PUPx 2318바이트: 최대 12x61, 시작 12x61, 기본 최대 61, 기본 시작 61, 기본값 사용 12x61
PUPX_SIZE = 2318
PUPX_MAX = 0
PUPX_START = 732
PUPX_USE_DEFAULT = 1586

# PTEx 1672바이트: 사용 가능 12x44, 연구 완료 12x44, 기본 사용 가능 44, 기본 연구 44, 기본값 사용 12x44
PTEX_SIZE = 1672
PTEX_AVAILABLE = 0
PTEX_RESEARCHED = 528
PTEX_USE_DEFAULT = 1144

# 맵 로더가 같은 처리 순서를 쓰는 VER 값
SUPPORTED_VERSIONS = (59, 63, 64, 205, 206)

ACTIVE_OWNERS = (5, 6)  # 컴퓨터, 사람
USER_SELECTABLE_RACE = 5

# 대기 구역 윗줄: THG2 저글링 (발업, 아드레날린 없음)
THG2_ZERGLINGS = ((256, 256), (320, 256), (384, 256), (448, 256), (512, 256), (576, 256))
# 대기 구역 아랫줄: UNIT 저글링 (발업, 아드레날린 있음)
UNIT_ZERGLINGS = ((256, 384), (320, 384), (384, 384), (448, 384))
# (owner, x, y): P1 시작 위치가 경기장 한가운데라 첫 화면이 바로 경기장이다
START_LOCATIONS = ((P1, 1024, 1024), (P2, 1792, 1792))

SPLIT_SECTIONS = (b"THG2", b"PUPx", b"PTEx", b"UNIT")


# --- 섹션 만들기 ---


def build_thg2() -> bytes:
    """P1 저글링 6기. 10바이트 레코드 (unit_id, x, y, owner, 미사용, flags)."""
    return b"".join(struct.pack("<HHHBBH", UID_ZERGLING, x, y, P1, 0, 0) for x, y in THG2_ZERGLINGS)


def _unit_entry(serial: int, x: int, y: int, uid: int, owner: int, valid_props: int,
                hp: int, sh: int, en: int) -> bytes:
    # 일련번호, x, y, unit_id, 연결 관계, 유효 상태, 유효 속성, owner, hp%, sh%, en%,
    # 자원량, 격납 수, 상태, 미사용, 연결 유닛 일련번호
    return struct.pack("<IHHHHHHBBBBIHHII", serial, x, y, uid, 0, 0, valid_props,
                       owner, hp, sh, en, 0, 0, 0, 0, 0)


def build_unit() -> bytes:
    """Start Location 2개 + P1 저글링 4기. 원래 맵의 UNIT은 쓰지 않는다."""
    entries = []
    serial = 1
    for owner, x, y in START_LOCATIONS:
        entries.append(_unit_entry(serial, x, y, UID_START_LOCATION, owner, 0x3, 100, 0, 0))
        serial += 1
    for x, y in UNIT_ZERGLINGS:
        entries.append(_unit_entry(serial, x, y, UID_ZERGLING, P1, 0, 100, 100, 100))
        serial += 1
    return b"".join(entries)


def patch_pupx(pupx: bytes) -> bytes:
    """P1 업그레이드 24, 27, 28을 시작 1, 최대 1로 고정한다.

    시작 레벨이 최대 레벨과 같아야 게임 중 연구 완료 처리가 다시 돌지 않는다.
    연구 완료 처리는 그 플레이어의 해당 유닛 전부에 비트를 소급해서 붙인다.
    """
    if len(pupx) != PUPX_SIZE:
        raise ValueError(f"PUPx 길이가 {len(pupx)}바이트다 ({PUPX_SIZE}바이트여야 한다)")
    b = bytearray(pupx)
    for upg in (UPG_VENTRAL_SACS, UPG_METABOLIC_BOOST, UPG_ADRENAL_GLANDS):
        i = P1 * UPGRADE_COUNT + upg
        b[PUPX_MAX + i] = 1
        b[PUPX_START + i] = 1
        b[PUPX_USE_DEFAULT + i] = 0
    return bytes(b)


def patch_ptex(ptex: bytes) -> bytes:
    """P1 Burrowing, P2 Ensnare를 연구 완료로 둔다 (버로우, 인스네어 시연용)."""
    if len(ptex) != PTEX_SIZE:
        raise ValueError(f"PTEx 길이가 {len(ptex)}바이트다 ({PTEX_SIZE}바이트여야 한다)")
    b = bytearray(ptex)
    for player, tech in ((P1, TECH_BURROWING), (P2, TECH_ENSNARE)):
        i = player * TECH_COUNT + tech
        b[PTEX_AVAILABLE + i] = 1
        b[PTEX_RESEARCHED + i] = 1
        b[PTEX_USE_DEFAULT + i] = 0
    return bytes(b)


def build_split_sections(pupx: bytes, ptex: bytes) -> dict[bytes, bytes]:
    return {
        b"THG2": build_thg2(),
        b"PUPx": patch_pupx(pupx),
        b"PTEx": patch_ptex(ptex),
        b"UNIT": build_unit(),
    }


# --- CHK 읽기 ---


def _scan_chunks(raw: bytes) -> list[tuple[int, bytes, int]]:
    """앞에서부터 청크를 읽는다. 파일 끝을 넘는 청크(저장 때 붙는 가짜 청크 포함)에서 멈춘다."""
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
    return chunks


def _sections(raw: bytes) -> dict[bytes, list[bytes]]:
    found: dict[bytes, list[bytes]] = {}
    for off, name, length in _scan_chunks(raw):
        found.setdefault(name, []).append(raw[off + 8 : off + 8 + length])
    return found


def _only(found: dict[bytes, list[bytes]], name: bytes) -> bytes:
    items = found.get(name, [])
    if len(items) != 1:
        raise ValueError(f"{name.decode('ascii')} 섹션이 {len(items)}개다 (1개여야 한다)")
    return items[0]


def validate_side_not_user_selectable(ownr: bytes, side: bytes) -> None:
    """활성 슬롯(컴퓨터, 사람)의 종족이 5(User Selectable)면 막는다."""
    if len(ownr) < 8 or len(side) < 8:
        raise ValueError("OWNR, SIDE 섹션은 최소 8바이트여야 한다")
    bad = [p + 1 for p in range(8) if ownr[p] in ACTIVE_OWNERS and side[p] == USER_SELECTABLE_RACE]
    if bad:
        slots = ", ".join(f"P{p}" for p in bad)
        raise ValueError(f"활성 슬롯 {slots}의 SIDE가 5(User Selectable)다. 종족을 고정해야 한다")


# --- 결과 검사 ---


def _check_thg2(thg2: bytes) -> int:
    if len(thg2) % THG2_ENTRY_SIZE != 0:
        raise ValueError(f"THG2 길이 {len(thg2)}가 10의 배수가 아니다")
    count = len(thg2) // THG2_ENTRY_SIZE
    if count < len(THG2_ZERGLINGS):
        raise ValueError(f"THG2 레코드가 {count}개다 ({len(THG2_ZERGLINGS)}개 이상이어야 한다)")
    placed = set()
    for k in range(count):
        uid, x, y, owner, _unused, flags = struct.unpack_from("<HHHBBH", thg2, k * THG2_ENTRY_SIZE)
        if flags & THG2_FLAG_SPRITE:
            raise ValueError(f"THG2 #{k} flags 0x{flags:04X}: 스프라이트 전용 비트가 켜져 유닛이 생기지 않는다")
        if flags & THG2_FLAG_DISABLED:
            raise ValueError(f"THG2 #{k} flags 0x{flags:04X}: 비활성 비트가 켜져 유닛이 영구 비활성으로 생긴다")
        if flags != 0:
            raise ValueError(f"THG2 #{k} flags 0x{flags:04X}: 0이어야 한다")
        if uid != UID_ZERGLING or owner != P1:
            raise ValueError(f"THG2 #{k}: unit_id {uid}, owner {owner} (P1 저글링이어야 한다)")
        placed.add((x, y))
    missing = [p for p in THG2_ZERGLINGS if p not in placed]
    if missing:
        raise ValueError(f"THG2에 저글링 좌표 {missing}가 없다")
    return count


def _check_pupx(pupx: bytes) -> None:
    if len(pupx) != PUPX_SIZE:
        raise ValueError(f"PUPx 길이가 {len(pupx)}바이트다 ({PUPX_SIZE}바이트여야 한다)")
    for upg in (UPG_METABOLIC_BOOST, UPG_ADRENAL_GLANDS, UPG_VENTRAL_SACS):
        i = P1 * UPGRADE_COUNT + upg
        use_default = pupx[PUPX_USE_DEFAULT + i]
        start = pupx[PUPX_START + i]
        top = pupx[PUPX_MAX + i]
        if use_default != 0 or start != 1 or top != 1:
            raise ValueError(
                f"PUPx P1 업그레이드 {upg}: 기본값 사용 {use_default}, 시작 {start}, 최대 {top} "
                "(0, 1, 1이어야 한다)"
            )


def _check_ptex(ptex: bytes) -> None:
    if len(ptex) != PTEX_SIZE:
        raise ValueError(f"PTEx 길이가 {len(ptex)}바이트다 ({PTEX_SIZE}바이트여야 한다)")
    for player, tech in ((P1, TECH_BURROWING), (P2, TECH_ENSNARE)):
        i = player * TECH_COUNT + tech
        use_default = ptex[PTEX_USE_DEFAULT + i]
        available = ptex[PTEX_AVAILABLE + i]
        researched = ptex[PTEX_RESEARCHED + i]
        if use_default != 0 or available != 1 or researched != 1:
            raise ValueError(
                f"PTEx P{player + 1} 기술 {tech}: 기본값 사용 {use_default}, 사용 가능 {available}, "
                f"연구 완료 {researched} (0, 1, 1이어야 한다)"
            )


def _check_unit(unit: bytes) -> tuple[int, int]:
    if len(unit) % UNIT_ENTRY_SIZE != 0:
        raise ValueError(f"UNIT 길이 {len(unit)}가 36의 배수가 아니다")
    starts = 0
    zerglings = 0
    for off in range(0, len(unit), UNIT_ENTRY_SIZE):
        (uid,) = struct.unpack_from("<H", unit, off + 8)
        owner = unit[off + 16]
        if uid == UID_START_LOCATION:
            starts += 1
        elif uid == UID_ZERGLING and owner == P1:
            zerglings += 1
    if starts < 2:
        raise ValueError(f"UNIT에 Start Location이 {starts}개다 (2개 이상이어야 한다)")
    if zerglings < len(UNIT_ZERGLINGS):
        raise ValueError(f"UNIT에 P1 저글링이 {zerglings}기다 ({len(UNIT_ZERGLINGS)}기 이상이어야 한다)")
    return starts, zerglings


def verify_chk_thg2_split(raw: bytes) -> dict[str, int]:
    """저장된 CHK에서 THG2, PUPx, PTEx, UNIT이 빠지거나 바뀌지 않았는지 확인한다."""
    found = _sections(raw)
    (ver,) = struct.unpack("<H", _only(found, b"VER ")[:2])
    if ver not in SUPPORTED_VERSIONS:
        raise ValueError(f"VER {ver}: 지원 버전 {SUPPORTED_VERSIONS}이 아니다")
    validate_side_not_user_selectable(_only(found, b"OWNR"), _only(found, b"SIDE"))
    thg2_count = _check_thg2(_only(found, b"THG2"))
    _check_pupx(_only(found, b"PUPx"))
    _check_ptex(_only(found, b"PTEx"))
    starts, zerglings = _check_unit(_only(found, b"UNIT"))
    return {"ver": ver, "thg2": thg2_count, "starts": starts, "unit_zerglings": zerglings, "chk": len(raw)}


def _summary(r: dict[str, int]) -> str:
    return (
        f"VER {r['ver']}, THG2 저글링 {r['thg2']}기 (flags 0), "
        f"PUPx P1 27/28/24 = 시작 1 최대 1, PTEx P1 11 + P2 17 연구 완료, "
        f"UNIT 시작 위치 {r['starts']}개 + 저글링 {r['unit_zerglings']}기, CHK {r['chk']}B"
    )


# --- 단독 실행 ---


def patch_chk_raw(raw: bytes) -> bytes:
    """원본 CHK의 네 섹션을 바꾼 새 CHK를 돌려준다.

    파일 끝을 넘는 말단 청크는 버리고, 같은 이름 섹션이 여럿이면 첫 자리에 하나만 남긴다.
    """
    found = _sections(raw)
    validate_side_not_user_selectable(_only(found, b"OWNR"), _only(found, b"SIDE"))
    new = build_split_sections(_only(found, b"PUPx"), _only(found, b"PTEx"))
    parts: list[bytes] = []
    written: set[bytes] = set()
    for off, name, length in _scan_chunks(raw):
        if name in new:
            if name in written:
                continue
            body = new[name]
            parts.append(name + struct.pack("<I", len(body)) + body)
            written.add(name)
        else:
            parts.append(raw[off : off + 8 + length])
    for name in SPLIT_SECTIONS:
        if name not in written:
            body = new[name]
            parts.append(name + struct.pack("<I", len(body)) + body)
    return b"".join(parts)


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
    patched = patch_chk_raw(raw)
    result = verify_chk_thg2_split(patched)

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


def check_scx_file(path: str) -> dict[str, int]:
    from eudplib.bindings._rust import mpqapi

    raw, _ = _extract_chk(mpqapi.MPQ.open(path))
    return verify_chk_thg2_split(raw)


# --- euddraft 플러그인 ---


def _install_euddraft_hook() -> None:
    """네 섹션을 바꾸고, 저장 직전 CHK가 그대로 살아 있는지 확인하도록 savechk를 감싼다."""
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
    for name, body in build_split_sections(chk.getsection("PUPx"), chk.getsection("PTEx")).items():
        chk.setsection(name, body)

    if getattr(chk.savechk, "verifies_thg2_split", False):
        return
    orig_savechk = chk.savechk

    def savechk_verified() -> bytes:
        raw = orig_savechk()
        result = verify_chk_thg2_split(raw)
        print(f"[build_thg2_split] {_summary(result)}")
        return raw

    savechk_verified.verifies_thg2_split = True
    chk.savechk = savechk_verified


if __name__ != "__main__":
    _install_euddraft_hook()


if __name__ == "__main__":
    import argparse

    ap = argparse.ArgumentParser(description="THG2 저글링과 UNIT 저글링을 발업, 아드레날린 유무로 가른다")
    ap.add_argument("input", nargs="?", help="원본 .scx/.scm")
    ap.add_argument("output", nargs="?", help="저장할 .scx/.scm")
    ap.add_argument("--check", metavar="MAP", help="네 섹션이 제대로 들어갔는지만 확인")
    args = ap.parse_args()

    if args.check:
        print(f"OK  {args.check}: {_summary(check_scx_file(args.check))}")
    elif args.input and args.output:
        print(f"OK  {args.output}: {_summary(patch_scx_file(args.input, args.output))}")
    else:
        ap.error("input output 두 경로를 주거나 --check MAP을 써야 한다")
