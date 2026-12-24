@echo off
rem legobatman3-nx run 2: the prebuilt DKSH cache from the console's run 1 pipeline list merged with the emulator's,
rem with both renut logs (and the console's deko3d.log) for the run-time variants.
cd /d D:\lb3bg\legobatman3-nx
python tools\deko3d_variant_cache.py --generic --shipped-only --jobs 4 --list out\deko3d_cache_in2\merged_pipeline_list.bin --runtime-log out\deko3d_cache_in2\console_renut.log --runtime-log out\deko3d_cache_in2\console_deko3d.log --runtime-log out\deko3d_cache_in1\emu_renut.log > out\deko3d_cache_2.log 2>&1 || exit /b 1
python tools\deko3d_cache_index.py out\deko3d_shaders\deko3d_shaders.bin >> out\deko3d_cache_2.log 2>&1 || exit /b 2
python tools\deko3d_cache_index.py out\deko3d_shaders\deko3d_shaders.bin --check >> out\deko3d_cache_2.log 2>&1
exit /b %ERRORLEVEL%
