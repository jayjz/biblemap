import { expect, test } from "@playwright/test";
import AxeBuilder from "@axe-core/playwright";
import scope from "../docs/release/publication-scope.json";
import { SITE_ROUTE_GROUPS } from "../src/features/navigation/site-routes";

const directory = SITE_ROUTE_GROUPS.flatMap(group => [...group.links]);

test("the homepage lists only real visitor routes with useful descriptions", async ({ page, request }) => {
  await page.goto("/");
  const top = page.getByRole("navigation", { name: "Main navigation" });
  await expect(top.getByRole("link", { name: "Bible stories" })).toHaveAttribute("href", "/human-story/worlds/stories/");
  await expect(top.getByRole("link", { name: "Atlas" })).toHaveAttribute("href", "/explore/");
  const menu = page.locator("[data-site-route-menu]").first();
  await menu.locator("summary").click();
  const nav = menu.getByRole("navigation", { name: "BibleMap routes" });
  await expect(nav.getByRole("link")).toHaveCount(directory.length);
  for (const { title, href, cue } of directory) {
    const link = nav.getByRole("link", { name: `${title} ${cue}`, exact: true });
    await expect(link).toHaveAttribute("href", href);
    const route = href.split("#")[0];
    expect(scope.routes.some(entry => entry.route === route && ["complete", "provisional"].includes(entry.maturity))).toBe(true);
    expect((await request.get(route)).status()).toBe(200);
  }
  await nav.getByRole("link", { name: /^Pliny Read a Roman governor/ }).focus();
  await page.keyboard.press("Escape");
  await expect(nav).toBeHidden();
  await expect(menu.locator("summary")).toBeFocused();
});

test("the route directory fits a narrow touch viewport and follows the reader", async ({ page }, testInfo) => {
  await page.setViewportSize({ width: 320, height: 720 });
  await page.goto("/");
  await page.locator("[data-site-route-menu] > summary").click();
  const menu = page.getByRole("navigation", { name: "BibleMap routes" });
  const bounds = await menu.boundingBox();
  expect(bounds?.x).toBeGreaterThanOrEqual(0);
  expect((bounds?.x ?? 0) + (bounds?.width ?? 0)).toBeLessThanOrEqual(320);
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBe(320);
  const target = menu.getByRole("link", { name: /^Jonah Read all four chapters/ });
  expect((await target.boundingBox())?.height).toBeGreaterThanOrEqual(44);
  expect((await new AxeBuilder({ page }).include("[data-site-route-menu]").withTags(["wcag2a", "wcag2aa", "wcag21aa", "wcag22aa"]).analyze()).violations).toEqual([]);
  await page.screenshot({ path: testInfo.outputPath("mobile-routes.png") });
  await target.click();
  await expect(page).toHaveURL(/\/jonah\/$/);
  await page.locator("[data-site-route-menu] > summary").click();
  const readerMenu = page.getByRole("navigation", { name: "BibleMap routes" });
  await expect(readerMenu.getByRole("link", { name: /^Jonah Read all four chapters/ })).toHaveAttribute("aria-current", "page");
  await readerMenu.getByRole("link", { name: /^Biblical atlas Locate cities/ }).click();
  await expect(page).toHaveURL(/\/explore\/$/);
  await page.locator("[data-site-route-menu] > summary").click();
  const atlasMenu = page.getByRole("navigation", { name: "BibleMap routes" });
  await expect(atlasMenu.getByRole("link", { name: /^Biblical atlas Locate cities/ })).toHaveAttribute("aria-current", "page");
  const atlasBounds = await atlasMenu.boundingBox();
  expect(atlasBounds?.x).toBeGreaterThanOrEqual(0);
  await atlasMenu.getByRole("link", { name: /^Nineveh Set Jonah’s story/ }).click();
  await expect(page).toHaveURL(/\/nineveh\/$/);
});

test("the menu and story links also work with JavaScript disabled", async ({ browser, baseURL }) => {
  const context = await browser.newContext({ javaScriptEnabled: false, viewport: { width: 320, height: 720 } });
  try {
    const page = await context.newPage();
    await page.goto(`${baseURL}/`);
    await page.locator("[data-site-route-menu] > summary").click();
    await page.getByRole("navigation", { name: "BibleMap routes" }).getByRole("link", { name: /^Pliny Read a Roman governor/ }).click();
    await expect(page).toHaveURL(/\/human-story\/pliny\/$/);
    await expect(page.getByRole("heading", { level: 1 })).toBeVisible();
  } finally {
    await context.close();
  }
});
