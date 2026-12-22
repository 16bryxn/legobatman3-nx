@echo off
rem legomovie-nx (2026-12-22): repo-relative paths (ncaa14-nx's form) and JOBS (default 2: a 16 GB laptop shared
rem with another port's session); the base's copy named another machine's folders.
call "%~dp0pc_env.bat" || exit /b 1
cmake -S "%~dp0../sdk" -B "%~dp0../out/host" -G Ninja -DCMAKE_BUILD_TYPE=Release %REX_CMAKE_COMPILERS% -DREXGLUE_ENABLE_TRACY=OFF
