<!-- Copyright (c) 2024, AgriTheory and contributors
For license information, please see license.txt-->

# Inventory Tools Documentation

<div class="byline">
  Rohan Bansal, Devarsh Bhatt, coleandreoli, IshwaryaM1030, Heather Kusmierz, Tyler Matteson, and Francisco Roldán 2026-12-05
</div>


The Inventory Tools application enhances and extends inventory-related functionality and workflows in ERPNext. It includes the following features:

- **[Material Demand](./material_demand.md)**: a report-based interface to aggregate required Items across multiple sources, then optionally create Purchase Orders or Request for Quotations
- **[Generic Items](./generic_items.md)**: non-stock placeholder Items on Material Requests that a purchasing agent replaces with specific items on the Purchase Order
- **[Warehouse Path](./warehouse_path.md)**: for any warehouse selection field, this features helps clearly identify warehouses by creating a warehouse path and adding a human-readable string under the warehouse name in the format "parent warehouse(s)->warehouse"
- **[Quotation Demand](./quotation_demand.md)**: a report-based interface to aggregate required Items across multiple Quotations, Customers, and Companies, then create draft Sales Orders
- **[Warehouse Path](./warehouse_path.md)**: for any warehouse selection field, this feature helps clearly identify warehouses by creating a warehouse path and adding a human-readable string under the warehouse name in the format "parent warehouse(s)->warehouse"
- **[Warehouse Plan](./warehouse_plan.md)**: optimizes pick list walking paths within a warehouse using a 2D floor plan representation and shortest-path algorithms, with support for FIFO, LIFO, and bin depletion strategies
- **[Subcontracting Workflow via Work Order](./wo_subcontracting.md)**: an alternative to ERPNext's subcontracting workflow that enables a user to employ Work Orders, subcontracting Purchase Orders, and manufacturing Stock Entries in lieu of Purchase Receipts or Subcontracting Orders/Receipts. Enhancements to the subcontracting Purchase Invoice allow a user to quickly reconcile what Items have been received with what is being invoiced
- **[Inline Landed Costing](./landed_costing.md)**: Coming soon! This feature enables a user to include any additional costs to be capitalized into an Item's valuation directly in a Purchase Receipt or Purchase Invoice without needing to create a separate Landed Cost Voucher
- **[Manufacturing Capacity](./manufacturing_capacity.md)**: a report-based interface to show, for a given BOM, the entire hierarchy of any BOM tree containing that BOM with demand and in-stock quantities for all levels
- **[Workstation Operating Cost](./workstation_operating_cost.md)**: a flexible, time-based system for tracking and allocating manufacturing overhead to production operations with historical cost periods and detailed cost breakdowns
- **[Faceted Search](./faceted_search.md)**: loosely-coupled attributes for Items, visible in both Ecommerce and Item Listview search contexts
- **[Alternate Workstation](./alternate_workstation.md)**: allows selecting alternative workstations that can perform the same operation; changing assignment can change operating cost and does not move inventory by itself
- **[Cartonization](./cartonization.md)**: Cartonization ensures that items involved in inventory transactions physically fit into their 
target containers
- **[Quarantine Quality Control](./quarantine_quality_control_workflows.md)**: allows inventory to be automatically moved to a quarantine warehouse for inspection, Items remain in quarantine until quality inspection is completed and approved
- **[Overproduction Allowance](./overproduction_allowance.md)**: configurable percentage allowance for manufacturing more than the planned Work Order quantity, with validation across Work Orders, Job Cards, and Stock Entries
- **[Multi-Company Sales Order](./multi_company_sales_order.md)**: enables Sales Orders to use warehouses from multiple companies, supporting centralized sales with distributed inventory fulfillment
- **[UOM Category curation](./uom_category_curation.md)**: overview and bulk enable/disable helpers on **UOM Category** for Units of Measure that appear only on conversion factors for that category versus Item, transactional, and cross-category usage
- **[Warehouse Location Optimization](./warehouse_location_optimization.md)**: ranks items by stock movement activity and suggests nearer leaf bins for default warehouse and Putaway Rules, using Warehouse Plan distance and physical Slot Capacity
- **[Undeclared UOM](./undeclared_uom.md)**: a report that finds transaction lines whose UOM is not on the Item's conversion table, surfacing unsafe identity conversions (for example 1 Kilometer posted as 1 Pound)
- **[Disabled Items in BOMs](./disabled_items_in_bom.md)**: a report that finds BOMs that have a raw material item that is marked as disabled
- **[Disabled Items with Stock](./disabled_items_with_stock.md)**: a report that finds disabled Items with actual, reserved, ordered, or planned quantities in a Warehouse
- **[Stock in Disabled Warehouses](./stock_in_disabled_warehouses.md)**: a report that finds Items with actual, reserved, ordered, or planned quantities in a disabled Warehouse
- **[Disabled Warehouses in BOMs](./disabled_warehouses_in_boms.md)**: a report that finds BOMs that have a disabled source Warehouse in the raw materials table
- **[Disabled UOMs in BOMs](./disabled_uoms_in_boms.md)**: a report that finds BOMs that use a disabled UOM for the production Item or a raw material
- **[Disabled UOMs on Enabled Items](./disabled_uoms_on_enabled_items.md)**: a report that finds enabled Items that use a disabled UOM
- **[Disabled Default Warehouses on Enabled Items](./disabled_default_warehouses_on_enabled_items.md)**: a report that finds enabled Items that have a disabled default Warehouse for a Company


## Configuration
Any feature in Inventory Tools may be toggled on or off via the Inventory Tools Settings document. The only exceptions are the **Material Demand** and **Undeclared UOM** reports, which are generally available upon installation of the app. There may be one settings document for each company in ERPNext to enable features on a per-company basis. Follow the links above for further details around feature-specific configuration.

![Screen shot of ](./assets/settings.png)

## Installation
Full [installation instructions](https://github.com/agritheory/inventory_tools) can be found on the application's repository.
