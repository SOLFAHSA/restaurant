// Shared steps that follow what a user does in the Restaurant POS.
const { expect } = require("@playwright/test");

function credentials(role) {
    const user = process.env[`E2E_${role}_USER`];
    const password = process.env[`E2E_${role}_PASSWORD`];
    if (!user || !password) {
        throw new Error(`Define E2E_${role}_USER y E2E_${role}_PASSWORD para ejecutar esta prueba.`);
    }
    return { user, password };
}

async function login(page, role) {
    const { user, password } = credentials(role);
    const response = await page.request.post("/api/method/login", { form: { usr: user, pwd: password } });
    expect(response.ok(), `Inicio de sesión de ${user}`).toBeTruthy();
}

async function openPos(page) {
    await page.goto("/app/restaurant-pos");
    await expect(page.locator(".rpos-nav-tab", { hasText: "Caja" })).toBeVisible();
    await expect(page.locator(".rpos-prod-card").first()).toBeVisible();
    await openShiftIfAsked(page);
    // Any other dialog at start means the seed data is incomplete.
    const dialog = page.locator(".rpos-modal-backdrop");
    if (await dialog.isVisible()) {
        const text = (await dialog.innerText()).replace(/\s+/g, " ").slice(0, 80);
        throw new Error(`El POS abrió una ventana antes de empezar ("${text}").`);
    }
}

// Like a cashier starting the day: without an open shift the POS asks for one, so open it with the
// starting cash (E2E_OPENING_CASH, 0 by default) in the first payment method.
async function openShiftIfAsked(page) {
    const submit = page.locator("[data-shift-open]");
    try {
        await submit.waitFor({ state: "visible", timeout: 3000 });
    } catch {
        return; // The user already has an open shift.
    }
    await page.locator("[data-open-mop]").first().fill(process.env.E2E_OPENING_CASH || "0");
    await submit.click();
    await expect(submit, "Apertura del turno de caja").toBeHidden();
}

async function addProduct(page, itemName) {
    await page.locator(".rpos-prod-card", { hasText: itemName }).first().click();
    await expect(page.locator("[data-line-idx]", { hasText: itemName }).first()).toBeVisible();
}

module.exports = {
    addProduct,
    itemName: () => process.env.E2E_ITEM || "BALEADA",
    login,
    openPos,
};
