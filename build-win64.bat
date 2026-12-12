@echo off
rem 构建 64 位 (x64) 版本
set "ARCH=win64"
set "BITS=64"
call "%~dp0build-common.bat"
