import AxeBuilder from "@axe-core/playwright";
import { test, expect } from "@playwright/test";
import chapter from "../src/content/scripture/web-jonah-4.json";

test("the opening leads from a human question into the actual Scripture scene", async ({ page }, testInfo) => {
  await page.emulateMedia({ reducedMotion: "reduce" });
  const errors: string[] = [];
  page.on("pageerror", error => errors.push(error.message));
  await page.goto("/");
  await expect(page.getByRole("heading", { name: "A city is spared. Why is Jonah angry?" })).toBeInViewport();
  const enter = page.getByRole("link", { name: "Step into Jonah 4" });
  await expect(enter).toBeInViewport();
  const dimensions = await enter.boundingBox();
  expect(dimensions?.height).toBeGreaterThanOrEqual(44);
  await expect(page.locator("blockquote").first()).toHaveText(chapter.verses.find(verse => verse.number === 4)?.text ?? "");
  const art = page.locator("#opening-art");
  await expect(art).toContainText("Later Christian art");
  await expect.poll(() => art.locator("img").evaluate(img => (img as HTMLImageElement).naturalWidth)).toBeGreaterThan(0);
  expect((await new AxeBuilder({ page }).include("main").withTags(["wcag2a", "wcag2aa", "wcag21aa", "wcag22aa"]).analyze()).violations).toEqual([]);
  await page.screenshot({ path: testInfo.outputPath("story-threshold.png") });
  await art.locator("summary").focus();
  await page.keyboard.press("Enter");
  await expect(art).toContainText("not a portrait of Jonah");
  await expect(art.getByRole("link", { name: "Source record & rights" })).toHaveAttribute("href", "https://www.clevelandart.org/art/1965.239");
  await art.locator("summary").click();
  await page.getByRole("link", { name: "Find another story" }).click();
  await expect(page.locator("#encounters")).toBeFocused();
  await expect(page.getByRole("link", { name: "Meet Perpetua & Felicity", exact: true })).toBeVisible();
  await expect(page.getByRole("link", { name: "Find Nineveh in the atlas" })).toHaveAttribute("href", "/explore/?place=nineveh&from=jonah-3-mercy");
  await enter.click();
  await expect(page).toHaveURL(/\/jonah\/#jonah-4-anger$/);
  await expect(page.locator('[data-scene="jonah-4-anger"] [data-reference="4:4"]')).toBeVisible();
  expect(errors).toEqual([]);
});

test("the first viewport remains usable without JavaScript or motion at 320 pixels", async ({ browser, baseURL }) => {
  const context = await browser.newContext({ javaScriptEnabled: false, viewport: { width: 320, height: 720 }, reducedMotion: "reduce" });
  try {
    const page = await context.newPage();
    await page.goto(`${baseURL}/human-story/`);
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
    await page.getByRole("link", { name: "Step into Jonah 4" }).click();
    await expect(page.locator('[data-reference="4:4"]')).toBeVisible();
  } finally {
    await context.close();
  }
});
