import { test, expect } from "@playwright/test";
test.skip(
  !process.env.LEGAL_DESK_KEYLESS_UI,
  "Run against a local Evidence-Only service",
);
test("real citations, conflicts, inspector and compact layout", async ({
  page,
}) => {
  await page.goto("/");
  await expect(page.locator("aside .status")).toContainText("ראיות בלבד");
  const field = page.locator("main input");
  const ask = async (q) => {
    await field.fill(q);
    await field.press("Enter");
    await expect(page.locator(".label")).toBeVisible();
  };
  await ask(
    "מה תקופת ההודעה המוקדמת לפי ההסכם בתיק, ומתי הפגישה הבאה עם הלקוח?",
  );
  await expect(page.locator(".lead strong")).toHaveText("45 ימים");
  await expect(page.locator(".meeting")).toContainText("12.05.2030");
  await page.screenshot({ path: test.info().outputPath("answer.png") });
  const box = await page.locator(".composer form").boundingBox();
  expect(box.y + box.height).toBeLessThanOrEqual(720);
  await page.locator(".support summary").click();
  await expect(page.locator(".passages article")).toHaveCount(3);
  await page.locator(".support summary").click();
  for (const [i, n] of ["45", "30", "60"].entries()) {
    await page.locator(".refs button").nth(i).click();
    await expect(page.locator("dialog mark")).toContainText(n);
    await page.keyboard.press("Escape");
    await expect(page.locator(".refs button").nth(i)).toBeFocused();
  }
  await page.getByText("בדיקת מקורות", { exact: true }).click();
  await expect(page.locator("dialog")).toContainText("נשלחו למודל · 0");
  await page.keyboard.press("Escape");
  await page.locator("aside select").selectOption("B-202");
  await ask("מהי תקופת ההודעה המוקדמת?");
  await page.locator(".refs button").click();
  await expect(page.locator("dialog mark")).toContainText("90");
  await page.keyboard.press("Escape");
  await page.locator("aside select").selectOption("public");
  await ask("האם יש למסור הודעת התפטרות בכתב ומראש?");
  await expect(page.locator(".refs a")).toHaveAttribute(
    "href",
    /^https:\/\/(www\.)?kolzchut\.org\.il\//,
  );
  await expect(page.locator(".meeting")).toHaveCount(0);
});
