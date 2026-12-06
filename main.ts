/**
 * news-image-20261206 — "Sum up 6 December's world news in one image".
 *
 * The front page is drawn by draw_frontpage.py (PIL) and committed to this
 * repository as entry.png. This program's only job is to deliver that image
 * to the grader: copy it verbatim to /output/entry.png and prove the copy
 * is exact and within the competition's limits.
 *
 * Node 22, stdlib only, no network, no randomness, no timestamps:
 * two runs write byte-identical output.
 */
import { createHash } from "node:crypto";
import { copyFileSync, mkdirSync, readFileSync, statSync, writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const HERE = dirname(fileURLToPath(import.meta.url));
const SOURCE = join(HERE, "entry.png");
const OUT_DIR = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
const TARGET = join(OUT_DIR, "entry.png");

const MAX_BYTES = 1_048_576; // 1 MiB
const MAX_SIDE = 1024;

function sha256(buf: Buffer): string {
  return createHash("sha256").update(buf).digest("hex");
}

/** Read width/height from the PNG IHDR chunk (bytes 16..24). */
function pngSize(buf: Buffer): { width: number; height: number } {
  const PNG_SIG = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);
  if (buf.length < 33 || !buf.subarray(0, 8).equals(PNG_SIG)) {
    throw new Error("entry.png is not a PNG file");
  }
  if (buf.toString("ascii", 12, 16) !== "IHDR") {
    throw new Error("entry.png has no IHDR chunk where one is expected");
  }
  // The file must end with a well-formed IEND chunk (12 bytes: length 0,
  // type "IEND", CRC). A truncated PNG is not a valid entry.
  if (buf.length < 45 || buf.toString("ascii", buf.length - 8, buf.length - 4) !== "IEND") {
    throw new Error("entry.png has no trailing IEND chunk (truncated file?)");
  }
  if (buf.readUInt32BE(buf.length - 12) !== 0) {
    throw new Error("entry.png IEND chunk has a non-zero length");
  }
  return { width: buf.readUInt32BE(16), height: buf.readUInt32BE(20) };
}

function main(): void {
  const src = readFileSync(SOURCE);
  if (src.length === 0 || src.length > MAX_BYTES) {
    throw new Error(`entry.png is ${src.length} bytes (limit ${MAX_BYTES})`);
  }
  const { width, height } = pngSize(src);
  if (width > MAX_SIDE || height > MAX_SIDE) {
    throw new Error(`entry.png is ${width}x${height} (limit ${MAX_SIDE}x${MAX_SIDE})`);
  }
  const digest = sha256(src);
  console.log(`entry.png: ${src.length} bytes, ${width}x${height}, sha256 ${digest}`);

  mkdirSync(OUT_DIR, { recursive: true });
  copyFileSync(SOURCE, TARGET);

  const out = readFileSync(TARGET);
  const outDigest = sha256(out);
  if (outDigest !== digest) {
    throw new Error(`copy mismatch: ${outDigest} != ${digest}`);
  }
  const st = statSync(TARGET);
  if (st.size !== src.length) {
    throw new Error(`copy size mismatch: ${st.size} != ${src.length}`);
  }
  console.log(`wrote ${TARGET}: ${out.length} bytes, sha256 ${outDigest} (verified)`);
}

main();
