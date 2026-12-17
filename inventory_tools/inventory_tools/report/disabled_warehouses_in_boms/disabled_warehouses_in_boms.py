# Copyright (c) 2026, AgriTheory and contributors
# For license information, please see license.txt

from frappe import _
from frappe.query_builder import DocType
from pypika.terms import ValueWrapper

from inventory_tools.inventory_tools.report.item_config_utils import (
	apply_bom_filters,
	bom_columns,
	bom_items,
	column,
	reference_columns,
)


def execute(filters=None):
	columns = bom_columns() + [column("warehouse", _("Disabled Warehouse"), "Warehouse")]
	return columns + reference_columns(), get_data(filters or {})


def get_data(filters):
	bom = DocType("BOM")
	line = DocType("BOM Item")
	item = DocType("Item")
	warehouse = DocType("Warehouse")
	query = (
		bom_items()
		.inner_join(warehouse)
		.on(line.source_warehouse == warehouse.name)
		.inner_join(item)
		.on(line.item_code == item.name)
		.select(
			bom.name.as_("bom"),
			bom.is_default,
			bom.company,
			bom.item.as_("production_item"),
			line.item_code,
			item.item_group,
			line.source_warehouse.as_("warehouse"),
			ValueWrapper("BOM Item.source_warehouse").as_("source"),
			line.idx.as_("row_number"),
		)
		.where(warehouse.disabled == 1)
		.orderby(bom.name, line.idx)
	)
	if filters.get("warehouse"):
		query = query.where(line.source_warehouse == filters["warehouse"])
	return apply_bom_filters(query, filters).run(as_dict=True)
