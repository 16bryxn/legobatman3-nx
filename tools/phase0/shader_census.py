"""legomovie-nx Phase 0 (2026-12-22): counts the Xenos shader containers (0x102A11xx, tools/renut_shader_dump.py's
header checks, from ncaa14-nx) in the disc's TT DAT archives and the executable image. Unpacks DFLT files with
tools/phase0/tt_dflt.py. Distinct shaders are named by xxh3_64 of the container as it sits in the file (header +
microcode); LOTR's notes say TT's files put a 4-byte microcode-size word between the two, which the console's names
leave out (checked here: --check-gap reports how many containers have it).
  python tools/phase0/shader_census.py <dat_files.tsv> <game dir> <image.bin> [--ext .360_shaders,.gsc,.ghg]"""
import collections, os, struct, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from renut_shader_dump import find_shader_headers
from tt_dflt import unpack
import xxhash

tsv, game, image = sys.argv[1:4]
exts = tuple(sys.argv[sys.argv.index('--ext') + 1].split(',')) if '--ext' in sys.argv else ('.360_shaders', '.gsc', '.ghg')
rows = [l.rstrip('\n').split('\t') for l in open(tsv)]
fh = {}
seen = {}
per_ext = collections.defaultdict(lambda: [0, 0, collections.Counter()])  # files, containers, new distinct by kind
gap_words = 0
def scan(data, ext):
    global gap_words
    pe = per_ext[ext]
    for h in find_shader_headers(data, aligned=False):
        virt, phys = struct.unpack_from('>II', data, h + 4)
        blob = data[h:h + virt + phys]
        kind = 'ps' if data[h + 3] == 0 else 'vs'
        if h + virt + 4 <= len(data) and struct.unpack_from('>I', data, h + virt)[0] == phys:
            gap_words += 1
        pe[1] += 1
        k = xxhash.xxh3_64_hexdigest(blob)
        if k not in seen:
            seen[k] = kind
            pe[2][kind] += 1
scan(open(image, 'rb').read(), 'default.xex image')
per_ext['default.xex image'][0] = 1
todo = [r for r in rows if r[6].lower().endswith(exts)]
for i, r in enumerate(todo):
    arc, off, st, sz, pk = r[0], int(r[2]), int(r[3]), int(r[4]), r[5]
    f = fh.setdefault(arc, open(os.path.join(game, arc + '.DAT'), 'rb'))
    f.seek(off)
    d = f.read(st)
    d = unpack(d, sz) if pk == '3' else d
    ext = '.' + r[6].rsplit('.', 1)[-1].lower()
    per_ext[ext][0] += 1
    scan(d, ext)
    if i % 200 == 0:
        print(f'{i}/{len(todo)} distinct {len(seen)}', flush=True)
for ext, (nf, nc, new) in per_ext.items():
    print(f'{ext:20s} files {nf:6d} containers {nc:7d} distinct new: vs {new["vs"]} ps {new["ps"]}')
c = collections.Counter(seen.values())
print(f'total distinct {len(seen)} (vs {c["vs"]}, ps {c["ps"]}); containers with a microcode-size word after the header: {gap_words}')
open(os.path.join(os.path.dirname(tsv), 'shader_names.txt'), 'w').write(''.join(f'{v}_{k}\n' for k, v in sorted(seen.items())))
