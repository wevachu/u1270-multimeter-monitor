# 架构说明 / Architecture

> 面向想改代码的人。读完应能回答三个问题：**数据从哪来、界面怎么更新、在哪里加功能**。

## 1. 总体结构

```
┌──────────────────────────── 主线程（tkinter） ────────────────────────────┐
│                                                                          │
│  MeterApp                                                                │
│   ├─ 顶部工具条（串口/连接/主题/关于）                                      │
│   ├─ 左栏：测量功能 · 读数 · 副显示 · 统计 · 报警                            │
│   ├─ 右栏：趋势图 Canvas + 设备信息                                        │
│   └─ 底栏：状态 + 版本                                                     │
│                                                                          │
│  每 80 ms：_drain_queue()  ← 从 queue.Queue 取消息，更新界面                │
└───────────────▲──────────────────────────────────────────┬───────────────┘
                │ queue.put(("sample" | "conf" | ...))      │ open/write
                │                                          ▼
┌───────────────┴──────────── 采集线程（daemon） ────────┐   ┌──────────────┐
│ _loop(): 打开串口 → 握手 *IDN? → 循环 READ? / CONF?      │   │ CSV / Excel  │
│          异常 → put(("error", msg)) → 退出              │   │ (主线程调用)  │
└───────────────▲────────────────────────────────────────┘   └──────────────┘
                │ pyserial
        ┌───────┴────────┐
        │ PL2303 串口设备 │
        └───────┬────────┘
                │ IR
        ┌───────┴────────┐
        │ U1273A 万用表   │
        └────────────────┘
```

**设计原则**：串口 I/O 全部在后台线程，主线程只做 UI。二者只通过 `queue.Queue` 通信，**绝不跨线程碰 tkinter 控件**。

## 2. 线程模型

| 线程 | 职责 | 生命周期 |
|---|---|---|
| 主线程 | tkinter 事件循环、绘图、导出 | 全程 |
| 采集线程 `_loop` | 打开串口、握手、循环读取、解析 | 点「连接」后启动，断开/异常时退出 |
| 定时器 `after(80)` | 轮询队列、刷新界面 | 全程（非线程） |

为什么用队列而非 `root.after` 回调？因为 tkinter 不是线程安全的，`after` 也不能从其他线程安全调用；队列 + 主线程轮询是最稳的做法。

## 3. 连接握手（自动协商）

```mermaid
sequenceDiagram
    participant U as 用户
    participant A as MeterApp(主线程)
    participant T as 采集线程
    participant P as 串口
    participant M as U1273A

    U->>A: 点「连接」
    A->>T: 启动线程(port, baud, bits, parity)
    loop 参数组合（9600/19200 × 8/7 × N/E/O）
        T->>P: serial.Serial(...) 打开
        T->>M: *IDN?
        alt 3 秒内收到 "Agilent Technologies,...,V01.95"
            M-->>T: IDN 响应
            T->>A: queue.put(("connected", idn))
            A->>A: 顶栏显示型号·序列号·固件，按钮变「断开」
        else 超时/异常
            T->>P: close()
        end
    end
    alt 全部组合失败
        T->>A: queue.put(("error", "万用表无响应"))
        A->>U: 弹窗提示 + 状态栏
    end
```

> 握手成功的判据是 **收到含 "Agilent" 的 `*IDN?` 响应**，不是"串口打开成功"。所以不会出现"没连上却显示已连接"。

## 4. 采样循环

```mermaid
sequenceDiagram
    participant T as 采集线程
    participant M as 万用表
    participant Q as queue.Queue
    participant A as 主线程(after 80ms)
    participant C as Canvas
    participant F as CSV

    loop 每 interval_ms（默认 1000）
        T->>M: READ?
        M-->>T: +5.24117000E+00
        T->>Q: put(("sample", (ts, value)))
        Note over T: 每 3 个周期插一次 CONF?<br/>用于自动识别档位
        T->>M: CONF?
        M-->>T: "VOLT +1.0E+01,+1.0E-06"
        T->>Q: put(("conf", text))
    end

    A->>Q: get_nowait() × N
    A->>A: _on_sample(ts, v)
    A->>A: 解析量程 → scale_unit() → 安全分级
    A->>C: 更新大字 + 曲线
    alt 正在记录
        A->>F: _write_row(ts, v, unit)
    end
```

**关键行为**：`_apply_conf` 检测到**功能变化**时清空 `points` / `values` / 统计，并重绘。这是为了避免把电压和电阻的点画在同一条曲线上（看起来像"数据跳变"，其实是换了档）。

## 5. 连接状态机

```mermaid
stateDiagram-v2
    [*] --> 未连接
    未连接 --> 探测中: 点击连接
    探测中 --> 已连接: 收到 *IDN?
    探测中 --> 未连接: 所有参数组合失败(弹窗)
    已连接 --> 未连接: 点击断开 / 串口异常 / 程序关闭
    已连接 --> 已连接: 采样中(每 3 周期读 CONF?)
```

## 6. 数据与单位

- 万用表返回**基本单位**的值（V、Ω、F、℃…），软件内部一律保存基本单位
- 显示时用 `scale_unit(v, key)` 换算成合适量级（mV/kV、mΩ/MΩ、nF/µF）
- 统计也存基本单位，**切换单位不影响历史数据**
- 超量程用 `9.9E+37` 表示，解析后统一转成 `OL`，不计入统计

## 7. 模块职责

| 文件 | 职责 | 依赖 |
|---|---|---|
| `src/U1270_Monitor.py` | 界面、串口线程、绘图、导出、设置 | tkinter / pyserial / openpyxl |
| `src/core.py` | 安全分级纯函数（可单测） | 无 |

`core.py` 之所以独立，是为了让 114 个边界测试不需要显示环境、不需要串口，`pytest` 直接跑。

## 8. 想加功能？看这里

| 想做的事 | 改哪里 |
|---|---|
| 新增测量功能/单位 | 顶部 `FUNCS` 表 + `scale_unit()` + `map_func()` |
| 改安全阈值 | `src/core.py` 的 `safety_level()`（记得同步 `tests/test_safety_level.py`） |
| 换配色 | `THEMES` 字典 |
| 加导出格式 | `export_excel()` 旁边加一个同类方法，挂到按钮 |
| 支持新串口设备 | `_connect_worker()` 的参数组合与握手字符串 |
| 记录分段/轮转 | `_write_row()` 与 `toggle_log()` |

## 9. 已知取舍

- **不使用 `root.after` 做串口轮询**：会阻塞 UI
- **不做多设备并发**：当前是单串口单实例，够用且简单
- **不做数据持久化数据库**：CSV/Excel 足够，且用户可直接打开
- **GUI 无自动化测试**：只测纯函数，界面靠人工回归（见 `check.bat`）

---

<sub>© 2026 **wevachu** · <https://wevachu.com> · 1107672@qq.com</sub>
<sub>本文档受版权保护，转载请注明作者与出处；禁止未授权的商业售卖。</sub>
