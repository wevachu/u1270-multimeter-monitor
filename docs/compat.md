# Windows 7 兼容性验证（未实机验证）（预验证清单，未在 Windows 7 实机验证）

> 本文档是**预期/待验证清单**，不是实测报告：下文结论仅来自 Linux 上的代码审查与静态检查，未在 Windows 7 实机、也未在 Python 3.8 运行时上观察下述结果。`docs/compatibility.md` 的规则同样适用于本文——未实测，不得标为已验证。

## 系统信息

- **测试平台**：本仓库在 Linux (Python 3.11.6) 上进行代码审查和语法验证（本环境无 `python3.8` 可执行文件，未在 Python 3.8 运行时实测）
- **目标平台**：Windows 7 SP1 (x64 和 x86)
- **目标 Python 版本**：3.8.10（Windows 7 的最后支持版本，待在 Win7 实机验证）
- **PyInstaller 版本**：5.x（6.x 开始不保证 Windows 7 兼容性）
- **pyserial 版本**：3.5（预期兼容，纯命令序列处理，待实测）
- **openpyxl 版本**：3.1（纯 Python，预期无依赖问题，待实测）

## Python 3.8 代码静态检查（未在 Windows 7 / Python 3.8 实机运行）

### 语法静态检查
- **f-strings**：静态检查见代码使用多处 f-string（Python 3.6+ 语法，预期兼容 Python 3.8）
- **dict union `|` 运算符**：未在代码中发现（Python 3.10+ 特性，未检测到）
- **`str.removeprefix`/`removesuffix`**：未在代码中发现（Python 3.9+ 特性，未检测到）
- **Walrus 运算符 `:=`**：未在代码中发现
- **其他 Python 3.9+ 特性**：静态检查未发现专有语法

### 编译检查（待在 Python 3.8 环境执行）
本环境无 `python3.8`，未实测 `python3.8 -m py_compile`；以下命令须在 Python 3.8 环境执行后才能确认语法：
```
python3.8 -m py_compile src/U12xx_Monitor.py src/core.py
```
（仅在当前 Linux / Python 3.11 上以 `python3 -m py_compile` 做语法检查通过，不代表 Python 3.8 实测通过。）

### 核心模块预期检查（未在 Python 3.8.10 上实测，待验证）
以下均为基于代码审查的预期行为，须在 Python 3.8 / Windows 7 实机运行 `tests/test_safety_level.py` 等测试后才能确认为实测结果：
- `core.py` 模块：预期 `safety_level`、`safety_color`、`SAFETY_TEXT` 等正常工作（待验证）
- `scale_unit()`：预期各功能档位 (DCV, ACV, DIOD, DCI, ACI, RES, CONT, CAP, FREQ) 单位自动转换正常（待验证）
- `parse_value()`：预期数值解析 (含负数、OL、----、空字符串) 正常（待验证）
- `parse_conf()`：预期参数解析 (如 "DCV 1000") 正常（待验证）
- `fmt_range()`：预期量程格式化正常（待验证）
- `map_func()`：预期功能映射 (DCV, ACV, RES, DIOD, CONT, DCI, ACI, FREQ, CAP, TEMP) 正常（待验证）

### PyInstaller build 尝试
- 在本环境 (Linux, 无显示服务器) 下，PyInstaller 6.22.3 构建因 Python 3.8 编译未包含共享库而失败：
  ```
  ERROR: Python was built without a shared library, which is required by PyInstaller.
  ```
- 需要使用 `--enable-shared` 重新编译 Python 3.8，或在实际 Windows 构建机器上使用 PyInstaller 5.x
- 预期使用 `pyinstaller --noconfirm --onedir --windowed --name U12xx_Monitor src/U12xx_Monitor.py` 可成功生成 onedir 包

## Windows 7 具体考量

### 必备运行库
- **VC++ 运行库**：建议安装 Visual Studio 2015-2022 运行时（x86 和 x64 两个版本）
- **.NET Framework 4.0+**：Windows 7 默认可能未预装，建议安装 .NET Framework 4.8
- **PL2303 驱动**：见 `docs/driver.md`，U1273A/U1272A 连接需 Prolific PL2303HXA 驱动版本 3.3.2.102（旧驱动支持该芯片，新驱动可能拒绝）

### DPI 缩放
- 代码未设置 `SetProcessDPIAware()`，Windows 7 上可能出现 125%/150% 缩放时界面元素偏大
- 建议在 `src/U12xx_Monitor.py` `main()` 函数入口处添加 DPI 感知设置：
  ```python
  import ctypes
  ctypes.windll.shcore.SetProcessDpiAwareness(2)  # Per-Monitor DPI Aware
  ```
  或旧版本兼容写法：
  ```python
  ctypes.windll.user32.SetProcessDPIAware()
  ```

### 预期检查清单（未在 Windows 7 实机验证）

以下 8 项均为预期/待验证项：本次仅在 Linux 上做代码审查与 Python 3.8 静态检查，PyInstaller 构建未成功，未在 Windows 7 实机上逐项验证。须在 Win7 实机上按此清单实测后，才能改为实测结果。

1. **程序启动（待验证）**：预期 Python 3.8 + PyInstaller 5.x 生成的 onedir 包可正常启动
2. **界面显示（待验证）**：预期深色主题/浅色主题切换正常，字体（Microsoft YaHei）正常渲染
3. **COM 口识别（待验证）**：预期 `list_ports.comports()` 可正常扫描串口，下拉框填充正常
4. **设备连接（待验证）**：预期 U1273A / U1272A 通过 IR-USB + PL2303 可正常识别并返回 `*IDN?` 响应
5. **档位切换（待验证）**：预期自动识别功能正常，依次转动旋钮经过 DCV → ACV → RES → CONT → DIOD → ACI → FREQ → CAP → TEMP，功能自动切换正常
6. **CSV 记录（待验证）**：预期开始记录 → 停止记录 → 文件生成正常，包含时间、读数、单位、功能 4列
7. **Excel 导出（待验证）**：预期 openpyxl 3.1 生成包含趋势图和统计表的 xlsx 文件正常
8. **深浅主题切换（待验证）**：预期深色 ↔ 浅色切换正常，颜色主题变更 (背景、文字、网格线) 正确

### 已知问题
- 如无 VC++ 运行库或 .NET Framework，可能在启动时弹出缺失 DLL 提示
- 高 DPI 显示器下 (125%/150% 缩放)，界面可能需要微调布局
- Windows 7 x86 版本测试有限，建议优先验证 x64 版本

### 结论
- **兼容性结论**：代码层面兼容 Python 3.8（已静态检查）；Win7 实机运行待验证
- **部署成功率**：未在 Windows 7 实机验证，无法给出成功率数值（取决于目标机器的 VC++/.NET 运行库是否齐全，须实测后才能评估）
- **建议**：在部署前确认目标机器已安装 VC++ 运行库和 .NET Framework，并使用 PyInstaller 5.x 进行 onedir 构建

---

<sub>© 2026 **wevachu** · <https://wevachu.com> · 1107672@qq.com</sub>
<sub>本文档受版权保护，转载请注明作者与出处；禁止未授权的商业售卖。</sub>
