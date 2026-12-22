"""legomovie-nx Phase 0 (2026-12-22): unpacks a TT Games DAT file stored with packing 3 ("DFLT" chunks).

Measured on this disc: a packed file is a run of chunks, each 'DFLT', LE32 packed size, LE32 unpacked size (<= 0x8000),
then a DEFLATE bitstream in which block types 0 (stored) and 2 (dynamic Huffman) trade places. A file's chunks share
one window: a copy may reach back into an earlier chunk's output. (The swap and the shared window are as LOTR's port
notes describe them, ref/lego-lord-of-the-rings-nx docs/ultimate-rebase-timing.md, read only; this inflate is written
fresh from RFC 1951.) Pure Python: fine for Phase 0 scans, too slow for anything shipped.

  from tt_dflt import unpack; data = unpack(stored_bytes, size)
  python tools/phase0/tt_dflt.py <archive.DAT> <offset> <stored> <size> <out>
"""
import struct
import sys

_LBASE = [3, 4, 5, 6, 7, 8, 9, 10, 11, 13, 15, 17, 19, 23, 27, 31, 35, 43, 51, 59, 67, 83, 99, 115, 131, 163, 195,
          227, 258]
_LEXT = [0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 2, 2, 2, 2, 3, 3, 3, 3, 4, 4, 4, 4, 5, 5, 5, 5, 0]
_DBASE = [1, 2, 3, 4, 5, 7, 9, 13, 17, 25, 33, 49, 65, 97, 129, 193, 257, 385, 513, 769, 1025, 1537, 2049, 3073,
          4097, 6145, 8193, 12289, 16385, 24577]
_DEXT = [0, 0, 0, 0, 1, 1, 2, 2, 3, 3, 4, 4, 5, 5, 6, 6, 7, 7, 8, 8, 9, 9, 10, 10, 11, 11, 12, 12, 13, 13]
_CLORDER = [16, 17, 18, 0, 8, 7, 9, 6, 10, 5, 11, 4, 12, 3, 13, 2, 14, 1, 15]


class _Bits:
    __slots__ = ('d', 'p', 'bit', 'n')

    def __init__(self, d):
        self.d, self.p, self.bit, self.n = d, 0, 0, 0

    def get(self, k):
        while self.n < k:
            self.bit |= (self.d[self.p] if self.p < len(self.d) else 0) << self.n
            self.p += 1
            self.n += 8
        v = self.bit & ((1 << k) - 1)
        self.bit >>= k
        self.n -= k
        return v

    def align(self):
        drop = self.n & 7
        self.bit >>= drop
        self.n -= drop


def _table(lengths):
    # canonical Huffman: map (length, code) -> symbol, decoded bit by bit (codes are stored MSB first)
    t = {}
    code = 0
    for ln in range(1, 16):
        for sym, l in enumerate(lengths):
            if l == ln:
                t[(ln, code)] = sym
                code += 1
        code <<= 1
    return t, max(lengths) if lengths else 0


def _sym(b, tab):
    t, mx = tab
    code = 0
    for ln in range(1, mx + 1):
        code = (code << 1) | b.get(1)
        s = t.get((ln, code))
        if s is not None:
            return s
    raise ValueError('bad Huffman code')


_FIXED = None


def _inflate_chunk(src, out, swap=True):
    global _FIXED
    if _FIXED is None:
        _FIXED = (_table([8] * 144 + [9] * 112 + [7] * 24 + [8] * 8), _table([5] * 30))
    b = _Bits(src)
    while True:
        final = b.get(1)
        btype = b.get(2)
        if swap and btype in (0, 2):
            btype = 2 - btype
        if btype == 0:
            b.align()
            p = b.p - b.n // 8
            ln = struct.unpack_from('<H', src, p)[0]
            out += src[p + 4: p + 4 + ln]
            b.p, b.bit, b.n = p + 4 + ln, 0, 0
        elif btype in (1, 2):
            if btype == 1:
                lit, dist = _FIXED
            else:
                hlit, hdist, hclen = b.get(5) + 257, b.get(5) + 1, b.get(4) + 4
                cl = [0] * 19
                for i in range(hclen):
                    cl[_CLORDER[i]] = b.get(3)
                clt = _table(cl)
                lens = []
                while len(lens) < hlit + hdist:
                    s = _sym(b, clt)
                    if s < 16:
                        lens.append(s)
                    elif s == 16:
                        lens += [lens[-1]] * (3 + b.get(2))
                    elif s == 17:
                        lens += [0] * (3 + b.get(3))
                    else:
                        lens += [0] * (11 + b.get(7))
                lit, dist = _table(lens[:hlit]), _table(lens[hlit:])
            while True:
                s = _sym(b, lit)
                if s < 256:
                    out.append(s)
                elif s == 256:
                    break
                else:
                    s -= 257
                    ln = _LBASE[s] + b.get(_LEXT[s])
                    ds = _sym(b, dist)
                    dd = _DBASE[ds] + b.get(_DEXT[ds])
                    start = len(out) - dd
                    if dd >= ln:
                        out += out[start:start + ln]
                    else:
                        for k in range(ln):
                            out.append(out[start + k])
        else:
            raise ValueError('reserved block type')
        if final:
            return


def unpack(stored, size):
    out = bytearray()
    p = 0
    while p < len(stored):
        tag, zs, us = struct.unpack_from('<4sII', stored, p)
        if tag != b'DFLT':
            raise ValueError(f'chunk tag {tag!r} at {p}')
        body = stored[p + 12: p + 12 + zs]
        before = len(out)
        if zs == us:
            out += body
        else:
            _inflate_chunk(body, out)
        if len(out) - before != us:
            raise ValueError(f'chunk at {p}: {len(out) - before} bytes, header says {us}')
        p += 12 + zs
    if len(out) != size:
        raise ValueError(f'{len(out)} bytes, entry says {size}')
    return bytes(out)


if __name__ == '__main__':
    arc, off, st, sz, dst = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
    with open(arc, 'rb') as f:
        f.seek(off)
        data = unpack(f.read(st), sz)
    open(dst, 'wb').write(data)
    print(f'{dst}: {len(data)} bytes')
