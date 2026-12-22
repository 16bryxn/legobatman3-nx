"""legomovie-nx Phase 0 (2026-12-22): sections, .pdata function count and size spread of a dumped XEX image
(tools/phase0/xex_unpack.c). Xbox 360 PE: big-endian .pdata entries of (begin address, packed word: prolog length 8
bits, function length 22 bits in words, 32-bit flag, exception flag).
  python tools/phase0/pe_sections.py <image.bin> [base=0x82000000]"""
import struct, sys
img = open(sys.argv[1], 'rb').read()
base = int(sys.argv[2], 0) if len(sys.argv) > 2 else 0x82000000
pe = struct.unpack_from('<I', img, 0x3C)[0]
nsec = struct.unpack_from('<H', img, pe + 6)[0]
opt = struct.unpack_from('<H', img, pe + 20)[0]
sec = pe + 24 + opt
secs = []
for i in range(nsec):
    name = img[sec + i * 40: sec + i * 40 + 8].split(b'\0')[0].decode()
    vsize, va, rsize, raw = struct.unpack_from('<IIII', img, sec + i * 40 + 8)
    secs.append((name, va, vsize))
    print(f'{name:10s} {base + va:#010x} size {vsize:#09x} ({vsize / 1048576:6.2f} MB)')
pd = [s for s in secs if s[0] == '.pdata'][0]
n = pd[2] // 8
funcs = []
for i in range(n):
    b, w = struct.unpack_from('>II', img, pd[1] + i * 8)
    if b == 0: continue
    funcs.append((b, ((w >> 8) & 0x3FFFFF) * 4, w & 0xFF, (w >> 31) & 1))
print(f'.pdata entries {n}, functions {len(funcs)}, with exception flag {sum(f[3] for f in funcs)}')
sizes = sorted(f[1] for f in funcs)
print('function bytes: median', sizes[len(sizes)//2], 'max', sizes[-1], 'total', sum(sizes))
open(sys.argv[1] + '.pdata.tsv', 'w').write(''.join(f'{b:08X}\t{l}\t{p}\t{e}\n' for b, l, p, e in funcs))
