# 이미지와 iscript

> 유닛 그림을 움직이는 짧은 스크립트. 이미지마다 스크립트 번호가 있고, 오더가 걷기·공격 같은 애니메이션 번호를 부르면 그 스크립트의 해당 자리로 뛴다.

```
Unit Type ──▶ Units.dat - Graphics (Flingy ID)
                 ▼
              Flingy.dat - Sprite
                 ▼
              Sprites.dat - Image ──▶ 이미지 한 장
                                       ├─ Iscript ID         돌릴 스크립트
                                       ├─ Use Full Iscript   0: Init·Death만 · 1: 모든 애니메이션
                                       └─ Drawing Function   그리는 방식

오더가 애니메이션 n을 부름 ──▶ 스크립트 머리의 n번 자리로 간다
                               자리가 비어 있으면 ──▶ 바위(고인돌)
```

### 그림이 이어지는 길
유닛 종류는 [Units.dat - Graphics (Flingy ID)](../reference.md#eud-6644f8)로 flingy를, flingy는 [Flingy.dat - Sprite](../reference.md#eud-6ca318)로 스프라이트를, 스프라이트는 [Sprites.dat - Image](../reference.md#eud-666160)로 주 이미지를 고른다.
- 이 값들과 이미지 쪽 값은 이미지가 새로 만들어질 때만 읽힌다. 이미 있는 이미지는 표를 바꾸거나 되돌려도 그대로다.
- 일부 유닛만 다르게 하려면 만들기 직전에 바꾸고 바로 되돌린다.

### 이미지 쪽 값
- [Images.dat - Iscript ID](../reference.md#eud-66ec48): 돌릴 스크립트 번호(0~410). 효과음, 덧그림, 실제 공격 발사까지 스크립트가 맡는다.
- [Images.dat - Use Full Iscript](../reference.md#eud-66d4d8): `0`이면 Init·Death 두 애니메이션만 받고 나머지 요청은 무시한다. `1`이면 걷기·공격·시전 등 모든 애니메이션을 받는다.
- [Images.dat - Drawing Function](../reference.md#eud-669e28): 그리는 방식(0~17). 보통 `0`, 그림자 `10`, 은폐 전환 `2`~`7`.
- 유닛의 주 이미지를 유닛용이 아닌 이미지로 바꿀 때는 그 이미지의 Iscript ID·Use Full Iscript·[Images.dat - Graphics Turns](../reference.md#eud-66e860)도 맞춘다. 안 맞추면 2프레임 안에 게임이 꺼진다.

### 없는 애니메이션과 바위
스크립트 머리에는 애니메이션마다 시작 자리가 있고, 그 스크립트에 없는 애니메이션은 자리가 `0`이다. 엔진은 Use Full Iscript만 보고 이 `0`도, 머리 크기도 검사하지 않는다.
- 자리 `0`으로 뛰면 스크립트 파일 맨 앞부터 명령으로 읽다가 "0번 스프라이트를 124픽셀 위에 만들라"로 풀리는 바이트를 만난다. 그 스프라이트가 장식 바위(고인돌)다.
- 머리보다 큰 번호를 부르면 엉뚱한 곳을 읽어 이상하게 움직이거나 게임이 꺼진다.
- 피하려면 그 애니메이션이 있는 유닛에게만 오더를 준다. 원판에서 그 오더를 쓰는 유닛의 스크립트가 안전하다. 공격하지 않는 표시용 유닛은 Use Full Iscript를 `0`으로 둔다.

## 주의 사항
- **바위는 사라지지 않는다.** 시전 동작이 없는 유닛에 시전 오더를 주거나 인터셉터에게 스캐럽 공격을 시키면 생겨 맵에 그대로 남는다.
- **Images.dat 값은 그 이미지를 쓰는 모든 유닛·효과가 같이 쓴다.** 바꾼 채 두면 이후에 생기는 같은 이미지가 모두 바뀐다.
- **Drawing Function `11`은 곧바로, `17`(WarpFlash)은 유닛·탄환 밖의 단독 그림(장식물·안개 잔상 등)에 쓰면 48프레임 뒤 게임을 끈다.**
- **Death 애니메이션은 `end`에 닿아야 한다.** 안 닿으면 죽은 유닛의 유닛·스프라이트·이미지 칸이 돌아오지 않고 쌓인다.
