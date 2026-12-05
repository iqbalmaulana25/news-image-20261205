// news-image-20261205 — entry program (Node 22, standard library only).
//
// The front page is drawn by generate.py from the verified news of
// Saturday 5 December 2026 and saved as entry.png beside this file.
// This program only copies that image to the output directory and
// checks it against the competition's gate limits on the way
// (a whole PNG, at most 1 MiB and 1024 x 1024 px), so a bad image
// is reported on stderr instead of silently submitted.
//
// Run locally with:  mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { copyFileSync, mkdirSync, readFileSync } from 'node:fs';
import { join } from 'node:path';

const SRC = new URL('./entry.png', import.meta.url);
const OUT_DIR = process.env.MAKEFUN_OUTPUT_DIR ?? '/output';
const DEST = join(OUT_DIR, 'entry.png');

mkdirSync(OUT_DIR, { recursive: true });
copyFileSync(SRC, DEST);

// The grader runs this program twice and both runs must write the
// same bytes, so confirm the copy is byte-identical to the source.
const sourceBytes = readFileSync(SRC);
const copiedBytes = readFileSync(DEST);
if (!sourceBytes.equals(copiedBytes)) {
  console.error('entry.png copy differs from the source file');
  process.exit(1);
}

const bytes = readFileSync(DEST);
const PNG_MAGIC = [0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a];

if (bytes.length < 33 || !PNG_MAGIC.every((b, i) => bytes[i] === b)) {
  console.error('entry.png is not a PNG file');
  process.exit(1);
}

// Width and height live in the IHDR chunk as big-endian uint32s at
// byte offsets 16 and 20 (right after the 8-byte magic + chunk header).
const width = bytes.readUInt32BE(16);
const height = bytes.readUInt32BE(20);

// The gate wants a whole image, so the file must end with the IEND
// chunk: 4 bytes of zero length, the letters IEND, and its CRC.
const tail = bytes.subarray(bytes.length - 12);
const hasIend =
  tail.readUInt32BE(0) === 0 && tail.subarray(4, 8).toString('ascii') === 'IEND';
if (!hasIend) {
  console.error('entry.png has no IEND chunk: the PNG is truncated');
  process.exit(1);
}

if (bytes.length > 1048576) {
  console.error(`entry.png is ${bytes.length} bytes, over the 1 MiB gate cap`);
  process.exit(1);
}
if (width > 1024 || height > 1024) {
  console.error(`entry.png is ${width}x${height} px, over the 1024x1024 gate cap`);
  process.exit(1);
}

console.log(`entry.png OK: ${width}x${height} px, ${bytes.length} bytes`);
