// Floor backgrounds shared by the area form, the floor map designer and the restaurant POS.
// The server keeps the allowed values (table_management.ALLOWED_BACKGROUNDS); this is only how they look.
(() => {
    if (frappe.restaurant_floor) return;
    const CUSTOM_IMAGE = "Imagen propia";
    const DEFAULT = "Madera cálida";
    const backgrounds = [
        { value: "Madera cálida", css: "bg-warm-wood", fill: "#d9b98e", stroke: "#c49e6c" },
        { value: "Cerámica clara", css: "bg-light-tile", fill: "#efe9de", stroke: "#dcd3c2" },
        { value: "Madera gris", css: "bg-grey-wood", fill: "#d4d8dd", stroke: "#b8c0cc" },
        { value: "Césped", css: "bg-grass", fill: "#2f7d20", stroke: "#256619" },
        { value: "Concreto pulido", css: "bg-polished-concrete", fill: "#c9ccce", stroke: "#a9aeb2" },
        { value: "Adoquín", css: "bg-cobblestone", fill: "#b6a48d", stroke: "#94826c" },
        { value: "Piso oscuro", css: "bg-dark-floor", fill: "#3a3f47", stroke: "#272b31" },
        { value: "Liso neutro", css: "bg-plain-neutral", fill: "#f1f5f9", stroke: "#cbd5e1" },
        { value: CUSTOM_IMAGE, css: "bg-custom-image", fill: "#e2e8f0", stroke: "#94a3b8" },
    ];
    const byValue = new Map(backgrounds.map((background) => [background.value, background]));

    frappe.restaurant_floor = {
        CUSTOM_IMAGE,
        DEFAULT,
        backgrounds,
        get(value) {
            return byValue.get(value) || byValue.get(DEFAULT);
        },
        cssClass(value) {
            return this.get(value).css;
        },
        selectOptions() {
            return backgrounds.map((background) => background.value).join("\n");
        },
        // Inline style for a custom image floor, already escaped for an HTML attribute.
        imageStyle(value, image) {
            if (value !== CUSTOM_IMAGE || !image) return "";
            const url = String(image).replace(/["\\\n\r()]/g, encodeURIComponent);
            return `--rtm-floor-image:url(&quot;${frappe.utils.escape_html(url)}&quot;)`;
        },
    };
})();
