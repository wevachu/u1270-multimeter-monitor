#!/usr/bin/env bash
# 安捷伦 / 是德 U1270 系列万用表上位机软件
# Copyright (c) 2026 wevachu  <1107672@qq.com>  https://wevachu.com
#
# 本文件为该项目原创脚本，著作权归作者 wevachu 所有。
# 允许非商业用途的复制和修改，须保留本声明与作者署名；
# 商业用途（平台售卖、二次销售、付费分发）须事先取得作者书面授权。
# 本地检查（等同 CI）：语法 + 单元测试 + lint
set -e
cd "$(dirname "$0")"

echo "== 安装依赖 =="
python3 -m pip install --quiet -r requirements.txt pytest ruff

echo "== 语法检查 =="
python3 -m py_compile src/U1270_Monitor.py src/core.py

echo "== 单元测试 =="
python3 -m pytest tests -q

echo "== ruff =="
python3 -m ruff check src tests || echo "[WARN] ruff 有问题"

echo "✅ 检查通过"
