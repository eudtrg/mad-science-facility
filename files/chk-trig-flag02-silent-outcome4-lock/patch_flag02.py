# -*- coding: utf-8 -*-
"""scenario.chk의 TRIG 청크 끝에 실행 플래그 0x02(무음 결과값 4 잠금) 원시 레코드 2개를 추가한다.

표준 Victory/Defeat/Draw 액션을 한 줄도 쓰지 않고 CHK TRIG 실행 플래그 오프셋 +0x940에
비트 1(0x02)만 세우면, 조건이 성립한 플레이어의 경기 결과 칸이 4로 영구 잠기고 나머지
활성 플레이어는 2(패배)로 연쇄 전환된다. All Players에 0x02를 걸면 전원 대기값 4가
모여 0-액션 무승부(5)로 전환된다.

euddraft 플러그인으로 쓸 때 (build.eds에서 [main.eps]보다 위에 둔다):
    [patch_flag02.py]

순수 0-EUD 단독 패치·검증으로 쓸 때:
    python patch_flag02.py input.scx output.scx
    python patch_flag02.py --check output.scx
"""

from __future__ import annotations

import struct

CHK_ARCHIVE_NAME = "staredit\\scenario.chk"
BW_UMS_VERSIONS = (205, 206)

TRIG_RECORD_SIZE = 2400
COND_COUNT = 16
COND_SIZE = 20
ACT_COUNT = 64
ACT_SIZE = 32
ACT_OFFSET = COND_COUNT * COND_SIZE         # 0x140 (320)
FLAGS_OFFSET = ACT_OFFSET + ACT_COUNT * ACT_SIZE  # 0x940 (2368)
EXEC_OFFSET = FLAGS_OFFSET + 4              # 0x944 (2372)
EXEC_LEN = 27                               # playerExec[0..26] + 1B pad = 28B

FLAG_SILENT_OUTCOME4 = 0x02                 # 비트 1: 무음 결과값 4 영구 잠금
FLAG_PRESERVE = 0x04                        # 비트 2: PreserveTrigger
FLAG_DISABLED = 0x08                        # 비트 3: Disabled (euddraft Stage 3 반전 상쇄용)

# 표준 조건·액션 상수
COND_DEATHS = 15
CMP_EXACTLY = 10
ACT_VICTORY = 1
ACT_DEFEAT = 2
ACT_SET_DEATHS = 45
ACT_DRAW = 56
MOD_SET_TO = 7
SET_DEATHS_FLAGS = 0x14                     # 표준 SetDeaths 액션 플래그 (20)
FORBIDDEN_OUTCOME_ACTIONS = (ACT_VICTORY, ACT_DEFEAT, ACT_DRAW)

PLAYER_P1 = 0
PLAYER_P8 = 7
PLAYER_ALL = 17

# 시연·체험용 원시 트리거 규격 (Victory/Defeat/Draw 액션 0줄)
# Trigger A: P1 단독 flag02 — Deaths(P8, Exactly, 1, 180) -> SetDeaths(P8, SetTo, 1, 181)
TRIG_A_COND_UID = 180
TRIG_A_ACK_UID = 181
TRIG_A_EXEC_PLAYERS = (PLAYER_P1,)

# Trigger B: All Players 전원 flag02 0-액션 무승부 — Deaths(P8, Exactly, 1, 182) -> SetDeaths(P8, SetTo, 1, 183)
TRIG_B_COND_UID = 182
TRIG_B_ACK_UID = 183
TRIG_B_EXEC_PLAYERS = (PLAYER_ALL,)


def pack_deaths_condition(player: int, comparison: int, amount: int, unit_id: int) -> bytes:
    """20바이트 Deaths 조건 레코드를 생성한다."""
    return struct.pack(
        "<IIIHBBBBH",
        0,           # locid
        player,      # player (0..11)
        amount,      # amount
        unit_id,     # unitid
        comparison,  # comparison (10 = Exactly)
        COND_DEATHS, # condtype (15 = Deaths)
        0,           # restype
        0,           # flags
        0,           # eudx
    )


def pack_set_deaths_action(player: int, modifier: int, amount: int, unit_id: int) -> bytes:
    """32바이트 SetDeaths 액션 레코드를 생성한다."""
    return struct.pack(
        "<IIIIIIHBBBBH",
        0,                # locid1
        0,                # strid
        0,                # wavid
        0,                # time
        player,           # player1 (0..11)
        amount,           # player2 (value)
        unit_id,          # unitid
        ACT_SET_DEATHS,   # acttype (45 = SetDeaths)
        modifier,         # amount/modifier (7 = SetTo)
        SET_DEATHS_FLAGS, # flags (20)
        0,                # pad
        0,                # eudx
    )


def build_flag02_trigger(
    cond_uid: int,
    ack_uid: int,
    exec_players: tuple[int, ...],
    eud_flip: bool = False,
) -> bytes:
    """CHK+0x940 비트 0x02가 켜진 2400바이트 원시 TRIG 레코드를 생성한다.

    순수 0-EUD 맵(eud_flip=False)은 CHK+0x940에 정확히 0x02를 기록한다.
    euddraft 하네스 맵(eud_flip=True)은 게임 시작 시 Stage 3의 트리거 플래그 반전(^= 0x08)이
    모든 TRIG 레코드에 실행되므로 0x02 | 0x08(0x0A)을 기록해 런타임 플래그가 0x02가 되게 맞춘다.
    """
    buf = bytearray(TRIG_RECORD_SIZE)
    buf[0:COND_SIZE] = pack_deaths_condition(PLAYER_P8, CMP_EXACTLY, 1, cond_uid)
    buf[ACT_OFFSET : ACT_OFFSET + ACT_SIZE] = pack_set_deaths_action(
        PLAYER_P8, MOD_SET_TO, 1, ack_uid
    )
    raw_flags = FLAG_SILENT_OUTCOME4 | (FLAG_DISABLED if eud_flip else 0)
    struct.pack_into("<I", buf, FLAGS_OFFSET, raw_flags)
    for p in exec_players:
        if not (0 <= p < EXEC_LEN):
            raise ValueError(f"playerExec 인덱스 범위 오류(0..26): {p}")
        buf[EXEC_OFFSET + p] = 1
    return bytes(buf)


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


def _has_euddraft_bootstrap(trig_body: bytes) -> bool:
    """TRIG 앞부분에 euddraft Stage 1 부트스트랩 레코드(P1..P8, flags=0x04)가 있는지 판별한다."""
    count = len(trig_body) // TRIG_RECORD_SIZE
    if count < 10:
        return False
    for p in range(8):
        rec = trig_body[p * TRIG_RECORD_SIZE : (p + 1) * TRIG_RECORD_SIZE]
        (flags,) = struct.unpack_from("<I", rec, FLAGS_OFFSET)
        exec_nz = [i for i, b in enumerate(rec[EXEC_OFFSET : EXEC_OFFSET + EXEC_LEN]) if b]
        if flags != FLAG_PRESERVE or exec_nz != [p]:
            return False
    return True


def patch_chk_trig_flag02(raw: bytes, eud_flip: bool | None = None) -> bytes:
    """scenario.chk의 최종 TRIG 청크 끝에 Trigger A(P1)와 Trigger B(All Players)를 추가한다."""
    ver_body = _last_section(raw, b"VER ")
    if len(ver_body) != 2:
        raise ValueError(f"VER 청크 길이 오류: {len(ver_body)}")
    (ver,) = struct.unpack("<H", ver_body)
    if ver not in BW_UMS_VERSIONS:
        raise ValueError(f"Brood War UMS 버전(205/206)이 아니다: VER={ver}")

    chunks, end = _scan_chunks(raw)
    trig_indices = [i for i, (_, name, _) in enumerate(chunks) if name == b"TRIG"]
    last_trig_idx = trig_indices[-1] if trig_indices else -1

    existing_trig = b""
    if last_trig_idx >= 0:
        off, _, length = chunks[last_trig_idx]
        existing_trig = raw[off + 8 : off + 8 + length]
        if len(existing_trig) % TRIG_RECORD_SIZE != 0:
            raise ValueError(
                f"TRIG 청크 길이가 {TRIG_RECORD_SIZE}B 배수가 아니다: {len(existing_trig)}B"
            )

    use_flip = _has_euddraft_bootstrap(existing_trig) if eud_flip is None else eud_flip
    trig_a = build_flag02_trigger(TRIG_A_COND_UID, TRIG_A_ACK_UID, TRIG_A_EXEC_PLAYERS, use_flip)
    trig_b = build_flag02_trigger(TRIG_B_COND_UID, TRIG_B_ACK_UID, TRIG_B_EXEC_PLAYERS, use_flip)
    tail_records = trig_a + trig_b

    parts: list[bytes] = []
    for idx, (off, name, length) in enumerate(chunks):
        if idx == last_trig_idx:
            new_body = existing_trig + tail_records
            parts.append(b"TRIG" + struct.pack("<I", len(new_body)) + new_body)
        else:
            parts.append(raw[off : off + 8 + length])

    if last_trig_idx < 0:
        parts.append(b"TRIG" + struct.pack("<I", len(tail_records)) + tail_records)
    if end < len(raw):
        parts.append(raw[end:])
    return b"".join(parts)


def _verify_single_record(
    rec: bytes,
    label: str,
    expected_cond_uid: int,
    expected_ack_uid: int,
    expected_exec: tuple[int, ...],
    eud_flip: bool,
) -> str:
    """단일 2400B TRIG 레코드의 조건, 액션(승패 액션 0줄), +0x940 플래그, 실행 주체를 검증한다."""
    if len(rec) != TRIG_RECORD_SIZE:
        raise ValueError(f"{label} 레코드 길이 오류: {len(rec)}B != {TRIG_RECORD_SIZE}B")

    c0 = struct.unpack_from("<IIIHBBBBH", rec, 0)
    expected_c0 = (0, PLAYER_P8, 1, expected_cond_uid, CMP_EXACTLY, COND_DEATHS, 0, 0, 0)
    if c0 != expected_c0:
        raise ValueError(f"{label} 조건 0 불일치: {c0} != {expected_c0}")
    for ci in range(1, COND_COUNT):
        ctype = rec[ci * COND_SIZE + 15]
        if ctype != 0:
            raise ValueError(f"{label} 조건 {ci}가 비어 있지 않다 (condtype={ctype})")

    a0 = struct.unpack_from("<IIIIIIHBBBBH", rec, ACT_OFFSET)
    expected_a0 = (
        0, 0, 0, 0, PLAYER_P8, 1, expected_ack_uid,
        ACT_SET_DEATHS, MOD_SET_TO, SET_DEATHS_FLAGS, 0, 0,
    )
    if a0 != expected_a0:
        raise ValueError(f"{label} 액션 0 불일치: {a0} != {expected_a0}")

    for ai in range(ACT_COUNT):
        acttype = rec[ACT_OFFSET + ai * ACT_SIZE + 26]
        if acttype in FORBIDDEN_OUTCOME_ACTIONS:
            raise ValueError(f"{label} 액션 {ai}에 금지된 승패 액션({acttype})이 포함됐다")
        if ai >= 1 and acttype != 0:
            raise ValueError(f"{label} 액션 {ai}가 비어 있지 않다 (acttype={acttype})")

    (raw_flags,) = struct.unpack_from("<I", rec, FLAGS_OFFSET)
    expected_raw = FLAG_SILENT_OUTCOME4 | (FLAG_DISABLED if eud_flip else 0)
    if raw_flags != expected_raw:
        raise ValueError(
            f"{label} CHK+0x940 불일치: raw=0x{raw_flags:02X}, expected=0x{expected_raw:02X}"
        )
    runtime_flags = raw_flags ^ (FLAG_DISABLED if eud_flip else 0)
    if runtime_flags != FLAG_SILENT_OUTCOME4:
        raise ValueError(f"{label} 런타임 플래그 불일치: 0x{runtime_flags:02X} != 0x02")

    exec_nz = tuple(i for i, b in enumerate(rec[EXEC_OFFSET : EXEC_OFFSET + EXEC_LEN]) if b)
    if exec_nz != expected_exec:
        raise ValueError(f"{label} playerExec 불일치: {exec_nz} != {expected_exec}")

    return (
        f"{label}: exec={list(exec_nz)}, CHK+0x940=0x{raw_flags:02X} "
        f"(runtime=0x{runtime_flags:02X}), cond=Deaths(P8,==1,{expected_cond_uid}), "
        f"act=SetDeaths(P8,SetTo,1,{expected_ack_uid}), outcome_acts=0"
    )


def verify_chk_trig_flag02(raw: bytes) -> dict[str, object]:
    """CHK의 VER(205/206)과 TRIG 끝 2개 flag02 원시 레코드 무결성을 검증한다."""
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

    trig = _last_section(raw, b"TRIG")
    if len(trig) % TRIG_RECORD_SIZE != 0:
        raise ValueError(f"TRIG 청크 길이 오류: {len(trig)}B ({TRIG_RECORD_SIZE}B 배수 아님)")
    trig_count = len(trig) // TRIG_RECORD_SIZE
    if trig_count < 2:
        raise ValueError(f"TRIG 레코드가 2개 미만이다: {trig_count}")

    eud_flip = _has_euddraft_bootstrap(trig)
    rec_a = trig[(trig_count - 2) * TRIG_RECORD_SIZE : (trig_count - 1) * TRIG_RECORD_SIZE]
    rec_b = trig[(trig_count - 1) * TRIG_RECORD_SIZE : trig_count * TRIG_RECORD_SIZE]

    row_a = _verify_single_record(
        rec_a, "TriggerA(P1)", TRIG_A_COND_UID, TRIG_A_ACK_UID, TRIG_A_EXEC_PLAYERS, eud_flip
    )
    row_b = _verify_single_record(
        rec_b, "TriggerB(AllPlayers)", TRIG_B_COND_UID, TRIG_B_ACK_UID, TRIG_B_EXEC_PLAYERS, eud_flip
    )

    return {
        "ver": ver,
        "chk_size": len(raw),
        "trig_size": len(trig),
        "trig_count": trig_count,
        "eud_flip": eud_flip,
        "rows": [row_a, row_b],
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
    """src 맵의 scenario.chk TRIG 끝에 flag02 원시 레코드 2개를 구워 dst로 저장한다."""
    import os
    import shutil
    import tempfile

    from eudplib.bindings._rust import mpqapi

    if os.path.abspath(src_path) != os.path.abspath(dst_path):
        shutil.copyfile(src_path, dst_path)

    mpq = mpqapi.MPQ.open(dst_path)
    raw, locale = _extract_chk(mpq)
    patched = patch_chk_trig_flag02(raw)
    info = verify_chk_trig_flag02(patched)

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
    """맵 파일의 scenario.chk TRIG 끝 flag02 원시 레코드 2개의 무결성을 검증한다."""
    from eudplib.bindings._rust import mpqapi

    raw, locale = _extract_chk(mpqapi.MPQ.open(path))
    info = verify_chk_trig_flag02(raw)
    info["locale"] = locale
    return info


def _install_euddraft_hook() -> None:
    """euddraft가 CHK를 저장할 때 TRIG 끝에 flag02 원시 레코드 2개를 추가하고 검증한다."""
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

    if getattr(chk.savechk, "patches_flag02", False):
        return
    orig_savechk = chk.savechk

    def savechk_with_flag02() -> bytes:
        patched = patch_chk_trig_flag02(orig_savechk())
        verify_chk_trig_flag02(patched)
        return patched

    savechk_with_flag02.patches_flag02 = True
    chk.savechk = savechk_with_flag02


if __name__ != "__main__":
    _install_euddraft_hook()


if __name__ == "__main__":
    import argparse

    ap = argparse.ArgumentParser(description="scenario.chk TRIG flag02 패처와 검증기")
    ap.add_argument("input", nargs="?", help="원본 .scx/.scm")
    ap.add_argument("output", nargs="?", help="저장할 .scx/.scm")
    ap.add_argument("--check", metavar="MAP", help="VER 및 TRIG 끝 flag02 원시 레코드 2개 검증")
    args = ap.parse_args()

    if args.check:
        info = check_scx_file(args.check)
        print(
            f"OK  {args.check}: VER={info['ver']}, locale=0x{info['locale']:x}, "
            f"TRIG={info['trig_count']} recs ({info['trig_size']}B), "
            f"eud_flip={info['eud_flip']}, CHK={info['chk_size']}B"
        )
        for row in info["rows"]:
            print(f"    {row}")
    elif args.input and args.output:
        info = patch_scx_file(args.input, args.output)
        print(
            f"OK  {args.output}: VER={info['ver']}, "
            f"TRIG={info['trig_count']} recs ({info['trig_size']}B), "
            f"eud_flip={info['eud_flip']}, CHK={info['chk_size']}B"
        )
        for row in info["rows"]:
            print(f"    {row}")
    else:
        ap.error("input output 두 경로를 주거나 --check MAP을 써야 한다")
