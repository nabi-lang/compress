# Changelog

## 0.2.0 (2026-12-10)

- Builds with the Nabi 0.2 series (`toolchain: "0.2"`). Projects on 0.1
  keep resolving the 0.1 releases.

## 0.1.0 (2026-12-08)

First release.

- `deflate`, `zlib` and `gzip`: `encode` / `decode` for whole buffers,
  and streaming `Encoder` / `Decoder` over any `Write` / `Read`.
- Compression levels 0 to 9 (`Level`), zlib's level table: greedy
  matching for 1 to 3, lazy for 4 to 9. `flush` on an encoder writes a
  sync point.
- gzip header fields (`gzip::Header`: name, comment, mtime, OS, extra,
  text flag), the header CRC, and multi-member files.
- Preset dictionaries for zlib and raw DEFLATE.
- An output limit on every decoder against decompression bombs.
- `CompressError` with an `ErrorKind`, the input byte offset and a
  message; `to_io` for use as an `IoError`.
- `Adler32`.
- `zstd`: a Zstandard (RFC 8878) decoder, one-shot and streaming, with
  the content checksum and skippable frames. No dictionaries and no
  encoder yet.
- Pure Nabi, every target including wasm. Needs Nabi 0.1.14 or later.
