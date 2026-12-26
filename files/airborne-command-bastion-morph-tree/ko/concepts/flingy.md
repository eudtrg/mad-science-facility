# flingy

> 유닛이 어떤 모습으로 어떻게 움직이는지를 묶어 둔 번호. 유닛 종류는 flingy 하나를 가리키고, flingy가 모습(스프라이트)과 이동 값을 정한다.

```
Units.dat - Graphics (Flingy ID) ──▶ Flingy.dat 한 줄
                                       ├─ Sprite          모습
                                       └─ 이동 값          Top Speed · Acceleration · Halt Distance
                                                          Turn Radius · Movement Control
        │
        ▼ 유닛이 생길 때
  그 유닛의 칸으로 복사된다: Flingy ID · Movement Type · Top Speed · Acceleration · Turn Radius
```

### Units.dat - Graphics (Flingy ID)
[Units.dat - Graphics (Flingy ID)](../reference.md#eud-6644f8)는 유닛 종류가 쓰는 flingy 번호(0~208)다. 다른 flingy를 주면 그 종류는 다른 유닛의 모습과 이동 값을 갖고 태어난다.

### Flingy.dat
flingy 한 줄에는 [Flingy.dat - Sprite](../reference.md#eud-6ca318)와 이동 값이 들어 있다: [Flingy.dat - Top Speed](../reference.md#eud-6c9ef8), [Flingy.dat - Acceleration](../reference.md#eud-6c9c78), [Flingy.dat - Halt Distance](../reference.md#eud-6c9930), [Flingy.dat - Turn Radius](../reference.md#eud-6c9e20), [Flingy.dat - Movement Control](../reference.md#eud-6c9858).
- 이 값들은 유닛이 생길 때 읽혀 유닛 칸에 들어간다. Halt Distance만 복사되지 않고 움직이는 동안 표에서 바로 읽힌다(속도와 가속도가 표 값과 같을 때). 최고 속도·가속도·회전은 스팀팩, 인스네어, 이동 업그레이드 완료, 소유자 변경 때마다 표 값으로 다시 계산돼 유닛 칸을 덮는다.

### 유닛 한 기의 칸
생길 때 복사된 값은 그 유닛 한 기의 칸이다: [Flingy ID](../reference.md#cunit-24), [Flingy Movement Type](../reference.md#cunit-27), [Flingy Top Speed](../reference.md#cunit-34), [Flingy Acceleration](../reference.md#cunit-48). 여기를 쓰면 같은 종류의 다른 유닛은 그대로 두고 그 한 기만 바뀐다.

### 이동 방식
[Flingy Movement Type](../reference.md#cunit-27)에 따라 움직임을 계산하는 쪽이 갈린다.
- flingy 이동: 프레임마다 속도가 Acceleration ÷ 256 픽셀씩 늘거나 줄고, 프레임당 최대 Top Speed ÷ 256 픽셀 간다.
- 애니메이션 이동(`2`, 걷는 유닛): 걷기 애니메이션의 `move` 명령이 거리를 정한다. 이때는 Top Speed·Acceleration을 바꿔도 이동이 달라지지 않는다.

## 주의 사항
- **무기 투사체용 flingy(141~171, 201~206)를 유닛에 주지 않는다.** 회전 값이 255에서 0으로 넘쳐, 감속할 때 0으로 나누어 게임이 꺼질 수 있다.
- **이미 있는 유닛 한 기만 바꾸려면 그 유닛의 칸을 직접 쓴다.** 스팀팩·인스네어·이동 업그레이드 완료·소유자 변경이 일어나면 그때의 Flingy.dat 값으로 덮이므로 다시 쓴다.
- **스캐럽처럼 애니메이션으로 움직이는 것은 표도 칸도 먹지 않는다.**
- **속도가 46341(약 181픽셀/프레임)을 넘지 않게 한다.** 넘으면 멈춤 거리 계산이 넘쳐 억지로 감속한다.
