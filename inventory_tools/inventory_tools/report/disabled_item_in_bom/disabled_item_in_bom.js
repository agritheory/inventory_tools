// Copyright (c) 2026, AgriTheory and contributors
// For license information, please see license.txt

frappe.query_reports['Disabled Item in BOM'] = {
	filters: [
		{
			fieldname: 'company',
			label: __('Company'),
			fieldtype: 'Link',
			options: 'Company',
			reqd: 1,
			default: frappe.defaults.get_default('company'),
		},
		{
			fieldname: 'default_boms_only',
			label: __('Default Only or All BOMs'),
			fieldtype: 'Select',
			options: [
				{ value: 'All Active BOMs', label: __('All Active BOMs') },
				{ value: 'Default BOMs Only', label: __('Default BOMs Only') },
			],
			default: 'All Active BOMs',
		},
	],
}
