"""legomovie-nx Phase 0 (2026-12-22): prints the title ID and name from the XDBF (SPA) resource inside a dumped XEX
image (tools/phase0/xex_unpack.c). The resource address comes from the XEX's resource_info header.
  python tools/phase0/xdbf_title.py <default.xex> <image.bin>"""
import struct, sys

xex = open(sys.argv[1], 'rb').read()
img = open(sys.argv[2], 'rb').read()
nhdr = struct.unpack_from('>I', xex, 20)[0]
for i in range(nhdr):
    key, val = struct.unpack_from('>II', xex, 0x18 + i * 8)
    if key == 0x2FF:
        size = struct.unpack_from('>I', xex, val)[0]
        for o in range(val + 4, val + size, 16):
            name = xex[o:o + 8].split(b'\0')[0].decode()
            addr, length = struct.unpack_from('>II', xex, o + 8)
            print(f'resource {name}: {addr:#x} +{length:#x}')
            d = img[addr - 0x82000000: addr - 0x82000000 + length]
            if d[:4] != b'XDBF':
                print('  not XDBF'); continue
            _, _, ecount, eused, fcount, fused = struct.unpack_from('>4sIIIII', d, 0)
            base = 0x18 + ecount * 18 + fcount * 8
            for e in range(eused):
                ns, eid, off, sz = struct.unpack_from('>HQII', d, 0x18 + e * 18)
                blob = d[base + off: base + off + sz]
                if blob[:4] == b'XTHD':
                    tid = struct.unpack_from('>I', blob, 12)[0]
                    print(f'  XTHD title id {tid:08X}')
                if blob[:4] == b'XSTR' and eid == 1:  # language 1 = English
                    cnt = struct.unpack_from('>H', blob, 12)[0]
                    p = 14
                    for _ in range(cnt):
                        sid, sl = struct.unpack_from('>HH', blob, p)
                        s = blob[p + 4:p + 4 + sl].decode('utf-8', 'replace')
                        if sid == 0x8000:
                            print(f'  English title name (string 0x8000): {s}')
                        p += 4 + sl
