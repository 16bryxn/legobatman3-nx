#!/usr/bin/env python3
"""legobatman3-nx (2026-12-24, legomovie-nx's tools/renut_hook_remap_legomovie.py: the same rewrite, from LEGO Movie's
placements to LEGO Batman 3's; a line tagged by legomovie-nx is found by the Katamari function its tag names).
legomovie-nx (2026-12-22): moves Renut's hook table (app/src/renut_engine/gpu/d3d/hooks/*.cpp and gpu/guest/*.cpp, at
Beautiful Katamari's addresses, XDK 2.0.5632) to The LEGO Movie Videogame's functions (XDK 2.0.21256, D3D not LTCG).
Adapted from ncaa14-nx's tools/renut_hook_remap_ncaa14.py (D:/ncaa14/ncaa14-nx, GPL-3.0, the same base project): the
same line rewrite, one source (the map holds every placement with its evidence), and a line the base already leaves
unhooked (keyed by N&B's address) is touched only when the map names it.

Source: tools/renut_hook_map_lb3.txt (legomovie-nx: tools/renut_hook_map_legomovie.txt), `<Katamari sub> <LEGO address or -> <evidence>` (`-` = leave unhooked). An
evidence text with `[hook=NAME]` binds that handler in place of the line's own (the later XDK's forms, e.g.
D3D_LockSurface_unused_hook). A bound line of the base missing from the map stops the tool (nothing written), as does an
address taken twice. A rewritten line names its Katamari function in its tag, so a rerun maps the same line again (a
rerun changes nothing).

  python -I tools/renut_hook_remap_lb3.py [--dry-run]
"""
import argparse
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIRS = [os.path.join(ROOT, 'app', 'src', 'renut_engine', 'gpu', 'd3d', 'hooks'),
        os.path.join(ROOT, 'app', 'src', 'renut_engine', 'gpu', 'guest')]
LINE = re.compile(r'^(\s*)BANJO_RENUT_(UNHOOKED_)?(HOOK|HOOK_SHARED|HOOK_RAW|HOOK_RAW_SHARED)\((sub_[0-9A-F]{8})'
                  r'(?:,\s*([A-Za-z0-9_<>:]+))?\)(.*)$')
TAG = '// legobatman3-nx:'
TAGS = r'// (?:legomovie-nx|legobatman3-nx):'


def load():
    hand = {}
    for line in open(os.path.join(ROOT, 'tools', 'renut_hook_map_lb3.txt'), encoding='utf-8'):
        if not line.strip() or line.startswith('#'):
            continue
        kat, game, why = line.split(None, 2)
        why = why.strip()
        form = re.search(r'\[hook=([A-Za-z0-9_<>:]+)\]', why)
        why = re.sub(r'\s*\[(hook=[A-Za-z0-9_<>:]+|raw)\]', '', why)
        hand[kat] = (None if game == '-' else f'sub_{game[-8:].upper()}', why, form.group(1) if form else None)
    return hand


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--dry-run', action='store_true')
    a = ap.parse_args()
    hand = load()
    used = {}
    report = []
    errors = []
    counts = {'hooked': 0, 'unhooked': 0}
    writes = []
    seen = set()
    for d in DIRS:
        for name in sorted(os.listdir(d)):
            if not name.endswith('.cpp'):
                continue
            path = os.path.join(d, name)
            text = open(path, encoding='utf-8', newline='').read()
            nl = '\r\n' if '\r\n' in text else '\n'
            lines = text.split(nl)
            changed = False
            for k, line in enumerate(lines):
                m = LINE.match(line)
                if not m:
                    continue
                indent, was_unhooked, kind, kat, handler, rest = m.groups()
                done = re.search(TAGS + r' (?:Katamari|N&B) (sub_[0-9A-F]{8})', rest)
                if done:
                    kat = done.group(1)
                elif was_unhooked and kat not in hand:
                    continue  # the base's own unhooked lines (no counterpart in Katamari) the map does not name
                who = 'N&B' if was_unhooked and not done or (done and 'N&B' in done.group(0)) else 'Katamari'
                if kat not in hand:
                    errors.append(f'{name}:{k + 1}: {kat} is bound in the base but not in the map')
                    continue
                seen.add(kat)
                target, why, form = hand[kat]
                if target and target in used:
                    errors.append(f'{name}:{k + 1}: {target} already taken by {used[target]}')
                    continue
                base_kind = {'HOOK_SHARED': 'HOOK', 'HOOK_RAW_SHARED': 'HOOK_RAW'}.get(kind, kind)
                raw = base_kind == 'HOOK_RAW'
                h = form or handler
                rest = re.split(r'  ' + TAGS, rest)[0]
                if target:
                    used[target] = kat
                    counts['hooked'] += 1
                    new = (f'{indent}BANJO_RENUT_HOOK_RAW({target}){rest}' if raw else
                           f'{indent}BANJO_RENUT_HOOK({target}, {h}){rest}')
                    new += f'  {TAG} {who} {kat}, {why}'
                else:
                    counts['unhooked'] += 1
                    new = (f'{indent}BANJO_RENUT_UNHOOKED_HOOK_RAW({kat}){rest}' if raw else
                           f'{indent}BANJO_RENUT_UNHOOKED_HOOK({kat}, {handler}){rest}')
                    new += f'  {TAG} {who} {kat}, not hooked ({why})'
                report.append(f'{name:16s} {kat} -> {target or "-":12s} {h or "(raw)"}: {why}')
                if new != line:
                    lines[k] = new
                    changed = True
            if changed:
                writes.append((path, nl.join(lines)))
    missing = sorted(set(hand) - seen)
    for kat in missing:
        errors.append(f'map line {kat} names no hook line')
    if errors:
        print('\n'.join(errors))
        print('nothing written')
        return 1
    if not a.dry_run:
        for path, text in writes:
            open(path, 'w', encoding='utf-8', newline='').write(text)
    os.makedirs(os.path.join(ROOT, 'out', 'renut_map'), exist_ok=True)
    out = os.path.join(ROOT, 'out', 'renut_map', 'remap_report_lb3.txt')
    open(out, 'w', encoding='utf-8').write('\n'.join(report) + '\n')
    print(counts, f'{len(writes)} files', '(dry run)' if a.dry_run else '', 'report:', out)
    return 0


if __name__ == '__main__':
    sys.exit(main())
