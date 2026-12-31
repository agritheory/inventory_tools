# Copyright (c) 2026, AgriTheory and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.query_builder import Case


def execute(filters=None):
	columns, data = get_columns(filters=filters), get_data(filters=filters)
	return columns, data


def get_data(filters=None):
	item = frappe.qb.DocType("Item")
	bom = frappe.qb.DocType("BOM")
	bom_item = frappe.qb.DocType("BOM Item")

	query = (
		frappe.qb.from_(bom)
		.inner_join(bom_item)
		.on(bom_item.parent == bom.name)
		.inner_join(item)
		.on(bom_item.item_code == item.name)
		.select(
			bom.name.as_("bom"),
			Case().when(bom.is_default == 1, "Yes").else_("No").as_("is_default_bom"),
			bom.item.as_("production_item"),
			item.item_code.as_("disabled_bom_item"),
			item.description,
			item.item_group,
			item.stock_uom,
		)
		.where(bom.company == filters.get("company"))
		.where(bom.docstatus == 1)
		.where(bom.is_active == 1)
		.where(item.disabled == 1)
		.orderby(bom.item, item.item_code)
	)

	if filters.get("default_boms_only") == "Default BOMs Only":
		query = query.where(bom.is_default == 1)

	return query.run(as_dict=True)


def get_columns(filters=None):
	return [
		{
			"label": _("BOM"),
			"fieldname": "bom",
			"fieldtype": "Link",
			"options": "BOM",
			"width": 300,
		},
		{
			"label": _("Is Default BOM"),
			"fieldname": "is_default_bom",
			"fieldtype": "Data",
			"width": 150,
		},
		{
			"label": _("Production Item"),
			"fieldname": "production_item",
			"fieldtype": "Link",
			"options": "BOM",
			"width": 200,
		},
		{
			"label": _("Disabled BOM Item"),
			"fieldname": "disabled_bom_item",
			"fieldtype": "Link",
			"options": "Item",
			"width": 200,
		},
		{
			"label": _("Item Description"),
			"fieldname": "description",
			"fieldtype": "Data",
			"width": 200,
		},
		{
			"label": _("Item Group"),
			"fieldname": "item_group",
			"fieldtype": "Link",
			"options": "Item Group",
			"width": 200,
		},
		{
			"label": _("Stock UOM"),
			"fieldname": "stock_uom",
			"fieldtype": "Link",
			"options": "UOM",
			"width": 100,
		},
	]
