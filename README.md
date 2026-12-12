# 安捷伦 / 是德 U1270 系列万用表上位机软件

[![Release](https://img.shields.io/github/v/release/wevachu/u1270-multimeter-monitor?color=blue)](https://github.com/wevachu/u1270-multimeter-monitor/releases)
[![Stars](https://img.shields.io/github/stars/wevachu/u1270-multimeter-monitor?color=yellow)](https://github.com/wevachu/u1270-multimeter-monitor/stargazers)
[![CI](https://github.com/wevachu/u1270-multimeter-monitor/actions/workflows/ci.yml/badge.svg)](https://github.com/wevachu/u1270-multimeter-monitor/actions)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

> 一个开源、轻量的数据采集上位机，支持 **Agilent / Keysight U1272A、U1273A** 手持万用表（IR-USB 红外接口）。
> 自动识别档位与量程，实时曲线、统计、CSV 记录、Excel 导出，并按 ISO 3864 安全色做电压/温度分级提示。

**开发者**：wevachu · **协作**：DeepSeek · **网站**：https://wevachu.com

---

## English

**Agilent / Keysight U1270 Series Multimeter PC Monitor** — a lightweight, open-source data logger for
Agilent / Keysight **U1272A** and **U1273A** handheld digital multimeters (DMMs) over the U1173A IR-USB cable.

- **Auto function detection** — polls `CONF?` and follows the rotary switch (function, range, and unit)
- **Live readings & trend chart** — automatic unit scaling (`pF`–`mF`, `µV`–`kV`, `mΩ`–`MΩ`)
- **Safety colour coding** per **ISO 3864-4 / IEC 60073** — 4 voltage levels (48 / 100 / 600 V),
  temperature burn thresholds (45 / 60 / 70 °C), and continuity, resistance, and diode states
- **Data logging** — CSV with millisecond timestamps and Excel export with trend chart
- **Extras** — light/dark theme, significant-digit control, automatic serial-port negotiation, and reverse-bias indicator

**Requirements**: Windows 10/11, Python 3.9+, `pyserial`, `openpyxl`.
```bash
pip install -r requirements.txt
python src/U1270_Monitor.py
```

**Hardware note**: The U1173A cable uses a Prolific PL2303 chip. Older **PL2303HXA** chips require
driver **3.3.2.102**, as newer drivers intentionally reject them (see [docs/driver.md](docs/driver.md)).

Pull requests are welcome — see [CONTRIBUTING.md](CONTRIBUTING.md). Licensed under MIT.

---

## ✨ 功能

- **自动识别档位**：周期性读取 `CONF?`，旋钮一转，界面自动切换功能名、单位、量程
- **实时读数**：大字显示 + 自动单位换算（pF/nF/µF/mF、µV/mV/V/kV、mΩ/Ω/kΩ/MΩ…）
- **趋势曲线**：自动缩放，切换档位自动重置，避免不同功能数据混在一起
- **统计**：最小值 / 最大值 / 平均值 / 样本数，副显示支持"相对值（置零）"
- **安全配色（ISO 3864 / IEC 60073）**：
  - 电压：≤48 V 默认、48–100 V 黄、100–600 V 红、>600 V 深红闪烁
  - 温度：45 °C 黄、60 °C 红、70 °C 深红闪烁（烫伤阈值）
  - 通断 <25 Ω 绿、电阻 <1 Ω 绿、二极管 0.1–0.9 V 绿
- **数据记录**：CSV（带毫秒时间戳）与 Excel（含趋势图 + 统计页）
- **其他**：深浅主题切换、显示位数（自动/3–7 位）、串口参数自动匹配、二极管"反偏"标记

## 📷 截图

安全色对照（按 ISO 3864-4 的标准色值）：

![ISO 3864 安全色](docs/safety-colors.png)

## 🚀 快速开始

### 环境

- Windows 10 / 11
- Python 3.9+
- 依赖：`pyserial`、`openpyxl`

```bash
pip install -r requirements.txt
python src/U1270_Monitor.py
```

### 打包成 exe（可选）

64 位（x64）：

```bash
pip install pyinstaller
pyinstaller --noconfirm --onefile --windowed --name U1270_Monitor src/U1270_Monitor.py
```

32 位（x86，适用于老工控机）：使用 32 位 Python（建议 3.8-3.11）构建，依赖均为纯 Python 或有 32 位 wheel。使用 `--onedir`（不要用 `--onefile`，onefile 在部分机器上可能报 `Could not create temporary directory`）。

```bat
py -3.11-32 -m pip install -r requirements.txt pyinstaller
py -3.11-32 -m PyInstaller --noconfirm --clean --onedir --windowed --name U1270_Monitor_x86 src\U1270_Monitor.py
```

也可直接运行仓库自带的 `build-x86.bat`。产物目录为 `dist\U1270_Monitor_x86\`，发布时建议打包为 `U1270-Monitor-vX.Y.Z-win32.zip`。

## 🔌 硬件与驱动

| 项目 | 说明 |
|---|---|
| 接口 | U1173A IR-USB 红外电缆（内置 Prolific PL2303） |
| 串口参数 | 9600 / 8 数据位 / 无校验 / 1 停止位（表内 Setup → MENU 4 可改 19200、7 位、校验） |
| 驱动 | ⚠️ **PL2303HXA 老芯片必须使用 3.3.2.102 版驱动**，新版驱动会显示"PL2303HXA自2012已停产"且不创建 COM 口 |

> 若设备管理器里出现 "PL2303HXA自2012已停产，请联系供货商"，请降级驱动，详见 [docs/driver.md](docs/driver.md)。

## 📡 通信协议（实测）

U1273A（固件 V01.95）支持的命令非常有限，以下均为实测结果：

| 命令 | 返回示例 | 说明 |
|---|---|---|
| `*IDN?` | `Agilent Technologies,U1273A,MY54110066,V01.95` | 型号 / 序列号 / 固件版本 |
| `READ?` | `+5.24117000E+00` | 主显示读数（超量程时 `+9.90000000E+37`） |
| `CONF?` | `"VOLT:AC +1.00000000E+03,+1.00000000E-01"` | 当前功能 + 量程 + 分辨率 |
| `STAT?` | `"000001000312L00000000"` | 面板状态位（含义未完全解析） |
| 其他（`FUNC?`、`MEAS?`、`CONF:...` 等） | `*E` | 该固件不支持 |

> 完整 SCPI（远程切档、设量程、触发）需要 **固件 4.02+**，本软件暂未覆盖。

## ⚠️ 已知限制

- 只读取**主显示**；表的副显示（第二行，如 OL、温度、单位）无法获取
- 固件 V01.95 不支持远程设置档位/量程，只能读取
- 与 Keysight 官方 Handheld Meter Logger **不能同时打开**（串口独占）
- 表默认 10 分钟自动关机，长时间记录前请在 Setup → MENU 3 → APO 调整

## 🗺 路线图

- [ ] 支持固件 4.02 的完整 SCPI（远程切档、量程、触发）
- [ ] 长时间记录按小时自动分段
- [ ] 数据回放 / 游标测量
- [ ] 多语言（English / 繁體中文）
- [ ] 单元测试与 CI

## 🤝 参与贡献

欢迎提交 Issue 和 PR，详见 [CONTRIBUTING.md](CONTRIBUTING.md)。

觉得有用的话，点个 ⭐ 就是最大的支持。

## 🙏 贡献者 / Contributors

感谢以下朋友帮助完善这个项目：

| 贡献者 | 内容 |
|---|---|
| [@Divyanshgupta2580](https://github.com/Divyanshgupta2580) | 英文 README 校对（PR #5） |
| [@flaviomartil](https://github.com/flaviomartil) | 拆分 `safety_level` 到 `core.py`，补充 114 个单元测试（PR #6） |

## 📄 许可证

[MIT](LICENSE)

## ⚖️ 免责声明

本软件仅用于辅助显示与记录，**不能替代万用表本身的安全判断**。高压测量存在电击与设备损坏风险，请遵守仪器说明书与当地电气安全规范（如 IEC 61010）。
