# -*- coding: utf-8 -*-
"""scenario.chk의 UNIx(4168B) 청크에 비실드 마린 팬텀 실드(10000)를 기록한다.

Brood War UMS 맵(VER 205/206)에서 비실드 유닛(Marine, uid=0)에
useDefault=0과 shield=10000(0x2710)을 기록하고, 나머지 마린 스탯과 가우스 라이플은
바닐라 값을 유지한다.
- 대조군 Firebat(uid=32)은 useDefault=1 바닐라 유지 (정상 50/50 숫자 출력)
- 안전 가드: 전 228종 buildTime >= 1 및 커스텀 유닛 HP < 10000*256 검증

euddraft 플러그인으로 쓸 때 (build.eds에서 [main.eps]보다 위에 둔다):
    [patch_unix_shield.py]

따로 쓸 때:
    python patch_unix_shield.py input.scx output.scx
    python patch_unix_shield.py --check output.scx
"""

from __future__ import annotations

import struct

CHK_ARCHIVE_NAME = "staredit\\scenario.chk"

UNIX_SIZE = 4168
UNIT_COUNT = 228
WEAPON_COUNT = 130
BW_UMS_VERSIONS = (205, 206)

UID_MARINE = 0
UID_FIREBAT = 32
WID_GAUSS_RIFLE = 0

WIREFRAME_HIDE_THRESHOLD = 9999
PHANTOM_SHIELD = 10000  # 0x2710 (> 9999)

# UNIx (4168B, 228 units + 130 weapons) 레이아웃
UNIX_USE_DEFAULT_OFF = 0x000   # 228B (u8[228], 0=custom, 1=default)
UNIX_HP_OFF = 0x0E4            # 912B (u32[228], fixed hp * 256)
UNIX_SHIELD_OFF = 0x474        # 456B (u16[228], integer max shield)
UNIX_ARMOR_OFF = 0x63C         # 228B (u8[228])
UNIX_BUILD_TIME_OFF = 0x720    # 456B (u16[228], 반드시 >= 1)
UNIX_MINERAL_OFF = 0x8E8       # 456B (u16[228])
UNIX_GAS_OFF = 0xAB0           # 456B (u16[228])
UNIX_STRING_ID_OFF = 0xC78     # 456B (u16[228], 0=default name)
UNIX_WEAPON_BASE_OFF = 0xE40   # 260B (u16[130])
UNIX_WEAPON_BONUS_OFF = 0xF44  # 260B (u16[130])

# 커스텀 유닛 명세 (Marine uid=0만 팬텀 실드 10000, 나머지 바닐라 유지)
UNIT_SPECS: dict[int, dict[str, int | str]] = {
    UID_MARINE: {
        "name": "Terran Marine",
        "hp": 40 * 256,        # 10240 (< 10000*256, 바닐라 40 HP)
        "shield": PHANTOM_SHIELD,  # 10000 (0x2710 > 9999 -> 와이어프레임 숫자 은닉)
        "armor": 0,
        "build_time": 360,     # >= 1 (바닐라 24초)
        "mineral": 50,
        "gas": 0,
        "string_id": 0,
    },
}

# 커스텀 유닛(Marine)의 무기 바닐라 값 보존 (useDefault=0 시 함께 적재됨)
WEAPON_SPECS: dict[int, dict[str, int | str]] = {
    WID_GAUSS_RIFLE: {
        "name": "Gauss Rifle",
        "base": 6,
        "bonus": 1,
    },
}

# 바닐라 대조군 (useDefault=1 유지 확인)
CONTROL_VANILLA_UNITS: tuple[int, ...] = (UID_FIREBAT,)


def validate_specs(
    unit_specs: dict[int, dict[str, int | str]] = UNIT_SPECS,
    weapon_specs: dict[int, dict[str, int | str]] = WEAPON_SPECS,
    control_units: tuple[int, ...] = CONTROL_VANILLA_UNITS,
) -> None:
    """유닛/무기 인덱스, 팬텀 실드 임계치(>9999), HP/buildTime 가드, 대조군 분리를 검증한다."""
    for uid, spec in unit_specs.items():
        if not (0 <= uid < UNIT_COUNT):
            raise ValueError(f"유닛 인덱스 범위 오류(0..227): {uid}")
        hp = int(spec["hp"])
        if not (256 <= hp < 10000 * 256):
            raise ValueError(f"unit#{uid} hp 범위 오류(256..2559999): {hp}")
        sh = int(spec["shield"])
        if not (WIREFRAME_HIDE_THRESHOLD < sh <= 0xFFFF):
            raise ValueError(f"unit#{uid} shield 범위 오류(10000..65535): {sh}")
        ar = int(spec["armor"])
        if not (0 <= ar <= 0xFF):
            raise ValueError(f"unit#{uid} armor 범위 오류(0..255): {ar}")
        bt = int(spec["build_time"])
        if not (1 <= bt <= 0xFFFF):
            raise ValueError(f"unit#{uid} buildTime 범위 오류(1..65535): {bt}")
        for key in ("mineral", "gas", "string_id"):
            val = int(spec[key])
            if not (0 <= val <= 0xFFFF):
                raise ValueError(f"unit#{uid} {key} 범위 오류(0..65535): {val}")
    for wid, wspec in weapon_specs.items():
        if not (0 <= wid < WEAPON_COUNT):
            raise ValueError(f"무기 인덱스 범위 오류(0..129): {wid}")
        for key in ("base", "bonus"):
            val = int(wspec[key])
            if not (0 <= val <= 0xFFFF):
                raise ValueError(f"weapon#{wid} {key} 범위 오류(0..65535): {val}")
    for cid in control_units:
        if not (0 <= cid < UNIT_COUNT):
            raise ValueError(f"대조군 유닛 인덱스 오류(0..227): {cid}")
        if cid in unit_specs:
            raise ValueError(f"커스텀 유닛과 대조군 유닛 충돌: unit#{cid}")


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


def _default_unix() -> bytearray:
    buf = bytearray(UNIX_SIZE)
    for u in range(UNIT_COUNT):
        buf[UNIX_USE_DEFAULT_OFF + u] = 1
        struct.pack_into("<H", buf, UNIX_BUILD_TIME_OFF + 2 * u, 1)
    return buf


def patch_unix_section(
    body: bytes,
    unit_specs: dict[int, dict[str, int | str]] = UNIT_SPECS,
    weapon_specs: dict[int, dict[str, int | str]] = WEAPON_SPECS,
    control_units: tuple[int, ...] = CONTROL_VANILLA_UNITS,
) -> bytes:
    """4168바이트 UNIx 청크에 팬텀 실드 마린 설정과 전 228종 buildTime >= 1 가드를 기록한다."""
    if len(body) != UNIX_SIZE:
        raise ValueError(f"UNIx 길이가 {len(body)}B다 ({UNIX_SIZE}B여야 한다)")
    validate_specs(unit_specs, weapon_specs, control_units)
    buf = bytearray(body)

    # 전 228종 buildTime >= 1 보정
    for u in range(UNIT_COUNT):
        (cur_bt,) = struct.unpack_from("<H", buf, UNIX_BUILD_TIME_OFF + 2 * u)
        if cur_bt == 0:
            struct.pack_into("<H", buf, UNIX_BUILD_TIME_OFF + 2 * u, 1)

    for cid in control_units:
        buf[UNIX_USE_DEFAULT_OFF + cid] = 1

    for uid, spec in unit_specs.items():
        buf[UNIX_USE_DEFAULT_OFF + uid] = 0
        struct.pack_into("<I", buf, UNIX_HP_OFF + 4 * uid, int(spec["hp"]))
        struct.pack_into("<H", buf, UNIX_SHIELD_OFF + 2 * uid, int(spec["shield"]))
        buf[UNIX_ARMOR_OFF + uid] = int(spec["armor"])
        struct.pack_into("<H", buf, UNIX_BUILD_TIME_OFF + 2 * uid, int(spec["build_time"]))
        struct.pack_into("<H", buf, UNIX_MINERAL_OFF + 2 * uid, int(spec["mineral"]))
        struct.pack_into("<H", buf, UNIX_GAS_OFF + 2 * uid, int(spec["gas"]))
        struct.pack_into("<H", buf, UNIX_STRING_ID_OFF + 2 * uid, int(spec["string_id"]))

    for wid, wspec in weapon_specs.items():
        struct.pack_into("<H", buf, UNIX_WEAPON_BASE_OFF + 2 * wid, int(wspec["base"]))
        struct.pack_into("<H", buf, UNIX_WEAPON_BONUS_OFF + 2 * wid, int(wspec["bonus"]))

    return bytes(buf)


def patch_chk_unix(
    raw: bytes,
    unit_specs: dict[int, dict[str, int | str]] = UNIT_SPECS,
    weapon_specs: dict[int, dict[str, int | str]] = WEAPON_SPECS,
    control_units: tuple[int, ...] = CONTROL_VANILLA_UNITS,
) -> bytes:
    """scenario.chk 전체 바이트열에서 VER을 검증하고 UNIx를 패치한다."""
    ver_body = _last_section(raw, b"VER ")
    if len(ver_body) != 2:
        raise ValueError(f"VER 청크 길이 오류: {len(ver_body)}")
    (ver,) = struct.unpack("<H", ver_body)
    if ver not in BW_UMS_VERSIONS:
        raise ValueError(f"Brood War UMS 버전(205/206)이 아니다: VER={ver}")

    chunks, end = _scan_chunks(raw)
    parts: list[bytes] = []
    saw_unix = False
    for off, name, length in chunks:
        body = raw[off + 8 : off + 8 + length]
        if name == b"UNIx":
            patched_body = patch_unix_section(body, unit_specs, weapon_specs, control_units)
            parts.append(b"UNIx" + struct.pack("<I", len(patched_body)) + patched_body)
            saw_unix = True
        else:
            parts.append(raw[off : off + 8 + length])

    if not saw_unix:
        patched_body = patch_unix_section(bytes(_default_unix()), unit_specs, weapon_specs, control_units)
        parts.append(b"UNIx" + struct.pack("<I", len(patched_body)) + patched_body)
    if end < len(raw):
        parts.append(raw[end:])
    return b"".join(parts)


def verify_chk_unix(
    raw: bytes,
    unit_specs: dict[int, dict[str, int | str]] = UNIT_SPECS,
    weapon_specs: dict[int, dict[str, int | str]] = WEAPON_SPECS,
    control_units: tuple[int, ...] = CONTROL_VANILLA_UNITS,
) -> dict[str, object]:
    """CHK의 VER(205/206) 및 UNIx(4168B) 전 228종 무결성을 검증한다."""
    validate_specs(unit_specs, weapon_specs, control_units)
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
    if len(unix) != UNIX_SIZE:
        raise ValueError(f"UNIx 길이 오류: {len(unix)}B != {UNIX_SIZE}B")

    # 전 228종 buildTime >= 1 및 커스텀 슬롯 전수 검사
    zero_bt_units: list[int] = []
    custom_units: list[int] = []
    min_bt = 0xFFFF
    for u in range(UNIT_COUNT):
        (bt,) = struct.unpack_from("<H", unix, UNIX_BUILD_TIME_OFF + 2 * u)
        if bt < 1:
            zero_bt_units.append(u)
        if bt < min_bt:
            min_bt = bt
        if unix[UNIX_USE_DEFAULT_OFF + u] == 0:
            custom_units.append(u)
            (uhp,) = struct.unpack_from("<I", unix, UNIX_HP_OFF + 4 * u)
            if uhp < 256:
                raise ValueError(f"UNIx 커스텀 unit#{u} hp < 256 ({uhp})")
    if zero_bt_units:
        raise ValueError(f"UNIx buildTime==0 가드 위반 슬롯: {zero_bt_units[:10]} (총 {len(zero_bt_units)}개)")

    rows: list[str] = []
    for uid, spec in sorted(unit_specs.items()):
        ud = unix[UNIX_USE_DEFAULT_OFF + uid]
        (hp,) = struct.unpack_from("<I", unix, UNIX_HP_OFF + 4 * uid)
        (sh,) = struct.unpack_from("<H", unix, UNIX_SHIELD_OFF + 2 * uid)
        ar = unix[UNIX_ARMOR_OFF + uid]
        (bt,) = struct.unpack_from("<H", unix, UNIX_BUILD_TIME_OFF + 2 * uid)
        (mn,) = struct.unpack_from("<H", unix, UNIX_MINERAL_OFF + 2 * uid)
        (gs,) = struct.unpack_from("<H", unix, UNIX_GAS_OFF + 2 * uid)
        (sid,) = struct.unpack_from("<H", unix, UNIX_STRING_ID_OFF + 2 * uid)
        if ud != 0:
            raise ValueError(f"UNIx unit#{uid} useDefault != 0 ({ud})")
        if hp != int(spec["hp"]):
            raise ValueError(f"UNIx unit#{uid} hp 불일치: {hp} != {spec['hp']}")
        if sh != int(spec["shield"]):
            raise ValueError(f"UNIx unit#{uid} shield 불일치: {sh} != {spec['shield']}")
        if (
            ar != int(spec["armor"])
            or bt != int(spec["build_time"])
            or mn != int(spec["mineral"])
            or gs != int(spec["gas"])
            or sid != int(spec["string_id"])
        ):
            raise ValueError(
                f"UNIx unit#{uid} 바닐라 스탯 불일치: armor={ar}, bt={bt}, min={mn}, gas={gs}, str={sid}"
            )
        rows.append(
            f"unit#{uid:3d} ({spec['name']}): useDefault=0, hp={hp} ({hp // 256} HP < 10000), "
            f"shield={sh} (0x{sh:04X} > 9999), armor={ar}, buildTime={bt} (>=1), "
            f"mineral={mn}, gas={gs}, stringId={sid}"
        )

    for wid, wspec in sorted(weapon_specs.items()):
        (base,) = struct.unpack_from("<H", unix, UNIX_WEAPON_BASE_OFF + 2 * wid)
        (bonus,) = struct.unpack_from("<H", unix, UNIX_WEAPON_BONUS_OFF + 2 * wid)
        if base != int(wspec["base"]) or bonus != int(wspec["bonus"]):
            raise ValueError(
                f"UNIx weapon#{wid} 불일치: base={base}, bonus={bonus}"
            )
        rows.append(
            f"weapon#{wid:2d} ({wspec['name']}): base={base}, bonus={bonus}"
        )

    for cid in control_units:
        ud = unix[UNIX_USE_DEFAULT_OFF + cid]
        if ud != 1:
            raise ValueError(f"UNIx 대조군 unit#{cid} useDefault != 1 ({ud})")
        rows.append(f"unit#{cid:3d} (Control Vanilla): useDefault=1")

    return {
        "ver": ver,
        "chk_size": len(raw),
        "unix_size": len(unix),
        "min_build_time": min_bt,
        "custom_units": custom_units,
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
    """src 맵의 scenario.chk에 UNIx 팬텀 실드를 구워 dst로 저장한다."""
    import os
    import shutil
    import tempfile

    from eudplib.bindings._rust import mpqapi

    if os.path.abspath(src_path) != os.path.abspath(dst_path):
        shutil.copyfile(src_path, dst_path)

    mpq = mpqapi.MPQ.open(dst_path)
    raw, locale = _extract_chk(mpq)
    patched = patch_chk_unix(raw)
    info = verify_chk_unix(patched)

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
    """맵 파일의 scenario.chk에서 VER 및 UNIx(4168B) 무결성을 검증한다."""
    from eudplib.bindings._rust import mpqapi

    raw, locale = _extract_chk(mpqapi.MPQ.open(path))
    info = verify_chk_unix(raw)
    info["locale"] = locale
    return info


def _install_euddraft_hook() -> None:
    """euddraft가 CHK를 저장할 때 UNIx(4168B)를 보존하고 검증한다."""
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

    if getattr(chk.savechk, "patches_unix_shield", False):
        return
    orig_savechk = chk.savechk

    def savechk_with_unix() -> bytes:
        patched = patch_chk_unix(orig_savechk())
        verify_chk_unix(patched)
        return patched

    savechk_with_unix.patches_unix_shield = True
    chk.savechk = savechk_with_unix


if __name__ != "__main__":
    _install_euddraft_hook()


if __name__ == "__main__":
    import argparse

    ap = argparse.ArgumentParser(description="scenario.chk UNIx 팬텀 실드(10000) 패처와 검증기")
    ap.add_argument("input", nargs="?", help="원본 .scx/.scm")
    ap.add_argument("output", nargs="?", help="저장할 .scx/.scm")
    ap.add_argument("--check", metavar="MAP", help="VER 및 UNIx(4168B) 전수 검증")
    args = ap.parse_args()

    if args.check:
        info = check_scx_file(args.check)
        print(
            f"OK  {args.check}: VER={info['ver']}, locale=0x{info['locale']:x}, "
            f"UNIx={info['unix_size']}B (all228 min_bt={info['min_build_time']}>=1), "
            f"CHK={info['chk_size']}B, custom_units={info['custom_units']}"
        )
        for row in info["rows"]:
            print(f"    {row}")
    elif args.input and args.output:
        info = patch_scx_file(args.input, args.output)
        print(
            f"OK  {args.output}: VER={info['ver']}, "
            f"UNIx={info['unix_size']}B (all228 min_bt={info['min_build_time']}>=1), "
            f"CHK={info['chk_size']}B, custom_units={info['custom_units']}"
        )
        for row in info["rows"]:
            print(f"    {row}")
    else:
        ap.error("input output 두 경로를 주거나 --check MAP을 써야 한다")
