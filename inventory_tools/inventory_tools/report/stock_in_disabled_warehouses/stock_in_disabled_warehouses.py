# Copyright (c) 2026, AgriTheory and contributors
# For license information, please see license.txt

from frappe import _

from inventory_tools.inventory_tools.report.item_config_utils import (
	column,
	stock_columns,
	stock_rows,
)


def execute(filters=None):
	columns = stock_columns(disabled_items=False)
	columns.append(column("item_disabled", _("Item Disabled"), fieldtype="Check", width=120))
	return columns, stock_rows(filters or {}, disabled_items=False)
