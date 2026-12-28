import { test, expect } from "@playwright/test";
test.beforeEach(async ({ page }) => {
  await page.route("**/api/**", (route) => {
    const url = new URL(route.request().url());
    const collection = url.searchParams.get("collection");
    const json = url.pathname.endsWith("health")
      ? { mode: "EVIDENCE_ONLY" }
      : url.pathname.endsWith("collections")
        ? { public: { status: "PARTIAL", notice: "אוסף המקורות חלקי" } }
        : url.pathname.endsWith("ask")
          ? {
              collection: route.request().postDataJSON().collection,
              documents: { text: "מידע לדוגמה", citations: [] },
              meeting: { status: "NO_MEETING" },
              generation: {
                generated_by: "rules",
                llm_outcome: "skipped_no_key",
              },
              evidence: {
                chunks_retrieved: [],
                chunks_sent: [],
                chunks_excluded: [],
                payload_match: null,
              },
            }
          : {
              collection,
              documents: Array.from(
                { length: collection === "case:A-101" ? 3 : 1 },
                (_, i) => ({ doc_id: String(i), doc_name: "חוזה" }),
              ),
            };
    return route.fulfill({ json });
  });
});
test("RTL keyboard question and evidence focus restoration", async ({
  page,
}) => {
  await page.goto("/");
  await expect(page.getByText("3 מסמכים בתיק A-101")).toBeVisible();
  const q = page.locator("main input");
  await q.fill("שאלה חדשה בתיק");
  await q.press("Enter");
  await expect(page.getByText("מידע לדוגמה")).toBeVisible();
  await expect(q).toBeFocused();
  const button = page.getByText("בדיקת מקורות", { exact: true });
  await button.click();
  await expect(page.getByText("נשלחו למודל · 0")).toBeVisible();
  await page.keyboard.press("Escape");
  await expect(button).toBeFocused();
  await page.locator("aside select").selectOption("B-202");
  await expect(page.getByText("מידע לדוגמה")).toHaveCount(0);
  await expect(page.getByText("מסמך אחד בתיק B-202")).toBeVisible();
});
test("compact portal, search and keyboard switch", async ({ page }) => {
  await page.setViewportSize({ width: 620, height: 720 });
  await page.goto("/");
  await page.locator(".deskhome").click();
  await page.locator(".find input").fill("b202");
  await page.locator(".find input").press("Enter");
  await expect(page.locator("header span").first()).toHaveText("תיק B-202");
  await page.locator("header button").first().click();
  await expect(page.locator("aside select")).toBeFocused();
  await page.keyboard.press("Escape");
  await expect(page.locator("aside")).not.toBeVisible();
});

test("persistent status stays out of layout and document errors never become zero counts", async ({
  page,
}) => {
  await page.route("**/api/documents?*", (route) =>
    route.fulfill({ status: 503, body: "" }),
  );
  await page.goto("/");
  await expect(page.getByText(/טעינת המסמכים נכשלה/)).toBeVisible();
  await page.locator("main input").fill("שלום");
  await page.locator("main input").press("Enter");
  await expect(page.locator("#announcement")).toHaveText("התשובה מוכנה");
  expect(
    (await page.locator("#announcement").boundingBox()).height,
  ).toBeLessThanOrEqual(1);
});
