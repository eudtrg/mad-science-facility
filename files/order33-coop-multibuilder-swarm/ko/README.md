# 여럿이 함께 짓는 건물 한 채

## 영상 설명
- 왼쪽 SCV 1기가 사령부를 짓는 동안, 오른쪽 사령부에는 SCV 2·프로브 2·드론 2가 함께 붙어 여섯 배 빠르게 끝낸다. SCV는 용접 불꽃, 프로브는 빔, 드론은 작업 동작을 원판 그대로 보여 준다.
- 동맹인 두 플레이어의 일꾼 10기가 사령부 하나를 같이 지어 열 배 빠르게 끝낸다. 방벽 너머 528픽셀 떨어진 배틀크루저 4기는 제자리에 떠 있는 채로 스타포트를 완성한다.
- 넥서스와 컴샛 스테이션은 여럿이 빨리 짓다가 끝나기 직전에 보조 건설자가 빠지고, 워프 섬광과 애드온 완성이 정상으로 나온다. 짓던 보급고가 부서지면 붙어 있던 일꾼이 모두 작업을 접고 대기로 돌아간다.

## 개념
```
 Is Building (SCV) 오더 33 ── 매 프레임 대상 건물 완공 비트 확인 → 상태 분기
        │
        ├─ 상태 0 → 2 : 건물로 다가감 → 상태 2에서 "이미 다른 건설자가 있나?" 보고 있으면 취소
        │
 ① 상태 7·4 ──── 상태 2를 건너뛰고 바로 건설 반복 → 소유자도 안 봄 → 여럿·동맹·3종족 동시 건설
 ② 상태 1  ──── 쓰이지 않는 빈 칸 → 이동·작업 동작 없이 건설 진행으로 점프 → 비일꾼 원격 건설
        │
        ▼ 테란 본건물은 그대로 완공, 그 밖의 건물은
 ③ 조기 해제 ── 남은 시간이 (보조 수 + 1) 이하면 보조 건설자의 대상 칸을 비운다
```

### ① 상태 7·4 — 혼자만 짓게 하는 잠금을 건너뛴다
→ 개념 카드: [현재 오더](concepts/current-order.md)

[Is Building (SCV)](reference.md#dat-orders-33)는 매 프레임 대상 건물의 완공 비트를 본 뒤 [Main Order State](reference.md#cunit-4e)로 갈라진다. 보통 SCV는 상태 0에서 건물로 다가가 상태 2로 넘어가는데, 대상 건물의 건설자 칸([Connected Unit](reference.md#cunit-80))에 이미 다른 일꾼이 있는지 보고 있으면 오더를 취소하는 검사는 이 상태 2에만 있다.
- 상태를 곧장 `7`이나 `4`로 쓰면 이 검사를 건너뛰고 건설 반복으로 들어간다. 이 반복은 소유자가 같은지도 보지 않는다. 그래서 동맹 플레이어의 일꾼, 프로브, 드론도 매 프레임 대상 건물의 남은 건설 시간을 1씩 줄이고 체력을 올린다. 붙은 수가 곧 배속이다.
- 상태 7은 일꾼 작업 동작(애니메이션 15)을 재생하므로 SCV·프로브·드론 모두 원판 용접·작업 연출이 그대로 나온다.
- 미완성 건물은 원판 착공 오더([Build (SCV)](reference.md#dat-orders-30), [Build (Probe)](reference.md#dat-orders-31), [Place Add-On](reference.md#dat-orders-36))로 시작한 것이어야 한다. 트리거로 만든 완성 건물에는 붙이지 않는다.

건설자 한 기마다 딱 한 번, 세 칸만 쓴다.

```eps
// 건설자 u를 미완성 건물 bldg에 붙인다 (일꾼 7·4, 비일꾼 1)
function assignCoopBuilder(u, bldg, state) {
    if (isCompleted(bldg) == 1) return 0;
    const isWorker = isWorkerWithAnim15(u);    // SCV·드론·프로브만
    if (state != 1 && isWorker == 0) return 0;
    dwwrite(u + 0x5C, bldg);   // Order Target Unit: 함께 지을 건물
    bwrite(u + 0x4E, state);   // Main Order State
    bwrite(u + 0x4D, 33);      // Main Order ID: Is Building (SCV)
    return 1;
}
```

### ② 상태 1 — 비일꾼이 제자리에서 원격으로 짓는다
분기표의 상태 1은 원래 쓰이지 않는 빈 칸이다. 이동도 작업 동작도 부르지 않고 곧바로 건설 진행 코드로 넘어간다.
- 배틀크루저가 맵 반대편에 가만히 떠 있어도 1픽셀도 움직이지 않고 건설을 진행한다.
- 완공 때는 작업을 마치는 애니메이션 12만 부르고 대기로 돌아온다. 이 동작은 배틀크루저·마린 같은 대부분 비일꾼에 선언돼 있지만, 시즈 모드 탱크(`25`, `30`)와 에그·코쿤·러커 알(`36`, `59`, `97`)에는 없다.

### ③ 조기 해제 — 완공 처리가 두 번 돌지 않게 빼 준다
테란 본건물([Building Is Constructed (Terran)](reference.md#dat-orders-44), 애드온 아님)은 붙여 둔 뒤 손대지 않아도 완공까지 자동으로 진행된다. 같은 프레임에 여러 건설자가 돌아도 처음 끝낸 쪽이 완공 비트를 켜면 나머지는 오더 입구에서 바로 빠져나가 완공이 두 번 나지 않는다.

테란 애드온, 프로토스 워프 건물([Building Is Constructed (Protoss)](reference.md#dat-orders-48)), 저그 변태 건물([Zerg Build Self](reference.md#dat-orders-45))은 다르다. 매 프레임 대상 건물의 [Remaining Build Time](reference.md#cunit-ac)을 보고 `(보조 건설자 수 + 1)` 이하가 되면 보조 건설자의 [Order Target Unit](reference.md#cunit-5c)을 `0`으로 비운다.
- 오더 33은 같은 프레임에 빈 대상을 알아채 작업 동작을 끄고 대기로 돌아간다. 애드온의 부모 건물 칸([Connected Unit](reference.md#cunit-80))은 건드리지 않으므로 애드온과 본건물 연결은 그대로다.
- 애드온인지는 [Unit Type](reference.md#cunit-64)이나, 부모 건물의 [Secondary Order ID](reference.md#cunit-a6)가 [Build Add-On](reference.md#dat-orders-37)인지로 가린다. 완공 여부는 [Status Flags](reference.md#cunit-dc)의 비트 0으로 본다.

```eps
// 끝나기 직전에 보조 건설자를 뺀다
var th = helperCount + 1;
if (th < 2) th = 2;
if (isCompleted(bldg) == 1 || wread(bldg + 0xAC) <= th) {
    dwwrite(builder + 0x5C, 0);   // Order Target Unit을 비우면 바로 대기로 복귀
}
```

## 주의 사항
- **애드온·프로토스·저그 건물은 꼭 조기 해제한다.** 애드온은 부모 건물의 [Build Add-On](reference.md#dat-orders-37)이 완공 여부를 다시 묻지 않고 완공 처리를 한 번 더 불러 완공 수 표가 2씩 오른다. 프로토스 건물은 워프 섬광과 실드 마감이, 저그 건물은 변태와 크립 확산이 빠진다.
- **상태 7·4는 SCV(`7`)·드론(`41`)·프로브(`64`)에만 쓴다.** 원판 작업 애니메이션 15가 선언된 유닛은 이 셋뿐이다. 배틀크루저나 마린을 상태 7·4에 넣으면 선언되지 않은 동작을 읽어 스프라이트가 굳는다. 비일꾼은 반드시 상태 1만 쓰고, 애니메이션 12가 없는 유닛에는 시키지 않는다(완공 순간 바위가 생기거나 그림이 깨진다).
- **비일꾼에게 자기 소유 가스 건물을 짓게 하지 않는다.** 리파이너리(`110`)·익스트랙터(`149`)·어시밀레이터(`157`)가 대상이다. 완공 뒷처리에 일꾼 검사가 없어, 같은 소유자의 가스 건물을 끝낸 유닛은 [Move to Harvest](reference.md#dat-orders-79)로 넘어간다. 일꾼이면 원판처럼 채취를 시작하지만, 캐리어·리버 같은 유닛은 내부 칸이 오염된다.
- **짓던 건물이 부서지면 엔진이 오더 대상을 0으로 정리한다.** 다음 프레임에 모든 보조 건설자가 작업을 접고 [Guard (Normal)](reference.md#dat-orders-2)로 돌아오므로 따로 회수할 필요는 없다.
- **전역 데이터는 쓰지 않는다.** 건설자 유닛의 세 칸만 바꾸므로 원판 건설과 다른 플레이어에는 영향이 없다.
