# legomovie-nx: findings

Each finding: the symptom, the proof, the fix and its commit. Numbered in the order found. A difference in a verify run
is a real bug until proven otherwise.

## Phase 0 observations (no bugs yet: no port code exists)

These are facts measured from the disc that later work depends on; the measurements are in `00-feasibility.md`.

- **P0-1. ncaa14-nx's `xex_info.py` mislabels four optional headers.** 0x00020104 is the TLS info (it printed it as
  the default stack size), 0x00020200 the default stack size, 0x00020301 the filesystem cache size, 0x00020401 the heap
  size. Fixed in this repo's copy; ncaa14-nx left as it is (read only).
- **P0-2. The import census must read the SDK's three registration forms.** `REX_EXPORT(__imp__X, ...)`,
  `REX_EXPORT_STUB*` and the hand-registered `REX_HOOK_RAW` / `REX_FUNC` with a `PPCFuncRegistrar("__imp__X")`
  (critical sections, spin locks, XamGetLanguage). Counting only the first called 8 implemented imports missing.

## M1 (the first PC build)

- **M1-1. The three-way merge of `tools/lr_preserve.py` left `bodies` undefined.** Symptom: post_codegen step #70
  (`lr_preserve.py --gen --out --assume-indirect --validate-indirect --rewrite`) stopped with `NameError: name 'bodies'
  is not defined` (memory peak 71.6 %). Cause: the base's newer `--validate-indirect` branch calls
  `leaf_dead_stores.address_taken(gen, image, starts, bodies)` with the `dcd.all_functions` dict; Madden's streaming
  change (taken from a base that had no such branch) removed that dict. Fix: `StreamedBodies`, a view whose
  `.items()` streams `iter_functions` again (address_taken only iterates it), and `set(parsed)` for the starts. An AST
  check of the file finds no other undefined name. Because steps #1–#69 had already rewritten the tree, codegen was
  run again before post_codegen (the base's rule, port 762: never post_codegen a processed tree twice).
- **M1-2. The base no longer links with `BANJO_RENUT_RENDERER=OFF`.** Symptom: every object compiled, then lld-link
  stopped on 13 undefined symbols (`renut::frame_stats::Get / GetPacingSnapshot / OnGameThreadWait`,
  `banjo::display_sync::*`, `banjo::renut_gpu::SmaaPerMode / MsaaPerMode / g_ab_draws`), called unguarded from
  `src/profiler/profiler.cpp`, `src/katamari_keys.cpp` and `src/renut_app.h`. Those are defined only in
  `cmake/banjo_renut_gpu.cmake`'s sources, included only with ON. `tools/build_pc.bat` (Katamari's) defaulted to OFF;
  ncaa14-nx's and madden17-nx's PC builds were in fact configured ON (their `CMakeCache.txt`). Fix: build_pc.bat
  defaults to ON and applies RENUT to an existing build folder; the game hooks stay off (`KATAMARI_RENUT_HOOKS` OFF).
  Also: the first build attempt needed `tools/build_glslang.bat` (glslangValidator for the EDRAM shaders), a
  documented one-time step; it now takes JOBS (default 2).
- **M1-3 (fixed 2026-12-22). One vertex shader failed Vulkan translation: the game's GPU heap copy, and every heap move
  was skipped.** Renut's XenosRecomp (DXC) reported `partial explicit stage input location assignment via
  vk::location(X) unsupported` for VS A58EBA123EFB541C (not A7EE0D4A as first guessed), which reads POSITION0-7: rows
  5-7 had no vertex input location. It is TT's heap move (eight POSITION rows fetched through vertex fetch 95, exported
  at streamConstant + (vertex - offsetInVerts) x 8 elements). Left out of the cache, every move was dropped, and the
  textures and vertex blocks the game moved kept old bytes: the title screen's scrambled UI panels. Fixed as
  lego-lord-of-the-rings-nx does (ideas only, written anew): `RENUT_VERTEX_INPUTS_POSITION5_7 1` in shader_common.h, and
  `legomovie_heap_copy_on_cpu` (render/draw.cpp) makes each move a memmove on the render thread in draw order and drops
  the draw. Compiled but exported by the GPU, the moves (16_16_16_16, fetched 8in32, exported 8in16) left Emmet's hair
  and brush flickering (title21); on the CPU the title screen is clean (title23). Cost to measure on the console: every
  pipeline has three more zero-stream inputs.
- **M1-4 (fixed 2026-12-22). The PC's D3D12 backend drew characters with flickering acne: Vulkan is now the PC
  default.** Symptom: Emmet's hair and brush at the title, and Vitruvius's hair and beard in the first level, had dark
  hatched streaks that changed every frame (title30: four consecutive frames of the hair close-up all different). Ruled
  out first: frames ahead 0, depth bias (the title never enables polygon offset: one state, enables 0, words 0; and
  D3D12 here lacks Options16 so it was never applied anyway), exposure readbacks, lazy depth words, resolve skip, the
  sampled texture hash (still flickering with whole hashes and 0 cards changed). Proof: the same title on
  `renut_gpu_backend=vulkan` (title34) has clean hair; the scripted static-camera level route flickers 8.48 % of pixels
  on D3D12 (still_base) and 1.50 % on Vulkan (still_vulkan; the rest is animation). The DXIL shaders lack what the
  SPIR-V ones (Vulkan, and the Switch's deko3d) have: shader_common.h `banjoTrim` (target exponent bias and gamma),
  `banjoBlendSkip`, every specialization constant. Which of these the acne comes from is not pinned down; D3D12 is
  not shipped. Fix: `renut_gpu_backend` defaults to vulkan (render/backend/backend.cpp); the Switch config sets deko3d.
  Every PC measurement before this (play1-12, still_*) was taken on D3D12.
- **M1-5 (fixed 2026-12-22). The EDRAM depth restore off: smoke and lava walls as rectangles over the scene.** On both
  backends, without sasrt_renut_depth_restore the first level's smoke and lava-wall particles drew with hard edges over
  everything and a brown haze covered the walkway (play5 on D3D12, vkplay_nodr on Vulkan): their soft-particle fade reads
  a depth the game restores by drawing its resolved depth back as colour into EDRAM the depth target shares. On, the
  picture matches a console recording (vkplay_dr). Fix: on by default (render/ultimate.cpp).

## M2 (boot)

- **M2-1. Guest threads started with r1 at the very top of their stack: TT's back-chain walk faulted at boot.**
  Symptom: boot1_emulated (PC, emulated GPU) stopped about 0.3 s in on the main thread: `Unhandled guest access
  violation: read of guest 0x700E0000`, the stack's top (frames 700DF960..700E0000). Proof: frame #00 is 824EE230
  (`addi r3,r3,0x80C; li r4,32; bl 824E1B48`); 824E1B48 takes r1 (824E1B40) and follows the back chain, storing each
  frame's saved LR (`lwz r9,-8(r3)`) up to 32 deep, until a back-chain word of 0 or -1: the outermost frame's word was
  700E0000 (= stack_base), and the next load read the guard page. `XThread::Execute` called the entry with
  `r1 = stack_base`; Xenia ran this start through `Processor::Execute`, which lowers r1 by 64 + 112 (ReXGlue kept that
  only in `FunctionDispatcher::Execute`), and the SDK's `CreateFiber` zeroes a fiber's first 0x50 bytes. Fix
  (`sdk/src/system/xthread.cpp`): r1 lowered by 176 and that area zeroed before the entry call (inside the 240 bytes
  of `stack_kernel = stack_base - 240`). A base-wide fix: any game that walks its back chain hits it.
