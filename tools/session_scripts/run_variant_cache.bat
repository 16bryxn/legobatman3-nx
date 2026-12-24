@echo off
rem legobatman3-nx: the prebuilt DKSH cache (legomovie-nx's run 2 method), from the emulator's pipeline list and log.
cd /d D:\lb3bg\legobatman3-nx
python tools\deko3d_variant_cache.py --generic --shipped-only --jobs 4 --list out\deko3d_cache_in1\emu_pipeline_list.bin --runtime-log out\deko3d_cache_in1\emu_renut.log > out\deko3d_cache_1.log 2>&1 || exit /b 1
python tools\deko3d_cache_index.py out\deko3d_shaders\deko3d_shaders.bin >> out\deko3d_cache_1.log 2>&1 || exit /b 2
python tools\deko3d_cache_index.py out\deko3d_shaders\deko3d_shaders.bin --check >> out\deko3d_cache_1.log 2>&1
exit /b %ERRORLEVEL%
