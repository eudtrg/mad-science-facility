# -*- coding: utf-8 -*-
"""scenario.chk의 TECx(396B) 에너지 비용 상위 바이트와 PTEx(1672B) 기술 상태를 기록한다.

Brood War UMS 맵(VER 205/206)의 TECx 에너지 비용은 u16(0..65535)이지만,
런타임 시전 판정과 차감 경로는 16비트 좌시프트(<< 8)로 상위 바이트를 절단한다.
- tech 19 (Psionic Storm): energyCost = 256 (0x0100) -> 툴팁 Energy: 256, 실소모 0
- tech 8  (Yamato Gun):    energyCost = 281 (0x0119) -> 툴팁 Energy: 281, 실소모 25
- 안전 가드 1: 전 44종 researchTime >= 1 강제 (0이면 연구 UI 나눗셈 크래시 발생)
- 안전 가드 2: PTEx에서 P1/P2는 연구 완료로 굽고, AI 슬롯(P3..P6)은 avail=0으로 차단

euddraft 플러그인으로 쓸 때 (build.eds에서 [main.eps]보다 위에 둔다):
    [patch_tecx.py]

따로 쓸 때:
    python patch_tecx.py input.scx output.scx
    python patch_tecx.py --check output.scx
"""

from __future__ import annotations

import struct

CHK_ARCHIVE_NAME = "staredit\\scenario.chk"

TECX_SIZE = 396
PTEX_SIZE = 1672
TECH_COUNT = 44
PLAYER_COUNT = 12
BW_UMS_VERSIONS = (205, 206)

TECH_YAMATO = 8
TECH_PSI_STORM = 19

# TECx (396B, 44 techs) 레이아웃
TECX_USE_DEFAULT_OFF = 0x000  # 44B  (u8[44], 0=custom, 1=default)
TECX_MINERAL_OFF = 0x02C      # 88B  (u16[44])
TECX_GAS_OFF = 0x084          # 88B  (u16[44])
TECX_TIME_OFF = 0x0DC         # 88B  (u16[44], 반드시 >= 1)
TECX_ENERGY_OFF = 0x134       # 88B  (u16[44], UI는 전체 16b 표시, 런타임은 (v & 0xFF) << 8)

# PTEx (1672B, 12 players x 44 techs) 레이아웃
PTEX_PLAYER_AVAIL_OFF = 0     # 12 * 44 = 528B
PTEX_PLAYER_RES_OFF = 528     # 12 * 44 = 528B
PTEX_DEFAULT_AVAIL_OFF = 1056 # 44B
PTEX_DEFAULT_RES_OFF = 1100   # 44B
PTEX_USE_DEFAULT_OFF = 1144   # 12 * 44 = 528B

# 커스텀 기술 명세 (tech_id -> mineral, gas, research_time, energy)
TECH_SPECS: dict[int, dict[str, int | str]] = {
    TECH_PSI_STORM: {
        "name": "Psionic Storm",
        "mineral": 200,
        "gas": 200,
        "research_time": 1800,
        "energy": 256,  # 0x0100 -> UI 256, runtime (256 & 0xFF) = 0
    },
    TECH_YAMATO: {
        "name": "Yamato Gun",
        "mineral": 100,
        "gas": 100,
        "research_time": 1800,
        "energy": 281,  # 0x0119 -> UI 281, runtime (281 & 0xFF) = 25
    },
}

# PTEx 기본 연구 완료(유저 슬롯) 및 비활성화(AI 컴퓨터 슬롯) 목록
HUMAN_TECH_PLAYERS: tuple[int, ...] = (0, 1)         # P1, P2
AI_BLOCK_PLAYERS: tuple[int, ...] = (2, 3, 4, 5)     # P3..P6 (AI 무한 시전 차단)
MANAGED_TECHS: tuple[int, ...] = (TECH_PSI_STORM, TECH_YAMATO)


def validate_specs(
    tech_specs: dict[int, dict[str, int | str]] = TECH_SPECS,
    human_players: tuple[int, ...] = HUMAN_TECH_PLAYERS,
    ai_players: tuple[int, ...] = AI_BLOCK_PLAYERS,
) -> None:
    """기술 ID, 비용 범위, researchTime >= 1 가드, 플레이어 슬롯 분리 규칙을 검증한다."""
    for tid, spec in tech_specs.items():
        if not (0 <= tid < TECH_COUNT):
            raise ValueError(f"기술 인덱스 범위 오류(0..43): {tid}")
        rt = int(spec["research_time"])
        if not (1 <= rt <= 0xFFFF):
            raise ValueError(f"tech#{tid} researchTime 범위 오류(1..65535): {rt}")
        for key in ("mineral", "gas", "energy"):
            val = int(spec[key])
            if not (0 <= val <= 0xFFFF):
                raise ValueError(f"tech#{tid} {key} 범위 오류(0..65535): {val}")
    for p in human_players:
        if not (0 <= p < PLAYER_COUNT):
            raise ValueError(f"유저 플레이어 인덱스 오류(0..11): {p}")
    for p in ai_players:
        if not (0 <= p < PLAYER_COUNT):
            raise ValueError(f"AI 차단 플레이어 인덱스 오류(0..11): {p}")
    overlap = set(human_players) & set(ai_players)
    if overlap:
        raise ValueError(f"유저/AI 플레이어 슬롯 충돌: {sorted(overlap)}")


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


def _default_tecx() -> bytearray:
    buf = bytearray(TECX_SIZE)
    for t in range(TECH_COUNT):
        buf[TECX_USE_DEFAULT_OFF + t] = 1
        struct.pack_into("<H", buf, TECX_TIME_OFF + 2 * t, 1)
    return buf


def _default_ptex() -> bytearray:
    buf = bytearray(PTEX_SIZE)
    for t in range(TECH_COUNT):
        buf[PTEX_DEFAULT_AVAIL_OFF + t] = 1
    for p in range(PLAYER_COUNT):
        for t in range(TECH_COUNT):
            buf[PTEX_USE_DEFAULT_OFF + p * TECH_COUNT + t] = 1
    return buf


def patch_tecx_section(
    body: bytes,
    tech_specs: dict[int, dict[str, int | str]] = TECH_SPECS,
) -> bytes:
    """396바이트 TECx 청크에 커스텀 에너지 비용과 전 44종 researchTime >= 1 가드를 기록한다."""
    if len(body) != TECX_SIZE:
        raise ValueError(f"TECx 길이가 {len(body)}B다 ({TECX_SIZE}B여야 한다)")
    validate_specs(tech_specs, HUMAN_TECH_PLAYERS, AI_BLOCK_PLAYERS)
    buf = bytearray(body)

    # 전 44종 슬롯에 researchTime >= 1 가드 확보 (0으로 남은 기본값 슬롯도 1로 보정)
    for t in range(TECH_COUNT):
        (cur_rt,) = struct.unpack_from("<H", buf, TECX_TIME_OFF + 2 * t)
        if cur_rt == 0:
            struct.pack_into("<H", buf, TECX_TIME_OFF + 2 * t, 1)

    for tid, spec in tech_specs.items():
        buf[TECX_USE_DEFAULT_OFF + tid] = 0
        struct.pack_into("<H", buf, TECX_MINERAL_OFF + 2 * tid, int(spec["mineral"]))
        struct.pack_into("<H", buf, TECX_GAS_OFF + 2 * tid, int(spec["gas"]))
        struct.pack_into("<H", buf, TECX_TIME_OFF + 2 * tid, int(spec["research_time"]))
        struct.pack_into("<H", buf, TECX_ENERGY_OFF + 2 * tid, int(spec["energy"]))
    return bytes(buf)


def patch_ptex_section(
    body: bytes,
    human_players: tuple[int, ...] = HUMAN_TECH_PLAYERS,
    ai_players: tuple[int, ...] = AI_BLOCK_PLAYERS,
) -> bytes:
    """1672바이트 PTEx 청크에 유저 연구 완료와 AI 비활성화(avail=0)를 기록한다."""
    if len(body) != PTEX_SIZE:
        raise ValueError(f"PTEx 길이가 {len(body)}B다 ({PTEX_SIZE}B여야 한다)")
    validate_specs(TECH_SPECS, human_players, ai_players)
    buf = bytearray(body)

    for tid in MANAGED_TECHS:
        for p in human_players:
            idx = p * TECH_COUNT + tid
            buf[PTEX_USE_DEFAULT_OFF + idx] = 0
            buf[PTEX_PLAYER_AVAIL_OFF + idx] = 1
            buf[PTEX_PLAYER_RES_OFF + idx] = 1
        for p in ai_players:
            idx = p * TECH_COUNT + tid
            buf[PTEX_USE_DEFAULT_OFF + idx] = 0
            buf[PTEX_PLAYER_AVAIL_OFF + idx] = 0
            buf[PTEX_PLAYER_RES_OFF + idx] = 0
    return bytes(buf)


def patch_chk_tecx(
    raw: bytes,
    tech_specs: dict[int, dict[str, int | str]] = TECH_SPECS,
    human_players: tuple[int, ...] = HUMAN_TECH_PLAYERS,
    ai_players: tuple[int, ...] = AI_BLOCK_PLAYERS,
) -> bytes:
    """scenario.chk 전체 바이트열에서 VER을 검증하고 TECx와 PTEx를 패치한다."""
    ver_body = _last_section(raw, b"VER ")
    if len(ver_body) != 2:
        raise ValueError(f"VER 청크 길이 오류: {len(ver_body)}")
    (ver,) = struct.unpack("<H", ver_body)
    if ver not in BW_UMS_VERSIONS:
        raise ValueError(f"Brood War UMS 버전(205/206)이 아니다: VER={ver}")

    chunks, end = _scan_chunks(raw)
    parts: list[bytes] = []
    saw_tecx = False
    saw_ptex = False
    for off, name, length in chunks:
        body = raw[off + 8 : off + 8 + length]
        if name == b"TECx":
            patched_body = patch_tecx_section(body, tech_specs)
            parts.append(b"TECx" + struct.pack("<I", len(patched_body)) + patched_body)
            saw_tecx = True
        elif name == b"PTEx":
            patched_body = patch_ptex_section(body, human_players, ai_players)
            parts.append(b"PTEx" + struct.pack("<I", len(patched_body)) + patched_body)
            saw_ptex = True
        else:
            parts.append(raw[off : off + 8 + length])

    if not saw_tecx:
        patched_body = patch_tecx_section(bytes(_default_tecx()), tech_specs)
        parts.append(b"TECx" + struct.pack("<I", len(patched_body)) + patched_body)
    if not saw_ptex:
        patched_body = patch_ptex_section(bytes(_default_ptex()), human_players, ai_players)
        parts.append(b"PTEx" + struct.pack("<I", len(patched_body)) + patched_body)
    if end < len(raw):
        parts.append(raw[end:])
    return b"".join(parts)


def verify_chk_tecx(
    raw: bytes,
    tech_specs: dict[int, dict[str, int | str]] = TECH_SPECS,
    human_players: tuple[int, ...] = HUMAN_TECH_PLAYERS,
    ai_players: tuple[int, ...] = AI_BLOCK_PLAYERS,
) -> dict[str, object]:
    """CHK의 VER(205/206), TECx(396B) 비용/전 44종 researchTime>=1 가드, PTEx(1672B)를 검증한다."""
    validate_specs(tech_specs, human_players, ai_players)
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

    tecx = _last_section(raw, b"TECx")
    ptex = _last_section(raw, b"PTEx")
    if len(tecx) != TECX_SIZE:
        raise ValueError(f"TECx 길이 오류: {len(tecx)}B != {TECX_SIZE}B")
    if len(ptex) != PTEX_SIZE:
        raise ValueError(f"PTEx 길이 오류: {len(ptex)}B != {PTEX_SIZE}B")

    # 전 44종 researchTime >= 1 무결성 전수 검사
    zero_rt_techs: list[int] = []
    min_rt = 0xFFFF
    for t in range(TECH_COUNT):
        (rt,) = struct.unpack_from("<H", tecx, TECX_TIME_OFF + 2 * t)
        if rt < 1:
            zero_rt_techs.append(t)
        if rt < min_rt:
            min_rt = rt
    if zero_rt_techs:
        raise ValueError(f"TECx researchTime==0 가드 위반 슬롯: {zero_rt_techs}")

    rows: list[str] = []
    for tid, spec in sorted(tech_specs.items()):
        use_def = tecx[TECX_USE_DEFAULT_OFF + tid]
        (mc,) = struct.unpack_from("<H", tecx, TECX_MINERAL_OFF + 2 * tid)
        (gc,) = struct.unpack_from("<H", tecx, TECX_GAS_OFF + 2 * tid)
        (rt,) = struct.unpack_from("<H", tecx, TECX_TIME_OFF + 2 * tid)
        (ec,) = struct.unpack_from("<H", tecx, TECX_ENERGY_OFF + 2 * tid)
        if use_def != 0:
            raise ValueError(f"TECx tech#{tid} useDefault != 0 ({use_def})")
        if mc != int(spec["mineral"]) or gc != int(spec["gas"]) or rt != int(spec["research_time"]):
            raise ValueError(
                f"TECx tech#{tid} 비용/시간 불일치: min={mc}, gas={gc}, time={rt}"
            )
        if ec != int(spec["energy"]):
            raise ValueError(
                f"TECx tech#{tid} energyCost 불일치: {ec} != {spec['energy']}"
            )
        eff = ec & 0xFF
        rows.append(
            f"tech#{tid:2d} ({spec['name']}): UI Energy={ec} (0x{ec:04X}) -> "
            f"runtime={eff} ({eff << 8} fixed), researchTime={rt} (>=1)"
        )

    for tid in MANAGED_TECHS:
        for p in human_players:
            idx = p * TECH_COUNT + tid
            ud = ptex[PTEX_USE_DEFAULT_OFF + idx]
            av = ptex[PTEX_PLAYER_AVAIL_OFF + idx]
            rs = ptex[PTEX_PLAYER_RES_OFF + idx]
            if ud != 0 or av != 1 or rs != 1:
                raise ValueError(
                    f"PTEx P{p + 1} tech#{tid} 유저 연구 상태 불일치: useDef={ud}, avail={av}, res={rs}"
                )
        for p in ai_players:
            idx = p * TECH_COUNT + tid
            ud = ptex[PTEX_USE_DEFAULT_OFF + idx]
            av = ptex[PTEX_PLAYER_AVAIL_OFF + idx]
            rs = ptex[PTEX_PLAYER_RES_OFF + idx]
            if ud != 0 or av != 0 or rs != 0:
                raise ValueError(
                    f"PTEx P{p + 1} tech#{tid} AI 차단 불일치: useDef={ud}, avail={av}, res={rs}"
                )

    return {
        "ver": ver,
        "chk_size": len(raw),
        "tecx_size": len(tecx),
        "ptex_size": len(ptex),
        "min_research_time": min_rt,
        "human_players": [p + 1 for p in human_players],
        "ai_blocked_players": [p + 1 for p in ai_players],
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
    """src 맵의 scenario.chk에 TECx 에너지 래핑과 PTEx 권한을 구워 dst로 저장한다."""
    import os
    import shutil
    import tempfile

    from eudplib.bindings._rust import mpqapi

    if os.path.abspath(src_path) != os.path.abspath(dst_path):
        shutil.copyfile(src_path, dst_path)

    mpq = mpqapi.MPQ.open(dst_path)
    raw, locale = _extract_chk(mpq)
    patched = patch_chk_tecx(raw)
    info = verify_chk_tecx(patched)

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
    """맵 파일의 scenario.chk에서 TECx/PTEx 무결성과 전 44종 researchTime>=1을 검증한다."""
    from eudplib.bindings._rust import mpqapi

    raw, locale = _extract_chk(mpqapi.MPQ.open(path))
    info = verify_chk_tecx(raw)
    info["locale"] = locale
    return info


def _install_euddraft_hook() -> None:
    """euddraft가 CHK를 저장할 때 TECx(396B)와 PTEx(1672B)를 보존하고 검증한다."""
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

    if getattr(chk.savechk, "patches_tecx", False):
        return
    orig_savechk = chk.savechk

    def savechk_with_tecx() -> bytes:
        patched = patch_chk_tecx(orig_savechk())
        verify_chk_tecx(patched)
        return patched

    savechk_with_tecx.patches_tecx = True
    chk.savechk = savechk_with_tecx


if __name__ != "__main__":
    _install_euddraft_hook()


if __name__ == "__main__":
    import argparse

    ap = argparse.ArgumentParser(description="scenario.chk TECx 에너지 래핑 / PTEx 패처와 검증기")
    ap.add_argument("input", nargs="?", help="원본 .scx/.scm")
    ap.add_argument("output", nargs="?", help="저장할 .scx/.scm")
    ap.add_argument("--check", metavar="MAP", help="VER, TECx(396B) + 전 44종 researchTime>=1, PTEx(1672B) 검증")
    args = ap.parse_args()

    if args.check:
        info = check_scx_file(args.check)
        print(
            f"OK  {args.check}: VER={info['ver']}, locale=0x{info['locale']:x}, "
            f"TECx={info['tecx_size']}B (all44 min_rt={info['min_research_time']}>=1), "
            f"PTEx={info['ptex_size']}B, CHK={info['chk_size']}B, "
            f"Human=P{info['human_players']}, AIBlock=P{info['ai_blocked_players']}"
        )
        for row in info["rows"]:
            print(f"    {row}")
    elif args.input and args.output:
        info = patch_scx_file(args.input, args.output)
        print(
            f"OK  {args.output}: VER={info['ver']}, "
            f"TECx={info['tecx_size']}B (all44 min_rt={info['min_research_time']}>=1), "
            f"PTEx={info['ptex_size']}B, CHK={info['chk_size']}B, "
            f"Human=P{info['human_players']}, AIBlock=P{info['ai_blocked_players']}"
        )
        for row in info["rows"]:
            print(f"    {row}")
    else:
        ap.error("input output 두 경로를 주거나 --check MAP을 써야 한다")
