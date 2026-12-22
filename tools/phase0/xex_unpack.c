/* legomovie-nx Phase 0 (2026-12-22): writes an XEX2's loaded PE image (decrypted, de-blocked, LZX-decompressed) to a
 * file, without a code generation run. The same steps as the SDK's XexModule::ReadImageCompressed
 * (sdk/src/system/xex_module.cpp, ReXGlue / Xenia), written fresh for a host tool. Only retail encryption with normal
 * (LZX) compression or none is handled; block hashes are not checked (the PE header check at the end is the test).
 *   xex_unpack <default.xex> <image.bin>
 * Build (sources read from the base's SDK, which this repo will carry once the base is imported):
 *   clang -O2 -I<sdk>/thirdparty/aes_128 -I<sdk>/thirdparty/libmspack/cabextract/mspack tools/phase0/xex_unpack.c
 *     <sdk>/thirdparty/aes_128/aes.c <sdk>/thirdparty/libmspack/cabextract/mspack/lzxd.c
 *     <sdk>/thirdparty/libmspack/cabextract/mspack/system.c -o out/tools/xex_unpack.exe */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "aes.h"
#include "lzx.h"
#include "system.h"

static const uint8_t kRetailKey[16] = {0x20, 0xB1, 0x85, 0xA5, 0x9D, 0x28, 0xFD, 0xC3,
                                       0x40, 0x58, 0x3F, 0xBB, 0x08, 0x96, 0xBF, 0x91};

static uint32_t be32(const uint8_t *p) { return (uint32_t)p[0] << 24 | (uint32_t)p[1] << 16 | (uint32_t)p[2] << 8 | p[3]; }
static uint16_t be16(const uint8_t *p) { return (uint16_t)(p[0] << 8 | p[1]); }

/* A memory-backed mspack_system: lzxd reads the joined stream and writes the image. */
struct memfile { uint8_t *data; size_t size, pos; };
static struct mspack_file *mf_open(struct mspack_system *s, const char *f, int m) { (void)s; (void)m; return (struct mspack_file *)f; }
static void mf_close(struct mspack_file *f) { (void)f; }
static int mf_read(struct mspack_file *f, void *buf, int n) {
  struct memfile *m = (struct memfile *)f;
  size_t left = m->size - m->pos;
  if ((size_t)n > left) n = (int)left;
  memcpy(buf, m->data + m->pos, (size_t)n);
  m->pos += (size_t)n;
  return n;
}
static int mf_write(struct mspack_file *f, void *buf, int n) {
  struct memfile *m = (struct memfile *)f;
  if (m->pos + (size_t)n > m->size) return -1;
  memcpy(m->data + m->pos, buf, (size_t)n);
  m->pos += (size_t)n;
  return n;
}
static int mf_seek(struct mspack_file *f, off_t o, int mode) { (void)f; (void)o; (void)mode; return -1; }
static off_t mf_tell(struct mspack_file *f) { return (off_t)((struct memfile *)f)->pos; }
static void mf_msg(struct mspack_file *f, const char *fmt, ...) { (void)f; fprintf(stderr, "lzxd: %s\n", fmt); }
static void *mf_alloc(struct mspack_system *s, size_t n) { (void)s; return malloc(n); }
static void mf_free(void *p) { free(p); }
static void mf_copy(void *a, void *b, size_t n) { memmove(b, a, n); }

int main(int argc, char **argv) {
  if (argc < 3) { fprintf(stderr, "usage: xex_unpack <default.xex> <image.bin>\n"); return 2; }
  FILE *f = fopen(argv[1], "rb");
  if (!f) { perror(argv[1]); return 1; }
  fseek(f, 0, SEEK_END);
  size_t len = (size_t)ftell(f);
  fseek(f, 0, SEEK_SET);
  uint8_t *x = malloc(len);
  if (fread(x, 1, len, f) != len) { fprintf(stderr, "short read\n"); return 1; }
  fclose(f);
  if (memcmp(x, "XEX2", 4)) { fprintf(stderr, "not XEX2\n"); return 1; }
  uint32_t pe_off = be32(x + 8), sec_off = be32(x + 16), nhdr = be32(x + 20);
  uint32_t image_size = be32(x + sec_off + 4);
  const uint8_t *ffi = NULL;
  for (uint32_t i = 0; i < nhdr; ++i)
    if (be32(x + 0x18 + i * 8) == 0x000003FF) ffi = x + be32(x + 0x18 + i * 8 + 4);
  if (!ffi) { fprintf(stderr, "no file format info\n"); return 1; }
  uint16_t enc = be16(ffi + 4), comp = be16(ffi + 6);

  size_t n = len - pe_off;
  uint8_t *in = malloc(n);
  memcpy(in, x + pe_off, n);
  if (enc == 1) {
    uint8_t rk[AES_ROUND_KEY_SIZE], session[16], iv[16] = {0}, prev[16];
    aes_key_schedule_128(kRetailKey, rk);
    aes_decrypt_128(rk, x + sec_off + 0x150, session);
    aes_key_schedule_128(session, rk);
    for (size_t o = 0; o + 16 <= n; o += 16) {
      memcpy(prev, in + o, 16);
      aes_decrypt_128(rk, in + o, in + o);
      for (int k = 0; k < 16; ++k) in[o + k] ^= iv[k];
      memcpy(iv, prev, 16);
    }
  } else if (enc != 0) { fprintf(stderr, "encryption %u not handled\n", enc); return 1; }

  uint8_t *image = calloc(1, image_size);
  if (comp == 2) {
    uint32_t window = be32(ffi + 8), block = be32(ffi + 12);
    uint8_t *joined = malloc(n);
    size_t j = 0;
    const uint8_t *p = in;
    while (block) {
      const uint8_t *next = p + block;
      uint32_t next_size = be32(p);
      p += 24;
      for (;;) {
        uint16_t c = be16(p);
        p += 2;
        if (!c) break;
        memcpy(joined + j, p, c);
        p += c;
        j += c;
      }
      p = next;
      block = next_size;
    }
    int bits = 0;
    while ((1u << bits) < window) ++bits;
    struct mspack_system sys = {mf_open, mf_close, mf_read, mf_write, mf_seek, mf_tell, mf_msg, mf_alloc, mf_free, mf_copy, NULL};
    struct memfile src = {joined, j, 0}, dst = {image, image_size, 0};
    struct lzxd_stream *lz = lzxd_init(&sys, (struct mspack_file *)&src, (struct mspack_file *)&dst, bits, 0, 0x8000, image_size, 0);
    int err = lz ? lzxd_decompress(lz, image_size) : -1;
    if (lz) lzxd_free(lz);
    printf("window %#x (%d bits), LZX stream %zu bytes, image %#x, lzxd result %d\n", window, bits, j, image_size, err);
    if (err) return 1;
  } else if (comp == 1) {
    /* basic: (data size, zero size) pairs */
    uint32_t cnt = (be32(ffi) - 8) / 8;
    size_t s = 0, d = 0;
    for (uint32_t i = 0; i < cnt; ++i) {
      uint32_t ds = be32(ffi + 8 + i * 8), zs = be32(ffi + 12 + i * 8);
      memcpy(image + d, in + s, ds);
      s += ds;
      d += ds + zs;
    }
  } else { fprintf(stderr, "compression %u not handled\n", comp); return 1; }

  if (image[0] != 'M' || image[1] != 'Z') { fprintf(stderr, "no MZ header: wrong key or format\n"); return 1; }
  FILE *o = fopen(argv[2], "wb");
  fwrite(image, 1, image_size, o);
  fclose(o);
  printf("encryption %u compression %u: %s written (%#x bytes, MZ ok)\n", enc, comp, argv[2], image_size);
  return 0;
}
