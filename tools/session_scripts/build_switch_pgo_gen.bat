@echo off
rem legomovie-nx: the PGO training build (generate, LTO, copies in place), as ncaa14-nx's app/out/switch-pgo-gen.
rem make at the END of PATH so LTO's pieces run side by side (docs/building.md).
cd /d D:\legomovie\legomovie-nx
set "PATH=%PATH%;C:\devkitPro\msys2\usr\bin"
set "BUILD_DIR=D:\legomovie\legomovie-nx\app\out\switch-pgo-gen"
set "CMAKE_EXTRA=-DBANJO_PGO=generate -DBANJO_SWITCH_LTO=ON"
set "IN_PLACE=ON"
set "BANJO_IN_PLACE=ON"
set "JOBS=2"
call D:\legomovie\legomovie-nx\tools\build_switch.bat
