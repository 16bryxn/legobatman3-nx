legobatman3-nx: LEGO Batman 3: Beyond Gotham (Xbox 360, title 57520845) on the Nintendo Switch
===============================================================================================

A ReXGlue static recompilation on the base ncaa14-nx and legomovie-nx used (katamari-nx's tree from banjo-nx: its SDK fork, its
post-codegen CPU passes and reNut's Direct3D-level renderer on plume's deko3d back end). Your own game files are
needed; nothing of the game is in this package except the recompiled code and the translated shaders.

This is an early test build: on the PC build the game plays its menus, story cutscenes and first level with sound; the console is where
it is tried.

Credits: reNut's renderer by masterspike52 (its author permits its reuse in these ports), banjo-nx, katamari-nx,
ncaa14-nx, sa2-nx (input, CPU items), NetherSX2_nx by NaGaa95 (the four-core layout, MIT), battd_nx (the GPU arena),
bejeweled3-nx and the zuma ports (the hot-function method). GPL-3.0 where the sources are; the source snapshot of
this build (source_<commit>.tgz) is beside this file.

SD card layout
--------------
Copy COPY_TO_SD_switch_legobatman3-nx to sdmc:/switch/legobatman3-nx:

sdmc:/switch/legobatman3-nx/legobatman3-nx.nro    the program (it needs the Switch's whole memory: start it through
                                              a forwarder (Sphaira's "Install Forwarder") or a game's title
                                              takeover, not from the album applet)
sdmc:/switch/legobatman3-nx/legobatman3.toml      settings, the only toml the NRO reads
sdmc:/switch/legobatman3-nx/game_root/          your disc's files: Default.xex, GAME.DAT, GAME0.DAT, GAME1.DAT,
                                              GAME2.DAT and the rest (extract your own disc;
                                              an ISO itself is not read)

The toml
--------
The settings are compiled into the NRO (app/legobatman3_switch_defaults.toml) and legobatman3.toml is read over them. A
toml under any other name does nothing. The package's legobatman3.toml has the logs on for testing (written to
sdmc:/switch/legobatman3-nx/logs/) and shaders the package lacked are written to sdmc:/switch/legobatman3-nx/shader_misses/;
send both folders back with a report. Delete legobatman3.toml and the next start writes the player's short default one
(logs off).

Cores
-----
The port runs on the three cores a homebrew launch gets.

Profiling
---------
legobatman3-nx.elf and the source snapshot are the ones this NRO was built from: crash addresses and console profiles
map to source lines with them.
