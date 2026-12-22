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
- **M1-3 (open, M2). One image shader fails Vulkan translation.** Renut's XenosRecomp (DXC) reports `partial explicit
  stage input location assignment via vk::location(X) unsupported` once in 393 shaders, after
  `renut_vertex_input_without_location: POSITION5 / POSITION6 / POSITION7`: a vertex shader whose inputs beyond the
  translator's location map get none. Which shader (likely vs_A7EE0D4AFDAE951F) and whether a LEGO draw uses it: to
  find on a run first.
