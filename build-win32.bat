@echo off
rem ============================================================
rem  构建 32 位 (x86) 版本
rem
rem  注意：32 位 exe 必须在 32 位 Python 下打包，
rem        但可以在 64 位 Windows 上完成（WoW64 兼容）。
rem        下载 Python 时选 "Windows installer (32-bit)"。
rem ============================================================
set "ARCH=win32"
set "BITS=32"
call "%~dp0build-common.bat"
