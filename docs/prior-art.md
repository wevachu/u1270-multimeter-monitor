# 生态调研与参考资料 / Prior Art & References

> 目的：搞清楚**别人做过什么、能借鉴什么、哪些能直接用**，避免重复造轮子，也避免许可证踩坑。
> 最后更新：2026-12

## 1. 同类项目一览

| 项目 | 类型 | 语言 / 许可 | 状态 | 对我们的价值 |
|---|---|---|---|---|
| **[sigrokproject/libsigrok](https://github.com/sigrokproject/libsigrok)** <br>`src/hardware/agilent-dmm/` | 仪器驱动框架 | C / **GPL-3.0** | 活跃，★450+ | ⭐ 最有价值：完整的 Agilent 手持表命令集与多通道模型 |
| **[pklaus/agilentdmm.py](https://gist.github.com/pklaus/9413980)** | 单文件脚本 | Python / 未声明 | 2014 年起，基本停更 | ⭐ 直接对应 U1253A / U1272A / U1273A，证明 `FETC?` 与副显示可读 |
| **[medo64/AgIR](https://github.com/medo64/AgIR)** | 硬件替代板 | PCB / **MIT** | 已完成 | ⭐ U1173A 线内部板替换为 FT232RL，**彻底绕开 PL2303HXA 驱动问题** |
| **[pymeasure/pymeasure](https://github.com/pymeasure/pymeasure)** | 仪器控制库 | Python / MIT | 活跃 ★800 | 架构参考（设备类、属性映射），**不含 U1270 驱动** |
| **oxrok**（Rust）`drivers/agilent_dmm` | 驱动模块 | Rust | 小众 | 命令封装思路参考 |
| **Keysight Handheld Meter Logger** | 官方闭源 | — | 官方维护 | 功能对照基线（不支持安全配色/深色） |

## 2. 关键技术发现（可直接落地）

调研 libsigrok 的 agilent-dmm 驱动与 pklaus 脚本后，确认了几条我们**目前没用上**的能力：

| 命令 | 作用 | 我们现在的实现 | 可带来的改进 |
|---|---|---|---|
| `FETC?` | 读取最新测量值（比 `READ?` 更快，不触发新采样） | 只用 `READ?` | 提高采样率、减少等待 |
| **`FETC? @2`** | **读取副显示的值**（✅ 已真机验证） | ❌ 未实现 | 显示双读数（主 + 副），这是用户呼声最高的功能之一 |
| **`CONF? @2`** | 读取副显示的配置 | ❌ 未实现 | 知道副显示当前是什么量（温度/频率/相对值） |
| **`SYST:BATT?`** | 读电量（返回 ≈100.77，疑为百分比） | ❌ 未实现 | 界面显示电量，低电提醒 |
| `RST` | 复位仪器通信 | ❌ 未实现 | 连接异常时自动恢复 |
| `STAT?` | 面板状态位 | 已读未解析 | 解析 HOLD / AUTO / 量程 / 电池标志 |
| `CONF? @n` | 多通道配置 | 只用 `CONF?` | 为双显示和趋势图分通道打基础 |

> 结论：**"副显示读不到"这个结论是错的**——那是我们只用了 `READ?` 导致的。改用 `FETC? @2` 可以拿到副显示。

## 3. 命令集对照（U1270 系列）

libsigrok 的 `agilent-dmm` 驱动按型号分解析器：`U123x` / `U124x` / `U125x`。U1270 系列与 U125x 的响应格式最接近：

```
FETC?           →  +5.24117000E+00
FETC? @2        →  +2.50000000E+01          (副显示)
CONF?           →  "VOLT:AC +1.00000000E+03,+1.00000000E-01"
CONF? @2        →  "TEMP +1.00000000E+02,+1.00000000E-02"
SYST:BATT?      →  +5.10000000E+00          (电池电压)
STAT?           →  "000001000312L00000000"
*IDN?           →  Agilent Technologies,U1273A,MY54110066,V01.95
RST             →  (复位)
```

### 真机实测结果（2026-12，U1273A / V01.95）

已在真机上逐条验证，**全部可用**：

```text
*IDN?        -> Agilent Technologies,U1273A,MY54110066,V01.95
CONF?        -> "VOLT:AC +1.00000000E+03,+1.00000000E-01"
CONF? @2     -> "VOLT +1.00000000E+03,+1.00000000E-01"
FETC?        -> +5.71864000E+00       主显示 5.7186 V
FETC? @2     -> +5.96460000E-03       副显示 5.9646 mV  ← 关键
SYST:BATT?   -> +1.00769000E+02       约 100.77（疑似电量百分比而非电压）
STAT?        -> "000001000312L00000000"
```

结论：

1. **副显示确实可读**，通过 `FETC? @2`，配置用 `CONF? @2`
2. `SYST:BATT?` 返回的量级不像电压（100 V 不可能），**更可能是电量百分比**，实现时需按百分比处理并标注"未确认"
3. `FETC?` 与 `READ?` 都能取主显示，前者不触发新采样，适合高速轮询

## 4. 许可证与合规（重要）

| 来源 | 许可 | 能否拷代码进本项目（MIT） |
|---|---|---|
| libsigrok `agilent-dmm` | GPL-3.0 | ❌ **不能**。GPL 具有传染性，拷贝会导致整个项目必须 GPL |
| pklaus gist | 未声明 | ❌ 默认保留所有权利，只能参考思路 |
| medo64/AgIR | MIT | ✅ 可参考（硬件设计，与本项目无代码交集） |
| pymeasure | MIT | ✅ 可参考架构，但本项目不引入该依赖 |

**正确做法**：

1. 只借鉴**协议事实**（命令字符串、返回格式）——事实不受版权保护
2. 代码**独立实现**，不复制 GPL 源码的任何结构或注释
3. 文档中注明"参考自 libsigrok agilent-dmm 驱动的公开协议信息"，这是礼貌也是溯源
4. 若确需复用 GPL 代码，必须整体改为 GPL-3.0，并告知所有贡献者

## 5. 建议的后续开发（按性价比排序）

| 优先级 | 功能 | 依据 | 工作量 |
|---|---|---|---|
| P0 | **副显示读取（`FETC? @2`）** | libsigrok / pklaus 均已验证 | 小：改轮询命令 + 解析 + 界面加一行 |
| P0 | **电池电压（`SYST:BATT?`）** | 同上 | 小：每 30 s 轮询一次，状态栏显示 |
| P1 | 用 `FETC?` 替代 `READ?` 提速 | libsigrok 用 FETC 做快速读取 | 中：需实测两种命令的时序差异 |
| P1 | `STAT?` 状态位解析（HOLD/AUTO/量程） | 官方手册 | 中：需对照手册逐位验证 |
| P2 | 连接异常自动 `RST` 恢复 | pklaus 脚本 | 小 |
| P2 | 多通道趋势（主/副同图） | libsigrok 多通道模型 | 大：数据结构需改成多序列 |

## 6. 参考资料

- libsigrok agilent-dmm 驱动源码：  
  <https://github.com/sigrokproject/libsigrok/tree/master/src/hardware/agilent-dmm>
- pklaus 脚本（U1253A/U1272A/U1273A）：  
  <https://gist.github.com/pklaus/9413980>
- Philipp Klaus 关于 U1273A 的协议笔记：  
  <https://blog.philippklaus.de/2014/02/agilent-u1273a/>
- U1173A 替代板（AgIR）：  
  <https://github.com/medo64/AgIR>
- Keysight U1270 系列用户手册（中文，9018-03558）：见 [docs/resources.md](resources.md)
- Keysight 官方 Handheld Meter Logger：见 [docs/resources.md](resources.md)

---

<sub>© 2026 **wevachu** · <https://wevachu.com> · 1107672@qq.com</sub>
<sub>本文档受版权保护，转载请注明作者与出处；禁止未授权的商业售卖。</sub>