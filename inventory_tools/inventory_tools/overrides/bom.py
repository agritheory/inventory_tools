# Copyright (c) 2025, AgriTheory and contributors
# For license information, please see license.txt

import frappe
from erpnext.manufacturing.doctype.bom.bom import BOM
from frappe.query_builder import Criterion
from frappe.query_builder.functions import Sum
from frappe.utils import flt, getdate, nowdate


class InventoryToolsBOM(BOM):
	def _update_cost(  # nosemgrep: no-underscore-prefix-function
		self, update_parent=True, from_child_bom=False, update_hour_rate=True, save=True, as_of_date=None
	):
		"""
		HASH: d9bad3e046d4621bc3d534d8d06df53771e25174
		REPO: https://github.com/frappe/erpnext/
		PATH: erpnext/manufacturing/doctype/bom/bom.py
		METHOD: _update_cost
		"""
		# Sets _as_of_date here since ERPNext's update_cost loads doc from DB if save=True and
		# the doc is not new. as_of_date is new parameter - defaults to today's date and may only
		# be set if called programmatically
		self._as_of_date = getdate(as_of_date) if as_of_date else getdate(nowdate())
		return super()._update_cost(update_parent, from_child_bom, update_hour_rate, save)

	def update_rate_and_time(self, row, update_hour_rate=False, save=True):
		"""
		HASH: d9bad3e046d4621bc3d534d8d06df53771e25174
		REPO: https://github.com/frappe/erpnext/
		PATH: erpnext/manufacturing/doctype/bom/bom.py
		METHOD: update_rate_and_time
		"""
		self.update_stale_hour_rate(row)

		if not row.hour_rate or update_hour_rate:
			# CUSTOM CODE START
			as_of_date = getattr(self, "_as_of_date", getdate(nowdate()))
			hour_rate = self.get_workstation_hour_rate(row.workstation, as_of_date)
			if hour_rate is None:
				hour_rate = flt(frappe.get_cached_value("Workstation", row.workstation, "hour_rate"))
			# CUSTOM CODE END
			if hour_rate:
				row.hour_rate = flt(
					flt(hour_rate) / (flt(self.conversion_rate) or 1), row.precision("hour_rate")
				)

		row.base_hour_rate = flt(
			flt(row.hour_rate) * flt(self.conversion_rate), row.precision("base_hour_rate")
		)

		if row.time_in_mins:
			row.operating_cost = flt(row.hour_rate) * flt(row.time_in_mins) / 60.0
			base_operating_cost = flt(row.operating_cost) * flt(self.conversion_rate)
			row.base_operating_cost = flt(base_operating_cost, row.precision("base_operating_cost"))
			row.cost_per_unit = row.operating_cost / (row.batch_size or 1.0)
			row.base_cost_per_unit = base_operating_cost / (row.batch_size or 1.0)

		if update_hour_rate and save:
			row.db_update()

	def get_workstation_hour_rate(self, workstation_name, as_of_date):
		"""Sum costs from workstation_operating_cost table that cover the given date."""
		ws = frappe.qb.DocType("Workstation")
		ws_op_cost = frappe.qb.DocType("Workstation Operating Cost")
		date_criteria = [
			((ws_op_cost.from_date <= as_of_date) & (ws_op_cost.to_date.isnull())),
			(ws_op_cost.from_date <= as_of_date) & (as_of_date <= ws_op_cost.to_date),
		]

		query = (
			frappe.qb.from_(ws)
			.inner_join(ws_op_cost)
			.on(ws.name == ws_op_cost.parent)
			.select(Sum(ws_op_cost.qty))
			.where(ws.name == workstation_name)
			.where(Criterion.any(date_criteria))
		)

		results = query.run()
		return (results[0][0] or None) if results else None
