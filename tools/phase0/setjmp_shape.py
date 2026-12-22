"""legomovie-nx (2026-12-22): finds setjmp / longjmp in a dumped image by shape, for renut_config.toml's
setjmp_address / longjmp_address. setjmp: a run of std r14..r31 and stfd f14..f31 into the buffer at r3, then li r3,0;
blr. longjmp: the same registers loaded back. The scan reports each run's start (the routine's entry is checked by
hand against .pdata and callers); NCAA 14's known pair is found by the same scan.
  python tools/phase0/setjmp_shape.py <image.bin>"""
import struct, sys
img = open(sys.argv[1], 'rb').read()
B = 0x82000000
pe = struct.unpack_from('<I', img, 0x3C)[0]
nsec = struct.unpack_from('<H', img, pe + 6)[0]
opt = struct.unpack_from('<H', img, pe + 20)[0]
for i in range(nsec):
    o = pe + 24 + opt + i * 40
    if img[o:o + 8].rstrip(b'\0') == b'.text':
        vs, va = struct.unpack_from('<II', img, o + 8)
w = lambda a: struct.unpack_from('>I', img, a - B)[0]
T0, T1 = B + va, B + va + vs
def scan(store):
    # NCAA 14's pair (setjmp 839D95C0, longjmp 839D9190) shows the shape: f14..f31 stored (stfd) or loaded (lfd) first,
    # then r13..r31 (std / ld), all on one base register (r3 in setjmp, r7 = the buffer in longjmp).
    gop, fop = (62, 54) if store else (58, 50)
    words = struct.unpack_from(f'>{(T1 - T0) // 4}I', img, T0 - B)
    cands = [k for k, i in enumerate(words) if i >> 26 == fop and (i >> 21) & 31 == 14]
    hits = []
    for k in cands:
        base = (words[k] >> 16) & 31
        gs, fs = set(), set()
        for e in range(k, min(k + 80, len(words))):
            i = words[e]
            op, rt, ra = i >> 26, (i >> 21) & 31, (i >> 16) & 31
            if ra == base and op == gop and rt >= 14: gs.add(rt)
            if ra == base and op == fop and rt >= 14: fs.add(rt)
            if i == 0x4E800020: break
        if len(gs) == 18 and len(fs) == 18:
            s0 = k
            while s0 > 0 and words[s0 - 1] not in (0x4E800020, 0) and s0 > k - 40: s0 -= 1
            hits.append((T0 + 4 * s0, T0 + 4 * e))
    return hits
for name, st in (('setjmp', True), ('longjmp', False)):
    for s, e in scan(st):
        tail = [w(x) for x in range(e - 8, e + 4, 4)]
        print(f'{name}-shaped: {s:08X}..{e:08X} ({(e - s) // 4 + 1} instructions) last: ' + ' '.join(f'{x:08X}' for x in tail))
