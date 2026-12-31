# Copyright (c) 2024, AgriTheory and contributors
# For license information, please see license.txt

import frappe
from erpnext.manufacturing.doctype.job_card.job_card import JobCard
from frappe import _, bold
from frappe.utils import get_link_to_form

from inventory_tools.inventory_tools.overrides.work_order import get_allowance_percentage


class InventoryToolsJobCard(JobCard):
	@property
	def overproduction_percentage(self):
		return get_allowance_percentage(self.company, self.bom_no)

	def validate_job_card(self):
		"""
		HASH: 3eb2a9435466b6b12667f37d0ef8318ba4f0ca35
		REPO: https://github.com/frappe/erpnext/
		PATH: erpnext/manufacturing/doctype/job_card/job_card.py
		METHOD: validate_job_card
		"""

		if (
			self.work_order
			and frappe.get_cached_value("Work Order", self.work_order, "status") == "Stopped"
		):
			frappe.throw(
				_("Transaction not allowed against stopped Work Order {0}").format(
					get_link_to_form("Work Order", self.work_order)
				)
			)

		self.validate_not_on_hold()

		if self.track_semi_finished_goods and self.is_subcontracted:
			return

		if not self.time_logs:
			frappe.throw(
				_("Time logs are required for {0} {1}").format(
					bold("Job Card"), get_link_to_form("Job Card", self.name)
				)
			)
		elif frappe.db.get_single_value("Manufacturing Settings", "enforce_time_logs"):
			for row in self.time_logs:
				if not row.from_time or not row.to_time:
					frappe.throw(
						_("Row #{0}: From Time and To Time fields are required").format(row.idx),
					)

		# don't validate mfg qty so partial consumption can take place
		# PATCH: use manufacturing settings overproduction percentage to allow overproduction on Job Card
		allowed_qty = self.get_qty_with_overproduction(self.for_quantity)
		if self.for_quantity and self.total_completed_qty > allowed_qty:
			total_completed_qty = frappe.bold(frappe._("Total Completed Qty"))
			qty_to_manufacture = frappe.bold(frappe._("Qty to Manufacture"))
			frappe.throw(
				frappe._("The {0} ({1}) must be equal to {2} ({3})").format(
					total_completed_qty,
					frappe.bold(self.total_completed_qty),
					qty_to_manufacture,
					frappe.bold(self.for_quantity),
				)
			)
