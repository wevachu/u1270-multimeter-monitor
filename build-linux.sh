#!/usr/bin/env bash
# 安捷伦 / 是德 U1270 系列万用表上位机软件
# Copyright (c) 2026 wevachu  <1107672@qq.com>  https://wevachu.com
#
# 本文件为该项目原创脚本，著作权归作者 wevachu 所有。
# 允许非商业用途的复制和修改，须保留本声明与作者署名；
# 商业用途（平台售卖、二次销售、付费分发）须事先取得作者书面授权。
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
