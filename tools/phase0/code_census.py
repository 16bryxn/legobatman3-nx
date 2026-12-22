"""legomovie-nx Phase 0 (2026-12-22): static census of the code in a dumped XEX image, for the recompiler-fit
questions of docs/00-feasibility.md. Written fresh for this port; the questions come from LOTR's feasibility study
(the jump-table instruction order, exception-handler words, the inline table after bctr) and the playbook.

  python tools/phase0/code_census.py <image.bin> [--dump-jt <file>]

Reports:
  1. Every bctr in .text: the register chain behind its mtctr (load kind lwzx / lhzx / lbzx, the order the table
     address halves and the index scale appear in), whether a cmplwi bound precedes it, and whether the words right
     after the bctr are a table (inline table) rather than code.
  2. The two words before each .pdata function start: exception-handler words (addresses into .text), zero padding.
  3. .text not covered by .pdata: total bytes, zero padding, and gaps holding code, classified as the compiler's
     register save/restore helpers (__savegprlr / __restgprlr / __savefpr / __restfpr / __savevmx / __restvmx: runs of
     std / ld / stfd / lfd / stvx / lvx with no prologue) or other code.
"""
import collections
import struct
import sys

img = open(sys.argv[1], 'rb').read()
BASE = 0x82000000
pe = struct.unpack_from('<I', img, 0x3C)[0]
nsec = struct.unpack_from('<H', img, pe + 6)[0]
opt = struct.unpack_from('<H', img, pe + 20)[0]
secs = {}
for i in range(nsec):
    o = pe + 24 + opt + i * 40
    name = img[o:o + 8].split(b'\0')[0].decode()
    vsize, va = struct.unpack_from('<II', img, o + 8)
    secs[name] = (BASE + va, vsize)
T0, TS = secs['.text']
T1 = T0 + TS
P0, PS = secs['.pdata']


def w(a):
    return struct.unpack_from('>I', img, a - BASE)[0]


funcs = []
for i in range(PS // 8):
    b, x = struct.unpack_from('>II', img, P0 - BASE + i * 8)
    if b:
        funcs.append((b, ((x >> 8) & 0x3FFFFF) * 4, (x >> 31) & 1))
funcs.sort()
starts = {f[0] for f in funcs}


def op(i):
    return i >> 26


def xo(i):
    return (i >> 1) & 0x3FF


def rt(i):
    return (i >> 21) & 31


def ra(i):
    return (i >> 16) & 31


def rb(i):
    return (i >> 11) & 31


def kind(i):
    o = op(i)
    if i == 0x4E800420: return 'bctr'
    if o == 15: return 'lis' if ra(i) == 0 else 'addis'
    if o == 14: return 'addi'
    if o == 21: return 'rlwinm'
    if o == 10: return 'cmplwi'
    if o == 16: return 'bc'
    if o == 31:
        x = xo(i)
        return {23: 'lwzx', 279: 'lhzx', 87: 'lbzx', 266: 'add', 467: 'mtspr', 339: 'mfspr'}.get(x, 'x31')
    if o == 32: return 'lwz'
    return 'other'


def plausible_code(i):
    # A crude "is this an instruction" test: primary opcodes that never start real code here are 0 (zero word / data),
    # 1, 5, 6, 57, 60, 61 (unused on Xenon outside VMX128 encodings, which are opcode 4/5/6). Table entries of a
    # jump table are .text addresses (0x82xxxxxx = primary opcode 32, lwz) or small offsets (opcode 0).
    return i != 0 and not (T0 <= i < T1)


jt = collections.Counter()
orders = collections.Counter()
inline_tables = 0
inline_examples = []
bounded = 0
bctr_total = 0
jt_rows = []
for f0, flen, _ in funcs:
    for a in range(f0, f0 + flen, 4):
        if w(a) != 0x4E800420:
            continue
        bctr_total += 1
        # backward window inside the function
        seq = []
        b = a - 4
        while b >= max(f0, a - 4 * 24):
            seq.append((b, w(b)))
            b -= 4
        mt = next(((ad, i) for ad, i in seq if kind(i) == 'mtspr' and ((i >> 11) & 0x3FF) == (9 << 5)), None)
        if not mt:
            jt['bctr without mtctr in window'] += 1
            continue
        reg = rt(mt[1])
        chain = []
        load = None
        for ad, i in seq:
            if ad >= mt[0]:
                continue
            k = kind(i)
            if k in ('lwzx', 'lhzx', 'lbzx', 'add', 'lis', 'addi', 'rlwinm', 'cmplwi', 'lwz'):
                chain.append(k)
            if load is None and k in ('lwzx', 'lhzx', 'lbzx') :
                load = k
            if k == 'cmplwi':
                break
        if load is None:
            # mtctr of a loaded pointer (vtable / function pointer call through bctr): not a table
            jt['bctr: indirect call / tail call (no indexed load)'] += 1
            continue
        if 'cmplwi' in chain:
            bounded += 1
        jt[f'table: {load}'] += 1
        fwd = [k for k in reversed(chain) if k in ('lis', 'addi', 'rlwinm', load)]
        orders[' '.join(fwd[-4:])] += 1
        nxt = w(a + 4)
        if a + 4 < f0 + flen and (T0 <= nxt < T1 or (load != 'lwzx' and op(nxt) == 0)):
            inline_tables += 1
            if len(inline_examples) < 5:
                inline_examples.append(f'{a:08X}')
        jt_rows.append(f'{a:08X}\t{f0:08X}\t{load}\t{" ".join(fwd[-4:])}')

print(f'.text {T0:#x}-{T1:#x}; .pdata functions {len(funcs)}')
print(f'bctr sites in .pdata functions: {bctr_total}')
for k, v in jt.most_common():
    print(f'  {k}: {v}')
print(f'  tables with a cmplwi bound in the window: {bounded}')
print(f'  tables whose next word after bctr is table data (inline table): {inline_tables}  e.g. {inline_examples}')
print('  forward order of the table chain (last four of lis / addi / rlwinm / load):')
for k, v in orders.most_common(8):
    print(f'    {v:6d}  {k}')

# 2. words before function starts
pre = collections.Counter()
handlers = collections.Counter()
for f0, flen, ex in funcs:
    for off in (8, 4):
        x = w(f0 - off)
        if T0 <= x < T1:
            pre[f'-{off}: .text address'] += 1
            handlers[x] += 1
        elif x == 0:
            pre[f'-{off}: zero'] += 1
print('words before function starts:', dict(pre))
print('distinct handler addresses:', len(handlers), ' top:', ', '.join(f'{a:08X} x{n}' for a, n in handlers.most_common(4)))
print('functions with the .pdata exception flag:', sum(f[2] for f in funcs))

# 3. .text not covered by .pdata
covered = bytearray(TS // 4 + 1)
for f0, flen, _ in funcs:
    for a in range(max(f0, T0), min(f0 + flen, T1), 4):
        covered[(a - T0) // 4] = 1
gaps = []
a = T0
while a < T1:
    if covered[(a - T0) // 4]:
        a += 4
        continue
    g0 = a
    while a < T1 and not covered[(a - T0) // 4]:
        a += 4
    gaps.append((g0, a))
zero = code = 0
helper_runs = collections.Counter()
other_code = []
for g0, g1 in gaps:
    words = [w(x) for x in range(g0, g1, 4)]
    nz = [x for x in words if x]
    zero += 4 * (len(words) - len(nz))
    if not nz:
        continue
    code += 4 * len(nz)
    ops = collections.Counter()
    for i in nz:
        o = op(i)
        if o == 62: ops['std'] += 1
        elif o == 58: ops['ld'] += 1
        elif o == 54: ops['stfd'] += 1
        elif o == 50: ops['lfd'] += 1
        elif o == 31 and xo(i) == 231: ops['stvx'] += 1
        elif o == 31 and xo(i) == 103: ops['lvx'] += 1
        elif o == 4 and (i & 0x7F3) in (0x1C3, 0x0C3): ops['stvx128/lvx128'] += 1
        elif o == 14: ops['li/addi'] += 1
        elif i in (0x4E800020,): ops['blr'] += 1
        else: ops['other'] += 1
    main = ops.most_common(1)[0][0]
    if ops['other'] <= max(2, len(nz) // 10) and main != 'other':
        helper_runs[main] += 1
    else:
        other_code.append((g0, g1, len(nz)))
print(f'.text not in .pdata: {sum(g1 - g0 for g0, g1 in gaps)} bytes in {len(gaps)} gaps; zero {zero}; non-zero {code}')
print('  gaps that are save/restore helper runs (no prologue), by main instruction:', dict(helper_runs))
print(f'  gaps holding other code/data: {len(other_code)} ({sum(n for _, _, n in other_code) * 4} bytes); largest:',
      ', '.join(f'{g0:08X}+{(g1 - g0):#x}' for g0, g1, _ in sorted(other_code, key=lambda t: -t[2])[:6]))
if '--dump-jt' in sys.argv:
    open(sys.argv[sys.argv.index('--dump-jt') + 1], 'w').write('\n'.join(jt_rows) + '\n')
    open(sys.argv[sys.argv.index('--dump-jt') + 1] + '.gaps', 'w').write(
        ''.join(f'{g0:08X}\t{g1 - g0}\t{n}\n' for g0, g1, n in other_code))
