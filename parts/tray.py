"""3Dプリント用の小物トレイ(build123d)

寸法はすべて mm。引数で幅・奥行き・高さなどを変えられる。
実行すると exports/ に STL と STEP を書き出す。

    python parts/tray.py
    python parts/tray.py --width 120 --depth 80 --height 30
    python parts/tray.py --show   # VS Code のビューアに表示
"""

import argparse
from pathlib import Path

from build123d import (
    Align,
    Axis,
    Box,
    BuildPart,
    Locations,
    Mode,
    Select,
    export_step,
    export_stl,
    fillet,
)


def make_tray(
    width: float = 100.0,
    depth: float = 60.0,
    height: float = 25.0,
    wall: float = 2.0,
    floor: float = 2.0,
    corner_r: float = 3.0,
):
    """外寸 width x depth x height の、上が開いたトレイを作る。

    - wall: 側壁の厚み
    - floor: 底の厚み
    - corner_r: 外側の縦の角の R。内側の角は corner_r - wall で、肉厚が均一になる
    """
    if wall <= 0 or floor <= 0:
        raise ValueError("wall と floor は正の値にしてください")
    if corner_r <= wall:
        raise ValueError("corner_r は wall より大きくしてください(内側の R が 0 以下になるため)")
    if floor >= height:
        raise ValueError("floor は height より小さくしてください")

    inner_r = corner_r - wall

    with BuildPart() as tray:
        # 外形: 底面を z=0 に置く
        Box(width, depth, height, align=(Align.CENTER, Align.CENTER, Align.MIN))
        fillet(tray.edges().filter_by(Axis.Z), radius=corner_r)

        # くり抜き: 底の厚みを残して上まで抜く
        with Locations((0, 0, floor)):
            Box(
                width - 2 * wall,
                depth - 2 * wall,
                height - floor,
                align=(Align.CENTER, Align.CENTER, Align.MIN),
                mode=Mode.SUBTRACT,
            )
        # 抜いた穴の縦の角に内側の R をつける
        # Select.LAST = 直前の操作(くり抜き)でできた辺だけを選ぶ
        inner_vertical = tray.edges(Select.LAST).filter_by(Axis.Z)
        fillet(inner_vertical, radius=inner_r)

    return tray.part


def main():
    p = argparse.ArgumentParser(description="小物トレイを作って STL/STEP に書き出す")
    p.add_argument("--width", type=float, default=100.0)
    p.add_argument("--depth", type=float, default=60.0)
    p.add_argument("--height", type=float, default=25.0)
    p.add_argument("--wall", type=float, default=2.0)
    p.add_argument("--floor", type=float, default=2.0)
    p.add_argument("--corner-r", type=float, default=3.0)
    p.add_argument("--show", action="store_true", help="VS Code の OCP CAD Viewer に表示する")
    p.add_argument("--out", type=Path, default=Path(__file__).resolve().parent.parent / "exports")
    args = p.parse_args()

    part = make_tray(args.width, args.depth, args.height, args.wall, args.floor, args.corner_r)

    args.out.mkdir(parents=True, exist_ok=True)
    stem = f"tray_{args.width:g}x{args.depth:g}x{args.height:g}"
    export_stl(part, str(args.out / f"{stem}.stl"))
    export_step(part, str(args.out / f"{stem}.step"))

    bb = part.bounding_box()
    print(f"外寸: {bb.size.X:.2f} x {bb.size.Y:.2f} x {bb.size.Z:.2f} mm")
    print(f"体積: {part.volume / 1000:.2f} cm3")
    print(f"出力: {args.out / stem}.stl / .step")

    # --show のときだけ VS Code の OCP CAD Viewer に表示する
    if args.show:
        from ocp_vscode import show

        show(part)


if __name__ == "__main__":
    main()
