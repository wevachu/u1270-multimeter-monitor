# 安捷伦 / 是德 U1270 系列万用表上位机软件

[![Release](https://img.shields.io/github/v/release/wevachu/u1270-multimeter-monitor?color=blue)](https://github.com/wevachu/u1270-multimeter-monitor/releases)
[![Stars](https://img.shields.io/github/stars/wevachu/u1270-multimeter-monitor?color=yellow)](https://github.com/wevachu/u1270-multimeter-monitor/stargazers)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.9%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Platform](https://img.shields.io/badge/Windows-10%20%7C%2011-0078D4)](https://github.com/wevachu/u1270-multimeter-monitor/releases)

[English](README.en.md) · 中文

> 开源、免安装的 Windows 上位机，用于读取 **Agilent / Keysight U1270 系列**手持万用表的读数，
> 支持实时曲线、统计、CSV 记录、Excel 导出，并按 **ISO 3864** 安全色对电压/温度做分级提示。

**开发者**：wevachu · **协作**：DeepSeek · **网站**：https://wevachu.com

---

## 支持的型号

| 型号 | 状态 | 说明 |
|---|---|---|
| **Keysight U1273A** | ✅ 已实测 | 固件 V01.95，作者自用机 |
| **Agilent U1272A** | 🟡 同系列，预期可用 | 协议一致，等待实测反馈 |
| **Agilent U1271A** | 🟡 同系列，预期可用 | 同上 |
| **Keysight U1273AX** | 🟡 同系列，预期可用 | 同上 |
| U1230 / U1240 / U1250 / U1280 系列 | ⚪ 待验证 | 同为手持表 + IR-USB，但命令集可能不同 |
| 台式表（34401A / 34461A / 34465A…） | ❌ 不支持 | 走 LAN/USB-TMC + 完整 SCPI，与本项目协议不同 |

> 完整矩阵、测试方法与反馈模板见 [docs/compatibility.md](docs/compatibility.md)。
> **如果你手里有其他型号，欢迎跑一次并把结果贴到 Issue #10。**

## 功能特性

- **自动识别档位**：周期性读取 `CONF?`，旋钮一转，功能名/单位/量程自动跟随
- **实时读数**：大字显示，单位自动换算（pF–mF、µV–kV、mΩ–MΩ…）
- **趋势曲线**：自动缩放，切档自动重置，避免不同功能数据串在一起
- **统计与副显示**：最小/最大/平均/样本数；副显示支持相对值（置零）
- **安全配色（ISO 3864-4 / IEC 60073）**
  - 电压：≤48 V 默认、48–100 V 黄、100–600 V 红、>600 V 深红闪烁
  - 温度：45 / 60 / 70 ℃ 三档烫伤预警
  - 通断 <25 Ω、电阻 <1 Ω、二极管正常压降 → 绿色
- **数据记录**：CSV（毫秒时间戳）、Excel（含趋势图 + 统计页）
- **其他**：深浅主题、显示位数（自动/3–7 位）、串口参数自动匹配、二极管「反偏」标记

## 截图

**深色主题（默认）**

![深色界面](docs/screenshot.png)

**浅色主题**

![浅色界面](docs/screenshot-light.png)

**主题切换演示**

![主题切换](docs/demo.gif)

![ISO 3864 安全色](docs/safety-colors.png)

## 快速开始

### 方式一：下载即用（推荐）

到 [Releases](https://github.com/wevachu/u1270-multimeter-monitor/releases) 下载
`U1270-Monitor-vX.Y.Z-win64.zip`，解压后进入文件夹双击 exe。

> 这是**文件夹版（onedir）**，`_internal` 是运行时依赖，不能只拷 exe。

### 方式二：源码运行

```bash
pip install -r requirements.txt
python src/U1270_Monitor.py
```

### 方式三：自行打包

完整说明见 [docs/build.md](docs/build.md)（含 **32 位** 版本的构建方法）。

```bash
pip install pyinstaller
pyinstaller --noconfirm --onedir --windowed --name U1270_Monitor src/U1270_Monitor.py
```

> ⚠️ 请用 `--onedir`。`--onefile` 在部分机器上会报 `Could not create temporary directory`。

## 硬件与驱动

| 项目 | 说明 |
|---|---|
| 接口 | U1173A IR-USB 红外电缆（内置 Prolific PL2303） |
| 串口参数 | 9600 / 8 数据位 / 无校验 / 1 停止位（表内 Setup → MENU 4 可改） |
| 驱动 | ⚠️ **PL2303HXA 老芯片必须用 3.3.2.102 版驱动**，新版驱动会拒绝该芯片 |

若设备管理器显示「PL2303HXA自2012已停产，请联系供货商」且没有 COM 口，
请按 [docs/driver.md](docs/driver.md) 降级驱动。

配套软件（官方 Logger、驱动、固件更新器）的下载地址、SHA-256 与注意事项见
[docs/resources.md](docs/resources.md)。

## 使用说明

1. 插好红外线、打开万用表、红外窗口对准线夹（约 1 cm）
2. 打开软件 → 选择串口 → **连接**（状态栏出现 `Agilent Technologies,U1273A,...` 即成功）
3. 转动万用表旋钮，软件自动跟随档位
4. 需要记录时点 **开始记录**（CSV），或 **导出 Excel**（含图表）

## 常见问题 FAQ

**Q：连不上，提示「万用表无响应」？**
按顺序查：① 表是否开机 ② 红外是否对准 ③ 设备管理器里 COM 口是否正常 ④ 是否被其他软件（Keysight Meter Logger）占用。

**Q：软件显示 `OL`？**
超量程（表返回 `9.9E+37`）。软件不会把它计入统计，也不会画到曲线上。

**Q：为什么不显示表盘第二行（副显示）？**
`READ?` 只返回主显示值，副显示（OL、温度、单位等）无法通过命令读取。

**Q：能不能远程切换档位？**
固件 V01.95 不支持 `CONF:...` 设置命令；4.02+ 固件才具备完整 SCPI。

**Q：为什么和 Keysight 官方软件不能同时开？**
串口独占，同一个 COM 口只能被一个程序打开。

## 技术细节

### 通信协议（实测）

| 命令 | 返回示例 | 说明 |
|---|---|---|
| `*IDN?` | `Agilent Technologies,U1273A,MY54110066,V01.95` | 型号 / 序列号 / 固件 |
| `READ?` | `+5.24117000E+00` | 主显示读数（超量程 `+9.90000000E+37`） |
| `CONF?` | `"VOLT:AC +1.00000000E+03,+1.00000000E-01"` | 功能 + 量程 + 分辨率 |
| `STAT?` | `"000001000312L00000000"` | 面板状态位（含义未完全解析） |
| 其他（`FUNC?`、`MEAS?`、`CONF:...`） | `*E` | 该固件不支持 |

### 代码结构

```
src/U1270_Monitor.py   主程序（tkinter 界面 + 串口采集）
src/core.py            纯函数：安全色分级（可单测）
tests/test_safety_level.py   114 个边界测试
docs/                  截图、驱动说明、兼容性矩阵
```

## 路线图

- [ ] 32 位（x86）构建 — Issue #7
- [ ] Windows 7 兼容性验证 — Issue #8
- [ ] Linux / macOS 支持 — Issue #4
- [ ] 型号兼容性矩阵 — Issue #10
- [ ] 固件 4.02 完整 SCPI（远程切档、触发）
- [ ] 长时间记录按小时分段
- [ ] 多语言界面
- [ ] 启用 GitHub Actions（账号级限制，已提交社区咨询；本地用 `check.bat` 代替）

## 参与贡献

非常欢迎！哪怕只是跑一次并把结果贴上来，也很有价值。

**零门槛**：
- 用你的型号测一次，把结果发到 [Issue #10](https://github.com/wevachu/u1270-multimeter-monitor/issues/10)
- 补充截图到 `docs/`
- 帮忙校对英文文档

**写代码**：先跑一遍 `check.bat`（Windows）或 `./check.sh`（Linux/macOS），
它会跑语法检查 + 114 个单元测试 + ruff，与 CI 内容一致。
详见 [CONTRIBUTING.md](CONTRIBUTING.md)。

适合上手的 Issue：[`good first issue`](https://github.com/wevachu/u1270-multimeter-monitor/labels/good%20first%20issue)

## 贡献者

| 贡献者 | 内容 |
|---|---|
| [@Divyanshgupta2580](https://github.com/Divyanshgupta2580) | 英文 README 校对（PR #5） |
| [@flaviomartil](https://github.com/flaviomartil) | 拆分 `core.py` + 114 个单元测试（PR #6） |

## 版权与授权

**Copyright © 2026 wevachu** · https://wevachu.com · 1107672@qq.com

- 源码文件头部均带作者与版权声明，**请勿移除**
- 二次开发、fork、再分发时必须保留署名，不得声称原创
- **禁止未经授权的商业售卖**（平台售卖、二次销售、付费分发、SaaS）
- 完整条款见 [NOTICE](NOTICE)

> ⚠️ 当前 LICENSE 为 MIT，MIT 允许商业使用；上述"禁止售卖"目前是作者意愿声明。
> 如需法律强制力，应更换为非商业许可证（如 PolyForm Noncommercial 1.0.0）。

## 许可证

[MIT](LICENSE)

## 免责声明

本软件仅用于辅助显示与记录，**不能替代万用表本身的安全判断**。
高压测量存在电击与设备损坏风险，请遵守仪器说明书与当地电气安全规范（如 IEC 61010）。
