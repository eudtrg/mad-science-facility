# 클릭에 안 잡히고 부대 키로만 움직이는 유닛

## 영상 설명
- 왼쪽은 원판 마린과 질럿 여섯 기 벽, 오른쪽은 이 기법으로 만든 마린과 질럿 벽이다. 왼쪽 마린은 벽에 막혀 돌아가고, 오른쪽 마린은 벽을 곧장 뚫고 지나간다. 드래그 상자에는 왼쪽 유닛만 잡힌다.
- 오른쪽 마린 세 기는 마우스 드래그로 한 기도 안 잡히지만, 숫자 키 `1`을 누르면 셋 다 선택되어 이동 명령대로 걸어간다.
- 같은 프레임에 질럿 네 기를 섞어 만든다. 왼쪽 둘(원판)만 드래그에 잡히고 오른쪽 둘은 안 잡힌다.

## 개념
```
 ① 생성 순간 보조 유닛 비트 ── CreateUnit 직전에 그 종류의 특성 플래그 0x10을 켜고 바로 되돌린다
        │                      엔진이 포탑처럼 보고 위치 검색 목록에 넣지 않는다
        ▼ 그 뒤로 계속
 ② 목록 밖 유닛     ── 클릭·드래그·유닛 충돌·로케이션 트리거는 이 목록만 보므로 그 유닛을 못 찾는다
        │
        ▼ 조종하려면
 ③ 부대지정 태그    ── 부대지정 칸에 태그를 쓰면 숫자 키가 목록을 거치지 않고 바로 선택한다
 ④ 유닛 수 보정     ── 만들 때 안 더해진 유닛 수·보급이 죽을 때는 빠지므로 미리 더해 둔다
```

### ① 생성 순간 보조 유닛 비트 — 위치 검색 목록에 안 들어가게 만든다
→ 개념 카드: [유닛 상태와 특성 플래그](concepts/unit-flags.md)

유닛을 만들고 화면에 올리는 단계에서, 엔진은 그 종류의 [Units.dat - Advanced Flags](reference.md#eud-664080)에 보조 유닛 비트 `0x10`이 있으면 탱크 포탑처럼 본체에 딸린 부속으로 보고 위치 검색 목록 등록을 건너뛴다.
- 같은 틱에 `0x10`을 원래 값으로 되돌려도, 그 뒤 이동 갱신과 제거 처리가 등록 번호가 유효한지부터 보고 바로 돌아간다. 그 유닛은 끝까지 목록 밖에 남는다.
- 비트는 이미 되돌렸으므로 이어서 만드는 같은 종류 유닛은 평소처럼 등록되고, 선택되고, 충돌한다.
- [First Empty Unit](reference.md#eud-628438)을 `CreateUnit` 직전에 읽어 새 유닛 주소를 얻고, 생성 뒤 값이 그대로면 실패로 본다.

```eps
function spawnUnselectableNoCollide(uid, owner, loc) {
    if (owner >= 8 || isSafeSpawnTarget(uid) == 0) return 0; // 원판 포탑·건물 거부
    const addr = 0x664080 + uid * 4;  // 전역 Units.dat Advanced Flags 표의 그 종류 칸
    const prev = dwread(addr);
    const u = dwread(0x628438);       // First Empty Unit: 새 유닛 주소
    dwwrite(addr, prev | 0x10);       // 보조 유닛 비트 켜기
    CreateUnit(1, uid, loc, owner);
    dwwrite(addr, prev);              // 같은 틱에 원래 4바이트로
    if (dwread(0x628438) == u) return 0;
    return u;
}
```

### ② 목록 밖 유닛 — 클릭·드래그·충돌에서 빠진다
→ 개념 카드: [유닛 연결 목록과 빈 목록](concepts/unit-lists.md)

마우스 클릭, 드래그 상자 선택, 지상 유닛 충돌과 밀어내기 계산은 모두 위치 검색 목록에 있는 유닛만 찾는다.
- 그래서 이 유닛은 클릭과 드래그에 전혀 안 잡히고, 다른 유닛(원판이든 같은 방식이든)의 길을 막지 않는다. 은폐나 투명이 아니라 화면에는 그대로 보인다.
- 지형 보행 검사는 그대로라 언덕이나 물은 못 지나간다.
- 충돌은 한쪽으로만 빠진다. 이 유닛이 목록에 등록된 원판 유닛 벽을 향해 걸어가면 원판 유닛 쪽 충돌은 그대로 판정된다.

### ③ 부대지정 태그 — 숫자 키로 불러 명령한다
숫자 키 부대 호출은 위치 검색 목록을 거치지 않는다. 부대지정 칸의 태그를 바로 유닛 주소로 풀고, 소유자·숨김 여부·여러 기 선택 가능 여부만 본 뒤 선택 배열([Player 1 Selection Group](reference.md#eud-6284e8))에 싣는다.
- 태그는 `(유닛 칸 번호 + 1) + 세대 번호 × 0x800`이다. 세대 번호는 그 칸의 [Uniqueness Identifier](reference.md#cunit-a5)다.
- P1의 1번 부대는 전역 [Hotkeyed Unit](reference.md#game-d70) 표 안의 고정 칸 `0x57FE90`부터 4바이트씩 12칸이다.
- 부대지정 표는 모든 플레이어가 같이 맞추는 동기 영역이다. 모든 컴퓨터에서 같은 유닛이 선택되고, 우클릭 이동·공격 명령도 그대로 실행된다. 싱글, 멀티, 리플레이에서 똑같이 돈다.

```eps
function assignToHotkeyGroup1(slotIdx, u) {
    if (slotIdx >= 12 || u < CUNIT_BASE || u >= CUNIT_END) return 0;
    if (bread(u + 0x4D) == 0 || dwread(u + 0x08) == 0 || bread(u + 0x4C) != 0) return 0;
    const idx = (u - CUNIT_BASE) / CUNIT_STRIDE;     // 유닛 칸 번호
    const tag = (idx + 1) + bread(u + 0xA5) * 0x800; // Uniqueness Identifier를 위 비트로
    dwwrite(0x57FE90 + slotIdx * 4, tag);            // 전역 Hotkeyed Unit 표의 P1 1번 부대 칸
    return tag;
}
```

### ④ 유닛 수 보정 — 죽을 때 빠질 몫을 미리 더한다
`0x10`을 켠 채 만든 유닛은 만들 때 유닛 수와 보급에 더해지지 않는다. 그런데 비트를 되돌린 뒤 죽거나 지워질 때는 평소처럼 빠진다.
- 빠지는 칸: 종류별 [All Unit Counts Table](reference.md#game-3234)·[Completed Unit Counts Table](reference.md#game-5cf4), 플레이어별 [Current Unit Count (Incl. Incomplete)](reference.md#game-2cf4)·[Current Unit Count (Completed)](reference.md#game-2d24)는 한 기당 `1`씩 빠진다.
- 소비 보급량은 그 종류의 [Units.dat - Supply Used](reference.md#eud-663ce8) 값만큼 그 종족 칸([Zerg Control Used](reference.md#game-3084), [Terran Supply Used](reference.md#game-3114), [Protoss Psi Used](reference.md#game-31a4))에서 빠진다. 파이어뱃 두 기를 지우면 유닛 수는 `2`, 보급 칸은 `4` 줄어든다.
- 만든 직후 같은 양을 미리 더해 두면 죽을 때 정확히 0으로 돌아온다. 플레이어별 전체 수는 그 종류의 [Units.dat - Group Flags](reference.md#eud-6637a0)에 `0x08`이 있을 때만, 보급은 그룹 플래그의 종족 비트(`0x01` 저그, `0x02` 테란, `0x04` 프로토스)에 맞는 칸에 더한다.

## 주의 사항
- **특성 플래그는 모든 플레이어의 그 종류 전체가 같이 쓴다.** `CreateUnit` 바로 뒤 같은 틱에 원래 4바이트로 되돌린다. 원판부터 `0x10`이 있는 포탑과, 타일을 차지하고 여러 기 선택이 안 되는 건물은 대상에서 뺀다.
- **보정하지 않으면 유닛 수가 0 밑으로 내려간다.** 두 기가 죽으면 종류별 전체 수와 플레이어 전체 수가 언더플로하고, 완성 수는 원래 있던 원판 유닛 몫까지 깎는다. `Command` 조건이나 보급을 쓰는 맵에서는 만든 직후 보정한다.
- **로케이션 트리거와 적의 자동 표적에도 안 잡힌다.** `Bring`, `Order`, `KillUnitAt`, `RemoveUnitAt`처럼 위치로 찾는 트리거는 이 유닛을 못 본다. 지우거나 명령할 때는 위치를 안 쓰는 `KillUnit`, `RemoveUnit`이나 유닛 주소 직접 제어를 쓴다.
- **부대 키로 부를 수 있는 것은 여러 기 선택이 되는 유닛뿐이다.** 호출할 때 소유자·숨김·복수 선택 가능 여부를 다시 보므로, 다른 플레이어 유닛이나 숨은 유닛은 태그를 써도 선택되지 않는다.
