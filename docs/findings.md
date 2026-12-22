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
