# Copyright (c) 2024, AgriTheory and contributors
# For license information, please see license.txt


import frappe
from frappe import _
from frappe.utils import flt
from erpnext.manufacturing.doctype.production_plan.production_plan import (
	ProductionPlan,
	get_qty_before_process_loss,
	round_up_to_whole_unit,
)
from erpnext.manufacturing.doctype.production_plan.work_order_quantities import (
	ProductionPlanWorkOrderQuantities,
)
from erpnext.manufacturing.doctype.work_order.work_order import get_default_warehouse


class InventoryToolsProductionPlan(ProductionPlan):
	@frappe.whitelist()
	def make_work_order(self):
		"""
		HASH: 3eb2a9435466b6b12667f37d0ef8318ba4f0ca35
		REPO: https://github.com/frappe/erpnext/
		PATH: erpnext/manufacturing/doctype/production_plan/production_plan.py
		METHOD: make_work_order
		"""

		self.validate_plan_is_open()
		self.reload()
		wo_list, po_list = [], []
		subcontracted_po = {}
		default_warehouses = get_default_warehouse(self.company)
		create_purchase_orders = frappe.get_value(
			"Inventory Tools Settings", self.company, "create_purchase_orders"
		)

		self.make_work_order_for_finished_goods(wo_list, default_warehouses)
		self.make_work_order_for_subassembly_items(wo_list, subcontracted_po, default_warehouses)
		if create_purchase_orders:
			self.make_subcontracted_purchase_order(subcontracted_po, po_list)
		self.show_list_created_message("Work Order", wo_list)
		self.show_list_created_message("Purchase Order", po_list)

		if not wo_list:
			frappe.msgprint(_("No Work Orders were created"))

		if create_purchase_orders and not po_list:
			frappe.msgprint(_("No Purchase Orders were created"))

	def make_work_order_for_subassembly_items(self, wo_list, subcontracted_po, default_warehouses):
		"""
		HASH: 3eb2a9435466b6b12667f37d0ef8318ba4f0ca35
		REPO: https://github.com/frappe/erpnext/
		PATH: erpnext/manufacturing/doctype/production_plan/production_plan.py
		METHOD: make_work_order_for_subassembly_items
		"""

		reference_field = "production_plan_sub_assembly_item"
		quantities = ProductionPlanWorkOrderQuantities(self.name)
		pending = quantities.get_pending_quantities(self)[reference_field]
		# CUSTOM CODE START (ERPNext only calculates pending quantities for In House rows)
		committed = quantities.get_committed_quantities(include_drafts=True, credit_produced_qty=True)[
			reference_field
		]
		# CUSTOM CODE END

		for row in self.sub_assembly_items:
			if row.type_of_manufacturing == "Subcontract":
				order_qty = quantities.get_order_qty(row, reference_field)
				subcontracted_po.setdefault(row.supplier, []).append(
					frappe._dict(row.as_dict(), qty=order_qty)
				)
				# CUSTOM CODE START
				if not frappe.get_value(
					"Inventory Tools Settings", self.company, "enable_work_order_subcontracting"
				):
					continue
				# same calculation as get_pending_quantities, rounded so no fraction is left to order
				remaining_qty = get_qty_before_process_loss(
					row.qty, row.process_loss_percentage, uom=None
				) - committed.get(row.name, 0)
				pending[row.name] = max(
					0,
					flt(
						round_up_to_whole_unit(remaining_qty, row.stock_uom),
						frappe.get_precision("Work Order", "qty"),
					),
				)
				# CUSTOM CODE END

			if row.type_of_manufacturing == "Material Request":
				continue

			work_order_data = {
				"source_warehouse": frappe.get_value("BOM", row.bom_no, "default_source_warehouse"),
				"wip_warehouse": default_warehouses.get("wip_warehouse"),
				"fg_warehouse": default_warehouses.get("fg_warehouse"),
				"scrap_warehouse": default_warehouses.get("scrap_warehouse"),
				"company": self.get("company"),
			}

			self.prepare_data_for_sub_assembly_items(row, work_order_data, pending[row.name])

			if work_order_data.get("qty") <= 0:
				continue

			work_order = self.create_work_order(work_order_data)
			if work_order:
				wo_list.append(work_order)
