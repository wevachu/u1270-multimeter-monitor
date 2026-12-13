@echo off
rem ============================================================
rem  安捷伦 / 是德 U1270 系列万用表上位机软件
rem  Copyright (c) 2026 wevachu  <1107672@qq.com>  https://wevachu.com
rem
rem  本文件为该项目原创脚本，著作权归作者 wevachu 所有。
rem  允许非商业用途的复制和修改，须保留本声明与作者署名；
rem  商业用途（平台售卖、二次销售、付费分发）须事先取得作者书面授权。
rem ============================================================
rem 构建 64 位 (x64) 版本
set "ARCH=win64"
set "BITS=64"
call "%~dp0build-common.bat"
