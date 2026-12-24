# Session scripts

The build wrappers the last sessions ran (2026-12-22/23). Each sets the environment and calls `tools/build_switch.bat`
or `tools/build_pc.bat`; an inline `set` inside `cmd /c` does not work, so keep them as files. Edit the paths
(`D:\legomovie\legomovie-nx`, `C:\devkitPro`) for your machine, and run them through `%SystemRoot%\System32\cmd.exe`:
MSYS2's `usr\bin` has a `cmd` that shadows Windows' own.

| Script | Builds |
|---|---|
| `run_build_pc.bat` | the PC build (`app/out/pc`): code generation's output compiled for Windows, the guard and checks |
| `build_switch_pgo_gen.bat` | the PGO training NRO (`app/out/switch-pgo-gen`): writes `pgo/banjo_pgo_<N>.stream` on the SD card |
| `build_switch_pgo_use.bat` | the play NRO (`app/out/switch-pgo-use`): PGO use, LTO, machine copies in place, game shaders built in (personal testing only: game data) |
| `build_switch_release.bat` | the release NRO (same folder): no game shader built in; the player's shader tool makes `deko3d_glsl.bin` |

The training and use builds must be in the same source path (`-fprofile-use` keys the profile by it), and LTO needs
devkitPro's `make` at the end of `PATH` (the scripts add it).
