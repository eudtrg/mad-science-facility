# -*- coding: utf-8 -*-
"""scenario.chk의 UNIT 청크(36B 레코드)에 교차 소유 나이더스 커널 3쌍(6기)을 굽는다.

순수 0-EUD CHK 기법으로, 서로 다른 소유자(P1-P3 적군, P1-P12 중립 무적, P1-P12 중립)의
나이더스 커널(uid 134)을 relation_serial(+0x20) 1:1 상호 대칭으로 연결한다.

euddraft 플러그인으로 쓸 때 (build.eds에서 [main.eps]보다 위에 둔다):
    [patch_nydus.py]

따로 쓸 때:
    python patch_nydus.py input.scx output.scx
    python patch_nydus.py --check output.scx
"""

from __future__ import annotations

import struct

CHK_ARCHIVE_NAME = "staredit\\scenario.chk"

UNIT_RECORD_FMT = "<IHHHHHHBBBBIHHII"
UNIT_RECORD_SIZE = 36
assert struct.calcsize(UNIT_RECORD_FMT) == UNIT_RECORD_SIZE

BW_UMS_VERSIONS = (205, 206)
UID_NYDUS = 0x0086          # 134: Zerg Nydus Canal (2x2, 비점막 맨땅 배치 가능)
REL_FLAG_NYDUS = 0x0200     # 편집기 정합용 나이더스 링크 플래그
STATE_INVINCIBLE = 0x0010   # CHK UNIT state_flags 비트 4 (Invincible)
MAP_MARGIN_PX = 64

# 3구역 1화면 1개념 배치 (64x64 맵 = 2048x2048px, 중심 X=1024 기준 좌 896 / 우 1152, 간격 256px)
# 2x2 건물 중심은 32px 타일 격자(tile*32 + 32)에 정렬한다.
NYDUS_RECORDS: tuple[dict[str, int | str | bool], ...] = (
    # Pair A (Act 1 + Sandbox, y=512): P1(0) <-> P3(2) 적군 양방향 웜홀
    {
        "label": "A_L_P1",
        "serial": 0x00010001,
        "x": 896,
        "y": 512,
        "owner": 0,
        "invincible": False,
        "relation_serial": 0x00010002,
    },
    {
        "label": "A_R_P3",
        "serial": 0x00010002,
        "x": 1152,
        "y": 512,
        "owner": 2,
        "invincible": False,
        "relation_serial": 0x00010001,
    },
    # Pair B (Act 2, y=1024): P1(0) <-> P12(11, Invincible) 일방 탈출 + 무적 관통 동반 폭파
    {
        "label": "B_L_P1",
        "serial": 0x00010003,
        "x": 896,
        "y": 1024,
        "owner": 0,
        "invincible": False,
        "relation_serial": 0x00010004,
    },
    {
        "label": "B_R_P12_INV",
        "serial": 0x00010004,
        "x": 1152,
        "y": 1024,
        "owner": 11,
        "invincible": True,
        "relation_serial": 0x00010003,
    },
    # Pair C (Act 3, y=1536): P1(0) <-> P12(11) 소형 로케이션 GiveUnits 원격 동반 탈취
    {
        "label": "C_L_P1",
        "serial": 0x00010005,
        "x": 896,
        "y": 1536,
        "owner": 0,
        "invincible": False,
        "relation_serial": 0x00010006,
    },
    {
        "label": "C_R_P12",
        "serial": 0x00010006,
        "x": 1152,
        "y": 1536,
        "owner": 11,
        "invincible": False,
        "relation_serial": 0x00010005,
    },
)


def pack_nydus_record(spec: dict[str, int | str | bool]) -> bytes:
    """나이더스 커널 명세를 36바이트 CHK UNIT 레코드로 직렬화한다."""
    inv = STATE_INVINCIBLE if spec["invincible"] else 0x0000
    return struct.pack(
        UNIT_RECORD_FMT,
        int(spec["serial"]),           # +0x00 serial
        int(spec["x"]),                # +0x04 x
        int(spec["y"]),                # +0x06 y
        UID_NYDUS,                     # +0x08 uid = 134 (0x0086)
        REL_FLAG_NYDUS,                # +0x0A relation_flags = 0x0200
        inv,                           # +0x0C valid_state_flags
        0x0000,                        # +0x0E valid_prop_flags
        int(spec["owner"]),            # +0x10 owner (0=P1, 2=P3, 11=P12)
        100,                           # +0x11 hp_pct
        100,                           # +0x12 sh_pct
        100,                           # +0x13 en_pct
        0,                             # +0x14 resource
        0,                             # +0x18 hangar
        inv,                           # +0x1A state_flags
        0,                             # +0x1C unused
        int(spec["relation_serial"]),  # +0x20 relation_serial
    )


def unpack_unit_record(buf: bytes, offset: int) -> dict[str, int]:
    """36바이트 CHK UNIT 레코드를 필드로 해석한다."""
    fields = struct.unpack_from(UNIT_RECORD_FMT, buf, offset)
    return {
        "serial": fields[0],
        "x": fields[1],
        "y": fields[2],
        "uid": fields[3],
        "relation_flags": fields[4],
        "valid_state_flags": fields[5],
        "valid_prop_flags": fields[6],
        "owner": fields[7],
        "hp_pct": fields[8],
        "sh_pct": fields[9],
        "en_pct": fields[10],
        "resource": fields[11],
        "hangar": fields[12],
        "state_flags": fields[13],
        "unused": fields[14],
        "relation_serial": fields[15],
    }


def validate_specs(
    specs: tuple[dict[str, int | str | bool], ...],
    map_w_px: int,
    map_h_px: int,
) -> None:
    """2x2 타일 정렬, 맵 경계 여백, 시리얼 고유성, 1:1 대칭 링크, 겹침 부재를 검증한다."""
    by_serial: dict[int, dict[str, int | str | bool]] = {}
    for sp in specs:
        serial = int(sp["serial"])
        x = int(sp["x"])
        y = int(sp["y"])
        owner = int(sp["owner"])
        rel = int(sp["relation_serial"])

        if serial == 0 or serial in by_serial:
            raise ValueError(f"시리얼 오류 또는 중복: 0x{serial:x}")
        if x % 32 != 0 or y % 32 != 0:
            raise ValueError(f"2x2 타일 격자 미정렬(x%32==0, y%32==0 필요): ({x}, {y})")
        if not (MAP_MARGIN_PX <= x <= map_w_px - MAP_MARGIN_PX):
            raise ValueError(f"X 경계 여백(>=64px) 부족: x={x}, mapW={map_w_px}")
        if not (MAP_MARGIN_PX <= y <= map_h_px - MAP_MARGIN_PX):
            raise ValueError(f"Y 경계 여백(>=64px) 부족: y={y}, mapH={map_h_px}")
        if not (0 <= owner <= 11):
            raise ValueError(f"소유자 범위 오류(0..11): {owner}")
        if rel == 0 or rel == serial:
            raise ValueError(f"relation_serial 오류: serial=0x{serial:x}, rel=0x{rel:x}")
        by_serial[serial] = sp

    for serial, sp in by_serial.items():
        rel = int(sp["relation_serial"])
        if rel not in by_serial:
            raise ValueError(f"상대 시리얼 누락: 0x{serial:x} -> 0x{rel:x}")
        partner = by_serial[rel]
        if int(partner["relation_serial"]) != serial:
            raise ValueError(f"1:1 상호 대칭 링크 위반: 0x{serial:x} <-> 0x{rel:x}")

    items = list(specs)
    for i in range(len(items)):
        for j in range(i + 1, len(items)):
            dx = abs(int(items[i]["x"]) - int(items[j]["x"]))
            dy = abs(int(items[i]["y"]) - int(items[j]["y"]))
            if dx < 64 and dy < 64:
                raise ValueError(f"나이더스 2x2 발자국 겹침: {items[i]['label']} vs {items[j]['label']}")


def _scan_chunks(raw: bytes) -> tuple[list[tuple[int, bytes, int]], int]:
    """앞에서부터 CHK 청크 목록과 끝 오프셋을 반환한다."""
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


def _read_ver_and_dim(raw: bytes) -> tuple[int, int, int]:
    ver_body = _last_section(raw, b"VER ")
    if len(ver_body) != 2:
        raise ValueError(f"VER 청크 길이 오류: {len(ver_body)}")
    (ver,) = struct.unpack("<H", ver_body)
    if ver not in BW_UMS_VERSIONS:
        raise ValueError(f"Brood War UMS 버전(205/206)이 아니다: VER={ver}")

    dim_body = _last_section(raw, b"DIM ")
    if len(dim_body) != 4:
        raise ValueError(f"DIM 청크 길이 오류: {len(dim_body)}")
    w_tiles, h_tiles = struct.unpack("<HH", dim_body)
    return ver, w_tiles * 32, h_tiles * 32


def patch_chk_nydus(
    raw: bytes,
    specs: tuple[dict[str, int | str | bool], ...] = NYDUS_RECORDS,
) -> bytes:
    """scenario.chk의 UNIT 청크에 교차 소유 나이더스 3쌍(6기)을 멱등하게 기록한다."""
    _, map_w_px, map_h_px = _read_ver_and_dim(raw)
    validate_specs(specs, map_w_px, map_h_px)

    managed_serials = {int(sp["serial"]) for sp in specs}
    packed_nydus = b"".join(pack_nydus_record(sp) for sp in specs)

    chunks, end = _scan_chunks(raw)
    unit_indices = [i for i, (_, name, _) in enumerate(chunks) if name == b"UNIT"]
    last_unit_idx = unit_indices[-1] if unit_indices else -1

    parts: list[bytes] = []
    for idx, (off, name, length) in enumerate(chunks):
        if name != b"UNIT":
            parts.append(raw[off : off + 8 + length])
            continue
        body = raw[off + 8 : off + 8 + length]
        if len(body) % UNIT_RECORD_SIZE != 0:
            raise ValueError(f"UNIT 청크 길이가 36B 배수가 아니다: {len(body)}B")
        kept: list[bytes] = []
        for rec_off in range(0, len(body), UNIT_RECORD_SIZE):
            (serial,) = struct.unpack_from("<I", body, rec_off)
            if serial not in managed_serials:
                kept.append(body[rec_off : rec_off + UNIT_RECORD_SIZE])
        if idx == last_unit_idx:
            kept.append(packed_nydus)
        new_body = b"".join(kept)
        parts.append(b"UNIT" + struct.pack("<I", len(new_body)) + new_body)

    if last_unit_idx < 0:
        parts.append(b"UNIT" + struct.pack("<I", len(packed_nydus)) + packed_nydus)
    if end < len(raw):
        parts.append(raw[end:])
    return b"".join(parts)


def verify_chk_nydus(
    raw: bytes,
    specs: tuple[dict[str, int | str | bool], ...] = NYDUS_RECORDS,
) -> dict[str, object]:
    """CHK의 VER, DIM, UNIT 36B 레코드 및 3쌍 6기 나이더스 무결성을 검증한다."""
    chunks, end = _scan_chunks(raw)
    if not chunks:
        raise ValueError("CHK에 유효한 청크가 없다")
    if end < len(raw) and (len(raw) - end) < 8:
        raise ValueError(f"CHK가 {end}B에서 비정상 절단됐다 (전체 {len(raw)}B)")

    ver, map_w_px, map_h_px = _read_ver_and_dim(raw)
    validate_specs(specs, map_w_px, map_h_px)

    unit_bodies = [raw[off + 8 : off + 8 + length] for off, n, length in chunks if n == b"UNIT"]
    if not unit_bodies:
        raise ValueError("CHK에 UNIT 청크가 없다")

    all_records: list[dict[str, int]] = []
    seen_serials: set[int] = set()
    for body in unit_bodies:
        if len(body) % UNIT_RECORD_SIZE != 0:
            raise ValueError(f"UNIT 청크 길이 오류: {len(body)}B")
        for rec_off in range(0, len(body), UNIT_RECORD_SIZE):
            rec = unpack_unit_record(body, rec_off)
            if rec["serial"] in seen_serials:
                raise ValueError(f"UNIT 청크 중복 serial 감지: 0x{rec['serial']:x}")
            seen_serials.add(rec["serial"])
            all_records.append(rec)

    by_serial = {r["serial"]: r for r in all_records}
    rows: list[str] = []
    for sp in specs:
        serial = int(sp["serial"])
        if serial not in by_serial:
            raise ValueError(f"나이더스 레코드 누락: {sp['label']} (0x{serial:x})")
        rec = by_serial[serial]
        exp_inv = STATE_INVINCIBLE if sp["invincible"] else 0x0000
        checks = {
            "x": int(sp["x"]),
            "y": int(sp["y"]),
            "uid": UID_NYDUS,
            "relation_flags": REL_FLAG_NYDUS,
            "valid_state_flags": exp_inv,
            "owner": int(sp["owner"]),
            "hp_pct": 100,
            "state_flags": exp_inv,
            "relation_serial": int(sp["relation_serial"]),
        }
        for k, exp_v in checks.items():
            if rec[k] != exp_v:
                raise ValueError(f"{sp['label']} {k} 불일치: got={rec[k]}, expected={exp_v}")
        rows.append(
            f"{sp['label']}: serial=0x{serial:x} -> rel=0x{rec['relation_serial']:x} "
            f"pos=({rec['x']},{rec['y']}) P{rec['owner'] + 1} state=0x{rec['state_flags']:04x}"
        )

    return {
        "ver": ver,
        "chk_size": len(raw),
        "unit_total": len(all_records),
        "nydus_count": len(specs),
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
    """src 맵의 scenario.chk에 교차 소유 나이더스 3쌍을 구워 dst로 저장한다."""
    import os
    import shutil
    import tempfile

    from eudplib.bindings._rust import mpqapi

    if os.path.abspath(src_path) != os.path.abspath(dst_path):
        shutil.copyfile(src_path, dst_path)

    mpq = mpqapi.MPQ.open(dst_path)
    raw, locale = _extract_chk(mpq)
    patched = patch_chk_nydus(raw)
    info = verify_chk_nydus(patched)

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
    """맵 파일의 scenario.chk에서 교차 소유 나이더스 3쌍 바이트 무결성을 확인한다."""
    from eudplib.bindings._rust import mpqapi

    raw, locale = _extract_chk(mpqapi.MPQ.open(path))
    info = verify_chk_nydus(raw)
    info["locale"] = locale
    return info


def _install_euddraft_hook() -> None:
    """euddraft가 CHK를 저장할 때 UNIT 청크 교차 소유 나이더스 3쌍을 굽고 검증한다."""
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

    if getattr(chk.savechk, "patches_nydus", False):
        return
    orig_savechk = chk.savechk

    def savechk_with_nydus() -> bytes:
        patched = patch_chk_nydus(orig_savechk())
        verify_chk_nydus(patched)
        return patched

    savechk_with_nydus.patches_nydus = True
    chk.savechk = savechk_with_nydus


if __name__ != "__main__":
    _install_euddraft_hook()


if __name__ == "__main__":
    import argparse

    ap = argparse.ArgumentParser(description="scenario.chk UNIT 교차 소유 나이더스 커널 3쌍 패처와 검증기")
    ap.add_argument("input", nargs="?", help="원본 .scx/.scm")
    ap.add_argument("output", nargs="?", help="저장할 .scx/.scm")
    ap.add_argument("--check", metavar="MAP", help="UNIT 청크 3쌍 6기 나이더스 레코드 무결성 검증")
    args = ap.parse_args()

    if args.check:
        info = check_scx_file(args.check)
        print(
            f"OK  {args.check}: VER={info['ver']}, locale=0x{info['locale']:x}, "
            f"UNIT={info['unit_total']} ({info['nydus_count']} nydus), CHK={info['chk_size']}B"
        )
        for row in info["rows"]:
            print(f"    {row}")
    elif args.input and args.output:
        info = patch_scx_file(args.input, args.output)
        print(
            f"OK  {args.output}: VER={info['ver']}, "
            f"UNIT={info['unit_total']} ({info['nydus_count']} nydus), CHK={info['chk_size']}B"
        )
        for row in info["rows"]:
            print(f"    {row}")
    else:
        ap.error("input output 두 경로를 주거나 --check MAP을 써야 한다")
