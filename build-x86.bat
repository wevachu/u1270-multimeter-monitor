@echo off
rem ============================================================
rem  build-x86.bat —— 32 位构建（别名）
rem
rem  等价于 build-win32.bat。保留这个名字是为了兼容早期文档与
rem  外部引用（感谢 @flaviomartil 在 PR #11 中的建议）。
rem ============================================================
set "ARCH=win32"
set "BITS=32"
call "%~dp0build-common.bat"
