# The LEGO Movie Videogame (Xbox 360): Phase 0 feasibility

Measured statically from the user's own disc (`D:\legomovie\game`) on 2026-12-22, before any port code; nothing has run.
The comparison is NCAA Football 14 (`D:\ncaa14\game\default.xex`, read only), the last game ported on this base from
scratch. Every number comes from a tool in `tools/phase0/` (run lines in each tool's header); outputs are in
`out/phase0/` (git-ignored: they hold game data).

## Verdict

**Feasible; no blocker found.** The executable is built with NCAA's compiler and linker (C1/C2 16.0.11886,
LINK 10.0.11886) at the last XDK (2.0.21256, Madden's), and the jump-table forms that broke XenonAnalyse on LOTR are
the same forms the base's scanner already reads on NCAA. 184 of the 192 imported functions are implemented in the
base; the 8 others are online stubs and four print / debug functions NCAA also lacks and shipped without. The archive
format, its compression, the movie format and the audio are identified.

What is new compared with NCAA, and why this is a port from scratch rather than a sister title:

- **Plain D3D9, not D3D9LTCG.** NCAA's (and Madden's) hook map is for the link-time-code-generation build; LEGO's
  Direct3D must be mapped afresh (the base's signature tools, argument-register checks).
- **A TT engine with no RTTI** and heavy C++ exception use: 9,923 functions carry an exception-handler word (NCAA 164),
  and 4,595 runs of code ending in `blr` sit outside .pdata.
- **TT's own data formats**: DAT archives with DFLT chunks; FMV movies in TT's own JPEG-style codec (decoded on the CPU
  by the game's recompiled code); 6-channel, 3-stream XMA cutscene tracks.

## 1. The executable

`tools/xex_info.py`, `tools/phase0/xex_unpack.c` (the image), `pe_sections.py`, `import_census.py`.

| | The LEGO Movie Videogame | NCAA Football 14 |
|---|---|---|
| Title ID | **57520841** (WB Interactive) | 454109B6 |
| Title (XDBF, English) | "The LEGO® Movie" | |
| Media ID | **777F972C** | 25ACE521 |
| Version | 0.0.0.2 (base 0.0.0.2), disc 1/1 | 0.0.0.2 |
| default.xex size | 8,765,440 bytes | 31,870,976 |
| default.xex SHA-1 | `e393245b08dc543d826e95d96578aa4e627800cc` | `f2d268ae652c92bb5650a7d9c2d227f325a409c7` |
| Build date (XEX timestamp) | 2014-01-08 17:30:31 UTC | |
| PE name | legoemmet.master.pe | ncaa.exe |
| Encryption / compression | retail / **LZX** (window 0x8000) | retail / basic |
| Entry point | 0x8312EEA8 | 0x824B5F90 |
| Image | 0x82000000 + 0x1810000 (24.1 MB) | + 0x1F90000 (33.1 MB) |
| .text | 0x82330000, 0xEF8B8C (15.0 MB) | 0x82440000, 0x1971BFC (25.4 MB) |
| .rdata / .data | 2.6 MB / 5.2 MB | |
| Other sections | .tls (9 bytes), .XBMOVIE, .idata, .XBLD, .reloc | |
| TLS | 64 slots, 8-byte template at 0x83766200 | |
| Default stack | 64 KB | |
| .pdata functions | **64,856** (9,922 with the exception flag) | 87,523 (164) |
| XDK | **2.0.21256** (every library) | 2.0.21250 |
| Compiler / linker | C1/C2 16.0.11886, LINK 10.0.11886, LIBCMT 2.0.11886 | the same |
| Direct3D | **D3D9 + D3DX9 + XGRAPHC** (not LTCG) | D3D9LTCG + D3DX9 + XGRAPHC |
| Audio / media | XAUDIO2, XAPOBA, XAPOFX, XMCORE, XMP | XAUDIO2, XMCORE, XMP |
| Other | XNET, XONLINE | |

LOTR for reference (its 00-feasibility): XDK 2.0.21119, the same compiler, LZX, 41,031 .pdata functions, .text 11.2 MB.

**Imports** (record pairs folded: one per function):

| | LEGO Movie | NCAA 14 |
|---|---|---|
| Distinct imports | 204 (xboxkrnl 142, xam 62) | 362 |
| Implemented in the base (ncaa14-nx's SDK) | **184** | 278 |
| Stubs | 4: XNetLogonGetTitleID, XamShowMarketplaceUI, XamUserGetMembershipTierFromXUID, XamUserGetOnlineCountryFromXUID (online) | 66 |
| Missing | 4: DbgPrint, sprintf, _snprintf, _vsnprintf | 5 (the same plus _snwprintf) |
| Variables (filled at load) | 12 | 13 |

The missing four are kernel exports of C-runtime print functions; NCAA shipped without them, so they are only added if
LEGO calls them. Imports the TT traps depend on are all implemented: MmQueryStatistics, KeTlsAlloc,
KeGetCurrentProcessType / KeSetCurrentProcessType, ExCreateThread, XAudioRegisterRenderDriverClient /
SubmitRenderDriverFrame / GetSpeakerConfig, XMACreateContext / ReleaseContext.

## 2. Recompiler fit

`tools/phase0/code_census.py` on both images (a static decode of every `bctr`, the two words before each .pdata start,
and the .text no .pdata entry covers).

**Jump tables.** XenonAnalyse found none in LOTR because this compiler emits `lis, rlwinm, addi, lwzx` and puts the table
right after the `bctr`. LEGO has exactly that form:

| | LEGO Movie | NCAA 14 |
|---|---|---|
| `bctr` sites with an indexed table load | 162 | 847 |
| `lis rlwinm addi lwzx` (absolute, LOTR's order) | 153 | 744 |
| 16-bit offset tables (`lhzx`) | 5 | 47 |
| byte offset tables (`lbzx`) | 4 | 56 |
| with a `cmplwi` bound | 161 | 844 |
| table inline after the `bctr` | 153 | 746 |

The base's scanner (`sdk/src/codegen/function_scanner.cpp`) follows registers backward from the `bctr` and accepts the
address halves in either order; it read NCAA's 847 tables of the same forms. **Fits.** The one table without a bound in
the window is checked at code generation.

**Exception-handler words.** The word 8 bytes before a function start is a .text address for **9,923** functions:
0x82FD9100 x9,863, 0x8322832C x55 and five singles (NCAA: 167). LOTR saw 5,654 of the same kind, which sent XenonRecomp's
linear sweep into data. The base takes function starts from .pdata and does not sweep linearly through these, but the
gap tools (gap_sweep / find_gaps) must classify them as data: checked on the first code generation.

**.text outside .pdata.** 1,013,384 bytes in 28,040 gaps (NCAA: 2,055,892 bytes in 49,055): 119,812 bytes of zero
padding, 4,595 gaps that hold code ending in `blr` (leaf code with no .pdata entry), 1 starting with `mflr r12` (a whole
function missing from .pdata, 0x831B2AAC), 361 runs of the compiler's save / restore helpers, the inline tables and
handler words, and 10,102 small other runs. Batman found ~3,200 functions this way (code pointers in data, no RTTI);
the base's tools for it are the pointer audit to a fixpoint and the interior-pointer scan (Madden finding 5), run before
the first build.

**Vector routines without a prologue.** The save / restore helpers above (`__savegprlr` / `__restgprlr`, `__savevmx` /
`__restvmx` style runs, 361 + 2 VMX runs) are found by shape. Leaf VMX routines that take inputs in v64+ or return in
non-volatile registers (Batman: 7 and 28) are not visible statically without a call graph: the read-before-write census
runs on the generated code (M1).

## 3. The game data

`tools/phase0/tt_dat_list.py`, `tt_dflt.py`.

| File | Size | What |
|---|---|---|
| GAME.DAT / GAME.HDR | 2,138,148,460 / 1,280,112 | TT DAT, 20,009 files (5.37 GB unpacked) |
| GAME0.DAT / GAME0.HDR | 2,109,583,550 / 111,298 | TT DAT, 1,829 files (the movies) |
| GAME1.DAT / GAME1.HDR | 1,484,212,977 / 1,142,005 | TT DAT, 23,860 files |
| NxeArt | 2,191,360 | dashboard art package |
| $SystemUpdate | | the disc's dashboard update, extracted: not game data (shader scans skip it) |

**The archive format.** TT's DAT, info version -5, little endian, as LOTR's. The info block sits at the end of each
DAT and is also the whole of the matching .HDR (a big-endian size word, then the block). Per file 16 bytes: offset >> 8,
stored size, size, and a word with the offset's low byte on top and the packing below (0 stored, 3 DFLT). A name tree
of 12-byte nodes (next, name offset, parent) and a string block give full paths (45,698 files, none unnamed). **No LZ2K**
(that was Batman's and TCS's): packed files are runs of `DFLT` chunks (magic, packed size, unpacked size <= 32 KB) of
DEFLATE with block types 0 and 2 swapped and one window across a file's chunks (LOTR's description, confirmed: a
from-scratch inflate reproduces every chunk's and file's size). 11,864 of 45,698 files are packed (9,217 + 794 + 1,853).

By type (unpacked bytes): 42 `.fmv` 3.40 GB, 1,245 `.gsc` scenes 2.83 GB, 1,379 `.nxg_textures` 1.61 GB, 1,994 `.xma`
520 MB, 2,405 `.tex` 423 MB, 1,378 `.360_shaders` 229 MB, 477 `.pak` 168 MB, 148 `.ghg` characters 86 MB, 21,793 `.txt`.

**Shaders.** Xenos containers (0x102A11xx, ncaa14-nx's header checks) inside TT `.360_shaders` files (all DFLT-packed,
TT's `CC4H` / `SERH` wrapper) and inside models:

`tools/phase0/shader_census.py` (every `.360_shaders` file unpacked and scanned at every byte; models sampled):

| Where | Files | Containers | Distinct (new) |
|---|---|---|---|
| default.xex image | 1 | 579 | 393 (170 vertex, 223 pixel) |
| `.360_shaders` | 1,378 | 82,376 | 7,214 (757 vertex, 6,457 pixel) |
| `.gsc` / `.ghg` models (every 25th: 46 + 10 files) | 56 | 0 | 0 |
| **Total** | | | **7,607** (927 vertex, 6,680 pixel) |

Every container in the `.360_shaders` files (82,376 of 82,376) has a 4-byte word holding the microcode size between
its header and its microcode, as LOTR found; the image's do not. The distinct count above hashes the container as it
sits in the file; the names Renut looks shaders up by need that word taken out first (M2), which may merge a few.
For scale: NCAA had 601, Madden 778, Batman 1,546, LOTR packaged 1,496 of 3,692 files. **LEGO Movie has about ten times
NCAA's shaders**, mostly pixel-shader variants: the player's shader tool (DXC per shader) and the Switch shader package
grow with it, and the variant predictor / coverage levels of the base matter more here (section 5).

**Movies.** 42 files `movies/nxg/30fps/*.fmv` (plus one `movies/dx11/30fps`), all stored unpacked, mostly in GAME0.
TT's own format: a `FMV!` header (version 0x113, 30 fps, 1280x720, frame count), one `FMVk` chunk holding JPEG-style
quantisation and Huffman tables, then one `FMVd` chunk per frame (intra-coded, JPEG-like). No audio inside: the
cutscene sound is separate XMA (`audio/tracks/cutscenes/...`). No FFmpeg codec is needed; the game decodes the frames
with its own recompiled code (XMCORE / XMP are linked but the movie path is TT's). **Risk: the CPU cost** of decoding
1280x720 at 30 fps in recompiled code on the A57 (TCS measured its recompiled WMV decoder at 83 ms a frame before moving
it to FFmpeg); measure on the console, and if needed write a native decoder for the `FMVd` frames.

**Audio.** XAudio2 with XAPO effects (XAPOBA, XAPOFX) on the kernel's render-driver interface, which the base
implements. 1,994 `.xma` files, all XMA2 (format 0x166), stored unpacked: 1,804 mono, 145 stereo, **45 six-channel files
of 3 streams each**, all cutscene surround tracks (for example `audio/tracks/cutscenes/surround/sfx/emmet_01_midtro2_sfx.xma`).

## 4. Documented TT-engine traps: which apply

From the LEGO references (read only; summarised, not copied) and what this disc shows:

| Trap | Where documented | LEGO Movie (measured) | Verdict |
|---|---|---|---|
| No RTTI; function boundaries | Batman PORTING_NOTES (code pointers in data, ~3,200 functions); LOTR progress log (switch leaves without .pdata, shared CRT tails) | 4,595 uncovered `blr` runs, 1 missing whole function, no vtable list | **Applies.** Pointer audit to a fixpoint and gap census before the first build |
| Constant-only vertex fetches | Batman (a fetch with no used components left out of the bindings shifted later inputs: invisible studs) | statically a property of the shaders; the TT stud sprites exist here too | **Likely.** Check the base's translator on LEGO's shaders (M2); a bug shows as invisible or garbled geometry |
| Xenos 0 x Inf math | Batman (exact multiplies in the translator; the GPU's FMZ mode was not enough there); the base turns on FMZ in uam | no static test | **Possible.** Known fix paths; look for purple / green flicker or NaN pixels |
| Predicated tiling | Batman (2 tiles in play, 3 strips in cutscenes); LOTR (G-buffer drawn twice, the depth restore) | run-time choice; 1280x720 movies suggest 720p frames, which need tiling on Xenos with MSAA | **Likely.** The base's tiled-frame work is in its HEAD (ports 796-901), not NCAA's snapshot |
| Per-thread TLS and thread IDs | LOTR (PCR+0 shared by every thread: the job executor waited on itself; KTHREAD+0x14C id 0 broke XAudio2's DestroyVoice) | 83 loads of r13+0 (the TLS pointer; NCAA's top r13 loads do not include it), 7 of r13+0x100, 319 loads at +0x14C; TLS 64 slots | **Applies.** The base (Xenia lineage) gives each thread its own PCR, TLS block and id; check at boot |
| Multi-stream XMA | LOTR (2-3 contexts on one buffer; the scan took the other stream's packet: music stopped, the sound-driven cutscene clock froze) | 45 XMA2 files with 3 streams | **Applies.** Check the base's XMA decoder follows each stream's skip count |
| Heap sizing | LOTR (heaps sized from MmQueryStatistics; the renderer's early reservations left too little: `renut_early_physical_mb`, port 679) | MmQueryStatistics imported; image 24 MB | **Applies.** Log the game's heap queries at boot; port 679 is in the base's HEAD |

## 5. Risks

- **Function boundaries** in a no-RTTI engine are the first wall (Batman, LOTR). The tools exist; the counts are above.
- **Direct3D hooks for a plain D3D9 at 21256**: no existing map. Madden's 21256 is LTCG; Peggle 2 (21256) is on the base
  but its D3D build is not recorded as LTCG or not. Hooks placed by signature then checked by argument registers.
- **Code generation memory**: smaller than NCAA (64,856 against 87,523 functions), so post_codegen should fit, but the
  laptop is shared with the Madden session: run alone.
- **FMV decoding cost** and **the 3-stream XMA** on the console.
- **Performance**: LOTR's first console level ran at about 2 frames per second before its optimisation work. LEGO Movie
  (2014) is a later, heavier TT game.
- **Shader volume**: 7,607 distinct shaders (NCAA 601): the player's shader tool takes about ten times NCAA's time and
  the deko3d package grows with it; first-use compile stalls on the console are likelier. The base's variant predictor
  and compressed cache are the tools.
- **Base choice**: NCAA's snapshot (port 590) lacks the base's later TT-relevant fixes; the current HEAD (port 987) has
  them but is untested with this toolchain (see `01-plan.md`).
