# tests/zstd.txt and tests/large.zst, from the zstd command line tool.
# Run from the package root: python3 tests/gen/zstd.py tests/zstd.txt tests/large.zst
import os, subprocess, sys, struct
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from words import lcg_bytes, lcg_text

def z(data, *args):
    return subprocess.run(["zstd", "-q", "-c", *args], input=data, capture_output=True, check=True).stdout

lines = []
last = [None]
def add(name, data, comp, gen=None):
    field = gen or ("=" if data == last[0] else data.hex() or "-")
    last[0] = data
    lines.append(f"{name} {field} {comp.hex()}")

small = [b"", b"a", b"hello, world\n", b"abcabcabcabcabcabcabcabc", bytes(range(256)), b"\x00" * 1000,
         lcg_text(3000, 1), lcg_bytes(700, 2), lcg_text(20000, 3) + lcg_bytes(3000, 4) + lcg_text(20000, 3)]
for i, d in enumerate(small):
    for lv in ("-1", "-3", "-9", "-19"):
        add(f"z{i}{lv}", d, z(d, lv))
    add(f"z{i}-nocheck", d, z(d, "--no-check", "-5"))
    add(f"z{i}-nosize", d, subprocess.run(f"zstd -q -c -3 --no-content-size", shell=True, input=d, capture_output=True, check=True).stdout)
    add(f"z{i}-fast", d, z(d, "--fast=5"))
d = lcg_text(60000, 5)
add("z-ultra", d, z(d, "--ultra", "-22"), "text:60000:5")
add("z-long", d, z(d, "--long=24", "-19"), "text:60000:5")
add("z-blocks", d, z(d, "-B4096", "-3"), "text:60000:5")
add("z-two-frames", b"first" + b"second", z(b"first") + z(b"second"))
skip = struct.pack("<II", 0x184D2A53, 5) + b"skip!"
add("z-skippable", b"xy", skip + z(b"x") + skip + z(b"y"))
open(sys.argv[1], "w").write("# name data compressed (hex; - is empty; text:N:SEED is lcg_text; = is the line before's data). From the zstd command line tool.\n" + "\n".join(lines) + "\n")
big = lcg_text(1 << 18, 7) + lcg_bytes(1 << 15, 8) + b"\x00" * 300000
open(sys.argv[2], "wb").write(z(big, "-19"))
print(subprocess.run(["zstd", "--version"], capture_output=True, text=True).stdout)
