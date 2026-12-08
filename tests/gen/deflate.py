# tests/vectors.txt and tests/large.gz, from CPython's zlib and gzip.
# Run from the package root: python3 tests/gen/deflate.py tests/vectors.txt tests/large.gz
import os, zlib, gzip, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from words import lcg_bytes, lcg_text

def raw(data, level=6, strategy=zlib.Z_DEFAULT_STRATEGY, zdict=None):
    c = zlib.compressobj(level, zlib.DEFLATED, -15, 8, strategy, **({"zdict": zdict} if zdict else {}))
    return c.compress(data) + c.flush()

def zl(data, level=6, strategy=zlib.Z_DEFAULT_STRATEGY, zdict=None, wbits=15):
    c = zlib.compressobj(level, zlib.DEFLATED, wbits, 8, strategy, **({"zdict": zdict} if zdict else {}))
    return c.compress(data) + c.flush()

lines = []
def add(name, fmt, data, z):
    lines.append(f"{name} {fmt} {data.hex() or '-'} {z.hex()}")

small = [b"", b"a", b"hello, world\n", b"abcabcabcabcabcabcabcabc", bytes(range(256)), b"\x00" * 1000, lcg_text(3000, 1), lcg_bytes(700, 2)]
for i, d in enumerate(small):
    for lv in (0, 1, 6, 9):
        add(f"raw{i}-l{lv}", "raw", d, raw(d, lv))
        add(f"zlib{i}-l{lv}", "zlib", d, zl(d, lv))
    add(f"raw{i}-fixed", "raw", d, raw(d, 6, zlib.Z_FIXED))
    add(f"raw{i}-huff", "raw", d, raw(d, 6, zlib.Z_HUFFMAN_ONLY))
    add(f"raw{i}-rle", "raw", d, raw(d, 6, zlib.Z_RLE))
    add(f"gzip{i}", "gzip", d, gzip.compress(d, 6, mtime=0))
# small windows
d = lcg_text(5000, 3)
for wb in (9, 10, 12):
    add(f"zlib-w{wb}", "zlib", d, zl(d, 9, wbits=wb))
# gzip with name, comment, extra, header CRC (written by hand)
def gz(data, flg_name=None, comment=None, extra=None, hcrc=False, mtime=1700000000, os=3):
    flg = 0
    h = bytearray(b"\x1f\x8b\x08")
    if extra is not None: flg |= 4
    if flg_name is not None: flg |= 8
    if comment is not None: flg |= 16
    if hcrc: flg |= 2
    h.append(flg)
    h += struct.pack("<I", mtime) + bytes([2, os])
    if extra is not None: h += struct.pack("<H", len(extra)) + extra
    if flg_name is not None: h += flg_name + b"\0"
    if comment is not None: h += comment + b"\0"
    if hcrc: h += struct.pack("<H", zlib.crc32(bytes(h)) & 0xffff)
    return bytes(h) + raw(data, 9) + struct.pack("<II", zlib.crc32(data), len(data) & 0xffffffff)
add("gzip-hdr", "gzip", b"payload", gz(b"payload", b"name.txt", b"a comment \xe9", b"AB\x02\x00xy", True))
add("gzip-multi", "gzip", b"firstsecond", gzip.compress(b"first", mtime=0) + gzip.compress(b"second", mtime=0))
add("gzip-empty-member", "gzip", b"x", gzip.compress(b"", mtime=0) + gzip.compress(b"x", mtime=0))
# preset dictionary
zd = b"the quick brown fox jumps over the lazy dog"
add("zlib-dict", "zlibdict", b"the lazy dog jumps over the quick brown fox", zl(b"the lazy dog jumps over the quick brown fox", 9, zdict=zd))
add("raw-dict", "rawdict", b"the lazy dog jumps over the quick brown fox", raw(b"the lazy dog jumps over the quick brown fox", 9, zdict=zd))
open(sys.argv[1], "w").write("# name format data compressed (hex; - is empty). From CPython's zlib and gzip.\n" + "\n".join(lines) + "\n")

# Large: data from the generators, only the compressed bytes stored.
big = lcg_text(1 << 18, 7) + lcg_bytes(1 << 15, 8) + b"\x00" * 300000
open(sys.argv[2], "wb").write(gzip.compress(big, 6, mtime=0))
print(len(big), hex(zlib.crc32(big)), len(gzip.compress(big, 6, mtime=0)))
