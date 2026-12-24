@echo off
rem legomovie-nx: the release NRO (PGO use, LTO, copies in place, no game shader built in: run
rem python tools\renut_release_shaders.py --empty-table first; the player makes deko3d_glsl.bin with the shader tool).
rem make at the END of PATH so LTO's pieces run side by side (docs/building.md).
cd /d D:\lb3bg\legobatman3-nx
set "PATH=%PATH%;C:\devkitPro\msys2\usr\bin"
set "BUILD_DIR=D:\lb3bg\legobatman3-nx\app\out\switch-pgo-use"
set "CMAKE_EXTRA=-DBANJO_PGO=use -DBANJO_SWITCH_LTO=ON -DBANJO_RENUT_RELEASE_SHADERS=ON"
set "GUARD_FORMS=OFF"
set "IN_PLACE=ON"
set "BANJO_IN_PLACE=ON"
set "RELEASE_SHADERS=ON"
set "JOBS=2"
call D:\lb3bg\legobatman3-nx\tools\build_switch.bat
