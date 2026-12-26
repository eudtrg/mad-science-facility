# 사망 원인 판정과 동맹 오폭 점수 회수

## 영상 설명
- `[J]`: 전투 처치, 스커지 자폭, 스파이더 마인 기폭, 마인 `KillUnit`, 컨슘 즉사, `RemoveUnit`이 차례로 일어나고, 위쪽 칸 `Combat`·`Scourge`·`Mine`·`Kill`·`Spell`·`Rem`이 하나씩 올라간다. 비전투로 죽는 다섯 기는 마지막 공격자 칸을 적 번호로 미리 채워 둔 상태다.
- `[K]`: 동맹인 P1 시즈 탱크의 포격 스플래시가 P2 마린과 게이트웨이를 부순다. 올라간 처치·점수 표가 같은 틱에 되돌아간다.
- 이어서 P1 가디언이 쏜 직후 사라지고 탄환이 나중에 떨어져도 점수가 되돌아가, P1 점수 합계가 끝까지 0이다. `[L]`은 처음으로 되돌린다.

## 개념
```
 사망 프레임 감지 (Main Order ID == 0)
        │
 ① 원인 판정 ── 위에서부터 처음 맞는 것
     체력 0                       → 1 전투 (가해자 = 마지막 공격자)
     상태 비트 0x80000000          → 2 자폭 (스커지·감염된 테란·스캐럽)
     스파이더 마인 + 오더 신호 1    → 3 마인 기폭
     이번 틱 Deaths 증가            → 4 즉사 주문 (컨슘·브루들링·감염)
     그 밖 → 다음 틱 스프라이트 0   → 6 RemoveUnit / 남아 있으면 5 KillUnit
        │ 전투 사망이면
        ▼
 ② 가해자가 동맹이면 처치·점수 표를 같은 틱에 차감
 ③ 가해자 칸이 비었으면(사후 착탄) 처치 수 표 증가분으로 가해자를 찾아 차감
```

### ① 원인 판정 — 마지막 공격자 칸만으로는 모자란다
→ 개념 카드: [현재 오더](concepts/current-order.md) · [유닛 상태와 특성 플래그](concepts/unit-flags.md)

[Last Attacking Player](reference.md#cunit-90)는 유닛이 생길 때 `8`, 전투로 맞을 때만 가해자 번호로 바뀐다. 자폭·주문·트리거로 죽을 때는 지워지지 않는다. 그래서 이 칸만 보면 적에게 한 대 맞은 뒤 자폭하거나 트리거로 지워진 유닛을 전투 처치로 잘못 센다.

새로 죽은 프레임([Main Order ID](reference.md#cunit-4d)가 0)을 잡았을 때 아래 순서로 보면 여섯 가지가 겹치지 않는다. 모두 동기 데이터라 멀티플레이에서도 모든 플레이어가 같은 답을 얻는다.
- [HP](reference.md#cunit-08)가 0이면 전투 사망이고, 가해자는 마지막 공격자다.
- 체력이 남았는데 [Status Flags](reference.md#cunit-dc)에 `0x80000000`이 서 있으면 자폭이다. [Zerg Scourge](reference.md#dat-units-47)·[Infested Terran](reference.md#dat-units-50)·[Protoss Scarab](reference.md#dat-units-85)이며, 피해자의 `Deaths`는 오르지 않는다.
- [Spider Mine](reference.md#dat-units-13)이고 [Order Signal](reference.md#cunit-4f)의 `1`(`sigorder 1`)이 서 있으면 마인 기폭이다. 같은 틱에 `KillUnit`이 겹쳐도 이 비트로 가른다.
- 그 유닛 종류·주인의 `Deaths`([Death Table Start](reference.md#game-b274))가 이번 틱에 올랐으면 컨슘·브루들링·감염 같은 즉사 주문이다. 전투로 격추된 수송선에 타고 있던 유닛도 체력이 남은 채 `Deaths`가 올라 이 갈래로 묶인다.
- 나머지는 트리거 경로다. 다음 틱에 [Sprite](reference.md#cunit-0c)가 0이면 `RemoveUnit`, 사망 애니메이션 동안 스프라이트가 남아 있으면 `KillUnit`이다. 제거 타이머가 다한 브루들링 등도 트리거 경로로 똑같이 잡힌다.

```eps
function classifyDeathTick(u, uid, deathsDelta) {
    if (u == 0 || bread(u + 0x4D) != 0) return 0;
    if (dwread(u + 0x08) == 0) return 1;                      // 전투
    if ((dwread(u + 0xDC) & 0x80000000) != 0) return 2;       // 자폭
    if (uid == 13 && (bread(u + 0x4F) & 1) != 0) return 3;    // 마인 기폭
    if (deathsDelta > 0) return 4;                            // 즉사 주문
    if (dwread(u + 0x0C) == 0) return 6;                      // RemoveUnit
    return 5;                                                 // KillUnit (다음 틱 재확인)
}
```

### ② 동맹 스플래시 되돌리기 — 엔진은 동맹을 보지 않는다
엔진의 처치·점수 집계는 `가해자 == 피해자 주인`만 빼고 [Player Alliances](reference.md#game-e544) 12×12 표는 보지 않는다. 그래서 동맹의 스플래시에 죽어도 아래 표가 오른다.
- 언제나 [Killed Unit Counts Table](reference.md#game-87b4)의 그 유닛 종류·가해자 칸.
- 피해자가 유닛이면 [Number of Units Killed](reference.md#game-2db4)·[Score Kill Total](reference.md#game-2e14), 건물이면 [Number of Buildings Razed](reference.md#game-2f04)·[Razings Score](reference.md#game-2f64), 생산 건물이면 [Number of Factories Razed](reference.md#game-3024)도 오른다.
- 한 번에 오르는 표는 피해자 종류에 따라 3~4개이고, 마린과 게이트웨이를 함께 부수면 여섯 표가 모두 오른다.

전투 사망을 잡은 같은 틱에 가해자와 피해자 주인이 동맹인지 보고, 피해자 종류의 [Units.dat - Group Flags](reference.md#eud-6637a0)(유닛 `0x08`, 건물 `0x10`, 생산 건물 `0x20`)와 [Units.dat - Kill Score](reference.md#eud-663eb8)를 읽어 해당 표에서 정확히 뺀다. 0 밑으로는 내려가지 않게 자른다.

```eps
function rollbackAllyKill6Tables(killer, victimOwner, uid) {
    if (killer >= 8 || victimOwner >= 12 || uid >= 228 || killer == victimOwner) return 0;
    if (bread(0x58D634 + killer * 12 + victimOwner) == 0) return 0;  // 동맹 아님
    const gf = bread(0x6637A0 + uid);
    const dscore = wread(0x663EB8 + uid * 2);
    subClamp(0x5878A4 + (uid * 12 + killer) * 4, 1);
    if ((gf & 0x08) != 0 || uid == 35 || uid == 36) {      // 유닛 (라바·알 포함)
        subClamp(0x581EA4 + killer * 4, 1);
        subClamp(0x581F04 + killer * 4, dscore);
    } else if ((gf & 0x10) != 0) {                          // 건물
        subClamp(0x581FF4 + killer * 4, 1);
        subClamp(0x582054 + killer * 4, dscore);
    }
    if ((gf & 0x20) != 0) subClamp(0x582114 + killer * 4, 1);  // 생산 건물
    return 1;
}
```

### ③ 사후 착탄 — 가해자 칸이 빈 처치를 찾아낸다
탄환을 쏜 유닛이 맞기 전에 사라지면 엔진이 탄환의 발사자 포인터([source](reference.md#cbullet-64))를 0으로 지운다. 그 탄은 [Last Attacking Player](reference.md#cunit-90)를 건드리지 않으므로, 맞은 적이 없는 유닛만 `8`로 남고 처치 수 표와 유닛 처치 수·점수는 쏜 플레이어 쪽으로 오른다. 이미 다른 적에게 맞은 유닛에는 그 적의 번호가 남아, 아래 분기로 표를 되돌리지 못하거나 엉뚱한 플레이어의 표가 깎인다.
- 전투 사망인데 마지막 공격자가 `8` 이상이면, 동맹 플레이어마다 [Killed Unit Counts Table](reference.md#game-87b4)의 그 유닛 종류 칸을 직전 틱 기록과 비교한다.
- 늘어난 플레이어가 가해자다. 그 플레이어의 표를 ②와 같은 방법으로 같은 틱에 되돌린다.
- 이를 위해 추적할 유닛 종류의 처치 수 표 칸(플레이어 0~7)을 매 프레임 끝에 기록해 둔다.

## 주의 사항
- **처치·점수 표는 게임 전체가 읽는다.** 점수판·리더보드·`Kills` 조건이 이 표를 직접 본다. 반드시 0 밑으로 안 내려가게 자르고, 동맹이고 `가해자 != 피해자 주인`인 전투 사망 한 건에 한 번만 뺀다.
- **`KillUnit`과 `RemoveUnit`은 한 틱 뒤에 확정된다.** `RemoveUnit`을 부른 틱에는 스프라이트가 아직 남아 있을 수 있다. 다음 틱에 스프라이트가 0인지 다시 보고 최종 판정한다.
- **처치 수 표 기록은 매 프레임 끝에 갱신한다.** 기록이 한 프레임이라도 밀리면 사후 착탄의 증가분을 놓친다.
- **사망 프레임 감지는 매 틱 돌린다.** 유닛 칸을 순회해서 잡는다면, 죽은 유닛 칸이 다른 유닛으로 다시 쓰이기 전에 잡아야 한다.
