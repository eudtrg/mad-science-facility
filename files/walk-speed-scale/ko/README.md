# 유닛마다 다른 걷는 속도

## 영상 설명
마린 다섯 기가 0.25배, 0.5배, 1배, 1.5배, 2배 속도로 나란히 걷는다. 화면 글씨는 24프레임 동안 걸은 거리(24 / 48 / 96 / 140 / 192픽셀)를 보인다.

## 개념
```
 ① 이동 방식 바꾸기 ── 걷기 애니메이션이 정하던 이동 거리를 최고 속도 값이 정하게 한다
        │
        ▼
 ② 한 기만 속도 쓰기 ── 그 유닛의 최고 속도에 원하는 값을 쓴다
```

### ① 이동 방식 바꾸기 — 최고 속도가 먹히게 한다
→ 개념 카드: [flingy](concepts/flingy.md)
마린·저글링·질럿 같은 걷는 유닛은 [Flingy Movement Type](reference.md#cunit-27)이 `2`다. 이때는 걷기 애니메이션의 `move` 명령이 프레임마다 갈 거리를 정해서, [Flingy Top Speed](reference.md#cunit-34)만 바꿔서는 빨라지지 않는다.
- [Flingy Movement Type](reference.md#cunit-27)을 `1`로, [Flingy Acceleration](reference.md#cunit-48)을 가장 큰 `0x7FFF`로 바꾼다. 그러면 엔진이 `move` 대신 [Flingy Top Speed](reference.md#cunit-34)로 이동 거리를 계산한다.

### ② 한 기만 속도 쓰기 — 같은 종류의 다른 유닛은 그대로다
- [Flingy Top Speed](reference.md#cunit-34)는 `프레임당 픽셀 × 256`이다. 마린 기본값은 `1024`(프레임당 4픽셀)이고, `256`이면 0.25배, `2048`이면 2배다.
- 이 칸은 유닛 하나에만 있는 값이라 같은 종류의 다른 유닛 속도는 바뀌지 않는다. 매 프레임 다시 쓸 필요도 없다.
- 유닛을 만들기 직전에 [First Empty Unit](reference.md#eud-628438)을 읽어 두면 그 유닛의 주소가 된다.

```eps
// u: 걷는 유닛 한 기의 주소, speedPx256: 프레임당 픽셀 × 256
function setWalkSpeed(u, speedPx256) {
    bwrite(u + 0x27, 1);           // Flingy Movement Type: 2 -> 1
    wwrite(u + 0x48, 0x7FFF);      // Flingy Acceleration: 최대
    dwwrite(u + 0x34, speedPx256); // Flingy Top Speed: 한 번만 쓴다
}
```

## 주의 사항
- **방향을 거꾸로 틀 때 처음 24프레임쯤은 느리게 출발할 수 있다.** 회전과 감속 계산 때문이다.
- **걷기 애니메이션 빠르기는 그대로다.** 이동 거리만 [Flingy Top Speed](reference.md#cunit-34)를 따른다.
