# -*- coding: utf-8 -*-
"""scenario.chk의 숨김 컴퓨터 슬롯에 OWNR=0x05, 고정 SIDE(0..2), FORC=0xFF를 기록한다.

UMS 맵 로드 시 FORC 8비트 배열에 1을 더하는 경로에서 0xFF가 8비트 래핑으로 0(Shadow Force 0)이 되어
대기실 Force 1..4 목록에 한 줄도 노출되지 않는 다중 숨김 AI(2H+6C 또는 1H+7C)를 구성한다.
반드시 Use Map Settings(UMS) 모드로만 실행해야 하며 Team Melee와 Top vs Bottom에서는 사용할 수 없다.

euddraft 플러그인으로 쓸 때 (build.eds에서 [main.eps]보다 위에 둔다):
    [patch_forc.py]

단독 CLI로 쓸 때:
    python patch_forc.py --humans 2 input.scx output.scx
    python patch_forc.py --humans 1 input.scx output.scx
    python patch_forc.py --check output.scx
"""

from __future__ import annotations

import struct

CHK_ARCHIVE_NAME = "staredit\\scenario.chk"
UNIT_ENTRY_SIZE = 36
START_LOCATION_ID = 214

OWNR_INACTIVE = 0x00
OWNR_RESCUE_HIDDEN = 0x01
OWNR_COMPUTER = 0x05
OWNR_HUMAN = 0x06

SIDE_ZERG = 0x00
SIDE_TERRAN = 0x01
SIDE_PROTOSS = 0x02
SIDE_INACTIVE = 0x04
SIDE_USER_SELECTABLE = 0x05

FORC_FORCE1 = 0x00
FORC_SHADOW_ZERO = 0xFF
VALID_VISIBLE_FORCES = (0x00, 0x01, 0x02, 0x03)
ALLOWED_FORC_VALUES = (0x00, 0x01, 0x02, 0x03, 0xFF)
ALLOWED_FIXED_RACES = (SIDE_ZERG, SIDE_TERRAN, SIDE_PROTOSS)
ALLOWED_BROODWAR_VERS = (205, 206)

# 2H+6C (P3..P8) 및 1H+7C (P2..P8) 숨김 AI 고정 종족 배치
SHADOW_RACES_2H = (0, 2, 1, 0, 2, 1)
SHADOW_RACES_1H = (2, 0, 2, 1, 0, 2, 1)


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
    """4대 빌드 타임 안전 가드를 검증하고 슬롯 요약 사전을 반환한다.

    1. FORC[0..7]은 {0, 1, 2, 3, 0xFF}만 허용한다 (4..254 팀색 표 OOB 차단).
    2. 모든 숨김 컴퓨터 슬롯의 SIDE는 {0, 1, 2} 고정 종족이어야 하며 활성 슬롯 SIDE=5를 차단한다.
    3. 최소 1개 인간 슬롯(OWNR=0x06)이 Force 1..4(FORC 0..3)에 존재해야 한다.
    4. VER는 Brood War UMS(205 또는 206)여야 한다 (Team Melee, Top vs Bottom 호스팅 금지).
    """
    if len(ver_raw) < 2:
        raise ValueError("VER 청크 길이가 2바이트 미만이다")
    (ver,) = struct.unpack_from("<H", ver_raw, 0)
    if ver not in ALLOWED_BROODWAR_VERS:
        raise ValueError(f"지원하지 않는 맵 버전 VER={ver} (Brood War UMS 205 또는 206만 허용)")

    if len(ownr) < 12 or len(side) < 12 or len(forc) < 20:
        raise ValueError("OWNR(12B), SIDE(12B), FORC(20B) 청크 길이가 부족하다")

    humans: list[int] = []
    shadow_ais: list[int] = []
    visible_ais: list[int] = []

    for p in range(8):
        o = ownr[p]
        s = side[p]
        f = forc[p]

        # 가드 1: FORC 4..254 절대 금지 (0xFF만 8비트 래핑 -> 0 안전 클램프)
        if f not in ALLOWED_FORC_VALUES:
            raise ValueError(
                f"P{p + 1}의 FORC=0x{f:02X} ({f}) 거부: 4..254는 팀색 표 OOB를 유발하므로 0..3 또는 0xFF만 허용한다"
            )

        if o == OWNR_RESCUE_HIDDEN:
            raise ValueError(f"P{p + 1}의 OWNR=0x01 혼용 금지: 다중 숨김 AI는 반드시 OWNR=0x05 + FORC=0xFF를 써야 한다")

        # 가드 2: 활성 슬롯 SIDE=5(User Selectable) 차단
        if o in (OWNR_COMPUTER, OWNR_HUMAN) and s == SIDE_USER_SELECTABLE:
            raise ValueError(
                f"P{p + 1}의 SIDE=5(User Selectable) 거부: UMS에서도 타운홀과 일꾼 4기가 자동 생성된다"
            )

        if o == OWNR_HUMAN:
            if f == FORC_SHADOW_ZERO:
                raise ValueError(f"인간 슬롯 P{p + 1}에 FORC=0xFF 금지: 인간은 Force 1..4(0..3)에 배치해야 한다")
            humans.append(p)
        elif o == OWNR_COMPUTER:
            if f == FORC_SHADOW_ZERO:
                if s not in ALLOWED_FIXED_RACES:
                    raise ValueError(
                        f"숨김 AI 슬롯 P{p + 1}의 SIDE={s} 거부: Zerg(0), Terran(1), Protoss(2) 고정 종족만 허용한다"
                    )
                shadow_ais.append(p)
            else:
                visible_ais.append(p)

    # 가드 3: 최소 1인간이 Force 1..4에 존재
    if len(humans) < 1:
        raise ValueError("Force 1..4(FORC 0..3)에 속한 인간 슬롯(OWNR=0x06)이 최소 1개 필요하다")

    if len(shadow_ais) < 1:
        raise ValueError("FORC=0xFF 숨김 컴퓨터 슬롯(OWNR=0x05)이 1개 이상 필요하다")

    # Force 1..4 랜덤 시작 위치 비트(bit 0) 경고성 차단
    for fi in range(4):
        if forc[16 + fi] & 0x01:
            raise ValueError(f"Force {fi + 1} 플래그에 랜덤 시작 위치 비트(bit 0)가 켜져 있다")

    return {
        "ver": ver,
        "humans": humans,
        "shadow_ais": shadow_ais,
        "visible_ais": visible_ais,
        "ownr": list(ownr[:8]),
        "side": list(side[:8]),
        "forc": list(forc[:8]),
    }


def validate_chk_bytes(raw: bytes) -> dict[str, object]:
    """CHK 바이트열의 유효 청크열에서 4대 안전 가드를 검증한다."""
    chunks, _ = _scan_chunks(raw)
    if not chunks:
        raise ValueError("유효한 CHK 청크가 없다")
    return validate_sections(
        _last_section(raw, b"VER "),
        _last_section(raw, b"OWNR"),
        _last_section(raw, b"SIDE"),
        _last_section(raw, b"FORC"),
    )


def patch_chk_bytes(raw: bytes, humans: int = 2) -> bytes:
    """CHK 바이트열을 2H+6C(humans=2) 또는 1H+7C(humans=1) Shadow Force 0 구성으로 패치한다."""
    if humans not in (1, 2):
        raise ValueError(f"--humans는 1(1H+7C) 또는 2(2H+6C)만 지원한다 (입력: {humans})")

    ver_raw = _last_section(raw, b"VER ")
    ownr = bytearray(_last_section(raw, b"OWNR"))
    side = bytearray(_last_section(raw, b"SIDE"))
    forc = bytearray(_last_section(raw, b"FORC"))
    unit_body = _last_section(raw, b"UNIT")

    if len(ownr) < 12 or len(side) < 12 or len(forc) < 20:
        raise ValueError("원본 CHK의 OWNR, SIDE, FORC 길이가 비정상이다")

    shadow_races = SHADOW_RACES_2H if humans == 2 else SHADOW_RACES_1H

    for p in range(8):
        if p < humans:
            ownr[p] = OWNR_HUMAN
            side[p] = SIDE_TERRAN
            forc[p] = FORC_FORCE1
        else:
            ownr[p] = OWNR_COMPUTER
            side[p] = shadow_races[p - humans]
            forc[p] = FORC_SHADOW_ZERO

    for p in range(8, 12):
        ownr[p] = OWNR_INACTIVE
        side[p] = SIDE_INACTIVE

    # Force 1..4 플래그: Allies(2) | AlliedVictory(4) | SharedVision(8) = 0x0E (Random Start=0)
    for fi in range(4):
        forc[16 + fi] = 0x0E

    validate_sections(ver_raw, bytes(ownr), bytes(side), bytes(forc))

    patched_unit = _ensure_start_locations(unit_body, range(8))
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
    # 보호된 맵은 진짜 CHK를 영어 로캘(0x409)에 둔다.
    mpq.set_file_locale(0x409)
    try:
        return bytes(mpq.extract_file(CHK_ARCHIVE_NAME)), 0x409
    finally:
        mpq.set_file_locale(0)


def patch_scx_file(src_path: str, dst_path: str, humans: int = 2) -> dict[str, object]:
    """src 맵의 scenario.chk를 Shadow Force 0 구성으로 패치해 dst로 저장한다."""
    import os
    import shutil
    import tempfile

    from eudplib.bindings._rust import mpqapi

    if os.path.abspath(src_path) != os.path.abspath(dst_path):
        shutil.copyfile(src_path, dst_path)

    mpq = mpqapi.MPQ.open(dst_path)
    raw, locale = _extract_chk(mpq)
    patched = patch_chk_bytes(raw, humans=humans)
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
    """컴파일 전후 .scx/.scm의 Shadow Force 0 바이트 무결성과 4대 안전 가드를 검사한다."""
    from eudplib.bindings._rust import mpqapi

    raw, locale = _extract_chk(mpqapi.MPQ.open(path))
    summary = validate_chk_bytes(raw)
    summary["chk_len"] = len(raw)
    summary["locale"] = locale
    return summary


def _install_euddraft_hook() -> None:
    """euddraft 빌드 시 4대 가드를 검사하고 savechk 결과에 FORC=0xFF를 무손실 보존한다."""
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

    if getattr(chk.savechk, "preserves_shadow_forc", False):
        return
    orig_savechk = chk.savechk

    def savechk_with_shadow_forc() -> bytes:
        out = orig_savechk()
        if _last_section(out, b"FORC") != forc_snap:
            out = _replace_section(out, b"FORC", forc_snap)
        if _last_section(out, b"OWNR") != ownr_snap:
            out = _replace_section(out, b"OWNR", ownr_snap)
        if _last_section(out, b"SIDE") != side_snap:
            out = _replace_section(out, b"SIDE", side_snap)
        validate_chk_bytes(out)
        return out

    savechk_with_shadow_forc.preserves_shadow_forc = True
    chk.savechk = savechk_with_shadow_forc


if __name__ != "__main__":
    _install_euddraft_hook()


def _format_summary(label: str, path: str, info: dict[str, object]) -> str:
    humans = [f"P{p + 1}" for p in info["humans"]]  # type: ignore[index]
    shadows = [f"P{p + 1}" for p in info["shadow_ais"]]  # type: ignore[index]
    forc_hex = " ".join(f"{b:02X}" for b in info["forc"])  # type: ignore[index]
    ownr_hex = " ".join(f"{b:02X}" for b in info["ownr"])  # type: ignore[index]
    side_hex = " ".join(f"{b:02X}" for b in info["side"])  # type: ignore[index]
    return (
        f"{label}  {path}: VER={info['ver']} | "
        f"Humans({len(humans)})={','.join(humans)} | "
        f"ShadowAI({len(shadows)})={','.join(shadows)} | "
        f"OWNR=[{ownr_hex}] SIDE=[{side_hex}] FORC=[{forc_hex}] | "
        f"CHK={info.get('chk_len', 0)}B (UMS 전용: Team Melee, Top vs Bottom 사용 금지)"
    )


if __name__ == "__main__":
    import argparse

    ap = argparse.ArgumentParser(
        description="CHK FORC=0xFF(Shadow Force 0) 다중 숨김 컴퓨터 패처 및 무결성 검사기 (UMS 전용)"
    )
    ap.add_argument("--humans", type=int, choices=(1, 2), default=2, help="인간 슬롯 수: 2(2H+6C 기본) 또는 1(1H+7C)")
    ap.add_argument("input", nargs="?", help="원본 .scx/.scm")
    ap.add_argument("output", nargs="?", help="저장할 .scx/.scm")
    ap.add_argument("--check", metavar="MAP", help="4대 안전 가드와 FORC=0xFF 무결성 검사")
    args = ap.parse_args()

    if args.check:
        info = check_scx_file(args.check)
        print(_format_summary("PASS", args.check, info))
    elif args.input and args.output:
        info = patch_scx_file(args.input, args.output, humans=args.humans)
        print(_format_summary("OK", args.output, info))
    else:
        ap.error("input output 두 경로를 주거나 --check MAP을 써야 한다")
