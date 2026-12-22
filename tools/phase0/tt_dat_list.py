"""legomovie-nx Phase 0 (2026-12-22): lists the files of a TT Games DAT archive (info version -5) from its .HDR
(the DAT's info block, also stored at the DAT's end). Layout as measured on this disc: BE32 info size; LE int32
version (-5); LE32 file count; per file 16 bytes (offset >> 8, stored size, size, flags: low byte of the offset in the
top byte, packing in the low 24 bits: 0 stored, 3 DFLT chunks); LE32 node count; 12-byte name nodes (int16 next: a
file when <= 0, file = -next; uint16; int32 name offset; uint16 parent node; uint16); LE32 string block size; the
strings. Format knowledge cross-checked with LOTR's port notes (ref/lego-lord-of-the-rings-nx, read only); code
written fresh.
  python tools/phase0/tt_dat_list.py <GAME.HDR> [...] > list.tsv   (columns: archive, index, offset, stored, size,
  packing, path)"""
import struct, sys

for hp in sys.argv[1:]:
    h = open(hp, 'rb').read()
    ver, cnt = struct.unpack_from('<iI', h, 4)
    assert ver == -5, ver
    ents = [struct.unpack_from('<IIII', h, 12 + i * 16) for i in range(cnt)]
    t = 12 + cnt * 16
    nn = struct.unpack_from('<I', h, t)[0]
    nodes = [struct.unpack_from('<hHiHH', h, t + 4 + i * 12) for i in range(nn)]
    s0 = t + 4 + nn * 12 + 4
    def name(off):
        return h[s0 + off: h.index(b'\0', s0 + off)].decode('latin-1') if off >= 0 else ''
    paths = {}
    for i, (nxt, _, off, parent, _) in enumerate(nodes):
        if nxt <= 0 and i > 0:
            parts, p, guard = [name(off)], parent, 0
            while p > 0 and guard < 64:
                parts.append(name(nodes[p][2]))
                p = nodes[p][3]
                guard += 1
            paths[-nxt] = '/'.join(reversed(parts))
    arc = hp.rsplit('/', 1)[-1].rsplit('\\', 1)[-1].rsplit('.', 1)[0]
    for i, (o, st, sz, fl) in enumerate(ents):
        print(f'{arc}\t{i}\t{(o << 8) | (fl >> 24)}\t{st}\t{sz}\t{fl & 0xFFFFFF}\t{paths.get(i, "?")}')
