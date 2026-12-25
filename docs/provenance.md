# Provenance

Where every file in this repository that was not written here came from. Written fresh here unless listed. Licences of
the read-only references in `D:\legomovie\ref` (the user's rules, 2026-12-22):

| Reference | Licence | What may be done |
|---|---|---|
| lswtcs-nx/lswtcs-nx (LEGO Star Wars TCS) | CC BY-NC-SA 4.0 | learn from it; never copy its code |
| g-brrzzn/lego-lord-of-the-rings-nx (LOTR) | CC BY-NC-SA 4.0 | learn from it; never copy its code |
| surblazer/legobatman-recomp | no licence file | learn from it; never copy its code |
| g-brrzzn/recomp-playbook | MIT | its tools may be adapted, with credit here |
| ChanseyIsTheBest/renut_nx_ultimate_base | GPL-3.0 | **the base of this repository** (root commit; a history-only clone in `ref` for reading its log) |
| D:\ncaa14\ncaa14-nx, D:\madden17\madden17-nx | the user's own ports (GPL-3.0, the base's) | copy freely, with a note |

The port is released publicly (the user, 2026-12-22): every row here must hold for a published GPL-3.0 project.

## The base

The root commit (9239446f) is the tree of renut_nx_ultimate_base at
5c5e409a9d31c5bc54c9ab34cb32f77b2c1c6a8d (port 987, 2026-12-21), root tree 4ba1743d45957009b263bd2fab1e9340e9a91574,
byte for byte, without its history (Madden finding 1's method: fetched by full hash, `git commit-tree` with no parent,
`core.autocrlf false`). Chosen by the user on 2026-12-22 over NCAA's snapshot 5b725ac4 (port 590): it already holds
ncaa14-nx's general ports (base commit c9cc417) and the fixes made for LOTR on the base. Everything not listed below is
the base's file unchanged; this port's changes to base files are listed here as they are made.

## Copied files

| File | Source | Changes |
|---|---|---|
| `tools/xex_info.py` | the base's file (identical to ncaa14-nx 9c531d40's apart from line endings) | key labels 0x00018002, 0x00020104 (TLS), 0x00020200 (stack), 0x00020301, 0x00020401 corrected to Xenia's xex2 names; TLS info decoded (2026-12-22) |
| `tools/renut_shader_dump.py` | the base's file | ncaa14-nx 9c531d40's fallback to `tools/xxh3_py.py` when the xxhash module is missing (the player's shader tool runs on a stock Python) |
| `tools/xxh3_py.py` | ncaa14-nx `tools/xxh3_py.py` (9c531d40), not in the base | line endings LF |
| `.gitignore` | the base's file | the TT archive and media types added (no game data in the public repository) |
| `tools/lr_preserve.py` | the base's file, three-way merged (ancestor ncaa14-nx 9c531d40) with madden17-nx's | madden17-nx finding 4: the generated tree streamed function by function (`iter_functions`), not held whole in memory (7.7 GB on Madden); `StreamedBodies` for the base's `--validate-indirect` (findings M1-1) |
| `tools/mem_watchdog.ps1` | madden17-nx `tools/mem_watchdog.ps1` | line endings LF; runs a heavy command and logs memory every 10 s, optional stop at a percentage |
| `tools/interior_ptr_scan.py` | madden17-nx `tools/interior_ptr_scan.py` (finding 5) | line endings LF; code pointers in data that land inside a registered function (this-adjust thunks): needed on a game with no vtable list |
| `tools/renut_hook_remap_legomovie.py` | ncaa14-nx `tools/renut_hook_remap_ncaa14.py` | one source (the map below holds every placement), lines the base leaves unhooked touched only when the map names them (N&B keys), a bound line missing from the map stops it |
| `tools/renut_device_remap_legomovie.py` | ncaa14-nx `tools/renut_device_remap_ncaa14.py` | NCAA's device offsets as they are (LEGO's layout is NCAA's: notes.md, "Renut's hooks at LEGO's addresses"); LEGO's guest data addresses in place of NCAA's; its three device.cpp entries for the own declaration dropped (the base writes them through `kDeviceOwnDeclarationBegin` now); the memexport switches, the HiZ owner and the no-large-pages word added |
| `tools/legomovie_switch_shaders.py` | ncaa14-nx `tools/ncaa14_switch_shaders.py` (9c531d40) | the release's shader tool on this game's files: Default.xex's containers through `xex_unpack.exe` and `renut_shader_dump.py`, the archives' through `tt_dat_shaders.exe` (NCAA's AST scan dropped); `SPIRV_CROSS` / `ZSTD` for the programs (2026-12-23) |
| `tools/package_release_legomovie.py` | ncaa14-nx `tools/package_release_ncaa14.py` (9c531d40) | this port's names, its shader tool's scripts and programs (`xex_unpack.exe`, `tt_dat_shaders.exe`) with their licences (xxHash, aes_128, libmspack), TT archive names, the base's `katamari_icon.jpg` among the refused artwork (2026-12-23) |
| `tools/shader_tool/Make shaders.bat`, `README.txt` | ncaa14-nx `tools/shader_tool/` (9c531d40) | this game's files, names and times (2026-12-23) |
| `docs/release/licenses/SPIRV-Cross-LICENSE.txt` | ncaa14-nx's copy of SPIRV-Cross's licence | none |
| `tools/renut_release_shaders.py` | the base's file | ncaa14-nx 9c531d40's `--empty-table` (the release NRO's empty shader table) (2026-12-23) |
| `tools/deko3d_shaders.py` | the base's file | `SPIRV_CROSS` names the program (ncaa14-nx's `NCAA14_SPIRV_CROSS`) (2026-12-23) |

## Written here, with what informed them

| File | Notes |
|---|---|
| `tools/phase0/xex_unpack.c` | the steps of the SDK's `XexModule::ReadImageCompressed` (ReXGlue / Xenia, BSD), written as a host tool; built against the SDK's `aes_128` and libmspack sources |
| `tools/phase0/xdbf_title.py`, `pe_sections.py`, `import_census.py`, `code_census.py` | fresh; the questions in `code_census.py` follow LOTR's `docs/00-feasibility.md` (read only) |
| `tools/phase0/tt_dat_list.py`, `tt_dflt.py` | fresh (RFC 1951 inflate); the DFLT block-type swap and shared window were cross-checked against LOTR's description in `docs/ultimate-rebase-timing.md` (prose only, no code read) |
| `tools/phase0/shader_census.py` | fresh; uses `renut_shader_dump.find_shader_headers` (ncaa14-nx) |
| `tools/strong_sub_check.py` | fresh: strong `sub_8XXXXXXX` definitions outside the generated code against LEGO's function starts |
| `tools/renut_hook_map_legomovie.txt` | written here: Katamari's hook -> LEGO's function with the evidence per line. 267 placed by ncaa14-nx's bound hooks (a struct-masked signature table made from its tree with the base's `tools/xdk_sigmatch.py hooks`, kept out of the repository in `out/renut_map`) and the two games' state tables; the rest read by hand in LEGO's image |

## Build dependencies not in the repository

| Item | Source | Notes |
|---|---|---|
| `app/thirdparty/reblue-XenosRecomp/thirdparty/dxc-bin/bin/x64/*`, `lib/x64/*` | Microsoft's DirectX Shader Compiler release v1.10.2611 (`dxc_2026_11_26.zip`, 32,522,444 bytes, SHA-256 c3a3a2ae487b80907671eb2b141749a875fe316f50de228d1bf20eb96374f113), the zip ncaa14-nx fetched (`D:\ncaa14\ref`, copied to `D:\legomovie\ref\dxc_2026_11_26`) | Authenticode: Microsoft Corporation, valid (checked 2026-12-22). Ignored by git (XenosRecomp's `.gitignore`: `bin/`, `x64/`); a fresh clone needs the same copy. NCSA / MIT / Apache-2.0 and the DXIL redistribution terms (`dxc-bin/NOTICE.md`): if a release ever ships `dxcompiler.dll` / `dxil.dll`, their licence texts go with it |
| `out/glslang/StandAlone/glslangValidator.exe` | built by `tools/build_glslang.bat` from the SDK's glslang | host tool for the EDRAM shaders; not shipped |

## legobatman3-nx (2026-12-24/25)

- The whole repository was cloned from legomovie-nx (the same author's port, GPL-3.0; its history kept, 48c2371b).
  Everything above holds for it unchanged.
- Written here for LEGO Batman 3: the renderer map (`tools/renut_hook_map_lb3.txt`, `tools/renut_device_data_lb3.txt`,
  `tools/renut_hook_remap_lb3.py`), the version -6 archive index reader in `tools/tt_dat_shaders.cpp`, the semaphore
  default, the cached level readback, the depth encoder clamp, the shader tool's and the packager's names
  (`tools/lb3_switch_shaders.py`, `tools/package_release_lb3.py`), and the icon (`tools/switch/icon/make_icon_lb3.py`:
  drawn by code, no game art and no logo).
- The four-core layout (the command stage on core 3) is NetherSX2_nx's idea by NaGaa95 (MIT), as the base carries it.
