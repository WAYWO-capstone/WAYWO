// AI declaration: 50% or more AI-generated
// Shared E2E upload helper using committed fixtures in e2e/files/ and a runtime-generated oversized file.

import { mkdir, open, rename, stat } from "node:fs/promises";
import os from "node:os";
import path from "node:path";
import { fileURLToPath } from "node:url";
import type { Locator, Page } from "@playwright/test";

const FILES_DIR = path.resolve(
  path.dirname(fileURLToPath(import.meta.url)),
  "files",
);

// Exceeds the highest backend upload limit (50 MB for resources and update media).
const OVERSIZED_BYTES = 51 * 1024 * 1024;
const OVERSIZED_FILE = "oversized.jpg";

export type TestFileName =
  | "sample.jpg"
  | "sample.png"
  | "sample.mp4"
  | "sample.pdf"
  | "disallowed.html"
  | typeof OVERSIZED_FILE;

// Playwright caps in-memory setInputFiles buffers at 50 MB, so generate a 51 MB file in tmpdir.
async function ensureOversizedFile(): Promise<string> {
  const dir = path.join(os.tmpdir(), "waywo-e2e-files");
  const target = path.join(dir, OVERSIZED_FILE);
  await mkdir(dir, { recursive: true });

  // Check if file already exist/is cached
  try {
    const info = await stat(target);
    if (info.size === OVERSIZED_BYTES) return target;
  } catch {
    // File does not exist yet.
  }

  // Create oversized file
  const tmp = `${target}.${process.pid}.${Date.now()}.tmp`;
  const handle = await open(tmp, "w");
  try {
    await handle.truncate(OVERSIZED_BYTES);
  } finally {
    await handle.close();
  }
  await rename(tmp, target);
  return target;
}

export async function uploadFile(
  page: Page,
  input: string | Locator,
  name: TestFileName,
): Promise<void> {
  const target = typeof input === "string" ? page.locator(input) : input;
  const filePath =
    name === OVERSIZED_FILE
      ? await ensureOversizedFile()
      : path.join(FILES_DIR, name);

  await target.setInputFiles(filePath);
}
