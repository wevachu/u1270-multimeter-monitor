@echo off
rem ============================================================
rem  安捷伦 / 是德 U1270 系列万用表上位机软件
rem  Copyright (c) 2026 wevachu  <1107672@qq.com>  https://wevachu.com
rem
rem  本文件为该项目原创脚本，著作权归作者 wevachu 所有。
rem  允许非商业用途的复制和修改，须保留本声明与作者署名；
rem  商业用途（平台售卖、二次销售、付费分发）须事先取得作者书面授权。
rem ============================================================
rem ============================================================
rem  U1270 Monitor - shared build helper
rem  用法：由 build-win64.bat / build-win32.bat 调用，不要单独运行
rem ============================================================
setlocal enabledelayedexpansion

cd /d "%~dp0"

echo.
echo ============================================
echo   U1270 Monitor  -  build (%ARCH%)
echo ============================================
echo.

rem ---- 1) 找到指定架构的 Python ----
set "PY="
for %%V in (3.11 3.12 3.10 3.9) do (
    if not defined PY (
        py -%%V-%BITS% -c "import sys" >nul 2>nul && set "PY=py -%%V-%BITS%"
    )
)
if not defined PY (
    where python >nul 2>nul && (
        python -c "import sys; sys.exit(0 if sys.maxsize > 2**32 else 1)" >nul 2>nul
        if "!BITS!"=="64" (
            python -c "import sys; sys.exit(0 if sys.maxsize > 2**32 else 1)" >nul 2>nul && set "PY=python"
        ) else (
            python -c "import sys; sys.exit(0 if sys.maxsize <= 2**32 else 1)" >nul 2>nul && set "PY=python"
        )
    )
)

if not defined PY (
    echo [ERROR] 没找到 %BITS% 位的 Python。
    echo.
    if "%BITS%"=="64" (
        echo 请安装 64 位 Python 3.9+：https://www.python.org/downloads/windows/
        echo 安装时勾选 "Add python.exe to PATH"。
    ) else (
        echo 请安装 **32 位** Python 3.9-3.11：https://www.python.org/downloads/windows/
        echo 下载页面里选 "Windows installer (32-bit)"。
        echo 32 位解释器和 64 位系统可以共存，py 启动器用 -32 区分。
    )
    exit /b 1
)

echo [1/4] Python: %PY%
%PY% -c "import sys, platform; print('      version:', sys.version.split()[0], platform.architecture()[0])"
if errorlevel 1 exit /b 1

rem ---- 2) 依赖 ----
echo [2/4] 安装依赖...
%PY% -m pip install --quiet --disable-pip-version-check -r requirements.txt pyinstaller pytest
if errorlevel 1 (
    echo [ERROR] 依赖安装失败
    exit /b 1
)

rem ---- 3) 单元测试 ----
echo [3/4] 运行单元测试...
%PY% -m pytest tests -q
if errorlevel 1 (
    echo.
    echo [WARN] 单元测试未通过，已中止打包。
    exit /b 1
)

rem ---- 4) 打包 ----
echo [4/4] PyInstaller 打包（onedir）...
if exist build rmdir /s /q build
if exist dist\U1270_Monitor rmdir /s /q "dist\U1270_Monitor"
%PY% -m PyInstaller --noconfirm --clean --onedir --windowed ^
    --name U1270_Monitor ^
    --distpath dist --workpath build --specpath build ^
    src\U1270_Monitor.py
if errorlevel 1 (
    echo [ERROR] 打包失败
    exit /b 1
)

rem ---- 压缩 ----
set "ZIP=U1270-Monitor-%ARCH%.zip"
if exist "%ZIP%" del /q "%ZIP%"
powershell -NoProfile -Command "Compress-Archive -Path 'dist\U1270_Monitor\*' -DestinationPath '%ZIP%' -CompressionLevel Optimal"
if errorlevel 1 (
    echo [ERROR] 压缩失败
    exit /b 1
)

echo.
echo ============================================
echo   完成：%ZIP%
echo   解压后进入文件夹运行 U1270_Monitor.exe
echo   （_internal 目录是运行时依赖，不能只拷 exe）
echo ============================================
exit /b 0
