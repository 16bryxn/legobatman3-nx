"""madden17-nx (2026-12-15): code pointers stored in data that land *inside* a registered function.

pointer_fixpoint.py looks only at the gaps between registered functions, and built_ptr_scan.py only at addresses
built in code (lis + addi/ori). Neither sees a data word that points into the middle of a function the generator
already has, which happens when a this-adjusting thunk falls into the tail branch the vtable names:

    825610E8  addi r3,r3,-16
    825610EC  b    825610F0       <- the generator makes 825610E8..825610F7 one function
    825610F0  b    8255C8F0       <- the vtable at 820021A0 holds 825610F0: "[FATAL] Call to ... unregistered"

For every aligned word outside .text whose value is a 4-byte-aligned .text address that no registered function starts
at, it prints the target and its references. "table" marks a reference with two or more registered function starts
among its four neighbours (a vtable or callback table: the case that matters); "term" marks a target right after an
unconditional branch, blr, bctr or zero padding. Exception scope tables (C++ EH state maps with -1 states, SEH
{begin, end, handler, target} records after `mr r8,r8`) and high-entropy data also reach .text addresses: those are
labels or noise, not call targets.

python tools/interior_ptr_scan.py [--image out/renut_image.bin] [--init app/generated/renut_init.cpp]
    [--text 82500000:843D4C10] [--all]
"""
import argparse, re, struct

BASE = 0x82000000


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--image', default='out/renut_image.bin')
    ap.add_argument('--init', default='app/generated/renut_init.cpp')
    ap.add_argument('--text', default='82500000:843D4C10')
    ap.add_argument('--all', action='store_true', help='print every target, not only table ones')
    a = ap.parse_args()
    img = open(a.image, 'rb').read()
    t0, t1 = (int(x, 16) for x in a.text.split(':'))
    starts = set(int(m.group(1), 16) for m in re.finditer(r'\{ 0x([0-9A-F]{8}), ', open(a.init, errors='replace').read()))
    n = len(img) // 4
    words = struct.unpack('>%dI' % n, img[:n * 4])
    w = lambda addr: words[(addr - BASE) // 4]

    def term(x):
        return (x >> 26 == 18 and not x & 1) or x in (0x4E800020, 0x4E800420, 0)

    hits = {}
    for i, v in enumerate(words):
        addr = BASE + 4 * i
        if t0 <= addr < t1:
            continue
        if t0 <= v < t1 and not v & 3 and v not in starts:
            hits.setdefault(v, []).append(addr)
    tables = 0
    for t in sorted(hits):
        refs = hits[t]
        tab = any(sum(w(r + d) in starts for d in (-8, -4, 4, 8) if BASE <= r + d < BASE + 4 * n) >= 2 for r in refs)
        tables += tab
        if tab or a.all:
            print('%08X %-5s %-4s prev %08X insn %08X refs %s' % (t, 'table' if tab else '', 'term' if term(w(t - 4)) else '',
                                                                 w(t - 4), w(t), ','.join('%08X' % r for r in refs[:6])))
    print('interior_ptr_scan: %d data words reach %d .text addresses no function starts at; %d of them from '
          'function-pointer tables' % (sum(len(r) for r in hits.values()), len(hits), tables))


if __name__ == '__main__':
    main()
