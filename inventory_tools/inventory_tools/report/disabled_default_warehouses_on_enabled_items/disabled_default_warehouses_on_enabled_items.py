# Copyright (c) 2026, AgriTheory and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.query_builder import DocType
from pypika.terms import ValueWrapper

from inventory_tools.inventory_tools.report.item_config_utils import (
	column,
	item_columns,
	reference_columns,
)


def execute(filters=None):
	columns = item_columns() + [
		column("company", _("Company"), "Company"),
		column("warehouse", _("Disabled Default Warehouse"), "Warehouse", width=230),
	]
	return columns + reference_columns(), get_data(filters or {})


def get_data(filters):
	item = DocType("Item")
	default = DocType("Item Default")
	warehouse = DocType("Warehouse")
	query = (
		frappe.qb.from_(item)
		.inner_join(default)
		.on(
			(default.parent == item.name)
			& (default.parenttype == "Item")
			& (default.parentfield == "item_defaults")
		)
		.inner_join(warehouse)
		.on(default.default_warehouse == warehouse.name)
		.select(
			item.name.as_("item_code"),
			item.item_name,
			item.item_group,
			default.company,
			default.default_warehouse.as_("warehouse"),
			ValueWrapper("Item Default.default_warehouse").as_("source"),
			default.idx.as_("row_number"),
		)
		.where((item.disabled == 0) & (warehouse.disabled == 1))
		.orderby(item.name, default.company, default.idx)
	)
	if filters.get("company"):
		query = query.where(default.company == filters["company"])
	if filters.get("warehouse"):
		query = query.where(default.default_warehouse == filters["warehouse"])
	if filters.get("item_group"):
		query = query.where(item.item_group == filters["item_group"])
	return query.run(as_dict=True)
