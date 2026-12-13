# -*- coding: utf-8 -*-
# 安捷伦 / 是德 U1270 系列万用表上位机软件
# Copyright (c) 2026 wevachu  <1107672@qq.com>  https://wevachu.com
#
# 本文件为该项目原创源码，著作权归作者 wevachu 所有。
# 允许个人学习、研究与非商业用途的复制和修改，须保留本声明与作者署名；
# 任何商业用途（包括但不限于平台售卖、二次销售、付费分发、SaaS 提供）
# 必须事先取得作者书面授权。

"""副显示（FETC? @2 / CONF? @2）解析测试。

真机实测（U1273A / V01.95）：
    CONF? @2  ->  "VOLT +1.00000000E+03,+1.00000000E-01"
    FETC? @2  ->  +5.96460000E-03
"""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from core import safety_level  # noqa: F401  (确保 src 可导入)
import U1270_Monitor as m  # noqa: E402


def test_parse_conf_secondary_channel():
    fn, rng = m.parse_conf('"VOLT +1.00000000E+03,+1.00000000E-01"')
    assert fn == "VOLT"
    assert rng == "+1.00000000E+03,+1.00000000E-01"


def test_secondary_maps_to_dcv():
    key, nice, unit = m.map_func("VOLT")
    assert key == "DCV"
    assert unit == "V"


def test_secondary_value_parsing():
    assert m.parse_value("+5.96460000E-03") == pytest.approx(5.9646e-3)


@pytest.mark.parametrize("raw,expected", [
    ("+5.96460000E-03", 5.9646e-3),
    ("-6.20000000E-01", -0.62),
    ("+9.90000000E+37", 9.9e37),
])
def test_secondary_values(raw, expected):
    assert m.parse_value(raw) == pytest.approx(expected)


def test_secondary_unit_scaling():
    factor, unit = m.scale_unit(5.9646e-3, "DCV")
    assert unit == "mV"
    assert 5.9646e-3 * factor == pytest.approx(5.9646, rel=1e-6)


def test_secondary_scale_units_varied():
    cases = [
        (1.5, "DCV", "V"),
        (1500.0, "DCV", "kV"),
        (12.0, "CONT", "Ω"),
        (0.5, "RES", "mΩ"),
    ]
    for value, key, want in cases:
        _, unit = m.scale_unit(value, key)
        assert unit == want, f"{value} {key} -> {unit}"
