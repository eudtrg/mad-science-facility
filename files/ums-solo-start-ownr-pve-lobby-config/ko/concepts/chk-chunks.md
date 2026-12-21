# CHK 청크와 맵 로드 순서

> 맵 파일 `scenario.chk`를 이루는 이름 붙은 구역들. 게임을 시작할 때 로더가 파일에 적힌 순서와 상관없이 정해진 순서로 읽어 메모리 표를 채운다.

```
scenario.chk = [이름 4B][길이 4B][내용] × 구역 수   (파일 안 순서는 자유)

대기실        VER · OWNR · SIDE · FORC  → 판본 · 슬롯 · 종족 · 세력
게임 시작 때  STRx → MTXM → THG2 → MASK → UNIx → UPGx → TECx
                            └ 여기서 만든 유닛은 업그레이드 0으로 태어남
              → PUNI → PUPx → PTEx → UNIT
                       │              └ 여기서 만든 유닛은 그 단계를 받음
                       └ 플레이어별 시작 단계 기록
첫 프레임 ──▶ 트리거가 처음 돌 때 표는 이미 다 차 있음
```

### 구역과 옮겨 가는 표
구역 하나는 4바이트 이름, 4바이트 길이, 내용이다. 로더는 구역마다 내용을 게임 메모리의 표로 옮긴다.
- UNIx는 [Weapons.dat - Damage Amount](../reference.md#eud-656eb0) 같은 능력치 표에, UPGx는 [Upgrades.dat - Mineral Cost Base](../reference.md#eud-655740) 같은 비용 표에 쓴다. 기본값 사용 표시가 0인 항목만 덮어쓴다.
- PUPx는 허용 단계 [SC Upgrades Available (0-45)](../reference.md#game-df98)와 시작 단계 [SC Upgrades Researched (0-45)](../reference.md#game-e1c0)·[BW Upgrades Researched (46-60)](../reference.md#game-1023c)를 채운다.
- MTXM은 지형 타일([Pointer to "MTXM" map tile data](../reference.md#eud-5993c4)), MASK는 처음 안개([Fog of War Masks](../reference.md#eud-657aa0)), MRGN은 [Location Table](../reference.md#game-eb70), OWNR·FORC는 [Player Slot Types](../reference.md#game-c4)·[Player's Force](../reference.md#game-e4c0)가 된다.
- UNIT과 THG2(스프라이트 배치)는 표가 아니라 실제 유닛을 만든다. UNIT의 Start Location 항목만 유닛 없이 [Start Locations](../reference.md#game-e630)에 들어간다.

### 고정 처리 순서
로더는 처리기 목록을 바깥에서, 파일의 구역 목록을 안쪽에서 돈다. 그래서 파일에 어떤 순서로 적혀 있든 위 그림 순서로 처리되고, 판본(VER 59·63·64·205·206)이 달라도 같다.
- 같은 이름의 구역이 여럿이면 처리기마다 다르다. MTXM·MASK·MRGN은 앞에서부터 덮어쓰고, UNIT은 구역마다 차례로 다 만들고, FORC는 매번 지운 뒤 다시 채운다.
- 판본 59·63·64는 원판 구역(UNIS·UPGS·UPGR 등)을 읽은 뒤 확장 구역을 덮는다. 205·206은 확장 구역만 읽는다.

### THG2와 UNIT 사이의 업그레이드
유닛은 만들어지는 순간 소유 플레이어의 업그레이드 단계를 읽어 이동·공격 속도 표시를 [Status Flags](../reference.md#cunit-dc)에 붙이고 [Flingy Top Speed](../reference.md#cunit-34)를 정한다.
- THG2에 플래그 0으로 적은 유닛은 PUPx보다 먼저 태어나 단계 0을 읽는다. UNIT 유닛은 PUPx 뒤라 시작 단계를 받는다.
- 속도는 그 뒤로 이 표시만 다시 읽는다. 그래서 같은 플레이어의 같은 유닛이 THG2 쪽은 느리고 UNIT 쪽은 빠른 채로 게임이 이어진다.

### 메모리 쓰기 없는 CHK 패치
로더가 첫 프레임 전에 표를 다 채우므로, 맵 파일의 구역만 고쳐도 능력치·비용·시작 업그레이드·배치가 바뀐다. 트리거는 메모리에 한 번도 쓰지 않고, EUD 트리거가 없는 맵에서도 위의 THG2·UNIT 차이까지 그대로 얻는다.

## 주의 사항
- **에디터에서 다시 저장하면 비표준 값이 덮이거나 잘릴 수 있다.** 에디터는 자기가 아는 꼴로 구역을 다시 쓴다. 중복 구역, 짧은 구역, 꺼진 속성 비트 자리의 값, THG2 유닛 항목은 마지막 빌드 단계에서 넣고 결과 파일을 다시 검사한다.
- **확장 구역 기준으로 고친다.** 판본 205·206은 UNIx·UPGx·PUPx만 읽고 이 셋이 꼭 있어야 한다. 원판 구역만 고치면 반영되지 않는다.
- **정해진 길이가 틀리면 맵이 안 열린다.** UNIx 4,168B, UPGx 794B, PUPx 2,318B, MRGN 5,100B(판본 59는 1,280B)다.
- **THG2 쪽 차이는 단계를 다시 받으면 풀린다.** 연구 완료와 소유권 이전(GiveUnits·마인드 컨트롤)이 표시를 다시 붙인다. 시작 단계와 최대 단계를 같게 잠그고 소유권을 넘기지 않는다.
