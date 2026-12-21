# 질럿과 드라군의 아홉 가지 색

## 영상 설명
- `[J]` 질럿 9기가 오른쪽으로 행진하다 남쪽으로 방향을 틀어 각자 맞은편 적을 벤다. 왼쪽부터 원판, 파랑 환영, 초록, 50% 반투명, 순백, 남색 워프, 노랑, 빨강, 검정이다.
- `[K]` 드라군 9기가 위에서부터 차례로 쏜 뒤, 두 번째에는 발사 간격을 좁힌다. 아홉 색 탄환이 나란히 날아가 각각 제 색으로 터진다.
- `[L]` 질럿 9기를 드래그해 선택한다. 상태창에 와이어프레임 9개가 뜬다. 지면을 옮겨 가며 네 번 우클릭하면 대열이 그때마다 방향을 바꾼다.

## 개념
```
본체 9기 + 중립 조종기 5기 = 14칸
  |-- 4색  원판 / 파랑 / 초록 / 반투명  --> 본체에 직접 색 지정
  |-- 5색  순백 / 남색 / 노랑 / 빨강 / 검정
  |        숨긴 본체 --> 위치, 방향, 공격 시점 --> 준비한 그림 한 장
  |
  +-- 드라군 9기가 실제로 발사
       |-- 4색  탄환 523 --> 명중 그림 427
       +-- 5색  탄환 523 숨김 --> 표적의 체력이 줄면 폭발 그림 재생

저장한 스프라이트  5색 x (질럿 13 + 드라군 16 + 탄환 5 + 폭발 14) = 240장
```

### ① 같은 유닛을 서로 다른 색으로 만든다
→ 개념 카드: [이미지와 iscript](concepts/iscript.md)

[Images.dat - Drawing Function](reference.md#eud-669e28)은 이미지가 생길 때 복사된다. `CreateUnit` 직전에 값을 바꾸고 같은 틱에 되돌리면 다음 유닛과 색이 섞이지 않는다.
원판은 `0`, 파랑 환영은 `16`, 초록은 `13`의 색 번호 0, 반투명은 `6`이다. 파랑도 실제 유닛이라 공격력은 그대로다.

나머지 다섯 색은 본체를 만들 때 [Sprites.dat - Image](reference.md#eud-666160)를 한 프레임짜리 [이미지 290](reference.md#dat-images-290)으로 바꾼다. [Images.dat - Graphics Turns](reference.md#eud-66e860)를 켜고 그림자 방식 `10`으로 본체 그림을 숨긴다.
[Images.dat - Iscript ID](reference.md#eud-66ec48)는 질럿 `163`, 드라군 `153`으로 둔다. 선택, 이동, 공격은 본체가 맡고 그 위에 얹은 그림이 색과 자세를 보여 준다.

### ② 자세는 한 번씩만 만들고 유닛 칸은 돌려준다
→ 개념 카드: [유닛 연결 목록과 빈 목록](concepts/unit-lists.md)

한 자세를 준비할 때 남색, 검정, 빨강, 노랑의 임시 유닛을 각각 `0, 13, 14, 15`틱에 만든다. 그러면 스크립트 `193`의 `warpoverlay` 값이 같은 틱에 남색 `12[16]`, 검정 `13[3]`, 빨강 `13[2]`, 노랑 `13[1]`에 맞는다.

[Dark Swarm](reference.md#dat-orders-119)의 [Orders.dat - Animation](reference.md#eud-664d40)을 한 틱 동안 `208`로 바꾼다. `playframtile 0`이 [Tileset](reference.md#game-ec)에서 읽은 프레임을 네 색이 함께 쓴다. 각 자세를 따로 저장하므로 싸울 때는 각자 다른 자세를 고를 수 있다.

임시 유닛을 죽인 다음 틱에 종류와 스프라이트가 그대로인지, [사망 오더](reference.md#cunit-4d) `0`과 [오더 상태](reference.md#cunit-4e) `1`인지 확인한다. [Sprite](reference.md#cunit-0c) 연결을 끊으면 다음 정리 때 유닛 칸만 돌아온다.
질럿 그림은 나중에 방향을 바꿔야 하므로 중립 조종기에 한 틱 연결해 [Psionic Storm](reference.md#dat-orders-142)의 애니메이션 `115`로 멈춰 둔다. 조종기에는 원래 스프라이트를 돌려주고 [Nothing 2 (Normal)](reference.md#dat-orders-23)로 대기시킨다.
두 주문은 빌려 쓰는 틱에만 [Use Weapon Targeting](reference.md#eud-664b00)을 `0`, [Energy Technology](reference.md#eud-664e00)를 `44`로 둔다.

```eps
function detach(slot) {
    const u = hosts[slot];
    const sp = sprites[slot];
    if (u == 0 || !validSprite(sp) || dwread(u + 0x0C) != sp) return 0;
    if (wread(u + 0x64) != HOST || bread(u + 0x4D) != 0 || bread(u + 0x4E) != 1) return 0;
    dwwrite(u + 0x0C, 0);
    hosts[slot] = 0;
    return 1;
}
```

### ③ 걷기와 베기를 본체에 맞춘다
[Movement Flags](reference.md#cunit-20)의 `0x02`로 보행을 읽는다. 방향을 트느라 좌표가 한 틱 그대로여도 다리가 멈추지 않는다.
질럿은 `85, 102, …, 204`의 여덟 자세를 한 틱에 하나씩 밟는다. [Ground Weapon Cooldown](reference.md#cunit-55)이 늘어나면 두 번 베는 동작으로 넘어간다. 첫 공격은 `17`, 연속 공격은 `34`부터 시작해 `68`까지 갔다가 `0`으로 돌아온다.

[Current Direction 1](reference.md#cunit-21)을 32방향으로 환산해 다음에 쓸 자세를 미리 돌려 둔다. 표시할 때는 `MoveUnit`으로 그 틱의 본체 좌표에 맞춘다.
이때 본체의 [Status Flags](reference.md#cunit-dc)에 충돌 회피 비트 `0x40000`이 켜지면 질럿이 제자리에 멈출 수 있다. 그림을 옮기는 사이에 새로 켜진 경우에만 이 비트를 지운다.

```eps
    const before = bread(body + 0xDE);
    present(k, queued[k] - 1, wread(body + 0x28), wread(body + 0x2A));
    const after = bread(body + 0xDE);
    if ((before & 4) == 0 && (after & 4) != 0) {
        bwrite(body + 0xDE, after & 0xFB);
        nudges += 1;
    }
```

### ④ 순백은 방향이 바뀔 때만 갱신한다
그리기 방식 `17`은 이미지가 세 번 갱신되면 [draw_parameter](reference.md#cimage-30)의 하위 바이트가 증가하면서 밝기가 줄기 시작한다. 각도가 조금 달라져도 표시 방향과 좌우 반전이 같으면 밝기는 초기화되지 않는다.
스크립트 `201`의 `playframtile`로 순백 자세를 만든 뒤, 평소에는 조종기에 연결하지 않고 둔다. 그림을 옮긴 틱에 조종기의 원래 스프라이트를 돌려놓으면 다음 이미지 갱신 때 순백 그림의 타이머가 흐르지 않는다.

저장한 자세의 방향이 본체와 다를 때만 중립 조종기에 한 틱 연결한다. 엔진이 방향이나 좌우 반전을 바꾸면서 발광 값도 `0x0230`으로 초기화한다. 순백을 유지하려고 본체의 방향이나 이동 경로를 고칠 필요가 없다.

### ⑤ 발사와 명중을 따로 칠한다
→ 개념 카드: [무기 동작과 주문 오더 공격](concepts/spell-weapons.md)

드라군은 대기 자세 8장과 공격 자세 8장을 쓴다. 아홉 줄 모두 실제 [Phase Disruptor](reference.md#dat-weapons-66)를 발사한다.
고정 표적에는 [Weapons.dat - Behavior](reference.md#eud-656670)를 `9`로 둔다. 이 직선 탄환은 무작위 빗나감 판정 없이 사거리보다 20픽셀 더 나간다. 탄환 스크립트 `234`는 끝날 때 [Phase Disruptor Hit](reference.md#dat-images-427)를 붙인 직후 피해를 준다.

- **위 네 줄**은 [탄환 이미지 523](reference.md#dat-images-523)이 생길 때와 명중 이미지 `427`이 생길 때 각각 그리기 방식을 맞춘다. 이미 날아가는 탄환의 색은 다음 발에 영향을 받지 않는다.
- **아래 다섯 줄**은 방향별 프레임을 켜고 동쪽을 보는 방향 번호 `8`로 5프레임짜리 탄환을 숨긴다. 명중 그림에는 14프레임 범위 밖인 `17, 34, 51`만 고르는 스크립트 `248`을 적용한다.
- 숨긴 탄환 대신 저장한 그림 5장을 순환시키며 틱당 최대 9픽셀씩 옮긴다. 표적의 체력이 줄어든 틱부터 폭발 그림 `0~13`을 한 장씩 보여 준다. 막 전환을 요청하면 새 발사를 멈추고 마지막 폭발이 끝나기를 기다린다.

```eps
function bracketHit(lane) {
    if (lane < 4) {
        bwrite(DRAW + IMPACT, COLORS[lane]);
        dwwrite(SCRIPT + 4 * IMPACT, hitScript);
    } else {
        bwrite(DRAW + IMPACT, 10);
        dwwrite(SCRIPT + 4 * IMPACT, BLANK_SCRIPT);
    }
    hitOpen = 1;
}
```

## 주의 사항
- **준비가 끝난 편대는 14칸을 쓴다.** 표적 9기와 무대용 유닛 5기를 포함한 [Unit Pool In-Use Count](reference.md#eud-6283f0)는 전투 중 28기, 그림을 준비하는 동안 최대 60기다. 막을 바꿔도 스프라이트 240장을 재사용한다. 스프라이트 주소 검사는 기본 한도 2,500개를 기준으로 한다.
- **바꾼 표는 다른 유닛에도 적용된다.** 생성용 변경은 즉시, 주문과 타일셋, 탄환과 명중 그림의 변경은 다음 틱에 되돌린다. 드라군의 탄환 행동, [사거리](reference.md#eud-657470), [탄속](reference.md#eud-6c9ef8)은 `[K]`가 끝날 때 복원한다.
- **거리를 바꾸면 명중 시점도 다시 맞춘다.** 여기서는 사거리 352픽셀에 20픽셀을 더해 표적을 372픽셀 앞에 놓았다. 피해는 발사 42틱 뒤에 들어간다. 움직이는 표적에는 이 시간을 그대로 쓸 수 없다.
- **입력은 공유된 명령으로 처리한다.** P1의 막 전환 키는 유닛이 없는 P7·P8의 [동맹 칸](reference.md#game-e544)을 빌린다. P1의 [선택 목록](reference.md#eud-6284e8)에 든 아홉 기가 같은 지점을 향해 이동할 때만 목적지를 대열에 맞게 나눈다.
