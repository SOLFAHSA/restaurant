"""Mark the items the restaurant POS already shows, so none disappears with the new checkbox (idempotent).

Until this patch the POS listed every active sales item outside three fixed groups. The checkbox
"Mostrar en el POS de restaurante" now decides it; fixtures install fields after patches run, so the
field is created here from its own fixture definition.
"""

import json
import os

import frappe
from frappe.custom.doctype.custom_field.custom_field import create_custom_field

FIELD = "Item-restaurant_pos_visible"
# Groups the POS hid before the checkbox existed.
PREVIOUSLY_HIDDEN_GROUPS = ("Servicios", "Sub-ensambles", "Materia prima")


def execute():
    if not frappe.db.has_column("Item", "restaurant_pos_visible"):
        create_custom_field("Item", _fixture_definition())
    already_marked = frappe.db.count("Item", {"restaurant_pos_visible": 1})
    if already_marked:
        return  # The checkbox is already in use: respect it.
    items = frappe.get_all(
        "Item",
        filters={
            "disabled": 0,
            "is_sales_item": 1,
            "has_variants": 0,
            "is_fixed_asset": 0,
            "item_group": ["not in", PREVIOUSLY_HIDDEN_GROUPS],
        },
        pluck="name",
    )
    for name in items:
        # Direct write: no new version or validation on items that may already be sold.
        frappe.db.set_value("Item", name, "restaurant_pos_visible", 1, update_modified=False)
    frappe.logger("restaurant").info(f"mark_restaurant_pos_items: marked={len(items)}")


def _fixture_definition():
    path = os.path.join(frappe.get_app_path("restaurant", "fixtures"), "custom_field.json")
    with open(path, encoding="utf-8") as fixture:
        field = next(row for row in json.load(fixture) if row["name"] == FIELD)
    return {key: value for key, value in field.items() if key not in ("doctype", "name", "dt", "module")}
