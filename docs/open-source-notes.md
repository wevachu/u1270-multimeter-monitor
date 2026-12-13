# 参考过的开源项目（v1.4.5 整理）

> 本项目为 MIT 许可。**没有复制任何 GPL 代码**，仅参考协议事实与设计思路。
> 每个条目标明：许可、我们用它验证了什么、是否使用其代码。

---

## 1. sigrokproject / libsigrok —— `agilent-dmm` 驱动

- 仓库：<https://github.com/sigrokproject/libsigrok>
- 许可：**GPL-3.0-or-later**
- 星标：约 455
- 用途：**协议层的权威参考**

我们从它确认的事实：

| 事实 | 说明 |
|---|---|
| 命令集 | `*IDN?`、`CONF?`、`READ?`、`FETC?`、`SYST:BATT?`、`STAT?` 的存在与语义 |
| 双通道模型 | 主显示 + 副显示，副显示用 `@2` 通道号索引 |
| 系列覆盖 | U1210 / U1230 / U1240 / U1250 / U1270 / U1280 共用协议族 |
| 数值格式 | 科学计数法 ASCII，OL 用 `9.9E37` 哨兵 |

**是否使用其代码：否。** GPL-3.0 与 MIT 不兼容，我们只读了文档与行为，未拷贝源码。
本项目的解析器（`parse_value` / `parse_conf`）为独立编写。

---

## 2. pklaus / agilentdmm.py（GitHub Gist）

- 地址：gist（无明确许可声明）
- 用途：**证实副显示可读**

关键证据：脚本里出现 `FETC? @2`，说明副显示是独立通道，不能用 `READ?` 取到。
本项目 v1.4 之前错误地认为"副显示读不到"，就是缺少这条信息。

**是否使用其代码：否。** 仅作为行为证据。

---

## 3. medo64 / AgIR

- 仓库：<https://github.com/medo64/AgIR>
- 许可：MIT
- 用途：**硬件层面的旁证**

它记录了 U1173A 红外-USB 线内部是 FT232RL，可以替换 PL2303HXA，
从而绕开"PL2303HXA 自 2012 已停产"的驱动问题。

本项目没有集成这条方案，但在 `docs/compatibility.md` 的排障段落引用了该结论。

**是否使用其代码：否。**

---

## 4. pymeasure / pymeasure

- 仓库：<https://github.com/pymeasure/pymeasure>
- 许可：MIT
- 星标：约 800
- 用途：**架构参考**

参考点：仪器抽象（Instrument）与 GUI 解耦、串口读取的请求-应答纪律。

本项目的对应实现：

- 串口线程 `_connect_worker` / `_loop` 与界面完全分离，通过 `queue.Queue` 通信
- `_query()` 强制"读到行结束符为止"，避免请求-应答错位（v1.4.5 修复）

**是否使用其代码：否。**

---

## 5. 官方手册（非开源，但是第一手依据）

- Keysight U1273A/U1273AX 用户指南（9018-03558）
- 关键页：**第 128 页 MENU 3 → BEEP**（3200/3491/3840/4267 Hz 或 OFF）

这条解释了一个长期困惑：**万用表每收到一条串口命令就会蜂鸣一次**。
软件每秒查询数次，所以听感上是连续"滴滴"声；在表上把 BEEP 设为 OFF 即可静音。

---

## 借鉴边界总结

| 项目 | 许可 | 用了什么 | 用了代码吗 |
|---|---|---|---|
| libsigrok agilent-dmm | GPL-3.0 | 协议事实、通道模型 | ❌ |
| pklaus gist | 未声明 | `FETC? @2` 存在性 | ❌ |
| medo64/AgIR | MIT | U1173A 硬件结论 | ❌ |
| pymeasure | MIT | 分层架构思路 | ❌ |
| Keysight 手册 | 版权文档 | BEEP / APO / 菜单结构 | ❌ |

---

Copyright (c) 2026 wevachu · 协作 DeepSeek · https://wevachu.com
