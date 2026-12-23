legomovie-nx: The LEGO Movie Videogame (Xbox 360, title 57520841) on the Nintendo Switch
=========================================================================================

A ReXGlue static recompilation on the base ncaa14-nx used (katamari-nx's tree from banjo-nx: its SDK fork, its
post-codegen CPU passes and reNut's Direct3D-level renderer on plume's deko3d back end). Your own game files are
needed; nothing of the game is in this package except the recompiled code and the translated shaders.

This is an early test build: on the PC build the game plays its first level and hub with sound; the console is where
it is tried.

Credits: reNut's renderer by masterspike52 (its author permits its reuse in these ports), banjo-nx, katamari-nx,
ncaa14-nx, sa2-nx (input, CPU items), NetherSX2_nx by NaGaa95 (the four-core layout, MIT), battd_nx (the GPU arena),
bejeweled3-nx and the zuma ports (the hot-function method). GPL-3.0 where the sources are; the source snapshot of
this build (source_<commit>.tgz) is beside this file.

SD card layout
--------------
Copy COPY_TO_SD_switch_legomovie-nx to sdmc:/switch/legomovie-nx:

sdmc:/switch/legomovie-nx/legomovie-nx.nro    the program (it needs the Switch's whole memory: start it through
                                              a forwarder (Sphaira's "Install Forwarder") or a game's title
                                              takeover, not from the album applet)
sdmc:/switch/legomovie-nx/legomovie.toml      settings, the only toml the NRO reads
sdmc:/switch/legomovie-nx/game_root/          your disc's files: Default.xex, GAME.HDR, GAME.DAT, GAME0.HDR,
                                              GAME0.DAT, GAME1.HDR, GAME1.DAT and the rest (extract your own disc;
                                              an ISO itself is not read)

The toml
--------
The settings are compiled into the NRO (app/legomovie_switch_defaults.toml) and legomovie.toml is read over them. A
toml under any other name does nothing. The package's legomovie.toml has the logs on for testing (written to
sdmc:/switch/legomovie-nx/logs/) and shaders the package lacked are written to sdmc:/switch/legomovie-nx/shader_misses/;
send both folders back with a report. Delete legomovie.toml and the next start writes the player's short default one
(logs off).

Cores
-----
The port runs on the three cores a homebrew launch gets.

Profiling
---------
legomovie-nx.elf and the source snapshot are the ones this NRO was built from: crash addresses and console profiles
map to source lines with them.
