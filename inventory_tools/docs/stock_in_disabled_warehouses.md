<!-- Copyright (c) 2026, AgriTheory and contributors
For license information, please see license.txt-->

# Stock in Disabled Warehouses

<div class="byline">
  Francisco Roldán 2026-12-17
</div>

This report collects Items that have an actual, reserved, ordered, or planned quantity in a Warehouse marked as disabled for a given Company. An optional filter lets the user focus on Items that are still enabled.

For example, if a Company moves its raw materials to a new Warehouse, there may still be open Purchase Orders set to receive the materials in the old Warehouse. The report gives the user the opportunity to address these orders before receiving the materials.

The report may be configured as an Auto Email Report to periodically send its results to the right ERPNext users in the organization.

![Screenshot of the Stock in Disabled Warehouses report. The results include both enabled and disabled Items in the Storeroom and Refrigerator Warehouses.](./assets/stock_in_disabled_warehouses.png)

## Where to find it

Open **Stock in Disabled Warehouses** from the Awesome Bar or under **Inventory Tools** reports after `bench migrate` installs the report fixture.

## Filters

| Filter | Purpose |
|--------|---------|
| **Company** | Defaults to the user's default Company. Clear the filter to include all Companies the user has access to. |
| **Item Group** | Limits results to Items in the selected Item Group. |
| **Warehouse** | Limits results to the selected Warehouse. |
| **Enabled Items Only** | Unchecked by default. Check this box to exclude Items marked as disabled. |

## Report output

Results are ordered by the Item, then the Warehouse. There is one line for each Item and Warehouse combination where at least one of the four quantities is greater than or less than zero.

### Line columns

| Column | Meaning |
|--------|---------|
| **Item** | The name of the Item (link). |
| **Item Name** | The Item Name as set on the Item master. |
| **Item Group** | The Item's Item Group (link). |
| **Disabled Warehouse** | The name of the Warehouse marked as disabled (link). |
| **Company** | The Company the Warehouse belongs to (link). |
| **Source** | "Bin → Warehouse" identifies the Warehouse field on the Bin. |
| **Actual Qty** | The quantity of the Item on hand in the Warehouse. |
| **Reserved Qty** | The quantity of the Item reserved against Sales Orders. |
| **Ordered Qty** | The quantity of the Item on order from suppliers. |
| **Planned Qty** | The quantity of the Item planned for production. |
| **Stock UOM** | The Item's stock UOM as set on the Item master (link). |
| **Item Disabled** | Checked if the Item is also marked as disabled. |

## Fixing findings

Typical cleanup paths:

1. **Re-enable the Warehouse** - if the Warehouse is still in use, navigate to the Warehouse master and uncheck the "Disabled" box.
2. **Correct the Warehouse** - if the Warehouse is no longer in use, review the stock still on hand and the Warehouse set on any outstanding orders. Transfer any remaining stock to the appropriate Warehouse.

There are no repair actions on the report itself.
