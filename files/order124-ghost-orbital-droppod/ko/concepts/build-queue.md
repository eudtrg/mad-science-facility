# 생산 대기열

> 건물이 만들 유닛 번호를 차례로 담는 다섯 칸. 버튼 클릭이 모든 플레이어에게 같은 번호로 들어오므로 입력 채널로도 쓴다.

```
생산·변태 버튼 클릭 ──▶ 요구 조건 통과 · 광물·가스 차감
                          │
                          ▼
   Build Queue 1~5   [ 7 | 7 | 228 | 228 | 228 ]     빈 칸은 228
                       ▲
                       Build Queue Slot (맨 앞 칸 0~4)
                          │  생산 시작: 보급 차감 · 숨은 유닛 → Unit beingBuilt
                          ▼
                    완성 → 칸을 228로 비우고 다음 칸으로

비건물 영웅의 채널 버튼 ──▶ 칸에 번호가 들어옴 ──▶ 트리거가 읽고 비움 = 스킬 입력
```

### 다섯 칸과 맨 앞 칸
[Build Queue 1](../reference.md#cunit-98)부터 [Build Queue 5](../reference.md#cunit-a0)까지 2바이트 칸 다섯 개에 유닛 번호(0~227)가 들고, 빈 칸은 `228`이다.
- [Build Queue Slot](../reference.md#cunit-a4)은 지금 맨 앞 칸의 번호(0~4)다. 칸은 돌아가며 쓰이므로 1번 칸이 늘 맨 앞은 아니다.
- 변태도 같은 칸을 쓴다. 변태하는 동안 [Unit Type](../reference.md#cunit-64)은 잠시 원래 종류로 남고, 목표 종류는 이 칸에 있다.

### 번호가 들어가고 나가는 때
- 버튼을 누르면 요구 조건을 보고 [Units.dat - Mineral Cost](../reference.md#eud-663888)·[Units.dat - Gas Cost](../reference.md#eud-65fd00)를 깎은 뒤 번호를 넣는다. 생산 명령으로 넣을 수 있는 번호는 0~105다.
- 생산을 시작할 때 [Units.dat - Supply Used](../reference.md#eud-663ce8)만큼 보급을 보고, 숨은 유닛을 만들어 [Unit beingBuilt](../reference.md#cunit-ec)에 건다. 이미 들어간 번호는 요구 조건을 다시 보지 않는다.
- 플레이어가 취소하면 엔진이 그 칸의 비용을 돌려준다. 트리거가 칸에 `228`을 쓰면 돌려주지 않는다.

### 비건물 영웅의 입력 채널
영웅의 버튼셋에 생산 버튼을 넣고, 버튼이 가리키는 채널 유닛(0~105)의 [Units.dat - Dat Requirement Offset](../reference.md#eud-660a70)을 늘 참인 항목으로 둔다. 클릭은 게임 명령으로 모든 플레이어에게 같이 들어와 칸에 번호로 남는다.
- 트리거가 매 프레임 Build Queue 1을 읽어 번호에 맞는 스킬을 쓰고, 그 칸을 `228`로, Build Queue Slot을 `0`으로 되돌린다.
- 영웅 종류의 [Units.dat - Group Flags](../reference.md#eud-6637a0)에 저그 비트 `0x01`을 켠다. 비건물 유닛은 생산을 시작하지 않아 숨은 유닛이 생기지 않고 지금 오더도 끊기지 않으며, 다섯 칸이 클릭 순서대로 쌓이는 선입력 줄이 된다. 다섯 칸이 차면 버튼이 저절로 숨는다. 저그 비트를 켜지 않으면 칸을 `228`로 비울 때 질럿 같은 유닛은 본체 그림이 깨진다.

## 주의 사항
- **채널 유닛의 광물·가스·보급은 `0`으로 둔다.** 누르는 순간 비용이 빠지고 트리거로 비운 칸은 돌려받지 못한다. 비용을 남긴 채 칸을 쌓아 두면 플레이어가 취소로 비용을 돌려받고 입력도 사라진다.
- **번호만 비우면 이미 시작한 생산이 끝까지 간다.** 남은 시간이 다 되면 [Unit beingBuilt](../reference.md#cunit-ec)의 숨은 유닛이 완성돼 나온다. 그 유닛도 [Main Order ID](../reference.md#cunit-4d) `0`이나 `KillUnit`으로 같이 치운다.
- **변태 칸에 228 이상을 쓰면 게임이 곧 꺼진다.** 0~227만 쓴다.
- **Build Queue Slot은 [Uniqueness Identifier](../reference.md#cunit-a5)·[Secondary Order ID](../reference.md#cunit-a6)와 같은 4바이트에 붙어 있다.** 4바이트로 쓸 때는 마스크로 다른 칸을 지킨다.
