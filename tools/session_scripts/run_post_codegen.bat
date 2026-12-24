@echo off
rem legobatman3-nx: tools/post_codegen.py in full on app/generated (after a change of the hot lists or hand.txt), as
rem the PC build's renut_codegen command runs it.
cd /d D:\lb3bg\legobatman3-nx
set REXSDK_DIR=D:/lb3bg/legobatman3-nx/sdk
python tools\post_codegen.py > out\post_codegen.log 2>&1
exit /b %ERRORLEVEL%
