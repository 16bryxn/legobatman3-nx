@echo off
cd /d D:\lb3bg\legobatman3-nx
set JOBS=2
call D:\lb3bg\legobatman3-nx\tools\build_pc.bat --target renut_codegen > D:\lb3bg\legobatman3-nx\out\build_pc_codegen.log 2>&1
exit /b %ERRORLEVEL%
