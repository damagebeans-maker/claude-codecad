---
title: "Claude × build123d で3Dプリント用トレイを作る(コードCAD入門)"
emoji: "📦"
type: "tech"
topics: ["build123d", "cad", "3dprinting", "claude", "python"]
published: false
---

<!-- 下書き。公開前に自分の体験・写真・感想を足すこと。数値は notes/log.md の実測値 -->

## この記事でやること

GUI の CAD(Fusion や SolidWorks)ではなく、Python で形を書く「コードCAD」の build123d を使い、AI(Claude)に 3D プリント用の小物トレイを作らせました。

- 幅・奥行き・高さを引数で変えられる
- 壁と底の厚さは 2 mm、外側の角は R3、内側の角は R1(肉厚を均一に保つ)
- STL と STEP を書き出す

## 環境

- Windows / Python 3.12 / build123d 0.14.0
- VS Code + OCP CAD Viewer(表示用)

<!-- ハマりどころ: PC に Python 3.8 と 3.12 があり、py -3 が 3.8 を選んで build123d が入らなかった。py -3.12 で venv を作り直して解決 -->

## 頼んだ内容

> build123dで、幅・奥行き・高さを引数で変えられる3Dプリント用の小物トレイを作って。壁厚2mm、角はR3、STLとSTEPで書き出して

## できたコード(要点)

外形の箱 → 縦の辺に R3 → 底を残してくり抜き → くり抜きでできた縦の辺だけに R1。

```python
with BuildPart() as tray:
    Box(width, depth, height, align=(Align.CENTER, Align.CENTER, Align.MIN))
    fillet(tray.edges().filter_by(Axis.Z), radius=corner_r)
    with Locations((0, 0, floor)):
        Box(width - 2 * wall, depth - 2 * wall, height - floor,
            align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)
    fillet(tray.edges(Select.LAST).filter_by(Axis.Z), radius=corner_r - wall)
```

全体: https://github.com/damagebeans-maker/claude-codecad

## AI がつまずいた点

内側の角だけに R をつけるとき、最初は「x 座標がこの範囲の辺」という絞り方になりました。これだと外側の R の境目の辺まで拾ってしまいます。

`Select.LAST`(直前の操作でできた辺だけ)を使うと、狙った辺だけを確実に選べます。**AI に頼むときは「くり抜きでできた辺だけ」と指定する**のがコツです。

## 設計者の目での確認

AI の「できました」をそのまま信じず、数値で確かめました。

| 確認 | 結果 |
| --- | --- |
| 外寸 | 100.00 x 60.00 x 25.00 mm |
| 体積 | 26.18 cm³(角の R 込みの手計算と一致) |
| 底・壁の厚み | 内外判定で 2 mm を確認 |
| STL | 穴なし(watertight) |

<!-- ここに実際に印刷した写真と、印刷設定・所要時間を入れる(未実施) -->

## まとめ

- コードCAD は「寸法を引数にした部品」を AI に作らせやすい
- 辺の選び方は AI が雑になりやすいので、選び方まで指示する
- 寸法・体積を数値で確認すると、見た目だけでは分からない間違いに気づける
