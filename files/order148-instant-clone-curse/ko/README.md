# 아무 유닛의 즉발 분신과 무적 관통 저주

## 영상 설명
왼쪽에 시즈모드 탱크와 리버, 가운데에 마린과 적 배틀크루저, 오른쪽에 사이언스 베슬과 보스 셋(배틀크루저, 스테이시스에 갇힌 무적 아콘, 무적 울트라리스크)이 있다.

- `[J]`: 시즈모드 탱크와 리버가 그 자리에서 환영을 2기씩 만든다. 탱크는 포탑째, 리버는 안에 든 스캐럽까지 복제된다.
- `[K]`: 에너지 0인 마린이 적 배틀크루저를 복제해 아군 배틀크루저 환영 2기를 부른다.
- `[L]`: 오른쪽 보스가 차례로 터진다. 스테이시스 속 무적 아콘이 바로, 디펜시브 매트릭스를 받은 배틀크루저가 그 한 번에, 무적 울트라리스크가 1초 뒤에 죽는다. 다시 `[L]`을 누르면 보스가 되살아나고 환영은 파랗게 사라지며, 한 번 더 같은 순서로 보여 준다.

## 개념
```
 ① 할루시네이션 오더 ── 오더 148은 시전자 종류·연구·대상 소유를 보지 않는다
        │                에너지만 채우면 아무 유닛이 대상 환영 2기를 시전자 소유로 만든다
        │
 ② 제거 타이머       ── Remove Timer가 1에서 0이 되는 순간 Die 오더: 무적·탑승도 뚫는다
        │
 ③ 보조 오더 149     ── 주문 상태 11가지 중 하나라도 생기면 Die 오더
```

### ① 할루시네이션 오더 — 연구도 하이 템플러도 필요 없는 분신
→ 개념 카드: [현재 오더](concepts/current-order.md)
오더 148([Use Ability (Hallucination)](reference.md#dat-orders-148)) 처리기는 시전자가 하이 템플러인지, 기술을 연구했는지, 대상이 아군인지 전혀 보지 않는다.
- **에너지**: [Energy](reference.md#cunit-a2)를 [Techdata.dat - Energy Cost](reference.md#eud-656380)의 할루시네이션([Hallucination](reference.md#dat-techdata-20)) 값 × 256(원판 100 → 25600)으로 채우면 마법 유닛이 아니어도 통과한다. 시전 직후 엔진이 그만큼 도로 빼서 에너지는 0으로 돌아간다.
- **시전**: [Order Target Unit](reference.md#cunit-5c)에 대상, [Main Order State](reference.md#cunit-4e)에 `0`, [Order Queue Timer](reference.md#cunit-85)에 `0`, [Main Order ID](reference.md#cunit-4d)에 `148`을 쓴다. [Status Flags](reference.md#cunit-dc)의 `0x1000`(중단 금지)과 `0x2000`(공격 잠금)을 끄면 공격 중에 걸어도 복귀가 멈추지 않아 끝없이 분신하지 않는다.
- **소유자**: 분신은 늘 시전자([Player ID](reference.md#cunit-4c)) 소유다. 적을 복제해도 보급 0인 아군 환영 2기가 생긴다.
- **자기 분신**: 대상이 시전자 자신이면 목표 좌표와 지금 좌표가 같아 방향 검사(5/256)를 건너뛴다. 돌 수 없는 시즈모드 탱크(`30`)도 1틱에 분신한다. 포탑이 달린 탱크·골리앗은 포탑 보조 유닛까지 같이 복제된다.
- **격납물**: 격납물을 따라 복제하는 갈래는 캐리어가 아니라 리버(`83`)와 워브링거(`81`)에만 열려 있다. 리버를 복제하면 안팎의 스캐럽까지 따라 복제되고(가득 차면 한 번에 최대 `2 × (1 + 10) = 22`칸), 캐리어 분신은 인터셉터 0기인 환영 2기만 생긴다.
- 시전 애니메이션을 부르지 않으므로 바위가 생기지 않는다.

```eps
function castInstantClone(caster, target) {
    const cost = wread(0x656380 + 20 * 2) * 256;  // 할루시네이션 에너지 비용 (원판 25600)
    if (wread(caster + 0xA2) < cost) wwrite(caster + 0xA2, cost);
    const st = dwread(caster + 0xDC);
    if ((st & 0x3000) != 0) dwwrite(caster + 0xDC, st & 0xFFFFCFFF); // 중단 금지·공격 잠금 해제
    dwwrite(caster + 0x5C, target);  // 복제 대상 (자기 자신이면 1틱 자기 분신)
    bwrite(caster + 0x4E, 0);
    bwrite(caster + 0x85, 0);        // 9프레임 대기 생략
    bwrite(caster + 0x4D, 148);      // Use Ability (Hallucination)
}
```

### ② 제거 타이머 — 1에서 0이 되는 순간의 Die
→ 개념 카드: [유닛 상태와 특성 플래그](concepts/unit-flags.md)
엔진은 보이는 유닛과 수송선·벙커 안 숨김 유닛 모두에서, 완성된 유닛(Status Flags `0x01`)의 [Remove Timer](reference.md#cunit-110)를 매 프레임 1씩 줄인다.
- 환상 비트나 보조 오더가 없어도 `1`에서 `0`으로 내려가는 순간 오더 0([Die](reference.md#dat-orders-0))을 건다.
- Die는 중단 금지 `0x1000`, 공격 잠금 `0x2000`, 행동 불가 검사, 무적 `0x04000000`을 모두 예외로 지나 같은 프레임에 죽인다. 무적 보스, 건물, 스테이시스·락다운·마엘스트롬에 걸린 대상, 수송선·벙커 탑승객까지 처형된다.
- 반대로 `0`을 직접 쓰면 감소 갈래를 건너뛰어 죽지 않고 타이머만 풀린다. 카운트다운 처형을 취소할 때 쓴다.

### ③ 보조 오더 149 — 주문 한 번에 죽는 저주
→ 개념 카드: [상태이상 타이머와 행동 불가 조건](concepts/status-timers.md)
[Secondary Order ID](reference.md#cunit-a6)에 `149`([Script (Hallucination)](reference.md#dat-orders-149))를 쓰면, 이 보조 오더가 행동 불가 검사 바깥에서 매 프레임 돈다. Remove Timer는 보지 않고 아래 11칸 중 하나라도 0이 아니면 바로 Die로 처형한다.
- [Matrix Damage Absorption](reference.md#cunit-112), [Stim Timer](reference.md#cunit-115), [Ensnare Timer](reference.md#cunit-116), [Lockdown Timer](reference.md#cunit-117), [Irradiate Timer](reference.md#cunit-118), [Stasis Timer](reference.md#cunit-119), [Plague Timer](reference.md#cunit-11a), [Storm Timer](reference.md#cunit-11b), [Parasite Flags](reference.md#cunit-121), [Blind State](reference.md#cunit-123), [Maelstrom Timer](reference.md#cunit-124).
- 환상 비트가 없는 실체 적 영웅·무적 보스·건물에도 걸린다. 피해 0인 버프나 디버프 한 번에 죽는다.
- `23`을 쓰면 저주가 풀린다. 실제 환영에 `23`을 쓰면 주문 한 번에 사라지는 것을 막는 반대 용도도 된다.

## 주의 사항
- **포탑 보조 유닛만 따로 처형하지 않는다.** [Units.dat - Advanced Flags](reference.md#eud-664080) `0x10`인 포탑을 직접 처형하면 포탑 쪽 연결만 지워지고 본체의 [Sub Unit](reference.md#cunit-70)이 끊긴 주소로 남아 게임이 꺼진다. 본체를 대상으로 하면 엔진이 포탑까지 안전하게 같이 없앤다.
- **실체 유닛에 환상 비트(`0x40000000`)를 켜지 않는다.** 죽을 때 보급·유닛 수 차감을 건너뛰어 보급이 계속 새어 나간다. 두 저주는 환상 비트를 건드리지 않으므로 보급은 정상으로 돌아온다. 다만 일반 전투 처치 경로를 타지 않아서 사망 연출과 보급 회수는 정상이어도 `Deaths` 집계와 [Kill Count](reference.md#cunit-8f)는 오르지 않는다.
- **생산 중인 유닛에는 보조 오더 149를 쓰지 않는다.** Secondary Order ID가 `38`이나 `63`(생산 진행)인 건물·유닛에 덮어쓰면 만들던 유닛의 정리가 빠진다.
- **탑승객 처형은 제거 타이머로 한다.** 수송선·벙커 안 숨김 유닛에서는 보조 오더 149가 돌지 않는다.
- **시전자는 P1~P8만, 일부 대상은 엔진이 거부한다.** 오더 148은 Player ID가 8 미만인 시전자만 받는다. 무적·스테이시스 상태, 건물, 인터셉터(`73`)는 엔진이 복제 대상으로 받지 않는다. 전역 표는 하나도 바꾸지 않아 다른 유닛과 다른 플레이어에 부작용이 없다.
