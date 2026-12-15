"""はめあいテストピース(build123d)

自分のプリンタで「穴とピンのすき間」と「タッピングねじの下穴」を決めるための板。
寸法はすべて mm。印刷して、どの穴が一番ちょうど良いかを見る。

- 1 列目(P5): 直径 pin_d のピン用の貫通穴。穴の直径 = pin_d + すき間(clearances)
- 2 列目(M2): M2 タッピングねじ用のボス。下穴の直径を m2_pilots で振る
  (Raspberry Pi Pico の取付穴は M2 用。3 本目の基板ケースで使う)
- 3 列目(M3): M3 タッピングねじ用のボス。下穴の直径を m3_pilots で振る
- 各穴の下に、すき間または下穴径を彫った数字がある
- ピンは別の部品として書き出す

    python parts/fit_test.py
    python parts/fit_test.py --clearances 0.15,0.2,0.25,0.3,0.35
    python parts/fit_test.py --show   # VS Code のビューアに表示

注意: ここに入れた下穴径は「試す範囲」であって推奨値ではない。印刷して決める。
"""

import argparse
from pathlib import Path

from build123d import (
    Align,
    Box,
    BuildPart,
    BuildSketch,
    Cylinder,
    GeomType,
    Locations,
    Mode,
    Plane,
    Select,
    Text,
    chamfer,
    export_step,
    export_stl,
    extrude,
)

# 既定値
PIN_D = 5.0
CLEARANCES = (0.1, 0.2, 0.3, 0.4, 0.5)  # 穴の直径 - ピンの直径
M2_PILOTS = (1.5, 1.6, 1.7, 1.8, 1.9)  # M2 タッピングねじの下穴径(試す範囲)
M3_PILOTS = (2.4, 2.5, 2.6, 2.7, 2.8)  # M3 タッピングねじの下穴径(試す範囲)

# レイアウト
PITCH = 12.0  # 横に並べる間隔
ROW_GAP = 16.0  # 列の間隔
FIRST_X = 18.0  # 1 つ目の穴の x(左に列の名前を彫る余白を残す)
LABEL_DY = -7.5  # 穴の中心から数字までの距離
FONT = 5.0  # 数字の大きさ(数字の高さは約 3.6 mm)
ENGRAVE = 0.4  # 数字を彫る深さ


def _fmt(v: float) -> str:
    return f"{v:g}"


def make_plate(
    pin_d: float = PIN_D,
    clearances=CLEARANCES,
    m2_pilots=M2_PILOTS,
    m3_pilots=M3_PILOTS,
    thickness: float = 4.0,
    boss_h: float = 8.0,
    m2_boss_d: float = 5.0,
    m3_boss_d: float = 7.0,
    hole_chamfer: float = 0.4,
    pilot_chamfer: float = 0.3,
):
    """テスト用の板を作る。底面が z=0、板の左下の角が原点。

    - thickness: 板の厚み(ピン穴の深さでもある)
    - boss_h: ボスの高さ。下穴はボスの上から boss_h の深さまで(板には入らない)
    - hole_chamfer: ピン穴の上下の角の面取り。下側は 1 層目のはみ出し(エレファントフット)対策
    - pilot_chamfer: 下穴の入口の面取り
    """
    rows = [list(clearances), list(m2_pilots), list(m3_pilots)]
    n = max(len(r) for r in rows)
    if n == 0:
        raise ValueError("穴が 1 つもありません")
    if min(clearances) <= 0:
        raise ValueError("clearances は正の値にしてください")
    for pilots, boss_d, name in ((m2_pilots, m2_boss_d, "M2"), (m3_pilots, m3_boss_d, "M3")):
        if pilots and (boss_d - max(pilots)) / 2 < 0.8:
            raise ValueError(f"{name} のボスの肉厚が 0.8 mm 未満です(boss_d を大きくしてください)")

    length = FIRST_X + (n - 1) * PITCH + 8.0
    width = 3 * ROW_GAP + 2.0
    y_pin, y_m2, y_m3 = 2 * ROW_GAP + 11.0, ROW_GAP + 11.0, 11.0
    top = thickness + boss_h

    def xs(k):
        return [(FIRST_X + i * PITCH) for i in range(k)]

    with BuildPart() as plate:
        Box(length, width, thickness, align=(Align.MIN, Align.MIN, Align.MIN))

        # ボス(板の上に立てる円柱)
        for pilots, y, d in ((m2_pilots, y_m2, m2_boss_d), (m3_pilots, y_m3, m3_boss_d)):
            with Locations(*[(x, y, thickness) for x in xs(len(pilots))]):
                Cylinder(d / 2, boss_h, align=(Align.CENTER, Align.CENTER, Align.MIN))

        # ピン穴(貫通)。穴ごとに直径が違うので 1 つずつ抜き、抜いた辺の上下を面取り
        for x, c in zip(xs(len(clearances)), clearances):
            with Locations((x, y_pin, 0)):
                Cylinder(
                    (pin_d + c) / 2,
                    thickness,
                    align=(Align.CENTER, Align.CENTER, Align.MIN),
                    mode=Mode.SUBTRACT,
                )
            # Select.LAST = 直前のくり抜きでできた辺。円の辺(穴の上下の縁)だけに絞る
            chamfer(plate.edges(Select.LAST).filter_by(GeomType.CIRCLE), length=hole_chamfer)

        # 下穴(止まり穴)。入口(上の縁)だけ面取り
        for pilots, y in ((m2_pilots, y_m2), (m3_pilots, y_m3)):
            for x, d in zip(xs(len(pilots)), pilots):
                with Locations((x, y, top)):
                    Cylinder(
                        d / 2,
                        boss_h,
                        align=(Align.CENTER, Align.CENTER, Align.MAX),
                        mode=Mode.SUBTRACT,
                    )
                rim = (
                    plate.edges(Select.LAST)
                    .filter_by(GeomType.CIRCLE)
                    .sort_by(lambda e: e.center().Z)[-1]
                )
                chamfer(rim, length=pilot_chamfer)

        # 数字と列の名前を板の上面に彫る
        with BuildSketch(Plane.XY.offset(thickness)):
            for row, y in ((clearances, y_pin), (m2_pilots, y_m2), (m3_pilots, y_m3)):
                for x, v in zip(xs(len(row)), row):
                    with Locations((x, y + LABEL_DY)):
                        Text(_fmt(v), font_size=FONT)
            for name, y in ((f"P{_fmt(pin_d)}", y_pin), ("M2", y_m2), ("M3", y_m3)):
                with Locations((6.0, y)):
                    Text(name, font_size=FONT)
        extrude(amount=-ENGRAVE, mode=Mode.SUBTRACT)

    return plate.part


def make_pin(pin_d: float = PIN_D, length: float = 12.0, end_chamfer: float = 0.5):
    """ピン(直径 pin_d の円柱)。立てて印刷する。両端を面取り(下はエレファントフット対策)。"""
    with BuildPart() as pin:
        Cylinder(pin_d / 2, length, align=(Align.CENTER, Align.CENTER, Align.MIN))
        chamfer(pin.edges().filter_by(GeomType.CIRCLE), length=end_chamfer)
    return pin.part


def _floats(text: str):
    return tuple(float(s) for s in text.split(",") if s.strip())


def main():
    p = argparse.ArgumentParser(description="はめあいテストピースを作って STL/STEP に書き出す")
    p.add_argument("--pin-d", type=float, default=PIN_D)
    p.add_argument("--clearances", type=_floats, default=CLEARANCES, help="例: 0.1,0.2,0.3")
    p.add_argument("--m2", type=_floats, default=M2_PILOTS, help="M2 の下穴径。例: 1.6,1.7")
    p.add_argument("--m3", type=_floats, default=M3_PILOTS, help="M3 の下穴径。例: 2.5,2.6")
    p.add_argument("--show", action="store_true", help="VS Code の OCP CAD Viewer に表示する")
    p.add_argument("--out", type=Path, default=Path(__file__).resolve().parent.parent / "exports")
    args = p.parse_args()

    plate = make_plate(args.pin_d, args.clearances, args.m2, args.m3)
    pin = make_pin(args.pin_d)

    args.out.mkdir(parents=True, exist_ok=True)
    for part, stem in ((plate, "fit_test_plate"), (pin, f"fit_test_pin_d{args.pin_d:g}")):
        export_stl(part, str(args.out / f"{stem}.stl"))
        export_step(part, str(args.out / f"{stem}.step"))
        bb = part.bounding_box()
        print(f"{stem}: 外寸 {bb.size.X:.2f} x {bb.size.Y:.2f} x {bb.size.Z:.2f} mm, "
              f"体積 {part.volume / 1000:.3f} cm3")
    print(f"出力先: {args.out}")

    if args.show:
        from build123d import Pos
        from ocp_vscode import show

        show(plate, Pos(-15, 0, 0) * pin, names=["plate", "pin"])


if __name__ == "__main__":
    main()
