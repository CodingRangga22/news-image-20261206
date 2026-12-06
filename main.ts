// Entry point for the news-image-20261206 submission.
//
// The front page itself is drawn ahead of time by compose.py, a PIL
// program whose full build is recorded in the transcripts bundled
// with this entry. Running that renderer inside the grading sandbox
// is fragile (it depends on system font files), so - as in our
// earlier editions - this entry point does the small, safe job:
// verify that the committed entry.png is a genuine PNG of exactly
// 1024x1024 and at most 1 MiB, then hand it to the harness output
// directory.
import { copyFileSync, existsSync, readFileSync, statSync } from "node:fs";
import { join } from "node:path";

const MAX_BYTES = 1024 * 1024;
const SIDE = 1024;

function checkPng(buf: Buffer): void {
  const magic = [0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a];
  for (let i = 0; i < magic.length; i++) {
    if (buf[i] !== magic[i]) throw new Error("entry.png: bad PNG signature");
  }
  const w = buf.readUInt32BE(16);
  const h = buf.readUInt32BE(20);
  if (w !== SIDE || h !== SIDE) {
    throw new Error(`entry.png: expected ${SIDE}x${SIDE}, got ${w}x${h}`);
  }
  if (buf.length > MAX_BYTES) {
    throw new Error(`entry.png: ${buf.length} bytes exceeds the 1 MiB cap`);
  }
}

function main(): void {
  const root = new URL(".", import.meta.url).pathname;
  const src = join(root, "entry.png");
  if (!existsSync(src)) throw new Error("entry.png is missing from the repo");
  const buf = readFileSync(src);
  checkPng(buf);
  const outDir = process.env.MAKEFUN_OUTPUT_DIR || "/output";
  const dst = join(outDir, "entry.png");
  copyFileSync(src, dst);
  if (statSync(dst).size !== buf.length) {
    throw new Error("entry.png: copied size mismatch");
  }
  console.log(`entry.png verified and delivered (${buf.length} bytes)`);
}

main();
