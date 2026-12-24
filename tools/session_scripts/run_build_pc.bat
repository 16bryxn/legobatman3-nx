@echo off
cd /d D:\legomovie\legomovie-nx
set JOBS=2
call D:\legomovie\legomovie-nx\tools\build_pc.bat > D:\legomovie\legomovie-nx\out\build_pc.log 2>&1
exit /b %ERRORLEVEL%
