# Copyright (c) 2026, AgriTheory and contributors
# For license information, please see license.txt

import frappe
import pytest

from inventory_tools.inventory_tools.report.disabled_default_warehouses_on_enabled_items.disabled_default_warehouses_on_enabled_items import (
	execute as default_warehouses,
)
from inventory_tools.inventory_tools.report.disabled_items_with_stock.disabled_items_with_stock import (
	execute as disabled_items,
)
from inventory_tools.inventory_tools.report.disabled_uoms_in_boms.disabled_uoms_in_boms import (
	execute as bom_uoms,
)
from inventory_tools.inventory_tools.report.disabled_uoms_on_enabled_items.disabled_uoms_on_enabled_items import (
	execute as item_uoms,
)
from inventory_tools.inventory_tools.report.disabled_warehouses_in_boms.disabled_warehouses_in_boms import (
	execute as bom_warehouses,
)
from inventory_tools.inventory_tools.report.item_config_utils import warehouse_query
from inventory_tools.inventory_tools.report.stock_in_disabled_warehouses.stock_in_disabled_warehouses import (
	execute as disabled_warehouses,
)


def insert(doctype, **values):
	# These broken references cannot all be created through normal document validation.
	name = frappe.generate_hash(length=12)
	frappe.get_doc({"doctype": doctype, "name": name, **values}).db_insert()
	return name


@pytest.fixture
def audit():
	frappe.db.savepoint("item_config_audit")
	try:
		group = frappe.generate_hash(length=10)
		company = "Ambrosia Pie Company"
		uom = insert("UOM", enabled=0)
		warehouse = insert("Warehouse", company=company, disabled=1)
		item = insert("Item", item_group=group, disabled=0, stock_uom=uom)
		yield frappe._dict(
			group=group,
			company=company,
			uom=uom,
			warehouse=warehouse,
			item=item,
			filters={"item_group": group},
		)
	finally:
		frappe.db.rollback(save_point="item_config_audit")


@pytest.mark.parametrize("qty", ["actual_qty", "reserved_qty", "ordered_qty", "planned_qty"])
def test_stock_quantities(audit, qty):
	stock = insert("Bin", item_code=audit.item, warehouse=audit.warehouse)
	assert not disabled_warehouses(audit.filters)[1]
	frappe.db.set_value("Bin", stock, qty, -2)
	filters = dict(audit.filters, company=audit.company, warehouse=audit.warehouse)
	assert not disabled_items(filters)[1]
	assert disabled_warehouses(dict(filters, enabled_items_only=1))[1][0][qty] == -2

	frappe.db.set_value("Item", audit.item, "disabled", 1)
	assert not disabled_warehouses(dict(filters, enabled_items_only=1))[1]
	other = insert("Warehouse", company=audit.company, disabled=0)
	insert("Bin", item_code=audit.item, warehouse=other, actual_qty=3)
	assert len(disabled_items(audit.filters)[1]) == 2
	assert len(disabled_warehouses(audit.filters)[1]) == 1
	for report in (disabled_items, disabled_warehouses):
		rows = report(filters)[1]
		assert rows[0].source == ("Bin → Item Code" if report == disabled_items else "Bin → Warehouse")
		assert [(r.item_code, r.warehouse, r[qty]) for r in rows] == [(audit.item, audit.warehouse, -2)]
		assert not report(dict(filters, company="Other"))[1]
		assert not report(dict(filters, warehouse="Other"))[1]


def test_disabled_warehouse_search(audit):
	def search(company):
		return warehouse_query("Warehouse", audit.warehouse, "name", 0, 10, {"company": company})

	assert search(audit.company)[0][0] == audit.warehouse
	assert not search("Other")


@pytest.mark.parametrize("report", [bom_warehouses, bom_uoms])
def test_bom_scope(audit, report):
	boms = {}
	component = insert("Item", item_group=audit.group, disabled=0, stock_uom=audit.uom)
	for status, active in [(1, 1), (1, 0), (0, 1), (2, 0)]:
		bom = insert(
			"BOM",
			item=audit.item,
			company=audit.company,
			docstatus=status,
			is_active=active,
			is_default=1,
			uom=audit.uom,
		)
		boms[status, active] = bom
		for idx in (1, 2):
			insert(
				"BOM Item",
				parent=bom,
				parenttype="BOM",
				parentfield="items",
				idx=idx,
				item_code=component,
				source_warehouse=audit.warehouse,
				uom=audit.uom,
			)

	def results(**filters):
		return report(dict(audit.filters, **filters))[1]

	rows = results(company=audit.company)
	assert all(row.is_default and row.bom == boms[1, 1] for row in rows)
	if report == bom_uoms:
		assert [(row.source, row.row_number) for row in rows] == [
			("BOM → UOM", None),
			("BOM Item → UOM", 1),
			("BOM Item → UOM", 2),
		]
	else:
		assert [row.row_number for row in rows] == [1, 2]
		assert {row.source for row in rows} == {"BOM Item → Source Warehouse"}
		assert not results(warehouse="Other")
	assert not results(company="Other")
	assert {r.bom for r in results(include_inactive_boms=1)} == {boms[1, 1], boms[1, 0]}
	assert {r.bom for r in results(include_draft_cancelled=1)} == {boms[1, 1], boms[0, 1]}
	all_rows = results(include_inactive_boms=1, include_draft_cancelled=1)
	assert {r.bom for r in all_rows} == set(boms.values())
	component_group = frappe.generate_hash(length=10)
	frappe.db.set_value("Item", component, "item_group", component_group)
	lines = results(item_group=component_group)
	assert [(r.production_item, r.item_code) for r in lines] == [(audit.item, component)] * 2
	assert [r.source for r in results()] == (["BOM → UOM"] if report == bom_uoms else [])
	frappe.db.set_value("Warehouse", audit.warehouse, "disabled", 0)
	frappe.db.set_value("UOM", audit.uom, "enabled", 1)
	assert not results(item_group=component_group)
	assert not results()


def test_item_uom_sources(audit):
	frappe.db.set_value("Item", audit.item, {"sales_uom": audit.uom, "purchase_uom": audit.uom})
	for parenttype in ("Item", "Item Group"):
		insert(
			"UOM Conversion Detail",
			parent=audit.item,
			parenttype=parenttype,
			parentfield="uoms",
			uom=audit.uom,
			idx=1,
		)
	assert sorted(r.source for r in item_uoms(audit.filters)[1]) == [
		"Item → Purchase UOM",
		"Item → Sales UOM",
		"Item → Stock UOM",
		"UOM Conversion Detail → UOM",
	]
	frappe.db.set_value("Item", audit.item, "disabled", 1)
	assert not item_uoms(audit.filters)[1]
	frappe.db.set_value("Item", audit.item, "disabled", 0)
	frappe.db.set_value("UOM", audit.uom, "enabled", 1)
	assert not item_uoms(audit.filters)[1]


def test_defaults_without_stock(audit):
	other = insert("Warehouse", company="Chelsea Fruit Co", disabled=1)
	for idx, (company, warehouse) in enumerate(
		[(audit.company, audit.warehouse), ("Chelsea Fruit Co", other)], start=1
	):
		insert(
			"Item Default",
			parent=audit.item,
			parenttype="Item",
			parentfield="item_defaults",
			company=company,
			default_warehouse=warehouse,
			idx=idx,
		)
	rows = default_warehouses(audit.filters)[1]
	assert {row.source for row in rows} == {"Item Defaults → Default Warehouse"}
	assert [(r.company, r.warehouse) for r in rows] == [
		(audit.company, audit.warehouse),
		("Chelsea Fruit Co", other),
	]
	assert len(default_warehouses(dict(audit.filters, company=audit.company))[1]) == 1
	assert len(default_warehouses(dict(audit.filters, warehouse=other))[1]) == 1
	frappe.db.set_value("Item", audit.item, "disabled", 1)
	assert not default_warehouses(audit.filters)[1]
