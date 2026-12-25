# Continuing legobatman3-nx

This page is for anyone who picks the port up. It covers where it stands, how to build and test it, what is still
open, and where to find the evidence for each decision. It was written on 2026-12-25, at release 0.1.0 (the final
build: PGO from two console training runs, LTO, 215 machine copies, four hand-written natives bound).

## Where it stands

**Experimental, and complete enough to play through.** LEGO Batman 3: Beyond Gotham (Xbox 360, title 57520845) plays
on a real Switch (handheld, CPU 1428 MHz, memory 1600 MHz). The picture, audio and cutscenes are right. It holds 30 fps
in most places, with dips into the mid 20s in the heaviest scenes. What is still open:

- **Dips in the heaviest scenes.** The game's own threads are the limit. In console run 2 (the second training build,
  four cores) the renderer's thread waited for work 57 % of the time, while "Main XThread" was about 80 % busy with a
  flat profile (no guest function over 2.7 %) and the main thread about 66 %. In the heaviest scenes the render thread
  also passes 33 ms (about 3,500 draws a frame), and the GPU took 28-35 ms a frame at the game's own 460.8 MHz. With
  the 30 fps cap, a frame that overruns its 33 ms waits for the next refresh.
- **Shader variants compile on the console.** The development runs shipped a prebuilt DKSH cache, but that cache is
  made from the game, so the release cannot carry it. Players get a brief hitch the first time each area appears.
- **Button prompts are the Xbox 360's.** The game draws its own A/B/X/Y glyphs and colours (see "The open work").
- **Not supported:** online play and title updates. DLC is untested.

## What it is

A ReXGlue static recompilation. The game's PowerPC code is translated ahead of time to C++ and compiled for the
Switch's ARM cores. The SDK (`sdk/`, a ReXGlue/Xenia fork) answers the Xbox 360's system calls, and Renut answers its
Direct3D calls: a Direct3D-level renderer on deko3d (`app/src/renut_engine/`). It was cloned from legomovie-nx
(48c2371b, its history kept), which was cut from renut_nx_ultimate_base 5c5e409 (port 987). LEGO Batman 3's Direct3D
core is LEGO Movie's at +0x1B37F0, with the same device layout, so the renderer map was moved rather than rebuilt
(docs/lb3-notes.md, "M1 code generation and the renderer map").

## Repository map

| Where | What |
|---|---|
| `app/` | the port: CMake project, Renut, tomls (`legobatman3_switch_defaults.toml` is compiled into the NRO; `legobatman3_switch.toml` is the player's), codegen config (`renut_config.toml`, `renut_manifest.toml`, `config/renut_funcs.toml`) |
| `app/generated/` | the generated C++ (git-ignored: it is made from the game) |
| `app/out/<build>/` | build folders (git-ignored): `pc`, `switch-pgo-gen` (training), `switch-pgo-use` (play and release) |
| `app/src/cpu/hot/` | the hot-function work: `localized_bulk.txt` (machine copies; `# out:` lines are the ones the guard kept out), `hand.txt` and `banjo_hand_natives.h` (hand-written natives) |
| `app/config/hot_functions.txt`, `hot_edges.txt` | the PGO-ordered hot section and the inlined call edges (code generation reads them) |
| `sdk/` | the ReXGlue SDK fork: kernel, XAM, file system, the Switch layer |
| `tools/` | code generation, `post_codegen.py` and its passes, the renderer map (`renut_hook_map_lb3.txt`, `renut_device_data_lb3.txt`, `renut_hook_remap_lb3.py`), shader tools, `tt_dat_shaders.cpp` (every shader in the archives), build scripts, the release packager (`package_release_lb3.py`), the player's shader tool (`lb3_switch_shaders.py`, `shader_tool/`), the emulator runner (`run_ryujinx.ps1`), the PC guard runner (`run_pc_verify.ps1`) |
| `tools/session_scripts/` | the build wrappers the last sessions used (see its README) |
| `pgo-inplace/` | the PGO profile the play builds read: console run 2's counts (not committed: counts of the recompiled game code; make your own, see "PGO") |
| `docs/lb3-notes.md` | the running record: every build, run, finding and decision, in order |
| `docs/notes.md`, `docs/findings.md` | legomovie-nx's record and findings: the worked example this port followed |
| `docs/provenance.md` | where every file not written here came from, and the reference ports' licences |
| `docs/release/` | the release README and INSTALL |

## Building

You need your own extracted copy of the game: the disc's `Default.xex` (9,818,112 bytes, SHA-1
`a21d45c05f09f4a5e73b5976288e8db1b25e394b`), plus `GAME.DAT`, `GAME0.DAT`, `GAME1.DAT` and `GAME2.DAT` (no .HDR: the
archive index, TT version -6, is at the end of each .DAT). Nothing made from it is committed.

Tools (Windows): Visual Studio Build Tools (CMake, Ninja), LLVM clang (MSYS2 clang64), Python 3 (with `xxhash` and
`zstandard` for speed; the shader steps also run without them), and devkitPro (devkitA64, libnx, deko3d, uam,
elf2nro). `tools/pc_env.bat` and `tools/build_switch.bat` name the paths: edit them for your machine.

The order (docs/building.md has the detail):

1. `tools\build_host.bat`: the host code generator.
2. Code generation: `tools/codegen.ps1` in `app/`, then `python tools/post_codegen.py` **in full**. It has no
   `--help`: any call is a full run. Never run it under a timeout or with its output piped into `head`. If it stops
   early, run it again in full. It restores each file before reapplying a step, so a rerun is safe. On a fresh build
   folder, `tools/session_scripts/run_build_pc_codegen.bat` (the `renut_codegen` target) runs both once.
3. The PC build (`tools/session_scripts/run_build_pc.bat`). Play it on the PC before any Switch build: the PC is where
   picture bugs are found and checked (RenderDoc works on it: docs/lb3-notes.md, "first boot on PC").
4. The game's shaders for the Switch: `out\tt_dat_shaders.exe <game> out\renut_shader_dump` (every container in the
   archives; build it with MSYS2 clang64 `clang++ -O2 -std=c++20 -static -Isdk/thirdparty/xxHash`) plus the image's
   containers (`tools/renut_shader_dump.py --image`), then `tools/session_scripts/run_switch_shaders.bat`.
5. The Switch build, through a wrapper in `tools/session_scripts/`. A PGO-use build with LTO needs about 10-12 GB of
   RAM at `-j2`. LTO needs devkitPro's `make` at the end of `PATH`.
6. After every Switch build, run `python tools/fixed_ctx_check.py <the unstripped ELF>`. It must report 0 functions
   changing x27 (the guest context register).

### PGO

1. Build the training NRO (`build_switch_pgo_gen.bat`). Play it on the console for 15-30 minutes, press HOME and wait
   10 s, then bring back `sdmc:/switch/legobatman3-nx/pgo/*.stream`.
2. Run `python tools/pgo_merge.py <the streams> pgo-inplace --gen-build app/out/switch-pgo-gen/renut`. It refuses to
   run if `.gcda` files are already there: move the old profile aside first.
3. Build the use NRO (`build_switch_pgo_use.bat`, or `build_switch_release.bat` for the release form). Do not rerun
   `post_codegen.py` between training and use: any function changed after training loses its profile.

## Testing

- **PC guard:** `tools/run_pc_verify.ps1` runs the PC build with every machine copy and hand-written native checked
  against the original translated function, call by call (registers and every byte either form writes). Every
  difference is a real bug until proven otherwise. A volatile register that differs at return, with memory equal, is
  acceptable only if every caller is shown not to read it (docs/hand-and-machine-optimising-guide.md section 2.5). The
  last run compared 503 million calls over 220 of 221 copies; the 6 differences were volatile registers at return that
  `reg_liveness.json` could not prove dead, so those 6 copies were kept out (215 remain).
- **Emulator:** Ryujinx (Ryubing with this port's patch), through `tools/run_ryujinx.ps1`. Emulator runs only show
  that nothing broke: speed is measured on a console. For a hang, `banjo_stall_watch_seconds = 60` with
  `banjo_stall_watch_quiet_seconds = 20` dumps every thread, its wait and the critical-section owners when no file has
  been read for 20 s, even while frames continue; `prototype_kernel_wait_census = true` logs the blocking waits every
  10 s. That pair found the release's loading hang (below). A gdb stub changes the timing and can hide a race.
- **Console:** a console run package is the NRO, a toml and a short STEPS.txt. Logs come back from
  `sdmc:/switch/legobatman3-nx/logs`; the renut log's 10-second lines (frames, render thread ms, GPU ms, draws) give
  the fps distribution. `banjo_cpu_profiler = true` writes a sampled profile, which `tools/switch-cpu-profile.py` names
  with the same build's ELF (devkitA64's `bin` must be on `PATH`).

## Findings worth knowing first

- **Semaphores must hand a released unit to a blocked waiter**, as the 360's kernel does. Without
  `thread_semaphore_address_wait = true`, the job system's poller (sub_825FB2A8's loop) took each released unit back
  before the woken worker could run, and the load after the intro hung on its loading screen in 7 of 9 emulator runs
  of the optimised build. It is on in `legobatman3_switch_defaults.toml`. Any port on this base may have the same race.
- **The level readback buffer is host-cached** (`legobatman3_readback_cached`): the game reads its exposure pyramid
  back about 260 times a second, and the uncached reads were 14 % of the render thread.
- **The depth encoder clamps to 0xFFFFFF**: at depth 1.0 the 24-bit encode rounded to 2^24 and wrapped to 0, which
  punched a hole in the sky. The same code is in legomovie-nx (noted there, not changed).
- docs/lb3-notes.md has the rest, each with its evidence.

## The open work, in the order worth doing

1. **The busy-scene dips.** Profile a heavy scene on the console (`banjo_cpu_profiler = true`, the same build's ELF
   kept) and look at "Main XThread" and main. Then work through them as done so far:
   - **Machine copies.** `tools/switch_hot_bulk.py --pgo pgo-inplace` proposes them, and `post_codegen.py` applies
     them. They must pass the PC guard.
   - **Hand-written natives**, for the functions that dominate (the constant and state writers in
     `banjo_hand_natives.h` are the examples; LEGO Movie's deflate and JPEG natives are there too, inert, with no hot
     counterpart in this game).
   - **The render thread in the heaviest scenes:** `FastDrawLocked` was its hottest line (12 %). Cheaper per-draw work
     helps the scenes with 3,000+ draws a frame.
   - **The audio thread's DSP routine** (sub_832A1420, about 5 % of that thread), a candidate for a native.
   - **The command stage's poll** on core 3 sleeps in `nanosleep` (83 % of its samples): a wait instead would free the
     core for nothing else today, but matters if game work ever moves there.
   - **A new PGO round** after big changes.
2. **Shader variants ahead of time.** The release compiles each DKSH variant on the console the first time it is
   drawn. `tools/deko3d_variant_cache.py` makes a prebuilt cache from a pipeline list, but both are made from the game.
   A way to ship that benefit: have the player's shader tool build the cache on their PC from a generic variant set
   (uam runs on Windows), or prebuild on the console from `deko3d_glsl.bin` on first launch.
3. **Native Switch button prompts.** The game shows Xbox 360 glyphs. A port must not ship the game's art, so the way
   to do it is at run time. Find where the game picks a button's glyph or colour (its font or texture lookup for the
   A/B/X/Y icons), hook that function, and swap the Xbox face buttons for the Switch's positions (or draw replacement
   glyphs that are the port's own art). `input_xbox_layout` in the player's toml already maps the buttons by position.
   The prompts just need to match.
4. **Release upkeep.** `tools/lb3_switch_shaders.py` must keep finding every container (11,814 on the disc). A new
   build that changes the shader translator or the GLSL passes needs players to remake `deko3d_glsl.bin`: say so in
   the release notes.

## The release

1. `python tools/renut_release_shaders.py --empty-table` (the NRO gets an empty shader table).
2. `tools/session_scripts/build_switch_release.bat`, from a clean, committed tree.
3. Run the shader tool on a game folder and start the release NRO with the `deko3d_glsl.bin` it made (emulator, then
   console).
4. `python tools/package_release_lb3.py --version X --build app/out/switch-pgo-use`. It refuses a dirty tree, an NRO
   older than its sources, game shaders built in, any game file name, the base's old artwork, or a personal detail
   (home folders, e-mail addresses, home-network addresses) in any text or in the NRO's strings.

## Rules the project kept

- No game data, keys or firmware in the repository, a release or a log. The packager checks names and text.
- One heavy job at a time (a build, a code generation or an emulator run). Builds run at `-j2` on a 16 GB machine.
- Every difference the guard or a check reports is a real bug until proven otherwise. For a picture bug, find the
  exact draw on the working build first.
- Pixel-identical to the Xbox 360 by default. Anything that changes the picture is a key, off by default.
- Measured settings go into the code's defaults. Speed is measured on a console, never in the emulator.
