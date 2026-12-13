# -*- coding: utf-8 -*-
# 安捷伦 / 是德 手持万用表上位机数据采集软件
# Copyright (c) 2026 wevachu  <1107672@qq.com>  https://wevachu.com
#
# 本文件为该项目原创源码，著作权归作者 wevachu 所有。
# 允许个人学习、研究与非商业用途的复制和修改，须保留本声明与作者署名；
# 任何商业用途（包括但不限于平台售卖、二次销售、付费分发、SaaS 提供）
# 必须事先取得作者书面授权。

# -*- coding: utf-8 -*-
"""U1273A 上位机 v3 - 数据采集（深色简洁界面）"""
import os, sys, csv, json, time, threading, queue, datetime
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import serial
from serial.tools import list_ports

try:
    from core import SAFE_CRIT, SAFE_RED, SAFETY_TEXT, safety_color, safety_level
except ImportError:  # 以模块方式从仓库根目录运行时
    from src.core import SAFE_CRIT, SAFE_RED, SAFETY_TEXT, safety_color, safety_level

APP_NAME = "安捷伦 / 是德 手持万用表上位机数据采集软件"
APP_SUB = "U12xx 系列"
APP_VERSION = "1.4.5"
APP_AUTHOR = "wevachu"
APP_AUTHOR_CN = "朱九九"
APP_COOP = "DeepSeek"
APP_EMAIL = "1107672@qq.com"
APP_SITE = "wevachu.com"
BAUD = 9600
OL_THRESHOLD = 9.0e36
FONT = "Microsoft YaHei"
FONT_MONO = "Consolas"

THEMES = {
    "dark": {
        "bg":      "#15171c",
        "card":    "#1e2128",
        "card2":   "#242833",
        "line":    "#2c3140",
        "text":    "#e8ebf0",
        "muted":   "#8b93a3",
        "accent":  "#4f9cf9",
        "accent2": "#2f7fe0",
        "danger":  "#ff5c5c",
        "ok":      "#3ddc97",
        "grid":    "#262b36",
        "btn_fg":  "#ffffff",
    },
    "light": {
        "bg":      "#f4f6f9",
        "card":    "#ffffff",
        "card2":   "#eef1f5",
        "line":    "#dde2ea",
        "text":    "#1d2129",
        "muted":   "#6b7280",
        "accent":  "#2563eb",
        "accent2": "#1d4ed8",
        "danger":  "#dc2626",
        "ok":      "#059669",
        "grid":    "#e9edf3",
        "btn_fg":  "#ffffff",
    },
}
C = dict(THEMES["dark"])

SETTINGS_DIR = os.path.join(os.path.expanduser("~"), ".u1273a")
SETTINGS_FILE = os.path.join(SETTINGS_DIR, "settings.json")


def load_settings():
    try:
        with open(SETTINGS_FILE, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}


def save_settings(data):
    try:
        os.makedirs(SETTINGS_DIR, exist_ok=True)
        with open(SETTINGS_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f)
    except Exception:
        pass

FUNCS = [
    ("DCV",  "直流电压", "V"),
    ("ACV",  "交流电压", "V"),
    ("RES",  "电阻",     "Ω"),
    ("CONT", "通断",     "Ω"),
    ("DIOD", "二极管",   "V"),
    ("DCI",  "直流电流", "A"),
    ("ACI",  "交流电流", "A"),
    ("FREQ", "频率",     "Hz"),
    ("CAP",  "电容",     "F"),
    ("TEMP", "温度",     "°C"),
]
FUNC_MAP = {k: (n, u) for k, n, u in FUNCS}


# 安全色与 safety_level/safety_color 已拆到 src/core.py（纯函数，便于测试）


def range_value(rng):
    """从 CONF? 的量程串里取第一段数值，如 '+3.0E+01,+1.0E-03' -> 30.0"""
    try:
        return float(str(rng).split(",")[0])
    except Exception:
        return None


SI_PREFIX = {12: "T", 9: "G", 6: "M", 3: "k", 0: "", -3: "m", -6: "µ", -9: "n", -12: "p"}


def base_symbol(key):
    if key in ("DCV", "ACV", "DIOD"):
        return "V"
    if key in ("DCI", "ACI"):
        return "A"
    if key in ("RES", "CONT"):
        return "Ω"
    if key == "CAP":
        return "F"
    if key == "FREQ":
        return "Hz"
    return ""


def unit_from_range(rv, key):
    """按量程选工程单位，使显示的数值与表盘一致。

    例如电阻 30 Ω 量程 -> Ω；3 kΩ 量程 -> kΩ；
    电流 0.3 A 量程 -> mA；电容 3e-9 F 量程 -> nF。
    """
    # 二极管/通断：表盘固定用 V / Ω，没有量程信息也要固定单位
    if key == "DIOD":
        return 1.0, "V"
    if key == "CONT":
        return 1.0, "Ω"
    sym = base_symbol(key)
    if not sym or not rv or rv <= 0:
        return None, None
    if rv >= 1000 and sym == "V":
        return 1.0, "V"
    import math
    e = int(math.floor(math.log10(rv)))
    g = 3 * int(math.floor(e / 3))
    g = max(-12, min(12, g))
    return 10 ** (-g), SI_PREFIX[g] + sym


def scale_unit(v, key):
    """按量级自动选择单位，返回 (倍率, 单位)"""
    a = abs(v)
    if key in ("DCV", "ACV", "DIOD"):
        if a < 1e-6: return 1e9, "nV"
        if a < 1e-3: return 1e6, "µV"
        if a < 1:    return 1e3, "mV"
        if a < 1e3:  return 1, "V"
        return 1e-3, "kV"
    if key in ("DCI", "ACI"):
        if a < 1e-9: return 1e9, "nA"
        if a < 1e-6: return 1e6, "µA"
        if a < 1e-3: return 1e3, "mA"
        if a < 1:    return 1, "A"
        return 1e-3, "kA"
    if key in ("RES", "CONT"):
        if a < 1:    return 1e3, "mΩ"
        if a < 1e3:  return 1, "Ω"
        if a < 1e6:  return 1e-3, "kΩ"
        return 1e-6, "MΩ"
    if key == "CAP":
        if a < 1e-12: return 1e15, "fF"
        if a < 1e-9:  return 1e12, "pF"
        if a < 1e-6:  return 1e9, "nF"
        if a < 1e-3:  return 1e6, "µF"
        if a < 1:     return 1e3, "mF"
        return 1, "F"
    if key == "FREQ":
        if a < 1e3:  return 1, "Hz"
        if a < 1e6:  return 1e-3, "kHz"
        return 1e-6, "MHz"
    return 1, ""


def parse_value(text):
    if not text:
        return None
    s = text.strip().replace("\r", "").replace("\n", " ")
    for tok in s.replace(",", " ").split():
        try:
            return float(tok.strip("+;"))
        except ValueError:
            continue
    return None


def parse_conf(text):
    s = (text or "").strip().strip('"')
    parts = s.split()
    fn = parts[0].upper() if parts else ""
    rng = parts[1].rstrip(",") if len(parts) > 1 else ""
    return fn, rng


def fmt_range(rng):
    if not rng:
        return ""
    out = []
    for part in rng.split(","):
        try:
            out.append(f"{float(part):.6g}")
        except ValueError:
            pass
    return " / ".join(out)


def map_func(fn):
    f = fn.upper()
    if "Z" in f and ("VOLT" in f or f.startswith("Z")):
        return ("DCV", "低阻抗电压", "V")
    if "VOLT" in f:
        return ("ACV", "交流电压", "V") if "AC" in f else ("DCV", "直流电压", "V")
    if "CONT" in f:
        return ("CONT", "通断", "Ω")
    if "DIOD" in f:
        return ("DIOD", "二极管", "V")
    if "RES" in f:
        return ("RES", "电阻", "Ω")
    if "CURR" in f:
        return ("ACI", "交流电流", "A") if "AC" in f else ("DCI", "直流电流", "A")
    if "FREQ" in f:
        return ("FREQ", "频率", "Hz")
    if "CAP" in f:
        return ("CAP", "电容", "F")
    if "TEMP" in f:
        return ("TEMP", "温度", "°C")
    return ("DCV", "直流电压", "V")


class MeterApp:
    def __init__(self, root):
        self.root = root
        self.settings = load_settings()
        self.theme = self.settings.get("theme", "dark")
        C.clear()
        C.update(THEMES.get(self.theme, THEMES["dark"]))
        self._rebuilding = False
        self.ser = None
        self.ser_lock = threading.Lock()
        self.running = False
        self.logging = False
        self.q = queue.Queue()
        self.points = []
        self.values = []
        self.has_sub = False
        self.has_batt = False
        self.sub_fail = 0
        self.sub_meter_val = None
        self.sub_key = "DCV"
        self.sub_name = "直流电压"
        self.sub_factor = None
        self.sub_unit = None
        self.samples = []
        self.ident = ""
        self.base = None
        self.csv_file = None
        self.csv_writer = None
        self.csv_path = None
        self.sample_ms = 1000
        self.fail_count = 0
        self.max_points = 400
        self.alarm_on = False
        self.alarm_lo = None
        self.alarm_hi = None
        self.last_alarm = 0.0
        self.auto_func = True
        self.range_text = ""
        self.func_key = "DCV"
        self.value_text = "—"
        self.value_color = C["text"]
        self.unit_factor = 1.0
        self.unit_name = "V"
        self.range_factor = None
        self.range_unit = None
        self._suffix = ""
        self.safety_on = True
        self._level = -1
        self._blink_job = None
        self._blink_state = False
        self._build_ui()
        self.refresh_ports()
        self.root.after(100, self._drain_queue)

    # ---------------- 基础组件 ----------------
    def _card(self, parent, title=None):
        outer = tk.Frame(parent, bg=C["card"], highlightbackground=C["line"],
                         highlightthickness=1)
        inner = tk.Frame(outer, bg=C["card"])
        inner.pack(fill="both", expand=True, padx=10, pady=6)
        if title:
            tk.Label(inner, text=title, bg=C["card"], fg=C["muted"],
                     font=(FONT, 8)).pack(anchor="w", pady=(0, 4))
        return outer, inner

    def _btn(self, parent, text, cmd, kind="ghost", width=None):
        colors = {
            "primary": (C["accent"], "#ffffff", C["accent2"]),
            "ghost": (C["card2"], C["text"], C["line"]),
            "danger": (C["danger"], "#ffffff", "#e04444"),
        }[kind]
        b = tk.Button(parent, text=text, command=cmd, bd=0, relief="flat",
                      bg=colors[0], fg=colors[1], activebackground=colors[2],
                      activeforeground=colors[1], font=(FONT, 9),
                      cursor="hand2", padx=12, pady=5, highlightthickness=0)
        if width:
            b.config(width=width)
        return b

    # ---------------- UI ----------------
    def _build_ui(self):
        r = self.root
        r.title(f"{APP_NAME} · {APP_SUB}")
        r.geometry("800x600")
        r.minsize(800, 600)
        r.configure(bg=C["bg"])

        # 顶部工具条
        top = tk.Frame(r, bg=C["bg"])
        top.pack(fill="x", padx=12, pady=(10, 6))
        tk.Frame(top, bg=C["bg"], width=4).pack(side="left")

        tk.Label(top, text="串口", bg=C["bg"], fg=C["muted"], font=(FONT, 9)).pack(side="left")
        self.port_var = tk.StringVar()
        self.port_cb = ttk.Combobox(top, textvariable=self.port_var, width=8, state="readonly")
        self.port_cb.pack(side="left", padx=6)
        self._btn(top, "刷新", self.refresh_ports).pack(side="left")
        self.baud_var = tk.StringVar(value="9600")
        ttk.Combobox(top, textvariable=self.baud_var, width=7, state="readonly",
                     values=["9600", "19200"]).pack(side="left", padx=(0, 4))
        self.bits_var = tk.StringVar(value="8")
        ttk.Combobox(top, textvariable=self.bits_var, width=3, state="readonly",
                     values=["8", "7"]).pack(side="left", padx=(0, 4))
        self.parity_var = tk.StringVar(value="N")
        ttk.Combobox(top, textvariable=self.parity_var, width=3, state="readonly",
                     values=["N", "E", "O"]).pack(side="left", padx=(0, 8))
        self.btn_conn = self._btn(top, "连接", self.toggle_connect, "primary")
        self.btn_conn.pack(side="left", padx=8)
        # 右侧控件先占位，保证窄窗口下不会被设备信息挤掉
        self._btn(top, "关于", self.show_about).pack(side="right")
        self.theme_btn = self._btn(
            top, "☀ 浅色" if self.theme == "dark" else "🌙 深色", self.toggle_theme)
        self.theme_btn.pack(side="right", padx=(6, 0))

        # 设备信息放最后：空间不足时由它让位（fill+expand 吸收剩余宽度）
        self.lbl_ident = tk.Label(top, text="未连接", bg=C["bg"], fg=C["muted"],
                                  font=(FONT, 8), anchor="w")
        self.lbl_ident.pack(side="left", fill="x", expand=True, padx=(8, 0))

        # 主体
        body = tk.Frame(r, bg=C["bg"])
        body.pack(fill="both", expand=True, padx=12, pady=(0, 6))

        left = tk.Frame(body, bg=C["bg"], width=262)
        left.pack(side="left", fill="y", padx=(0, 8))
        left.pack_propagate(False)

        # 功能卡：标题行右侧并排两个勾选项
        o, f = self._card(left)
        o.pack(fill="x")
        head = tk.Frame(f, bg=C["card"])
        head.pack(fill="x", pady=(0, 5))
        tk.Label(head, text="测量功能", bg=C["card"], fg=C["muted"],
                 font=(FONT, 8)).pack(side="left")

        self.safety_var = tk.BooleanVar(value=True)
        tk.Checkbutton(head, text="安全配色", variable=self.safety_var,
                       bg=C["card"], fg=C["muted"], selectcolor=C["card2"],
                       activebackground=C["card"], activeforeground=C["text"],
                       font=(FONT, 9), bd=0, highlightthickness=0, padx=0,
                       takefocus=0, command=self._toggle_safety).pack(side="right")

        self.auto_var = tk.BooleanVar(value=True)
        tk.Checkbutton(head, text="自动识别挡位", variable=self.auto_var,
                       bg=C["card"], fg=C["muted"], selectcolor=C["card2"],
                       activebackground=C["card"], activeforeground=C["text"],
                       font=(FONT, 9), bd=0, highlightthickness=0, padx=0,
                       takefocus=0).pack(side="right", padx=(0, 8))

        self.func_var = tk.StringVar(value="直流电压（V）")
        crow = tk.Frame(f, bg=C["card"])
        crow.pack(fill="x")
        self.func_cb = ttk.Combobox(crow, textvariable=self.func_var, state="readonly",
                                    width=13,
                                    values=[f"{n}（{u}）" for _, n, u in FUNCS])
        self.range_lbl = tk.Label(crow, text="", bg=C["card"], fg=C["muted"], font=(FONT, 8))
        self.range_lbl.pack(side="right", padx=(4, 0))
        self.func_cb.pack(side="left")

        # 读数卡
        o2, v = self._card(left)
        o2.pack(fill="both", expand=True, pady=8)
        self.val_canvas = tk.Canvas(v, bg=C["card"], height=38, highlightthickness=0)
        self.val_canvas.pack(fill="both", expand=True)
        self.val_canvas.bind("<Configure>", lambda e: self._draw_value())
        self.unit_lbl = tk.Label(v, text="V", bg=C["card"], fg=C["muted"], font=(FONT, 10))
        self.unit_lbl.pack()

        # 万用表副显示（FETC? @2），仅在设备支持时显示
        self.sub_meter = tk.Label(v, text="", bg=C["card"], fg=C["muted"], font=(FONT, 9))
        self.sub_meter.pack()

        # 副显示 / 显示位数：网格对齐，两行控件左边缘一致
        info = tk.Frame(v, bg=C["card"])
        info.pack(fill="x", pady=(4, 0))
        info.columnconfigure(0, minsize=58)
        info.columnconfigure(1, minsize=56)

        tk.Label(info, text="副显示", bg=C["card"], fg=C["muted"],
                 font=(FONT, 9), anchor="w").grid(row=0, column=0, sticky="w")
        self.sub_var = tk.StringVar(value="平均")
        ttk.Combobox(info, textvariable=self.sub_var, width=4, state="readonly",
                     values=["平均", "最大", "最小", "相对", "无"]).grid(
            row=0, column=1, sticky="w", pady=1)
        self.sub_val = tk.Label(info, text="—", bg=C["card"], fg=C["accent"], font=(FONT, 11))
        self.sub_val.grid(row=0, column=2, sticky="e")

        tk.Label(info, text="显示位数", bg=C["card"], fg=C["muted"],
                 font=(FONT, 9), anchor="w").grid(row=1, column=0, sticky="w", pady=(3, 0))
        self.digits_var = tk.StringVar(value="自动")
        dcb = ttk.Combobox(info, textvariable=self.digits_var, width=4, state="readonly",
                           values=["自动", "3", "4", "5", "6", "7"])
        dcb.grid(row=1, column=1, sticky="w", pady=(3, 0))
        dcb.bind("<<ComboboxSelected>>", lambda e: self._refresh_display())

        btns = tk.Frame(info, bg=C["card"])
        btns.grid(row=1, column=2, sticky="e", pady=(3, 0))
        b_zero = self._btn(btns, "置零", self.set_base)
        b_zero.config(padx=7, pady=3)
        b_zero.pack(side="left")
        b_clear = self._btn(btns, "清除基准", self.clear_base)
        b_clear.config(padx=7, pady=3)
        b_clear.pack(side="left", padx=(4, 0))

        # 统计卡
        o3, s = self._card(left, "统计")
        o3.pack(fill="x")
        self.stat_vars = {}
        sg = tk.Frame(s, bg=C["card"])
        sg.pack(fill="x")
        for i, (k, label) in enumerate([("min", "最小"), ("max", "最大"),
                                        ("avg", "平均"), ("n", "样本")]):
            row_i, col = i // 2, (i % 2) * 2
            tk.Label(sg, text=label, bg=C["card"], fg=C["muted"],
                     font=(FONT, 9)).grid(row=row_i, column=col, sticky="w", pady=1)
            var = tk.StringVar(value="—")
            tk.Label(sg, textvariable=var, bg=C["card"], fg=C["text"],
                     font=(FONT, 9)).grid(row=row_i, column=col + 1, sticky="e", padx=(0, 12))
            self.stat_vars[k] = var
        sg.columnconfigure(1, weight=1)
        sg.columnconfigure(3, weight=1)

        # 报警卡
        o4, a = self._card(left, "上下限报警")
        o4.pack(fill="x", pady=(8, 0))
        ag = tk.Frame(a, bg=C["card"])
        ag.pack(fill="x")
        tk.Label(ag, text="下限", bg=C["card"], fg=C["muted"], font=(FONT, 9)).grid(row=0, column=0, sticky="w")
        self.lo_var = tk.StringVar(value="")
        ttk.Entry(ag, textvariable=self.lo_var, width=7).grid(row=0, column=1, padx=3)
        tk.Label(ag, text="上限", bg=C["card"], fg=C["muted"], font=(FONT, 9)).grid(row=0, column=2, padx=(8, 0))
        self.hi_var = tk.StringVar(value="")
        ttk.Entry(ag, textvariable=self.hi_var, width=7).grid(row=0, column=3, padx=3)
        self.alarm_en = tk.BooleanVar(value=False)
        tk.Checkbutton(ag, text="启用", variable=self.alarm_en, bg=C["card"], fg=C["muted"],
                       selectcolor=C["card2"], activebackground=C["card"],
                       activeforeground=C["text"], font=(FONT, 9), bd=0,
                       highlightthickness=0,
                       command=self._apply_alarm).grid(row=1, column=0, sticky="w", pady=(3, 0))
        self._btn(ag, "应用", self._apply_alarm).grid(row=1, column=3, sticky="e", pady=(3, 0))


        # 右侧图表
        right = tk.Frame(body, bg=C["bg"])
        right.pack(side="left", fill="both", expand=True)
        o5, ch = self._card(right, "趋势")
        o5.pack(fill="both", expand=True)

        # 记录控制条：贴在图表卡片内部底部
        rec = tk.Frame(ch, bg=C["card"])
        rec.pack(fill="x", side="bottom", pady=(8, 0))

        tk.Label(rec, text="间隔(ms)", bg=C["card"], fg=C["muted"],
                 font=(FONT, 8)).pack(side="left")
        self.interval_var = tk.StringVar(value="1000")
        ttk.Spinbox(rec, from_=100, to=60000, increment=100, width=5,
                    textvariable=self.interval_var).pack(side="left", padx=5)
        self.btn_log = self._btn(rec, "开始记录", self.toggle_log, "primary")
        self.btn_log.config(padx=9, pady=4)
        self.btn_log.pack(side="left", padx=(6, 0))
        b_clear = self._btn(rec, "清空", self.clear); b_clear.config(padx=9, pady=4)
        b_clear.pack(side="left", padx=5)
        b_xls = self._btn(rec, "导出 Excel", self.export_excel); b_xls.config(padx=9, pady=4)
        b_xls.pack(side="left")
        self.lbl_file = tk.Label(rec, text="未记录", bg=C["card"], fg=C["muted"], font=(FONT, 8))
        self.lbl_file.pack(side="left", padx=8)

        self.canvas = tk.Canvas(ch, bg=C["card"], highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)
        self.canvas.bind("<Configure>", lambda e: self.redraw())

        # 底部一行：记录控制 + 状态 + 版本
        bar = tk.Frame(r, bg=C["bg"])
        bar.pack(fill="x", side="bottom")
        tk.Frame(bar, bg=C["line"], height=1).pack(fill="x", pady=(0, 6))

        row = tk.Frame(bar, bg=C["bg"])
        row.pack(fill="x", padx=12, pady=(0, 6))

        self.lbl_batt = tk.Label(row, text="", bg=C["bg"], fg=C["muted"], font=(FONT, 8))
        self.lbl_batt.pack(side="right", padx=(0, 12))
        tk.Label(row, text=f"v{APP_VERSION} · 开发者 {APP_AUTHOR} · 协作 {APP_COOP} · {APP_SITE}",
                 bg=C["bg"], fg=C["muted"], font=(FONT, 9), anchor="e").pack(side="right", padx=(8, 0))
        self.status = tk.StringVar(value="就绪")
        self._status_seq = 0
        self._status_idle = "就绪"
        self._hold_until = 0.0
        tk.Label(row, textvariable=self.status, bg=C["bg"], fg=C["muted"],
                 font=(FONT, 9), anchor="w").pack(side="left", fill="x", expand=True, padx=(8, 8))

    def _set_status(self, text, hold=0.0):
        """状态栏写入。

        hold > 0：保持该文本 hold 秒（期间其它状态不覆盖），之后回到常态文字。
        """
        if hold > 0:
            self._hold_until = time.time() + hold
        elif time.time() < self._hold_until:
            return          # 保持期内忽略临时状态（如自动识别提示）
        self._status_seq += 1
        self.status.set(text)
        if hold > 0:
            seq = self._status_seq
            self.root.after(int(hold * 1000), lambda: self._restore_status(seq))

    def _restore_status(self, seq):
        if seq == self._status_seq:
            self.status.set(getattr(self, "_status_idle", "就绪"))

    def toggle_theme(self):
        self.theme = "light" if self.theme == "dark" else "dark"
        C.clear()
        C.update(THEMES[self.theme])
        port = self.port_var.get() if hasattr(self, "port_var") else ""
        self._rebuilding = True
        try:
            for w in self.root.winfo_children():
                w.destroy()
            self._build_ui()
            self._style_ttk()
            self.refresh_ports()
            if port:
                self.port_var.set(port)
            self._draw_value()
            self.redraw()
            if self.ser:
                self.lbl_ident.config(text=self.ident or "已连接")
        finally:
            self._rebuilding = False
        self.settings["theme"] = self.theme
        save_settings(self.settings)
        self._set_status("已切换为" + ("浅色主题" if self.theme == "light" else "深色主题"))

    def show_about(self):
        w = tk.Toplevel(self.root)
        w.title("关于")
        try:
            w.iconbitmap(_resource_path("icon.ico"))
        except Exception:
            pass
        w.configure(bg=C["card"])
        w.resizable(False, False)
        w.transient(self.root)
        try:
            w.grab_set()
        except Exception:
            pass
        pad = 14
        tk.Label(w, text=APP_NAME, bg=C["card"], fg=C["text"],
                 font=(FONT, 12, "bold")).pack(anchor="w", padx=pad, pady=(pad, 1))
        tk.Label(w, text=f"{APP_SUB}　|　版本 v{APP_VERSION}", bg=C["card"], fg=C["muted"],
                 font=(FONT, 8)).pack(anchor="w", padx=pad, pady=(0, 8))

        rows = [
            ("适用型号", "Agilent / Keysight U12xx 系列手持万用表（U1210 / U1230 / U1240 / U1250 / U1270 / U1280）"),
            ("连接方式", "IR-USB 红外电缆（U1173A）+ Prolific PL2303 串口"),
            ("通信参数", "9600 / 8 数据位 / 无校验 / 1 停止位（默认）"),
            ("参数调整", "表内 Setup → MENU 4：BAUD 9600/19200、DATA BIT 8/7、PARITY N/O/E"),
            ("数据命令", "*IDN?、READ?、CONF?（自动识别档位与量程）"),
            ("反偏提示", "二极管档测到负值时，读数旁标注「反偏」（v1.2 新增）"),
            ("安全配色", "ISO 3864-4 / IEC 60073：绿 RAL6032、黄 RAL1003、红 RAL3001；"
                         "电压 >48V 黄、>100V 红、>600V 闪烁；温度 >45/60/70℃ 同规则"),
        ]
        box = tk.Frame(w, bg=C["card"])
        box.pack(fill="x", padx=pad)
        for i, (k, v) in enumerate(rows):
            tk.Label(box, text=k, bg=C["card"], fg=C["muted"], font=(FONT, 8),
                     width=7, anchor="w").grid(row=i, column=0, sticky="nw", pady=2)
            tk.Label(box, text=v, bg=C["card"], fg=C["text"], font=(FONT, 8),
                     justify="left", wraplength=340, anchor="w").grid(
                row=i, column=1, sticky="w", pady=2)

        tk.Frame(w, bg=C["line"], height=1).pack(fill="x", padx=pad, pady=(8, 6))
        tk.Label(w, text=f"开发者：{APP_AUTHOR}（{APP_AUTHOR_CN}）　·　协作：{APP_COOP}", bg=C["card"],
                 fg=C["text"], font=(FONT, 8)).pack(anchor="w", padx=pad)

        contact = tk.Frame(w, bg=C["card"])
        contact.pack(fill="x", padx=pad, pady=(0, 6))
        tk.Label(contact, text=f"邮箱：{APP_EMAIL}", bg=C["card"], fg=C["muted"],
                 font=(FONT, 8)).pack(side="left")
        tk.Label(contact, text="　·　", bg=C["card"], fg=C["muted"],
                 font=(FONT, 8)).pack(side="left")
        link = tk.Label(contact, text=f"网站：{APP_SITE}", bg=C["card"], fg=C["accent"],
                        font=(FONT, 8), cursor="hand2")
        link.pack(side="left")
        link.bind("<Button-1>", lambda e: self._open_site())

        tk.Frame(w, bg=C["line"], height=1).pack(fill="x", padx=pad, pady=(2, 6))
        tk.Label(w, text="特别感谢", bg=C["card"], fg=C["text"],
                 font=(FONT, 8, "bold")).pack(anchor="w", padx=pad)
        tk.Label(w, text="Flávio Martil (@flaviomartil)　·　Divyansh Gupta (@Divyanshgupta2580)\n"
                         "抖音 @我是不会修",
                 bg=C["card"], fg=C["muted"], font=(FONT, 8), justify="left").pack(
                     anchor="w", padx=pad, pady=(0, 8))

        self._btn(w, "关闭", w.destroy, "primary").pack(anchor="e", padx=pad, pady=(0, 10))

        w.update_idletasks()
        x = self.root.winfo_rootx() + (self.root.winfo_width() - w.winfo_width()) // 2
        y = self.root.winfo_rooty() + (self.root.winfo_height() - w.winfo_height()) // 2
        w.geometry(f"+{max(0, x)}+{max(0, y)}")

    def _toggle_safety(self):
        self.safety_on = bool(self.safety_var.get())
        if not self.safety_on:
            self._stop_blink()
            self._set_value(self.fmt_num(self.values[-1] * self.unit_factor)
                            if self.values else "—")
        self._set_status("安全配色已" + ("启用" if self.safety_on else "关闭"))

    def _stop_blink(self):
        if self._blink_job:
            try:
                self.root.after_cancel(self._blink_job)
            except Exception:
                pass
        self._blink_job = None
        self._blink_state = False

    def _blink(self):
        self._blink_state = not self._blink_state
        self._set_value(self._last_text,
                        SAFE_CRIT if self._blink_state else SAFE_RED)
        self._blink_job = self.root.after(450, self._blink)

    def _open_site(self):
        try:
            import webbrowser
            webbrowser.open("https://" + APP_SITE)
        except Exception:
            pass

    def _style_ttk(self):
        st = ttk.Style()
        st.theme_use("clam")
        st.configure("TCombobox", fieldbackground=C["card2"], background=C["card2"],
                     foreground=C["text"], arrowcolor=C["muted"], bordercolor=C["line"],
                     lightcolor=C["card2"], darkcolor=C["card2"], padding=3)
        st.map("TCombobox", fieldbackground=[("readonly", C["card2"])],
               foreground=[("readonly", C["text"])])
        st.configure("TEntry", fieldbackground=C["card2"], foreground=C["text"],
                     bordercolor=C["line"], insertcolor=C["text"])
        st.configure("TSpinbox", fieldbackground=C["card2"], foreground=C["text"],
                     arrowcolor=C["muted"], bordercolor=C["line"])

    # ---------------- 数值显示 ----------------
    def fmt_num(self, x):
        d = getattr(self, "digits_var", None)
        mode = d.get() if d is not None else "自动"
        if mode == "自动":
            return f"{x:.6g}"
        try:
            return f"{x:.{int(mode)}g}"
        except (ValueError, TypeError):
            return f"{x:.6g}"

    def _set_value(self, text, color=None):
        self.value_text = text
        self.value_color = color or C["text"]
        self._draw_value()

    def _refresh_display(self):
        if not getattr(self, "values", None):
            return
        try:
            self._set_value(self.fmt_num(self.values[-1] * self.unit_factor))
            self._update_sub(self.values[-1])
            f = self.unit_factor
            self.stat_vars["min"].set(self.fmt_num(min(self.values) * f))
            self.stat_vars["max"].set(self.fmt_num(max(self.values) * f))
            self.stat_vars["avg"].set(self.fmt_num(sum(self.values) / len(self.values) * f))
            self.redraw()
        except Exception:
            pass

    def _draw_value(self):
        c = self.val_canvas
        c.delete("all")
        w = c.winfo_width() or 260
        h = c.winfo_height() or 80
        txt = self.value_text
        suf = getattr(self, "_suffix", "") or ""
        size = 40
        while size > 14:
            fnt = (FONT, size, "bold")
            fsuf = (FONT, max(9, int(size * 0.42)))
            tw = c.tk.call("font", "measure", fnt, txt)
            sw = c.tk.call("font", "measure", fsuf, suf) if suf else 0
            if tw + sw + 8 <= w - 14:
                break
            size -= 2
        fsuf = (FONT, max(9, int(size * 0.42)))
        tw = c.tk.call("font", "measure", fnt, txt)
        sw = c.tk.call("font", "measure", fsuf, suf) if suf else 0
        x0 = (w - (tw + sw + (8 if suf else 0))) / 2
        c.create_text(x0, h / 2, text=txt, fill=self.value_color,
                      font=(FONT, size, "bold"), anchor="w")
        if suf:
            c.create_text(x0 + tw + 8, h / 2, text=suf, fill=C["muted"],
                          font=fsuf, anchor="w")

    # ---------------- 串口 ----------------
    def refresh_ports(self):
        ports = [p.device for p in list_ports.comports()]
        self.port_cb["values"] = ports
        if ports and (not self.port_var.get() or self.port_var.get() not in ports):
            pref = [p for p in ports if p.upper() == "COM1"] or ports
            self.port_var.set(pref[0])
        if not ports:
            self._set_status("未发现串口，请检查 USB 线")

    def toggle_connect(self):
        if self.ser:
            self.disconnect()
        else:
            self.connect()

    def connect(self):
        port = self.port_var.get()
        if not port:
            messagebox.showwarning("提示", "请先选择一个串口")
            return
        self._set_status(f"{port} 正在探测设备（自动匹配通信参数）…")
        self.btn_conn.config(text="断开")
        threading.Thread(target=self._connect_worker, args=(port,), daemon=True).start()

    def _connect_worker(self, port):
        par = {"N": serial.PARITY_NONE, "E": serial.PARITY_EVEN, "O": serial.PARITY_ODD}
        pref = (int(self.baud_var.get()), int(self.bits_var.get()), self.parity_var.get())
        combos = [pref, (9600, 8, "N"), (19200, 8, "N"),
                  (9600, 7, "N"), (9600, 8, "E"), (9600, 8, "O")]
        seen = set()
        last_err = ""
        for baud, bits, par_name in combos:
            if (baud, bits, par_name) in seen:
                continue
            seen.add((baud, bits, par_name))
            try:
                ser = serial.Serial(port, baud, bytesize=bits,
                                    parity=par[par_name], stopbits=1, timeout=0.05)
            except Exception as e:
                last_err = str(e)
                continue
            ident = ""
            for _ in range(2):
                ident = self._query(ser, "*IDN?")
                if ident and ("U12" in ident.upper() or "AGILENT" in ident.upper()
                              or "KEYSIGHT" in ident.upper()):
                    break
                ident = ""
            if ident:
                self.ser = ser
                self.baud_var.set(str(baud))
                self.bits_var.set(str(bits))
                self.parity_var.set(par_name)
                # 探测副显示与电池能力（多次重试，避免握手后首帧丢包）
                sub0 = self._probe_value(ser, "FETC? @2")
                subconf0 = ""
                if sub0 is not None:
                    # 配置可能偶发拿不到（*E/空），交给循环里继续补查，不在这里判死
                    subconf0 = self._query(ser, "CONF? @2")
                    if subconf0.startswith("*E"):
                        subconf0 = ""
                batt0 = self._probe_value(ser, "SYST:BATT?")
                self.has_sub = sub0 is not None
                self.has_batt = batt0 is not None
                self.q.put(("caps", (self.has_sub, self.has_batt)))
                if sub0 is not None:
                    if subconf0:
                        self.q.put(("subconf", subconf0))
                    self.q.put(("subsample", sub0))
                if batt0 is not None:
                    self.q.put(("batt", batt0))
                # 先发通信参数（会被“完整设备信息”覆盖 5 秒后再回到就绪），保证完整信息可见
                self.q.put(("warn", f"通信参数：{baud} {bits}{par_name}1"))
                self.q.put(("connected", ident))
                return
            try:
                ser.close()
            except Exception:
                pass
        self.q.put(("err", "万用表无响应。\n请检查：表已开机、红外对准（约 1cm）、"
                          "未被其他程序占用、通信参数与表 Setup→MENU4 一致。"
                          + (f"\n（{last_err}）" if last_err else "")))
        self.q.put(("disconnect", None))

    def _probe_value(self, ser, cmd, tries=3):
        """探测型查询：重试若干次，取不到数值返回 None"""
        for _ in range(tries):
            v = parse_value(self._query(ser, cmd))
            if v is not None:
                return v
            time.sleep(0.08)
        return None

    def _query(self, ser, cmd, timeout=0.4):
        """发送一条命令并**等完整应答行**（以 \r\n 结束）。

        早期实现是"等 30ms 有字节就读一次"，会读到上一条命令的尾巴，
        导致表收到残帧而触发蜂鸣。这里改为：
          1) 先清空接收缓存
          2) 一直读到行结束符或超时
          3) 读完后再排空残留字节
        """
        try:
            with self.ser_lock:
                ser.reset_input_buffer()
                ser.write((cmd + "\n").encode())
                buf = b""
                deadline = time.time() + timeout
                while time.time() < deadline:
                    chunk = ser.read(ser.in_waiting or 1)
                    if chunk:
                        buf += chunk
                        if buf.endswith(b"\r\n") or buf.endswith(b"\n"):
                            break
                # 排空可能残留的字节，保证下一条命令从干净状态开始
                if ser.in_waiting:
                    try:
                        ser.read(ser.in_waiting)
                    except Exception:
                        pass
                time.sleep(0.01)   # 命令间隔
                return buf.decode(errors="replace").strip()
        except Exception:
            return ""

    def disconnect(self):
        self.running = False
        self.stop_log()
        time.sleep(0.05)
        try:
            if self.ser:
                self.ser.close()
        except Exception:
            pass
        self.ser = None
        self.btn_conn.config(text="连接")
        self.lbl_ident.config(text="未连接")
        self.sub_meter.config(text="")
        self.lbl_batt.config(text="")
        self.sub_meter_val = None
        self.has_sub = False
        self.has_batt = False
        self.sub_fail = 0
        self._set_status("已断开")

    # ---------------- 采集 ----------------
    def _loop(self):
        n = 0
        while self.running and self.ser:
            t0 = time.time()
            n += 1
            if True:   # 每周期查挡位，切换后 1 秒内更新
                conf = self._query(self.ser, "CONF?")
                if conf:
                    self.q.put(("conf", conf))
            resp = self._query(self.ser, "READ?")
            v = parse_value(resp)
            if v is None:
                if resp.strip():
                    # 表返回了非数字内容（OL / ---- / Err 等），原样显示出来
                    self.fail_count = 0
                    self.q.put(("raw", resp.strip()))
                else:
                    self.fail_count += 1
                    if self.fail_count in (5, 20, 60):
                        self.q.put(("warn", "连续无响应，检查万用表是否进入休眠"))
            else:
                self.fail_count = 0
                self.q.put(("sample", (time.time(), v)))

            if self.has_sub and n % 2 == 0:
                sub = self._query(self.ser, "FETC? @2")
                if not sub or sub.startswith("*E"):
                    self.sub_fail += 1
                    if self.sub_fail >= 20:        # 连续 20 次才认定不支持
                        self.has_sub = False
                        self.q.put(("caps", (False, self.has_batt)))
                else:
                    self.sub_fail = 0
                    sv = parse_value(sub)
                    if sv is not None:
                        self.q.put(("subsample", sv))
                # 副显示的配置（单位/量程）之前没拿到就补查
                if self.has_sub and self.sub_key is None and n % 6 == 0:
                    sc = self._query(self.ser, "CONF? @2")
                    if sc and not sc.startswith("*E"):
                        self.q.put(("subconf", sc))

            if self.has_batt and n % 600 == 1:
                raw = self._query(self.ser, "SYST:BATT?")
                if not raw or raw.startswith("*E"):
                    self.has_batt = False
                    self.q.put(("caps", (self.has_sub, False)))
                else:
                    b = parse_value(raw)
                    if b is not None:
                        self.q.put(("batt", b))

            dt = self.sample_ms / 1000.0 - (time.time() - t0)
            if dt > 0:
                time.sleep(dt)

    def start_acq(self):
        if self.running:
            return
        self.running = True
        threading.Thread(target=self._loop, daemon=True).start()

    def toggle_log(self):
        if self.logging:
            self.stop_log()
        else:
            self.start_log()

    def start_log(self):
        if not self.ser:
            messagebox.showwarning("提示", "请先连接设备")
            return
        default = os.path.join(os.path.expanduser("~"), "Documents",
                               "U1273A_" + datetime.datetime.now().strftime("%Y%m%d_%H%M%S") + ".csv")
        path = filedialog.asksaveasfilename(defaultextension=".csv",
                                            initialfile=os.path.basename(default),
                                            initialdir=os.path.dirname(default),
                                            filetypes=[("CSV 文件", "*.csv")])
        if not path:
            return
        try:
            self.csv_file = open(path, "w", newline="", encoding="utf-8-sig")
            self.csv_writer = csv.writer(self.csv_file)
            self.csv_writer.writerow(["时间", "读数", "单位", "功能"])
            self.csv_path = path
        except Exception as e:
            messagebox.showerror("创建文件失败", str(e))
            return
        self.logging = True
        self.btn_log.config(text="停止记录")
        self.lbl_file.config(text=os.path.basename(path))
        self._set_status("记录中 → " + path)

    def stop_log(self):
        self.logging = False
        if self.csv_file:
            try:
                self.csv_file.flush()
                self.csv_file.close()
            except Exception:
                pass
        self.csv_file = None
        self.csv_writer = None
        if hasattr(self, "btn_log"):
            self.btn_log.config(text="开始记录")
        if self.csv_path:
            self._set_status("已停止记录：" + os.path.basename(self.csv_path))

    def clear(self):
        self._suffix = ""
        self.points.clear()
        self.values.clear()
        self.samples.clear()
        for k in ("min", "max", "avg"):
            self.stat_vars[k].set("—")
        self.stat_vars["n"].set("0")
        self._set_value("—")
        self.sub_val.config(text="—")
        self.redraw()

    def set_base(self):
        if self.values:
            self.base = self.values[-1]
            self._set_status(f"相对基准已设为 {self.base:.6g}")
        else:
            self._set_status("暂无数据，无法置零")

    def clear_base(self):
        self.base = None
        self._set_status("基准已清除")

    def _apply_alarm(self):
        self.alarm_on = bool(self.alarm_en.get())
        try:
            self.alarm_lo = float(self.lo_var.get()) if self.lo_var.get().strip() else None
        except ValueError:
            self.alarm_lo = None
        try:
            self.alarm_hi = float(self.hi_var.get()) if self.hi_var.get().strip() else None
        except ValueError:
            self.alarm_hi = None
        self._set_status("报警已启用" if self.alarm_on else "报警已关闭")

    # ---------------- 队列 ----------------
    def _drain_queue(self):
        if self._rebuilding:
            self.root.after(80, self._drain_queue)
            return
        try:
            for _ in range(60):
                kind, payload = self.q.get_nowait()
                if kind == "connected":
                    parts = [x.strip() for x in payload.split(",")]
                    short = " · ".join(parts[1:]) if len(parts) >= 4 else payload
                    if len(parts) >= 4:
                        short = f"{parts[1]} · {parts[2]} · {parts[3]}"
                    self.lbl_ident.config(text=short)
                    self._set_status(payload, hold=5.0)
                    self.start_acq()
                elif kind == "sample":
                    self._on_sample(*payload)
                elif kind == "conf":
                    self._apply_conf(payload)
                elif kind == "subconf":
                    self._apply_subconf(payload)
                elif kind == "subsample":
                    self.sub_meter_val = payload
                    self._show_sub()
                elif kind == "batt":
                    pct = max(0.0, min(100.0, float(payload)))
                    self.lbl_batt.config(text=f"电量 {pct:.0f}%")
                elif kind == "caps":
                    self.has_sub, self.has_batt = payload
                    if not self.has_sub:
                        self.sub_meter.config(text="")
                elif kind == "err":
                    self._set_status(payload)
                    messagebox.showerror("连接失败", payload)
                elif kind == "raw":
                    txt = str(payload).strip()
                    self._set_value(txt[:14] if len(txt) <= 14 else "…", C["muted"])
                    self._set_status("表返回：" + txt)
                elif kind == "warn":
                    self._set_status(payload)
                elif kind == "disconnect":
                    self.disconnect()
        except queue.Empty:
            pass
        self.root.after(80, self._drain_queue)

    def _apply_subconf(self, text):
        """万用表副显示的配置（CONF? @2）"""
        fn, rng = parse_conf(text)
        if not fn:
            return
        key, nice, unit = map_func(fn)
        self.sub_key = key
        self.sub_name = nice
        rv = range_value(rng)
        self.sub_factor, self.sub_unit = unit_from_range(rv, key)
        self._show_sub()

    def _show_sub(self):
        if self.sub_meter_val is None:
            return
        v = self.sub_meter_val
        if abs(v) >= OL_THRESHOLD:
            txt = "OL"
        elif abs(v) < 1e-12:
            # 副显示为 0 时不要出现 "0 nV" 这种怪单位，直接显示 0
            txt = "0"
        elif getattr(self, "sub_factor", None) is not None:
            f, u = self.sub_factor, self.sub_unit
            txt = f"{self.fmt_num(v * f)} {u}"
        else:
            # 副显示量程未知时按电压 V 显示（FETC? @2 的原始量纲就是伏特）
            sym = base_symbol(self.sub_key) or "V"
            txt = f"{self.fmt_num(v)} {sym}"
        self.sub_meter.config(text=f"表副显示  {txt}  ({self.sub_name})")

    def _apply_conf(self, text):
        fn, rng = parse_conf(text)
        if not fn:
            return
        key, nice, unit = map_func(fn)
        self.range_text = fmt_range(rng)
        self.range_lbl.config(text=("量程 " + self.range_text) if self.range_text else "")
        # 显示单位跟随表盘量程（不再按读数大小自动切换 SI 前缀）
        rv = range_value(rng)
        self.range_factor, self.range_unit = unit_from_range(rv, key)
        self._status_idle = f"{nice}" + (f"｜量程 {self.range_text}" if self.range_text else "")
        if self.auto_var.get() and key != self.func_key:
            self.func_key = key
            self.func_var.set(f"{nice}（{unit}）")
            self.unit_lbl.config(text=unit)
            # 档位变了：清掉旧曲线与统计，避免不同功能的数值混在一起
            self.points.clear()
            self.values.clear()
            for k in ("min", "max", "avg"):
                self.stat_vars[k].set("—")
            self.stat_vars["n"].set("0")
            self.sub_val.config(text="—")
            self._set_value("—")
            self.redraw()
            self._set_status(f"自动识别：{nice}｜量程 {self.range_text}（曲线已重置）")
        else:
            self._set_status(self._status_idle)

    def _on_func_change(self):
        name = self.func_var.get().split("（")[0]
        for k, n, u in FUNCS:
            if n == name:
                self.func_key = k
                self.unit_lbl.config(text=u)
                break

    def _on_sample(self, ts, v):
        try:
            self.sample_ms = max(100, int(self.interval_var.get()))
        except Exception:
            self.sample_ms = 1000
        _, base_unit = FUNC_MAP.get(self.func_key, ("", ""))
        if getattr(self, "range_factor", None) is not None:
            factor, unit = self.range_factor, self.range_unit
        else:
            factor, unit = scale_unit(v, self.func_key)
        self.unit_factor = factor
        self.unit_name = unit or base_unit
        self.unit_lbl.config(text=self.unit_name)

        if abs(v) >= OL_THRESHOLD:
            self._stop_blink()
            self._level = -1
            self._suffix = ""
            self.unit_factor = 1.0
            self.unit_name = base_unit
            self.unit_lbl.config(text=base_unit)
            self._set_value("OL")
            self.sub_val.config(text="—")
            self._write_row(ts, "OL", base_unit)
            return

        level = safety_level(v, self.func_key) if self.safety_on else -1
        color = C["text"]
        if level >= 0:
            color = safety_color(level)
        if self.alarm_on and level < 1:
            hi_bad = self.alarm_hi is not None and v > self.alarm_hi
            lo_bad = self.alarm_lo is not None and v < self.alarm_lo
            if hi_bad or lo_bad:
                color = C["danger"]
        self._suffix = "反偏" if (self.func_key == "DIOD" and v < 0) else ""
        text = self.fmt_num(v * factor) + SAFETY_TEXT.get(level, "")
        self._last_text = text
        self._level = level
        self._set_value(text, color)
        if level == 3 and self._blink_job is None:
            self._blink_job = self.root.after(450, self._blink)
        elif level != 3 and self._blink_job is not None:
            self._stop_blink()
            self._set_value(text, color)
        self.values.append(v)
        if len(self.values) > 200000:
            self.values = self.values[-100000:]
        self.points.append((ts, v))
        if len(self.points) > self.max_points:
            self.points = self.points[-self.max_points:]
        self.samples.append((ts, v, self.func_key, unit))
        if len(self.samples) > 300000:
            self.samples = self.samples[-150000:]

        f = self.unit_factor
        self.stat_vars["min"].set(self.fmt_num(min(self.values) * f))
        self.stat_vars["max"].set(self.fmt_num(max(self.values) * f))
        self.stat_vars["avg"].set(self.fmt_num(sum(self.values) / len(self.values) * f))
        self.stat_vars["n"].set(str(len(self.values)))
        self._update_sub(v)
        self._check_alarm(v, ts)
        self._write_row(ts, v, self.unit_name)
        self.redraw()

    def _update_sub(self, v):
        mode = self.sub_var.get()
        if mode == "无":
            self.sub_val.config(text="—")
        elif mode == "平均":
            self.sub_val.config(text=self.fmt_num(sum(self.values)/len(self.values) * self.unit_factor))
        elif mode == "最大":
            self.sub_val.config(text=self.fmt_num(max(self.values) * self.unit_factor))
        elif mode == "最小":
            self.sub_val.config(text=self.fmt_num(min(self.values) * self.unit_factor))
        else:
            self.sub_val.config(
                text=self.fmt_num((v - self.base) * self.unit_factor) if self.base is not None else "—")

    def _check_alarm(self, v, ts):
        need = False
        level = getattr(self, "_level", -1)
        if level == 3:
            need = True
        elif self.alarm_on and level < 1:
            hi_bad = self.alarm_hi is not None and v > self.alarm_hi
            lo_bad = self.alarm_lo is not None and v < self.alarm_lo
            need = bool(hi_bad or lo_bad)
        if not need:
            return
        if ts - self.last_alarm <= 2:
            return
        self.last_alarm = ts
        try:
            import winsound
            winsound.Beep(1400 if level == 3 else 1100, 140)
        except Exception:
            pass
        tag = "超出 CAT IV 量程" if level == 3 else "超限"
        self._set_status(f"{tag}：{self.fmt_num(v * self.unit_factor)} {self.unit_name}")

    def _write_row(self, ts, v, unit):
        if not (self.logging and self.csv_writer):
            return
        try:
            val = v if isinstance(v, str) else f"{v:.9g}"
            self.csv_writer.writerow([
                datetime.datetime.fromtimestamp(ts).strftime("%Y-%m-%d %H:%M:%S.%f")[:-3],
                val, unit, self.func_key])
            self.csv_file.flush()
        except Exception as e:
            self.logging = False
            self._set_status("写文件失败：" + str(e))

    # ---------------- Excel ----------------
    def export_excel(self):
        if not self.samples:
            messagebox.showinfo("提示", "还没有数据")
            return
        path = filedialog.asksaveasfilename(defaultextension=".xlsx",
                                            initialfile="U1273A_" +
                                            datetime.datetime.now().strftime("%Y%m%d_%H%M%S") + ".xlsx",
                                            filetypes=[("Excel 工作簿", "*.xlsx")])
        if not path:
            return
        try:
            from openpyxl import Workbook
            from openpyxl.chart import LineChart, Reference
            wb = Workbook()
            ws = wb.active
            ws.title = "数据"
            ws.append(["时间", "读数", "功能", "单位"])
            for ts, v, fk, u in self.samples:
                ws.append([datetime.datetime.fromtimestamp(ts), v, fk, u])
            for row in ws.iter_rows(min_row=2, min_col=1, max_col=1):
                row[0].number_format = "yyyy-mm-dd hh:mm:ss.000"
            ws.column_dimensions["A"].width = 22
            ws.column_dimensions["B"].width = 14
            if len(self.samples) > 1:
                ch = LineChart()
                ch.title = "趋势"
                ch.y_axis.title = self.samples[-1][3]
                ch.x_axis.title = "样本序号"
                data = Reference(ws, min_col=2, min_row=2, max_row=len(self.samples) + 1)
                ch.add_data(data, titles_from_data=False)
                ch.height, ch.width = 9, 20
                ws.add_chart(ch, "F2")
            ws2 = wb.create_sheet("统计")
            ws2.append(["项目", "数值"])
            ws2.append(["样本数", len(self.values)])
            if self.values:
                ws2.append(["最小值", min(self.values)])
                ws2.append(["最大值", max(self.values)])
                ws2.append(["平均值", sum(self.values)/len(self.values)])
            wb.save(path)
            self._set_status("已导出：" + os.path.basename(path))
            messagebox.showinfo("完成", "已导出到：\n" + path)
        except Exception as e:
            messagebox.showerror("导出失败", str(e))

    # ---------------- 绘图 ----------------
    def redraw(self):
        c = self.canvas
        c.delete("all")
        w = c.winfo_width() or 600
        h = c.winfo_height() or 400
        if not self.points:
            c.create_text(w/2, h/2, text="暂无数据", fill=C["muted"], font=(FONT, 11))
            return
        f = self.unit_factor
        vals = [p[1] * f for p in self.points]
        vmin, vmax = min(vals), max(vals)
        if vmax == vmin:
            vmax, vmin = vmax + 1, vmin - 1
        pad = (vmax - vmin) * 0.1
        vmin -= pad
        vmax += pad
        ml, mr, mt, mb = 72, 16, 14, 34
        pw, ph = w - ml - mr, h - mt - mb
        for i in range(5):
            y = mt + ph * i / 4
            c.create_line(ml, y, ml + pw, y, fill=C["grid"])
            val = vmax - (vmax - vmin) * i / 4
            c.create_text(ml - 8, y, text=self.fmt_num(val), anchor="e",
                          font=(FONT, 8), fill=C["muted"])
        c.create_text(ml + 4, mt - 4, text=self.unit_name, anchor="w",
                      font=(FONT, 8), fill=C["muted"])
        n = len(self.points)
        coords = []
        for i, (_, v) in enumerate(self.points):
            x = ml + (pw * i / max(1, n - 1))
            y = mt + ph * (1 - (v * f - vmin) / (vmax - vmin))
            coords += [x, y]
        if len(coords) >= 4:
            c.create_line(*coords, fill=C["accent"], width=2)
        elif coords:
            c.create_oval(coords[0]-3, coords[1]-3, coords[0]+3, coords[1]+3,
                          fill=C["accent"], outline="")
        c.create_text(ml + pw / 2, h - 14, text="采样点数  %d" % n,
                      font=(FONT, 8), fill=C["muted"])


def _resource_path(name):
    """源码运行 / PyInstaller 打包后都能找到资源"""
    base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, name)


def main():
    root = tk.Tk()
    try:
        root.iconbitmap(_resource_path("icon.ico"))
    except Exception:
        pass
    app = MeterApp(root)
    app._style_ttk()
    root.protocol("WM_DELETE_WINDOW", lambda: (app.disconnect(), root.destroy()))
    root.mainloop()


if __name__ == "__main__":
    main()
