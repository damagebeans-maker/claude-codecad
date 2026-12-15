# claude-codecad

Claude Code × build123d(コードCAD)の練習用リポジトリ。
Fusion 学生版のデータ・スクショは入れない(商用利用不可のため)。

## 構成

| フォルダ | 中身 |
| --- | --- |
| `parts/` | 部品ごとのスクリプト(`tray.py` 小物トレイ、`fit_test.py` はめあいテストピース) |
| `notes/` | 作業ログ。失敗・修正・所要時間。記事の材料 |
| `exports/` | STL/STEP の出力先(Git には入れない) |
| `Docs/` | 決めたことのメモ |
| `.venv/` | Python 環境(setup.bat が作る。Git には入れない) |

## はじめかた

1. `setup.bat` をダブルクリック(Git 初期化、`.venv` 作成、build123d のインストール)
2. VS Code でこのフォルダを開き、拡張機能「OCP CAD Viewer」を入れる
3. Claude Code に最初の部品を頼む(`notes/log.md` の例を参照)

## 片付けかた(借り物 PC 用)

1. このフォルダ `claude-codecad` を丸ごと削除する。Python 環境もこの中なので一緒に消える
2. VS Code の拡張「OCP CAD Viewer」を使わなくなったらアンインストールする(PC 全体に入るため)
3. GitHub に上げていれば、作業内容はそちらに残る

## ライセンス

MIT(`LICENSE` を参照)。
