# 配套软件与固件 / Companion Software

> 本仓库**不托管** Keysight / Prolific 的专有软件。
> 下表给出官方来源、文件大小与 **SHA-256**，下载后请自行校验。

## 一览

| 文件 | 大小 | 用途 | 是否必需 |
|---|---|---|---|
| Keysight Handheld Meter Logger 3.1.51130.01 | 467 MB | Keysight 官方上位机 | 可选（本项目的替代/对照） |
| Prolific PL2303 驱动 3.3.2.102（Win8 x64/x86） | 88 KB | **PL2303HXA 老芯片必需** | ✅ 必需（仅老线） |
| U1273A Firmware Update Software 4.02 | 13 MB | 万用表固件升级 | ⚠️ 谨慎 |

---

## 1. Keysight Handheld Meter Logger

**官方页面**：https://www.keysight.com.cn/cn/zh/lib/software-detail/computer-software/keysight-handheld-meter-logger-software-for-pc-2470924.html

| 项目 | 值 |
|---|---|
| 文件名 | `KeysightHandheldMeterLogger_3_1_51130_01.zip` |
| 大小 | 467,140 KB |
| SHA-256 | `2BDACB5A96BBFB7FC70658A72B0C5ACBA835D947B5037B2FD768EFC00AC62751` |

**说明**
- Keysight 官方付费/注册下载，可用于 U1270 / U1250 / U1240 等手持表
- 与本项目**不能同时运行**：串口独占
- 本项目是它的轻量开源替代，界面更简单、支持安全色分级、可导出 Excel

---

## 2. Prolific PL2303 驱动 3.3.2.102

**来源**：Prolific 官方（或随 U1173A 线附带的驱动光盘）

| 项目 | 值 |
|---|---|
| 文件名 | `Profilic_Win8_x64_x86.zip`（注意官方拼写就是 Profilic） |
| 大小 | 87 KB |
| SHA-256 | `4A59E4B498E6B7BD0A724081A0CC4BDE1B9CEDF7887548DAFD57C7E7E9D4207A` |

**为什么必须用这个版本**
- 新版驱动（3.8.x 之后）会**主动拒绝 PL2303HXA** 芯片，设备管理器里显示
  「PL2303HXA自2012已停产，请联系供货商」且不出现 COM 口
- 3.3.2.102 是最后一个仍支持 HXA 的版本
- 安装步骤见 [driver.md](driver.md)

> 本项目离线包中已附带解压后的驱动文件，方便换电脑时直接安装。

---

## 3. U1273A 固件更新器 4.02

**来源**：Keysight 官网（按型号 U1273A 搜索 "Firmware Update"）

| 项目 | 值 |
|---|---|
| 文件名 | `U1273A-Firmware-Update-Software-402.zip` |
| 大小 | 13,258 KB |
| SHA-256 | `4F43F4C2CF306BE70B45529EA37AB1CE0754BEBFC30765C4450D1AA3E97143B8` |

### ⚠️ 重要警告（实测记录）

我们在 **Windows 10 21H2 (19044) + 原厂 U1173A 线** 上实测：

1. 运行更新器，选择 COM 口后点击开始
2. 程序停在 "Searching for instrument..."，随后弹出 **Run-time error '8020'**
3. 更新器始终未能打开串口（与 Keysight Logger 冲突已排除）
4. 最终放弃升级，万用表回退到原固件 V01.95，功能正常

**结论**
- 固件 4.02 的价值：支持完整 SCPI（`CONF:...`、远程切档、触发），V01.95 只支持 `*IDN?` / `READ?` / `CONF?` / `STAT?`
- 但**升级有风险**：中途断电可能变砖，且该工具在部分 Win10 环境不可用
- 建议：除非你明确需要远程切档，否则**保持 V01.95 即可**；升级前务必备份、接外部电源、关闭其他串口软件

---

## 校验方法

```powershell
Get-FileHash .\KeysightHandheldMeterLogger_3_1_51130_01.zip -Algorithm SHA256
```

```bash
sha256sum KeysightHandheldMeterLogger_3_1_51130_01.zip
```

---

<sub>© 2026 **wevachu** · <https://wevachu.com> · 1107672@qq.com</sub>
<sub>本文档受版权保护，转载请注明作者与出处；禁止未授权的商业售卖。</sub>
