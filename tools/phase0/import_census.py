"""legomovie-nx Phase 0 (2026-12-22): resolves an XEX's imports to names (the SDK's export tables) and says which the
SDK implements (REX_EXPORT), stubs (REX_EXPORT_STUB*), or lacks. Variables (kVariable) are reported apart: the SDK
fills them at load, not through REX_EXPORT.
  python tools/phase0/import_census.py <default.xex> <image.bin> <sdk dir> [--list]"""
import glob, os, re, struct, sys

xex = open(sys.argv[1], 'rb').read()
img = open(sys.argv[2], 'rb').read()
sdk = sys.argv[3]
BASE = 0x82000000
tables = {}
for mod, f in (('xboxkrnl.exe', 'xboxkrnl'), ('xam.xex', 'xam')):
    t = {}
    for m in re.finditer(r'XE_EXPORT\(\w+,\s*(0x[0-9A-Fa-f]+),\s*(\w+),\s*(\w+)\)', open(os.path.join(sdk, 'src/kernel', f, 'export_table.inc')).read()):
        t[int(m.group(1), 16)] = (m.group(2), m.group(3))
    tables[mod] = t
impl, stub = set(), set()
for p in glob.glob(os.path.join(sdk, 'src', '**', '*.cpp'), recursive=True):
    s = open(p, encoding='utf-8', errors='replace').read()
    impl.update(re.findall(r'^\s*REX_EXPORT\(__imp__(\w+)', s, re.M))
    impl.update(re.findall(r'PPCFuncRegistrar\s+\w+\(\s*"__imp__(\w+)"', s))  # REX_HOOK_RAW / REX_FUNC forms
    stub.update(re.findall(r'^\s*REX_EXPORT_STUB\w*\(__imp__(\w+)', s, re.M))
nhdr = struct.unpack_from('>I', xex, 20)[0]
rows = []
for i in range(nhdr):
    key, val = struct.unpack_from('>II', xex, 0x18 + i * 8)
    if key != 0x103FF: continue
    body = xex[val + 4: val + struct.unpack_from('>I', xex, val)[0]]
    ssize, count = struct.unpack_from('>II', body, 0)
    names = [n.decode() for n in body[8:8 + ssize].split(b'\0') if n]
    o = 8 + ssize
    for _ in range(count):
        lsize = struct.unpack_from('>I', body, o)[0]
        idx, nrec = struct.unpack_from('>HH', body, o + 0x24)
        recs = struct.unpack_from(f'>{nrec}I', body, o + 0x28)
        for r in recs:
            w = struct.unpack_from('>I', img, r - BASE)[0]
            kind, ordinal = w >> 24, w & 0xFFFF
            if kind == 1: continue  # the thunk record of a function already counted by its variable record
            name, typ = tables[names[idx]].get(ordinal, (f'ord_{ordinal:#x}', '?'))
            if typ == 'kVariable': st = 'variable'
            elif name in impl: st = 'implemented'
            elif name in stub: st = 'stub'
            else: st = 'missing'
            rows.append((names[idx], ordinal, name, st))
        o += lsize
from collections import Counter
for mod in sorted({r[0] for r in rows}):
    c = Counter(r[3] for r in rows if r[0] == mod)
    print(f'{mod:13s} {sum(c.values()):4d} imports: ' + ', '.join(f'{k} {v}' for k, v in sorted(c.items())))
c = Counter(r[3] for r in rows)
print(f'{"total":13s} {len(rows):4d} imports: ' + ', '.join(f'{k} {v}' for k, v in sorted(c.items())))
for st in ('stub', 'missing'):
    print(f'{st}:', ' '.join(sorted(r[2] for r in rows if r[3] == st)))
if '--list' in sys.argv:
    for r in sorted(rows): print('\t'.join(map(str, r)))
