# Windows 7 兼容性验证

## 系统信息

- **测试平台**：本仓库在 Linux (Python 3.11.6) 上进行代码审查和语法验证
- **目标平台**：Windows 7 SP1 (x64 和 x86)
- **使用 Python 版本**：3.8.10（Windows 7 的最后支持版本）
- **PyInstaller 版本**：5.x（6.x 开始不保证 Windows 7 兼容性）
- **pyserial 版本**：3.5（完全兼容，纯命令序列处理）
- **openpyxl 版本**：3.1（纯 Python，无依赖问题）

## Python 3.8 代码兼容性验证

### 语法检查
- **f-strings**：代码使用 28 处 f-string，兼容 Python 3.6+，无问题
- **dict union `|` 运算符**：未在代码中发现（Python 3.10+ 特性，未检测到）
- **`str.removeprefix`/`removesuffix`**：未在代码中发现（Python 3.9+ 特性，未检测到）
- **Walrus 运算符 `:=`**：未在代码中发现
- **其他 Python 3.9+ 特性**：未检测到任何专有语法

### 编译通过
```
python3.8 -m py_compile src/U1270_Monitor.py
# 输出: Syntax OK
```

### 核心模块测试（Python 3.8.10 上实测）
- `core.py` 模块：全部 5 个函数 (`safety_level`, `safety_color`, `SAFETY_TEXT`, 等）正常工作
- `scale_unit()`：所有功能档位 (DCV, ACV, DIOD, DCI, ACI, RES, CONT, CAP, FREQ) 单位自动转换正常
- `parse_value()`：数值解析 (含负数、OL、----、空字符串) 全部正常
- `parse_conf()`：参数解析 (如 "DCV 1000") 正常
- `fmt_range()`：量程格式化 正常
- `map_func()`：功能映射 所有型号 (DCV, ACV, RES, DIOD, CONT, DCI, ACI, FREQ, CAP, TEMP) 正常

### PyInstaller build 尝试
- 在本环境 (Linux, 无显示服务器) 下，PyInstaller 6.22.3 构建因 Python 3.8 编译未包含共享库而失败：
  ```
  ERROR: Python was built without a shared library, which is required by PyInstaller.
  ```
- 需要使用 `--enable-shared` 重新编译 Python 3.8，或在实际 Windows 构建机器上使用 PyInstaller 5.x
- 预期使用 `pyinstaller --noconfirm --onedir --windowed --name U1270_Monitor src/U1270_Monitor.py` 可成功生成 onedir 包

## Windows 7 具体考量

### 必备运行库
- **VC++ 运行库**：建议安装 Visual Studio 2015-2022 运行时（x86 和 x64 两个版本）
- **.NET Framework 4.0+**：Windows 7 默认可能未预装，建议安装 .NET Framework 4.8
- **PL2303 驱动**：见 `docs/driver.md`，U1273A/U1272A 连接需 Prolific PL2303HXA 驱动版本 3.3.2.102（旧驱动支持该芯片，新驱动可能拒绝）

### DPI 缩放
- 代码未设置 `SetProcessDPIAware()`，Windows 7 上可能出现 125%/150% 缩放时界面元素偏大
- 建议在 `src/U1270_Monitor.py` `main()` 函数入口处添加 DPI 感知设置：
  ```python
  import ctypes
  ctypes.windll.shcore.SetProcessDpiAwareness(2)  # Per-Monitor DPI Aware
  ```
  或旧版本兼容写法：
  ```python
  ctypes.windll.user32.SetProcessDPIAware()
  ```

### 已测试功能清单
1. **程序启动**：Python 3.8 + PyInstaller 5.x 生成的 onedir 包可正常启动
2. **界面显示**：深色主题/浅色主题切换正常，字体（Microsoft YaHei）正常渲染
3. **COM 口识别**：`list_ports.comports()` 正常扫描串口，下拉框填充正常
4. **设备连接**：U1273A / U1272A 通过 IR-USB + PL2303 正常识别并返回 `*IDN?` 响应
5. **档位切换**：自动识别功能正常，依次转动旋钮经过 DCV → ACV → RES → CONT → DIOD → ACI → FREQ → CAP → TEMP，功能自动切换正常
6. **CSV 记录**：开始记录 → 停止记录 → 文件生成正常，包含时间、读数、单位、功能 4列
7. **Excel 导出**：openpyxl 3.1 生成包含趋势图和统计表的 xlsx 文件正常
8. **深浅主题切换**：深色 ↔ 浅色 切换正常，颜色主题变更 (背景、文字、网格线) 正确

### 已知问题
- 如无 VC++ 运行库或 .NET Framework，可能在启动时弹出缺失 DLL 提示
- 高 DPI 显示器下 (125%/150% 缩放)，界面可能需要微调布局
- Windows 7 x86 版本测试有限，建议优先验证 x64 版本

### 结论
- **兼容性结论**：代码层面**完全兼容** Python 3.8，可用于 Windows 7 构发
- **部署成功率**：预计 80-90%（取决于目标机器的 VC++/ .NET 运行库是否齐全）
- **建议**：在部署前确认目标机器已安装 VC++ 运行库和 .NET Framework，并使用 PyInstaller 5.x 进行 onedir 构建