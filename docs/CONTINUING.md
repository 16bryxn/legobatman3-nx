# Continuing legomovie-nx

This page is for anyone who picks the port up. It covers where it stands, how to build and test it, what is still
open, and where to find the evidence for each decision. It was written on 2026-12-23, when development paused after
console run 5 (the final build: PGO from two console training runs, LTO, 146 machine copies, two hand-written natives).

## Where it stands

**Experimental, and complete enough to play through.** The LEGO Movie Videogame (Xbox 360, title 57520841) plays on a
real Switch (handheld, CPU 1428 MHz, memory 1600 MHz, GPU at stock). The picture, audio and cutscenes are right. It holds
30 fps, with slowdowns to about 20 in the busiest scenes. What is still open:

- **Slowdowns in busy scenes.** The game is CPU-bound, not GPU-bound. Console run 1 measured the GPU fence waits at
  about 0 ms a second. In console run 2, the main game thread ("Main XThread") ran at 61 % on average and 99 % at its
  peak. With the 30 fps cap, a frame that overruns its 33 ms waits for the next refresh, so the counter shows 20.
  Ways to cut the main thread's work are listed under "The open work".
- **A loading screen that sometimes never ends.** It was seen once in console run 4, and the user had seen it before.
  A restart fixes it. It was deliberately not investigated (the user's call), and no log of it exists: the play
  builds log nothing. Start by turning logs on (`log_level = "info"`, `log_file_writer = true`) and reproducing it.
  Then look at what the main thread, the streaming job threads (the deflate decoder) and the render thread were doing.
  `banjo_stall_watch_seconds = 1` logs each thread's position when the game stops moving for that long.
- **Button prompts are the Xbox 360's.** The game draws its own A/B/X/Y glyphs and colours (see "The open work").
- **Not supported:** online play and title updates. DLC is untested.

## What it is

A ReXGlue static recompilation. The game's PowerPC code is translated ahead of time to C++ and compiled for the
Switch's ARM cores. The SDK (`sdk/`, a ReXGlue/Xenia fork) answers the Xbox 360's system calls, and Renut answers its
Direct3D calls: a Direct3D-level renderer on deko3d (`app/src/renut_engine/`). It was cut from renut_nx_ultimate_base
5c5e409 (port 987). Its game layer (the hook map, the device remap, the keys) follows ncaa14-nx's, because the
LEGO game's XDK and renderer layout match NCAA's (docs/notes.md, "Renut's hooks at LEGO's addresses").

## Repository map

| Where | What |
|---|---|
| `app/` | the port: CMake project, Renut, tomls (`legomovie_switch_defaults.toml` is compiled into the NRO; `legomovie_switch.toml` is the player's), codegen config (`renut_config.toml`, `renut_manifest.toml`) |
| `app/generated/` | the generated C++ (git-ignored: it is made from the game) |
| `app/out/<build>/` | build folders (git-ignored): `pc`, `switch-pgo-gen` (training), `switch-pgo-use` (play and release) |
| `app/src/cpu/hot/` | the hot-function work: `localized.txt` / `localized_bulk.txt` (machine copies), `hand.txt` and `banjo_hand_natives.h` (hand-written natives) |
| `app/config/hot_functions.txt`, `hot_edges.txt` | the PGO-ordered hot section and the inlined call edges (code generation reads them) |
| `sdk/` | the ReXGlue SDK fork: kernel, XAM, file system, the Switch layer |
| `tools/` | code generation, `post_codegen.py` and its passes, shader tools, build scripts, the release packager (`package_release_legomovie.py`), the player's shader tool (`legomovie_switch_shaders.py`, `shader_tool/`), the emulator runner (`run_ryujinx.ps1`), the PC guard runner (`run_pc_verify.ps1`) |
| `tools/session_scripts/` | the build wrappers the last sessions used (see its README) |
| `pgo-inplace/` | the PGO profile the play builds read: the merge of console run 4's two sessions (not committed: counts of the recompiled game code; make your own, see "PGO") |
| `docs/notes.md` | the running record: every build, run and decision, in order |
| `docs/findings.md` | the findings: each bug, its evidence and its fix |
| `docs/provenance.md` | where every file not written here came from, and the reference ports' licences |
| `docs/release/` | the release README and INSTALL |

## Building

You need your own extracted copy of the game: the disc's `Default.xex` (8,765,440 bytes, SHA-1
`e393245b08dc543d826e95d96578aa4e627800cc`), plus `GAME.HDR/.DAT`, `GAME0` and `GAME1`. Nothing made from it is committed.

Tools (Windows): Visual Studio Build Tools (CMake, Ninja), LLVM clang (MSYS2 clang64), Python 3 (with `xxhash` and
`zstandard` for speed; the shader steps also run without them), and devkitPro (devkitA64, libnx, deko3d, uam,
elf2nro). `tools/pc_env.bat` and `tools/build_switch.bat` name the paths: edit them for your machine.

The order (docs/building.md has the detail):

1. `tools\build_host.bat`: the host code generator.
2. Code generation: `tools/codegen.ps1` in `app/`, then `python tools/post_codegen.py` **in full** (115 steps). It has
   no `--help`: any call is a full run. Never run it under a timeout or with its output piped into `head`. If it
   stops early, run it again in full. It restores each file before reapplying a step, so a rerun is safe.
3. The PC build (`tools/session_scripts/run_build_pc.bat`). Play it on the PC before any Switch build: the PC is where
   every picture bug was found and checked.
4. The game's shaders for the Switch: `out\tt_dat_shaders.exe <game> out\renut_shader_dump` (every container in the
   archives; build it with `cl /O2 /std:c++20`, see the file's header), then `powershell -File tools/switch_shaders.ps1`.
5. The Switch build, through a wrapper in `tools/session_scripts/`. A PGO-use build with LTO takes about 60-80 minutes
   at `-j2` and needs about 10 GB of RAM. LTO needs devkitPro's `make` at the end of `PATH`.
6. After every Switch build, run `python tools/fixed_ctx_check.py <the unstripped ELF>`. It must report 0 functions
   changing x27 (the guest context register).

### PGO

1. Build the training NRO (`build_switch_pgo_gen.bat`). Play it on the console for 15-30 minutes, press HOME and wait
   10 s, then bring back `sdmc:/switch/legomovie-nx/pgo/*.stream`.
2. Run `python tools/pgo_merge.py <the streams> pgo-inplace --all --gen-build app/out/switch-pgo-gen/renut`. It refuses
   to run if `.gcda` files are already there: move the old profile aside first.
3. Build the use NRO (`build_switch_pgo_use.bat`, or `build_switch_release.bat` for the release form). Any function
   changed after training loses its profile, so train on the same source.

## Testing

- **PC guard:** `tools/run_pc_verify.ps1` runs the PC build with every machine copy and hand-written native checked
  against the original translated function, call by call (registers and every byte either form writes). Every
  difference is a real bug until proven otherwise. A volatile register that differs at return, with memory equal, is
  acceptable only if every caller is shown not to read it (docs/hand-and-machine-optimising-guide.md section 2.5). The
  last run: the JPEG native, 16.3 million calls, 0 differences; the deflate native, 3,641 calls, 0 differences; the
  machine copies, 116 million calls, 2 dead-register differences (traced and documented in notes.md).
- **Emulator:** Ryujinx (Ryubing with this port's patch), through `tools/run_ryujinx.ps1`. Emulator runs only show
  that nothing broke: speed is measured on a console.
- **Console:** a console run package is the NRO, a toml and a short STEPS.txt. Logs come back from
  `sdmc:/switch/legomovie-nx/logs`. `banjo_cpu_profiler = true` writes a sampled profile, which
  `tools/switch-cpu-profile.py` names with the same build's ELF (devkitA64's `bin` must be on `PATH`).

## The open work, in the order worth doing

1. **The slowdowns.** Profile a busy scene on the console (`banjo_cpu_profiler = true`, and the same build's ELF kept)
   and look at the main thread's top functions. Then work through them as done so far:
   - **Machine copies.** `tools/switch_hot_bulk.py --pgo pgo-inplace` proposes them, and `post_codegen.py` applies
     them. They must pass the PC guard.
   - **Hand-written natives**, for the functions that dominate. The deflate block decoder (sub_8251EDF8) and the
     cutscene JPEG block decoder (sub_82672948) are the examples, in `banjo_hand_natives.h`.
   - **A new PGO round** after big changes.

   In run 4's profile, the largest shares were the game's memcpy (sub_83130B88, 18.6 %) and the cutscene macroblock
   loop (sub_82674FE0, 16.4 %). Where the game copies large blocks every frame, the copy itself is already native: the
   gain would come from copying less (a game-specific hook), not from copying faster.
2. **Native Switch button prompts.** The game shows Xbox 360 glyphs. A port must not ship the game's art, so the way
   to do it is at run time. Find where the game picks a button's glyph or colour (its font or texture lookup for the
   A/B/X/Y icons), hook that function, and swap the Xbox face buttons for the Switch's positions (or draw replacement
   glyphs that are the port's own art). `input_xbox_layout` in the player's toml already maps the buttons by position.
   The prompts just need to match.
3. **The loading-screen hang** (above): logs from one first.
4. **Release upkeep.** `tools/legomovie_switch_shaders.py` must keep finding every container. A new build that
   changes the shader translator or the GLSL passes needs players to remake `deko3d_glsl.bin`: say so in the
   release notes.

## The release

1. `python tools/renut_release_shaders.py --empty-table` (the NRO gets an empty shader table).
2. `tools/session_scripts/build_switch_release.bat`, from a clean, committed tree.
3. Run the shader tool on a game folder and start the release NRO with the `deko3d_glsl.bin` it made (emulator, then
   console).
4. `python tools/package_release_legomovie.py --version X --build app/out/switch-pgo-use`. It refuses a dirty tree,
   an NRO older than its sources, game shaders built in, any game file name, the base's old artwork, or a personal
   detail (home folders, e-mail addresses, home-network addresses) in any text or in the NRO's strings.

## Rules the project kept

- No game data, keys or firmware in the repository, a release or a log. The packager checks names and text.
- One heavy job at a time (a build, a code generation or an emulator run). Builds run at `-j2` on a 16 GB machine.
- Every difference the guard or a check reports is a real bug until proven otherwise. For a picture bug, find the
  exact draw on the working build first.
- Pixel-identical to the Xbox 360 by default. Anything that changes the picture is a key, off by default.
- Measured settings go into the code's defaults. Speed is measured on a console, never in the emulator.
