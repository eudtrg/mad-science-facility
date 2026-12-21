# 컴퓨터 건물의 안전한 업그레이드·연구

## 영상 설명
- `[J]`: 컴퓨터 P2 기지에서 엔지니어링 베이가 보병 방어력 업그레이드를, 아카데미가 스팀팩 연구를 시작한다. 연구 중인 아카데미를 터뜨려도 게임은 멀쩡하고, 새 아카데미가 들어서면 스팀팩 연구를 이어서 끝낸다.
- `[K]`: 대기만 하던 AI 스레드가 새 분기로 넘어가 P2 광물이 2,000 늘고 U-238 탄 업그레이드가 끝난다.
- 화면 위 글씨는 업그레이드·연구 오더 진입, 연구 중 파괴, 업그레이드·연구 완료, P2 광물을 보여 준다.

## 개념
```
 AIScript pointer ──▶ [본문 … | 헤더 "PB3F" 시작 위치][빈 꼬리]
                                      └── 0프레임 동안 꼬리로 ──▶ RunAIScriptAt
 꼬리 A: 38 03 | 07 lv id id prio | 08 id id prio | loop: 02 01 00 | patch: 00 lo hi (→ loop)
 꼬리 B: 38 03 | idle: 02 01 00 | patch: 00 lo hi (→ idle)   branch: 52 | 07 … | …

 ① 오더 직접 쓰기 ── 옵저버 추적기에 없는 건물이 끝 처리에 들어가 게임이 꺼진다
 ② 정식 경로     ── AI 스케줄러가 건물을 등록한 뒤 업그레이드·연구를 돌린다
 ③ patch 1바이트 ← 24 (stop)     ── 다음 통과 때 스레드 칸 반납, 같은 루프 스레드 전부 회수
 ④ patch 3바이트 ← 00 lo hi (goto) ── 새 칸 없이 branch로 갈아탄다
```

### ① 오더를 직접 쓰면 꺼지는 이유 — 옵저버 추적기
→ 개념 카드: [현재 오더](concepts/current-order.md)
리마스터에서는 업그레이드(오더 `76`, [Is Performing Upgrade](reference.md#dat-orders-76))와 기술 연구(오더 `75`, [Is Researching Technology](reference.md#dat-orders-75))가 끝날 때 옵저버 화면의 추적기에서 그 건물을 찾아 정리한다. 트리거로 [Main Order ID](reference.md#cunit-4d)에 `75`나 `76`을 바로 쓰면 추적기에 등록되지 않은 채 끝 처리에 들어가 빈 포인터를 읽고 게임이 꺼진다.

### ② 정식 경로로 업그레이드·연구 — 꼬리 바이트코드
→ 개념 카드: [AI 스크립트 버퍼와 동적 실행](concepts/aiscript-buf.md)
[AIScript pointer](reference.md#eud-68c104)가 가리키는 버퍼의 쓰기 가능한 꼬리에 `start_campaign`(`0x38`) → `start_town`(`0x03`) → `upgrade`(`0x07`, 레벨, 업그레이드 번호 2바이트, 우선순위) / `tech`(`0x08`, 기술 번호 2바이트, 우선순위)를 적는다. `"PB3F"`의 시작 위치만 0프레임 동안 꼬리로 돌리고 `RunAIScriptAt`으로 띄운다. 타운 명령이라 로케이션이 필요하다.
- 그러면 엔진의 AI 스케줄러(오더 [Script (Computer)](reference.md#dat-orders-156))가 건물을 정식 등록 경로로 태운다. 끝까지 마칠 때도, 진행 중에 건물이 부서질 때도 게임이 꺼지지 않는다.
- 연구 도중 아카데미가 부서져도 타운의 요청은 남아 있어, 새 아카데미가 생기면 같은 연구를 다시 시작해 끝낸다.
- 광물과 일꾼이 없는 타운에서는 엔진이 일꾼 보충 우선순위를 `150`으로 올려 일반 업그레이드 요청을 굶긴다. `start_campaign`을 꼭 앞에 두고 우선순위를 `151` 이상(시연은 `200`~`220`)으로 준다.

```eps
var cur = tailBase;
bwrite(aiBase + cur, 0x38); cur += 1;      // start_campaign: 일꾼 우선순위 가로채기 차단
bwrite(aiBase + cur, 0x03); cur += 1;      // start_town
bwrite(aiBase + cur + 0, 0x07);            // upgrade
bwrite(aiBase + cur + 1, 1);               //   레벨 1
bwrite(aiBase + cur + 2, 0); bwrite(aiBase + cur + 3, 0);  // 보병 방어력(0)
bwrite(aiBase + cur + 4, 210); cur += 5;   //   우선순위 > 150
bwrite(aiBase + cur + 0, 0x08);            // tech
bwrite(aiBase + cur + 1, 0); bwrite(aiBase + cur + 2, 0);  // 스팀팩(0)
bwrite(aiBase + cur + 3, 200); cur += 4;   //   우선순위 > 150
```

### ③ 1바이트 stop — 실행 중인 스레드의 칸을 돌려받는다
꼬리에 `wait 1`(`02 01 00`)과 `patch: goto loop`(`00 lo hi`)로 이루어진 루프를 깔아 두면, 실행 중인 AI 스레드는 2틱마다 patch 지점을 지난다.
- patch의 첫 바이트만 `0x24`(`stop`)로 덮으면 다음 통과 때, 곧 1~2틱 뒤에 그 스레드 칸이 빈 칸 목록으로 돌아간다.
- AI 스레드 칸은 모든 플레이어가 같이 쓰는 100칸뿐이다. `stop`으로 끝나는 스레드는 몇 번을 띄워도 칸이 쌓이지 않는다.
- 같은 루프를 도는 스레드는 1바이트 한 번으로 한꺼번에 끝난다. 이미 100칸을 다 채운 누수 스레드도 이렇게 일괄 회수하면 새 실행이 바로 다시 돈다.

```eps
function patchStopAt(off) {             // patch 첫 바이트 → stop
    bwrite(aiBase + off, 0x24);
    return 1;
}
function writeGotoAt(off, dstOff) {     // patch 3바이트 → goto dstOff
    if (dstOff >= 0xFFF0) return 0;     // 점프 위치는 16비트 안
    bwrite(aiBase + off + 0, 0x00);
    bwrite(aiBase + off + 1, dstOff & 0xFF);
    bwrite(aiBase + off + 2, (dstOff / 256) & 0xFF);
    return 1;
}
```

### ④ 3바이트 goto — 새 칸 없이 분기를 갈아 끼운다
patch 3바이트를 `00 <위치 하위> <위치 상위>`로 덮으면 `RunAIScript`를 다시 부르지 않고도 실행 중인 스레드가 곧바로 새 분기로 넘어간다. 칸을 하나도 더 쓰지 않는다. 시연의 새 분기는 `give_money`(`0x52`) 뒤에 U-238 탄 업그레이드(`16`)를 건다.

## 주의 사항
- **꼬리 버퍼는 모든 플레이어가 같이 쓴다.** `"PB3F"` 시작 위치는 `RunAIScriptAt` 직후 같은 틱에 원래 4바이트로 되돌린다. 플레이어마다 따로 멈추거나 갈아 끼우려면 patch 지점을 플레이어별로 따로 둔다. 스레드 칸과 그 결과는 동기 상태이므로 모든 클라이언트가 같은 프레임에 부른다.
- **광물 없는 타운에서는 테란 보병 공격력(`7`)이 조용히 빠진다.** 엔진의 AI 요청 거름이 요청 종류를 보지 않고 번호가 종족 일꾼 번호(SCV `7`, 드론 `41`)와 같은지만 비교해, 광물 없는 타운의 일꾼 상한(`0`)으로 잘라 버린다. 다른 업그레이드 번호(`0`, `16` 등)를 쓰거나 타운 반경 안에 광물을 둔다.
- **세 가지는 게임을 끝낸다.** `call`(`0x40`)과 `return`(`0x41`)을 같이 쓰기(전역 반환 칸 하나를 두고 충돌), 업그레이드·연구 중인 건물에 `GiveUnits`(옵저버 추적기 불일치), P9~P12(플레이어 번호 8 이상)에 `RunAIScript`(배열 범위 초과).
- **업그레이드·연구 명령은 컴퓨터 슬롯(P1~P8)에서만 돈다.** 사람 슬롯에서는 실행되지 않는다.
- **꼬리 안 점프 위치는 16비트(`0xFFF0` 미만) 안에 둔다.**
