// main.ts — entry program for make.fun news-image-20261203 (slot 3, v4).
// Copies the committed entry.png into the output directory and verifies
// the copy is the same size. Deterministic: the image itself is a fixed
// file, so both runs write identical bytes.
import { copyFileSync, mkdirSync, readFileSync, statSync } from "node:fs";
import { join, dirname } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const outDir = process.env.MAKEFUN_OUTPUT_DIR || join(here, "output");
mkdirSync(outDir, { recursive: true });

const src = join(here, "entry.png");
const dst = join(outDir, "entry.png");
copyFileSync(src, dst);

const srcSize = statSync(src).size;
const dstSize = statSync(dst).size;
if (srcSize !== dstSize) {
  console.error(`size mismatch: source ${srcSize} != copy ${dstSize}`);
  process.exit(1);
}

// Gate self-check: the image must be a whole PNG, at most 1 MiB and
// at most 1024 by 1024 pixels. Read the IHDR width/height directly.
const buf = readFileSync(dst);
if (buf.length < 24 || buf.toString("ascii", 1, 4) !== "PNG") {
  console.error("not a PNG file");
  process.exit(1);
}
const pngW = buf.readUInt32BE(16);
const pngH = buf.readUInt32BE(20);
if (dstSize > 1048576 || pngW > 1024 || pngH > 1024) {
  console.error(`gate fail: ${dstSize} bytes, ${pngW}x${pngH}`);
  process.exit(1);
}
console.log(`entry.png copied: ${dstSize} bytes, ${pngW}x${pngH}`);
