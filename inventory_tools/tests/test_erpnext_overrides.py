# Copyright (c) 2026, AgriTheory and contributors
# For license information, please see license.txt

import frappe
import pytest


def call_overridden_method(method, **kwargs):
	"""Call the method that override_whitelisted_methods resolves to, as a desk request would"""
	return frappe.call(frappe.override_whitelisted_method(method), **kwargs)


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


@pytest.mark.order(154)
@pytest.mark.parametrize(
	"first_shift, second_shift, overlaps",
	[
		(("22:00:00", "06:00:00"), ("20:00:00", "23:00:00"), True),
		(("22:00:00", "06:00:00"), ("05:00:00", "13:00:00"), True),
		(("22:00:00", "06:00:00"), ("21:00:00", "02:00:00"), True),
		(("22:00:00", "06:00:00"), ("06:00:00", "22:00:00"), False),
		(("06:00:00", "14:00:00"), ("13:00:00", "20:00:00"), True),
		(("06:00:00", "14:00:00"), ("14:00:00", "22:00:00"), False),
	],
)
def test_overlapping_shifts_show_warning(first_shift, second_shift, overlaps):
	"""The bakery runs night shifts, so the overlap warning has to work for shifts past midnight."""
	workstation = frappe.get_doc("Workstation", "Baking Station")
	for start_time, end_time in (first_shift, second_shift):
		workstation.append(
			"working_hours", {"start_time": start_time, "end_time": end_time, "enabled": 1}
		)
	frappe.clear_messages()
	workstation.save()
	warnings = [row.message for row in frappe.get_message_log() if "May overlap" in row.message]
	assert len(warnings) == (2 if overlaps else 0)

	workstation.working_hours = []
	workstation.save()
