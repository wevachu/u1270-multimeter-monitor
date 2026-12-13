# -*- coding: utf-8 -*-
# 安捷伦 / 是德 手持万用表上位机数据采集软件
# Copyright (c) 2026 wevachu  <1107672@qq.com>  https://wevachu.com
#
# 本文件为该项目原创源码，著作权归作者 wevachu 所有。
# 允许个人学习、研究与非商业用途的复制和修改，须保留本声明与作者署名；
# 任何商业用途（包括但不限于平台售卖、二次销售、付费分发、SaaS 提供）
# 必须事先取得作者书面授权。

"""Compatibility docs / feedback template tests (issue #10).

Issue #10 collects real per-model test results to fill
``docs/compatibility.md``. These tests pin the pieces that make that
collection work, without needing any meter hardware:

- the doc lists the per-function test checklist from the issue
  (DCV/ACV/resistance/continuity/diode/current/frequency/capacitance/
  temperature, plus CSV recording and Excel export);
- the doc and the GitHub issue template ask for the same feedback
  fields (model, firmware, Windows, cable, result, auto-detection...);
- no model may be marked as tested (✅) in the matrix without a named
  tester, so unverified models cannot silently become "tested".
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
COMPAT = ROOT / "docs" / "compatibility.md"
TEMPLATE = ROOT / ".github" / "ISSUE_TEMPLATE" / "compatibility_report.md"

FEEDBACK_FIELDS = [
    "型号",
    "固件版本",
    "Windows 版本",
    "连接线",
    "结果",
    "自动识别",
    "异常说明",
    "截图",
]

MODES = [
    "直流电压",
    "交流电压",
    "电阻",
    "通断",
    "二极管",
    "电流",
    "频率",
    "电容",
    "温度",
]


def _read(path):
    return path.read_text(encoding="utf-8")


def test_compatibility_doc_exists_and_links_issue_10():
    text = _read(COMPAT)
    assert "https://github.com/wevachu/u12xx-multimeter-monitor/issues/10" in text


def test_compatibility_doc_lists_all_modes_and_actions():
    text = _read(COMPAT)
    for mode in MODES:
        assert mode in text, f"missing mode checklist entry: {mode}"
    assert "开始记录" in text
    assert "导出 Excel" in text
    assert "测试结果记录" in text


def test_feedback_fields_match_between_doc_and_template():
    doc = _read(COMPAT)
    template = _read(TEMPLATE)
    for field in FEEDBACK_FIELDS:
        assert field in doc, f"doc missing feedback field: {field}"
        assert field in template, f"template missing feedback field: {field}"


def test_template_lists_all_modes():
    template = _read(TEMPLATE)
    for mode in MODES:
        assert mode in template, f"template missing mode: {mode}"


def test_tested_rows_in_matrix_have_a_named_tester():
    text = _read(COMPAT)
    matrix_rows = [
        line
        for line in text.splitlines()
        if line.startswith("|") and "✅" in line and "已实测" in line
    ]
    assert matrix_rows, "expected at least the known U1273A tested row"
    for row in matrix_rows:
        cells = [c.strip() for c in row.split("|")]
        # ['', 型号, 类型, 状态, 测试者, 备注, '']
        assert len(cells) >= 6, row
        tester = cells[4]
        assert tester and tester != "—", f"tested row without tester: {row}"


def test_tested_models_are_exactly_the_confirmed_ones():
    """Guard against fabricating results for untested models.

    Update this list only together with a real Issue #10 report and a
    matching row in the results log in docs/compatibility.md.

    v1.4.5：U1271A / U1272A / U1273AX 由社区用户于 2026-12 反馈实测通过，
    因此从"仅作者一台"放宽为下面这组白名单。
    """
    text = _read(COMPAT)
    tested = [
        line
        for line in text.splitlines()
        if line.startswith("|") and "✅" in line and "已实测" in line
    ]
    assert len(tested) == 4, tested
    joined = "\n".join(tested)
    for model in ("U1273A", "U1271A", "U1272A", "U1273AX"):
        assert model in joined, f"missing tested model {model}"
