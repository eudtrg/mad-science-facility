# -*- coding: utf-8 -*-
"""scenario.chk의 숨김 호위 및 FFA 슬롯에 OWNR=0x04(RescueActive), 고정 SIDE, 실제 FORC 1..4를 기록한다.

슬롯 배치 (1인 solo와 2인 win2 로비 시작 가드 0x487F10을 모두 통과):
  - P1 (idx 0): OWNR=0x06 (Human),        SIDE=1 (Terran),  FORC=0 (Force 1)
  - P2 (idx 1): OWNR=0x06 (Human),        SIDE=1 (Terran),  FORC=0 (Force 1)
  - P3 (idx 2): OWNR=0x04 (RescueActive), SIDE=1 (Terran),  FORC=0 (Force 1 공유, 0줄 숨김 + Order 면역 + 1px 호위)
  - P4 (idx 3): OWNR=0x04 (RescueActive), SIDE=0 (Zerg),    FORC=1 (Force 2, 0줄 숨김 FFA)
  - P5 (idx 4): OWNR=0x04 (RescueActive), SIDE=2 (Protoss), FORC=2 (Force 3, 0줄 숨김 FFA)
  - P6 (idx 5): OWNR=0x05 (Computer),     SIDE=1 (Terran),  FORC=3 (Force 4, 시작 인원 >= 2 보장 + 96px 대조 동맹)
  - P7..P8:     OWNR=0x00 (Inactive),     SIDE=4 (Inactive), FORC=3

euddraft 플러그인으로 쓸 때 (build.eds에서 [main.eps]보다 위에 둔다):
    [patch_ownr04.py]

단독 CLI로 쓸 때:
    python -X utf8 patch_ownr04.py input.scx output.scx
    python -X utf8 patch_ownr04.py --check output.scx
"""

from __future__ import annotations

import struct

CHK_ARCHIVE_NAME = "staredit\\scenario.chk"
UNIT_ENTRY_SIZE = 36
START_LOCATION_ID = 214

OWNR_INACTIVE = 0x00
OWNR_RESCUE_ACTIVE = 0x04
OWNR_COMPUTER = 0x05
OWNR_HUMAN = 0x06

SIDE_ZERG = 0x00
SIDE_TERRAN = 0x01
SIDE_PROTOSS = 0x02
SIDE_INACTIVE = 0x04
SIDE_USER_SELECTABLE = 0x05

VALID_FORCES = (0x00, 0x01, 0x02, 0x03)
ALLOWED_FIXED_RACES = (SIDE_ZERG, SIDE_TERRAN, SIDE_PROTOSS)
ALLOWED_BROODWAR_VERS = (205, 206)

# 2H + 3 RescueActive + 1 Comp 황금 배치 (solo: P1+P6=2, win2: P1+P2+P6=3)
TARGET_OWNR = (
    OWNR_HUMAN,          # P1
    OWNR_HUMAN,          # P2
    OWNR_RESCUE_ACTIVE,  # P3 (Force 1 공유)
    OWNR_RESCUE_ACTIVE,  # P4 (Force 2 FFA)
    OWNR_RESCUE_ACTIVE,  # P5 (Force 3 FFA)
    OWNR_COMPUTER,       # P6 (Force 4 시작 가드 + 일반 동맹 대조)
    OWNR_INACTIVE,       # P7
    OWNR_INACTIVE,       # P8
    OWNR_INACTIVE,       # P9
    OWNR_INACTIVE,       # P10
    OWNR_INACTIVE,       # P11
    OWNR_INACTIVE,       # P12
)

TARGET_SIDE = (
    SIDE_TERRAN,    # P1
    SIDE_TERRAN,    # P2
    SIDE_TERRAN,    # P3
    SIDE_ZERG,      # P4
    SIDE_PROTOSS,   # P5
    SIDE_TERRAN,    # P6
    SIDE_INACTIVE,  # P7
    SIDE_INACTIVE,  # P8
    SIDE_INACTIVE,  # P9
    SIDE_INACTIVE,  # P10
    SIDE_INACTIVE,  # P11
    SIDE_INACTIVE,  # P12
)

TARGET_FORC_PLAYERS = (0, 0, 0, 1, 2, 3, 3, 3)


def _scan_chunks(raw: bytes) -> tuple[list[tuple[int, bytes, int]], int]:
    """앞에서부터 CHK 청크 목록을 읽는다."""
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


def _replace_section(raw: bytes, name: bytes, new_body: bytes) -> bytes:
    """지정한 태그의 마지막 청크 본문을 교체한다 (말단 보호 바이트 보존)."""
    chunks, end = _scan_chunks(raw)
    target_idx = -1
    for i, (_, tag, _) in enumerate(chunks):
        if tag == name:
            target_idx = i
    if target_idx < 0:
        raise ValueError(f"CHK에 {name.decode('ascii')} 청크가 없다")
    parts: list[bytes] = []
    for i, (off, tag, length) in enumerate(chunks):
        if i == target_idx:
            parts.append(tag + struct.pack("<I", len(new_body)) + new_body)
        else:
            parts.append(raw[off : off + 8 + length])
    if end < len(raw):
        parts.append(raw[end:])
    return b"".join(parts)


def _ensure_start_locations(unit_body: bytes, needed_players: range) -> bytes:
    """활성 슬롯에 Start Location(uid 214)이 없으면 기준 좌표에 추가한다."""
    existing: set[int] = set()
    ref_x, ref_y = 1024, 960
    max_serial = 0
    for off in range(0, len(unit_body) - UNIT_ENTRY_SIZE + 1, UNIT_ENTRY_SIZE):
        serial, x, y, uid, _, _, _, owner = struct.unpack_from("<IHHHHHHB", unit_body, off)
        if serial > max_serial:
            max_serial = serial
        if uid == START_LOCATION_ID:
            existing.add(owner)
            if owner == 0:
                ref_x, ref_y = x, y
    out = bytearray(unit_body)
    for p in needed_players:
        if p in existing:
            continue
        max_serial += 1
        px = ref_x + (64 if (p & 1) else 0)
        py = ref_y
        entry = bytearray(UNIT_ENTRY_SIZE)
        struct.pack_into("<IHHHHHHB", entry, 0, max_serial, px, py, START_LOCATION_ID, 0, 0, 0, p)
        out.extend(entry)
    return bytes(out)


def validate_sections(ver_raw: bytes, ownr: bytes, side: bytes, forc: bytes) -> dict[str, object]:
    """빌드 타임 안전 가드를 검증하고 슬롯 요약 사전을 반환한다.

    1. VER는 Brood War UMS(205 또는 206)여야 한다.
    2. FORC[0..7]은 유효 Force 1..4(0..3)만 허용하며 Force 플래그 bit 0(Random Start)이 0이어야 한다.
    3. 모든 활성 슬롯(Human, Computer, RescueActive)의 SIDE는 고정 종족(0..2)이어야 한다 (SIDE=5 차단).
    4. OWNR=0x04(RescueActive) 슬롯이 1개 이상 존재하며 Force 1(FORC=0)을 인간과 공유하는 슬롯이 있어야 한다.
    5. solo와 win2 모두 로비 시작 가드(시작 인원 >= 2)를 통과하도록 Human >= 1, Computer >= 1을 강제한다.
    """
    if len(ver_raw) < 2:
        raise ValueError("VER 청크 길이가 2바이트 미만이다")
    (ver,) = struct.unpack_from("<H", ver_raw, 0)
    if ver not in ALLOWED_BROODWAR_VERS:
        raise ValueError(f"지원하지 않는 맵 버전 VER={ver} (Brood War UMS 205 또는 206만 허용)")

    if len(ownr) < 12 or len(side) < 12 or len(forc) < 20:
        raise ValueError("OWNR(12B), SIDE(12B), FORC(20B) 청크 길이가 부족하다")

    humans: list[int] = []
    rescue_actives: list[int] = []
    computers: list[int] = []

    for p in range(8):
        o = ownr[p]
        s = side[p]
        f = forc[p]

        if f not in VALID_FORCES:
            raise ValueError(f"P{p + 1}의 FORC=0x{f:02X} 거부: 실제 Force 1..4(0..3)만 허용한다")

        if o in (OWNR_HUMAN, OWNR_COMPUTER, OWNR_RESCUE_ACTIVE):
            if s == SIDE_USER_SELECTABLE or s not in ALLOWED_FIXED_RACES:
                raise ValueError(
                    f"활성 슬롯 P{p + 1}(OWNR=0x{o:02X})의 SIDE={s} 거부: Zerg(0), Terran(1), Protoss(2) 고정 종족만 허용한다"
                )

        if o == OWNR_HUMAN:
            humans.append(p)
        elif o == OWNR_RESCUE_ACTIVE:
            rescue_actives.append(p)
        elif o == OWNR_COMPUTER:
            computers.append(p)

    if len(humans) < 1:
        raise ValueError("인간 슬롯(OWNR=0x06)이 최소 1개 필요하다")
    if len(computers) < 1:
        raise ValueError("solo 시작 인원(>= 2) 보장을 위해 컴퓨터 슬롯(OWNR=0x05)이 최소 1개 필요하다")
    if len(rescue_actives) < 1:
        raise ValueError("OWNR=0x04(RescueActive) 슬롯이 최소 1개 필요하다")
    if not any(forc[p] == 0 for p in rescue_actives):
        raise ValueError("Force 1(FORC=0)을 인간과 공유하는 OWNR=0x04 슬롯이 최소 1개 필요하다")

    for fi in range(4):
        if forc[16 + fi] & 0x01:
            raise ValueError(f"Force {fi + 1} 플래그에 랜덤 시작 위치 비트(bit 0)가 켜져 있다")

    return {
        "ver": ver,
        "humans": humans,
        "rescue_actives": rescue_actives,
        "computers": computers,
        "ownr": list(ownr[:8]),
        "side": list(side[:8]),
        "forc": list(forc[:8]),
        "forc_flags": list(forc[16:20]),
    }


def validate_chk_bytes(raw: bytes) -> dict[str, object]:
    """CHK 바이트열에서 OWNR=0x04 안전 가드를 검증한다."""
    chunks, _ = _scan_chunks(raw)
    if not chunks:
        raise ValueError("유효한 CHK 청크가 없다")
    return validate_sections(
        _last_section(raw, b"VER "),
        _last_section(raw, b"OWNR"),
        _last_section(raw, b"SIDE"),
        _last_section(raw, b"FORC"),
    )


def patch_chk_bytes(raw: bytes) -> bytes:
    """CHK 바이트열을 P1..P2 Human + P3..P5 RescueActive(0x04) + P6 Computer 구성으로 패치한다."""
    ver_raw = _last_section(raw, b"VER ")
    ownr = bytearray(_last_section(raw, b"OWNR"))
    side = bytearray(_last_section(raw, b"SIDE"))
    forc = bytearray(_last_section(raw, b"FORC"))
    unit_body = _last_section(raw, b"UNIT")

    if len(ownr) < 12 or len(side) < 12 or len(forc) < 20:
        raise ValueError("원본 CHK의 OWNR, SIDE, FORC 길이가 비정상이다")

    for p in range(12):
        ownr[p] = TARGET_OWNR[p]
        side[p] = TARGET_SIDE[p]

    for p in range(8):
        forc[p] = TARGET_FORC_PLAYERS[p]

    # Force 1..4 플래그: Allies(2) | AlliedVictory(4) | SharedVision(8) = 0x0E (Random Start=0)
    for fi in range(4):
        forc[16 + fi] = 0x0E

    validate_sections(ver_raw, bytes(ownr), bytes(side), bytes(forc))

    patched_unit = _ensure_start_locations(unit_body, range(6))
    out = _replace_section(raw, b"OWNR", bytes(ownr))
    out = _replace_section(out, b"SIDE", bytes(side))
    out = _replace_section(out, b"FORC", bytes(forc))
    out = _replace_section(out, b"UNIT", patched_unit)
    validate_chk_bytes(out)
    return out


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
    """src 맵의 scenario.chk를 OWNR=0x04 구성으로 패치해 dst로 저장한다."""
    import os
    import shutil
    import tempfile

    from eudplib.bindings._rust import mpqapi

    if os.path.abspath(src_path) != os.path.abspath(dst_path):
        shutil.copyfile(src_path, dst_path)

    mpq = mpqapi.MPQ.open(dst_path)
    raw, locale = _extract_chk(mpq)
    patched = patch_chk_bytes(raw)
    summary = validate_chk_bytes(patched)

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
    summary["chk_len"] = len(patched)
    return summary


def check_scx_file(path: str) -> dict[str, object]:
    """컴파일 전후 .scx/.scm의 OWNR=0x04 바이트 무결성과 안전 가드를 검사한다."""
    from eudplib.bindings._rust import mpqapi

    raw, locale = _extract_chk(mpqapi.MPQ.open(path))
    summary = validate_chk_bytes(raw)
    summary["chk_len"] = len(raw)
    summary["locale"] = locale
    return summary


def _install_euddraft_hook() -> None:
    """euddraft 빌드 시 OWNR=0x04 가드를 검사하고 savechk 결과에 OWNR/SIDE/FORC를 무손실 보존한다."""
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

    ver_raw = bytes(chk.getsection("VER "))
    ownr_snap = bytes(chk.getsection("OWNR"))
    side_snap = bytes(chk.getsection("SIDE"))
    forc_snap = bytes(chk.getsection("FORC"))
    validate_sections(ver_raw, ownr_snap, side_snap, forc_snap)

    if getattr(chk.savechk, "preserves_ownr04", False):
        return
    orig_savechk = chk.savechk

    def savechk_with_ownr04() -> bytes:
        out = orig_savechk()
        if _last_section(out, b"OWNR") != ownr_snap:
            out = _replace_section(out, b"OWNR", ownr_snap)
        if _last_section(out, b"SIDE") != side_snap:
            out = _replace_section(out, b"SIDE", side_snap)
        if _last_section(out, b"FORC") != forc_snap:
            out = _replace_section(out, b"FORC", forc_snap)
        validate_chk_bytes(out)
        return out

    savechk_with_ownr04.preserves_ownr04 = True
    chk.savechk = savechk_with_ownr04


if __name__ != "__main__":
    _install_euddraft_hook()


def _format_summary(label: str, path: str, info: dict[str, object]) -> str:
    humans = [f"P{p + 1}" for p in info["humans"]]  # type: ignore[index]
    rescues = [f"P{p + 1}" for p in info["rescue_actives"]]  # type: ignore[index]
    comps = [f"P{p + 1}" for p in info["computers"]]  # type: ignore[index]
    ownr_hex = " ".join(f"{b:02X}" for b in info["ownr"])  # type: ignore[index]
    side_hex = " ".join(f"{b:02X}" for b in info["side"])  # type: ignore[index]
    forc_hex = " ".join(f"{b:02X}" for b in info["forc"])  # type: ignore[index]
    return (
        f"{label}  {path}: VER={info['ver']} | "
        f"Humans({len(humans)})={','.join(humans)} | "
        f"RescueActive({len(rescues)})={','.join(rescues)} | "
        f"Comp({len(comps)})={','.join(comps)} | "
        f"OWNR=[{ownr_hex}] SIDE=[{side_hex}] FORC=[{forc_hex}] | "
        f"CHK={info.get('chk_len', 0)}B"
    )


if __name__ == "__main__":
    import argparse

    ap = argparse.ArgumentParser(
        description="CHK OWNR=0x04(RescueActive) 숨김 Force 공유·Order 면역·1px 호위 패처 및 무결성 검사기"
    )
    ap.add_argument("input", nargs="?", help="원본 .scx/.scm")
    ap.add_argument("output", nargs="?", help="저장할 .scx/.scm")
    ap.add_argument("--check", metavar="MAP", help="OWNR=0x04 안전 가드와 섹션 무결성 검사")
    args = ap.parse_args()

    if args.check:
        info = check_scx_file(args.check)
        print(_format_summary("PASS", args.check, info))
    elif args.input and args.output:
        info = patch_scx_file(args.input, args.output)
        print(_format_summary("OK", args.output, info))
    else:
        ap.error("input output 두 경로를 주거나 --check MAP을 써야 한다")
