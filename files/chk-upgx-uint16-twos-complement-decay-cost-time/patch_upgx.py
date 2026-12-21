# -*- coding: utf-8 -*-
"""scenario.chk의 UPGx(794B)와 PUPx(2318B)에 16비트 2의 보수 음수 스텝을 기록한다.

Brood War UMS 맵(VER 205/206)에서 업그레이드 단계당 비용과 연구 시간 증가량 칸에
(65536 - step) & 0xFFFF 값을 넣으면, 비용 조회, 차감, 100% 취소 환불, 75% 파괴 환불,
연구 타이머, HUD 툴팁, 진행바, 관전자 생산 탭이 모두 16비트 모듈러 산술로 통일된다.

euddraft 플러그인으로 쓸 때 (build.eds에서 [main.eps]보다 위에 둔다):
    [patch_upgx.py]

따로 쓸 때:
    python patch_upgx.py input.scx output.scx
    python patch_upgx.py --check output.scx
"""

from __future__ import annotations

import struct

CHK_ARCHIVE_NAME = "staredit\\scenario.chk"

UPGX_SIZE = 794
PUPX_SIZE = 2318
UPG_COUNT = 61
PLAYER_COUNT = 12
BW_UMS_VERSIONS = (205, 206)

# UPGx (794B) 레이아웃
UPGX_USE_DEFAULT_OFF = 0
UPGX_PAD_OFF = 61
UPGX_MIN_BASE_OFF = 62
UPGX_MIN_FACTOR_OFF = 184
UPGX_GAS_BASE_OFF = 306
UPGX_GAS_FACTOR_OFF = 428
UPGX_TIME_BASE_OFF = 550
UPGX_TIME_FACTOR_OFF = 672

# PUPx (2318B) 레이아웃
PUPX_PLAYER_MAX_OFF = 0
PUPX_PLAYER_START_OFF = 732
PUPX_DEFAULT_MAX_OFF = 1464
PUPX_DEFAULT_START_OFF = 1525
PUPX_USE_DEFAULT_OFF = 1586

# 시연 업그레이드 2종 명세 (엔지니어링 베이, 순수 0-EUD CHK)
DECAY_SPECS: tuple[dict[str, int | str], ...] = (
    {
        "upg_id": 7,
        "name": "Terran Infantry Weapons",
        "start_level": 0,
        "max_level": 5,
        "min_base": 500,
        "min_step": 100,   # 500, 400, 300, 200, 100
        "gas_base": 200,
        "gas_step": 50,    # 200, 150, 100, 50, 0
        "time_base": 121,
        "time_step": 30,   # 121, 91, 61, 31, 1 (Lv 5 실 2틱 완료)
    },
    {
        "upg_id": 0,
        "name": "Terran Infantry Armor",
        "start_level": 0,
        "max_level": 3,
        "min_base": 100,
        "min_step": 50,    # 100, 50, 0 (Lv 3 무료)
        "gas_base": 50,
        "gas_step": 25,    # 50, 25, 0 (Lv 3 무료)
        "time_base": 100,
        "time_step": 30,   # 100, 70, 40
    },
)


def encode_neg_step_u16(step: int) -> int:
    """양의 감소량 step을 16비트 2의 보수 음수 인자 (65536 - step) & 0xFFFF로 바꾼다."""
    if step < 0 or step > 0x7FFF:
        raise ValueError(f"스텝 범위 오류(0..32767): {step}")
    return (65536 - step) & 0xFFFF


def calc_modular16(base: int, factor_u16: int, level: int) -> int:
    """엔진과 같은 16비트 모듈러 산술 (base + factor * level) & 0xFFFF."""
    return (base + factor_u16 * level) & 0xFFFF


def validate_decay_spec(spec: dict[str, int | str]) -> None:
    """빌드 타임 안전 가드: 0나눗셈(#DE) 봉쇄와 비래핑 체감 경계를 검증한다."""
    u = int(spec["upg_id"])
    start_lvl = int(spec["start_level"])
    max_lvl = int(spec["max_level"])
    min_base = int(spec["min_base"])
    min_step = int(spec["min_step"])
    gas_base = int(spec["gas_base"])
    gas_step = int(spec["gas_step"])
    time_base = int(spec["time_base"])
    time_step = int(spec["time_step"])

    if not (0 <= u < UPG_COUNT):
        raise ValueError(f"upg_id 범위 오류(0..60): {u}")
    if not (0 <= start_lvl < max_lvl <= 255):
        raise ValueError(f"upg {u} 레벨 범위 오류: start={start_lvl}, max={max_lvl}")

    last_lv = max_lvl - 1
    # 가드 2: 비래핑 체감 경계 (0 -> 65535 폭등 방지)
    if min_base < last_lv * min_step:
        raise ValueError(f"upg {u} 광물 래핑 위험: base={min_base} < {last_lv} * {min_step}")
    if gas_base < last_lv * gas_step:
        raise ValueError(f"upg {u} 가스 래핑 위험: base={gas_base} < {last_lv} * {gas_step}")
    if time_base < 1 + last_lv * time_step:
        raise ValueError(f"upg {u} 시간 0 또는 래핑 위험: base={time_base} < 1 + {last_lv} * {time_step}")

    mf = encode_neg_step_u16(min_step)
    gf = encode_neg_step_u16(gas_step)
    tf = encode_neg_step_u16(time_step)

    prev_m, prev_g, prev_t = 0x10000, 0x10000, 0x10000
    for lv in range(start_lvl, max_lvl):
        m = calc_modular16(min_base, mf, lv)
        g = calc_modular16(gas_base, gf, lv)
        t = calc_modular16(time_base, tf, lv)
        # 가드 1: 진행바 0나눗셈(#DE) 크래시 봉쇄
        if t < 1:
            raise ValueError(f"upg {u} Lv {lv + 1} 연구 시간 0 금지(#DE 크래시 위험)")
        if m > prev_m or g > prev_g or t > prev_t:
            raise ValueError(f"upg {u} Lv {lv + 1} 16비트 래핑 감지: ({m}, {g}, {t})")
        prev_m, prev_g, prev_t = m, g, t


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


def _default_upgx() -> bytearray:
    buf = bytearray(UPGX_SIZE)
    for u in range(UPG_COUNT):
        buf[UPGX_USE_DEFAULT_OFF + u] = 1
    buf[UPGX_PAD_OFF] = 0
    return buf


def _default_pupx() -> bytearray:
    buf = bytearray(PUPX_SIZE)
    for p in range(PLAYER_COUNT):
        for u in range(UPG_COUNT):
            buf[PUPX_USE_DEFAULT_OFF + p * UPG_COUNT + u] = 1
    return buf


def patch_upgx_section(body: bytes, specs: tuple[dict[str, int | str], ...] = DECAY_SPECS) -> bytes:
    """794바이트 UPGx 청크에 2의 보수 음수 스텝을 적용한다."""
    if len(body) != UPGX_SIZE:
        raise ValueError(f"UPGx 길이가 {len(body)}B다 ({UPGX_SIZE}B여야 한다)")
    buf = bytearray(body)
    buf[UPGX_PAD_OFF] = 0
    for spec in specs:
        validate_decay_spec(spec)
        u = int(spec["upg_id"])
        buf[UPGX_USE_DEFAULT_OFF + u] = 0
        struct.pack_into("<H", buf, UPGX_MIN_BASE_OFF + u * 2, int(spec["min_base"]))
        struct.pack_into("<H", buf, UPGX_MIN_FACTOR_OFF + u * 2, encode_neg_step_u16(int(spec["min_step"])))
        struct.pack_into("<H", buf, UPGX_GAS_BASE_OFF + u * 2, int(spec["gas_base"]))
        struct.pack_into("<H", buf, UPGX_GAS_FACTOR_OFF + u * 2, encode_neg_step_u16(int(spec["gas_step"])))
        struct.pack_into("<H", buf, UPGX_TIME_BASE_OFF + u * 2, int(spec["time_base"]))
        struct.pack_into("<H", buf, UPGX_TIME_FACTOR_OFF + u * 2, encode_neg_step_u16(int(spec["time_step"])))
    return bytes(buf)


def patch_pupx_section(body: bytes, specs: tuple[dict[str, int | str], ...] = DECAY_SPECS) -> bytes:
    """2318바이트 PUPx 청크에 시작 레벨과 최대 레벨을 적용한다."""
    if len(body) != PUPX_SIZE:
        raise ValueError(f"PUPx 길이가 {len(body)}B다 ({PUPX_SIZE}B여야 한다)")
    buf = bytearray(body)
    for spec in specs:
        validate_decay_spec(spec)
        u = int(spec["upg_id"])
        start_lvl = int(spec["start_level"])
        max_lvl = int(spec["max_level"])
        buf[PUPX_DEFAULT_MAX_OFF + u] = max_lvl
        buf[PUPX_DEFAULT_START_OFF + u] = start_lvl
        for p in range(PLAYER_COUNT):
            idx = p * UPG_COUNT + u
            buf[PUPX_PLAYER_MAX_OFF + idx] = max_lvl
            buf[PUPX_PLAYER_START_OFF + idx] = start_lvl
            buf[PUPX_USE_DEFAULT_OFF + idx] = 1
    return bytes(buf)


def patch_chk_upgx(raw: bytes, specs: tuple[dict[str, int | str], ...] = DECAY_SPECS) -> bytes:
    """scenario.chk 전체 바이트열에서 UPGx와 PUPx를 패치한다."""
    ver_body = _last_section(raw, b"VER ")
    if len(ver_body) != 2:
        raise ValueError(f"VER 청크 길이 오류: {len(ver_body)}")
    (ver,) = struct.unpack("<H", ver_body)
    if ver not in BW_UMS_VERSIONS:
        raise ValueError(f"Brood War UMS 버전(205/206)이 아니다: VER={ver}")

    chunks, end = _scan_chunks(raw)
    parts: list[bytes] = []
    saw_upgx = False
    saw_pupx = False
    for off, name, length in chunks:
        body = raw[off + 8 : off + 8 + length]
        if name == b"UPGx":
            patched_body = patch_upgx_section(body, specs)
            parts.append(b"UPGx" + struct.pack("<I", len(patched_body)) + patched_body)
            saw_upgx = True
        elif name == b"PUPx":
            patched_body = patch_pupx_section(body, specs)
            parts.append(b"PUPx" + struct.pack("<I", len(patched_body)) + patched_body)
            saw_pupx = True
        else:
            parts.append(raw[off : off + 8 + length])

    if not saw_upgx:
        patched_body = patch_upgx_section(bytes(_default_upgx()), specs)
        parts.append(b"UPGx" + struct.pack("<I", len(patched_body)) + patched_body)
    if not saw_pupx:
        patched_body = patch_pupx_section(bytes(_default_pupx()), specs)
        parts.append(b"PUPx" + struct.pack("<I", len(patched_body)) + patched_body)
    if end < len(raw):
        parts.append(raw[end:])
    return b"".join(parts)


def verify_chk_upgx(raw: bytes, specs: tuple[dict[str, int | str], ...] = DECAY_SPECS) -> dict[str, object]:
    """CHK의 VER, UPGx(794B), PUPx(2318B) 및 2의 보수 12값과 안전 가드를 검증한다."""
    chunks, end = _scan_chunks(raw)
    if not chunks:
        raise ValueError("CHK에 유효한 청크가 없다")
    # 파일 끝을 넘는 말단 가짜 청크(예: 8B 보호 헤더)가 뒤에 붙더라도 UPGx/PUPx가
    # 정상 스캔 구간(0..end) 안에 있으면 로더가 먼저 처리한다. 단 8B 미만 절단은 오류다.
    if end < len(raw) and (len(raw) - end) < 8:
        raise ValueError(f"CHK가 {end}B에서 비정상 절단됐다 (전체 {len(raw)}B)")

    ver_body = _last_section(raw, b"VER ")
    if len(ver_body) != 2:
        raise ValueError(f"VER 청크 길이 오류: {len(ver_body)}")
    (ver,) = struct.unpack("<H", ver_body)
    if ver not in BW_UMS_VERSIONS:
        raise ValueError(f"Brood War UMS 버전(205/206)이 아니다: VER={ver}")

    upgx = _last_section(raw, b"UPGx")
    pupx = _last_section(raw, b"PUPx")
    if len(upgx) != UPGX_SIZE:
        raise ValueError(f"UPGx 길이 오류: {len(upgx)}B != {UPGX_SIZE}B")
    if upgx[UPGX_PAD_OFF] != 0:
        raise ValueError(f"UPGx 패딩 바이트[61]이 0이 아니다: {upgx[UPGX_PAD_OFF]}")
    if len(pupx) != PUPX_SIZE:
        raise ValueError(f"PUPx 길이 오류: {len(pupx)}B != {PUPX_SIZE}B")

    rows: list[str] = []
    for spec in specs:
        validate_decay_spec(spec)
        u = int(spec["upg_id"])
        if upgx[UPGX_USE_DEFAULT_OFF + u] != 0:
            raise ValueError(f"UPGx useDefault[{u}] != 0 (커스텀 미적용)")

        mb = struct.unpack_from("<H", upgx, UPGX_MIN_BASE_OFF + u * 2)[0]
        mf = struct.unpack_from("<H", upgx, UPGX_MIN_FACTOR_OFF + u * 2)[0]
        gb = struct.unpack_from("<H", upgx, UPGX_GAS_BASE_OFF + u * 2)[0]
        gf = struct.unpack_from("<H", upgx, UPGX_GAS_FACTOR_OFF + u * 2)[0]
        tb = struct.unpack_from("<H", upgx, UPGX_TIME_BASE_OFF + u * 2)[0]
        tf = struct.unpack_from("<H", upgx, UPGX_TIME_FACTOR_OFF + u * 2)[0]

        exp = (
            int(spec["min_base"]),
            encode_neg_step_u16(int(spec["min_step"])),
            int(spec["gas_base"]),
            encode_neg_step_u16(int(spec["gas_step"])),
            int(spec["time_base"]),
            encode_neg_step_u16(int(spec["time_step"])),
        )
        got = (mb, mf, gb, gf, tb, tf)
        if got != exp:
            raise ValueError(f"UPGx[{u}] 불일치: got={got}, expected={exp}")

        start_lvl = int(spec["start_level"])
        max_lvl = int(spec["max_level"])
        if pupx[PUPX_DEFAULT_MAX_OFF + u] != max_lvl or pupx[PUPX_DEFAULT_START_OFF + u] != start_lvl:
            raise ValueError(f"PUPx default[{u}] 불일치")
        for p in range(PLAYER_COUNT):
            idx = p * UPG_COUNT + u
            if pupx[PUPX_USE_DEFAULT_OFF + idx] == 1:
                eff_max = pupx[PUPX_DEFAULT_MAX_OFF + u]
                eff_start = pupx[PUPX_DEFAULT_START_OFF + u]
            else:
                eff_max = pupx[PUPX_PLAYER_MAX_OFF + idx]
                eff_start = pupx[PUPX_PLAYER_START_OFF + idx]
            if eff_max != max_lvl or eff_start != start_lvl:
                raise ValueError(f"PUPx P{p + 1}[{u}] 유효 범위 불일치: start={eff_start}, max={eff_max}")

        # 모든 도달 가능 레벨에서 0나눗셈(#DE)과 비래핑 경계 재검증
        schedule = []
        for lv in range(start_lvl, max_lvl):
            m = calc_modular16(mb, mf, lv)
            g = calc_modular16(gb, gf, lv)
            t = calc_modular16(tb, tf, lv)
            if t < 1:
                raise ValueError(f"upg {u} Lv {lv + 1} 시간 0 금지(#DE)")
            schedule.append(f"{m}/{g}/{t}f")
        rows.append(f"upg{u}(max={max_lvl}): " + " -> ".join(schedule))

    # 커스텀이 켜진 나머지 업그레이드도 도달 레벨에서 time == 0이 없는지 감사
    for u in range(UPG_COUNT):
        if upgx[UPGX_USE_DEFAULT_OFF + u] != 0:
            continue
        tb = struct.unpack_from("<H", upgx, UPGX_TIME_BASE_OFF + u * 2)[0]
        tf = struct.unpack_from("<H", upgx, UPGX_TIME_FACTOR_OFF + u * 2)[0]
        for p in range(PLAYER_COUNT):
            idx = p * UPG_COUNT + u
            use_def = pupx[PUPX_USE_DEFAULT_OFF + idx]
            s_lv = pupx[PUPX_DEFAULT_START_OFF + u] if use_def else pupx[PUPX_PLAYER_START_OFF + idx]
            m_lv = pupx[PUPX_DEFAULT_MAX_OFF + u] if use_def else pupx[PUPX_PLAYER_MAX_OFF + idx]
            for lv in range(s_lv, m_lv):
                if calc_modular16(tb, tf, lv) == 0:
                    raise ValueError(f"P{p + 1} upg {u} Lv {lv + 1} 시간 0 감지(#DE)")

    return {
        "ver": ver,
        "chk_size": len(raw),
        "upgx_size": len(upgx),
        "pupx_size": len(pupx),
        "rows": rows,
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


def patch_scx_file(src_path: str, dst_path: str) -> dict[str, object]:
    """src 맵의 scenario.chk에 UPGx/PUPx 2의 보수 체감 설정을 구워 dst로 저장한다."""
    import os
    import shutil
    import tempfile

    from eudplib.bindings._rust import mpqapi

    if os.path.abspath(src_path) != os.path.abspath(dst_path):
        shutil.copyfile(src_path, dst_path)

    mpq = mpqapi.MPQ.open(dst_path)
    raw, locale = _extract_chk(mpq)
    patched = patch_chk_upgx(raw)
    info = verify_chk_upgx(patched)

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
    """맵 파일의 scenario.chk에서 UPGx/PUPx 바이트 무결성과 안전 가드를 확인한다."""
    from eudplib.bindings._rust import mpqapi

    raw, locale = _extract_chk(mpqapi.MPQ.open(path))
    info = verify_chk_upgx(raw)
    info["locale"] = locale
    return info


def _install_euddraft_hook() -> None:
    """euddraft가 CHK를 저장할 때 UPGx(794B)와 PUPx(2318B)를 보존하고 검증한다."""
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

    if getattr(chk.savechk, "patches_upgx", False):
        return
    orig_savechk = chk.savechk

    def savechk_with_upgx() -> bytes:
        patched = patch_chk_upgx(orig_savechk())
        verify_chk_upgx(patched)
        return patched

    savechk_with_upgx.patches_upgx = True
    chk.savechk = savechk_with_upgx


if __name__ != "__main__":
    _install_euddraft_hook()


if __name__ == "__main__":
    import argparse

    ap = argparse.ArgumentParser(description="scenario.chk UPGx/PUPx 16비트 2의 보수 체감 패처와 검증기")
    ap.add_argument("input", nargs="?", help="원본 .scx/.scm")
    ap.add_argument("output", nargs="?", help="저장할 .scx/.scm")
    ap.add_argument("--check", metavar="MAP", help="UPGx(794B), PUPx(2318B)와 12개 값, 안전 가드 검증")
    args = ap.parse_args()

    if args.check:
        info = check_scx_file(args.check)
        print(
            f"OK  {args.check}: VER={info['ver']}, locale=0x{info['locale']:x}, "
            f"UPGx={info['upgx_size']}B, PUPx={info['pupx_size']}B, CHK={info['chk_size']}B"
        )
        for row in info["rows"]:
            print(f"    {row}")
    elif args.input and args.output:
        info = patch_scx_file(args.input, args.output)
        print(
            f"OK  {args.output}: VER={info['ver']}, UPGx={info['upgx_size']}B, "
            f"PUPx={info['pupx_size']}B, CHK={info['chk_size']}B"
        )
        for row in info["rows"]:
            print(f"    {row}")
    else:
        ap.error("input output 두 경로를 주거나 --check MAP을 써야 한다")
