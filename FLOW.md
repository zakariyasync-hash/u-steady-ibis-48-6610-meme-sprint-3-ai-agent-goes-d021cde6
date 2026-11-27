# FLOW.md — build flow

1. `python3 main.py` builds the meme in memory: dark terminal-style panel,
   window dots, title, six-line task log, 68% progress bar, footer line.
2. All text is drawn from glyph bitmaps baked into `main.py` (rasterised
   once at build time from DejaVu Sans), so the program needs no fonts,
   no Pillow and no network in the grading sandbox.
3. The PNG is encoded by hand with the standard library (`zlib` +
   `struct`): IHDR / IDAT / IEND, filter 0 scanlines, compression level 9.
4. Before exiting, the program validates its own output against the gate
   in `competition.yaml`: PNG signature, 1024×1024 px, at most 1 MiB —
   and checks that a second in-memory build is byte-identical
   (deterministic output).
5. It then round-trips the file from disk: re-reads it, verifies every
   chunk CRC, decodes the IDAT payload, and checks the decoded pixels
   byte-for-byte against the in-memory canvas.
6. Output: `/output/entry.png` (plus its sha256 on stdout).
