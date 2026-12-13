# 构建说明 / Build Guide

本项目提供现成的 exe（[Releases](https://github.com/wevachu/u12xx-multimeter-monitor/releases)），
一般用户不需要自己编译。本文给想自己打包、或要出 **32 位版本** 的贡献者。

## 快速使用

| 目标 | 命令 | 需要 |
|---|---|---|
| 64 位 exe | `build-win64.bat` | 64 位 Python 3.9+ |
| **32 位 exe** | `build-win32.bat`（或等价的 `build-x86.bat`） | **32 位** Python 3.9–3.11 |
| Linux | `build-linux.sh` | python3 + python3-tk |

脚本会自动：装依赖 → 跑单元测试 → PyInstaller 打包（onedir）→ 压缩成 zip。

## 关于 32 位 Python

**32 位 exe 必须用 32 位 Python 打包**，但**不需要 32 位电脑**。
64 位 Windows 上可以同时装 32 位 Python，用 `py -3.11-32` 调用。

1. 打开 https://www.python.org/downloads/windows/
2. 选 **Windows installer (32-bit)**（注意不是 x86-64）
3. 安装时勾选 "Add python.exe to PATH"
4. 验证：

```bat
py -3.11-32 -c "import sys, platform; print(sys.version, platform.architecture())"
:: 应输出 ('64bit', 'WindowsPE') 之外的 32 位信息
```

## 为什么强制 onedir

`--onefile` 会在运行时把自身解压到 `%TEMP%`，在部分机器/安全软件环境下会直接报：

```
[PYI-xxxx:ERROR] Could not create temporary directory!
```

`--onedir` 不依赖临时目录，启动更稳，代价是必须整个文件夹一起分发。

## 手动打包

```bash
pip install -r requirements.txt pyinstaller pytest
pytest tests -q
pyinstaller --noconfirm --clean --onedir --windowed ^
    --name U1270_Monitor --distpath dist --workpath build --specpath build ^
    src/U1270_Monitor.py
```

产物在 `dist/U1270_Monitor/`，压缩整个目录即可。

## 常见问题

**Q: 报 `No module named tkinter`？**
Windows 官方安装包自带；Linux 需要 `sudo apt install python3-tk`。

**Q: 打包出的 exe 被杀毒软件删了？**
PyInstaller 产物常被误报。加白名单，或用 `--onedir` 后对目录做签名/白名单。

**Q: 32 位版能跑在 64 位系统上吗？**
能（WoW64），但反过来不行。

**Q: 能不能做出 Windows 7 版本？**
可以，但要用 **Python 3.8** 构建（3.9+ 不支持 Win7），见 Issue #8。

---

<sub>© 2026 **wevachu** · <https://wevachu.com> · 1107672@qq.com</sub>
<sub>本文档受版权保护，转载请注明作者与出处；禁止未授权的商业售卖。</sub>
