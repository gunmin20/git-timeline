import { chromium } from "playwright";
import fs from "node:fs";

const file = process.argv[2] || "artifacts/timeline.svg";
const screenshot = process.argv[3] || "artifacts/timeline-render.png";
const browser = await chromium.launch({ headless: true });
try {
  const page = await browser.newPage({ viewport: { width: 1000, height: 900 }, deviceScaleFactor: 1 });
  await page.goto("file://" + process.cwd() + "/" + file);
  const result = await page.locator("svg").evaluate(svg => {
    const box = svg.getBBox();
    const viewBox = svg.viewBox.baseVal;
    const texts = [...svg.querySelectorAll("text")].map(node => {
      const b = node.getBBox();
      return { text: node.textContent, x: b.x, y: b.y, right: b.x + b.width, bottom: b.y + b.height };
    });
    return {
      width: box.width, height: box.height,
      viewWidth: viewBox.width, viewHeight: viewBox.height,
      textOutsideViewBox: texts.filter(t => t.x < 0 || t.y < 0 || t.right > viewBox.width || t.bottom > viewBox.height)
    };
  });
  if (!result.width || !result.height) throw new Error("SVG has no visible dimensions");
  if (result.textOutsideViewBox.length) throw new Error("Text is clipped by SVG viewBox: " + JSON.stringify(result.textOutsideViewBox));
  await page.locator("svg").screenshot({ path: screenshot });
  if (!fs.statSync(screenshot).size) throw new Error("Rendered screenshot is empty");
  console.log("SVG browser render passed:", JSON.stringify(result));
} finally {
  await browser.close();
}
