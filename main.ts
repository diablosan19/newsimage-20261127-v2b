import { copyFileSync, mkdirSync, readFileSync } from "node:fs";
import { join } from "node:path";

// Entry program for the news-image-20261127 bounty.
// The front page is drawn at build time by draw.py (PIL primitives only,
// no external assets) and shipped as entry.png; this program copies it to
// the output directory and verifies it is a well-formed PNG under the
// competition caps. The copy is byte-identical on every run.
const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "out";
mkdirSync(outDir, { recursive: true });
const src = join(import.meta.dirname, "entry.png");
const buf = readFileSync(src);
if (
  buf.length < 8 ||
  buf[0] !== 0x89 ||
  buf[1] !== 0x50 ||
  buf[2] !== 0x4e ||
  buf[3] !== 0x47
) {
  throw new Error("entry.png is not a valid PNG");
}
if (buf.length > 1048576) {
  throw new Error("entry.png exceeds the 1 MiB cap");
}
// IHDR width/height are the big-endian uint32s at bytes 16-23.
const width = buf.readUInt32BE(16);
const height = buf.readUInt32BE(20);
if (width > 1024 || height > 1024) {
  throw new Error(`entry.png is ${width}x${height}, over the 1024x1024 cap`);
}
copyFileSync(src, join(outDir, "entry.png"));
console.log(`wrote ${buf.length} bytes to ${outDir}/entry.png`);
