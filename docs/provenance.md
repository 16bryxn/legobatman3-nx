# Provenance

Where every file in this repository that was not written here came from. Written fresh here unless listed. Licences of
the read-only references in `D:\legomovie\ref` (the user's rules, 2026-12-22):

| Reference | Licence | What may be done |
|---|---|---|
| lswtcs-nx/lswtcs-nx (LEGO Star Wars TCS) | CC BY-NC-SA 4.0 | learn from it; never copy its code |
| g-brrzzn/lego-lord-of-the-rings-nx (LOTR) | CC BY-NC-SA 4.0 | learn from it; never copy its code |
| surblazer/legobatman-recomp | no licence file | learn from it; never copy its code |
| g-brrzzn/recomp-playbook | MIT | its tools may be adapted, with credit here |
| ChanseyIsTheBest/renut_nx_ultimate_base | GPL-3.0 | the base (history-only clone in `ref`, for reading its log) |
| D:\ncaa14\ncaa14-nx, D:\madden17\madden17-nx | the user's own ports (GPL-3.0, the base's) | copy freely, with a note |

The port is released publicly (the user, 2026-12-22): every row here must hold for a published GPL-3.0 project.

## Copied files

| File | Source | Changes |
|---|---|---|
| `tools/xex_info.py` | ncaa14-nx `tools/xex_info.py` (commit 9c531d40) | key labels 0x00018002, 0x00020104 (TLS), 0x00020200 (stack), 0x00020301, 0x00020401 corrected to Xenia's xex2 names; TLS info decoded (2026-12-22) |
| `tools/renut_shader_dump.py` | ncaa14-nx `tools/renut_shader_dump.py` (9c531d40) | none |
| `tools/xxh3_py.py` | ncaa14-nx `tools/xxh3_py.py` (9c531d40) | none |

## Written here, with what informed them

| File | Notes |
|---|---|
| `tools/phase0/xex_unpack.c` | the steps of the SDK's `XexModule::ReadImageCompressed` (ReXGlue / Xenia, BSD), written as a host tool; built against the SDK's `aes_128` and libmspack sources |
| `tools/phase0/xdbf_title.py`, `pe_sections.py`, `import_census.py`, `code_census.py` | fresh; the questions in `code_census.py` follow LOTR's `docs/00-feasibility.md` (read only) |
| `tools/phase0/tt_dat_list.py`, `tt_dflt.py` | fresh (RFC 1951 inflate); the DFLT block-type swap and shared window were cross-checked against LOTR's description in `docs/ultimate-rebase-timing.md` (prose only, no code read) |
| `tools/phase0/shader_census.py` | fresh; uses `renut_shader_dump.find_shader_headers` (ncaa14-nx) |
