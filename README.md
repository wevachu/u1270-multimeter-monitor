# 安捷伦 / 是德 手持万用表上位机数据采集软件

<div align="center">

**把手持万用表的读数，变成可看、可存、可分析的数据**

[![Release](https://img.shields.io/github/v/release/wevachu/u12xx-multimeter-monitor?color=2563eb&label=release)](https://github.com/wevachu/u12xx-multimeter-monitor/releases)
[![License](https://img.shields.io/badge/license-MIT-22c55e)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.9%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Platform](https://img.shields.io/badge/platform-Windows%2010%20%7C%2011-0078D4)](https://github.com/wevachu/u12xx-multimeter-monitor/releases)
[![Tests](https://img.shields.io/badge/tests-120%20passed-16a34a)](tests)
[![PRs](https://img.shields.io/badge/PRs-welcome-brightgreen)](CONTRIBUTING.md)
[![Stars](https://img.shields.io/github/stars/wevachu/u12xx-multimeter-monitor?color=f59e0b)](https://github.com/wevachu/u12xx-multimeter-monitor/stargazers)

[English](README.en.md) · **中文**

</div>

![界面](docs/screenshot.png)

---

## 目录

- [为什么做这个](#为什么做这个)
- [功能特性](#功能特性)
- [支持的型号](#支持的型号)
- [截图](#截图)
- [安装](#安装)
- [快速上手](#快速上手)
- [界面说明](#界面说明)
- [安全配色规则](#安全配色规则)
- [通信协议](#通信协议)
- [常见问题](#常见问题)
- [故障排查](#故障排查)
- [代码结构](#代码结构)
- [开发与构建](#开发与构建)
- [路线图](#路线图)
- [参与贡献](#参与贡献)
- [贡献者](#贡献者)
- [版权与授权](#版权与授权)

---

## 为什么做这个

Keysight 官方上位机（Handheld Meter Logger）能记录数据，但：

- 体积大、启动慢，安装包 400 MB+
- 界面固定，深色环境下刺眼
- 不区分电压等级，测 500 V 和测 5 V 长得一样
- 导出的 Excel 需要自己再加工

本项目只做一件事：**把表盘上的数字，稳定地搬到屏幕上并留下来**。轻量、单文件夹、双击即用。

| | 本项目 | 官方 Logger |
|---|---|---|
| 体积 | 约 33 MB（文件夹版） | 400 MB+ |
| 启动 | 1 秒内 | 十几秒 |
| 安全配色 | ✅ ISO 3864 四级分档 | ❌ |
| 深色主题 | ✅ | ❌ |
| Excel 导出 | ✅ 含趋势图与统计页 | 需手动加工 |
| 开源可改 | ✅ MIT | ❌ |
| 支持新型号 | 跟随社区反馈 | 取决于厂商 |

---

## 功能特性

**测量与显示**

- 自动识别档位：轮询 `CONF?`，旋钮一转，功能名 / 单位 / 量程自动跟随
- 单位自动换算：pF–mF、µV–kV、mΩ–MΩ、nA–kA
- 大字读数自适应，长数字不溢出
- **万用表副显示**：读取表盘第二行（`FETC? @2`），与主读数同屏显示
- 统计值：平均值 / 最大值 / 最小值 / 相对值
- 显示位数：自动或 3–7 位有效数字
- 置零与基准：一键设基准，显示相对值

**记录与分析**

- 实时趋势曲线，切档自动重置，避免不同功能数据混淆
- 统计：最小 / 最大 / 平均 / 样本数
- CSV 记录：毫秒级时间戳
- Excel 导出：走势图 + 统计页
- 上下限报警：超限变红并蜂鸣

**安全与可用性**

- ISO 3864 / IEC 60073 安全配色，电压四级、温度三档烫伤预警
- 电量显示（`SYST:BATT?`，每 10 分钟刷新一次）
- 深浅主题切换，选择会被记住
- 串口参数自动协商（9600/19200、8/7 位、N/E/O）
- 二极管反偏自动标注

---

## 支持的型号

本项目面向 **U12xx 全系手持表**（IR-USB 接口）。协议同源，但只有 U1273A 经过真机验证：

| 系列 | 型号 | 状态 | 说明 |
|---|---|---|---|
| **U1270** | **U1273A** | ✅ **已实测** | 固件 V01.95；主/副双显示、电量、自动档位全部验证 |
| U1270 | U1271A / U1272A / U1273AX | ✅ **已实测** | 社区用户 2026-12 反馈：连接、自动档位、导出正常 |
| **U1280** | U1281A / U1282A | ⚪ 待验证 | 同为手持表 + IR-USB |
| **U1250** | U1251A/B、U1252A/B、U1253A/B | ⚪ 待验证 | 社区脚本曾用于 U1253A，可信度较高 |
| **U1240** | U1241A/B、U1242A/B | ⚪ 待验证 | libsigrok 有对应解析器 |
| **U1230** | U1231A / U1232A / U1233A | ⚪ 待验证 | libsigrok 有对应解析器 |
| **U1210** | U1211A / U1212A / U1213A | ⚪ 待验证 | 钳形表，量程与单位可能不同 |
| 台式 | 34401A / 34461A 等 | ❌ 不支持 | LAN/USB-TMC + 完整 SCPI，协议不同 |

> 🟡 = 同协议推断，未实测；⚪ = 完全未验证。**请勿把"预期可用"当成"已支持"**。

完整矩阵、测试步骤与反馈模板见 **[docs/compatibility.md](docs/compatibility.md)**。
手里有其他型号？欢迎到 [Issue #10](https://github.com/wevachu/u12xx-multimeter-monitor/issues/10) 贴一行结果。

---

## 截图

<table>
<tr>
<td width="50%"><b>深色主题（默认）</b><br/><img src="docs/screenshot.png"/></td>
<td width="50%"><b>浅色主题</b><br/><img src="docs/screenshot-light.png"/></td>
</tr>
</table>

**各档位实测**

![各档位](docs/modes.png)

**主题切换**

![主题切换](docs/demo.gif)

**ISO 3864 安全配色**

![安全色](docs/safety-colors.png)

**30 秒操作演示**

[▶ 观看视频（demo.mp4，32 秒）](docs/demo.mp4) — 直流电压 → 通断（绿色）→ 温度（黄色预警）

---

## 安装

### 方式一：下载即用（推荐）

1. 到 [Releases](https://github.com/wevachu/u12xx-multimeter-monitor/releases) 下载 `U1270-Monitor-vX.Y.Z-win64.zip`
2. 解压到任意目录（例如 `D:\Tools\U1270`）
3. 进入 `安捷伦-是德U1270系列万用表上位机软件` 文件夹，双击 exe

> **这是文件夹版（onedir）**：`_internal` 是运行时依赖，**不能只拷 exe**。
> 若 Windows 提示"已保护你的电脑"，点「更多信息」→「仍要运行」。

### 方式二：源码运行

```bash
git clone https://github.com/wevachu/u12xx-multimeter-monitor.git
cd u12xx-multimeter-monitor
pip install -r requirements.txt
python src/U1270_Monitor.py
```

### 方式三：自行打包

```bat
build-win64.bat      :: 64 位
build-win32.bat      :: 32 位（需 32 位 Python）
```

完整说明见 **[docs/build.md](docs/build.md)**。

### 硬件与驱动

| 项目 | 说明 |
|---|---|
| 接口 | U1173A IR-USB 红外电缆（内置 Prolific PL2303） |
| 串口参数 | 9600 / 8 数据位 / 无校验 / 1 停止位（表内 Setup → MENU 4 可改） |
| 驱动 | ⚠️ **PL2303HXA 老芯片必须用 3.3.2.102 版驱动** |

设备管理器显示「PL2303HXA自2012已停产」且无 COM 口 → 按 [docs/driver.md](docs/driver.md) 降级驱动。
配套软件（官方 Logger、驱动、固件更新器）的下载地址与 SHA-256 见 [docs/resources.md](docs/resources.md)。

---

## 快速上手

```
① 插红外线 → ② 表开机 → ③ 红外窗口对准线夹（约 1cm）
        ↓
④ 打开软件 → 选 COM 口 → 点「连接」
        ↓
⑤ 状态栏出现 "U1273A · 序列号 · 固件" 即成功
```

连接成功后转动旋钮即可，其余全自动。

---

## 界面说明

| 区域 | 内容 |
|---|---|
| 顶栏 | 串口 / 波特率 / 数据位 / 校验 / 连接按钮 / 设备型号·序列号·固件 |
| 测量功能 | 功能下拉（固定宽度）+ 右侧量程；标题行：☑ 自动识别挡位　☑ 安全配色 |
| 读数区 | 大字读数 + 单位，自动占满左栏高度 |
| 副显示 | 平均 / 最大 / 最小 / 相对 / 无，数值显示在右侧 |
| 显示位数 | 自动 / 3–7，同行右侧为 置零 / 清除基准 |
| 统计 | 最小·最大 / 平均·样本（两列） |
| 上下限报警 | 下限 / 上限 / 启用 / 应用 |
| 趋势图 | 右下角内置记录条：间隔(ms) / 开始记录 / 清空 / 导出 Excel / 未记录 |
| 底部状态 | 运行状态 + `v1.3.3 · 开发者 wevachu · 协作 DeepSeek · wevachu.com` |

**快捷键**：无（GUI 全鼠标操作）。

---

## 安全配色规则

遵循 **ISO 3864-4 / IEC 60073**，色值取 RAL 标准：

| 等级 | 颜色 | RAL | 电压（DCV/ACV） | 温度 | 其他 |
|---|---|---|---|---|---|
| 正常 | 🟢 绿 `#31865C` | RAL 6032 | — | — | 通断 <25 Ω、电阻 <1 Ω、二极管 0.1–0.9 V |
| 注意 | 🟡 黄 `#F3AD1E` | RAL 1003 | 48–100 V | 45–60 ℃ | 二极管 0.9–1.5 V |
| 危险 | 🔴 红 `#9E3C3C` | RAL 3001 | 100–600 V | 60–70 ℃ | — |
| 超限 | ⬛ 深红 `#7A1A1A` | — | >600 V（闪烁+蜂鸣） | >70 ℃ | — |

> 电压低于 48 V **不上绿色**，避免整屏泛绿导致警示失效。
> 二极管反偏（负值）不上色，仅标注「反偏」。

---

## 通信协议

U1270 系列的固件（V01.95）只开放了极简 SCPI：

| 命令 | 返回示例 | 说明 |
|---|---|---|
| `*IDN?` | `Agilent Technologies,U1273A,MY54110066,V01.95` | 型号 / 序列号 / 固件 |
| `READ?` | `+5.24117000E+00` | 主显示读数（超量程 `+9.90000000E+37`） |
| `CONF?` | `"VOLT:AC +1.00000000E+03,+1.00000000E-01"` | 功能 + 量程 + 分辨率 |
| `STAT?` | `"000001000312L00000000"` | 面板状态位（未完全解析） |
| 其他（`FUNC?`、`MEAS?`、`CONF:...`） | `*E` | 该固件不支持 |

**限制**：V01.95 无法远程切档；副显示无法读取；完整 SCPI 需固件 4.02+（升级风险见 [docs/resources.md](docs/resources.md)）。

---

## 常见问题

<details>
<summary><b>连不上，提示「万用表无响应」？</b></summary>

按顺序排查：① 表是否开机 ② 红外窗口是否对准（约 1 cm）③ 设备管理器里有无 COM 口 ④ 是否被 Keysight 官方软件占用串口。
</details>

<details>
<summary><b>显示 OL 是什么意思？</b></summary>

超量程。万用表返回 `9.9E+37`，软件会显示 OL 且不计入统计、不画曲线。
</details>

<details>
<summary><b>为什么不显示表盘第二行（副显示）？</b></summary>

`READ?` 只返回主显示值，副显示无法通过命令读取，属于固件限制。
</details>

<details>
<summary><b>能远程切换档位吗？</b></summary>

不能。V01.95 固件不支持 `CONF:...` 设置命令，只能在表上手动转旋钮。
</details>

<details>
<summary><b>连接后万用表一直"滴滴"响？</b></summary>

这是仪器的正常行为：**每收到一条串口命令，蜂鸣器就响一声**。软件每秒查询几次，所以听起来是连续的。
在表上关掉即可：**Setup → MENU 3 → BEEP → OFF**（默认 3491 Hz）。关掉后不影响任何测量。
</details>

<details>
<summary><b>为什么和 Keysight 官方软件不能同时开？</b></summary>

串口独占，同一个 COM 口只能被一个程序打开。
</details>

<details>
<summary><b>长时间记录会断吗？</b></summary>

主要受万用表自动关机（APO，默认 10 分钟）影响。进 Setup → MENU 3 → APO 调大或禁用。
</details>

---

## 故障排查

| 现象 | 可能原因 | 处理 |
|---|---|---|
| 设备管理器显示"PL2303HXA已停产" | 驱动太新，拒绝老芯片 | 降级到 3.3.2.102，见 [docs/driver.md](docs/driver.md) |
| 有 COM 口但连接超时 | 波特率/数据位/校验不匹配 | 软件会自动尝试，也可在表内 Setup → MENU 4 固定参数 |
| 读数一直是 0 | 红外未对准 / 表处于保持模式 | 重新对准，检查表盘 HOLD |
| 曲线不更新 | 切档后自动重置属正常 | 观察状态栏"曲线已重置"提示 |
| 导出 Excel 失败 | 文件被 Excel 占用 | 关闭已打开的同名文件 |
| 连接后表持续「滴滴」响 | 表每收到一条命令都会蜂鸣 | Setup → MENU 3 → BEEP → **OFF** |
| 程序被杀毒软件删除 | PyInstaller 产物误报 | 加白名单，或用源码运行 |
| 双击 exe 无反应 | 只拷了 exe，缺 `_internal` | 整个文件夹一起拷贝 |

---

## 代码结构

```
u12xx-multimeter-monitor/
├── src/
│   ├── U1270_Monitor.py    主程序：tkinter 界面 + 串口采集 + 绘图 + 导出
│   ├── core.py             纯函数：安全色分级（可独立单测）
│   └── icon.ico            应用图标
├── tests/
│   ├── test_safety_level.py        114 个边界测试
│   └── test_compatibility_docs.py  6 个文档一致性测试
├── docs/
│   ├── compatibility.md    型号兼容性矩阵与反馈模板
│   ├── build.md            构建说明（含 32 位）
│   ├── driver.md           PL2303 驱动降级步骤
│   └── resources.md        配套软件与固件说明（SHA-256）
├── build-*.bat / *.sh      一键构建脚本
├── check.bat / check.sh    本地检查（等价于 CI）
└── NOTICE                  版权与使用条款
```

**数据流**：串口线程采样 → 队列 → 主线程更新界面/曲线 → 可选写 CSV。

更详细的线程模型、握手时序、采样循环与状态机见 **[docs/architecture.md](docs/architecture.md)**（含 Mermaid 时序图）。
同类项目、可复用的协议发现与许可证说明见 **[docs/prior-art.md](docs/prior-art.md)**。

---

## 开发与构建

```bash
# 本地检查（语法 + 120 个测试 + ruff）
check.bat            # Windows
./check.sh           # Linux / macOS

# 构建
build-win64.bat      # 64 位
build-win32.bat      # 32 位
```

| 依赖 | 版本 |
|---|---|
| Python | 3.9+ |
| pyserial | ≥ 3.5 |
| openpyxl | ≥ 3.1 |
| pytest（开发） | ≥ 8.0 |

---

## 路线图

- [x] 自动识别档位与量程
- [x] ISO 3864 安全配色
- [x] CSV / Excel 导出
- [x] 单元测试与文档校验（120 个）
- [x] 深色主题与演示 GIF
- [ ] 32 位（x86）构建 — [#7](https://github.com/wevachu/u12xx-multimeter-monitor/issues/7)
- [ ] Windows 7 验证 — [#8](https://github.com/wevachu/u12xx-multimeter-monitor/issues/8)
- [ ] Linux / macOS 支持 — [#4](https://github.com/wevachu/u12xx-multimeter-monitor/issues/4)
- [ ] 型号兼容性矩阵补全 — [#10](https://github.com/wevachu/u12xx-multimeter-monitor/issues/10)
- [ ] **读取副显示（`FETC? @2`）** — 社区验证可行，见 [docs/prior-art.md](docs/prior-art.md)
- [ ] **显示电池电压（`SYST:BATT?`）**
- [ ] 用 `FETC?` 替代 `READ?` 提升采样率
- [ ] `STAT?` 状态位解析（HOLD / AUTO / 量程）
- [ ] 长时间记录按小时分段
- [ ] 界面多语言

---

## 参与贡献

**零门槛**

- 用你的万用表测一次，把结果贴到 [Issue #10](https://github.com/wevachu/u12xx-multimeter-monitor/issues/10)
- 补充界面截图到 `docs/`
- 校对中英文文档
- 报告 bug（附系统版本、驱动版本、现象截图）

**写代码**

1. Fork → 建分支 → 改代码
2. 本地跑 `check.bat`，确保 120 个测试全过
3. 提 PR，按模板填写

详见 [CONTRIBUTING.md](CONTRIBUTING.md)（含维护者审核清单）。

---

## 贡献者

| 贡献者 | 贡献 |
|---|---|
| [@wevachu](https://github.com/wevachu) | 项目发起、界面、串口协议、文档 |
| [@flaviomartil](https://github.com/flaviomartil) | 拆分 `core.py` 并补 114 个单测（#6）；Win7 兼容性报告（#12）；兼容性反馈模板与文档校验（#13） |
| [@Divyanshgupta2580](https://github.com/Divyanshgupta2580) | 英文 README 校对（#5） |

> 深度求索（DeepSeek）在开发过程中提供了协作支持，见软件「关于」窗口。

---

## 版权与授权

**Copyright © 2026 wevachu** · <https://wevachu.com> · 1107672@qq.com

- 所有源文件、脚本、文档头部均带作者与版权声明，**请勿移除**
- Fork、二次开发、再分发必须保留署名，不得声称原创
- **禁止未授权的商业售卖**（平台售卖、二次销售、付费分发、SaaS）
- 完整条款见 [NOTICE](NOTICE)

许可证：[MIT](LICENSE)（署名受保护；MIT 本身允许商业使用，上述售卖限制为作者意愿声明）。

## 免责声明

本软件仅用于辅助显示与记录，**不能替代万用表本身的安全判断**。
高压测量存在电击与设备损坏风险，请遵守仪器说明书与 IEC 61010 等安全规范。

---

<sub>© 2026 **wevachu** · <https://wevachu.com> · 1107672@qq.com</sub>
<sub>本文档受版权保护，转载请注明作者与出处；禁止未授权的商业售卖。</sub>
