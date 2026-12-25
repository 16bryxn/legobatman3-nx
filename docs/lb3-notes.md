# legobatman3-nx: running notes

LEGO Batman 3: Beyond Gotham (Xbox 360, title 57520845) on the Switch. Cloned from legomovie-nx (the user's own port,
GPL-3.0; its history kept, 48c2371b) on 2026-12-24. docs/notes.md is LEGO Movie's record, kept as the worked example;
this file is LB3's. The same rules (docs/CONTINUING.md "Rules the project kept"); the reference ports' licences are
docs/provenance.md's.

## Layout

| Path | What |
|---|---|
| `D:\lb3bg\LEGO Batman 3 - Beyond Gotham` | the user's extracted disc (read only): Default.xex, GAME.DAT, GAME0-2.DAT (no .HDR), NxeArt, $SystemUpdate |
| `D:\lb3bg\legobatman3-nx` | this repository |
| `D:\lb3bg\work` | dumps and scratch (game data, never committed): image.bin, shader_dump, censuses |

## 2026-12-24: Phase 0

- Default.xex: 9,818,112 bytes; XEX2, retail AES, LZX (window 0x8000); XDK 2.0.21256 for every library, D3D9 and D3DX9
  as LEGO Movie's (so NCAA's / LEGO Movie's XDK signature matching applies); original PE name ProjectBlack.master.pe;
  image 0x1B90000 at 0x82000000 (LEGO Movie 0x1810000), entry 0x832DA568; imports xam 160 records, xboxkrnl 316
  (LEGO Movie 124 / 272); TLS 64 slots; default stack 64 KB. Image dumped with legomovie-nx's tools/phase0/xex_unpack.c
  (MZ ok).
- Imports (tools/phase0/import_census.py against this SDK): 244 by name, 199 implemented, 29 stubs, 12 variables, and
  the same 4 the census calls missing for LEGO Movie (DbgPrint, _snprintf, _vsnprintf, sprintf: answered elsewhere in
  the SDK). New stubs LEGO Movie did not import: the XHttp calls (online), Io* device calls, NtWriteFileGather,
  ObIsTitleObject, ObReferenceObject, RtlUpcaseUnicodeChar, the marketplace UIs: watch them at boot.
- Archives: no .HDR. TT info version -6 at the end of each .DAT: word 0 (high bit set) gives the offset as
  ((~word0) << 8) + 0x100, word 1 the size (GAME.DAT: 0x7F047E00 + 0x1E16DA = the file's size). Then the version, the
  file count (GAME 20,403, GAME0 404, GAME1 11,371, GAME2 19,484) and the 16-byte entries as in -5 (offset >> 8, stored
  size, size, packing in the low byte and the offset's low 8 bits in the high byte); packing 0 (stored) and 3 (DFLT)
  seen. tools/tt_dat_shaders.cpp reads it (no .HDR: the index from the .DAT; version -5 or -6).
- Shaders: the image holds 415 distinct containers (205 vertex and 397 pixel headers found).
- Shaders in the archives (tools/tt_dat_shaders.cpp built with MSYS2 clang64 `-O2 -std=c++20 -static`): 51,662 files,
  13,891 DFLT-packed, 0 failed; 86,032 containers (every one with the 4-byte size word, as LEGO Movie's), 11,400
  distinct (GAME 31,272, GAME0 0, GAME1 34,452, GAME2 20,308 found); with the image's 415: 11,814 distinct in
  D:\lb3bg\work\shader_dump (LEGO Movie: 7,637). No run capture yet.
- Space: LEGO Movie's game files, build trees, generated code and dumps deleted at the user's request (21 GB; D: 119 GB
  free); its repository, run 5 NRO and ELF, release, host tools kept.

## 2026-12-24 (night): M1 code generation and the renderer map

- Code generation pass 1: 7 unresolved tail branches to 3 targets in .pdata gaps (0x82B14B00, 0x82A81EA8,
  0x82CB9BD8), registered in app/config/renut_funcs.toml with their evidence; pass 2 clean (571 files, 46 s, memory peak
  58 %). 99,215 functions registered against 79,081 in .pdata.
- setjmp / longjmp found by shape (renut_config.toml): 0x83271140 (87 instructions), 0x83272DD0 (95).
- Renut's renderer map (tools/renut_hook_map_lb3.txt, tools/renut_device_data_lb3.txt, applied by
  tools/renut_hook_remap_lb3.py; a rerun changes nothing): 340 entries, 307 hooked (46 by XDK signature, 206 by the
  state table and a signature, 16 by the state table, 39 by hand), 33 unhooked (as LEGO Movie). LB3's D3D core is LEGO
  Movie's at +0x1B37F0, the device 0x6080 bytes with the same field offsets. 11 device data constants moved (each line
  says old -> new). Imports: GuestGetCurrentThreadId sub_832DE168 (the only `lwz r11,256(r13); lwz r3,332(r11); blr`),
  GameXMemFree sub_825C0400 (the only bl target after `lis r4,0xB180`, 26 sites). D3DQuery GetData sub_832EC378 and
  Issue sub_832EC0C8 (the li -275 sentinel at 0x832EC200 / 0x832EC2B4).
- Names: RENUT_GAME_NAME "LEGO Batman 3: Beyond Gotham", app/legobatman3_switch*.toml, the player's legobatman3.toml,
  sdmc:/switch/legobatman3-nx, an original icon (tools/switch/icon/make_icon_lb3.py: a night skyline, a moon, "LB3 NX").
- LEGO Movie's two hand natives (deflate block decoder, JPEG block) stay in banjo_hand_natives.h, inert (hand.txt is
  empty); to be matched to LB3's functions or dropped in the optimisation round.
- built_ptr_scan on the clean tree: 4 candidates (0x825FC220, 0x82886138, 0x828982A8, 0x82B5CDB8, callbacks built in
  code); pointer_fixpoint from an empty overrides list running.
- pointer_fixpoint: pass 1 41,501 gaps, 181 candidates, 177 accepted (overrides.toml [functions]); pass 2 at the
  fixpoint; built_ptr_scan then 0 candidates (99,380 functions registered).

## 2026-12-24 (morning): first boot on PC, the sky hole

- Build: a fresh build folder reruns code generation and post_codegen (ninja has no log entry); building
  `--target renut_codegen` first (tools/session_scripts/run_build_pc_codegen.bat) runs them once, then the full build
  does not. The XenosRecomp DXC binaries are git-ignored: copied from legomovie-nx.
- PC runs: boot, attract intro, title, menus, New Game / Load Game, save slots, story cutscenes and the first level
  (sewers: Batman / Robin, water reflections, smashing, studs, Bat-Mite, character swap) play right; verify self-checks
  0 differences; no unregistered functions. Recording (banjo_record_*) and the live pad (input_live_file, with a dummy
  input_script so the scripted pad is connected) drive the runs.
- 5 fps at the title was the laptop's display: with it off (idle past the 900 s timeout) vsync presents are throttled.
  PC runs use `--renut_vsync=false --frame_cap=30`. Not a port bug.
- RenderDoc 1.46 (D:\lb3bg\tools\RenderDoc_1.46_64): its Vulkan layer is not registered system-wide; run_pc_rdc.ps1
  sets VK_ADD_IMPLICIT_LAYER_PATH / VK_LAYER_PATH / VK_INSTANCE_LAYERS for the game only and clears them before
  qrenderdoc (else it never connects). Replay needs the game stopped (device memory). On-demand captures:
  RDC_TRIGGER_FILE (tools/rdc_trigger.py).
- Black notched square in the opening space cutscene: the skydome (22,032 indices, 3,959 vertices) is open by design
  (7,344 triangles; closed would be ~7,914), cut where a foreground hull always covers it; pass 0 leaves depth at the
  cleared 1.0 there. The depth resolve (depth_resolve.hlsli EncodeUnorm24) gave 0 for 1.0: 16777215.0 + 0.5 rounds
  to even, 16777216, and the `<< 8` wrapped the word to 0. The game's copy and our restore then put depth 0 there and
  every later draw failed. Fixed by clamping to 0xFFFFFF (the CPU twin in draw.cpp too). Not clipping: z/w <= 0.99999
  on the skydome, and ilomilo_renut_clip_disable changed nothing (the game never sets clip_disable). tools/rdc_cover.py,
  rdc_meshcheck.py, rdc_pick_lb3.py, rdc_farclip.py, rdc_list.py found it. The same shader is in legomovie-nx.
  Finding held for LEGO Movie: legomovie-nx v0.1.0 has the same unclamped EncodeUnorm24 (and the draw.cpp twin). Not
  changed there on purpose (the user's call). It could go into a legomovie-nx update: any pixel left at the cleared
  depth 1.0 when a resolve and restore run would come back at depth 0. LEGO Movie shows no known fault from it.
- A freeze on the intro's yellow-gate shot was seen once, under RenderDoc only (game at 30 fps, static picture, audio
  on); not seen in normal runs; watched.

## 2026-12-24 (morning): the Switch training build, run 1

- Shaders (tools/switch_shaders.ps1, via tools/session_scripts/run_switch_shaders.bat): 11,814 translated, 11,814
  compiled by uam, 0 failed; deko3d_glsl.bin 22.5 MB, SPIR-V cache 21.6 MB; memory peak 62.6 %.
- PGO training build (build_switch_pgo_gen.bat: generate, LTO, in place, -j2): 1,349 steps, app/out/switch-pgo-gen,
  NRO 184 MB; memory peak 72.7 % (LTO link). The Switch cross build has no generator target: no codegen rerun.
- Ryujinx (patched Ryubing; the emulator SD's game_root a junction to the game): with logs and no profiler, boots
  through the attract intro to the title (Press START), 2 errors (update:\, as on PC), pgo streams written every 2
  min. With banjo_cpu_profiler = true it takes no samples and the game stalls (21 s in, or before the first frame
  with the 1 s stall watch too): the emulator's thread context calls; legomovie-nx's console run 2 profiled with the
  same code. The package carries legobatman3_no_profiler.toml as the fallback.
- Prebuilt DKSH cache (tools/session_scripts/run_variant_cache.bat: --generic --shipped-only, the emulator's
  pipeline list (613 pipelines) and log): 11,462 variants, 84 MB, 0 failed, 6 minutes; the .idx checked. Ryujinx:
  read in 18 ms; draws that waited for a compile 73 against 317 without it (240 s runs).
- Run 1 handover: D:\lb3bg\builds\run1_SD (switch\legobatman3-nx: the training NRO, the training toml with the
  profiler, the DKSH cache and .idx, game_root with the game files, moved there; the old game folder path is a
  junction to it), STEPS.txt, the fallback toml; the training ELF in builds\run1_elf. Package record:
  builds\2026-12-24_0656_pgo_training_run1 (commit 5436ed62).
- After the run: python tools/pgo_merge.py <the pgo folder> pgo-inplace --gen-build app/out/switch-pgo-gen/renut
  (pgo-inplace/ does not exist yet: nothing to move aside), then build_switch_pgo_use.bat; the CPU profile named
  with tools/switch-cpu-profile.py against builds\run1_elf.

## 2026-12-24 (afternoon): console run 1, and round 2

- Console run 1 (the user, D:\lb3bg\console_runs\run1; 1428 MHz CPU, 1600 MHz RAM; forwarder with three cores, process
  cores 0x7, no system core, so no command stage): the boot at 30 then 20 fps in the opening cutscene, ~30 at the
  title, gameplay 20 +-5, hitches entering new parts of the map; a whole level played; picture perfect. The user then
  gave the forwarder four cores for run 2 (LEGO Movie's console runs had cores 0xF, the stage on core 3).
- Profile (tools/switch-cpu-profile.py against builds/run1_elf; DEVKITPRO's aarch64-none-elf-nm on PATH): flat game
  code (no guest function over 2.1 % of the main thread); main ~75 % busy, Main XThread ~70 %, renut render ~45 %,
  the audio XThread ~25 %, ring cleaner ~16 %, uam compile ~20 %: about 2.6 cores of 3.
- Hitches: 80 draws waited for a run-time variant compile, 17.4 s in all (217 ms each; the watchdog's hitch median
  199 ms); the 4 stalls of 1.4-2.0 s were the render thread in Deko3DDevice::compile or the cache's read.
  Cache 2 (tools/session_scripts/run_variant_cache2.bat): the console's pipeline list (5418 records) merged with the
  emulator's (12 new) = 5430, --runtime-log of the console's renut log and deko3d.log and the emulator's log: 14,629
  variants, 96 MB, 0 failed, .idx checked.
- Render thread: renut::gpu::detail::CompleteMemExportsLocked 14.4 % of it, 93,075 of its 96,615 samples on one code
  line, the load of CompleteLevelReadbacksLocked's texel loop (inlined) from the UNCACHED level readback buffer: the
  game's exposure pyramid (80x45, 40x22, 20x11) read back ~260 times a second. Fixed: the level readback buffer
  HOST_CACHED (legobatman3_readback_cached, default true), each entry's rows dropped from the caches by map(range) on
  deko3d before they are read (banjo-nx's memexport readback had the same fix, plume_deko3d.cpp).
- Hand natives bound (hand.txt; they were inert, hand.txt empty): Direct3D's float-constant writers sub_832F1C60
  (vertex, +120, mask +0) and sub_832F1D38 (pixel, +376, mask +8), title update 3's form (no save, ctr); the state
  flush writers sub_8330BAE0 (register words, frame 144) and sub_8330BE78 (constant blocks, padding, frame 176); each
  matched instruction by instruction to the natives' descriptions.
- Machine copies (the lists were empty): from pgo-inplace (run 1's counts) switch_hot_bulk.py --pgo --merge (twice):
  221 bulk copies; hot_layout.py --make-list-pgo: 8442 functions; pgo_hot_edges.py: 5490 edges to 144 leaves. Then
  post_codegen in full (tools/session_scripts/run_post_codegen.bat).
- Not done: the audio XThread's hottest function sub_832A1420 (4.8 % of it) is a large XAudio2-side DSP routine, not
  banjo-nx's filter; LM's deflate / JPEG natives have no hot LB3 counterpart in run 1's profile.
- PC build (guard forms): 310 steps, exit 0, peak 75.8 %. guard1 (900 s, menus; the scripted route lost its way in
  the slowed menus) and guard2 (1500 s, driven by hand: Load Game, slot 1, the opening cutscene, the sewers level
  played ~16 min): 220 of 221 copies reached, 503 M calls compared; 6 differences, each a volatile register at the
  return with memory equal: sub_826B65C8 r0 (its memset member's REX_DEAD_REC), sub_82B00C70 r4, sub_826B70E8 r4,
  sub_8262EFC8 r4 (its member sub_826B70E8's), sub_829D1DB0 r6, sub_8258F2E0 r6. reg_liveness.json's LiveOut keeps
  each of those registers live, so not proven dead: all 6 kept out ("# out:" lines in localized_bulk.txt; 215 copies).
  Every [verify] self-check 0 differences; errors only the two ResolvePath(update:\). The constant writers' native
  sits in the copies of their callers (n_82633A20, n_8267E060, n_82692700, ...), compared with them; the two state
  flush natives are in no copy yet (their callers are not copies). Picture in both runs as before (captures).
- post_codegen again with the 215-copy list, then training build 2 (tools/session_scripts/build_switch_pgo_gen.bat).
- Training build 2 (app/out/switch-pgo-gen, generate, LTO, in place): exit 0, peak 82.4 %; NRO 203,687,472 bytes (md5
  bbca38a97a7a); 215 copies in place; the "rex_ctx_reg used for multiple global register variables" LTO notes as in
  legomovie-nx's training build 2; fixed_ctx_check: 100,216 game functions, 0 change x27, 0 host calls without
  RexGuestCall. ELF in builds/run2_elf.
- emu_gen2 (Ryujinx, 420 s, profiler off): title reached, the constant writers' native ON, only the two
  ResolvePath(update:\) errors, pgo stream written (deleted: not for the merge); cache 2: 0 draws waited for a
  compile (73 with cache 1 in emu_cache1).
- builds/run2_SD (changed files only): legobatman3-nx.nro, deko3d_shaders.bin + .idx, STEPS.txt. Run 1's toml (profiler
  on) stays on the SD.

## 2026-12-25: console run 2 (training build 2, 4 cores), and the PGO-use build (run 3)

- Run 2 (1428 MHz CPU, 1600 MHz RAM, handheld; ~26 min): the log has "process cores 0xF, system core 3 (game threads
  on 0x7)" and the deko3d command stage on core 3 at priority 0x2E. From the log's 10-second lines: run 1 175 windows,
  mean 22.1 fps (31 at 28+, 31 at 24-28, 67 at 18-24, 46 under 18); run 2 158 windows, mean 26.6 fps (61 / 68 / 27 / 2).
  Render thread busy 29.2 -> 17.9 ms a frame on average; GPU ~26.5 ms a frame (460.8 MHz, the app's own apm setting;
  the heaviest windows 28-35 ms).
- Shader stalls: 27 draws waited for a compile, 6.0 s in all (80 and 17.4 s in run 1); DKSH cache 2855 hits, 610
  compiled on the console. Run 2's pipeline list: 7320 records, 1900 new (merged 7330 with run 1's and the emulator's).
- Profile (builds/run2_elf): renut render now waits 57 % of its samples, almost all in Run()'s wait for ring work
  (starved: the game threads are the limit); CompleteMemExportsLocked 14.4 % -> 1.3 % (the cached readback); the hottest
  render line is FastDrawLocked (12.3 %). Main XThread ~80 % busy (flat: no function over 2.7 %), main ~66 %
  (sub_826DCB08 6.8 %, sub_8267E060 6.0 %: in-place copies whose symbol now holds their inlined members). renut stage
  (core 3) 83.5 % in svcSleepThread from the record worker's nanosleep poll: real work ~12 %.
- PGO: pgo-inplace (run 1's counts, for the old code) moved to pgo-inplace.run1; run 2's one stream merged into
  pgo-inplace (718 .gcda). Cache 3 (tools/session_scripts/run_variant_cache3.bat): the merged list and every console
  and emulator log.
- The PGO-use build (app/out/switch-pgo-use, built 05:41; 0 profile mismatches; fixed_ctx_check 101,196 functions, 0
  change x27) hung in Ryujinx on the loading screen after the attract intro (at 30 fps, the bat logo turning): 7 of 9
  runs without a diagnostic. The training build reached the title in 3 of 3. Not the emulator's per-switch thread-name
  warnings (same with warn logs off), not kernel_wait_fast (2 of 3 hung with it off).
- Found with banjo_stall_watch_quiet_seconds = 20 (and banjo_stall_watch_seconds = 60, so no dump in the boot; the
  dump works in Ryujinx): every worker of the job pool (XT@825A38B0) blocked on its job semaphores, the last release
  of 0xf80000b0 after one worker's wait began; the waiting thread XT@825A38B0#1FA in sub_825FB2A8's loop (Sleep via
  sub_832DAEC0), which the wait census showed polling a semaphore ~890 times a second (wait at 825FBB7C, its own
  release at 825FBC6C). The semaphore's condition-variable path (thread_semaphore_address_wait false, the default)
  does not hand a released unit to the thread it wakes: the poller took each unit back before the woken worker got
  the mutex, so the job never ran. The 360's kernel gives a released unit to a blocked waiter.
- Fix: thread_semaphore_address_wait = true in app/legobatman3_switch_defaults.toml (the address-wait semaphore,
  grants; thread_semaphore_fast's word is then not used for semaphores). Ryujinx: 3 of 3 to the title. Rebuilt
  (only the built-in config changed; the PGO profile unchanged).
- LEGO Movie (held, not applied: the user, 2026-12-25 "dont touch lego movie"): legomovie-nx has the same default; its
  run 4's launch stuck on a loading screen may be this.
- Final build again (07:41, 5 steps: the built-in config; 0 profile mismatches; fixed_ctx_check 0 / 0): Ryujinx 2 of
  2 to the title, errors only the two ResolvePath(update:\). builds/run3_SD: the NRO (md5 a309d8c47be9), cache 3, the
  console's toml with the CPU profiler off, STEPS.txt; the ELF in builds/run3_elf.

## 2026-12-25: release 0.1.0

- The user played run 3 ("this one was a success, more than lego movie") and asked for the release as legomovie-nx's.
- The release NRO: tools/renut_release_shaders.py --empty-table, then tools/session_scripts/build_switch_release.bat
  (app/out/switch-pgo-use: PGO use, LTO, in place, BANJO_RENUT_RELEASE_SHADERS=ON; 6 steps, the shader table and the
  link; memory peak 84.4 %). NRO 113,653,296 bytes; fixed_ctx_check 101,196 functions, 0 change x27; the built-in
  config has thread_semaphore_address_wait = true. ELF in builds/release_elf.
- The player's shader tool (tools/lb3_switch_shaders.py, tools/shader_tool/): legomovie-nx's with LB3's archives
  (GAME to GAME2 .DAT, no .HDR), Default.xex (9,818,112 bytes, SHA-1 a21d45c0...) and names. Run from the packaged
  shader_tool on the game folder: DXC downloaded and checked, 11,814 containers (415 in Default.xex), done in 2,838 s
  on the laptop; deko3d_glsl.bin 23.5 MB. Its version 1 package is byte-identical to the build's
  (app/out/renut_switch/deko3d_glsl.bin, md5 d8887aa6) and its shader table equal to the build's (only the #embed
  path differs).
- Ryujinx with the release NRO and only that deko3d_glsl.bin (no DKSH cache, no pipeline list, no cache folder):
  "Shader table: 11814 shaders from the installed package, 0 of this build's own", the title (Press START) at 30 fps,
  errors only the two ResolvePath(update:\). The emulator SD's files put back after.
- tools/package_release_lb3.py: every check passed (the upstream copyright e-mail headers listed, as legomovie-nx's).
  The git history checked before publishing: no personal path or address, no game file; the only .gcda in it are the
  base's (Beautiful Katamari's profile, as published upstream and in legomovie-nx).
