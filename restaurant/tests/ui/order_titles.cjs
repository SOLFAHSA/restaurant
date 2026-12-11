// The POS shows each account with the same number the server gave it (ORD-00210 -> 00210), like the KDS and the ticket.
const assert = require("node:assert/strict");
const { test } = require("node:test");
const vm = require("node:vm");

const source = require("./pos_source.cjs")();
const POS = vm.runInNewContext(source + "\nLeafRestaurantPOS;", { frappe: { pages: { "restaurant-pos": {} } }, format_currency: String });
const pos = Object.create(POS.prototype);

test("Dada una cuenta de mesa sin nombre propio, entonces muestra la mesa y el número que dio el servidor", () => {
    const titles = pos.formatOrderRowTitles({ name: "ORD-00210", order_name: "Mesa 5", table_label: "5" });
    assert.equal(titles.title, "T 5 - 00210");
});

test("Dada una cuenta sin mesa y sin nombre, entonces muestra el número que guardó el servidor", () => {
    assert.equal(pos.formatOrderRowTitles({ name: "ORD-00210", order_name: "00210" }).title, "00210");
});

test("Dada una cuenta vieja llamada «Orden 1234», entonces muestra el número de su ID y no uno calculado", () => {
    assert.equal(pos.formatOrderRowTitles({ name: "ORD-00007", order_name: "Orden 1234" }).title, "00007");
    assert.equal(pos.formatOrderRowTitles({ name: "ORD-00007", order_name: "Orden 1234", table_label: "2" }).title, "T 2 - 00007");
});

test("Dada una cuenta con nombre propio, entonces muestra ese nombre", () => {
    assert.equal(pos.formatOrderRowTitles({ name: "ORD-00210", order_name: "Cumpleaños Ana", table_label: "5" }).title, "Cumpleaños Ana");
});
