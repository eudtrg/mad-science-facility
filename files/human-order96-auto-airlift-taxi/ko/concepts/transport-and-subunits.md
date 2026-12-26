# 탑승 칸과 보조 유닛

> 유닛 둘을 잇는 원판 연결 세 가지. 수송선·벙커와 탄 유닛, 탱크·골리앗의 본체와 포탑, 캐리어·리버와 격납물.

```
수송선·벙커                              탄 유닛
  Loaded Unit Index 1~8  ◀── 번호 ──      Connected Unit ──▶ 수송선·벙커
  Transport Space Provided  ≥  합  ◀──    Transport Space Required
                  ▲ Move/Enter Transport 오더로 탄다

본체 (탱크·골리앗)  ◀── Sub Unit ──▶  포탑        서로 가리킨다
  포탑 종류: Units.dat - Subunit 1

캐리어·리버   In Hangar Count (안) · Out Hangar Count (밖)
              다른 종류에게는 다른 뜻인 공용 칸
```

### 탑승 연결
[Move/Enter Transport](../reference.md#dat-orders-92) 오더에 [Order Target Unit](../reference.md#cunit-5c)으로 수송선을 주면 탄다. 연결은 두 유닛에 나뉘어 적힌다.
- 탄 유닛: [Connected Unit](../reference.md#cunit-80)이 수송선·벙커를 가리킨다. [Status Flags](../reference.md#cunit-dc)에는 수송선·벙커 어느 쪽에 타도 `0x40`이 켜지고 벙커 같은 건물에 타면 `0x20`이 더 켜지므로, 벙커 탑승을 흉내 내려면 두 비트를 다 켜야 하차가 된다.
- 수송선: [Loaded Unit Index 1](../reference.md#cunit-b0)부터 8칸에 탄 유닛을 가리키는 2바이트 번호가 찬다. 포인터가 아니다.
- 공간: 타는 유닛들의 [Units.dat - Transport Space Required](../reference.md#eud-664410) 합이 [Units.dat - Transport Space Provided](../reference.md#eud-660988)를 넘지 않아야 한다.
- 상태창은 수송선의 탑승 칸을 보고, 하차는 탄 유닛의 Connected Unit·탑승 비트·소유자를 본다. 수송선이 죽으면 엔진이 탄 유닛도 같이 정리하지만, 벙커는 안의 유닛이 밖으로 나오고 내릴 자리가 없는 유닛만 죽는다.

### 본체와 포탑
[Units.dat - Subunit 1](../reference.md#eud-6607c0)에 포탑 종류가 적힌 유닛은 만들 때 유닛 칸 2개를 이어 잡는다. 본체와 포탑의 [Sub Unit](../reference.md#cunit-70)이 서로를 가리킨다.
- 포탑 종류는 [Units.dat - Advanced Flags](../reference.md#eud-664080)의 `0x10`이 켜져 있어 클릭·드래그로 잡히지 않고, 고르면 본체가 잡힌다.
- 포탑은 본체를 따라간다. 포탑의 방향을 직접 써도 엔진이 본체에 맞춰 다시 쓴다. 오더는 본체가 기본 대기 오더로 돌아갈 때 덮이지만, 본체와 포탑의 Status Flags `0x1000`을 켜 두면 포탑의 오더가 제대로 돈다.

### 격납고
[Carrier/Reaver - In Hangar Count](../reference.md#cunit-c8)는 안에 있는 수, [Carrier/Reaver - Out Hangar Count](../reference.md#cunit-c9)는 나가 있는 수다. 각 1바이트다.
- 하나가 나가면 안 −1·밖 +1, 돌아오면 반대다. 스캐럽은 돌아오지 않고 터질 때 밖 수가 준다.
- 격납물 쪽은 [Scarab/Interceptor - In Hangar](../reference.md#cunit-cc)에 안(`0`)·밖(`1`)을 적는다.
- 두 칸은 공용 칸이다. 같은 자리가 건물에선 연구·업그레이드 종류, 일꾼에선 캐는 대상이라, 캐리어·리버가 아닌 유닛의 값은 격납 수가 아니다.

## 주의 사항
- **탑승 연결은 두 유닛에 나뉘어 있다.** 한쪽만 고치면 상태창과 하차가 서로 다른 쪽을 따른다. `0x20`을 실제 탑승 없이 켜면 쏠 때 게임이 꺼진다.
- **포탑이 딸린 유닛은 빈 유닛 칸이 2개 있어야 생긴다.** 1개뿐이면 본체도 포탑도 생기지 않는다.
- **격납 수만 써서는 격납물이 생기지 않는다.** `ModifyUnitHangarCount`로 채운다. 밖 수를 실제보다 크게 쓰면 그 캐리어가 죽을 때 게임이 꺼진다.
- **격납고 칸을 다른 종류의 뜻으로 남기지 않는다.** 종류를 잠시 바꿔 격납을 빌렸으면, 원래 종류가 그 자리를 자기 뜻으로 읽기 전에 정리한다.
