# -*- coding: utf-8 -*-
# 安捷伦 / 是德 U1270 系列万用表上位机软件
# Copyright (c) 2026 wevachu  <1107672@qq.com>  https://wevachu.com
#
# 本文件为该项目原创源码，著作权归作者 wevachu 所有。
# 允许个人学习、研究与非商业用途的复制和修改，须保留本声明与作者署名；
# 任何商业用途（包括但不限于平台售卖、二次销售、付费分发、SaaS 提供）
# 必须事先取得作者书面授权。

"""``safety_level`` / ``safety_color`` 单元测试（issue #3）。

运行：``python3 -m pytest tests -v``

注意：只导入 ``src/core.py`` 纯函数，不导入 tkinter 主程序
``src/U1270_Monitor.py``，因此无需显示环境 / pyserial 也可运行。

预期值均按原实现边界推导（严格大于 ``>`` 与包含端点 ``<=`` 的
区别正是边界用例要锁定的行为）：
  电压 DCV/ACV:  >48→1, >100→2, >600→3, 其余 -1（取 abs）
  温度 TEMP:     >45→1, >60→2, >70→3, 其余 -1（取 abs）
  通断 CONT:     <25→0, 其余 -1（取 abs）
  电阻 RES:      <1→0, 其余 -1（取 abs）
  二极管 DIOD:   v<0→-1, 0.1<=v<=0.9→0, 0.9<v<=1.5→1, 其余 -1
"""
import sys
from pathlib import Path

import pytest

# 把 src/ 加入路径后导入纯函数模块，避免 import tkinter 主程序
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from core import (
    SAFE_CRIT,
    SAFE_GREEN,
    SAFE_RED,
    SAFE_YELLOW,
    SAFETY_TEXT,
    safety_color,
    safety_level,
)


@pytest.mark.parametrize(
    "v,expected",
    [
        (0, -1),
        (12, -1),
        (47.9999, -1),
        (48, -1),          # 边界：48 不 > 48
        (48.0001, 1),      # 边界：刚超过 48
        (99.9999, 1),
        (100, 1),          # 边界：100 不 > 100
        (100.0001, 2),
        (599.9999, 2),
        (600, 2),          # 边界：600 不 > 600
        (600.1, 3),        # 边界：刚超过 600（CAT IV）
        (1000, 3),
        # 负值按 abs 分级
        (-48, -1),
        (-48.0001, 1),
        (-100, 1),
        (-600, 2),
        (-600.1, 3),
    ],
)
@pytest.mark.parametrize("key", ["DCV", "ACV"])
def test_voltage_boundaries(v, expected, key):
    assert safety_level(v, key) == expected


@pytest.mark.parametrize(
    "v,expected",
    [
        (0, -1),
        (36.5, -1),
        (44.9999, -1),
        (45, -1),          # 边界：45 不 > 45
        (45.0001, 1),
        (59.9999, 1),
        (60, 1),           # 边界：60 不 > 60
        (60.0001, 2),
        (69.9999, 2),
        (70, 2),           # 边界：70 不 > 70
        (70.0001, 3),
        (85, 3),
        (-45, -1),         # 取 abs
        (-50, 1),
        (-70.0001, 3),
    ],
)
def test_temperature_boundaries(v, expected):
    assert safety_level(v, "TEMP") == expected


@pytest.mark.parametrize(
    "v,expected",
    [
        (0, 0),
        (1, 0),
        (24, 0),
        (24.9999, 0),
        (25, -1),          # 边界：25 不 < 25
        (25.0001, -1),
        (100, -1),
        (-24, 0),          # 取 abs
        (-25, -1),
    ],
)
def test_continuity_boundaries(v, expected):
    assert safety_level(v, "CONT") == expected


@pytest.mark.parametrize(
    "v,expected",
    [
        (0, 0),
        (0.5, 0),
        (0.9999, 0),
        (1, -1),           # 边界：1 不 < 1
        (1.0001, -1),
        (1000, -1),
        (-0.5, 0),         # 取 abs
        (-1, -1),
    ],
)
def test_resistance_boundaries(v, expected):
    assert safety_level(v, "RES") == expected


@pytest.mark.parametrize(
    "v,expected",
    [
        (0, -1),
        (0.09, -1),
        (0.0999, -1),
        (0.1, 0),          # 下端点包含
        (0.5, 0),
        (0.9, 0),          # 上端点包含（0 级）
        (0.9001, 1),
        (1.2, 1),
        (1.5, 1),          # 上端点包含（1 级）
        (1.5001, -1),
        (2.0, -1),
        # 负值（反偏）：一律 -1，不按 abs 落入 0/1 级
        (-0.1, -1),
        (-0.5, -1),
        (-0.9, -1),
        (-1.5, -1),
        (-3.3, -1),
    ],
)
def test_diode_boundaries(v, expected):
    assert safety_level(v, "DIOD") == expected


@pytest.mark.parametrize("key", ["DCI", "ACI", "FREQ", "CAP", "", "UNKNOWN"])
@pytest.mark.parametrize("v", [0, 1, 100, 10000, -100])
def test_unknown_or_unlisted_key_returns_minus_one(v, key):
    assert safety_level(v, key) == -1


def test_safety_color_mapping():
    assert safety_color(0) == SAFE_GREEN == "#31865C"
    assert safety_color(1) == SAFE_YELLOW == "#F3AD1E"
    assert safety_color(2) == SAFE_RED == "#9E3C3C"
    assert safety_color(3) == SAFE_CRIT == "#7A1A1A"
    # -1（不上色）及未知等级无颜色
    assert safety_color(-1) is None
    assert safety_color(99) is None


def test_safety_text_keys():
    assert SAFETY_TEXT[0] == ""
    assert "⚠" in SAFETY_TEXT[1]
    assert "⛔" in SAFETY_TEXT[2]
    assert SAFETY_TEXT[2] == SAFETY_TEXT[3]
