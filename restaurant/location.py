"""Restaurant area editor using native Frappe document persistence."""

import re

import frappe
from frappe import _
from frappe.utils import cint, cstr

from restaurant.utils import (
    check_readable_link as _check_readable_link,
    parse_whole_number as _whole_number,
    validate_bool_flag as _check_value,
    validate_image_upload,
)

from restaurant.table_management import (
    ALLOWED_BACKGROUNDS,
    CUSTOM_IMAGE_BACKGROUND,
    get_area_tables_list,
    parse_area_layout,
)

DOCTYPE = "Restaurant Area"
AREA_STATUSES = ("Activa", "Inactiva")
AREA_ICONS = ("Terraza", "Salón", "Barra", "Jardín")
EDITABLE_FIELDS = (
    "area_name", "branch", "display_order", "capacity", "status",
    "description", "image", "icon", "printer", "waiter",
    "allow_open_accounts", "color", "notes", "floor_background",
)


@frappe.whitelist()
def get_editor_context(name=None, for_list=False):
    """Return only documents the current user can read or create."""
    if name:
        doc = frappe.get_doc(DOCTYPE, name)
        doc.check_permission("read")
        doc.apply_fieldlevel_read_permissions()
    else:
        if frappe.utils.cint(for_list):
            if not frappe.has_permission(DOCTYPE, "read"):
                frappe.throw(_("No tienes permiso para consultar áreas del restaurante."), frappe.PermissionError)
        else:
            _require_create_permission()
        doc = frappe.new_doc(DOCTYPE)
    tables_available = bool(frappe.db.exists("DocType", "Restaurant Table"))
    return {
        "doc": doc.as_dict(),
        "can_write": bool(doc.has_permission("write")) if name else False,
        "can_create": bool(frappe.has_permission(DOCTYPE, "create")),
        "kds_available": False,
        "tables_available": tables_available,
        "tables": get_area_tables_list(doc.name) if (name and tables_available) else [],
        "elements": parse_area_layout(doc.layout_json) if name else [],
        "can_create_table": bool(frappe.has_permission("Restaurant Table", "create")) if tables_available else False,
        "can_write_table": bool(frappe.has_permission("Restaurant Table", "write")) if tables_available else False,
        "can_delete_table": bool(frappe.has_permission("Restaurant Table", "delete")) if tables_available else False,
    }


LIST_PAGE_LENGTH_LIMIT = 2500
LIST_FILTER_OPERATORS = ("=", "!=", "like", "not like", "is")
LIST_FILTER_STANDARD_FIELDS = ("owner", "_assign", "_user_tags")
LIST_FILTER_FIELDTYPES = ("Select", "Link", "Data", "Int", "Check")


def parse_area_list_filters(filters):
    """Validate the filters sent by the native list sidebar; values are escaped later by DatabaseQuery."""
    if not filters:
        return []
    filters = frappe.parse_json(filters)
    if not isinstance(filters, list) or len(filters) > 20:
        frappe.throw(_("Los filtros de áreas no tienen un formato válido."))
    meta = frappe.get_meta(DOCTYPE)
    clean = []
    for row in filters:
        if not isinstance(row, (list, tuple)) or len(row) < 4:
            frappe.throw(_("Los filtros de áreas no tienen un formato válido."))
        doctype, fieldname, operator, value = row[:4]
        docfield = meta.get_field(fieldname) if isinstance(fieldname, str) else None
        allowed_field = fieldname in LIST_FILTER_STANDARD_FIELDS or (
            docfield is not None and docfield.fieldtype in LIST_FILTER_FIELDTYPES
        )
        if (
            doctype != DOCTYPE or not allowed_field or operator not in LIST_FILTER_OPERATORS
            or not isinstance(value, (str, int, float)) or len(cstr(value)) > 140
        ):
            frappe.throw(_("Los filtros de áreas no tienen un formato válido."))
        clean.append([DOCTYPE, fieldname, operator, value])
    return clean


@frappe.whitelist()
def get_locations(search="", start=0, page_length=20, filters=None):
    """Return a bounded page using native role and user permission filters."""
    if not frappe.has_permission(DOCTYPE, "read"):
        frappe.throw(_("No tienes permiso para consultar áreas del restaurante."), frappe.PermissionError)
    if search is None:
        search = ""
    if not isinstance(search, str) or len(search) > 140:
        frappe.throw(_("La búsqueda debe ser un texto de hasta 140 caracteres."))
    search = search.strip()
    offset = _whole_number(start, _("Inicio de página"), 0)
    size = _whole_number(page_length, _("Tamaño de página"), 1)
    if size > LIST_PAGE_LENGTH_LIMIT:
        frappe.throw(_("El tamaño de página no puede superar 2500 áreas."))
    list_filters = parse_area_list_filters(filters)

    # Preserve native Frappe LIKE semantics; values are escaped by DatabaseQuery.
    pattern = "%" + search + "%"
    or_filters = {field: ["like", pattern] for field in ("area_name", "branch")} if search else None
    rows = frappe.get_list(
        DOCTYPE,
        fields=["name", "area_name", "branch", "capacity", "status", "icon", "color"],
        filters=list_filters,
        or_filters=or_filters,
        order_by="display_order asc, area_name asc, name asc",
        limit_start=offset,
        limit_page_length=size + 1,
    )
    return {
        "items": rows[:size],
        "has_next": len(rows) > size,
        "start": offset,
        "page_length": size,
    }


@frappe.whitelist(methods=["POST"])
def save_location(document):
    """Save an area without accepting permission flags or arbitrary fields."""
    if isinstance(document, str):
        document = frappe.parse_json(document)
    if not isinstance(document, dict):
        frappe.throw(_("Los datos del área no son válidos."))
    if document.get("doctype") not in (None, DOCTYPE):
        frappe.throw(_("El tipo de documento no corresponde a un área del restaurante."))

    name = document.get("name")
    is_new = bool(document.get("__islocal")) or not name
    if is_new:
        _require_create_permission()
        doc = frappe.new_doc(DOCTYPE)
    else:
        doc = frappe.get_doc(DOCTYPE, name)
        doc.check_permission("write")
        if not document.get("modified"):
            frappe.throw(_("Recarga el área antes de guardar los cambios."))
        # Document.save compares this client timestamp with the current row.
        doc.modified = document["modified"]

    for fieldname in EDITABLE_FIELDS:
        if fieldname in document:
            doc.set(fieldname, document[fieldname])
    if is_new:
        doc.insert()
    else:
        doc.save()
    _attach_floor_image(doc)
    doc.apply_fieldlevel_read_permissions()
    return doc.as_dict()


def _attach_floor_image(doc):
    """Link the uploaded floor image to its area, so users who can read the area can also load a private file."""
    if not doc.image:
        return
    file_name = frappe.db.get_value(
        "File",
        {"file_url": doc.image, "attached_to_name": ["is", "not set"], "owner": frappe.session.user},
        "name",
    )
    if file_name:
        frappe.db.set_value("File", file_name, {
            "attached_to_doctype": DOCTYPE, "attached_to_name": doc.name, "attached_to_field": "image",
        })


def validate_area(doc, method=None):
    """Validate both the designed editor and native form/import writes."""
    doc.area_name = cstr(doc.area_name).strip()
    if not doc.area_name:
        frappe.throw(_("Ingresa el nombre del área."))
    if len(doc.area_name) > 140:
        frappe.throw(_("El nombre del área no puede superar 140 caracteres."))
    if not doc.branch:
        frappe.throw(_("Selecciona la sucursal del área."))
    if doc.status not in AREA_STATUSES:
        frappe.throw(_("Selecciona un estado válido."))
    if doc.icon not in AREA_ICONS:
        frappe.throw(_("Selecciona un icono válido."))
    doc.floor_background = cstr(doc.floor_background or "Madera cálida").strip()
    if doc.floor_background not in ALLOWED_BACKGROUNDS:
        frappe.throw(_("Selecciona un fondo de piso válido."))
    if doc.floor_background == CUSTOM_IMAGE_BACKGROUND and not doc.image:
        frappe.throw(_("Sube la imagen del piso para usar «Imagen propia» como fondo."))

    doc.display_order = _whole_number(doc.display_order, _("Orden de visualización"), 0)
    doc.capacity = _whole_number(doc.capacity, _("Capacidad estimada"), 1)
    doc.allow_open_accounts = _check_value(doc.allow_open_accounts, _("Permite apertura de cuentas"))
    for fieldname, maximum, label in (
        ("description", 500, _("Descripción")),
        ("notes", 300, _("Observaciones")),
    ):
        if len(cstr(doc.get(fieldname))) > maximum:
            frappe.throw(_("{0} no puede superar {1} caracteres.").format(label, maximum))
    if not re.fullmatch(r"#[0-9a-fA-F]{6}", cstr(doc.color)):
        frappe.throw(_("El color de referencia debe tener el formato #22C55E."))

    _check_readable_link("Branch", doc.branch)
    if doc.printer:
        _check_readable_link("Network Printer Settings", doc.printer)
    if doc.waiter:
        waiter = _check_readable_link("Employee", doc.waiter)
        if waiter.status != "Active" or waiter.designation != "Mesero":
            frappe.throw(_("El mesero responsable debe ser un empleado activo con cargo Mesero."))
        if waiter.branch != doc.branch:
            frappe.throw(_("El mesero responsable debe pertenecer a la sucursal seleccionada."))
    if doc.image:
        validate_image_upload(doc.image)


def _require_create_permission():
    if not frappe.has_permission(DOCTYPE, "create"):
        frappe.throw(_("No tienes permiso para crear áreas del restaurante."), frappe.PermissionError)


AREA_OCCUPANCY_HIGH_RATIO = 0.8


def get_area_occupancy_level(occupied_guests, capacity):
    """Classify how full an area is: 'free', 'high' (80% or more) or 'full' (at or over capacity)."""
    capacity = cint(capacity)
    occupied_guests = cint(occupied_guests)
    if capacity <= 0:
        return "free"
    if occupied_guests >= capacity:
        return "full"
    if occupied_guests >= capacity * AREA_OCCUPANCY_HIGH_RATIO:
        return "high"
    return "free"
