#!/usr/bin/env bash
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
