@echo off
rem legomovie-nx (2026-12-22): builds the code generator (sdk/out/win-amd64/Release/rexglue.exe; tools\codegen.ps1 -Rexglue takes that path) from this repo's SDK
rem with the SDK's win-amd64 preset and the compilers tools\pc_env.bat names. JOBS: parallel compiles (default 2: a 16 GB
rem laptop shared with another session). Usage: tools\build_generator.bat
call "%~dp0pc_env.bat" || exit /b 1
if "%JOBS%"=="" set "JOBS=2"
pushd "%~dp0..\sdk"
if not exist "out\build\win-amd64\CMakeCache.txt" (
  cmake --preset win-amd64 %REX_CMAKE_COMPILERS% -DREXGLUE_ENABLE_TRACY=OFF || (popd & exit /b 1)
)
cmake --build --preset win-amd64-release --target rexglue -j %JOBS%
set RC=%ERRORLEVEL%
popd
exit /b %RC%
