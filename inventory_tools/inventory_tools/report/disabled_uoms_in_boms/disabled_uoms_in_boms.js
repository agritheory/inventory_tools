// Copyright (c) 2026, AgriTheory and contributors
// For license information, please see license.txt

frappe.query_reports['Disabled UOMs in BOMs'] = {
	filters: [
		{
			fieldname: 'company',
			label: __('Company'),
			fieldtype: 'Link',
			options: 'Company',
			default: frappe.defaults.get_default('company'),
		},
		{
			fieldname: 'item_group',
			label: __('Item Group'),
			fieldtype: 'Link',
			options: 'Item Group',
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
