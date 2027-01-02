import { chromium } from "playwright";
import { readFile } from "node:fs/promises";
import { parse } from "yaml";
import { pathToFileURL } from "node:url";
import assert from "node:assert/strict";

const browser = await chromium.launch();
try {
  const page = await browser.newPage();
  const year = new Date().getUTCFullYear();
  await page.route("https://api.github.com/**", route => {
    const url = route.request().url();
    const json = url.includes("/releases?") ? [
      {tag_name:"stable",published_at:year+"-01-02T18:00:00Z",draft:false,prerelease:false},
      {tag_name:"zeta",published_at:year+"-01-01T10:00:00Z",draft:false,prerelease:false},
      {tag_name:"alpha",published_at:year+"-01-01T08:00:00Z",draft:false,prerelease:true}
    ] : url.includes("/commits?") ? [{commit:{committer:{date:year+"-01-02T08:00:00Z"}}}] : [
      {name:"public-demo",size:1,created_at:year+"-01-01",pushed_at:year+"-02-01"}
    ];
    return route.fulfill({json});
  });
  await page.goto(pathToFileURL("docs/index.html").href);
  await page.fill("#owner", "demo");
  await page.click("#load");
  await page.waitForSelector(".repo");
  assert.match(await page.innerHTML("#preview"), /Annual project activity/);
  assert.equal(await page.locator("#periodCompatibility").isVisible(), false);
  await page.click("#activity");
  await page.waitForFunction(() => document.querySelector("#activityMessage").textContent === "Activity details loaded.");
  assert.match(await page.innerHTML("#preview"), /stable \+2<\/text>/);
  await page.check("#majors");
  assert.match(await page.textContent("#preview"), /stable · 3 releases/);
  assert.equal(await page.locator('#preview path[stroke-width="1"]').count(), 1);
  await page.uncheck("#majors");
  await page.uncheck("#includePrereleases");
  assert.match(await page.innerHTML("#preview"), /stable \+1<\/text>/);
  await page.selectOption("#period", "multi-year");
  assert.equal(await page.locator("#periodCompatibility").isVisible(), true);
  await page.fill("#firstYear", String(year-1));
  await page.locator("#firstYear").blur();
  assert.match(await page.innerHTML("#preview"), new RegExp((year-1)+"–"+year));
  assert.equal(JSON.parse(await page.inputValue("#config")).start_year, year-1);
  await page.fill("#lastYear", String(year-2));
  await page.locator("#lastYear").blur();
  assert.ok(await page.isDisabled("#download"));
  await page.fill("#lastYear", String(year));
  await page.locator("#lastYear").blur();
  await page.selectOption("#period", "all-time");
  assert.equal(JSON.parse(await page.inputValue("#config")).period, "all-time");
  assert.equal(await page.locator("#periodCompatibility").isVisible(), true);
  await page.selectOption("#period", "annual");
  await page.fill("#firstYear", String(year));
  await page.locator("#firstYear").blur();
  assert.match(await page.innerHTML("#preview"), /Annual project activity/);
  await page.uncheck("#showGaps");
  await page.fill("#gapDays", "45");
  await page.uncheck("#showVersions");
  await page.uncheck("#includePrereleases");
  await page.uncheck("#showReleases");
  const appearance = JSON.parse(await page.inputValue("#config"));
  assert.equal(appearance.show_commit_gaps, false);
  assert.equal(appearance.inactivity_days, 45);
  assert.equal(appearance.show_version_labels, false);
  assert.equal(appearance.include_prereleases, false);
  assert.equal(appearance.show_release_markers, false);
  await page.fill("#owner", "next");
  assert.match(await page.inputValue("#markdown"), /next\/next\/main/);
  await page.fill("#destination", "public-images");
  assert.equal(await page.inputValue("#markdown"),
    "![Project Development Timeline](https://raw.githubusercontent.com/next/public-images/main/timeline.svg)");
  assert.equal(await page.getAttribute("#secretSettings", "href"), "https://github.com/next/public-images/settings/secrets/actions");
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
  const legendText = () => page.textContent("#preview #legend");
  assert.doesNotMatch(await legendText(), /No commits|release/i);
  await page.check("#majors");
  assert.doesNotMatch(await legendText(), /Major release/);
  await page.uncheck("#majors");
  await page.check("#showReleases");
  for (const [id, key, legend] of [
    ["density", "show_commit_density", "Weekly commits"],
    ["archives", "show_archived", "Archived"],
    ["majors", "highlight_major_releases", "Major release"],
  ]) {
    assert.equal(JSON.parse(await page.inputValue("#config"))[key], false);
    await page.check("#" + id);
    assert.equal(JSON.parse(await page.inputValue("#config"))[key], true);
    assert.ok((await legendText()).includes(legend));
    await page.uncheck("#" + id);
    assert.ok(!(await legendText()).includes(legend));
  }
  assert.ok(await page.isDisabled("#contrast"));
  await page.check("#density");
  assert.equal(await page.inputValue("#contrast"), "balanced");
  await page.click("#activity");
  await page.waitForFunction(() => document.querySelector("#activityMessage").textContent === "Activity details loaded.");
  for (const [style, opacity] of [["soft", "0.4500"], ["balanced", "0.3000"], ["strong", "0.1500"]]) {
    await page.selectOption("#contrast", style);
    assert.equal(JSON.parse(await page.inputValue("#config")).density_style, style);
    assert.equal(await page.locator("#weekly-scale stop").count(), 5);
    assert.equal(await page.locator("#weekly-scale stop").first().getAttribute("stop-opacity"), opacity);
    assert.equal(await page.locator("#preview linearGradient[id^=density-] stop").first().getAttribute("stop-opacity"), opacity);
  }
  await page.uncheck("#density");
  assert.equal(await page.locator("#preview stop").count(), 0);
  const workflow = parse(await page.inputValue("#workflow"));
  assert.ok((await page.inputValue("#markdown")).endsWith(" <!-- gittimeline -->"));
  const example = parse(await readFile("examples/use-gittimeline.example.yml", "utf8"));
  assert.equal(workflow.jobs.timeline.steps[0].uses, example.jobs.timeline.steps[0].uses);
  assert.equal(workflow.jobs.timeline.steps[2].run, example.jobs.timeline.steps[2].run);
  for (const installer of [workflow, example]) {
    assert.equal(installer.jobs.timeline.steps[1].uses, "gunmin20/git-timeline@v1.6.0");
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
  assert.doesNotMatch(await legendText(), /Private/);
  await page.check("#privateBadge");
  assert.match(await page.inputValue("#workflow"), /git-timeline@v1[.]6[.]0/);
  assert.equal(JSON.parse(await page.inputValue("#config")).show_private_badge, true);
  assert.match(await legendText(), /Private/);
  assert.equal(await page.locator('#preview path[d^="M3 5V3.7"]').count(), 2);
  assert.doesNotMatch(await page.innerHTML("#preview"), /hidden-fixture/);
  await page.uncheck("#privateBadge");
  assert.doesNotMatch(await legendText(), /Private/);
  await page.fill("#privateName", "HIDDEN-FIXTURE");
  await page.fill("#alias", "Duplicate");
  await page.click("#add");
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
  // Use a fresh page so earlier controls and secrets cannot affect these checks.
  const rollover = await browser.newPage();
  await rollover.route("https://api.github.com/**", route => route.fulfill({json: [
    {name:"recent", size:1, created_at:(year-1)+"-01-01", pushed_at:(year-1)+"-12-31"},
    {name:"older", size:1, created_at:(year-3)+"-01-01", pushed_at:(year-2)+"-02-10"}
  ]}));
  await rollover.goto(pathToFileURL("docs/index.html").href);
  await rollover.fill("#owner", "example");
  await rollover.click("#load");
  await rollover.waitForSelector(".repo");
  const settings = async () => JSON.parse(await rollover.inputValue("#config"));
  const action = async () => parse(await rollover.inputValue("#workflow")).jobs.timeline.steps[1].uses;
  const preview = async () => rollover.textContent("#preview");
  const pin = rollover.getByLabel("Keep older across years");
  assert.equal(await rollover.inputValue("#retention"), "auto");
  assert.ok((await preview()).includes("Last activity"));
  await rollover.selectOption("#retention", "strict");
  assert.equal((await settings()).keep_past_projects, false);
  assert.match(await preview(), /No matching repositories/);
  await rollover.selectOption("#retention", "auto");
  assert.equal(Object.hasOwn(await settings(), "keep_past_projects"), false);
  assert.equal(await action(), "gunmin20/git-timeline@v1.6.0");
  assert.ok((await preview()).includes("Last activity · "+(year-1)+"-12-31"));
  assert.doesNotMatch(await preview(), /older/);
  assert.doesNotMatch(await rollover.innerHTML("#preview"), /L196 /);
  await pin.check();
  assert.deepEqual((await settings()).projects.older, {});
  assert.match(await preview(), /older/);
  await rollover.getByLabel("Select older").uncheck();
  assert.deepEqual((await settings()).exclude, ["older"]);
  assert.doesNotMatch(await preview(), /older/);
  await rollover.getByLabel("Select older").check();
  await rollover.selectOption("#period", "multi-year");
  assert.equal(await pin.isVisible(), false);
  assert.match(await preview(), /No matching repositories/);
  await rollover.selectOption("#retention", "all");
  assert.equal((await settings()).keep_past_projects, true);
  assert.equal(await action(), "gunmin20/git-timeline@v1.6.0");
  assert.match(await preview(), /older/);
  await rollover.selectOption("#retention", "strict");
  assert.equal(await action(), "gunmin20/git-timeline@v1.6.0");
  assert.match(await preview(), /No matching repositories/);
  console.log("Configurator checks passed");
} finally {
  await browser.close();
}
