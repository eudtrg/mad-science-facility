# 먼 거리로 인터셉터를 내보내는 캐리어

## 영상 설명
- `[J]`: 45타일 떨어진 적 전초기지를 두고 원판 캐리어는 인터셉터를 내보내지 않는다. 정지 요새로 만든 캐리어는 제자리에서 꼼짝하지 않은 채 인터셉터를 차례로 내보내 표적을 부순다.
- `[K]`: 멀리서 싸우던 인터셉터들이 모함의 비트 하나를 끄자 돌아온다. 이어 움직이는 표적이 캐리어 방향과 반대로 도망가면 인터셉터가 계속 쫓고, 같은 방향으로 도망가면 끈이 끊겨 돌아온다.
- `[L]`: 순항 모드 캐리어가 날아가면서 멀리 있는 표적에 인터셉터를 내보낸다. 옆의 원판 캐리어는 내보내지 않는다.

## 개념
```
 인터셉터 발진 검사 (기본 256px) ─┐
 인터셉터 귀환 검사 (기본 320px) ─┴─▶ + 모함의 정지 거리 보너스
                                         │ Movement Flags 0x02가 켜져 있으면
                                         ▼
 ① 보너스 = Move Speed² ÷ (2 × Flingy Acceleration) >> 8
            속도 1024 · 가속도 1 → +2,048px
                                         │
 ② 정지 요새  ── Movement State 6: 제자리 고정, 발진 정리가 0x02를 지우지 않아 보너스가 남는다
 ③ 긴급 회수  ── 0x02 하나만 끄면 보너스 0 → 끈 밖의 인터셉터가 돌아온다
 ④ 순항 모드  ── Movement State 0 + 가속도 1: 날아가는 동안 최대 +1,421px
```

### ① 정지 거리 보너스 — 발진과 귀환이 같은 값을 더한다
→ 개념 카드: [탑승 칸과 보조 유닛](concepts/transport-and-subunits.md)
- 캐리어가 인터셉터를 내보낼지 보는 사거리 검사(기본 256픽셀)와, 인터셉터가 모함에서 너무 멀어졌는지 보는 귀환 검사(기본 320픽셀)는 둘 다 모함의 정지 거리 보너스를 구해 기본값에 더한다. 거리는 두 유닛의 충돌 상자 사이로 잰다.
- 모함의 [Movement Flags](reference.md#cunit-20) `0x02`(비트 1)가 켜져 있으면 보너스는 `Move Speed² ÷ (2 × Flingy Acceleration) >> 8`이다. [Flingy Acceleration](reference.md#cunit-48) `1`, [Move Speed](reference.md#cunit-3c) `1024`를 넣으면 정확히 `+2,048`픽셀(64타일)이 더해진다.
- 그래서 발진 판정은 256에서 2,304픽셀(8→72타일), 귀환 판정은 320에서 2,368픽셀(10→74타일)이 된다. 중심 사이 거리로는 두 유닛 크기만큼 더 멀다.
- 캐리어 한 기의 칸만 쓰고 전역 표는 한 바이트도 바꾸지 않으며, 매 프레임 루프도 없다. 다른 캐리어는 원판 그대로다.

### ② 정지 요새 — 이동 상태 6으로 보너스를 묶어 둔다
→ 개념 카드: [flingy](concepts/flingy.md)
- 캐리어가 인터셉터를 내보낼 때 부르는 정지 정리는 Movement Flags의 비트 4·5·6만 지우고 비트 1은 남긴다.
- 여기에 [Movement State](reference.md#cunit-97) `6`을 더하면 공중 감속 갱신이 멈춰 캐리어가 제자리에 0픽셀로 고정되고, 보너스가 루프 없이 계속 남는다.
- 출격은 바로 시작되지만 인터셉터는 한 기씩 차례로 나간다. 정지해 기다릴 때는 [Main Order ID](reference.md#cunit-4d)에 [Hold Position (Carrier)](reference.md#dat-orders-57)를 줄 수 있다.

```eps
function armCarrierFortress(u, accel, speed2, dir) {
    if (isCarrierAlive(u) == 0) return 0;            // 캐리어·간트리서, 공중, 살아 있음
    var safeAccel = clampAccel(accel);               // 1 이상 (0으로 나누기 방지)
    var safeSpeed = clampSpeed2(speed2);             // 2048 이하 (가속도 1에서 +8,192px, 맵 전체 범위)
    bwrite(u + 0x97, 6);                             // Movement State: 정지 요새
    wwrite(u + 0x48, safeAccel);                     // Flingy Acceleration
    dwwrite(u + 0x3C, safeSpeed);                    // Move Speed
    bwrite(u + 0x23, dir & 0xFF);                    // Velocity Direction 1: 전선 반대쪽
    bwrite(u + 0x20, (bread(u + 0x20) & 0xEF) | 0x02); // 비트 4 끄고 비트 1 켜기
    return 1;
}
```

### ③ 긴급 회수 — 0x02 하나만 끈다
→ 개념 카드: [현재 오더](concepts/current-order.md)
- 교전 중 모함의 Movement Flags에서 `0x02`만 끄면(`& 0xFD`), 인터셉터의 다음 귀환 검사에서 보너스가 0으로 떨어져 끈이 10타일로 줄어든다.
- 그 밖에서 [Move&Attack (Interceptor)](reference.md#dat-orders-64)로 싸우던 인터셉터들이 곧바로 [Return To Parent (Interceptor)](reference.md#dat-orders-69)로 바뀌어 모함으로 돌아온다. 다시 켜면 끈이 다시 늘어난다.

```eps
function cutLeashRecall(u) {
    if (isCarrierAlive(u) == 0) return 0;
    bwrite(u + 0x20, bread(u + 0x20) & 0xFD);        // 비트 1만 끈다
    return 1;
}
```

### ④ 순항 모드 — 날면서 멀리 내보낸다
- [Movement State](reference.md#cunit-97)를 `0`으로 돌려 일반 비행을 되살리고 [Flingy Acceleration](reference.md#cunit-48) `1`만 남기면, 캐리어가 최고 속도(853)로 나는 동안 최대 `+1,421`픽셀(44타일)의 보너스가 살아 있다. 이동하면서도 멀리 출격한다.
- 원판으로 되돌릴 때는 이동 상태 `0`, 가속도 `27`로 쓴다.

## 주의 사항
- **같은 방향으로 도망가는 이동 표적에는 끈이 끊긴다.** 표적이 움직이면서 캐리어의 [Velocity Direction 1](reference.md#cunit-23)과 ±46.4도(`0x21` 미만) 안쪽 같은 방향으로 도망가면, 엔진이 보너스를 0으로 건너뛰어 끈이 바로 10타일로 끊긴다. 서 있는 표적이나 반대 방향 교전에서는 유지되므로, 움직이는 표적을 상대할 때는 Velocity Direction 1을 전선 반대 방향으로 맞춘다.
- **정지 요새 캐리어는 스스로 보지 못한다.** 이동 상태 6에서는 캐리어 자체 시야가 0타일이 된다. 멀리 있는 표적을 비춰 줄 옵저버나 정찰 유닛이 꼭 있어야 한다.
- **가속도와 속도 범위를 지킨다.** Flingy Acceleration은 1 이상(0이면 0으로 나눠 게임이 꺼진다), Move Speed는 2048 이하(이 값으로도 맵 전체가 닿는다)로 자른다. [Order Queue Head](reference.md#cunit-74), [AI Data](reference.md#cunit-134), 스프라이트의 [Elevation Level](reference.md#csprite-0d)·[Draw Flags](reference.md#csprite-0e)는 건드리지 않는다.
- **공중 제자리 속도 예열 기법과는 같이 쓸 수 없다.** 캐리어가 인터셉터를 내보낼 때 엔진이 Movement Flags 비트 4(`0x10`)를 지운다.
