import { test, expect } from "@playwright/test";
import AxeBuilder from "@axe-core/playwright";
test("demo and report", async ({ page }) => {
  await page.goto("/");
  for (const width of [375, 768, 1440]) {
    await page.setViewportSize({ width, height: 950 });
    await expect(page.getByText("Try demo")).toBeVisible();
    expect(
      await page.evaluate(() => document.body.scrollWidth),
    ).toBeLessThanOrEqual(width);
  }
  await page.locator(".recharts-pie").first().waitFor();
  await page.evaluate(() => window.scrollTo(0, 0));
  await page.screenshot({ path: "../docs/home.png" });
  const scan = async () =>
    expect(
      (
        await new AxeBuilder({ page }).withTags(["wcag2a", "wcag2aa"]).analyze()
      ).violations.map((x) => [x.id, x.nodes[0].html]),
    ).toEqual([]);
  await scan();
  await page.getByText("Try demo").click();
  await expect(page.getByText("Skill coverage")).toBeVisible({
    timeout: 15000,
  });
  await page.locator(".recharts-pie").first().waitFor();
  await page.evaluate(() => window.scrollTo(0, 0));
  await page.screenshot({ path: "../docs/dashboard.png" });
  await scan();
  await page.getByLabel("Toggle theme").click();
  await page.setViewportSize({ width: 375, height: 812 });
  expect(await page.evaluate(() => document.body.scrollWidth)).toBe(375);
  await scan();
  await page.getByText("View report").click();
  const download = page.waitForEvent("download");
  await page.getByText("Download PDF").click();
  expect((await download).suggestedFilename()).toContain("pdf");
});
test("upload validation, loading and errors", async ({ page }) => {
  await page.goto("/");
  await page.getByText("Get started").click();
  await page.getByRole("button", { name: "Analyze resume" }).click();
  await expect(page.getByText("Choose your resume.")).toBeVisible();
  await page.route("**/api/v1/resume/parse", (route) =>
    route.fulfill({ json: { text: "Extracted skills" } }),
  );
  await page
    .locator("input[type=file]")
    .setInputFiles("../samples/sample-resume.pdf");
  await expect(page.getByText("Extracted skills")).toBeVisible();
  await page.locator("textarea").fill("Required: React and CSS");
  await page.route("**/api/v1/analyze", async (route) => {
    await new Promise((r) => setTimeout(r, 500));
    await route.fulfill({ status: 503, json: { error: { message: "Busy" } } });
  });
  await page.getByRole("button", { name: "Analyze resume" }).click();
  await expect(page.getByRole("status")).toBeVisible();
  await expect(page.getByRole("alert")).toContainText("Busy");
});
test("real upload on tablet", async ({ page }) => {
  await page.setViewportSize({ width: 768, height: 1024 });
  await page.goto("/");
  await page.getByText("Get started").click();
  await page
    .locator("input[type=file]")
    .setInputFiles("../samples/sample-data-resume.pdf");
  await expect(page.locator("pre")).toContainText("Tableau");
  await page
    .locator("textarea")
    .fill("Data Analyst\nRequired: Python, SQL\nPreferred: AWS");
  await page.getByRole("button", { name: "Analyze resume" }).click();
  await expect(
    page.getByRole("heading", { name: "Data Analyst" }),
  ).toBeVisible();
  await expect(page.getByText("AWS", { exact: true })).toBeVisible();
  await page.getByText("Analyze another resume").click();
  await expect(page.locator("textarea")).toHaveValue("");
});
