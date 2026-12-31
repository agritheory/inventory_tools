# Copyright (c) 2026, AgriTheory and contributors
# For license information, please see license.txt

from inventory_tools.inventory_tools.report.item_config_utils import stock_columns, stock_rows


def execute(filters=None):
	return stock_columns(disabled_items=True), stock_rows(filters or {}, disabled_items=True)
