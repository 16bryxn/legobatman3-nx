// legomovie-nx (2026-12-22): every shader container in the game's archives (GAME.HDR/.DAT, GAME0, GAME1), written as
// <out>/{vs,ps}_<xxh3_64 of the container>.bin, the names Renut's shader cache is built from (tools/renut_shader_dump.py).
// The idea, and the archive facts it starts from, are lego-lord-of-the-rings-nx's (docs/ultimate-rebase-timing.md, "Every
// shader without playing every level"); this file is written anew, its inflater from RFC 1951.
//
// The archives (The LEGO Movie Videogame, read from the files):
//   - GAMEn.HDR: a big-endian size, then little endian: info version -5, the file count, 16 bytes a file (offset >> 8,
//     stored size, size, a word whose low byte is the packing and whose high byte is the offset's low 8 bits), then
//     the name tree (not needed here: every file is scanned).
//   - Packing 0: stored. Packing 3: "DFLT" chunks, each 'DFLT', stored size, size (32 KB at most), then raw DEFLATE with
//     block types 0 and 2 swapped (a stored block is type 2, a dynamic one 0); a chunk whose stored size is its size is
//     kept as it is. A file's chunks share one window: a copy reaches into the chunks before it.
//   - A container in the models stores a 4-byte word (the microcode's size) between its header and its microcode;
//     D3DDevice_Create*Shader receives the two parts joined without it.
// No game data leaves the player's machine: the output goes into out/ (never committed or packaged).
//
//   tt_dat_shaders <game folder> <out folder>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <string>
#include <unordered_set>
#include <vector>

#define XXH_INLINE_ALL
#include "xxhash.h"

namespace {

using u8 = uint8_t;
using u32 = uint32_t;

// ---- inflate (RFC 1951), TT's block types ----
struct Bits {
  const u8 *p, *end;
  u32 buf = 0, cnt = 0;
  bool bad = false;
  u32 Need(u32 n) {
    while (cnt < n) {
      if (p >= end) {
        bad = true;
        return 0;
      }
      buf |= u32(*p++) << cnt;
      cnt += 8;
    }
    const u32 v = buf & ((1u << n) - 1u);
    buf >>= n;
    cnt -= n;
    return v;
  }
};

struct Huff {
  uint16_t count[16];
  uint16_t symbol[320];
  bool Build(const u8 *lengths, int n) {
    std::memset(count, 0, sizeof(count));
    for (int i = 0; i < n; ++i)
      ++count[lengths[i]];
    count[0] = 0;
    int left = 1;
    for (int len = 1; len < 16; ++len) {
      left = (left << 1) - count[len];
      if (left < 0)
        return false;
    }
    uint16_t offs[16];
    offs[1] = 0;
    for (int len = 1; len < 15; ++len)
      offs[len + 1] = uint16_t(offs[len] + count[len]);
    for (int i = 0; i < n; ++i)
      if (lengths[i])
        symbol[offs[lengths[i]]++] = uint16_t(i);
    return true;
  }
  int Decode(Bits &b) const {
    int code = 0, first = 0, index = 0;
    for (int len = 1; len < 16; ++len) {
      code |= int(b.Need(1));
      if (b.bad)
        return -1;
      const int c = count[len];
      if (code - c < first)
        return symbol[index + (code - first)];
      index += c;
      first += c;
      first <<= 1;
      code <<= 1;
    }
    return -1;
  }
};

const uint16_t kLenBase[29] = {3, 4, 5, 6, 7, 8, 9, 10, 11, 13, 15, 17, 19, 23, 27, 31,
                               35, 43, 51, 59, 67, 83, 99, 115, 131, 163, 195, 227, 258};
const uint16_t kLenExtra[29] = {0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 2, 2, 2, 2, 3, 3, 3, 3, 4, 4, 4, 4, 5, 5, 5, 5, 0};
const uint16_t kDistBase[30] = {1, 2, 3, 4, 5, 7, 9, 13, 17, 25, 33, 49, 65, 97, 129,
                                193, 257, 385, 513, 769, 1025, 1537, 2049, 3073, 4097, 6145, 8193, 12289, 16385, 24577};
const uint16_t kDistExtra[30] = {0, 0, 0, 0, 1, 1, 2, 2, 3, 3, 4, 4, 5, 5, 6, 6, 7, 7, 8, 8, 9, 9, 10, 10, 11, 11, 12, 12, 13, 13};

bool Codes(Bits &b, std::vector<u8> &out, const Huff &lit, const Huff &dist) {
  for (;;) {
    int sym = lit.Decode(b);
    if (sym < 0)
      return false;
    if (sym < 256) {
      out.push_back(u8(sym));
    } else if (sym == 256) {
      return true;
    } else {
      sym -= 257;
      if (sym >= 29)
        return false;
      const u32 len = kLenBase[sym] + b.Need(kLenExtra[sym]);
      const int ds = dist.Decode(b);
      if (ds < 0 || ds >= 30)
        return false;
      const u32 d = kDistBase[ds] + b.Need(kDistExtra[ds]);
      if (b.bad || d > out.size())
        return false;
      size_t from = out.size() - d;
      for (u32 i = 0; i < len; ++i)
        out.push_back(out[from + i]);
    }
  }
}

// Appends one chunk's decoded bytes to 'out' (whose earlier bytes are the window).
bool InflateTT(const u8 *src, size_t n, std::vector<u8> &out) {
  Bits b{src, src + n};
  static Huff fixed_lit, fixed_dist;
  static bool fixed_ready = false;
  if (!fixed_ready) {
    u8 l[288];
    int i = 0;
    for (; i < 144; ++i) l[i] = 8;
    for (; i < 256; ++i) l[i] = 9;
    for (; i < 280; ++i) l[i] = 7;
    for (; i < 288; ++i) l[i] = 8;
    fixed_lit.Build(l, 288);
    for (i = 0; i < 30; ++i) l[i] = 5;
    fixed_dist.Build(l, 30);
    fixed_ready = true;
  }
  u32 last;
  do {
    last = b.Need(1);
    u32 type = b.Need(2);
    if (b.bad)
      return false;
    if (type == 0)
      type = 2;  // TT: 0 is dynamic, 2 stored
    else if (type == 2)
      type = 0;
    if (type == 0) {
      b.buf = 0;
      b.cnt = 0;
      if (b.end - b.p < 4)
        return false;
      const u32 len = b.p[0] | b.p[1] << 8, nlen = b.p[2] | b.p[3] << 8;
      b.p += 4;
      if (len != (~nlen & 0xFFFFu) || u32(b.end - b.p) < len)
        return false;
      out.insert(out.end(), b.p, b.p + len);
      b.p += len;
    } else if (type == 1) {
      if (!Codes(b, out, fixed_lit, fixed_dist))
        return false;
    } else if (type == 2) {
      const u32 nlen = b.Need(5) + 257, ndist = b.Need(5) + 1, ncode = b.Need(4) + 4;
      if (b.bad || nlen > 286 || ndist > 30)
        return false;
      static const u8 order[19] = {16, 17, 18, 0, 8, 7, 9, 6, 10, 5, 11, 4, 12, 3, 13, 2, 14, 1, 15};
      u8 lengths[320] = {};
      for (u32 i = 0; i < ncode; ++i)
        lengths[order[i]] = u8(b.Need(3));
      Huff lencode, lit, dist;
      if (b.bad || !lencode.Build(lengths, 19))
        return false;
      u32 idx = 0;
      while (idx < nlen + ndist) {
        const int sym = lencode.Decode(b);
        if (sym < 0)
          return false;
        if (sym < 16) {
          lengths[idx++] = u8(sym);
        } else {
          u8 v = 0;
          u32 rep;
          if (sym == 16) {
            if (!idx)
              return false;
            v = lengths[idx - 1];
            rep = 3 + b.Need(2);
          } else if (sym == 17) {
            rep = 3 + b.Need(3);
          } else {
            rep = 11 + b.Need(7);
          }
          if (b.bad || idx + rep > nlen + ndist)
            return false;
          while (rep--)
            lengths[idx++] = v;
        }
      }
      if (!lit.Build(lengths, int(nlen)) || !dist.Build(lengths + nlen, int(ndist)))
        return false;
      if (!Codes(b, out, lit, dist))
        return false;
    } else {
      return false;
    }
  } while (!last);
  return true;
}

// ---- containers ----
u32 Be32(const u8 *p) { return u32(p[0]) << 24 | u32(p[1]) << 16 | u32(p[2]) << 8 | p[3]; }

struct Stats {
  size_t files = 0, packed = 0, failed = 0, found = 0, with_word = 0, written = 0;
};

void WriteContainer(const std::string &out_dir, bool vs, const std::vector<u8> &blob,
                    std::unordered_set<uint64_t> &seen, Stats &st) {
  const uint64_t h = XXH3_64bits(blob.data(), blob.size());
  ++st.found;
  if (!seen.insert(h ^ (vs ? 1ull << 63 : 0)).second)
    return;
  char name[64];
  std::snprintf(name, sizeof(name), "/%s_%016llx.bin", vs ? "vs" : "ps", (unsigned long long)h);
  const std::string path = out_dir + name;
  if (FILE *e = std::fopen(path.c_str(), "rb")) {
    std::fclose(e);
    return;
  }
  if (FILE *f = std::fopen(path.c_str(), "wb")) {
    std::fwrite(blob.data(), 1, blob.size(), f);
    std::fclose(f);
    ++st.written;
  }
}

// The 0x11 container checks of tools/renut_shader_dump.py (find_shader_headers), with or without the size word.
void Scan(const std::vector<u8> &d, const std::string &out_dir, std::unordered_set<uint64_t> &seen, Stats &st) {
  const size_t n = d.size();
  for (size_t o = 0; o + 0x24 <= n; ++o) {
    if (d[o] != 0x10 || d[o + 1] != 0x2A || (d[o + 2] != 0x10 && d[o + 2] != 0x11))
      continue;
    const u32 virt = Be32(&d[o + 4]), phys = Be32(&d[o + 8]);
    if (!(virt >= 0x24 && virt < 0x10000 && phys > 0 && phys < 0x100000 && o + virt <= n))
      continue;
    const u32 ct = Be32(&d[o + 0x10]), dt = Be32(&d[o + 0x14]), so = Be32(&d[o + 0x18]);
    if (ct >= virt || dt >= virt || !(so >= 0x24 && so < virt - 8))
      continue;
    const u32 poff = Be32(&d[o + so]), psize = Be32(&d[o + so + 4]);
    if (poff + psize != phys)
      continue;
    const bool vs = d[o + 3] & 1;
    std::vector<u8> blob;
    if (o + virt + 4 + phys <= n && Be32(&d[o + virt]) == phys) {
      blob.assign(d.begin() + o, d.begin() + o + virt);
      blob.insert(blob.end(), d.begin() + o + virt + 4, d.begin() + o + virt + 4 + phys);
      ++st.with_word;
    } else if (o + virt + phys <= n) {
      blob.assign(d.begin() + o, d.begin() + o + virt + phys);
    } else {
      continue;
    }
    WriteContainer(out_dir, vs, blob, seen, st);
  }
}

bool ReadAll(const std::string &path, std::vector<u8> &out) {
  FILE *f = std::fopen(path.c_str(), "rb");
  if (!f)
    return false;
  std::fseek(f, 0, SEEK_END);
  const long size = std::ftell(f);
  std::fseek(f, 0, SEEK_SET);
  out.resize(size_t(size));
  const bool ok = std::fread(out.data(), 1, out.size(), f) == out.size();
  std::fclose(f);
  return ok;
}

bool Archive(const std::string &game, const char *stem, const std::string &out_dir,
             std::unordered_set<uint64_t> &seen, Stats &st) {
  // legobatman3-nx (2026-12-24): LEGO Batman 3's archives have no .HDR. The index (info version -6) is at the end of
  // each .DAT: the DAT's first word, when its high bit is set, gives its offset as ((~word) << 8) + 0x100, and the
  // second word its size; it starts with the version and the file count, then the same 16-byte entries as -5.
  std::vector<u8> hdr;
  size_t base = 12;  // the .HDR: a big-endian size, the version, the count, then the entries
  const std::string dat_path = game + "/" + stem + ".DAT";
  if (!ReadAll(game + "/" + stem + ".HDR", hdr)) {
    FILE *d = std::fopen(dat_path.c_str(), "rb");
    u32 head[2] = {0, 0};
    if (!d || std::fread(head, 4, 2, d) != 2) {
      if (d)
        std::fclose(d);
      std::fprintf(stderr, "%s: no .HDR and no readable .DAT\n", stem);
      return false;
    }
    const uint64_t info = (head[0] & 0x80000000u) ? ((uint64_t(~head[0]) << 8) + 0x100) : uint64_t(head[0]);
    hdr.resize(head[1]);
    const bool ok = !_fseeki64(d, int64_t(info), SEEK_SET) && std::fread(hdr.data(), 1, hdr.size(), d) == hdr.size();
    std::fclose(d);
    if (!ok) {
      std::fprintf(stderr, "%s.DAT: cannot read its index at %llu\n", stem, (unsigned long long)info);
      return false;
    }
    hdr.insert(hdr.begin(), 4, 0);  // the same offsets as a .HDR from here on
  }
  if (hdr.size() < base) {
    std::fprintf(stderr, "%s: index too short\n", stem);
    return false;
  }
  int32_t version;
  u32 count;
  std::memcpy(&version, &hdr[4], 4);
  std::memcpy(&count, &hdr[8], 4);
  if ((version != -5 && version != -6) || base + size_t(count) * 16 > hdr.size()) {
    std::fprintf(stderr, "%s: info version %d, %u files: not the layout this reads\n", stem, version, count);
    return false;
  }
  FILE *dat = std::fopen(dat_path.c_str(), "rb");
  if (!dat) {
    std::fprintf(stderr, "%s.DAT: cannot open\n", stem);
    return false;
  }
  std::vector<u8> raw, file;
  const size_t found_before = st.found;
  for (u32 i = 0; i < count; ++i) {
    u32 w[4];
    std::memcpy(w, &hdr[base + size_t(i) * 16], 16);
    const uint64_t off = uint64_t(w[0]) << 8 | (w[3] >> 24);
    const u32 stored = w[1], size = w[2], packing = w[3] & 0xFF;
    ++st.files;
    raw.resize(stored);
    if (_fseeki64(dat, int64_t(off), SEEK_SET) || std::fread(raw.data(), 1, stored, dat) != stored) {
      ++st.failed;
      continue;
    }
    if (packing == 0) {
      file.swap(raw);
    } else if (packing == 3) {
      ++st.packed;
      file.clear();
      file.reserve(size);
      size_t at = 0;
      bool ok = true;
      while (ok && at + 12 <= raw.size() && file.size() < size) {
        u32 cs, cz;
        std::memcpy(&cs, &raw[at + 4], 4);
        std::memcpy(&cz, &raw[at + 8], 4);
        if (std::memcmp(&raw[at], "DFLT", 4) != 0 || at + 12 + cs > raw.size()) {
          ok = false;
          break;
        }
        const size_t before = file.size();
        if (cs == cz)
          file.insert(file.end(), raw.begin() + at + 12, raw.begin() + at + 12 + cs);
        else
          ok = InflateTT(&raw[at + 12], cs, file) && file.size() - before == cz;
        at += 12 + cs;
      }
      if (!ok || file.size() != size) {
        if (st.failed++ < 8)
          std::fprintf(stderr, "%s file %u: inflate failed (%zu of %u bytes)\n", stem, i, file.size(), size);
        continue;
      }
    } else {
      if (st.failed++ < 8)
        std::fprintf(stderr, "%s file %u: packing %u not read\n", stem, i, packing);
      continue;
    }
    Scan(file, out_dir, seen, st);
    if (packing == 0)
      file.swap(raw);
  }
  std::fclose(dat);
  std::printf("%s: %u files, %zu containers\n", stem, count, st.found - found_before);
  return true;
}

}  // namespace

int main(int argc, char **argv) {
  if (argc != 3) {
    std::fprintf(stderr, "usage: tt_dat_shaders <game folder> <out folder>\n");
    return 2;
  }
  const std::string game = argv[1], out_dir = argv[2];
  std::unordered_set<uint64_t> seen;
  Stats st;
  bool any = false;
  for (const char *stem : {"GAME", "GAME0", "GAME1", "GAME2", "GAME3", "GAME4", "GAME5"}) {
    const std::string probe = game + "/" + stem + ".DAT";  // legobatman3-nx: the .DAT (LB3 has no .HDR)
    if (FILE *f = std::fopen(probe.c_str(), "rb")) {
      std::fclose(f);
      any |= Archive(game, stem, out_dir, seen, st);
    }
  }
  std::printf("%zu files (%zu packed, %zu failed); %zu containers (%zu with the size word), %zu distinct, %zu new files\n",
              st.files, st.packed, st.failed, st.found, st.with_word, seen.size(), st.written);
  return any && !st.failed ? 0 : 1;
}
