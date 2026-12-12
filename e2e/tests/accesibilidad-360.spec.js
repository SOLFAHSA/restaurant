// Accessibility & 360px mobile layout verification (Module 9, Class 1).
const { test, expect } = require("@playwright/test");
const { login, waitForDesk } = require("./helpers");

const MOBILE_VIEWPORT = { width: 360, height: 640 };

async function assertNoHorizontalOverflow(page, label) {
    const metrics = await page.evaluate(() => ({
        scrollWidth: document.documentElement.scrollWidth,
        clientWidth: document.documentElement.clientWidth,
    }));
    expect(
        metrics.scrollWidth,
        `${label}: desbordamiento horizontal a 360 px (${metrics.scrollWidth} > ${metrics.clientWidth})`,
    ).toBeLessThanOrEqual(metrics.clientWidth + 2);
}

async function assertImagesHaveAlt(page, label) {
    const missingAlt = await page.evaluate(() =>
        [...document.querySelectorAll("img")]
            .filter(img => !img.hasAttribute("alt"))
            .map(img => img.getAttribute("src") || "(sin src)"),
    );
    expect(missingAlt, `${label}: imágenes sin atributo alt`).toEqual([]);
}

test.describe("Accesibilidad básica y diseño móvil a 360 px", () => {
    test.use({ viewport: MOBILE_VIEWPORT });

    test("A1 · Dado el tablero, KDS, reportes y POS a 360 px, cuando un supervisor los abre, entonces no hay desbordamiento horizontal ni imágenes sin alt", async ({ page }) => {
        await login(page, "ADMIN");

        const routes = [
            ["/app/restaurant-dashboard", "Tablero", ".rd-page"],
            ["/app/restaurant-kds", "Cocina KDS", ".rkds-shell"],
            ["/app/restaurant-reports", "Reportes", ".restaurant-reports"],
            ["/app/restaurant-pos", "POS", ".rpos-shell"],
        ];

        for (const [url, label, readySelector] of routes) {
            await page.goto(url);
            await waitForDesk(page);
            await page.locator(readySelector).first().waitFor({ state: "visible" });
            await assertNoHorizontalOverflow(page, label);
            await assertImagesHaveAlt(page, label);
        }
    });

    test("A2 · Dado el formulario de acceso /login a 360 px, cuando se carga sin sesión, entonces no desborda horizontalmente y las imágenes tienen alt", async ({ browser }) => {
        const context = await browser.newContext({ viewport: MOBILE_VIEWPORT });
        const page = await context.newPage();
        try {
            await page.goto("/login");
            await page.locator('input[type="password"]').waitFor({ state: "visible" });
            await assertNoHorizontalOverflow(page, "/login");
            await assertImagesHaveAlt(page, "/login");
        } finally {
            await context.close();
        }
    });
});
