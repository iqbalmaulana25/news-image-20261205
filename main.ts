// main.ts -- the entry program for news-image-20261205 ("THE WORLD",
// Saturday 5 December 2026). The front page itself is drawn by generate.py
// and committed beside this file as entry.png; at grading time this program
// delivers those exact bytes to the output directory.
//
// It runs on Node 22 with the standard library only and no network. Before
// writing, it re-checks the sheet against the gate's three limits (PNG or
// JPEG by first bytes, at most 1 MiB, at most 1024 x 1024) and refuses to
// deliver a sheet that breaks one, so a bad page fails loudly here instead
// of quietly at the gate.

import { createHash } from "node:crypto";
import { mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const BYTE_CAP = 1_048_576;
const PIXEL_CAP = 1024;

const sheetPath = join(dirname(fileURLToPath(import.meta.url)), "entry.png");
const sheet = readFileSync(sheetPath);

/** Width and height from a PNG's IHDR chunk, or null when it is not a PNG. */
function pngSize(buf: Buffer): { w: number; h: number } | null {
  const magic = [0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a];
  if (buf.length < 24 || !magic.every((b, i) => buf[i] === b)) return null;
  if (buf.toString("ascii", 12, 16) !== "IHDR") return null;
  return { w: buf.readUInt32BE(16), h: buf.readUInt32BE(20) };
}

/** Every gate limit the sheet breaks, in plain words; empty when it passes. */
function problemsWith(buf: Buffer): string[] {
  const found: string[] = [];
  if (buf.length > BYTE_CAP) {
    found.push(`entry.png is ${buf.length} bytes, over the ${BYTE_CAP} byte cap`);
  }
  const size = pngSize(buf);
  if (size === null) {
    found.push("entry.png does not start with a PNG signature and IHDR");
  } else if (size.w > PIXEL_CAP || size.h > PIXEL_CAP) {
    found.push(`entry.png is ${size.w}x${size.h}, over the ${PIXEL_CAP}x${PIXEL_CAP} cap`);
  }
  return found;
}

const problems = problemsWith(sheet);
if (problems.length > 0) {
  throw new Error(`refusing to deliver the sheet: ${problems.join("; ")}`);
}

const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
mkdirSync(outDir, { recursive: true });
const destination = join(outDir, "entry.png");
writeFileSync(destination, sheet);
const digest = createHash("sha256").update(sheet).digest("hex");
console.log(`delivered entry.png (${sheet.length} bytes, sha256 ${digest}) to ${destination}`);
