# 11기를 한꺼번에 지지고 빼앗는 중계 유닛

## 영상 설명
- 화면의 히드라리스크 8기, 적 벙커 안의 마린 1기, 2,400픽셀 넘게 떨어진 미탐색 검은 안개 속 마린 2기, 모두 11기가 동시에 이레디에이트를 맞는다. 0번 칸 하나만 비우자 그 히드라리스크만 피해가 멈춘다.
- 중계 유닛을 클릭해도 멀쩡하고, 중계 유닛 하나에 `GiveUnits`를 한 번 걸자 적 건물 3채, 무적 처리한 울트라리스크·아콘·배틀크루저 각 1기, 전투 유닛 5기, 모두 11기가 한 틱에 P1으로 넘어온다. 중계 유닛을 부숴도 11기는 모두 살아 있다.
- 벙커의 첫 승객 칸을 0으로 지운 뒤 벙커를 부수면 안에 있던 마린이 살아남는다. 디펜시브 매트릭스가 걸린 마린의 매트릭스 타이머도 0으로 지운다.

## 개념
```
 중계 유닛 T (수송 공간 21)
   Loaded Unit Index 1~10  (+0xB0~+0xC3)  늘 0 → 건너뜀
   공용 칸 11개            (+0xC4~+0xD9)  → 승객 핸들 11개로 읽힘   ← ② 매 틱 원하는 유닛을 씀
        │
        │ 승객 목록을 도는 원판 처리가 그대로 11기를 돈다
        ├─▶ ③ 원격 이레디에이트  S(탑승 비트 + Connected Unit = T) → 거리 검사 없이 11기 피해
        ├─▶ ④ GiveUnits(T)      → 건물·무적 거르기 없이 11기 소유 이전
        │      (상태창 그림·수송선 사망 처리는 8칸까지만 → 클릭·파괴해도 안전)
        │
 ⑤ 2바이트 0 쓰기 ── 승객 해제 루프가 못 찾은 끝 자리에 0을 쓴다
```

### ① 수송 공간 21 — 일반 칸 11개가 승객 목록이 된다
→ 개념 카드: [탑승 칸과 보조 유닛](concepts/transport-and-subunits.md)

승객 목록을 도는 처리는 [Loaded Unit Index 1](reference.md#cunit-b0)부터 [Units.dat - Transport Space Provided](reference.md#eud-660988) 칸 수만큼 2바이트 핸들을 읽고, 값이 `0`인 칸은 조용히 건너뛴다.
- 수송선이 아닌 유닛은 승객 칸 0~9(`+0xB0`~`+0xC3`)가 늘 `0`이다. 여기에 수송 공간 `21`을 주면 처리가 그 뒤 10~20번 칸까지 읽는다.
- 그 11칸이 [Building - Addon Building Type](reference.md#cunit-c4)부터 [Carrier/Reaver - In Hangar Count](reference.md#cunit-c8), [Scarab/Interceptor - In Hangar](reference.md#cunit-cc), [Resource - Resource Count](reference.md#cunit-d0), [Silo - Ready](reference.md#cunit-d4), [Resource - Resource Group](reference.md#cunit-d8)까지 22바이트다. 유닛 종류마다 뜻이 다른 공용 칸이라 중계 유닛(시빌리언 `15`)에서는 아무도 쓰지 않는다.
- 진짜로 태우거나 유닛을 다시 만들지 않는다. 칸 값만 바꿔 매 틱 다른 유닛을 묶는다.

### ② 칸에 핸들 쓰기 — 같은 틱에 종류를 잠깐 바꿔서 쓴다
→ 개념 카드: [유닛 종류 잠시 바꾸기](concepts/type-swap.md)

칸에 넣는 값은 유닛 핸들이다: `(유닛 칸 번호 + 1) | (([Uniqueness Identifier](reference.md#cunit-a5) & 0x1F) << 11)`, 유닛 한도 1,700 기준이다. `0`을 쓰면 그 칸은 바로 풀린다. 이 공용 칸은 같은 틱 안에서 [Unit Type](reference.md#cunit-64)을 그 칸을 정수로 쓰는 종류(건물 `109`, 일꾼 `7`, 해처리 `131`, 자원 `176`)로 잠깐 바꿔 두면 포인터 검사 없이 원시 정수를 쓸 수 있다.

```eps
var gateUid = UID_DEPOT;
if (slotIdx <= 3)      gateUid = UID_DEPOT;    // +0xC4..+0xCB  보급고(109)
else if (slotIdx <= 5) gateUid = UID_SCV;      // +0xCC..+0xCF  SCV(7)
else if (slotIdx <= 9) gateUid = UID_HATCHERY; // +0xD0..+0xD7  해처리(131)
else                   gateUid = UID_MINERAL;  // +0xD8..+0xD9  미네랄(176)
const origUid = wread(relayT + 0x64);
wwrite(relayT + 0x64, gateUid);                // Unit Type 잠깐 바꾸기
wwrite(relayT + 0xC4 + slotIdx * 2, handle);   // 핸들 쓰기
wwrite(relayT + 0x64, origUid);                // 같은 틱에 되돌리기
```

- 중계 유닛 자신이나 수송 공간이 0보다 큰 유닛(수송선·다른 중계 유닛)은 넣지 않는다. `KillUnitAt`·`RemoveUnitAt`·`SetInvincibility`·`MoveLocation`이 승객까지 거듭 따라가다 끝없이 돌아 스택 오버플로가 난다.

### ③ 원격 이레디에이트 — 거리·시야 검사 없이 11기를 동시에 지진다
→ 개념 카드: [상태이상 타이머와 행동 불가 조건](concepts/status-timers.md)

이레디에이트 처리는 이레디에이트에 걸린 유닛이 수송선에 탄 상태([Status Flags](reference.md#cunit-dc) `0x40`)면 주변 32픽셀 검사를 통째로 건너뛰고, 그 유닛의 [Connected Unit](reference.md#cunit-80)이 가리키는 수송선의 승객 목록으로 바로 가서 생체 유닛에 피해를 준다.
- 그래서 발사 역할의 중계 유닛 S에 `0x40`을 켜고 [Connected Unit](reference.md#cunit-80)을 T로 두고 [Irradiate Timer](reference.md#cunit-118)를 `250`으로 주면, 8프레임마다 T의 11칸에 묶인 유닛이 모두 맞는다. 미탐색 검은 안개 너머든 적 벙커 안이든 상관없다.
- [Irradiated By](reference.md#cunit-11c)와 [Irradiate Player ID](reference.md#cunit-120)는 처치 기록이 돌아갈 공격 유닛과 플레이어다.

```eps
dwwrite(emitterS + 0xDC, dwread(emitterS + 0xDC) | FLAG_IN_TRANSPORT); // Status Flags |= 0x40
dwwrite(emitterS + 0x80, relayT);          // Connected Unit = T
dwwrite(emitterS + 0x11C, attackerU);      // Irradiated By
bwrite(emitterS + 0x120, attackerPlayer);  // Irradiate Player ID
bwrite(emitterS + 0x118, duration);        // Irradiate Timer (250)
```

### ④ 한 틱 일괄 탈취 — 중계 유닛 하나만 넘기면 11기가 따라온다
`GiveUnits`도 같은 승객 목록 처리를 쓴다. T 한 기의 소유만 넘기면 11칸에 묶인 대상 전원이 건물·무적 거르기 없이 한 틱에 넘어온다.
- 반면 상태창의 탑승 유닛 그림과 수송선 사망 처리는 8칸까지만 본다. T의 앞 8칸은 늘 0이라, 수송 공간이 21인 T를 클릭하거나 부숴도 크래시나 11기 연쇄 사망이 없다.

### ⑤ 2바이트 0 쓰기 — 승객 해제 루프의 끝 자리를 쓴다
탑승 비트 `0x40`이 켜진 희생 더미가 죽어 다음 틱 유닛 제거 단계에 들어가면, 엔진은 더미의 [Connected Unit](reference.md#cunit-80)인 대상 유닛의 `+0xB0`부터 수송 공간 칸 수만큼 더미의 핸들을 찾는다. 못 찾고 루프가 끝나면 끝난 번호(수송 공간 값) 자리에 2바이트 `0`을 쓴다.
- 그래서 대상 종류의 [Units.dat - Transport Space Provided](reference.md#eud-660988)를 잠깐 `(바이트 오프셋 − 0xB0) / 2`로 두고 더미를 죽이면, 대상 유닛의 `+0xB0`~`+0x14E` 사이 짝수 오프셋 2바이트를 정확히 0으로 지운다.
- EUD로 직접 쓸 수 없는 [Loaded Unit Index 1](reference.md#cunit-b0) 같은 칸도 지울 수 있다. 시연은 벙커의 첫 승객 칸(수송 공간 `0`)을 지워 벙커가 부서져도 승객이 살아남게 하고, [Matrix Timer](reference.md#cunit-114)부터 2바이트(수송 공간 `50`)도 지운다. 매트릭스 타이머는 원래 직접 쓸 수 있는 칸이고, 매트릭스의 흡수 체력 250은 [Matrix Damage Absorption](reference.md#cunit-112)에 따로 있다.
- 더미는 무적을 꺼 두고 죽인다. 유닛 제거 단계가 지난 뒤(시연은 2틱 뒤) 수송 공간 값을 원래대로 되돌린다.

## 주의 사항
- **순환 연결을 막는다.** 중계 유닛 자신이나 수송 공간이 0보다 큰 유닛은 11칸에 쓰기 전에 걸러 낸다. 중계 유닛이 로케이션에 걸리면 `KillUnitAt`·`RemoveUnitAt`·`SetInvincibility`·`MoveLocation`은 멀리 있는 11칸 유닛도 종류와 플레이어가 맞으면 함께 다룬다.
- **발사 중계 유닛 S는 지우기 전에 해제한다.** S를 없애기 전에 [Irradiate Timer](reference.md#cunit-118)·[Connected Unit](reference.md#cunit-80)을 0으로, `0x40` 비트를 끈다. 켜 둔 채면 수송선 해제 경로가 엉뚱하게 돈다. S는 건물이 아니고 잠복하지 않은 살아 있는 유닛이어야 한다.
- **이레디에이트 무기의 쿨다운을 0으로 두지 않는다.** 이레디에이트 무기(`34`)의 [Weapons.dat - Cooldown](reference.md#eud-656fb8)은 1 이상을 유지한다.
- **수송 공간은 맵 전체가 같이 쓴다.** [Units.dat - Transport Space Provided](reference.md#eud-660988)는 그 종류 전체의 값이므로 중계용으로 맵에서 쓰지 않는 비수송 종류(예: 시빌리언 `15`) 하나를 따로 떼어 쓴다. 2바이트 0 쓰기에서 바꾼 대상 종류의 값은 반드시 원래대로 되돌린다.
