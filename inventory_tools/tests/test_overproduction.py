# Copyright (c) 2024, AgriTheory and contributors
# For license information, please see license.txt

import datetime

import frappe
import pytest
from erpnext.manufacturing.doctype.work_order.work_order import (
	OverProductionError,
	create_job_card,
	make_stock_entry,
)
from frappe.exceptions import ValidationError
from frappe.utils import strip_html, get_datetime

from inventory_tools.inventory_tools.overrides.work_order import get_allowance_percentage


@pytest.mark.order(22)
def test_get_allowance_percentage():
	work_order = frappe.get_doc("Work Order", {"item_name": "Gooseberry Pie"})
	bom = frappe.get_doc("BOM", work_order.bom_no)

	inventory_tools_settings = frappe.get_doc(
		"Inventory Tools Settings", {"company": work_order.company}
	)
	# No value set
	inventory_tools_settings.overproduction_percentage_for_work_order = 0.00
	inventory_tools_settings.save()
	bom.overproduction_percentage_for_work_order = 0.0
	bom.save()
	assert get_allowance_percentage(work_order.company, bom.name) == 0.0

	# Uses value from inventory tools settings
	inventory_tools_settings.overproduction_percentage_for_work_order = 50.0
	inventory_tools_settings.save()
	bom.overproduction_percentage_for_work_order = 0.0
	bom.save()
	assert get_allowance_percentage(work_order.company, bom.name) == 50.0

	# Uses value from BOM
	inventory_tools_settings.overproduction_percentage_for_work_order = 50.0
	inventory_tools_settings.save()
	bom.overproduction_percentage_for_work_order = 100.0
	bom.save()
	assert get_allowance_percentage(work_order.company, bom.name) == 100.0


@pytest.mark.order(23)
def test_check_if_operations_completed():

	# BOM with overproduction_percentage_for_work_order configured
	work_order = frappe.get_doc("Work Order", {"item_name": "Ambrosia Pie"})
	se = make_stock_entry(
		work_order_id=work_order.name, purpose="Material Transfer for Manufacture", qty=work_order.qty
	)
	stock_entry = frappe.new_doc("Stock Entry")
	stock_entry.update(se)

	assert stock_entry.check_if_operations_completed() is None

	overproduction_percentage_for_work_order = frappe.db.get_value(
		"BOM", stock_entry.bom_no, "overproduction_percentage_for_work_order"
	)
	qty = work_order.qty * (1 + overproduction_percentage_for_work_order / 100)
	se = make_stock_entry(
		work_order_id=work_order.name, purpose="Material Transfer for Manufacture", qty=qty
	)
	stock_entry = frappe.new_doc("Stock Entry")
	stock_entry.update(se)
	assert stock_entry.check_if_operations_completed() is None

	with pytest.raises(ValidationError) as exc_info:
		qty = qty + 1
		se = make_stock_entry(
			work_order_id=work_order.name, purpose="Material Transfer for Manufacture", qty=qty
		)
		stock_entry = frappe.new_doc("Stock Entry")
		stock_entry.update(se)
		stock_entry.check_if_operations_completed()

	assert (
		f"is greater than the Work Order's quantity to manufacture of {work_order.qty} plus the overproduction allowance of {overproduction_percentage_for_work_order}%"
		in exc_info.value.args[0]
	)

	# BOM without overproduction_percentage_for_work_order configured
	work_order = frappe.get_doc("Work Order", {"item_name": "Double Plum Pie"})
	overproduction_percentage_for_work_order = frappe.db.get_value(
		"BOM", work_order.bom_no, "overproduction_percentage_for_work_order"
	)
	assert overproduction_percentage_for_work_order == 0.0

	overproduction_percentage_for_work_order = frappe.get_value(
		"Inventory Tools Settings", work_order.company, "overproduction_percentage_for_work_order"
	)
	assert overproduction_percentage_for_work_order != 0.0

	qty = work_order.qty * (1 + overproduction_percentage_for_work_order / 100)
	se = make_stock_entry(
		work_order_id=work_order.name, purpose="Material Transfer for Manufacture", qty=qty
	)
	stock_entry = frappe.new_doc("Stock Entry")
	stock_entry.update(se)
	assert stock_entry.check_if_operations_completed() is None

	with pytest.raises(ValidationError) as exc_info:
		qty = qty + 1
		se = make_stock_entry(
			work_order_id=work_order.name, purpose="Material Transfer for Manufacture", qty=qty
		)
		stock_entry = frappe.new_doc("Stock Entry")
		stock_entry.update(se)
		stock_entry.check_if_operations_completed()

	assert (
		f"is greater than the Work Order's quantity to manufacture of {work_order.qty} plus the overproduction allowance of {overproduction_percentage_for_work_order}%"
		in exc_info.value.args[0]
	)


@pytest.mark.order(24)
def test_validate_finished_goods():
	work_order = frappe.get_doc("Work Order", {"item_name": "Ambrosia Pie"})
	se = make_stock_entry(work_order_id=work_order.name, purpose="Manufacture", qty=work_order.qty)
	stock_entry = frappe.new_doc("Stock Entry")
	stock_entry.update(se)
	assert stock_entry.validate_finished_goods() is None

	with pytest.raises(ValidationError) as exc_info:
		stock_entry.fg_completed_qty = work_order.qty * 10
		stock_entry.validate_finished_goods()

	assert (
		f"For quantity {work_order.qty * 10} should not be greater than work order quantity {work_order.qty}"
		in exc_info.value.args[0]
	)


@pytest.mark.order(25)
def test_validate_job_card():
	work_order = frappe.get_doc("Work Order", {"item_name": "Ambrosia Pie"})
	jc = frappe.get_doc(
		"Job Card", {"work_order": work_order.name, "operation": work_order.operations[0].operation}
	)
	jc.delete()
	start_time = (
		frappe.get_value("Job Card Time Log", {"docstatus": 1}, [{"MAX": "to_time", "as": "to_time"}])
		or get_datetime()
	)
	job_card = create_job_card(work_order, work_order.operations[0].as_dict(), auto_create=True)
	batch_size, total_operation_time = frappe.get_value(
		"Operation", job_card.operation, ["batch_size", "total_operation_time"]
	)
	time_in_mins = (total_operation_time / batch_size) * work_order.qty
	job_card.append(
		"time_logs",
		{
			"completed_qty": work_order.qty,
			"from_time": start_time + datetime.timedelta(minutes=1),
			"time_in_mins": time_in_mins,
			"to_time": start_time + datetime.timedelta(minutes=time_in_mins + 1),
		},
	)
	job_card.save()
	assert job_card.validate_job_card() == None

	overproduction_percentage_for_work_order = frappe.db.get_value(
		"BOM", work_order.bom_no, "overproduction_percentage_for_work_order"
	)
	over_production_qty = work_order.qty * (1 + overproduction_percentage_for_work_order / 100)
	job_card.time_logs[0].completed_qty = over_production_qty
	job_card.save()

	assert job_card.validate_job_card() == None

	job_card.time_logs[0].completed_qty = over_production_qty + 10
	job_card.save()

	with pytest.raises(ValidationError) as exc_info:
		job_card.validate_job_card()

	assert (
		f"The Total Completed Qty ({over_production_qty + 10}) must be equal to Qty to Manufacture ({job_card.for_quantity})"
		in strip_html(exc_info.value.args[0])
	)


@pytest.mark.order(140)
def test_extra_pies_within_company_allowance_are_submitted_against_production_plan():
	"""
	The plan calls for 30 Double Plum Pies, all of them ordered. The bakery wants 10 more (33% over plan),
	above the 5% in Manufacturing Settings and within the 50% in Inventory Tools Settings.
	"""
	assert (
		frappe.db.get_single_value("Manufacturing Settings", "overproduction_percentage_for_work_order")
		== 5
	)
	planned = frappe.get_doc("Work Order", {"item_name": "Double Plum Pie", "docstatus": 1})
	assert get_allowance_percentage(planned.company, planned.bom_no) == 50
	ordered_qty = frappe.db.get_value(
		"Production Plan Item", planned.production_plan_item, "ordered_qty"
	)
	sales_order_allowance = frappe.db.get_single_value(
		"Manufacturing Settings", "overproduction_percentage_for_sales_order"
	)
	frappe.db.set_single_value(
		"Manufacturing Settings", "overproduction_percentage_for_sales_order", 100
	)

	extra = frappe.copy_doc(planned)
	extra.qty = 10
	extra.save()
	extra.submit()

	assert frappe.db.get_value("Work Order", extra.name, "docstatus") == 1
	assert (
		frappe.db.get_value("Production Plan Item", planned.production_plan_item, "ordered_qty")
		== ordered_qty + 10
	)

	extra.cancel()
	frappe.db.set_single_value(
		"Manufacturing Settings", "overproduction_percentage_for_sales_order", sales_order_allowance
	)


@pytest.mark.order(141)
def test_extra_pies_above_company_allowance_are_rejected():
	"""16 more Double Plum Pies on a plan of 30 (53% over) exceed the 50% in Inventory Tools Settings."""
	planned = frappe.get_doc("Work Order", {"item_name": "Double Plum Pie", "docstatus": 1})
	ordered_qty = frappe.db.get_value(
		"Production Plan Item", planned.production_plan_item, "ordered_qty"
	)
	sales_order_allowance = frappe.db.get_single_value(
		"Manufacturing Settings", "overproduction_percentage_for_sales_order"
	)
	frappe.db.set_single_value(
		"Manufacturing Settings", "overproduction_percentage_for_sales_order", 100
	)

	extra = frappe.copy_doc(planned)
	extra.qty = 16
	extra.save()
	with pytest.raises(OverProductionError) as exc_info:
		extra.submit()

	assert "exceeds the remaining allowed quantity 15.0" in strip_html(exc_info.value.args[0])
	assert frappe.db.get_value("Work Order", extra.name, "docstatus") == 0
	assert (
		frappe.db.get_value("Production Plan Item", planned.production_plan_item, "ordered_qty")
		== ordered_qty
	)

	frappe.delete_doc("Work Order", extra.name)
	frappe.db.set_single_value(
		"Manufacturing Settings", "overproduction_percentage_for_sales_order", sales_order_allowance
	)


@pytest.mark.order(142)
def test_bom_allowance_takes_precedence_against_production_plan():
	"""The Ambrosia Pie BOM allows 100%, so 20 more pies on a plan of 30 (67% over) are accepted."""
	planned = frappe.get_doc("Work Order", {"item_name": "Ambrosia Pie", "docstatus": 1})
	assert get_allowance_percentage(planned.company, planned.bom_no) == 100
	sales_order_allowance = frappe.db.get_single_value(
		"Manufacturing Settings", "overproduction_percentage_for_sales_order"
	)
	frappe.db.set_single_value(
		"Manufacturing Settings", "overproduction_percentage_for_sales_order", 100
	)

	extra = frappe.copy_doc(planned)
	extra.qty = 20
	extra.save()
	extra.submit()

	assert frappe.db.get_value("Work Order", extra.name, "docstatus") == 1

	extra.cancel()
	frappe.db.set_single_value(
		"Manufacturing Settings", "overproduction_percentage_for_sales_order", sales_order_allowance
	)
