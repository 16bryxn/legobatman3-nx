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
