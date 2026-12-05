# Copyright (c) 2026, AgriTheory and contributors
# For license information, please see license.txt

import frappe
import pytest
from frappe.utils import add_days, add_months, flt, getdate, nowdate


@pytest.mark.order(121)  # should run after other operating cost tests
def test_bom_cost_update_with_workstation_op_costs():
	"""
	Test that _update_cost with as_of_date correctly picks up date-sensitive
	Workstation Operating Cost rows and sums them into the BOM operation's hour_rate.

	Setup:
	  - Find BOM-Tower of Bay-bel-001 (single operation on Food Prep Table 1)
	  - Expire existing current-year rows on Food Prep Table 1 (set to_date = today+2)
	  - Add 3 new rows valid from today+3: Electricity=$1, Rent=$2, blank item=$6
	  - Call _update_cost(as_of_date=today+3)
	  - Assert the operation's hour_rate == $9
	"""
	today = getdate(nowdate())
	current_year = today.year
	two_days_out = add_days(today, 2)
	three_days_out = add_days(today, 3)
	one_month_out = add_months(today, 1)

	# --- 1. Load the BOM ---
	bom_name = frappe.get_value("BOM", {"item": "Tower of Bay-bel", "is_active": 1, "is_default": 1})
	assert bom_name, "BOM for Tower of Bay-bel not found"
	bom = frappe.get_doc("BOM", bom_name)
	assert len(bom.operations) == 1, "Expected exactly one operation on BOM"
	assert bom.operations[0].workstation == "Food Prep Table 1"

	# --- 2. Load the Workstation and update current-year rows ---
	ws = frappe.get_doc("Workstation", "Food Prep Table 1")

	current_year_rows = [
		row
		for row in ws.workstation_operating_cost
		if row.to_date and getdate(row.to_date).year == current_year
	]
	assert (
		len(current_year_rows) == 3
	), f"Expected 3 current-year rows on Food Prep Table 1, found {len(current_year_rows)}"

	for row in current_year_rows:
		row.to_date = two_days_out

	# --- 3. Add 3 new rows valid from today+3 ---
	# Electricity row: item_code="Electricity", qty=1, to_date=today+1 month
	ws.append(
		"workstation_operating_cost",
		{
			"from_date": three_days_out,
			"to_date": one_month_out,
			"item_code": "Electricity",
			"account": "2213 - Accrued Manufacturing Electricity - APC",
			"qty": 1.0,
		},
	)

	# Rent row: item_code="Rent", qty=2, to_date=today+1 month
	ws.append(
		"workstation_operating_cost",
		{
			"from_date": three_days_out,
			"to_date": one_month_out,
			"item_code": "Rent",
			"account": "2214 - Accrued Manufacturing Rent Contribution - APC",
			"qty": 2.0,
		},
	)

	# Wages row: item_code=None (blank), qty=6, to_date=None (open-ended)
	ws.append(
		"workstation_operating_cost",
		{
			"from_date": three_days_out,
			"to_date": None,
			"item_code": None,
			"account": "2212 - Accrued Manufacturing Wages - APC",
			"qty": 6.0,
		},
	)

	ws.save()

	# --- 4. Record the current hour_rate before update ---
	bom.reload()
	original_hour_rate = flt(bom.operations[0].hour_rate)

	# --- 5. Call _update_cost with as_of_date = today+3 ---
	bom._update_cost(
		update_parent=False,
		from_child_bom=False,
		update_hour_rate=True,
		save=True,
		as_of_date=three_days_out,
	)

	# --- 6. Reload and assert updated hour_rate == $9 ---
	bom.reload()
	updated_hour_rate = flt(bom.operations[0].hour_rate)

	assert updated_hour_rate == 9.0, (
		f"Expected hour_rate=9.0 after _update_cost(as_of_date={three_days_out}), "
		f"got {updated_hour_rate} (was {original_hour_rate})"
	)
