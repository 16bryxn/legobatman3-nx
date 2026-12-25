@echo off
rem legobatman3-nx run 3: the prebuilt DKSH cache from the console's run 1 and run 2 pipeline lists (and the emulator's),
rem with every renut log and deko3d.log for the run-time variants.
cd /d D:\lb3bg\legobatman3-nx
python tools\deko3d_variant_cache.py --generic --shipped-only --jobs 4 --list out\deko3d_cache_in3\merged_pipeline_list.bin --runtime-log out\deko3d_cache_in2\console_renut.log --runtime-log out\deko3d_cache_in2\console_deko3d.log --runtime-log out\deko3d_cache_in1\emu_renut.log --runtime-log out\deko3d_cache_in3\console2_renut.log --runtime-log out\deko3d_cache_in3\console2_deko3d.log > out\deko3d_cache_3.log 2>&1 || exit /b 1
python tools\deko3d_cache_index.py out\deko3d_shaders\deko3d_shaders.bin >> out\deko3d_cache_3.log 2>&1 || exit /b 2
python tools\deko3d_cache_index.py out\deko3d_shaders\deko3d_shaders.bin --check >> out\deko3d_cache_3.log 2>&1
exit /b %ERRORLEVEL%
