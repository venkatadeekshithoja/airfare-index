import { writeFileSync } from "node:fs";
import { launch } from "./cdp.mjs";

const [, , htmlPath, pdfPath] = process.argv;
const { send, close, sleep } = await launch(9555);

try {
  await send("Page.enable");
  await send("Page.navigate", { url: "file://" + htmlPath });
  await sleep(2500);
  const { data } = await send("Page.printToPDF", {
    printBackground: true,
    preferCSSPageSize: true,
    generateDocumentOutline: true,
    displayHeaderFooter: false,
  });
  writeFileSync(pdfPath, Buffer.from(data, "base64"));
  console.log("wrote", pdfPath);
} finally {
  close();
}
