import { chromium } from "playwright";
import { readFile } from "node:fs/promises";
import { parse } from "yaml";
import { pathToFileURL } from "node:url";
import assert from "node:assert/strict";

const browser = await chromium.launch();
try {
  const page = await browser.newPage();
  await page.route("https://api.github.com/**", route => route.fulfill({ json: [
    {name: "public-demo", size: 1, created_at: "2025-01-01", pushed_at: null}
  ] }));
  await page.goto(pathToFileURL("docs/index.html").href);
  await page.fill("#owner", "demo");
  await page.click("#load");
  await page.waitForSelector(".repo");
  const status = page.getByLabel("Status", {exact: true});
  const config = async () => JSON.parse(await page.inputValue("#config"));
  const fill = () => page.locator("#preview rect").last().getAttribute("fill");
  assert.equal(await fill(), "#d29922");
  await page.fill("#inactiveDays", "100000");
  assert.equal((await config()).inactive_days, 100000);
  assert.equal(await fill(), "#58a6ff");
  await status.selectOption("completed");
  assert.equal((await config()).projects["public-demo"].status, "completed");
  assert.equal(await fill(), "#3fb950");
  await page.fill("#inactiveDays", "0");
  assert.equal(await page.isDisabled("#download"), true);
  await page.fill("#inactiveDays", "90");
  await status.selectOption("auto");
  assert.deepEqual((await config()).projects, {});
  assert.equal((await config()).inactive_days, undefined);
  await page.fill("#owner", "next");
  assert.match(await page.inputValue("#markdown"), /next\/next\/main/);
  await page.fill("#destination", "public-images");
  assert.equal(await page.inputValue("#markdown"),
    "![Project Development Timeline](https://raw.githubusercontent.com/next/public-images/main/timeline.svg)");
  await page.fill("#destination", "../bad");
  assert.equal(await page.inputValue("#markdown"), "");
  assert.ok(await page.isDisabled("#markdownCopy"));
  await page.fill("#destination", "");
  assert.match(await page.inputValue("#markdown"), /next\/next\/main/);
  for (const [id, file, source] of [["download", "config.json", "#config"],
                                    ["workflowDownload", "gittimeline.yml", "#workflow"]]) {
    const [download] = await Promise.all([page.waitForEvent("download"), page.click("#" + id)]);
    assert.equal(download.suggestedFilename(), file);
    assert.equal(await readFile(await download.path(), "utf8"), await page.inputValue(source));
  }
  const workflow = parse(await page.inputValue("#workflow"));
  const example = parse(await readFile("examples/use-gittimeline.example.yml", "utf8"));
  assert.equal(workflow.jobs.timeline.steps[0].uses, example.jobs.timeline.steps[0].uses);
  for (const installer of [workflow, example]) {
    assert.equal(installer.jobs.timeline.steps[1].uses, "gunmin20/git-timeline@c7ed1451de1228815b7021c56c59719c283d9ac2");
  }
  assert.ok(Object.hasOwn(workflow.on, "workflow_dispatch"));
  assert.equal(workflow.permissions.contents, "write");
  assert.match(workflow.jobs.timeline.steps[2].run, /git add timeline\.svg/);
  const inputs = async () => parse(await page.inputValue("#workflow")).jobs.timeline.steps[1].with;
  assert.equal((await inputs()).owner, "next");
  assert.equal((await inputs())["private-token"], undefined);
  await page.fill("#privateName", "hidden-fixture");
  await page.fill("#alias", "Alias");
  await page.click("#add");
  assert.equal((await inputs())["private-token"], "${{ secrets.TIMELINE_PRIVATE_TOKEN }}");
  assert.deepEqual(JSON.parse(await page.inputValue("#secret")), {"hidden-fixture":"Alias"});
  for (const id of ["#workflow", "#config", "#markdown"]) {
    assert.doesNotMatch(await page.inputValue(id), /hidden-fixture/);
  }
  assert.doesNotMatch(await page.innerHTML("#preview"), /NaN|hidden-fixture/);
  await page.getByLabel("Display name").last().fill(" ");
  assert.equal(await page.inputValue("#secret"), "");
  assert.equal(await page.isDisabled("#workflowDownload"), true);
  assert.doesNotMatch(await page.innerHTML("#preview"), /hidden-fixture/);
  await page.click("#none");
  assert.deepEqual(JSON.parse(await page.inputValue("#config")).exclude, ["public-demo"]);
  await page.fill("#owner", "bad: owner");
  assert.equal(await page.inputValue("#workflow"), "");
  console.log("Configurator checks passed");
} finally {
  await browser.close();
}
