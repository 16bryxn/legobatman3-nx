@echo off
rem legomovie-nx: the PGO-use build (use, LTO, copies in place, shaders embedded as in the training build).
rem make at the END of PATH so LTO's pieces run side by side (docs/building.md).
cd /d D:\lb3bg\legobatman3-nx
set "PATH=%PATH%;C:\devkitPro\msys2\usr\bin"
set "BUILD_DIR=D:\lb3bg\legobatman3-nx\app\out\switch-pgo-use"
set "CMAKE_EXTRA=-DBANJO_PGO=use -DBANJO_SWITCH_LTO=ON -DBANJO_RENUT_RELEASE_SHADERS=OFF"
set "GUARD_FORMS=OFF"
set "IN_PLACE=ON"
set "BANJO_IN_PLACE=ON"
set "RELEASE_SHADERS=OFF"
set "JOBS=2"
call D:\lb3bg\legobatman3-nx\tools\build_switch.bat
