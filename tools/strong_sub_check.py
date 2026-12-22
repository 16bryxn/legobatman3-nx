"""legomovie-nx (2026-12-22): strong guest-function symbols outside the generated code.

The generated functions are weak (app/generated/renut_pch.h: `__attribute__((weak, noinline))`), so a strong
`sub_8XXXXXXX` (or `__imp__sub_8XXXXXXX`) defined in a hand-written source silently replaces the game's function at
that address. The base carries such definitions for other titles (Katamari, Banjo, NFS:MW...); most are gated off, but
one left on at an address that is also a LEGO function would run another game's code there with no warning. Run
after a build and before any run: every strong definition at a LEGO function start must be one written for LEGO.

  python tools/strong_sub_check.py [--build app/out/pc] [--gen app/generated] [--nm <llvm-nm>]

Prints each strong definition (symbol, object) and whether a LEGO function starts at its address; then every strong
definition, named or not, of a symbol the generated objects define weak (a named hook such as
`REX_HOOK_RAW(rex_princeton_digital__...)` replaces a generated function too). Exit 1 if either list is not empty.
"""
import argparse
import collections
import glob
import os
import re
import subprocess
import sys

sys.dont_write_bytecode = True
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SYM = re.compile(r'^(?:__imp__)?sub_(8[0-9A-F]{7})$')


def lego_starts(gen):
    """Every function the generator emitted (dead_ctx_defs.NAMED_HEAD's form: `DEFINE_REX_FUNC(sub_8XXXXXXX) {`)."""
    head = re.compile(r'^DEFINE_REX_FUNC\((?:__imp__)?sub_(8[0-9A-F]{7})\) \{$')
    starts = set()
    for path in glob.glob(os.path.join(gen, '*_recomp.*.cpp')):
        for line in open(path, encoding='utf-8', errors='replace'):
            m = head.match(line)
            if m:
                starts.add(int(m.group(1), 16))
    return starts


def nm_defined(nm, objs, root):
    """(object, type letter, symbol) of every defined symbol, 64 objects per llvm-nm call."""
    for i in range(0, len(objs), 64):
        out = subprocess.run([nm, '--defined-only', '--print-file-name'] + objs[i:i + 64], capture_output=True,
                             text=True, errors='replace').stdout
        for line in out.splitlines():
            parts = line.rsplit(' ', 2)
            if len(parts) != 3:
                continue
            yield os.path.relpath(parts[0].rsplit(':', 1)[0], root), parts[1], parts[2]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--build', default=os.path.join(ROOT, 'app', 'out', 'pc'))
    ap.add_argument('--gen', default=os.path.join(ROOT, 'app', 'generated'))
    ap.add_argument('--nm', default='C:/devkitPro/msys2/clang64/bin/llvm-nm.exe')
    a = ap.parse_args()
    every = glob.glob(os.path.join(a.build, '**', '*.obj'), recursive=True) + glob.glob(
        os.path.join(a.build, '**', '*.o'), recursive=True)
    is_gen = lambda p: '/generated/' in p.replace(os.sep, '/')
    objs = [p for p in every if not is_gen(p)]
    gen_objs = [p for p in every if is_gen(p)]
    print('strong_sub_check: %d non-generated objects, %d generated' % (len(objs), len(gen_objs)))
    # Every weak symbol the generated code defines (sub_X and the named functions alike): a strong definition of the
    # same name elsewhere replaces it at link time with no warning.
    weak_gen = set(name for _, kind, name in nm_defined(a.nm, gen_objs, a.build) if kind in 'WV')
    print('strong_sub_check: %d weak symbols defined by the generated code' % len(weak_gen))
    found = collections.defaultdict(list)
    overrides = []
    for obj, kind, name in nm_defined(a.nm, objs, a.build):
        # Uppercase type letters other than W/V (weak) are strong global definitions.
        if not (kind.isupper() and kind not in 'WVU'):
            continue
        m = SYM.match(name)
        if m:
            found[int(m.group(1), 16)].append((name, kind, obj))
        if name in weak_gen:
            overrides.append((name, kind, obj))
    starts = lego_starts(a.gen)
    print('strong_sub_check: %d LEGO function starts named in the generated code' % len(starts))
    clash = 0
    for addr in sorted(found):
        hit = addr in starts
        clash += hit
        for name, kind, obj in found[addr]:
            print('%s %-24s %s %s' % ('LEGO-FUNCTION' if hit else 'no-lego-func ', name, kind, obj))
    print('strong_sub_check: %d strong addresses, %d at a LEGO function start (each must be written for LEGO)' % (
        len(found), clash))
    for name, kind, obj in sorted(overrides):
        print('OVERRIDES-GENERATED %-40s %s %s' % (name, kind, obj))
    print('strong_sub_check: %d strong definitions override a weak generated symbol (each must be meant for LEGO)' %
          len(overrides))
    return 1 if clash or overrides else 0


if __name__ == '__main__':
    sys.exit(main())
