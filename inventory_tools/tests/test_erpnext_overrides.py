# Copyright (c) 2026, AgriTheory and contributors
# For license information, please see license.txt

import frappe
import pytest
from frappe.handler import execute_cmd


def call_overridden_method(method, **kwargs):
	"""Call a whitelisted method the way the desk does, so override_whitelisted_methods applies"""
	form_dict = frappe.local.form_dict
	frappe.local.form_dict = frappe._dict(kwargs)
	try:
		return execute_cmd(method)
	finally:
		frappe.local.form_dict = form_dict


@pytest.mark.order(130)
def test_get_item_details_accepts_ctx():
	details = call_overridden_method(
		"erpnext.stock.get_item_details.get_item_details",
		ctx=frappe.as_json(
			{
				"item_code": "Butter",
				"company": "Ambrosia Pie Company",
				"doctype": "Purchase Order",
				"supplier": "Freedom Provisions",
				"buying_price_list": "Bakery Buying",
				"currency": "USD",
				"price_list_currency": "USD",
				"conversion_rate": 1,
				"plc_conversion_rate": 1,
				"qty": 1,
			}
		),
	)
	assert details.item_code == "Butter"
	assert details.price_list_rate == 4.5


@pytest.mark.order(131)
def test_make_stock_entry_accepts_additional_transfer():
	work_order = frappe.get_doc("Work Order", {"item_name": "Double Plum Pie", "docstatus": 1})
	stock_entry = call_overridden_method(
		"erpnext.manufacturing.doctype.work_order.work_order.make_stock_entry",
		work_order_id=work_order.name,
		purpose="Material Transfer for Manufacture",
		qty=1,
		is_additional_transfer_entry=1,
	)
	assert stock_entry.is_additional_transfer_entry == 1


@pytest.mark.order(132)
def test_update_work_order_qty():
	work_order = frappe.get_doc("Work Order", {"item_name": "Double Plum Pie", "docstatus": 1})
	work_order.update_work_order_qty()
	assert work_order.produced_qty == work_order.get_transferred_or_manufactured_qty(
		"Manufacture", "produced_qty"
	)


@pytest.mark.order(133)
def test_workstation_hour_rate_without_operating_costs():
	workstation = frappe.get_doc("Workstation", "Food Prep Table 1")
	workstation.workstation_operating_cost = []
	workstation.workstation_costs = []
	workstation.set_hour_rate()
	assert workstation.hour_rate == 0

	workstation.append("workstation_costs", {"operating_cost": 12.5})
	workstation.set_hour_rate()
	assert workstation.hour_rate == 12.5
