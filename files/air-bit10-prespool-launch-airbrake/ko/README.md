# 출발하자마자 최고 속도로 나는 공중 유닛

## 영상 설명
위 줄은 원판, 아래 줄은 이 기법을 쓴 공중 유닛이다. 화면 글씨는 최고속 대비 지금 속도(%)와 출발 뒤 간 거리다.

- 1막: 서 있는 동안 아래 줄 발키리·아비터의 속도만 100%로 차고 위치는 그대로다. 같이 출발시키면 아래 줄이 처음부터 최고속으로 튀어 나가 크게 앞서고, 도착한 뒤 되돌아갈 때도 다시 바로 최고속으로 출발한다.
- 2막(`[K]`): 발키리 두 기가 최고속으로 날다가 아래 기체만 에어브레이크를 켜 0까지 부드럽게 감속한다. 정지 명령을 받으면 예열이 풀리고, 다시 켜면 또 예열된다.
- 3막(`[L]`): 발키리·배틀크루저로 예열, 발진, 에어브레이크, 원복을 차례로 돌려 본다.

## 개념
```
 Movement Flags (유닛 한 기의 1바이트)
   0x10·0x20 둘 다 꺼짐 ── 서 있는 유닛의 속도를 0으로 묶는다 (원판)
   0x10 켬              ── 묶지 않고 가감속 단계로 내려간다
        │
        ▼
 ① 제자리 예열  ── 0x40 꺼짐: 매 프레임 가속해 최고속까지 채운다 · 이동 비트가 꺼져 있어 제자리
        │
        ▼ 이동 명령
 ② 로켓 발진    ── 첫 프레임에 이미 최고속 · 도착해도 비트와 속도가 남아 다음 출발도 바로 최고속
        │
        ▼ 비행 중 0x40 추가
 ③ 에어브레이크 ── 도착 접근 구간에서 감속이 다시 살아나 0까지 부드럽게 줄어든다
```

### ① 제자리 예열 — 서 있는 동안 속도를 채운다
→ 개념 카드: [flingy](concepts/flingy.md)

공중 flingy 이동 갱신은 먼저 [Movement Flags](reference.md#cunit-20)의 `0x30`을 본다. 두 비트가 모두 꺼져 있을 때만 서 있는 유닛의 속도를 `0`으로 묶는다. `0x10`을 켜면 이 묶음을 건너뛰고 가감속 단계로 내려간다.
- 이어서 `0x40`을 본다. 꺼져 있으면 가속 처리가 매 프레임 [Flingy Acceleration](reference.md#cunit-48)만큼 [Current Speed 1](reference.md#cunit-38)·[Move Speed](reference.md#cunit-3c)를 [Flingy Top Speed](reference.md#cunit-34)까지 올린다.
- 이때 이동 중 비트(`0x02`)는 꺼져 있어서 좌표는 한 픽셀도 움직이지 않는다.
- 전역 표는 한 바이트도 건드리지 않고, 매 프레임 도는 트리거도 필요 없다.

```eps
function armAirPrespool(u) {          // 예열·발진: 0x10 켬, 0x40 끔
    if (isAirPhysicsReady(u) == 0) return 0;
    var f = bread(u + 0x20);
    bwrite(u + 0x20, (f & 0xBF) | 0x10);
    return 1;
}

function setAirbrake(u) {             // 비행 중 에어브레이크: 0x10 + 0x40
    if (isAirPhysicsReady(u) == 0) return 0;
    bwrite(u + 0x20, bread(u + 0x20) | 0x50);
    return 1;
}
// 원복: bwrite(u + 0x20, bread(u + 0x20) & 0xAF);
```

### ② 로켓 발진 — 첫 프레임부터 최고속
이동 오더([Ignore (Normal)](reference.md#dat-orders-6))가 들어가 이동 중 비트가 켜지는 첫 프레임에 속도는 이미 최고속이다. 발키리처럼 가속도가 낮은 유닛도 가속 구간을 통째로 건너뛰고 바로 최고속으로 출발한다.
- 발키리는 출발 뒤 24프레임 동안 원판 70픽셀 대신 151픽셀을 간다.
- 목적지에 닿는 경로([Ignore (Normal)](reference.md#dat-orders-6) → [Guard (Normal)](reference.md#dat-orders-2) → [Guard (Player)](reference.md#dat-orders-3))는 정지 플래그 정리를 부르지 않는다. 최고속에서 바로 멈춘 뒤에도 `0x10`과 최고속이 남아 왕복할 때마다 다시 바로 튀어 나간다.

### ③ 에어브레이크 — 도착 전에 부드럽게 감속
비행 중 `0x40`을 같이 켜면(`0x50`) 도착 접근 구간에서 감속 처리가 다시 살아난다. `0x40`이 꺼진 상태처럼 최고속에서 바로 멈추지 않고, 속도가 `0`까지 부드럽게 줄어든다.
- 다시 예열 상태로 돌리려면 `0x40`만 끄고 `0x10`은 둔다.
- 원판으로 돌리려면 `0x10`과 `0x40`을 같이 끈다(`& 0xAF`).

## 주의 사항
- **flingy로 움직이는 공중 유닛에만 쓴다.** 살아 있는지([HP](reference.md#cunit-08)·[Sprite](reference.md#cunit-0c)·[Main Order ID](reference.md#cunit-4d)), 공중인지([Status Flags](reference.md#cunit-dc) `0x04`), flingy 이동인지([Flingy Movement Type](reference.md#cunit-27) `0`), [Flingy Acceleration](reference.md#cunit-48)과 [Flingy Turn Radius](reference.md#cunit-22)가 1 이상인지 모두 확인하고 켠다.
- **정지·홀드·교전하면 꺼진다.** [Stop](reference.md#dat-orders-1), [Hold Position (Normal)](reference.md#dat-orders-107)을 받거나 적 무기 사거리에 들어가면 엔진이 정지 정리에서 `0x10`과 `0x40`을 같이 지운다. 그 뒤에 다시 발진시키려면 다시 켠다.
- **이동 플래그 말고 다른 내부 칸은 건드리지 않는다.** [Order Queue Head](reference.md#cunit-74), [AI Data](reference.md#cunit-134), 스프라이트의 [Elevation Level](reference.md#csprite-0d)·[Draw Flags](reference.md#csprite-0e)는 읽지도 쓰지도 않는다.
- **동기 구간에서 켠다.** 유닛 이동이 바뀌는 값이라 로컬 분기 안에서 쓰면 클라이언트마다 위치가 달라진다.
