legomovie-nx shader tool
========================

The Switch port carries none of the game's shaders. This tool makes them from your own copy of the game, on your PC,
once: it writes deko3d_glsl.bin, which goes on the SD card beside legomovie-nx.nro.

You need
- Windows 10 or 11 (64-bit), with the Microsoft Visual C++ Redistributable 2015-2022 (x64), which most PCs have
  (else: https://aka.ms/vs/17/release/vc_redist.x64.exe).
- Python 3.8 or newer (https://www.python.org/downloads/, tick "Add python.exe to PATH"). No extra modules.
- The folder of your extracted The LEGO Movie Videogame disc (it has Default.xex, GAME.HDR/GAME.DAT, GAME0 and GAME1).
- About 3 GB free on the PC while it works (its working folder is deleted at the end).
- An internet connection the first time: the tool downloads Microsoft's DirectX Shader Compiler (31 MB, from
  github.com/microsoft/DirectXShaderCompiler, release v1.10.2611) and keeps its dxcompiler.dll in bin\. Offline: download
  dxc_2026_11_26.zip from that release page yourself and put it in this folder (beside "Make shaders.bat").

Run it
1. Drag that folder onto "Make shaders.bat" (or double-click it and type the folder).
2. Wait: it finds the game's shaders (about 7,600 of them), translates them for the Switch and packs them. Expect
   20 minutes to an hour, depending on the PC.
3. Copy SD_CARD\switch\legomovie-nx\deko3d_glsl.bin to sdmc:/switch/legomovie-nx/ on your SD card.

The console then compiles each shader the first time it is drawn, in the background, and keeps them in its cache
(sdmc:/switch/legomovie-nx/cache): the first play-through of an area can hitch briefly, later ones do not.
deko3d_glsl.bin is made from your game: do not share it.

What is in here: bin\ has Renut's shader translator (XenosRecomp, built from this port's source), SPIRV-Cross, zstd,
and two small programs built from this port's source: xex_unpack.exe (reads Default.xex: tools/phase0/xex_unpack.c)
and tt_dat_shaders.exe (finds the shaders in the GAME archives: tools/tt_dat_shaders.cpp). tools\ has the Python
steps from this port's source (tools\legomovie_switch_shaders.py describes them). licenses\ has their licences.
Microsoft's DirectX Shader Compiler is not included: the tool downloads it from Microsoft (above), checks it is the
official file, and saves its licence terms in licenses\DirectXShaderCompiler\.
