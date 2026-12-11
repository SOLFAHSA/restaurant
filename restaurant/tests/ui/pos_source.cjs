// The POS source as the browser runs it: the page file, then each part in restaurant_pos.bundle.js order.
const fs = require("node:fs");
const path = require("node:path");

const app = path.join(__dirname, "../..");

module.exports = function posSource() {
    const bundle = fs.readFileSync(path.join(app, "public/js/restaurant_pos.bundle.js"), "utf8");
    const parts = [...bundle.matchAll(/^import "(.+)";$/gm)].map(match => path.join(app, "public/js", match[1]));
    const files = [path.join(app, "restaurant/page/restaurant_pos/restaurant_pos.js"), ...parts];
    return files.map(file => fs.readFileSync(file, "utf8")).join("\n");
};
