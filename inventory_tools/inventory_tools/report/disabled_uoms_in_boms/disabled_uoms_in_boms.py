# Copyright (c) 2026, AgriTheory and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.query_builder import DocType
from pypika.terms import ValueWrapper

from inventory_tools.inventory_tools.report.item_config_utils import (
	apply_bom_filters,
	bom_columns,
	bom_items,
	column,
	reference_columns,
	source_label,
)


def execute(filters=None):
	columns = bom_columns() + [column("uom", _("Disabled UOM"), "UOM")]
	return columns + reference_columns(), get_data(filters or {})


def get_data(filters):
	bom = DocType("BOM")
	line = DocType("BOM Item")
	item = DocType("Item")
	uom = DocType("UOM")

	def references(query, code, unit, source, row_number):
		query = (
			query.inner_join(item)
			.on(code == item.name)
			.inner_join(uom)
			.on(unit == uom.name)
			.select(
				bom.name.as_("bom"),
				bom.is_default,
				bom.company,
				bom.item.as_("production_item"),
				item.name.as_("item_code"),
				item.item_group,
				uom.name.as_("uom"),
				source_label(source, _("UOM")),
				row_number.as_("row_number"),
			)
			.where(uom.enabled == 0)
		)
		return apply_bom_filters(query, filters)

	header = references(frappe.qb.from_(bom), bom.item, bom.uom, _("BOM"), ValueWrapper(None))
	lines = references(bom_items(), line.item_code, line.uom, _("BOM Item"), line.idx)
	return header.union_all(lines).orderby("bom", "row_number").run(as_dict=True)
