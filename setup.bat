@echo off
chcp 65001 >nul
cd /d "%~dp0"

where git >nul 2>nul && (if not exist .git (git init && git add -A && git commit -m "初期構成")) || echo [注意] git が見つかりません。Git の初期化を飛ばします。

rem Python 3.12 で .venv を作る(既にあれば作り直す)
py -3.12 -m venv --clear .venv
if errorlevel 1 (
  echo [エラー] Python 3.12 が見つかりません。
  pause
  exit /b 1
)

.venv\Scripts\python -m pip install --no-cache-dir --upgrade pip
.venv\Scripts\python -m pip install --no-cache-dir build123d ocp_vscode
.venv\Scripts\python -c "import build123d; print(\"build123d OK\", build123d.__version__)" > setup_result.txt 2>&1
type setup_result.txt
pause
