<img src="https://raw.githubusercontent.com/nabi-lang/nabi/main/assets/icons/icon-512-transparent.png" alt="Nabi" width="96">

# compress

[![CI](https://github.com/nabi-lang/compress/actions/workflows/ci.yml/badge.svg)](https://github.com/nabi-lang/compress/actions/workflows/ci.yml) [![packages.nabi-lang.org](https://img.shields.io/github/v/tag/nabi-lang/compress?label=packages.nabi-lang.org&sort=semver)](https://packages.nabi-lang.org/packages/compress) [![License: MIT OR Apache-2.0](https://img.shields.io/badge/license-MIT%20OR%20Apache--2.0-blue)](#license)

DEFLATE, zlib and gzip for Nabi, encode and decode, in pure Nabi. Whole
buffers in one call, or streams through any `Read` / `Write` with
constant memory; levels 0 to 9; gzip header fields; preset dictionaries;
an output limit against decompression bombs. Errors name what went
wrong and the input byte where it did. A Zstandard decoder reads the
output of `zstd`.

The output is what zlib and gzip read, and the decoder takes what they
write: both directions are tested against CPython's `zlib` and `gzip`,
and the zstd decoder against the `zstd` tool.

## Add it

```sh
nabi add compress
```

Needs Nabi 0.2 or later. Pure Nabi: every target works, wasm included.

## Usage

A buffer in, a buffer out:

```nabi
use compress::{Level, gzip, zlib};

let text = "to be or not to be, that is the question. ".repeat(50);
let z = gzip::encode(text, Level::BEST);
assert(z.len() < 100);
assert(try! gzip::decode(z) == text.as_bytes().to_list());

let z2 = zlib::encode(text);
assert(try! zlib::decode(z2) == text.as_bytes().to_list());
```

A gzip file with its name and time, written and read as streams;
`close` finishes the stream and closes the file:

```nabi norun
use compress::gzip;
use std::fs;

let out = gzip::Encoder::with_header(
    try! fs::create("log.txt.gz"),
    gzip::Header::new().with_name("log.txt").with_mtime(1733616000u32),
);
for line in try! fs::read_to_str("log.txt").lines() {
    try! out.write_all(line);
    try! out.write_all("\n");
}
try! out.close();

let r = gzip::Decoder::new(try! fs::open("log.txt.gz"));
let text = try! r.read_to_str();
println(f"{r.header()?.name ?? "?"}: {text.len()} bytes");
try! r.close();
```

Untrusted input, with a cap on the output:

```nabi
use compress::{ErrorKind, deflate};

let bomb = deflate::encode(List::<u8>::filled(1000000, 0u8));
let r = try deflate::decode(bomb, 65536u64) catch e {
    assert(e.kind == ErrorKind::Limit);
    println(f"{e}");
    return;
};
panic(f"decoded {r.len()} bytes");
```

Zstandard:

```nabi
// `printf hello | zstd`
let z: List<u8> = [0x28u8, 0xb5, 0x2f, 0xfd, 0x04, 0x58, 0x29, 0x00, 0x00, 0x68, 0x65, 0x6c, 0x6c, 0x6f, 0xa3, 0x6d, 0x9f, 0x88];
assert(try! compress::zstd::decode(z) == "hello".as_bytes().to_list());
```

## Speed

Throughput of uncompressed data, 1 MiB of word-like text, `nabi bench`
on an Apple M-series Mac:

|                                 | MiB/s |
| ------------------------------- | ----: |
| gzip decode                     |   187 |
| gzip encode, level 1            |    58 |
| gzip encode, level 6            |    11 |
| gzip encode, level 9            |     4 |
| zstd decode (`zstd -19` output) |   180 |

On this text the output is no larger than zlib's at the same level.

## Docs

https://docs.nabi-lang.org/packages/compress/latest

## License

Licensed under either of [MIT](LICENSE-MIT) or [Apache-2.0](LICENSE-APACHE), at
your option.

The test fixtures `tests/vectors.txt`, `tests/large.gz`, `tests/zstd.txt`
and `tests/large.zst` are made by the scripts in `tests/gen`: text from
a seeded word generator, compressed with CPython's `zlib` / `gzip` and
the `zstd` tool. They carry no third-party text.
