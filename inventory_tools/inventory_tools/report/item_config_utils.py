# Copyright (c) 2026, AgriTheory and contributors
# For license information, please see license.txt

"""Item configuration audits use Stock Entry as their reference DocType because
both Stock Manager and Manufacturing Manager have report access to it in v15.
"""

import frappe
from frappe import _
from frappe.query_builder import DocType
from frappe.utils import cint
from pypika.terms import ValueWrapper


@frappe.whitelist()
@frappe.validate_and_sanitize_search_inputs
def warehouse_query(doctype, txt, searchfield, start, page_len, filters):
	"""The standard Link search excludes disabled warehouses."""
	conditions = {"name": ["like", f"%{txt}%"]}
	if filters and filters.get("company"):
		conditions["company"] = filters["company"]
	return frappe.get_list(
		"Warehouse",
		filters=conditions,
		fields=["name"],
		as_list=True,
		start=start,
		page_length=page_len,
		order_by="name",
	)


def column(fieldname, label, link=None, fieldtype="Data", width=160):
	result = {"fieldname": fieldname, "label": label, "fieldtype": fieldtype, "width": width}
	if link:
		result.update(fieldtype="Link", options=link)
	return result


def item_columns():
	return [
		column("item_code", _("Item"), "Item"),
		column("item_name", _("Item Name")),
		column("item_group", _("Item Group"), "Item Group"),
	]


def source_label(table, field):
	return ValueWrapper(f"{table} → {field}").as_("source")


def reference_columns():
	return [
		column("source", _("Source"), width=300),
		column("row_number", _("Row Number"), fieldtype="Int", width=110),
	]


def stock_columns(disabled_items):
	return [
		column("item_code", _("Disabled Item") if disabled_items else _("Item"), "Item"),
		column("item_name", _("Item Name")),
		column("item_group", _("Item Group"), "Item Group"),
		column("warehouse", _("Warehouse") if disabled_items else _("Disabled Warehouse"), "Warehouse"),
		column("company", _("Company"), "Company"),
		column("source", _("Source"), width=170),
		column("actual_qty", _("Actual Qty"), fieldtype="Float", width=110),
		column("reserved_qty", _("Reserved Qty"), fieldtype="Float", width=110),
		column("ordered_qty", _("Ordered Qty"), fieldtype="Float", width=110),
		column("planned_qty", _("Planned Qty"), fieldtype="Float", width=110),
		column("stock_uom", _("Stock UOM"), "UOM"),
	]


def stock_rows(filters, *, disabled_items):
	stock = DocType("Bin")
	item = DocType("Item")
	warehouse = DocType("Warehouse")
	query = (
		frappe.qb.from_(stock)
		.inner_join(item)
		.on(stock.item_code == item.name)
		.inner_join(warehouse)
		.on(stock.warehouse == warehouse.name)
		.select(
			stock.item_code,
			item.item_name,
			item.item_group,
			stock.warehouse,
			warehouse.company,
			source_label(_("Bin"), _("Item Code") if disabled_items else _("Warehouse")),
			stock.actual_qty,
			stock.reserved_qty,
			stock.ordered_qty,
			stock.planned_qty,
			item.stock_uom,
		)
		.where(
			(stock.actual_qty != 0)
			| (stock.reserved_qty != 0)
			| (stock.ordered_qty != 0)
			| (stock.planned_qty != 0)
		)
		.orderby(stock.item_code, stock.warehouse)
	)
	if disabled_items:
		query = query.where(item.disabled == 1)
	else:
		query = query.select(item.disabled.as_("item_disabled")).where(warehouse.disabled == 1)
		if cint(filters.get("enabled_items_only")):
			query = query.where(item.disabled == 0)
	if filters.get("company"):
		query = query.where(warehouse.company == filters["company"])
	if filters.get("warehouse"):
		query = query.where(stock.warehouse == filters["warehouse"])
	if filters.get("item_group"):
		query = query.where(item.item_group == filters["item_group"])

	return query.run(as_dict=True)


def bom_columns():
	return [
		column("bom", _("BOM"), "BOM", width=230),
		column("is_default", _("Is Default BOM"), fieldtype="Check", width=130),
		column("company", _("Company"), "Company"),
		column("production_item", _("Production Item"), "Item"),
		column("item_code", _("Affected Item"), "Item"),
		column("item_group", _("Item Group"), "Item Group"),
	]


def apply_bom_filters(query, filters):
	bom = DocType("BOM")
	item = DocType("Item")
	if not cint(filters.get("include_inactive_boms")):
		query = query.where(bom.is_active == 1)
	if not cint(filters.get("include_draft_cancelled")):
		query = query.where(bom.docstatus == 1)
	if filters.get("company"):
		query = query.where(bom.company == filters["company"])
	if filters.get("item_group"):
		query = query.where(item.item_group == filters["item_group"])
	return query


def bom_items():
	bom = DocType("BOM")
	line = DocType("BOM Item")
	return (
		frappe.qb.from_(bom)
		.inner_join(line)
		.on((line.parent == bom.name) & (line.parenttype == "BOM") & (line.parentfield == "items"))
	)
