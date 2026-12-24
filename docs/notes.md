# legomovie-nx: running notes

The running record of the LEGO Movie Videogame (Xbox 360) port to the Switch, newest at the bottom. Dates are written out.
Findings (bugs: symptom, proof, fix, commit) are in `findings.md`; the measured starting point is `00-feasibility.md`;
the plan is `01-plan.md`; where copied files came from is `provenance.md`.

## Ground rules (the user's, 2026-12-22)

- Base: the ReXGlue + Renut + deko3d base NCAA 14 used; the existing toolchain and devkitPro (`C:\devkitPro`).
- Read only: `D:\ncaa14` and `D:\madden17` (never modified; copy with a note). References cloned read only into
  `D:\legomovie\ref`: the LEGO Star Wars and LOTR ports (CC BY-NC-SA 4.0) and LEGO Batman (no licence) are learned
  from, never copied; recomp-playbook (MIT) tools may be adapted with credit.
- The laptop is shared with the Madden 17 session (`D:\madden17`): before any heavy job (code generation,
  post_codegen, builds, the emulator, large scans) check that no ninja / clang / gcc / post_codegen.py / Ryujinx runs;
  wait if one does. 16 GB of RAM.
- Disk budget 150 GB for `D:\legomovie`. Commit after every verified step and at least hourly.
- Every verify difference is a real bug until proven otherwise. For a picture bug, find the exact draw on the working
  build first. Emulator runs only prove "nothing broke"; speed is measured on the user's console. Measured settings go
  into code defaults, not only a settings file (the LOTR lesson). Never touch the console without asking.
- Ask the user only for installs or anything risky.
- **Public release (the user, 2026-12-22): this port will be released publicly, as ncaa14-nx was.** What that
  means from the first commit:
  - No game data anywhere in the repository, its history, the release package or the issue tracker: no files from
    the disc, no dumped image, no extracted or translated shaders, no movie frames or audio, no screenshots of game
    art in the docs. The player supplies their own disc; the release checks their `default.xex` (SHA-1 above).
  - Shaders are made on the player's PC from their own files (the player's shader tool, as NCAA's), never shipped.
  - No game art in the package: the icon and any artwork are original or made from the player's own files on their
    side (NCAA's icon approach), not the game's logo or art.
  - Licences: the base is GPL-3.0, so the source is published with each release; libmspack (LZX, LGPL-2.1) and every
    third-party piece listed in THIRD_PARTY_NOTICES. Nothing from the LEGO Star Wars / LOTR (CC BY-NC-SA) or LEGO
    Batman (no licence) ports, not even small pieces; recomp-playbook (MIT) adaptations credited in `provenance.md`.
  - No personal details in commits, docs or the package (names, e-mails other than the noreply one, home paths, LAN
    addresses); `out/` and local paths stay out of the repository. The release script's checks (ncaa14-nx's
    `package_release_ncaa14.py`) refuse a package that has any of these.
  - Commits are written to be read by the public: what changed and why, no session chatter.

## Layout

| Path | What |
|---|---|
| `D:\legomovie\game` | the user's game files (moved here 2026-12-22; never committed) |
| `D:\legomovie\legomovie-nx` | this repository |
| `D:\legomovie\legomovie-nx\out` | everything generated (git-ignored): `out/phase0` image dumps and lists, `out/tools` host tools |
| `D:\legomovie\ref` | read-only references (marked read-only with `attrib +R`) |

## 2026-12-22: Step 1, the game files

- Found one game folder in `D:\legomovie`: `LEGO Movie, The - Videogame` (159 files, 5.5 GB; `game` and `ref` were
  empty).
- Confirmed from `Default.xex` itself, not the folder name: XEX2 execution info title ID **57520841** (Warner Bros.
  Interactive, "WR"), media ID 777F972C, version 0.0.0.2, disc 1/1; the XDBF title resource inside the decrypted image
  (resource `57520841` at 0x83766480, XTHD title ID 57520841, English string 0x8000) names it **"The LEGO® Movie"**;
  the PE name is `legoemmet.master.pe`. Tools: `tools/xex_info.py`, `tools/phase0/xex_unpack.c`,
  `tools/phase0/xdbf_title.py`.
- Moved the folder's contents into `D:\legomovie\game` (same drive: a rename; the empty source folder removed).
  After the move: 159 files, 5.5 GB.
- **Default.xex** (8,765,440 bytes):
  - SHA-1 `e393245b08dc543d826e95d96578aa4e627800cc`
  - SHA-256 `5291ccded0a69ec6f0d710f86012a40dab7a7cc2d1a2ca31a134af7531171609`
- The disc also has `$SystemUpdate` (the dashboard update, extracted: not game data; Madden finding 2: shader scans
  must skip it), `NxeArt`, `__DISC__`.

## 2026-12-22: Phase 0 (measurements; results in 00-feasibility.md)

- References cloned into `ref` (HEADs): lswtcs-nx 189a706 (2026-12-19), lego-lord-of-the-rings-nx e6372b5a
  (2026-12-19), legobatman-recomp 1f08fa2 (2026-11-18), recomp-playbook a390cec (2026-12-18); and, history only
  (`--filter=blob:none --no-checkout`), renut_nx_ultimate_base 5c5e409 (2026-12-21) to read what the base gained after
  NCAA's snapshot 5b725ac4 (58 commits, ports 591-987).
- Image dumped without a code generation run: `out/tools/xex_unpack.exe` (LZX window 0x8000, image 0x1810000).
- Censuses: imports against ncaa14-nx's SDK, the code (jump tables, handler words, uncovered .text), the archives
  (TT DAT version -5, DFLT), movies, XMA, shaders. NCAA 14's own default.xex measured the same way for comparison
  (read only; outputs in `out/phase0`).
- Two background reading agents digested the LEGO references and the NCAA / Madden findings; their key citations
  were checked against the files (Batman's constant-only fetch note, LOTR's DAT description).
- Shader census (`tools/phase0/shader_census.py`, pure-Python DFLT inflate; a first run over models as well was
  stopped as too slow and redone in two parts): every `.360_shaders` file in full, then every 25th model.
  7,607 distinct containers (927 vertex, 6,680 pixel): 393 in the image, 7,214 more in the 1,378 `.360_shaders`
  files (82,376 containers, every one with the 4-byte microcode-size word after its header), none in the 56 sampled
  models. Lists: `out/phase0/shader_names_shaderfiles.txt`.
- Phase 0 written up: `00-feasibility.md` (verdict: feasible, no blocker) and `01-plan.md` (milestones M1-M7,
  3-5 weeks of working sessions). Paused here before code generation, as the user asked; the base commit
  (NCAA's 5b725ac4 or the base's HEAD 5c5e409, recommended) is the user's decision.
- The user, 2026-12-22: the base is the current HEAD, not NCAA's snapshot; still no build. Imported as the root
  commit 9239446f (renut_nx_ultimate_base 5c5e409, root tree 4ba1743d, 25,101 files, files only, fetched by full
  hash). The three earlier commits were re-applied on top (the repository was not yet published): collisions
  `tools/xex_info.py` (the base's = NCAA's apart from line endings; the label fix re-applied), `tools/renut_shader_dump.py`
  (the base's, newer, plus NCAA's stock-Python fallback), `.gitignore` (the base's plus TT types). All files LF, as the
  base. Next, when the user says go: the base's `docs/building.md` for its toolchain against the one installed, then M1.
- The user, 2026-12-22: the port will be publicly released like ncaa14-nx; do not build yet. Recorded under the
  ground rules above (no game data, shaders made by the player, no game art, GPL source, no personal details).

## 2026-12-22 (night): M1 step 1, Katamari's game layer out

The user: "continue and build". The base as checked in builds Beautiful Katamari; its game-specific pieces out first
(the base's `docs/porting-a-360-game-prompt.md` step 1; ncaa14-nx's commit a24f9c3b as the template):

- Emptied (header comment kept): `app/config/hot_edges.txt`, `hot_functions.txt`, `renut_funcs.toml`,
  `app/indirect_promotions.txt`, `indirect_no_cache.txt`, `app/overrides.toml` (Katamari's functions, switch tables,
  indirect calls), `app/src/cpu/hot/{hand,localized,localized_bulk,prefetch_ahead,prefetch_ab,silent_stores}.txt`,
  `banjo_hot_opt.inc` (267 GCC optimise attributes on Katamari roots).
- `app/renut_config.toml`: the base's game-neutral codegen keys kept; the register diet keys (non_volatile_as_local,
  elide_lr_stores, non_argument_as_local) OFF until audited on LEGO's code; Katamari's 6,379-address keep list gone;
  **setjmp 0x831832C0, longjmp 0x83182FA0** found by shape (`tools/phase0/setjmp_shape.py`, which finds NCAA's known
  pair with the same lengths, 87 / 95 instructions).
- Removed: `katamari_stage_diag.cpp`, `katamari_wmv_ffmpeg.cpp` (Katamari addresses) and their calls.
- `KATAMARI_RENUT_HOOKS` default OFF (Renut's D3D hooks at Katamari's addresses would replace whatever LEGO function
  sits there); `RENUT_KATAMARI_SDK_NATIVES` OFF (Katamari's XDK 2.0.5632 addresses).
- `resource.cpp`: `kGameNoLargePagesVa` / `kHiZOwnerVa` (Katamari data words the renderer reads and writes) set to 0
  = not found yet, every use guarded (no HiZ claim without an owner word).
- `RENUT_GAME_NAME` "The LEGO Movie Videogame". `app/assets` is a junction to `D:\legomovie\game` (no copy).
- Scripts: `cfg_host.bat` / `build_host.bat` named another machine's folders (ncaa14-nx's repo-relative form taken);
  `build_pc.bat` / `build_host.bat` take `JOBS` (default 2; the base had -j 14); new `tools/build_generator.bat`
  (the SDK's win-amd64 preset, target rexglue).
- Left for M5 (Switch only): Katamari's tomls and built-in config, `dist/switch/katamari-nx`, the icon, `pgo/`,
  `app/config/hot_data.txt` (Switch link order: 4 Katamari symbols).
- Before the first run: every strong `sub_8xxxxxxx` definition outside `app/generated` listed from the objects
  (llvm-nm) and checked: none may sit at a LEGO address by accident.

## 2026-12-22 (night): M1 code generation

- Generator built: `tools/build_generator.bat` (794 steps, -j 2) -> `sdk/out/win-amd64/Release/rexglue.exe`.
- Code generation pass 1 failed validation with 4 unresolved branches to 3 targets in .pdata gaps (0x829302C0,
  0x824F3560, 0x82E5D9A0: tail-branched pieces with no .pdata entry); registered in `app/config/renut_funcs.toml`
  with their evidence. Pass 2: **clean, 499 files, 40 s, memory peak 55 %** (81,658 functions registered against
  64,856 in .pdata; the image dump `out/renut_image.bin` 25.2 MB).
- `tools/built_ptr_scan.py`: 6 code addresses built in code (lis + addi) at no function start, all in .pdata gaps and
  passed on as arguments (callbacks: two one-instruction `b` stubs, three thunks after a bctr, one function right after
  a .pdata function's end); registered in `app/overrides.toml` with their evidence.
- `tools/pointer_fixpoint.py` (code pointers in data that land in gaps, to a fixpoint) running.
- `tools/pointer_fixpoint.py` (2026-12-22): pass 1: 34,895 gaps, 186 candidates, **181 accepted** (code pointers in
  data or built in code, each checked on a scratch listing), rejected 5 (no code 1, a fragment reading an undefined
  register 1, extends beyond its gap 3: kept in mind if a run stops on "unregistered function"); pass 2: no new
  candidates, fixpoint. It found and checked built_ptr_scan's six callbacks too, so the hand entries were dropped.
  Memory peak 67 %. Two false starts on the way: the tool appends without checking keys already in overrides.toml
  (hand entries, then its own first run's entries on a rerun over the older tree) and the manifest refused the
  duplicates; fixed by starting from an empty list (one run adds everything once, then regenerates).
- `tools/interior_ptr_scan.py` defaults to Madden's .text range (82500000:843D4C10): run with `--text
  82330000:83228B8C`. 42,183 data words reach .text addresses no function starts at (expected: 9,922 functions with
  C++ exception tables, which name try blocks and unwind points inside functions); the 5 "table" hits are groups of
  three addresses inside one function (82FDABB0, 831340D8, 83183730) after an `or r8,r8,r8`: structured-exception
  scope records (begin, end, handler), reached only by the exception dispatcher. Not registered; a lead if a run stops
  in one of them.
- `tools/post_codegen.py` in full, under `tools/mem_watchdog.ps1` (log `out/post_codegen_mem.log`). First run stopped
  at step #70 (findings M1-1, the lr_preserve merge); after the fix, codegen again (40 s, peak 58.8 %) and post_codegen
  in full: all 115 steps, exit 0, peak 76.2 %. lr_preserve's indirect assumption did not hold (44,552 pointer- or
  hook-reached functions write ctx.lr from a register: expected with `elide_lr_stores = false`), so it took the proof
  without it and rewrote 0 sites (the safe outcome).
- Calling-convention censuses on the processed tree: `cc_entry_census.py`: 50,933 pointer-reached functions, those
  reading v0 or v32-v63 on entry: **none** (on entry they read v127/v126/v125/v96, non-volatile saves, and v4/v11/v12,
  arguments). `cc_exit_census.py`: 32,636 indirect call sites, **0** with an EXIT_DEAD register read after the call.
  Logs `out/cc_entry.log`, `out/cc_exit.log`.

### M1 PC build (2026-12-22, overnight)

- `tools/build_pc.bat` (JOBS 2) via `out/run_build_pc.bat` under mem_watchdog. Attempts:
  1. RENUT OFF: the build re-ran codegen + post_codegen by itself (the app's codegen step depends on the post-codegen
     tools, and lr_preserve.py had changed; post_codegen's result was identical, 515 of 515 files unchanged), then
     stopped at the EDRAM shaders: no glslangValidator. `tools/build_glslang.bat` (one-time, documented) built it.
  2. RENUT OFF: every object compiled, the link failed (findings M1-2): build_pc now defaults to RENUT ON, as
     ncaa14-nx and madden17-nx built.
  3. RENUT ON: XenosRecomp needs DXC's binaries (git-ignored): Microsoft's signed release v1.10.2611, the zip
     ncaa14-nx fetched, extracted into `D:\legomovie\ref\dxc_2026_11_26` and copied in (hashes equal to ncaa14-nx's;
     docs/provenance.md).
  4. Stopped at Renut's shader dump rule (a Renut checkout's tools/dump_shaders.py). Made the dump folder with the
     base's `tools/renut_shader_dump.py --image out/renut_image.bin --out out/renut_shader_dump`: 393 distinct
     containers (170 vs, 223 ps), git-ignored game data. The DAT's 7,214 `.360_shaders` containers are not in it yet:
     M2 checks first whether Renut's lookup name includes TT's 4-byte microcode-size word (find a real draw first);
     run-time captures (`shader_capture/`, `--dumps`) cover what the cache lacks.
- Renut's two imports at Katamari addresses (ncaa14-nx's link fix, met here before the link): `GuestGetCurrentThreadId`
  sub_824C1C10 -> **sub_83131568** (the only function that is exactly `lwz r11,256(r13); lwz r3,332(r11); blr`; 12
  sites) and `GameXMemFree` sub_824CAB98 -> **sub_8259F918** (the only target of a `bl` after `lis r4,0xB180`, 26
  sites; null check on r3, then the attribute bytes of r4). Both used only by the D3D hooks, off in M1.
  5. RENUT ON, with the dump and the two imports: **renut.exe links** (2026-12-22 07:16, 145 MB; memory peak 57.9 %).
     The translator rejected one of the 393 shaders for Vulkan: DXC `partial explicit stage input location assignment
     via vk::location(X) unsupported`, after `renut_vertex_input_without_location: POSITION5/6/7` (likely
     vs_A7EE0D4AFDAE951F, not proven; not seen in ncaa14-nx or madden17-nx): an M2 item (findings M1-3).
- M1 exit checks on the linked build: `built_ptr_scan` 0 candidates (81,824 functions registered, 64,856 .pdata);
  `hook_bypass_check` 362 hooked addresses, 0 bypassed; `direct_calls --check` 236,495 direct calls, 0 still
  convertible; `tools/strong_sub_check.py` 0 strong `sub_8XXXXXXX` definitions in 1,065 non-generated objects (llvm-nm
  reads them: the generated objects show `__imp__sub_X` T and `sub_X` W, so a strong hand definition would show as T).
  No non-generated object references a `sub_8` symbol at all: the code using Renut's two imports compiles only with
  the game hooks on. **M1 done.**
- Before the first run (M2): base sources still name Katamari *data* addresses as constants (a census of non-comment
  0x82/0x83 literals): Renut's D3D hooks (`d3d_native_state.cpp` state tables 82AD8E48 / 82AD9308, format table
  820FA9D0, `device.cpp` 82AD93F8 / 82000750 / 820FC1F8, `draw.cpp` 820FAEB4, `photo_capture.cpp` 82E19AC8) and
  Katamari features (`cvar_menu.cpp` 82E1045C..8C, `env_map_pool.cpp` 82E1B754, `StopNSwap.cpp` 82E1B280,
  `mnk_controls.cpp` 82E0B14C, `thread_slots.cpp` 82E0BAD0, `townsfolk.cpp` 821BD980, `hooks.cpp` 82148098 /
  821480AC, `widescreen.cpp` 11). Each must be shown not to run in LEGO (or zeroed / gated) before a run.
- Pre-run audit (static, 2026-12-22 morning): of the files naming Katamari addresses, the ones with strong hooks
  (`env_map_pool`, `thread_slots`, `townsfolk`, `cvar_menu`, `hooks.cpp`, `StopNSwap`, `frameHooks`, `banjo_me_hooks`,
  `banjo_d3d_hooks`, `banjo_reverb_native`'s named hook on `rex_princeton_digital__stereo_room_t_float___process`) are
  not compiled. Compiled ones: `mnk_controls` (its constant is in a mid-asm hook body; no mid-asm hooks are configured,
  `config/renut_hooks.toml` is empty), `widescreen` / `photo_capture` / `device` / `draw` / `d3d_native_state` (Renut
  hook handlers: with `KATAMARI_RENUT_HOOKS` 0, `BANJO_RENUT_HOOK_RAW` compiles an unused static function and overrides
  nothing), `banjo_forms_selfcheck` (synthetic addresses into pure functions), `banjo_hand_natives.h` (hot natives,
  none linked over a guest function). `tools/strong_sub_check.py` now also lists every strong definition of *any*
  symbol the generated objects define weak (named functions too): 81,635 weak generated symbols, **0 overridden**.
- The first run needs `banjo_renderer = "emulated"` (PC): any other value latches Renut's renderer active
  (`banjo_renut_select.cpp`), which with its D3D hooks off leaves the game's command stream with no consumer (the SDK's
  GPU plugin is loaded only when Renut is inactive, `renut_app.h`). NCAA's first boots were on the emulated GPU too.

### First PC boots (2026-12-22 07:20-07:35, `tools/run_pc.ps1`, logs and captures in `out/pc_runs/<name>`, git-ignored)

- boot1_emulated (`--banjo_renderer=emulated`): the main thread faulted 0.3 s in reading the guard page above its
  stack (findings M2-1, fixed in the SDK's XThread::Execute).
- boot2_emulated: no crash in 120 s, the game opens GAME.HDR / GAME0 / GAME1 (it probes update:\PATCH.* and GAME2.*,
  absent, as expected), audio runs; but `VdInitializeRingBuffer: no GPU emulation loaded`: Renut off does not load the
  SDK's GPU plugin by itself. The emulated GPU is `--banjo_renderer=emulated --gpu_plugin=xenos` (both).
- boot3_xenos (both keys, window shown): black for 15-75 s, then the intro movie (90 s and 105 s captures) and its
  closing lens flare. The black stretch had no file reads and no XMA kicks for 70 s (07:28:06-07:29:16).
- boot4_xenos (the same, run again): the same point 16 s in instead of 82 s, every 10 s capture different, and the
  **title screen** ("Press START button", the game's logo) from about 80 s to the end at 120 s. So boot3's stretch was
  first-run warm-up (the emulated GPU's shader / pipeline caches and a cold disk cache), not a wait in the game.
  The title screen's right panel shows a dark frame with the lens flare: whether that is right needs a reference
  (the console, with the user's OK) before it counts as a bug or not.
- 2 errors per run, both `ResolvePath(update:\)` (no title update mounted; the game falls back to d:\).

## Renut's hooks at LEGO's addresses (2026-12-22, M2)

Method (scratch tools in `out/renut_map/tools`, git-ignored: they read the game's image): ncaa14-nx's tree (NCAA
Football 14, XDK 2.0.21250, D3D LTCG, its hooks run in its builds) gave a struct-masked signature table of its 307
bound hooks (`tools/xdk_sigmatch.py hooks`, field offsets kept, address building masked; `out/renut_map/
xdk_2.0.21250_ncaa_sigs.json`, not committed). On LEGO (`find`): **253 found, each exactly once**, 54 not. The two
games' InitializeApiState tables (NCAA 0x83E46C20 / 0x83E470E0, LEGO 0x8346B118 / 0x8346B5D8, from LEGO's
InitializeApiState 831507B8's loops) pair 101 render and 20 sampler records with every default equal: they agree with
the signature on all 206 state hooks both place (0 conflicts) and place 16 more (the float states). Katamari's 5632,
Poker Smash's 6534 and N+'s 6274 tables gave three leads, two wrong (831301C0 is a XamEnumerate wrapper; 82F584B8 a
folded game getter); `tools/d3d_align.py` against NCAA's LTCG library aligned nothing useful (different order).

Read by hand (LEGO's image, the evidence on each line of `tools/renut_hook_map_legomovie.txt`): the device init
83151408 follows NCAA's 824A3038 call by call (SetRingBufferParameters 831482F8, XenonGpu_Initialize 83151688,
InitializePresentationParameters 83151188, InitializeApiState 831507B8, GameXMemFree 8259F918 as M1's remap found,
KickOff 83147F78), CreateDevice 83137B40 (allocates 0x6080), Swap 8313B580 (the only VdSwap caller; its calls follow
NCAA's Swap one by one, which places BlockOnFence 83146B38), Present 8313BCE8 (a function here, inlined in NCAA),
Resolve 83146440 (a wrapper adding two zeros, then the internal 831452E8, which nothing else calls), Begin/EndTiling
83144090 / 83144400 (TileCount +13124, Flags +13564), ClearF 83143C08, Uninitialize 83150FB0, UnsetAll 83137810,
ResetAllState 83141FC8, BlockUntilIdle 83148228, BeginRingBig 831481B0, InsertCallback 831482A0, the locks
(LockSurface 8313D000 -> GetSubresourceLayout 8313CB18, BlockSizeOfGpuFormat, LockResource 8314D0D0; the buffer locks
8314D440 / 8314D490, told apart by how each reads the fetch constant's size), UnlockResource 8314BDE0, Destroy 8314CA98,
CreateSurface 8313D830, Surface_GetDesc 8313D968, SetViewport 83142328 / D3D_SetViewport 831420C0, the gamma pair
83141DD0 / 83141EA0 (told apart by their converters' loops: 256 halfwords, 128 entries), the boolean and integer
constant setters 8313E620 / 8313E680 / 8313E6E0 / 8313E738, AllocateInlineData 83146DB0, memexport's Begin / End
8314C830 / 8314C738, XGRegisterPixelShader 8313E7E0 (ncaa14-nx binds it; signature), and D3DQuery_GetData 83138B88 /
Issue 831388D8 (RENUT_D3DQUERY_* in state.cpp). Not linked in LEGO (unhooked, reasons in the map): GetDeviceCaps,
DrawVerticesUP, DrawIndexedTessellatedVertices, Surface_UnlockRect, Lock3DSurface / Volume_LockBox, GetSurfaceLevel /
GetCubeMapSurface / GetVolumeLevel, the command buffers (nothing stores the device's +13920), BeginIndexedVertices
(only BeginVertices stores +13844). Left as NCAA left them: the pure layout helpers and the tail-branch wrappers
(LineTexture / Surface_LockRect, ArrayTexture_UnlockRect). BeginRingManual: no function of its own, CBlocker_Check and
SetSurfaceClip: not found.

Result: `tools/renut_hook_remap_legomovie.py`: 307 hooked, 33 unhooked (11 of them Katamari's game hooks in
widescreen.cpp), no address twice; a rerun changes nothing.

The device: LEGO's layout is NCAA's. Every one of the 253 signature matches keeps its field offsets, and over 24
hand-placed pairs every aligned device displacement votes NCAA's value (`tools/d3d_field_votes.py`, 0 differences).
`tools/renut_device_remap_legomovie.py` (ncaa14-nx's tool, its offsets, LEGO's data addresses): 172 lines in 10 files;
an audit of literals left in Katamari's moved regions finds only the struct's public padding (as NCAA's), comment
text and already moved values. LEGO's guest addresses: the state tables above, the format table 0x82255450 (all 64
entries equal to NCAA's), the global qword 0x8346B7A0, the VdGlobalDevice import slot 0x82000610 (xboxkrnl ordinal 446
in the unresolved image), the full viewport 0x82256C14 ({0, 0, 0xFFFF, 0xFFFF, 0.0, 1.0}), the HiZ owner 0x8375F66C,
XPhysicalAlloc's no-large-pages word 0x8375F654, memexport's switches 0x8375FAE4 / 0x8375FAE0.

`tools/hook_arg_audit.py`: 81 handlers checked, 15 flagged, all read: unused parameters (CreateDevice's adapter and
focus window, CreateTexture's and CreateVertexBuffer's pool, the buffer locks' offset and size, which LEGO's own locks
ignore too), arguments first read after the scan's first branch or call (Get2D/3DSurfaceDesc, SetViewport,
D3D_SetViewport, ClearF, Clear), Resolve's wrapper (r3-r5 and f1 passed on untouched; its stack arguments +92 / +100
are the hook's stencil and parameters), SetTexture r6 and SetStreamSource r8 (the dirty mask, as NCAA's), BlockOnFence
(no-kick in r7, r6 unused; the hook ignores both).

Build switches: `KATAMARI_RENUT_HOOKS` (the base's name) now defaults ON (`app/cmake/banjo_renut_gpu.cmake`), and
`tools/build_pc.bat` passes `HOOKS` (default ON) to an existing build folder. Next: codegen + post_codegen in full
(the hooked set changed: `direct_calls.py --redo`), the build, the exit checks, a Renut boot.

Regenerated with the hooks (2026-12-22 12:40, `out/regen_post.ps1`): codegen 493 files written, post_codegen's 115
steps exit 0. Checks on the new tree: `hook_bypass_check` 335 hooked addresses, 0 bypassed; `direct_calls --check`
236,082 direct calls, 0 still convertible; `built_ptr_scan` 0 candidates. The PC build follows.

### First Renut boots (2026-12-22 14:58-15:05, `tools/run_pc.ps1`, logs in `out/pc_runs/<name>`)

- PC build with the hooks: first build stopped at queued.cpp's `kDeltaReadChunks.count == 39` static_assert; the device
  remap's private range (10880-12224, as ncaa14-nx) leaves 38 read chunks, set as ncaa14-nx did. LEGO's one moved device
  word in that range (the global qword at 11008) is written once at CreateDevice and never read by the render thread.
  Linked build: `strong_sub_check` 309 strong overrides of generated functions = the map's 307 hooks + the two query
  hooks, no other.
- boot5_renut (Renut, D3D12 on the PC): fatal 1.2 s in, a call through a null pointer (lr 825A4564) after "Record
  heap: reserving even 16777216 bytes failed" with 10 MiB of guest physical memory free. LEGO's memory setup
  (824F9198, retail path) takes a fixed 336 MiB pool (0x15000000), then GlobalMemoryStatus (8312F9D8) and all the free
  memory but 18 MiB (0x1200000); other startup allocations take part of those 18 before CreateDevice. Records were also
  asked for before Init ("Record heap used before Init").
- boot6_early (`--renut_early_physical_mb=10 --renut_record_heap_mb=16`): the record heap and 10 MiB of Renut's blocks
  reserved before the game; its second pool is sized from what is free, so it is 26 MiB smaller (the emulated physical
  heap is the full 512 MiB, more than a retail 360 leaves a title). 90 s, no fatal, 223k draws, 601 presents, the intro
  (40 s: the city, clean) and the title screen (80 s). Both values made the code defaults
  (`gpu/guest/guest_records.cpp`). 993 shaders not in the cache were captured (the next build adds them).
- The title screen on Renut: the right panel shows a scene (a silhouetted head, the city), where the emulated GPU showed
  black with a lens flare (boot4_xenos), so the emulated picture there is not a reference either; the left panel's
  images are scrambled in blocks inside about the right rectangles. The UI pass (title1_drawlog, frame 5051, draws
  356-369 after the clear of BECAA970): 12 quads (vs 84D8F68A, ps A3AF250C, triangle strips of 4), each its own
  texture, then text. The 3D scene's textures are right, so the panels' textures are the suspect (layout), not the
  vertices. The draw log now prints each slot's fetch constant (draw.cpp).
- The title screen, narrowed (title7-title11, 2026-12-22 15:35-15:55):
  - The UI shader's UV rows are g_MaterialVS(7/8) = c23/c24 (MaterialVS starts at c16; the first [vsconst] log read
    c0-c15, the wrong registers): c23 = (1 0 0 0), c24 = (0 1 0 0), an identity, every draw.
  - The vertices (`--banjo_renut_diag_stream_dump_vs=84D8F68A60E9B790 --pgr3_diag_vertex_layouts=true`): stride 36,
    position 32_32_32_FLOAT, 8_8_8_8 normal and colour, 32_32_32_32_FLOAT texcoord; UVs 0..1, the positions a 9-slice
    frame (x about +-0.79..+-1). The game samples each whole texture: geometry and constants are right.
  - The fetch constants: tiled DXT5, pitch = width, one level, packed-mips bit, sequential addresses (1024x1024 at
    17F8A000, 512x256 at 17F6A000 and 17F4A000). Normal.
  - The emulated GPU (title10_xenos, `--banjo_renderer=emulated --gpu_plugin=xenos`, 90 s): the title screen clean
    (logo, blue brick panel, yellow frame). The guest's data is right; Renut's copy is not.
  - Renut's frame: the torn blocks hold pieces of other UI art (a gear, an arrow, "placeholder" tiles), not decoding
    garbage: old texels left in a texture's copy (a tiled 4 KB page is blocks all over the image).
  - The memo verifiers (`--pgr3_renut_page_hashes_verify --sasrt_renut_texture_memo_fetch_only_verify
    --renut_fetch_upload_memo_verify`): 0 differences. banjo_renut_store_cards_verify covers vertex and index copies,
    not textures, so title4's clean result said nothing about them.
  - Not the cause (title12): a whole hash of every CPU-written tiled texture (legomovie_texture_whole_hash, tried and
    taken out). The capture was the same block for block.
  - Not missing UV constants (title14-title18): the game thread only ever set c23/c24 to the identity, the 83159230
    load tables hold literals only, and the emulated GPU (legomovie_diag_xenos_atlas=quads) draws the same quads with
    the identity and 0..1 UVs, each sampling its own panel texture. The texture bytes differ between the two paths.
  - Guest memory itself is wrong under Renut (title13, legomovie_diag_texture_dump=17F8A000, the base level untiled to
    DDS): the brick panel in the first ~256 rows, then other UI art with block-scrambled parts.
  - The cause (from lego-lord-of-the-rings-nx's docs, "Changes to the base's own code"): TT moves blocks of its GPU
    heap with a copy shader that memexports, here VS A58EBA123EFB541C (POSITION0-7 fetched through vertex fetch 95, 128
    bytes a vertex, written at streamConstant + (vertex - offsetInVerts) x 8 elements). It reads POSITION5-7, which
    had no vertex input rows, so DXC refused it ("partial explicit stage input location assignment"), M1-3: it was
    never in the cache ("Shader A58EBA123EFB541C is not in the shader cache" in every run) and every heap copy was
    skipped. Textures moved by the game kept whatever the destination held before.
  - Fix (title23; title21, the shader compiled but exported by the GPU, left the hair and brush flickering): RENUT_VERTEX_INPUTS_POSITION5_7 1 in shader_common.h (as LOTR) so the shader compiles, and
    legomovie_heap_copy_on_cpu (render/draw.cpp, LOTR's idea written anew): the copy made by a memmove on the render
    thread in draw order after pending exports land, cards marked, the draw dropped.
- The first level (play1, play2; the user played it, 2026-12-22):
  - play1: the prologue's sky flat cyan, the towers' textures blotchy: 262 shaders not in the cache, their draws
    dropped. The PC captured them; with them built in (play2) the level has its lava walls and sky, 0 missing.
  - Every shader without playing every level (lego-lord-of-the-rings-nx's method, docs/ultimate-rebase-timing.md;
    written anew): tools/tt_dat_shaders.cpp reads GAME/GAME0/GAME1 (.HDR: big-endian size, then info version -5, the
    file count and 16 bytes a file: offset >> 8, stored size, size, packing in the low byte and the offset's low 8 bits
    in the high byte; "DFLT" chunks of 32 KB, raw DEFLATE with block types 0 and 2 swapped, one window a file; each
    container with the microcode's size word between header and microcode). 45,698 files, 0 failed; 82,456
    containers, 7,244 distinct; every run capture among them but the heap copy VS (in Default.xex). 5,990 new ones
    into out/renut_shader_dump (1,647 -> 7,637). Build: out/tt_dat_shaders.exe (cl /O2 /std:c++20, xxHash's header);
    `out\tt_dat_shaders.exe <game folder> out\renut_shader_dump`.
  - play2: still flickering (the user). Heap moves are constant in the level (4,096 in ~20 s, 344 MB). Suspects: the
    render thread a frame behind the game (rr6_frames_ahead 1: the CPU copy reads its source a frame late, the base's
    "explosions one frame ahead"); play3_ahead0 tests it.
  - The flicker (2026-12-22 evening; findings M1-4): not frames ahead, depth bias, exposure, lazy depth words, resolve
    skip or the texture hash (A/Bs play3-12, still_*, recorded with banjo_record_* and libx264, measured by the share of
    pixels that jump more than 10 levels and back between frames). The backend: D3D12 (the PC default then) 8.48 %,
    Vulkan 1.50 % on the static-camera route (45:START,50:START, A every 3 s to 125 s, recorded 150-175 s); the title's
    hair clean on Vulkan (title34). renut_gpu_backend now defaults to vulkan.
  - Redone on Vulkan (moving route: 45:START,50:START, A every 3 s to 230 s, sticks from 140 s, recorded 120-180 s):
    sasrt_renut_depth_restore off (vkplay_nodr) draws the smoke and lava walls as hard-edged rectangles over everything
    and a brown haze over the walkway; on (vkplay_dr) matches a console recording the user sent (lava walls, blue
    portal, no haze). Now on by default (ultimate.cpp). legomovie_texture_whole_hash (still_vk_wh 2.63 %, still_vulkan
    1.50 %, but the two ended on different fights, so not comparable): no visible gain, costs CPU on every texture,
    stays off. vkplay_defaults (no flags): Vulkan, depth restore active, the picture right.
  - sound1 (2026-12-22 21:33, Vulkan, sound on, the user playing; after the XMA skip-count fix): music, voices and
    effects right (the user); a second hub entered and played; a short hitch on entering a new area (its pipelines built
    the first time), smooth after. The PC plays right: on to the Switch build (tools/switch_shaders.ps1 first).

## 2026-12-22 (late): the first Switch build, on the emulator

- tools/switch_shaders.ps1: 7,637 shaders, 0 failed (942 VS, 6,695 PS; GLSL package 14 MB, embedded in the NRO by
  .incbin, so "no installed GLSL package" in the log is expected). Switch compile: one base bug, a missing ')' in
  sdk/src/ui/switch_perf.cpp. Package builds/2026-12-22_2241_first_console_test (NRO md5 3731b1f4d85f, commit 0d1090c0;
  the package's legomovie.toml has frame_cap = "30").
- Emulator: ncaa14-nx's tools\ryubing is a stock Ryubing: MapProcessCodeMemory = InvalidHandle with the loaderless
  pseudo-handle, the guest memory's first commit fails (emu1; NCAA's own logs there show the same). The patched one,
  D:\devtools\ryubing-nx\build (its own .NET), runs it; firmware and keys copied from ncaa14-nx's data folder to
  D:\legomovie\emu (outside the repo). The game reads input from about 145 s there (45 s on the PC).
- emu2: the title right (Emmet's hair clean). emu5/emu6 (the user playing, 30 fps cap): the menus, then "The Prophecy";
  emu6 got into the level. Seen twice, not understood: a load that stops reading files while the loading screen runs
  (emu3 at boot, emu5 at the level; the main thread and the renderer running, the job workers idle on their
  semaphores; dump in out/emu_runs/emu5_stall/banjo_profiler.log). The user: not to chase now; watch for it on the
  console.

## Console run 1 (2026-12-22 night) and the optimising round

- Run 1 (console_runs/run1, two launches; handheld, CPU 1428 MHz, memory 1600 MHz, GPU stock 460.8): every picture
  right (the user); 30 fps outside holds that dropped to about 3 fps (the intro cutscene, the start, a camera pan, a new
  level's first assets, busy scenes); no audio gaps; no shader misses.
- Cause of all 16 stalls (banjo_profiler.log named with tools/switch-cpu-profile.py and the package's ELF; devkitA64's
  bin on PATH): "renut render" in plume::Deko3DDevice::compile, the "uam compile" thread busy (Mesa's GLSL optimiser),
  "main" waiting in render_thread::QueueFrame. Run-time variants compiled on the console ("uam: blocking (prebuild
  waits)", 29 in deko3d.log).
- Prebuilt DKSH cache (ncaa14-nx's method): tools/pipeline_list_merge.py of the console's list (2646 records) and the
  emulator's (44 new) = 2690; tools/deko3d_variant_cache.py --generic --shipped-only with the console's and emulator's
  renut logs as --runtime-log (inputs out/deko3d_cache_in1, log out/deko3d_cache_1.log): 10189 variants, 0 failed,
  60.7 MB; deko3d_cache_index.py wrote and checked the .idx. Tag uam110-sw8-bnx7 as the NRO's kCacheTag. Read on demand
  through the .idx.
- PGO training build: out/build_switch_pgo_gen.bat (app/out/switch-pgo-gen: generate, LTO, in place, -j2, make at the
  end of PATH). pgo-inplace/ holds 567 .gcda of the base (another game's): to move aside before the merge.
- Run 2 (builds/run2_SD, changed files only): the cache, the toml with banjo_cpu_profiler = true; launch A the NRO
  already on the SD, launch B the training NRO (when built).
- The training link first failed: with LTO the .incbin of deko3d_glsl.bin/spirv_cache.zst is assembled at the link,
  without -Wa,-I, and found no file. -fno-lto on those two data sources (banjo_renut_gpu.cmake, 4ca8be8e). Then built:
  app/out/switch-pgo-gen/renut.nro 161,086,603 bytes; memory peak 77.7%.
- emu7 (the training NRO, the new cache, 6 min, scripted title): boots; the usual 2 errors only; pgo/banjo_pgo_1.stream
  written at 2 and 4 min (10.3 MB; kept in out/emu_runs/emu7_pgo_gen/pgo, not for the merge). The cache: 10189
  records read from the .idx in 17 ms; 0 draws waited for a compile; 22 background compiles added to the file.
- builds/run2_SD: switch\legomovie-nx\ (launch A: cache, .idx, toml), launch_B\switch\legomovie-nx\legomovie-nx.nro
  (training, md5 15ada59cedd0), STEPS.txt. Training ELF in builds/run2_elf.

## Console run 2 (2026-12-23): the read

- Launch A (run 1's NRO + the prebuilt cache + the profiler): logs/ came back empty; deko3d.log only: 7 run-time
  compiles waited (6 the prebuild, 1 a draw) against run 1's 29. The SD's cache grew 349 KB (the console's additions).
- Launch B (the training NRO, ~6.5 min; console_runs/run2b; names in run2b/analysis/profile_named.txt from
  builds/run2_elf): no frame over 1 s (run 1: 16 stalls, 10-s windows at 0-6 fps); 54 hitch reports, the longest frame
  554 ms; draws that waited for a compile 0. Gameplay windows 17-24 fps at 270-290% CPU of the 300% the game threads
  have (mask 0x7) -- the instrumented build; run 1's gameplay windows were 22-29 fps at 230-260%.
- Per-thread CPU (B, 10-s averages): Main XThread 61% (max 99), guest worker XT@824EDAF0#64A 57% (88), renut render
  42% (waits 63% of its samples: not the limit), XT@83027068#522 (audio) 15%, rnbg ring cleaner 12% (memcpy), XMA 7%,
  uam compile 1% (run 1: 23% avg, 94% max).
- Hot guest functions: main sub_826738D8 8.0%, sub_82674FE0 7.5%, sub_8258F240 2.2%; worker sub_8251EDF8 53% of its
  samples. Render thread: FastDrawLocked 8.7%, CompleteMemExportsLocked 7.6%. Candidates for machine copies/natives
  after PGO.
- PGO: one stream (11.5 MB), source unchanged since the training build; -fprofile-partial-training is on.

## Run 3 (2026-12-23): PGO-use + LTO, no logs

- The user: no profiler, the most optimised build, no test build (no emulator run).
- pgo-inplace: the base's 567 .gcda (another game's) moved to pgo-inplace.base_other (not deleted); run2b's one stream
  merged with --gen-build (682 .gcda; summary runs 1). Not committed: counts of the recompiled game code -- whether a
  profile belongs in the public repo is the release's decision.
- out/build_switch_pgo_use.bat (app/out/switch-pgo-use: use, LTO, in place, guard forms off, shaders embedded as the
  training build): 17:14-18:03, exit 0, memory peak 75%; LTO 512 partitions. No profile mismatch. The 4 Vulkan-header
  ODR notes as in the training build; new: 4 -Wstringop-overflow notes "destination object is likely at address zero"
  in XMA_CONTEXT_DATA::LoadWord inlined into the XMA exports (XMAIsOutputBufferValid etc.): the profile's inlining
  shows GCC the null context path the code always had; no code change.
- renut.nro 128,162,955 bytes (md5 109319aea12e), the training NRO 161 MB, run 1's 121 MB. builds/run3_SD:
  legomovie-nx.nro and legomovie.toml (app/legomovie_switch.toml + banjo_show_fps = true, switch_perf_count_calls =
  false: no logs, profilers or stall watch). ELF in builds/run3_elf.
- Next round (needs tests): this game's hot_functions.txt (empty since the base's was removed) for the machine copies;
  natives for the inflate decoder sub_8251EDF8 (asset streaming worker) and the video decoder's IDCT sub_826738D8 and
  block decoder sub_82674FE0 (main thread). run1's GPU fence waits ~0 ms/s: CPU-bound, not GPU.

## Round 4 (2026-12-23): machine copies, two hand natives, one training run, one final build

- The user (after run 3: "runs better for sure, still slow downs in few parts"): items 1-3 (machine copies, the asset
  decompressor, the video decoder) in one training run and one final build.
- Lists from pgo-inplace (run2b's counts): `switch_hot_bulk.py --pgo pgo-inplace --write localized_bulk.txt --merge`
  (twice: the second pass gave 5 busiest copies closure=24000 member=4800): 146 functions (left out: 51 small, 12
  tiny leaves, 5 app-mentioned, 3 host-defined); `hot_layout.py --make-list-pgo` 8152 functions; `pgo_hot_edges.py`
  3753 edges to 105 leaves. Then the two natives' functions moved to localized.txt: 144 bulk + 2.
- Hand natives (banjo_hand_natives.h, namespace legomovie + n_8251EDF8 / n_82672948; keys legomovie_hand_inflate and
  legomovie_hand_jpeg_block, kInflate 24 / kJpegBlock 25; hand.txt exact=r3):
  - sub_8251EDF8: deflate block decoder (LSB-first bits, 9-bit fast tables, canonical slow path, length / distance
    tables at 0x82067350 / 0x820673D0 / 0x82067450 / 0x833753D0). The original reloads and stores the bit state and
    the output pointer around every refill and byte; the native keeps them in registers and stores them once.
  - sub_82672948: the cutscene video's baseline-JPEG block decoder (MSB-first bits, DC prediction per component, AC
    run/size, zigzag at 0x833FF918, masks at 0x833FF6C8); its count lives in a frame word its refill sub_826728F8
    updates by pointer, and memset sub_83131578 zeroes the block. The native reproduces every outliving store
    (__savegprlr_24, back chain, the frame word's last value, memset's __savegprlr_29 with r29/r30/r31 and lr
    0x82672A38, the block, the prediction, the bit state); declines if memset's stride word 0x8346AF30 is not 16.
  - Declined (recorded): the IDCT sub_826738D8 (vector float multiply / add chains with exact 360 rounding: the guide's
    "costs a rewrite does not remove"); it is a machine copy. sub_82674FE0 is the macroblock loop (its samples are its
    inlined callees); a copy.
  - The guard compares every byte either form writes, stack included (no exclusion below r1): hence the frame bytes.
    Both natives' callees are closure members with logged forms (n_82672948.h), so the reference runs them.
- post_codegen in full (a first try was killed by a `head` pipe at step 8; the full run restores each step first):
  115 steps, exit 0, peak 89.9 %; localize: 2 copies + 144 bulk in 12 shards, in place; 32 MMIO accesses guarded.
- The PC save of sound1 moved to out/pc_user.sound1 (the verify run takes the new-game path through the intro).
- PC build: a first try stopped at XenosRecomp's sub-build ("dxcompiler.lib missing", the file present: transient);
  the retry passed it.
- PC build (app/out/pc, hooked, guard forms): 273 steps, exit 0, peak 84.4 %.
- guard1 (tools/run_pc_verify.ps1, 620 s, new-game route 45:START,50:START, A every 3 s, sticks from 200 s; every
  call of every hook compared: banjo_hot_guard_calls 4000, period 1, banjo_cpu_verify on): the intro video played.
  - sub_82672948 (the JPEG native): 16,345,608 calls compared, 0 differences. sub_8251EDF8 (the deflate native):
    3,641 calls, 0 differences.
  - Copies: 137 hooks reached; 116,196,056 calls compared; 2 differences, both a volatile register at the return with
    memory equal: sub_825DAB70 r4 (a frame address 0x38 apart; its three call sites return or call sub_825DB9E0, which
    writes r4 before reading it) and sub_8288C2E0 r6 (0 against 0x3F941CBC; its two call sites return or call
    sub_828799E8, whose memcpy writes r6 first). The copies' LiveOut leaves those write-backs out (idea 37) and the
    guard compares them: dead at every caller (the guide's section 2.5 case). Both copies kept.
  - Every [verify] self-check 0 differences (r1 mirror 884.9 M calls, read-only folds 248.6 M, call reloads 6.9 M,
    stack forwards 0.5 M, flush-mode flow 846.6 M); log errors: only the usual two ResolvePath(update:\).
  - The guard's own save moved to out/pc_user.guard1; the user's sound1 save is back in out/pc_user.
- Training build 2 (out/build_switch_pgo_gen.bat, app/out/switch-pgo-gen): 19:57-20:45, exit 0, peak 84.1 %; NRO
  169,421,963 bytes (md5 7f2d26f3f8fa), ELF in builds/run4_elf. New: 124 LTO warnings "register of 'rex_ctx_reg' used
  for multiple global register variables" (fixed_ctx.h's x27 declaration met from two files in one LTRANS piece, now
  that copies inline across files; none in the builds without copies). tools/fixed_ctx_check.py on the ELF: 82,304
  game functions, 0 change x27, 0 host calls without RexGuestCall: harmless.
- emu8 (the training NRO, 400 s, scripted title): 146 copies in place, both natives ON (the JPEG one with the video),
  the usual two errors only, pgo stream written (kept in out/emu_runs/emu8_pgo_gen2/pgo, not for the merge).
- builds/run4_SD: the training NRO only (run 3's toml stays on the SD) and STEPS.txt.

## Run 4 (2026-12-23 evening): the training run, and the final build

- console_runs/run4 (the user: two launches, the first stuck on a loading screen, a restart resolved it; not to be
  chased): pgo/banjo_pgo_1.stream (9.7 MB, the stuck launch) and _2 (12.3 MB); deko3d.log: 19 run-time compiles, all
  the prebuild's waits, 0 draws waited; the SD's cache 64.4 MB.
- pgo-inplace (run 2's profile, for the code before round 4) moved to pgo-inplace.run2; both streams merged with
  --all --gen-build (682 .gcda, runs 2, largest arc count 3.24 G). The busiest: sub_83130B88 18.6 % (the large memcpy:
  its copy's closure holds the 128-byte block loop sub_83135940, run 2's 15.5 %), sub_82674FE0 16.4 % (the macroblock
  loop, the JPEG native and the IDCT copy inside it), sub_8251EDF8 1.3 %. No wait loop of the stuck launch on top.
- The final build: out/build_switch_pgo_use.bat (app/out/switch-pgo-use: use, LTO, in place, guard forms off,
  shaders embedded).
- Built 2026-12-23 22:08, exit 0: 267 steps; the same 4 Vulkan-header -Wodr notes and the XMA LoadWord
  -Wstringop-overflow notes as run 3's build; no coverage/profile warnings; 367 "rex_ctx_reg used for multiple global
  register variables" notes (LTO, as training build 2's 124): fixed_ctx_check on the ELF: 83,402 game functions, 0
  change x27, 0 host functions call the game without RexGuestCall.
- builds/run5_SD/switch/legomovie-nx: legomovie-nx.nro (md5 aac5bb5e24f8, 130,747,531 bytes) and run 3's
  legomovie.toml; STEPS.txt. ELF in builds/run5_elf/legomovie-nx_final.elf. The pgo-inplace .gcda stay uncommitted.

## 2026-12-23/24: release 0.1.0

- The player's shader tool (tools/legomovie_switch_shaders.py, shader_tool/): Default.xex's image (xex_unpack.exe) and
  the GAME archives (tt_dat_shaders.exe) gave 7,637 containers (393 in the image), the build's count; all 7,637 GLSL
  files byte-identical to out/deko3d_shaders/glsl_opt; 3012 s on this laptop; deko3d_glsl.bin 14.9 MB.
- The release NRO (app/out/switch-pgo-use, PGO use from run 4, LTO, empty shader table): build_switch.bat had kept
  BANJO_RENUT_RELEASE_SHADERS OFF in the existing folder (CMAKE_EXTRA reaches only a new folder), caught in its
  CMakeCache during the link and stopped; RELEASE_SHADERS now reconfigures it (781873eb). The rebuilt NRO: 100.8 MB, no
  BDKG inside, fixed_ctx_check clean.
- emu_release1 (the release NRO, the tool's deko3d_glsl.bin, the dev caches set aside as a new player has none):
  "7637 shaders from the installed package, 0 of this build's own", no shader misses, menus drawn right.
- tools/package_release_legomovie.py: ready (after the base docs' example address 192.168.0.20 became 192.168.x.y);
  the packaged shader tool's imports, programs and DXC download checked in its own folder.
- History rewritten before publishing (the user: no Claude co-author, one README credit line): the Co-Authored-By
  trailers dropped and the base's Beautiful Katamari artwork (katamari_icon.jpg, the old app.ico) taken out of every
  commit; the trees otherwise unchanged. The local branch backup-before-rewrite keeps the old history. ncaa14-nx's
  published history got the same trailer rewrite (force-pushed from a fresh clone; D:\ncaa14 untouched).
- Published: github.com/16bryxn/legomovie-nx (public), release v0.1.0 (legomovie-nx-0.1.0.zip, the debug ELF).
