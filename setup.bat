@echo off
chcp 65001 >nul
cd /d "%~dp0"

where git >nul 2>nul && (if not exist .git (git init && git add -A && git commit -m "初期構成")) || echo [注意] git が見つかりません。Git の初期化を飛ばします。

if not exist .venv (
  py -3 -m venv .venv 2>nul || python -m venv .venv
)
if not exist .venv\Scripts\python.exe (
  echo [エラー] Python が見つかりません。python.org から入れてから再実行してください。
  pause
  exit /b 1
)

.venv\Scripts\python -m pip install --no-cache-dir --upgrade pip
.venv\Scripts\python -m pip install --no-cache-dir build123d ocp_vscode
.venv\Scripts\python -c "import build123d; print(\"build123d OK\", build123d.__version__)"
pause
