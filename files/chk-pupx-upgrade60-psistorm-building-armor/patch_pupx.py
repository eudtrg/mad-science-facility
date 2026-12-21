# -*- coding: utf-8 -*-
"""scenario.chk의 PUPx(2318B) 숨은 업그레이드 #60(0x3C)과 PTEx(1672B) 스톰 연구를 기록한다.

Brood War UMS 맵(VER 205/206)에서 에디터에 노출되지 않는 업그레이드 슬롯 #60에
플레이어별 시작·최대 단계 L(0..255)을 구우면, 별도 런타임 메모리 쓰기 없이
사이오닉 스톰 틱당 피해(14 + L, 8틱 112..2152)와 건물 95종(유닛 135종)의
방어력(+L)이 함께 상승한다. PTEx에 사이오닉 스톰(tech 19) 연구 완료를 함께 구워
시전까지 순수 0-EUD CHK로 완결한다.

euddraft 플러그인으로 쓸 때 (build.eds에서 [main.eps]보다 위에 둔다):
    [patch_pupx.py]

따로 쓸 때:
    python patch_pupx.py input.scx output.scx
    python patch_pupx.py --check output.scx
"""

from __future__ import annotations

import struct

CHK_ARCHIVE_NAME = "staredit\\scenario.chk"

PUPX_SIZE = 2318
PTEX_SIZE = 1672
UPG_COUNT = 61
TECH_COUNT = 44
PLAYER_COUNT = 12
BW_UMS_VERSIONS = (205, 206)

UPG_HIDDEN_60 = 60
TECH_PSI_STORM = 19

# PUPx (2318B) 레이아웃
PUPX_PLAYER_MAX_OFF = 0       # 12 * 61 = 732B
PUPX_PLAYER_START_OFF = 732   # 12 * 61 = 732B
PUPX_DEFAULT_MAX_OFF = 1464   # 61B
PUPX_DEFAULT_START_OFF = 1525 # 61B
PUPX_USE_DEFAULT_OFF = 1586   # 12 * 61 = 732B

# PTEx (1672B) 레이아웃
PTEX_PLAYER_AVAIL_OFF = 0     # 12 * 44 = 528B
PTEX_PLAYER_RES_OFF = 528     # 12 * 44 = 528B
PTEX_DEFAULT_AVAIL_OFF = 1056 # 44B
PTEX_DEFAULT_RES_OFF = 1100   # 44B
PTEX_USE_DEFAULT_OFF = 1144   # 12 * 44 = 528B

# 시연 플레이어별 숨은 업그레이드 #60 단계 (0-indexed player: level)
# P1=50(중폭 스톰 64/틱 + 건물 방어 +50), P2/P3/P5=0(바닐라 대조 14/틱), P4=255(극한 스톰 269/틱)
PLAYER_UPG60_SPECS: dict[int, int] = {
    0: 50,   # P1: 유저 조작, 중폭 스톰(64/틱) & 건물 방어(+50)
    1: 0,    # P2: 바닐라 대조 슬롯(14/틱, +0)
    2: 0,    # P3: 적 표적·사격 부대(바닐라)
    3: 255,  # P4: 극한 스톰(269/틱, 2틱 538 피해)
    4: 0,    # P5: 바닐라 대조 시연 부대(14/틱, +0)
}

# PTEx에서 사이오닉 스톰(tech 19) 기본 연구 완료로 구울 플레이어 목록
STORM_TECH_PLAYERS: tuple[int, ...] = (0, 1, 3, 4)


def validate_specs(
    upg60_specs: dict[int, int] = PLAYER_UPG60_SPECS,
    storm_players: tuple[int, ...] = STORM_TECH_PLAYERS,
) -> None:
    """플레이어 인덱스와 #60 레벨 범위(0..255)를 검증한다."""
    for p, lvl in upg60_specs.items():
        if not (0 <= p < PLAYER_COUNT):
            raise ValueError(f"플레이어 인덱스 범위 오류(0..11): {p}")
        if not (0 <= lvl <= 255):
            raise ValueError(f"P{p + 1} 업그레이드 #60 레벨 범위 오류(0..255): {lvl}")
    for p in storm_players:
        if not (0 <= p < PLAYER_COUNT):
            raise ValueError(f"스톰 연구 플레이어 인덱스 범위 오류(0..11): {p}")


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


def _default_pupx() -> bytearray:
    buf = bytearray(PUPX_SIZE)
    for p in range(PLAYER_COUNT):
        for u in range(UPG_COUNT):
            buf[PUPX_USE_DEFAULT_OFF + p * UPG_COUNT + u] = 1
    return buf


def _default_ptex() -> bytearray:
    buf = bytearray(PTEX_SIZE)
    for t in range(TECH_COUNT):
        buf[PTEX_DEFAULT_AVAIL_OFF + t] = 1
    for p in range(PLAYER_COUNT):
        for t in range(TECH_COUNT):
            buf[PTEX_USE_DEFAULT_OFF + p * TECH_COUNT + t] = 1
    return buf


def patch_pupx_section(
    body: bytes,
    upg60_specs: dict[int, int] = PLAYER_UPG60_SPECS,
) -> bytes:
    """2318바이트 PUPx 청크의 숨은 업그레이드 #60 슬롯에 플레이어별 단계를 기록한다."""
    if len(body) != PUPX_SIZE:
        raise ValueError(f"PUPx 길이가 {len(body)}B다 ({PUPX_SIZE}B여야 한다)")
    validate_specs(upg60_specs, STORM_TECH_PLAYERS)
    buf = bytearray(body)
    buf[PUPX_DEFAULT_MAX_OFF + UPG_HIDDEN_60] = 0
    buf[PUPX_DEFAULT_START_OFF + UPG_HIDDEN_60] = 0
    for p, lvl in upg60_specs.items():
        idx = p * UPG_COUNT + UPG_HIDDEN_60
        buf[PUPX_USE_DEFAULT_OFF + idx] = 0
        buf[PUPX_PLAYER_MAX_OFF + idx] = lvl
        buf[PUPX_PLAYER_START_OFF + idx] = lvl
    return bytes(buf)


def patch_ptex_section(
    body: bytes,
    storm_players: tuple[int, ...] = STORM_TECH_PLAYERS,
) -> bytes:
    """1672바이트 PTEx 청크에 플레이어별 사이오닉 스톰(tech 19) 연구 완료를 기록한다."""
    if len(body) != PTEX_SIZE:
        raise ValueError(f"PTEx 길이가 {len(body)}B다 ({PTEX_SIZE}B여야 한다)")
    validate_specs(PLAYER_UPG60_SPECS, storm_players)
    buf = bytearray(body)
    for p in storm_players:
        idx = p * TECH_COUNT + TECH_PSI_STORM
        buf[PTEX_USE_DEFAULT_OFF + idx] = 0
        buf[PTEX_PLAYER_AVAIL_OFF + idx] = 1
        buf[PTEX_PLAYER_RES_OFF + idx] = 1
    return bytes(buf)


def patch_chk_pupx(
    raw: bytes,
    upg60_specs: dict[int, int] = PLAYER_UPG60_SPECS,
    storm_players: tuple[int, ...] = STORM_TECH_PLAYERS,
) -> bytes:
    """scenario.chk 전체 바이트열에서 VER을 검증하고 PUPx와 PTEx를 패치한다."""
    ver_body = _last_section(raw, b"VER ")
    if len(ver_body) != 2:
        raise ValueError(f"VER 청크 길이 오류: {len(ver_body)}")
    (ver,) = struct.unpack("<H", ver_body)
    if ver not in BW_UMS_VERSIONS:
        raise ValueError(f"Brood War UMS 버전(205/206)이 아니다: VER={ver}")

    chunks, end = _scan_chunks(raw)
    parts: list[bytes] = []
    saw_pupx = False
    saw_ptex = False
    for off, name, length in chunks:
        body = raw[off + 8 : off + 8 + length]
        if name == b"PUPx":
            patched_body = patch_pupx_section(body, upg60_specs)
            parts.append(b"PUPx" + struct.pack("<I", len(patched_body)) + patched_body)
            saw_pupx = True
        elif name == b"PTEx":
            patched_body = patch_ptex_section(body, storm_players)
            parts.append(b"PTEx" + struct.pack("<I", len(patched_body)) + patched_body)
            saw_ptex = True
        else:
            parts.append(raw[off : off + 8 + length])

    if not saw_pupx:
        patched_body = patch_pupx_section(bytes(_default_pupx()), upg60_specs)
        parts.append(b"PUPx" + struct.pack("<I", len(patched_body)) + patched_body)
    if not saw_ptex:
        patched_body = patch_ptex_section(bytes(_default_ptex()), storm_players)
        parts.append(b"PTEx" + struct.pack("<I", len(patched_body)) + patched_body)
    if end < len(raw):
        parts.append(raw[end:])
    return b"".join(parts)


def verify_chk_pupx(
    raw: bytes,
    upg60_specs: dict[int, int] = PLAYER_UPG60_SPECS,
    storm_players: tuple[int, ...] = STORM_TECH_PLAYERS,
) -> dict[str, object]:
    """CHK의 VER(205/206), PUPx(2318B) #60 슬롯, PTEx(1672B) 스톰 연구 무결성을 검증한다."""
    validate_specs(upg60_specs, storm_players)
    chunks, end = _scan_chunks(raw)
    if not chunks:
        raise ValueError("CHK에 유효한 청크가 없다")
    if end < len(raw) and (len(raw) - end) < 8:
        raise ValueError(f"CHK가 {end}B에서 비정상 절단됐다 (전체 {len(raw)}B)")

    ver_body = _last_section(raw, b"VER ")
    if len(ver_body) != 2:
        raise ValueError(f"VER 청크 길이 오류: {len(ver_body)}")
    (ver,) = struct.unpack("<H", ver_body)
    if ver not in BW_UMS_VERSIONS:
        raise ValueError(f"Brood War UMS 버전(205/206)이 아니다: VER={ver}")

    pupx = _last_section(raw, b"PUPx")
    ptex = _last_section(raw, b"PTEx")
    if len(pupx) != PUPX_SIZE:
        raise ValueError(f"PUPx 길이 오류: {len(pupx)}B != {PUPX_SIZE}B")
    if len(ptex) != PTEX_SIZE:
        raise ValueError(f"PTEx 길이 오류: {len(ptex)}B != {PTEX_SIZE}B")

    rows: list[str] = []
    for p, exp_lvl in sorted(upg60_specs.items()):
        idx = p * UPG_COUNT + UPG_HIDDEN_60
        use_def = pupx[PUPX_USE_DEFAULT_OFF + idx]
        max_lvl = pupx[PUPX_PLAYER_MAX_OFF + idx]
        start_lvl = pupx[PUPX_PLAYER_START_OFF + idx]
        if use_def != 0:
            raise ValueError(f"PUPx P{p + 1} #60 useDefault != 0 ({use_def})")
        if max_lvl != exp_lvl or start_lvl != exp_lvl:
            raise ValueError(
                f"PUPx P{p + 1} #60 레벨 불일치: start={start_lvl}, max={max_lvl}, expected={exp_lvl}"
            )
        tick_dmg = 14 + exp_lvl
        rows.append(
            f"P{p + 1} upg#60={exp_lvl:3d}: storm {tick_dmg:3d}/tick ({tick_dmg * 8:4d}/8t), bldg armor +{exp_lvl}"
        )

    for p in storm_players:
        idx = p * TECH_COUNT + TECH_PSI_STORM
        use_def = ptex[PTEX_USE_DEFAULT_OFF + idx]
        avail = ptex[PTEX_PLAYER_AVAIL_OFF + idx]
        res = ptex[PTEX_PLAYER_RES_OFF + idx]
        if use_def != 0 or avail != 1 or res != 1:
            raise ValueError(
                f"PTEx P{p + 1} tech#19 불일치: useDef={use_def}, avail={avail}, res={res}"
            )

    return {
        "ver": ver,
        "chk_size": len(raw),
        "pupx_size": len(pupx),
        "ptex_size": len(ptex),
        "storm_players": [p + 1 for p in storm_players],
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
    """src 맵의 scenario.chk에 PUPx #60과 PTEx 스톰 연구를 구워 dst로 저장한다."""
    import os
    import shutil
    import tempfile

    from eudplib.bindings._rust import mpqapi

    if os.path.abspath(src_path) != os.path.abspath(dst_path):
        shutil.copyfile(src_path, dst_path)

    mpq = mpqapi.MPQ.open(dst_path)
    raw, locale = _extract_chk(mpq)
    patched = patch_chk_pupx(raw)
    info = verify_chk_pupx(patched)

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
    """맵 파일의 scenario.chk에서 PUPx #60과 PTEx 스톰 연구 바이트 무결성을 확인한다."""
    from eudplib.bindings._rust import mpqapi

    raw, locale = _extract_chk(mpqapi.MPQ.open(path))
    info = verify_chk_pupx(raw)
    info["locale"] = locale
    return info


def _install_euddraft_hook() -> None:
    """euddraft가 CHK를 저장할 때 PUPx(2318B) #60과 PTEx(1672B)를 보존하고 검증한다."""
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

    if getattr(chk.savechk, "patches_pupx", False):
        return
    orig_savechk = chk.savechk

    def savechk_with_pupx() -> bytes:
        patched = patch_chk_pupx(orig_savechk())
        verify_chk_pupx(patched)
        return patched

    savechk_with_pupx.patches_pupx = True
    chk.savechk = savechk_with_pupx


if __name__ != "__main__":
    _install_euddraft_hook()


if __name__ == "__main__":
    import argparse

    ap = argparse.ArgumentParser(description="scenario.chk PUPx #60 / PTEx 스톰 패처와 검증기")
    ap.add_argument("input", nargs="?", help="원본 .scx/.scm")
    ap.add_argument("output", nargs="?", help="저장할 .scx/.scm")
    ap.add_argument("--check", metavar="MAP", help="VER, PUPx(2318B) #60, PTEx(1672B) 스톰 연구 검증")
    args = ap.parse_args()

    if args.check:
        info = check_scx_file(args.check)
        print(
            f"OK  {args.check}: VER={info['ver']}, locale=0x{info['locale']:x}, "
            f"PUPx={info['pupx_size']}B, PTEx={info['ptex_size']}B, CHK={info['chk_size']}B, "
            f"StormTech=P{info['storm_players']}"
        )
        for row in info["rows"]:
            print(f"    {row}")
    elif args.input and args.output:
        info = patch_scx_file(args.input, args.output)
        print(
            f"OK  {args.output}: VER={info['ver']}, PUPx={info['pupx_size']}B, "
            f"PTEx={info['ptex_size']}B, CHK={info['chk_size']}B, StormTech=P{info['storm_players']}"
        )
        for row in info["rows"]:
            print(f"    {row}")
    else:
        ap.error("input output 두 경로를 주거나 --check MAP을 써야 한다")
