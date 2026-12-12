@echo off
rem ============================================================
rem  本地检查 / Local CI check
rem  与 GitHub Actions 里跑的内容一致：语法检查 + 单元测试 + lint
rem  用法：双击，或在命令行执行 check.bat
rem ============================================================
setlocal
cd /d "%~dp0"

echo.
echo ============================================
echo   本地检查 (等同 CI)
echo ============================================
echo.

set "PY=python"
where py >nul 2>nul && set "PY=py -3"

echo [1/3] 依赖检查...
%PY% -c "import serial, openpyxl" 2>nul
if errorlevel 1 (
    echo      缺少依赖，正在安装...
    %PY% -m pip install --quiet -r requirements.txt pytest ruff
)

echo [2/3] 语法检查 + 单元测试...
%PY% -m py_compile src\U1270_Monitor.py src\core.py
if errorlevel 1 goto :fail
%PY% -m pytest tests -q
if errorlevel 1 goto :fail

echo [3/3] 代码风格 (ruff)...
%PY% -m ruff check src tests
if errorlevel 1 (
    echo.
    echo [WARN] ruff 有问题（未阻止通过，CI 里也是软性检查）
)

echo.
echo ============================================
echo   ✅ 检查通过
echo ============================================
exit /b 0

:fail
echo.
echo ============================================
echo   ❌ 检查未通过，请修复后再提交
echo ============================================
exit /b 1
