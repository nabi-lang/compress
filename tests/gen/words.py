# The word generator behind every fixture; tests/suite.nabi has its twin.

WORDS = b"the of and to in is was that for it as with be by on not he this are or his from at which but have an they you were her she all one their there been has more would will".split()

def lcg_text(n, seed):
    x = seed
    out = bytearray()
    while len(out) < n:
        x = (x * 6364136223846793005 + 1442695040888963407) % (1 << 64)
        w = WORDS[(x >> 33) % len(WORDS)]
        out += w
        out += b"." if (x >> 20) % 13 == 0 else b" "
    return bytes(out[:n])

def lcg_bytes(n, seed):
    x = seed
    out = bytearray()
    for _ in range(n):
        x = (x * 6364136223846793005 + 1442695040888963407) % (1 << 64)
        out.append((x >> 56) & 255)
    return bytes(out)
