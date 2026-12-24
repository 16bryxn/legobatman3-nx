@echo off
rem legobatman3-nx: tools/switch_shaders.ps1 with its output in out\switch_shaders.log (run under tools/mem_watchdog.ps1).
cd /d D:\lb3bg\legobatman3-nx
powershell -NoProfile -ExecutionPolicy Bypass -File D:\lb3bg\legobatman3-nx\tools\switch_shaders.ps1 > D:\lb3bg\legobatman3-nx\out\switch_shaders.log 2>&1
exit /b %ERRORLEVEL%
