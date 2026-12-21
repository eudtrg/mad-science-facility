# -*- coding: utf-8 -*-
"""scenario.chk의 UNIx(4168B) 음수 최대체력과 PUNI(5700B) 미완성 생산 차단을 기록한다.

Brood War UMS 맵(VER 205/206)의 UNIx 최대체력(u32, 1/256 고정소수점)에 2의 보수 음수를 넣으면
런타임 메모리 쓰기 0B인 순수 0-EUD 방식으로 아래 두 현상이 성립한다.
- uid 68  (Archon):       hp = 0xFFFF9C00 (-100*256 = -25600), shield = 350 -> 마린 1발에 실드 344 남기고 1타 관통 즉사
- uid 109 (Supply Depot): hp = 0xFFFFFFFF (-1), shield = 0 -> CreateUnit 즉시 완성 소환 직후 1틱 자발화 폭파
- 치명 크래시 방어 가드:
  1) PUNI(5700B)에서 uid=68, uid=109의 전 플레이어(P1..P12) 생산/건설을 비활성화(avail=0)한다.
  2) THG2 청크에 uid=68 또는 uid=109 배치가 0건임을 검증해 미완성 생성 경로를 원천 봉쇄한다.

euddraft 플러그인으로 쓸 때 (build.eds에서 [main.eps]보다 위에 둔다):
    [patch_unix_neghp.py]

따로 쓸 때:
    python patch_unix_neghp.py input.scx output.scx
    python patch_unix_neghp.py --check output.scx
"""

from __future__ import annotations

import struct

CHK_ARCHIVE_NAME = "staredit\\scenario.chk"

UNIX_SIZE = 4168
PUNI_SIZE = 5700
UNIT_COUNT = 228
WEAPON_COUNT = 130
PLAYER_COUNT = 12
THG2_ENTRY_SIZE = 10
BW_UMS_VERSIONS = (205, 206)

UID_ARCHON = 68
UID_DEPOT = 109
WID_PSIONIC_SHOCKWAVE = 70

# UNIx (4168B, 228 units + 130 weapons) 레이아웃
UNIX_USE_DEFAULT_OFF = 0x000  # 228B  (u8[228], 0=custom, 1=default)
UNIX_HP_OFF = 0x0E4           # 912B  (u32[228], 1/256 fixed-point; signed two's complement)
UNIX_SHIELD_OFF = 0x474       # 456B  (u16[228])
UNIX_ARMOR_OFF = 0x63C        # 228B  (u8[228])
UNIX_BUILD_TIME_OFF = 0x720   # 456B  (u16[228], >= 1)
UNIX_MINERAL_OFF = 0x8E8      # 456B  (u16[228])
UNIX_GAS_OFF = 0xAB0          # 456B  (u16[228])
UNIX_STRING_OFF = 0xC78       # 456B  (u16[228], 0=default name)
UNIX_WEAP_BASE_OFF = 0xE40    # 260B  (u16[130])
UNIX_WEAP_BONUS_OFF = 0xF44   # 260B  (u16[130])

# PUNI (5700B, 12 players x 228 units) 레이아웃
PUNI_PLAYER_AVAIL_OFF = 0     # 12 * 228 = 2736B
PUNI_DEFAULT_AVAIL_OFF = 2736 # 228B
PUNI_USE_DEFAULT_OFF = 2964   # 12 * 228 = 2736B

# 커스텀 음수 최대체력 유닛 명세
UNIT_SPECS: dict[int, dict[str, int | str]] = {
    UID_ARCHON: {
        "name": "Protoss Archon",
        "hp_raw": 0xFFFF9C00,  # -100 * 256 = -25600 fixed (signed i32)
        "hp_signed": -25600,
        "shield": 350,
        "armor": 0,
        "build_time": 300,
        "mineral": 0,
        "gas": 0,
        "string_id": 0,
    },
    UID_DEPOT: {
        "name": "Terran Supply Depot",
        "hp_raw": 0xFFFFFFFF,  # -1 fixed (signed i32)
        "hp_signed": -1,
        "shield": 0,
        "armor": 1,
        "build_time": 600,
        "mineral": 100,
        "gas": 0,
        "string_id": 0,
    },
}

# 커스텀 유닛의 기본 무기 공격력 보존 (Archon: Psionic Shockwave 30 + 3)
WEAPON_SPECS: dict[int, dict[str, int]] = {
    WID_PSIONIC_SHOCKWAVE: {
        "base": 30,
        "bonus": 3,
    },
}

BLOCKED_UNITS: tuple[int, ...] = (UID_ARCHON, UID_DEPOT)


def _to_signed32(val: int) -> int:
    val &= 0xFFFFFFFF
    return val - 0x100000000 if val >= 0x80000000 else val


def validate_specs(
    unit_specs: dict[int, dict[str, int | str]] = UNIT_SPECS,
    weapon_specs: dict[int, dict[str, int]] = WEAPON_SPECS,
    blocked_units: tuple[int, ...] = BLOCKED_UNITS,
) -> None:
    """유닛 ID, 음수 maxHP 2의 보수 범위, buildTime>=1, 무기 ID, PUNI 차단 목록을 검증한다."""
    for uid, spec in unit_specs.items():
        if not (0 <= uid < UNIT_COUNT):
            raise ValueError(f"유닛 인덱스 범위 오류(0..227): {uid}")
        hp_raw = int(spec["hp_raw"])
        if not (0x80000000 <= hp_raw <= 0xFFFFFFFF):
            raise ValueError(f"uid#{uid} hp_raw가 32비트 음수 범위(0x80000000..0xFFFFFFFF)가 아니다: 0x{hp_raw:08X}")
        if _to_signed32(hp_raw) != int(spec["hp_signed"]):
            raise ValueError(f"uid#{uid} hp_raw(0x{hp_raw:08X})와 hp_signed({spec['hp_signed']}) 불일치")
        bt = int(spec["build_time"])
        if not (1 <= bt <= 0xFFFF):
            raise ValueError(f"uid#{uid} build_time 범위 오류(1..65535): {bt}")
        if not (0 <= int(spec["armor"]) <= 0xFF):
            raise ValueError(f"uid#{uid} armor 범위 오류(0..255): {spec['armor']}")
        for key in ("shield", "mineral", "gas", "string_id"):
            val = int(spec[key])
            if not (0 <= val <= 0xFFFF):
                raise ValueError(f"uid#{uid} {key} 범위 오류(0..65535): {val}")
        if uid not in blocked_units:
            raise ValueError(f"음수 maxHP 유닛 uid#{uid}이 PUNI 생산 차단 목록에 빠져 있다")

    for wid, wspec in weapon_specs.items():
        if not (0 <= wid < WEAPON_COUNT):
            raise ValueError(f"무기 인덱스 범위 오류(0..129): {wid}")
        for key in ("base", "bonus"):
            val = int(wspec[key])
            if not (0 <= val <= 0xFFFF):
                raise ValueError(f"weapon#{wid} {key} 범위 오류(0..65535): {val}")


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


def _last_section_opt(raw: bytes, name: bytes) -> bytes | None:
    chunks, _ = _scan_chunks(raw)
    found = [raw[off + 8 : off + 8 + length] for off, n, length in chunks if n == name]
    return found[-1] if found else None


def _default_unix() -> bytearray:
    buf = bytearray(UNIX_SIZE)
    for u in range(UNIT_COUNT):
        buf[UNIX_USE_DEFAULT_OFF + u] = 1
        struct.pack_into("<H", buf, UNIX_BUILD_TIME_OFF + 2 * u, 1)
    return buf


def _default_puni() -> bytearray:
    buf = bytearray(PUNI_SIZE)
    for u in range(UNIT_COUNT):
        buf[PUNI_DEFAULT_AVAIL_OFF + u] = 1
    for p in range(PLAYER_COUNT):
        for u in range(UNIT_COUNT):
            idx = p * UNIT_COUNT + u
            buf[PUNI_PLAYER_AVAIL_OFF + idx] = 1
            buf[PUNI_USE_DEFAULT_OFF + idx] = 1
    return buf


def patch_unix_section(
    body: bytes,
    unit_specs: dict[int, dict[str, int | str]] = UNIT_SPECS,
    weapon_specs: dict[int, dict[str, int]] = WEAPON_SPECS,
) -> bytes:
    """4168바이트 UNIx 청크에 Archon(-25600)과 Supply Depot(-1) 음수 최대체력을 기록한다."""
    if len(body) != UNIX_SIZE:
        raise ValueError(f"UNIx 길이가 {len(body)}B다 ({UNIX_SIZE}B여야 한다)")
    validate_specs(unit_specs, weapon_specs, BLOCKED_UNITS)
    buf = bytearray(body)

    for uid, spec in unit_specs.items():
        buf[UNIX_USE_DEFAULT_OFF + uid] = 0
        struct.pack_into("<I", buf, UNIX_HP_OFF + 4 * uid, int(spec["hp_raw"]))
        struct.pack_into("<H", buf, UNIX_SHIELD_OFF + 2 * uid, int(spec["shield"]))
        buf[UNIX_ARMOR_OFF + uid] = int(spec["armor"])
        struct.pack_into("<H", buf, UNIX_BUILD_TIME_OFF + 2 * uid, int(spec["build_time"]))
        struct.pack_into("<H", buf, UNIX_MINERAL_OFF + 2 * uid, int(spec["mineral"]))
        struct.pack_into("<H", buf, UNIX_GAS_OFF + 2 * uid, int(spec["gas"]))
        struct.pack_into("<H", buf, UNIX_STRING_OFF + 2 * uid, int(spec["string_id"]))

    for wid, wspec in weapon_specs.items():
        struct.pack_into("<H", buf, UNIX_WEAP_BASE_OFF + 2 * wid, int(wspec["base"]))
        struct.pack_into("<H", buf, UNIX_WEAP_BONUS_OFF + 2 * wid, int(wspec["bonus"]))

    return bytes(buf)


def patch_puni_section(
    body: bytes,
    blocked_units: tuple[int, ...] = BLOCKED_UNITS,
) -> bytes:
    """5700바이트 PUNI 청크에서 음수 maxHP 유닛의 전 플레이어(P1..P12) 생산/건설을 차단한다."""
    if len(body) != PUNI_SIZE:
        raise ValueError(f"PUNI 길이가 {len(body)}B다 ({PUNI_SIZE}B여야 한다)")
    validate_specs(UNIT_SPECS, WEAPON_SPECS, blocked_units)
    buf = bytearray(body)

    for uid in blocked_units:
        buf[PUNI_DEFAULT_AVAIL_OFF + uid] = 0
        for p in range(PLAYER_COUNT):
            idx = p * UNIT_COUNT + uid
            buf[PUNI_PLAYER_AVAIL_OFF + idx] = 0
            buf[PUNI_USE_DEFAULT_OFF + idx] = 0
    return bytes(buf)


def patch_chk_unix_neghp(
    raw: bytes,
    unit_specs: dict[int, dict[str, int | str]] = UNIT_SPECS,
    weapon_specs: dict[int, dict[str, int]] = WEAPON_SPECS,
    blocked_units: tuple[int, ...] = BLOCKED_UNITS,
) -> bytes:
    """scenario.chk 전체 바이트열에서 VER을 검증하고 UNIx와 PUNI를 패치한다."""
    ver_body = _last_section(raw, b"VER ")
    if len(ver_body) != 2:
        raise ValueError(f"VER 청크 길이 오류: {len(ver_body)}")
    (ver,) = struct.unpack("<H", ver_body)
    if ver not in BW_UMS_VERSIONS:
        raise ValueError(f"Brood War UMS 버전(205/206)이 아니다: VER={ver}")

    chunks, end = _scan_chunks(raw)
    parts: list[bytes] = []
    saw_unix = False
    saw_puni = False
    for off, name, length in chunks:
        body = raw[off + 8 : off + 8 + length]
        if name == b"UNIx":
            patched_body = patch_unix_section(body, unit_specs, weapon_specs)
            parts.append(b"UNIx" + struct.pack("<I", len(patched_body)) + patched_body)
            saw_unix = True
        elif name == b"PUNI":
            patched_body = patch_puni_section(body, blocked_units)
            parts.append(b"PUNI" + struct.pack("<I", len(patched_body)) + patched_body)
            saw_puni = True
        else:
            parts.append(raw[off : off + 8 + length])

    if not saw_unix:
        patched_body = patch_unix_section(bytes(_default_unix()), unit_specs, weapon_specs)
        parts.append(b"UNIx" + struct.pack("<I", len(patched_body)) + patched_body)
    if not saw_puni:
        patched_body = patch_puni_section(bytes(_default_puni()), blocked_units)
        parts.append(b"PUNI" + struct.pack("<I", len(patched_body)) + patched_body)
    if end < len(raw):
        parts.append(raw[end:])
    return b"".join(parts)


def verify_chk_unix_neghp(
    raw: bytes,
    unit_specs: dict[int, dict[str, int | str]] = UNIT_SPECS,
    weapon_specs: dict[int, dict[str, int]] = WEAPON_SPECS,
    blocked_units: tuple[int, ...] = BLOCKED_UNITS,
) -> dict[str, object]:
    """CHK의 VER(205/206), UNIx(4168B) 음수 maxHP, PUNI(5700B) 차단, THG2 0건을 검증한다."""
    validate_specs(unit_specs, weapon_specs, blocked_units)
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

    unix = _last_section(raw, b"UNIx")
    puni = _last_section(raw, b"PUNI")
    if len(unix) != UNIX_SIZE:
        raise ValueError(f"UNIx 길이 오류: {len(unix)}B != {UNIX_SIZE}B")
    if len(puni) != PUNI_SIZE:
        raise ValueError(f"PUNI 길이 오류: {len(puni)}B != {PUNI_SIZE}B")

    rows: list[str] = []
    for uid, spec in sorted(unit_specs.items()):
        use_def = unix[UNIX_USE_DEFAULT_OFF + uid]
        (hp_raw,) = struct.unpack_from("<I", unix, UNIX_HP_OFF + 4 * uid)
        (shield,) = struct.unpack_from("<H", unix, UNIX_SHIELD_OFF + 2 * uid)
        armor = unix[UNIX_ARMOR_OFF + uid]
        (bt,) = struct.unpack_from("<H", unix, UNIX_BUILD_TIME_OFF + 2 * uid)
        (mn,) = struct.unpack_from("<H", unix, UNIX_MINERAL_OFF + 2 * uid)
        (gs,) = struct.unpack_from("<H", unix, UNIX_GAS_OFF + 2 * uid)
        (sid,) = struct.unpack_from("<H", unix, UNIX_STRING_OFF + 2 * uid)

        if use_def != 0:
            raise ValueError(f"UNIx uid#{uid} useDefault != 0 ({use_def})")
        if hp_raw != int(spec["hp_raw"]):
            raise ValueError(f"UNIx uid#{uid} hp_raw 불일치: 0x{hp_raw:08X} != 0x{int(spec['hp_raw']):08X}")
        if (
            shield != int(spec["shield"])
            or armor != int(spec["armor"])
            or bt != int(spec["build_time"])
            or mn != int(spec["mineral"])
            or gs != int(spec["gas"])
            or sid != int(spec["string_id"])
        ):
            raise ValueError(
                f"UNIx uid#{uid} 속성 불일치: sh={shield}, ar={armor}, bt={bt}, min={mn}, gas={gs}, sid={sid}"
            )
        rows.append(
            f"uid#{uid:3d} ({spec['name']}): hp=0x{hp_raw:08X} ({_to_signed32(hp_raw)} fixed), "
            f"shield={shield}, armor={armor}, buildTime={bt}, cost={mn}/{gs}"
        )

    for wid, wspec in sorted(weapon_specs.items()):
        (wb,) = struct.unpack_from("<H", unix, UNIX_WEAP_BASE_OFF + 2 * wid)
        (wn,) = struct.unpack_from("<H", unix, UNIX_WEAP_BONUS_OFF + 2 * wid)
        if wb != int(wspec["base"]) or wn != int(wspec["bonus"]):
            raise ValueError(f"UNIx weapon#{wid} 공격력 불일치: base={wb}, bonus={wn}")

    # PUNI 전 플레이어 생산/건설 차단 검증
    for uid in blocked_units:
        def_av = puni[PUNI_DEFAULT_AVAIL_OFF + uid]
        if def_av != 0:
            raise ValueError(f"PUNI uid#{uid} defaultAvail != 0 ({def_av})")
        for p in range(PLAYER_COUNT):
            idx = p * UNIT_COUNT + uid
            av = puni[PUNI_PLAYER_AVAIL_OFF + idx]
            ud = puni[PUNI_USE_DEFAULT_OFF + idx]
            if av != 0 or ud != 0:
                raise ValueError(
                    f"PUNI P{p + 1} uid#{uid} 생산 차단 위반: avail={av}, useDef={ud}"
                )

    # THG2 미완성 배치 0건 전수 검사 (모든 THG2 청크 검사)
    thg2_total = 0
    thg2_forbidden: list[tuple[int, int]] = []
    for off, name, length in chunks:
        if name != b"THG2":
            continue
        if length % THG2_ENTRY_SIZE != 0:
            raise ValueError(f"THG2 길이({length}B)가 {THG2_ENTRY_SIZE}B 배수가 아니다")
        body = raw[off + 8 : off + 8 + length]
        count = length // THG2_ENTRY_SIZE
        thg2_total += count
        for i in range(count):
            (unit_id,) = struct.unpack_from("<H", body, i * THG2_ENTRY_SIZE)
            if unit_id in blocked_units:
                thg2_forbidden.append((i, unit_id))
    if thg2_forbidden:
        raise ValueError(f"THG2에 음수 maxHP 유닛 배치 금지 위반({len(thg2_forbidden)}건): {thg2_forbidden}")

    return {
        "ver": ver,
        "chk_size": len(raw),
        "unix_size": len(unix),
        "puni_size": len(puni),
        "thg2_total": thg2_total,
        "thg2_blocked_count": len(thg2_forbidden),
        "blocked_units": list(blocked_units),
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
    """src 맵의 scenario.chk에 UNIx 음수 maxHP와 PUNI 생산 차단을 구워 dst로 저장한다."""
    import os
    import shutil
    import tempfile

    from eudplib.bindings._rust import mpqapi

    if os.path.abspath(src_path) != os.path.abspath(dst_path):
        shutil.copyfile(src_path, dst_path)

    mpq = mpqapi.MPQ.open(dst_path)
    raw, locale = _extract_chk(mpq)
    patched = patch_chk_unix_neghp(raw)
    info = verify_chk_unix_neghp(patched)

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
    """맵 파일의 scenario.chk에서 UNIx(4168B), PUNI(5700B) 차단, THG2 0건을 검증한다."""
    from eudplib.bindings._rust import mpqapi

    raw, locale = _extract_chk(mpqapi.MPQ.open(path))
    info = verify_chk_unix_neghp(raw)
    info["locale"] = locale
    return info


def _install_euddraft_hook() -> None:
    """euddraft가 CHK를 저장할 때 UNIx(4168B)와 PUNI(5700B)를 보존하고 THG2 0건을 검증한다."""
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

    if getattr(chk.savechk, "patches_unix_neghp", False):
        return
    orig_savechk = chk.savechk

    def savechk_with_unix_neghp() -> bytes:
        patched = patch_chk_unix_neghp(orig_savechk())
        verify_chk_unix_neghp(patched)
        return patched

    savechk_with_unix_neghp.patches_unix_neghp = True
    chk.savechk = savechk_with_unix_neghp


if __name__ != "__main__":
    _install_euddraft_hook()


if __name__ == "__main__":
    import argparse

    ap = argparse.ArgumentParser(description="scenario.chk UNIx 음수 maxHP / PUNI 생산 차단 패처와 검증기")
    ap.add_argument("input", nargs="?", help="원본 .scx/.scm")
    ap.add_argument("output", nargs="?", help="저장할 .scx/.scm")
    ap.add_argument("--check", metavar="MAP", help="VER, UNIx(4168B), PUNI(5700B) 차단, THG2 0건 검증")
    args = ap.parse_args()

    if args.check:
        info = check_scx_file(args.check)
        print(
            f"OK  {args.check}: VER={info['ver']}, locale=0x{info['locale']:x}, "
            f"UNIx={info['unix_size']}B, PUNI={info['puni_size']}B (blocked={info['blocked_units']}), "
            f"THG2={info['thg2_total']} entries (blocked_in_thg2={info['thg2_blocked_count']}), "
            f"CHK={info['chk_size']}B"
        )
        for row in info["rows"]:
            print(f"    {row}")
    elif args.input and args.output:
        info = patch_scx_file(args.input, args.output)
        print(
            f"OK  {args.output}: VER={info['ver']}, "
            f"UNIx={info['unix_size']}B, PUNI={info['puni_size']}B (blocked={info['blocked_units']}), "
            f"THG2={info['thg2_total']} entries (blocked_in_thg2={info['thg2_blocked_count']}), "
            f"CHK={info['chk_size']}B"
        )
        for row in info["rows"]:
            print(f"    {row}")
    else:
        ap.error("input output 두 경로를 주거나 --check MAP을 써야 한다")
