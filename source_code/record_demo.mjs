import fs from "node:fs/promises";
import path from "node:path";
import { pathToFileURL } from "node:url";

const ROOT = "E:/创新综合实训/课堂抬头率检测系统";
const FRAMES_DIR = `${ROOT}/.tmp/demo_frames`;
const PLAYWRIGHT_ENTRY =
  "C:/Users/LENOVO/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/.pnpm/playwright@1.61.1/node_modules/playwright/index.mjs";
const EDGE_PATH = "C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe";
const FPS = 8;

const { chromium } = await import(pathToFileURL(PLAYWRIGHT_ENTRY).href);

let frameIndex = 0;

async function capture(page) {
  frameIndex += 1;
  const frameName = `frame-${String(frameIndex).padStart(4, "0")}.jpg`;
  await page.screenshot({
    path: path.join(FRAMES_DIR, frameName),
    type: "jpeg",
    quality: 88,
    animations: "disabled",
  });
}

async function hold(page, seconds) {
  const frames = Math.max(1, Math.round(seconds * FPS));
  for (let index = 0; index < frames; index += 1) {
    await capture(page);
    await page.waitForTimeout(1000 / FPS);
  }
}

async function moveCursor(page, x, y, pressed = false) {
  await page.evaluate(
    ({ left, top, isPressed }) => {
      const cursor = document.getElementById("codex-demo-cursor");
      if (!cursor) return;
      cursor.style.left = `${left}px`;
      cursor.style.top = `${top}px`;
      cursor.style.transform = isPressed ? "translate(-50%, -50%) scale(0.72)" : "translate(-50%, -50%)";
      cursor.style.background = isPressed ? "rgba(46, 116, 181, 0.35)" : "rgba(255, 255, 255, 0.95)";
    },
    { left: x, top: y, isPressed: pressed },
  );
}

async function smoothScroll(page, targetY, durationSeconds = 2) {
  const startY = await page.evaluate(() => window.scrollY);
  const steps = Math.max(12, Math.round(durationSeconds * FPS));
  for (let index = 1; index <= steps; index += 1) {
    const progress = index / steps;
    const eased = progress < 0.5 ? 2 * progress * progress : 1 - Math.pow(-2 * progress + 2, 2) / 2;
    const nextY = Math.round(startY + (targetY - startY) * eased);
    await page.evaluate((value) => window.scrollTo(0, value), nextY);
    await moveCursor(page, 1190, 620 - Math.round(progress * 180));
    await capture(page);
    await page.waitForTimeout(1000 / FPS);
  }
}

async function main() {
  const normalizedFrames = path.resolve(FRAMES_DIR);
  const normalizedRoot = path.resolve(`${ROOT}/.tmp`);
  if (!normalizedFrames.startsWith(normalizedRoot)) {
    throw new Error(`Unsafe frames directory: ${normalizedFrames}`);
  }
  await fs.rm(FRAMES_DIR, { recursive: true, force: true });
  await fs.mkdir(FRAMES_DIR, { recursive: true });

  const browser = await chromium.launch({
    executablePath: EDGE_PATH,
    headless: true,
    args: ["--disable-gpu", "--disable-dev-shm-usage", "--no-first-run"],
  });
  const context = await browser.newContext({
    viewport: { width: 1280, height: 720 },
    deviceScaleFactor: 1,
    colorScheme: "light",
  });
  const page = await context.newPage();
  await page.goto("http://localhost:8501", { waitUntil: "domcontentloaded", timeout: 30000 });
  await page.getByText("课堂状态统计", { exact: true }).waitFor({ timeout: 180000 });
  await page.locator('[data-testid="stMetricValue"]').first().waitFor({ timeout: 180000 });
  await page.waitForTimeout(1500);

  await page.addStyleTag({
    content: `
      header[data-testid="stHeader"] { background: rgba(255,255,255,0.98) !important; }
      #MainMenu, footer { display: none !important; }
      [data-testid="stDecoration"] { display: none !important; }
      .block-container { padding-top: 1.5rem !important; }
    `,
  });
  await page.evaluate(() => {
    const cursor = document.createElement("div");
    cursor.id = "codex-demo-cursor";
    Object.assign(cursor.style, {
      position: "fixed",
      left: "1180px",
      top: "650px",
      width: "24px",
      height: "24px",
      border: "3px solid #2E74B5",
      borderRadius: "50%",
      background: "rgba(255,255,255,0.95)",
      zIndex: "999999",
      pointerEvents: "none",
      boxShadow: "0 1px 4px rgba(16,24,40,0.35)",
      transform: "translate(-50%, -50%)",
    });
    document.body.appendChild(cursor);
    window.scrollTo(0, 0);
  });

  await hold(page, 3.5);

  const slider = page.locator('[role="slider"]').first();
  if (await slider.count()) {
    const sliderBox = await slider.boundingBox();
    if (sliderBox) {
      await moveCursor(page, sliderBox.x + sliderBox.width * 0.45, sliderBox.y + sliderBox.height / 2);
      await hold(page, 0.7);
      await slider.focus();
      await moveCursor(page, sliderBox.x + sliderBox.width * 0.52, sliderBox.y + sliderBox.height / 2, true);
      await slider.press("ArrowRight");
      await page.waitForTimeout(600);
      await moveCursor(page, sliderBox.x + sliderBox.width * 0.52, sliderBox.y + sliderBox.height / 2);
      await page.getByText("课堂状态统计", { exact: true }).waitFor({ timeout: 180000 });
      await hold(page, 2.8);
      await slider.press("ArrowLeft");
      await page.waitForTimeout(500);
      await page.getByText("课堂状态统计", { exact: true }).waitFor({ timeout: 180000 });
    }
  }

  const maxScroll = await page.evaluate(() => Math.max(0, document.documentElement.scrollHeight - window.innerHeight));
  await smoothScroll(page, Math.min(maxScroll, 760), 2.2);
  await hold(page, 3.2);
  await smoothScroll(page, maxScroll, 2.0);
  await hold(page, 3.0);
  await smoothScroll(page, 0, 2.2);
  await hold(page, 2.5);

  await browser.close();
  await fs.writeFile(
    `${ROOT}/.tmp/demo_frames.json`,
    JSON.stringify({ frameCount: frameIndex, fps: FPS, width: 1280, height: 720 }, null, 2),
    "utf8",
  );
  console.log(`Captured ${frameIndex} frames at ${FPS} fps.`);
}

main().catch((error) => {
  console.error(error);
  process.exitCode = 1;
});
