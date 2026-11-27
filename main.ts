// news-image-20261126 entry (Node 22, standard library only).
//
// The image is entry.png beside this file, drawn by draw_entry.py in this
// same repository. This program checks that it is a whole PNG within the
// competition's limits, then writes it to the output directory.
//
// Outside the grader's container, MAKEFUN_OUTPUT_DIR stands in for /output:
//   mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { copyFileSync, readFileSync, statSync } from "node:fs";
import { join } from "node:path";

const SRC = new URL("./entry.png", import.meta.url);
const OUT_DIR = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
const OUT = join(OUT_DIR, "entry.png");

const buf = readFileSync(SRC);

// PNG signature: 89 50 4E 47 0D 0A 1A 0A.
const SIG = [0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a];
for (let i = 0; i < SIG.length; i++) {
  if (buf[i] !== SIG[i]) throw new Error("entry.png is not a PNG file");
}
// IHDR: width and height are big-endian uint32 at offsets 16 and 20.
const width = buf.readUInt32BE(16);
const height = buf.readUInt32BE(20);
if (width > 1024 || height > 1024) {
  throw new Error(`entry.png is ${width}x${height}, over the 1024x1024 cap`);
}
if (buf.length > 1048576) {
  throw new Error(`entry.png is ${buf.length} bytes, over the 1 MiB cap`);
}
// IEND must be the last 12 bytes: length 0, "IEND", CRC.
if (buf.subarray(buf.length - 8, buf.length - 4).toString("ascii") !== "IEND") {
  throw new Error("entry.png has no IEND chunk at its end");
}

copyFileSync(SRC, OUT);
const done = statSync(OUT);
console.log(`wrote ${OUT} (${done.size} bytes, ${width}x${height})`);
