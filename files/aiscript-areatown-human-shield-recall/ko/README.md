# 다친 프로토스를 불러 모으는 실드 배터리

## 영상 설명
- 1막(`[J]`): 배터리 한 기에 AI를 붙이자, 사방에 흩어진 실드 깎인 질럿 2기·드라군 2기·아비터 1기가 분대째 배터리로 모여 실드를 채운다.
- 2막(`[K]`): 끈 상태에서는 멀리 보낸 유닛이 그 자리에 그대로 있고, 켜는 즉시 배터리로 돌아온다.
- 3막(`[L]`): 배터리를 죽이고, 없애고, 다른 플레이어에게 넘겼다 돌려받아도 멀쩡하다. 광물 옆의 새 프로브는 마을에 끌려가지 않는다. 물 건너 섬에 갇힌 프로브 때문에 배터리가 한동안 묶였다가, 그 프로브의 실드가 다 차면 풀린다.

## 개념
```
 게임 시작에 한 번
   AI 스크립트 꼬리에 04 24 (start_areatown · stop)
        │
        ▼ 배터리 한 기마다
 ① 3×2 칸만 감싸기 ── 배터리 바깥 88×56 로케이션으로 "PB3F"를 빌려 실행
        │             → 그 배터리에만 정식 마을과 건물 AI가 붙는다
        ▼
 ② 켜고 끄기       ── Main Order ID 156 켬 · 23 끔
        │
        ▼ 켜져 있으면 45틱마다
 ③ 부상자 호출     ── 실드 깎인 첫 프로토스 → 배터리가 Recharge Shields (Global)
        │             → 그 유닛 중심 256×256 안 부상자 전원이 따라와 충전
        ▼
 ④ 회수            ── Kill·Remove·Give 모두 엔진 정리 경로로 깔끔히 빠진다
```

### ① 3×2 칸만 감싸기 — 배터리 한 기만 마을에 넣는다
→ 개념 카드: [AI 스크립트 버퍼와 동적 실행](concepts/aiscript-buf.md)

게임 시작 때 [AIScript pointer](reference.md#eud-68c104)가 가리키는 버퍼에서 헤더 끝 뒤 4바이트 정렬 자리에 `0x04`(start_areatown), `0x24`(stop) 두 바이트를 적고, `PB3F` 원래 시작 위치를 백업해 둔다.
- 대상이 실드 배터리(`172`)이고 파일런 전력과 에너지 50 이상을 갖췄는지 확인한다. 배터리 중심에서 `±44 × ±28`픽셀(88×56, 96×64 이하) 로케이션을 잡는다.
- `PB3F` 시작 위치를 꼬리로 바꾸고 배터리 주인을 현재 플레이어로 `RunAIScriptAt`을 부른 뒤 같은 흐름에서 되돌린다. `PB3F`는 사람 슬롯에도 열린 이름이라 순수 사람 플레이어에서도 실행된다.
- `start_areatown`은 로케이션 안의 실드 배터리에 정식 마을과 건물 AI를 정상 경로로 붙이고, 이어지는 `stop`이 스레드 칸을 바로 돌려준다. 전역 유닛 데이터는 한 바이트도 바꾸지 않는다.

```eps
function boxBattery3x2(loc, u) {
    if (isAliveUnit(u) == 0 || wread(u + 0x64) != 172) return 0;
    const bx = wread(u + 0x28);
    const by = wread(u + 0x2A);
    var x1 = 0;
    var y1 = 0;
    if (bx > 44) x1 = bx - 44;
    if (by > 28) y1 = by - 28;
    setloc(loc, x1, y1, bx + 44, by + 28);   // 배터리 바깥 88×56만
    return 1;
}
```

### ② 켜고 끄기 — 오더 한 바이트로 전환한다
→ 개념 카드: [현재 오더](concepts/current-order.md)

마을이 붙은 직후 배터리는 기본 대기 오더 [Nothing 2 (Normal)](reference.md#dat-orders-23)에 머문다. 그래서 따로 켜야 돈다.
- 붙이고 2~3틱 뒤 [Main Order ID](reference.md#cunit-4d)를 `156`([Script (Computer)](reference.md#dat-orders-156))으로, [Main Order State](reference.md#cunit-4e)와 [Order Queue Timer](reference.md#cunit-85)를 `0`으로 쓰면 켜진다.
- 다시 `23`으로 내리면(State `0`) 스캔이 바로 멈춰, 플레이어가 멀리 보낸 유닛을 끌어오지 않는다.

```eps
function setBatteryRecallEnabled(u, on) {
    if (isAliveUnit(u) == 0 || wread(u + 0x64) != 172) return 0;
    if (on != 0) {
        bwrite(u + 0x4D, 156);   // Script (Computer)
        bwrite(u + 0x4E, 0);
        bwrite(u + 0x85, 0);
    } else {
        bwrite(u + 0x4D, 23);    // Nothing 2 (Normal)
        bwrite(u + 0x4E, 0);
    }
    return 1;
}
```

### ③ 부상자 호출 — 45틱마다 분대째 부른다
오더 156 상태의 배터리가 파일런 전력을 받고 [Energy](reference.md#cunit-a2)가 50 이상(원값 12800 이상)이면, 45틱마다 주인 플레이어의 유닛 목록을 앞에서부터 돈다.
- 전투 표적이 없고, 실드가 40 이하이면서 최대치 미만인 첫 프로토스 유닛을 찾는다. 실드 판정은 [Shield Points](reference.md#cunit-60) 원값을 8비트 내린 값이 40 이하인지, 즉 원값 10495 이하인지 본다.
- 찾으면 배터리 자신에게 [Recharge Shields (Global)](reference.md#dat-orders-67)을 건다. 다음 틱 이 오더가 그 유닛 좌표를 중심으로 가로·세로 각각 ±128픽셀, 즉 256×256 정사각형 안의 부상 프로토스 전원에게 [Follow](reference.md#dat-orders-49)를 걸고, 배터리에 닿으면 [Recharge Shields (Unit)](reference.md#dat-orders-66)으로 넘어간다.

### ④ 회수 — 엔진 정리 경로를 그대로 탄다
정식 마을과 건물 AI 구조를 따르므로, `KillUnit`, `RemoveUnit`, `GiveUnits`로 배터리가 빠질 때 엔진 정리 루틴이 건물 AI와 빈 마을 칸까지 돌려준다. 따로 떼는 처리가 필요 없다.

## 주의 사항
- **로케이션에는 배터리만 넣는다.** 프로브, 넥서스, 다른 건물이 겹치면 같이 마을에 들어가고, 296틱마다 도는 일꾼 정리가 프로브를 광물 채취로 끌고 간다. 배터리 바깥(96×64 이하)만 감싸고, 파일런은 전력 범위 안이되 로케이션 밖에 둔다.
- **고립된 부상자 하나가 배터리를 묶을 수 있다.** 배터리는 유닛 목록 앞(최근에 생긴 유닛)부터 보고, 사람 유닛은 이미 충전을 시도했는지 보지 않고 통과시킨다. 물이나 절벽 뒤에 갇힌 부상 프로토스가 목록 맨 앞에 있으면 45틱마다 그 한 기만 부른다. 끄기(`23`), 그 유닛의 실드 회복(만충이나 40 초과), 공중 유닛 운용으로 푼다.
- **버퍼는 모든 플레이어가 같이 쓴다.** `PB3F` 시작 위치 4바이트는 반드시 같은 틱에 되돌린다. 플레이어 번호는 8 미만(P1~P8)만 쓰고, 로컬 분기 밖의 동기 구간에서만 부른다.
- **유닛의 [AI Data](reference.md#cunit-134) 칸은 읽지도 쓰지도 않는다.** 접근 오류가 난다.
