// Screenshots page elements with headless Chrome.
// Usage: node capture.mjs <url> <outDir> <selector=file.png|jpg> [...] [--width=1280] [--full=file.jpg]
import { writeFileSync } from "node:fs";
import { join } from "node:path";
import { launch } from "./cdp.mjs";

const [, , url, outDir, ...rest] = process.argv;
const opts = Object.fromEntries(rest.filter((a) => a.startsWith("--")).map((a) => a.slice(2).split("=")));
const shots = rest.filter((a) => !a.startsWith("--")).map((a) => a.split("="));
const width = Number(opts.width || 1280);
const { send, evaluate, close, sleep } = await launch(9556);

const format = (file) => (file.endsWith(".png") ? { format: "png" } : { format: "jpeg", quality: 82 });

try {
  await send("Page.enable");
  await send("Emulation.setDeviceMetricsOverride", { width, height: 900, deviceScaleFactor: 1.5, mobile: false });
  await send("Page.navigate", { url });
  await sleep(Number(opts.wait || 4000));
  for (const [selector, file] of shots) {
    const box = await evaluate(
      `(() => { const r = document.querySelector(${JSON.stringify(selector)}).getBoundingClientRect();
        return { x: r.left + scrollX, y: r.top + scrollY, width: r.width, height: r.height }; })()`,
    );
    const { data } = await send("Page.captureScreenshot", {
      ...format(file),
      captureBeyondViewport: true,
      clip: { ...box, scale: 1 },
    });
    writeFileSync(join(outDir, file), Buffer.from(data, "base64"));
    console.log("wrote", file);
  }
} finally {
  close();
}
