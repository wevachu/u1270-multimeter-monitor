#!/usr/bin/env bash
# 构建 Linux 版本（onedir）
set -e
cd "$(dirname "$0")"

echo "== U1270 Monitor - Linux build =="
python3 -c "import tkinter" 2>/dev/null || {
  echo "缺少 tkinter，请先安装： sudo apt install python3-tk  或  sudo dnf install python3-tkinter"
  exit 1
}

python3 -m pip install --quiet -r requirements.txt pyinstaller pytest
python3 -m pytest tests -q

python3 -m PyInstaller --noconfirm --clean --onedir --windowed \
  --name U1270_Monitor --distpath dist --workpath build --specpath build \
  src/U1270_Monitor.py

tar -czf U1270-Monitor-linux.tar.gz -C dist U1270_Monitor
echo "完成：U1270-Monitor-linux.tar.gz"
