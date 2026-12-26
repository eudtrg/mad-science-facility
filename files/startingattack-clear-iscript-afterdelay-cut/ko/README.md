# 후딜을 끊어 내는 1프레임 연사

## 영상 설명
- `[J]` 마린 셋이 48프레임 동안 쏜다. 원판 마린은 15프레임마다, 쿨다운만 지운 마린은 9프레임마다, 네 칸을 다 지운 마린은 매 프레임 한 발씩 쏜다. 화면 글씨는 쏜 횟수와 피해다.
- 연사 중 이동 명령을 주면 중단 금지 비트까지 지운 마린은 136픽셀 움직이고, 지우지 않은 마린은 제자리(0픽셀)에 박혀 있다. 이어서 발키리가 2프레임마다 로켓을 쏜다.
- `[K]` 드라군(1프레임 주기)과 질럿(2프레임 주기)은 공격 동작만 격하게 되풀이하고 표적 피해는 0이다. 주기를 드라군 2프레임, 질럿 3프레임으로 바꾸면 빠르게 실제로 때린다.
- `[L]` 끊기를 멈추면 잠시 뒤 원래 공격 속도로 돌아온다.

## 개념
```
 주기마다 유닛 한 기의 칸 지우기
   ├─ ① 공격 다시 시작 ── 공격 개시 비트 + 무기 쿨다운 + 오더 타이머
   │                      → 공격 애니메이션 강제 재시작, 같은 프레임에 발사
   ├─ ② 중단 금지 비트 ── nobrkcodeend에 못 닿아 남는 비트를 지워 이동·정지·홀드를 받는다
   └─ ③ 주기와 선딜    ── 주기 < 발사 전 wait 수 → 헛스윙
                          주기 = 발사 전 wait 수 → 빠른 실타격
```

### ① 공격 다시 시작 — 세 칸을 함께 지운다
→ 개념 카드: [현재 오더](concepts/current-order.md)

공격 오더는 [Order Queue Timer](reference.md#cunit-85)가 0일 때만 공격 개시 판정에 들어간다. 그래서 [Ground Weapon Cooldown](reference.md#cunit-55)·[Air Weapon Cooldown](reference.md#cunit-56)만 지우면 9프레임 대기에 걸려 그 이상 빨라지지 않는다.
- 여기에 오더 타이머 `0`과 [Movement Flags](reference.md#cunit-20) 비트 3(`0x08`, 공격 개시) 해제를 더하면, 공격 판정이 강제로 공격 애니메이션을 처음부터 다시 시작한다.
- 다시 시작한 애니메이션의 첫 `wait 1`은 오더 단계에서 바로 소진되고, 같은 프레임의 스프라이트 갱신 단계에서 곧장 `nobrkcodestart`와 무기 발사 명령이 실행된다.
- 전역 무기 표나 유닛 표는 한 바이트도 바꾸지 않으므로 고른 유닛만 빨라진다. 모두 동기 칸이라 멀티플레이에서도 방이 갈리지 않는다.

```eps
function cutAfterdelay(u) {
    bwrite(u + 0x20, bread(u + 0x20) & 0xF7);           // Movement Flags: 공격 개시 비트 끄기
    bwrite(u + 0x55, 0);                                 // Ground Weapon Cooldown
    bwrite(u + 0x56, 0);                                 // Air Weapon Cooldown
    bwrite(u + 0x85, 0);                                 // Order Queue Timer
    dwwrite(u + 0xDC, dwread(u + 0xDC) & 0xFFFFDFFF);   // Status Flags: 중단 금지 비트 끄기
}
```

### ② 중단 금지 비트 — 이동 명령을 다시 받게 한다
→ 개념 카드: [유닛 상태와 특성 플래그](concepts/unit-flags.md)

공격 애니메이션이 발사 앞뒤를 `nobrkcodestart`·`nobrkcodeend`로 감싸는 유닛은 그동안 [Status Flags](reference.md#cunit-dc) 비트 13(`0x2000`)이 켜진다. 후딜을 매번 끊으면 끝부분의 `nobrkcodeend`에 영영 닿지 못해 이 비트가 계속 켜져 있다. 드라군처럼 두 명령이 없는 공격 스크립트에서는 이 비트가 켜지지 않는다.
- 비트가 켜져 있는 동안 오더 교체 관문은 사용자의 이동·정지·홀드 명령을 전부 거부한다. 공격 대상이 살아 있는 한 유닛이 제자리에 박힌다.
- 끊을 때마다 `& 0xFFFFDFFF`로 이 비트를 같이 지우면 바로 풀려, 연사 도중에도 이동 명령으로 공격을 끊고 움직일 수 있다.

### ③ 주기와 선딜 — 헛스윙과 실타격이 갈린다
→ 개념 카드: [이미지와 iscript](concepts/iscript.md)

마린처럼 발사 전 대기가 짧은 유닛은 매 프레임 끊으면 된다. 발키리, 드라군, 질럿처럼 여러 발을 쏘거나 발사 전 `wait 1`이 여러 번인 유닛은 공격 개시 비트나 쿨다운이 켜진 순간부터 위상을 맞춰 `period` 프레임마다 끊는다.
- 드라군은 발사 전 `wait 1`이 2번이다. 1프레임 주기면 발사 직전에 다시 시작돼 피해 0인 헛스윙만 되풀이하고, 2프레임 주기면 빠르게 연사한다.
- 질럿은 `wait 1`이 3번이다. 1~2프레임 주기면 헛스윙, 3프레임 주기면 첫 타만 빠르게 연타한다.
- 발키리는 2프레임 이상으로 둔다.

```eps
// slot마다 위상을 따로 센다. 공격 중이 아니면 위상을 0으로 되돌린다
function cutAfterdelayPeriodic(u, period, slot) {
    if ((bread(u + 0x20) & 0x08) == 0 && bread(u + 0x55) == 0 && bread(u + 0x56) == 0) {
        phaseCnt[slot] = 0;
        return 0;
    }
    phaseCnt[slot] += 1;
    if (phaseCnt[slot] >= period) {
        phaseCnt[slot] = 0;
        return cutAfterdelay(u);
    }
    return 0;
}
```

## 주의 사항
- **중단 금지 비트는 반드시 같이 지운다.** 빼면 공격 대상이 살아 있는 동안 이동·정지·홀드 명령이 전부 막혀 유닛이 제자리에 박힌다.
- **여러 발 쏘는 유닛은 탄환 목록을 아껴 쓴다.** 발키리는 한 번에 로켓 2발을 만들어, 1프레임 끊기나 여러 기 동시 적용이면 탄환 100개짜리 목록이 금방 바닥난다. 발키리는 최소 2프레임 주기로 두고 한두 기씩만 쓴다.
- **멈출 때는 중단 금지 비트만 정리하고 호출을 끊는다.** 위상 칸을 비우고 [Status Flags](reference.md#cunit-dc) 비트 13을 지운 뒤 더 부르지 않으면 남은 스크립트가 저절로 끝나고 스프라이트 내부 플래그도 정리되어 원래 공격 속도로 돌아온다. 마린은 6프레임 안에 끝나고, 발키리는 마지막으로 끊은 뒤 40프레임이 지나야 끝나며 그동안 로켓을 세 번 더 쏜다.
- **다른 칸은 건드리지 않는다.** [AI Data](reference.md#cunit-134), [Order Queue Head](reference.md#cunit-74), [Elevation Level](reference.md#csprite-0d), [Draw Flags](reference.md#csprite-0e)에는 손대지 않는다.
