# The LEGO Movie Videogame (Xbox 360): the plan

Written 2026-12-22 after Phase 0 (`00-feasibility.md`). Milestones in order: first PC build, boot, menus, gameplay,
Switch build, console, release. Each names the check that says it is done.

## The repository (decision for the user before code generation)

Two ways to start, both the same base project (ReXGlue + Renut + deko3d, `renut_nx_ultimate_base`, GPL-3.0):

| | A: NCAA's snapshot (as Madden did) | B: the base's current HEAD (recommended) |
|---|---|---|
| Base commit | 5b725ac4 (port 590, 2026-12-07) from `D:\ncaa14\base`, plus ncaa14-nx 9c531d40's ~250 changed files | 5c5e409 (port 987, 2026-12-21), fetched from GitHub (a download) |
| NCAA's general fixes | copied file by file | already in: the base took ncaa14-nx as a peer port (commit c9cc417) |
| TT-engine relevant | none | LOTR's rebase cases: `renut_early_physical_mb` (port 679, made for LOTR's memory setup), the tiled-frame resolves (ports 796-901), the unbound-Direct3D-hook check (767-773), `docs/xdk-versions.md`, the natives library |
| Risk | known to build with this toolchain (NCAA, Madden) | 400 ports newer: may need a newer tool (check its `docs/building.md` before building) |

B is recommended: it carries everything A would copy plus the fixes made for the one TT game ported on this base.
Either way the method is Madden finding 1's: fetch the commit by its full hash, `git commit-tree` its root tree with
no parent, `core.autocrlf false`, and check the root tree hash; never `git archive`.

Then, per area, one commit each: the game layer (`app/src/legomovie_keys.cpp`, tomls, the manifest at title 57520841,
the default.xex SHA-1 check), the hook map, the shader tool's TT DAT reader, each listed in `provenance.md`.

## Milestones

| # | Milestone | What it takes | Done when |
|---|---|---|---|
| M1 | First PC build | Host rexglue.exe from this repo's SDK. Code generation on the LZX image (64,856 .pdata functions; 162 jump tables of the forms the base's scanner already reads). Before the first build: the pointer audit to a fixpoint (code pointers in .rdata / .data not at a .pdata start: LEGO has no RTTI vtable list), the gap census of the 4,595 uncovered .text runs ending in `blr`, the handler-word check (9,923 functions, see feasibility 2), the register-read-before-write census for prologue-less VMX routines, `setjmp` / `longjmp` by shape. post_codegen in full, alone on the machine (Madden's streaming `lr_preserve.py` and `mem_watchdog.ps1`, not NCAA's). | the PC exe links; built_ptr_scan, hook_bypass_check, direct_calls --check clean |
| M2 | Boot | Renut's D3D hooks placed for a plain (non-LTCG) D3D9 at XDK 21256 (NCAA's map is LTCG: use the base's signature tools on LEGO's image and check every hook's argument registers, `xdk-notes.md`); the device layout checked field by field; the shader dump from the disc (Phase 0's census: `tools/phase0/shader_census.py`); TLS at PCR+0 checked per thread (LEGO reads r13+0 at 83 sites); the four missing CRT-style imports (`DbgPrint`, `sprintf`, `_snprintf`, `_vsnprintf`) added if called; guest memory sized (MmQueryStatistics is imported: log the game's heap queries) | the TT / WB logos and the intro movie (`intro.fmv`) on Vulkan, no fatal |
| M3 | Menus | What stops it: files (the DAT reader is the game's own, through the SDK's file system), saves (XamContent), input; the movie path (TT's own JPEG-style FMV, decoded by the game's recompiled code: measure its cost per frame); XAudio2 through the base's driver end; the 6-channel 3-stream XMA cutscene tracks (LOTR's skip-count trap: check the base's XMA decoder follows each stream) | main menu drawn and navigable with a pad |
| M4 | Gameplay | First level to a checkpoint; picture bugs found draw by draw on RenderDoc (constant-only vertex fetches, 0 x Inf, tiled frames are the TT suspects); the frame cap and job threads from LEGO's own logs | a level plays on the PC with the right picture and sound, cutscenes in sync |
| M5 | Switch build | deko3d Switch build; check_exc_veneers clean (NCAA findings 27, 34); guest CAS ordering (NCAA 39); the 302 `stwcx.` sites scanned for Madden finding 10's ABA shape | the NRO links |
| M6 | Emulator, then console | Ryubing (patched, `D:\devtools\ryubing-nx`) to menus and a level: proves nothing broke. Then the console **on the user's word only**: thread priorities, frame cap, memory, FMV cost, measured there; measured settings into code defaults | a level plays on the console; speed numbers from the console |
| M7 | Release | PGO + LTO; the player's shader tool with a TT DAT + DFLT reader (C or Python, in place of NCAA's BGFA / zlib walk); the package and its personal-details checks (ncaa14-nx `package_release_ncaa14.py`, renamed); no game data | a release package passes its checks; the user's console runs it |

## Public release (the user, 2026-12-22)

The port is released publicly, as ncaa14-nx was, so every milestone keeps the repository publishable: no game data
or anything derived from it (image dumps, shaders, frames, audio, screenshots of game art) in the repository or its
history; the player's own disc, checked by its `default.xex` SHA-1; shaders built on the player's PC by the shader tool;
an original icon; the GPL-3.0 source and THIRD_PARTY_NOTICES (libmspack's LGPL-2.1 for LZX included) with each release;
no code from the CC BY-NC-SA or unlicensed LEGO ports; no personal details. M7's package script refuses anything else.

## Honest time estimate

What the earlier ports took (from their notes):

- NCAA 14 (the first EA game on this base, 2026-12-07 to 12-11): first PC build after about 10 hours, gameplay on the PC
  after about 20 hours, first console run after about 1.5 days, a playable console build after about 5 days; still
  "Experimental".
- Madden 17 (a sister title of NCAA, same toolchain and D3D build): PC gameplay in about 7 hours, the console from day 3,
  tuning over several console runs.
- LOTR (the only TT game on this base): its rebase onto the base took about 6 hours to a playable level on the PC, but
  with its function lists, hooks and fixes already known from three weeks of earlier work on another runtime.

LEGO Movie shares NCAA's compiler, linker and XDK generation, which helps code generation, but not its engine, its D3D
build (plain D3D9 against NCAA's D3D9LTCG) or its data formats, and no function list or hook map exists for it. It
shares the engine family with LOTR, but LOTR's addresses and code are not usable (licence and a different executable).

| Milestones | Estimate (working time) | Main uncertainty |
|---|---|---|
| M1 first PC build | 1-2 days | function boundaries in a no-RTTI engine (4,595 uncovered leaf runs, 9,923 handler words); post_codegen memory on 16 GB while sharing the laptop |
| M2 boot | 1-3 days | placing Renut's hooks on a non-LTCG D3D9 at 21256 with no existing map |
| M3-M4 menus and gameplay on the PC | 3-7 days | TT renderer paths (tiled frames, fetches, 0 x Inf), the FMV decoder's cost, the 3-stream XMA |
| M5-M6 Switch to a playable console build | 1-2 weeks | the console's speed, each console run on the user's schedule |
| M7 release | 2-4 days | the player's shader tool for a new archive format and 7,607 shaders (NCAA 601) |

Total: about **3-5 weeks of working sessions** to a playable, released Switch build, not counting waits for console
runs or for the Madden session's heavy jobs. The PC milestones are the most predictable; the Switch's performance is
the least (LEGO games on the 360 already ran near their frame budget, and LOTR's first console level ran at about
2 frames per second before its optimisation work).
