# 부술 수 있는 적 디스럽션 웹

## 영상 설명
- 원판 디스럽션 웹 아래 마린 6기는 쏘지 못하고, 웹은 무적이라 공격할 수도 없다.
- `[J]`로 적 소유의 부술 수 있는 웹을 깔면 마린은 여전히 쏘지 못하고, 화면 글씨에 웹 체력이 보인다.
- `[K]`로 레이스 3기가 웹을 쏴서 부수면 웹이 바위 없이 사라지고, 아래 마린이 곧바로 탱크를 쏘기 시작한다.

## 개념
```
 P12 플레이어 목록 (firstPlayerUnit 11번 칸)
   … ⇄ [센티널: P12 웹, 화면 밖 구석, 무적] ⇄ [P2 웹: 무적 끔·공중·대형] ⇄ …
                                                 │
 ① 매 프레임 오라 ── P12 웹이 1기 이상이면 P12 목록을 돌며 종류가 105인지만 본다
                     소유자는 다시 보지 않는다 → P2 웹도 아래 지상 유닛의 사격을 막는다
 ② 공중 면역·대공 ── 공중 유닛은 오라를 받지 않고, 대공 무기가 P2 웹을 쏜다
 ③ 크기 분류      ── 0(Independent) → 3(Large): 한 방 0.5 고정이 풀린다
 ④ 죽을 때        ── 앞 칸(센티널)이 있으니 앞뒤만 이어지고 빠진다 → 다음 프레임 사격 재개
```

### ① 소유자를 보지 않는 오라 — P12 목록에 끼워 넣는다
→ 개념 카드: [유닛 연결 목록과 빈 목록](concepts/unit-lists.md)
엔진은 매 프레임 유닛 오더를 돌리기 직전, 모든 활성 유닛의 디스럽션 웹 표시([Status Flags](reference.md#cunit-dc) `0x8000`)를 먼저 지운다. 그다음 P12 소유 디스럽션 웹(`105`) 수가 1 이상이면 P12의 플레이어 유닛 목록([firstPlayerUnit[0..11]](ref:eud-6283f8)의 11번 칸)을 끝까지 돈다. 이때 노드마다 종류가 `105`인지만 보고 소유자([Player ID](reference.md#cunit-4c))는 다시 보지 않는다.
- 화면 밖 구석에 둔 P12 센티널 웹 1기가 수 조건을 늘 채운다. 그 뒤에 이어 붙인 P2 소유 웹이 자기 충돌 상자(120×80픽셀) 안 지상 유닛에 실제로 사격 봉쇄 표시를 건다.
- 이어 붙이기: P2 웹을 원래 목록에서 [Previous Player Unit](reference.md#cunit-68)·[Next Player Unit](reference.md#cunit-6c)으로 떼어 낸다. 원래 목록의 머리였으면 머리 칸을 다음 유닛으로 옮긴다. 그리고 센티널 바로 뒤에 끼운다.

```eps
function spliceWebBehindSentinel(sent, web) {
    unlinkPlayerUnit(web);                   // P2 목록에서 떼기 (머리면 머리 갱신)
    const oldNext = dwread(sent + 0x6C);     // 센티널의 Next Player Unit
    dwwrite(web + 0x68, sent);               // Previous Player Unit = 센티널
    dwwrite(web + 0x6C, oldNext);
    if (oldNext != 0) dwwrite(oldNext + 0x68, web);
    dwwrite(sent + 0x6C, web);
    return 1;
}
```

### ② 공중 면역과 대공 파괴 — 무적을 끄고 공중으로 바꾼다
→ 개념 카드: [유닛 상태와 특성 플래그](concepts/unit-flags.md)
오라를 거는 쪽은 공중 표시([Status Flags](reference.md#cunit-dc) `0x4`)가 켜진 유닛을 건너뛰므로 아군 공중 유닛은 웹의 영향을 받지 않는다. 반대로 P2 웹은 P2 소유이고 무적이 꺼져 있으며 공중 속성이라, 레이스의 제미니 미사일이나 웹 밖 마린 같은 대공 무기가 정상적으로 조준해 맞힌다.
- 디스럽션 웹(`105`)의 [Units.dat - Advanced Flags](reference.md#eud-664080)를 `0x00000004`(공중만)로 둔다. 무적이 풀리고, 지상에서 밀리지 않으며, 대공 무기에 맞는다.
- [Units.dat - Staredit Availability Flags](reference.md#eud-661518)를 `0x1CF`로 두어 `CreateUnit`으로 만들 수 있게 한다.
- 깔 때마다 그 웹의 Status Flags에서 무적(`0x04000000`)을 끄고, [HP](reference.md#cunit-08)에 `체력 × 256`(원판 최대 체력 800 이하), [Remove Timer](reference.md#cunit-110)에 `0`(사라지지 않음)이나 수명 프레임을 쓴다.

```eps
// 전역 Units.dat 표의 디스럽션 웹(105) 칸
wwrite(0x661518 + 105 * 2, 0x1CF);   // Staredit Availability Flags: CreateUnit 허용
dwwrite(0x664080 + 105 * 4, 0x4);    // Advanced Flags: 공중만, 무적 해제
bwrite(0x662180 + 105, 3);           // Size Class: Large
// 깔린 P2 웹 한 기
dwwrite(web + 0xDC, dwread(web + 0xDC) & 0xFBFFFFFF);  // Status Flags: 무적 끔
dwwrite(web + 0x08, hp * 256);                         // HP
wwrite(web + 0x110, duration);                         // Remove Timer
```

### ③ 한 방 0.5 고정 풀기 — 크기 분류를 대형으로
→ 개념 카드: [피해 배율과 방어·업그레이드 계산](concepts/damage-armor.md)
원판 디스럽션 웹은 [Units.dat - Size Class](reference.md#eud-662180)가 `0`(Independent)이다. 엔진의 피해 배율 표에서 크기 `0` 열은 모든 피해 유형에 배율이 `0`이라, 무적을 풀어도 한 방이 최소치 `0.5`로 고정된다. 크기 분류를 `3`(Large)으로 바꾸면 폭발형·일반형 무기가 100% 피해를 주어 체력을 실전처럼 설계할 수 있다.

### ④ 죽을 때의 목록 정리 — 센티널 뒤라서 안전하다
전투로 부서질 때, Remove Timer가 다 됐을 때, `RemoveUnitAt`으로 지울 때 모두 같은 플레이어 목록 떼기 처리로 모인다. 이 처리는 앞 칸이 있으면 앞 칸과 뒤 칸을 서로 잇고, 머리 칸은 그 유닛의 소유자 목록 머리만 비교한다.
- P2 웹을 늘 P12 센티널 뒤(앞 칸이 있는 자리)에만 붙이면, 어떻게 죽어도 P12 머리가 풀린 칸을 가리키지 않고 목록에서 안전하게 빠진다.
- 다음 프레임 오라 초기화가 웹 표시를 지우므로 아래 지상 유닛이 바로 다시 쏜다.

## 주의 사항
- **센티널을 반드시 P2 웹 앞에 둔다.** P2 웹을 P12 목록 맨 앞(Previous Player Unit이 `0`)에 두거나 구석의 센티널이 없어지면, 죽을 때 풀린 칸이 목록 머리에 남아 게임이 꺼지거나 P12 웹 수가 0이 되어 오라가 꺼진다. 센티널은 화면 밖 구석에 무적·Remove Timer `0`으로 고정하고, 끼울 때는 센티널 바로 뒤에만 끼운다.
- **바꾸는 dat 칸은 모든 플레이어의 디스럽션 웹이 같이 쓴다.** Staredit Availability Flags, Advanced Flags, Size Class를 바꾸면 종류의 기본 무적도 꺼진다. 구석의 센티널이나 원판처럼 쓸 웹은 만든 직후 Status Flags에 `0x04000000`(무적)을 따로 켠다. 모든 클라이언트가 같은 프레임에 실행한다.
- **이어 붙인 웹은 트리거의 전역 `KillUnit`·`RemoveUnit`에 잡히지 않는다.** P2 목록에서 빠져 있기 때문이다. 트리거로 지울 때는 로케이션을 쓰는 `KillUnitAt`·`RemoveUnitAt`을 쓴다. 이어 붙인 웹에 `GiveUnits`를 바로 걸지 말고, 필요하면 목록에서 먼저 떼어 낸다.
- **웹 위에 기본 체력 막대는 뜨지 않는다.** 디스럽션 웹 스프라이트(`503`)의 체력 막대 길이가 `0`(읽기 전용)이다. 대신 그 iscript(`374`)에는 초기화와 사망 애니메이션만 있어, 부서질 때 바위(고인돌) 없이 깔끔하게 사라진다.
