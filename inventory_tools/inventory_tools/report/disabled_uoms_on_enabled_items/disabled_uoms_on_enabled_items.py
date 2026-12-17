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
	columns = item_columns() + [column("uom", _("Disabled UOM"), "UOM")]
	return columns + reference_columns(), get_data(filters or {})


def get_data(filters):
	item = DocType("Item")
	conversion = DocType("UOM Conversion Detail")
	uom = DocType("UOM")
	base = frappe.qb.from_(item).where(item.disabled == 0)
	if filters.get("item_group"):
		base = base.where(item.item_group == filters["item_group"])

	def references(query, unit, source, row_number):
		return (
			query.inner_join(uom)
			.on(unit == uom.name)
			.select(
				item.name.as_("item_code"),
				item.item_name,
				item.item_group,
				uom.name.as_("uom"),
				ValueWrapper(source).as_("source"),
				row_number.as_("row_number"),
			)
			.where(uom.enabled == 0)
		)

	query = references(base, item.stock_uom, "Item.stock_uom", ValueWrapper(None))
	for field in ("sales_uom", "purchase_uom"):
		query = query.union_all(references(base, item[field], f"Item.{field}", ValueWrapper(None)))

	conversions = base.inner_join(conversion).on(
		(conversion.parent == item.name)
		& (conversion.parenttype == "Item")
		& (conversion.parentfield == "uoms")
	)
	lines = references(conversions, conversion.uom, "UOM Conversion Detail.uom", conversion.idx)
	return query.union_all(lines).orderby("item_code", "source", "row_number").run(as_dict=True)
