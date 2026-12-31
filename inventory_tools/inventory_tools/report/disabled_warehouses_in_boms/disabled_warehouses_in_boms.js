// Copyright (c) 2026, AgriTheory and contributors
// For license information, please see license.txt

frappe.query_reports['Disabled Warehouses in BOMs'] = {
	filters: [
		{
			fieldname: 'company',
			label: __('Company'),
			fieldtype: 'Link',
			options: 'Company',
			default: frappe.defaults.get_default('company'),
			on_change(report) {
				if (report._no_refresh) return
				if (report.get_filter_value('warehouse')) {
					report.set_filter_value('warehouse', '')
				} else {
					report.refresh(true)
				}
			},
		},
		{
			fieldname: 'item_group',
			label: __('Item Group'),
			fieldtype: 'Link',
			options: 'Item Group',
		},
		{
			fieldname: 'warehouse',
			label: __('Warehouse'),
			fieldtype: 'Link',
			options: 'Warehouse',
			get_query: () => ({
				query: 'inventory_tools.inventory_tools.report.item_config_utils.warehouse_query',
				filters: { company: frappe.query_report.get_filter_value('company') },
			}),
		},
		{
			fieldname: 'include_inactive_boms',
			label: __('Include inactive BOMs'),
			fieldtype: 'Check',
			default: 0,
		},
		{
			fieldname: 'include_draft_cancelled',
			label: __('Include draft/cancelled'),
			fieldtype: 'Check',
			default: 0,
		},
	],
}
