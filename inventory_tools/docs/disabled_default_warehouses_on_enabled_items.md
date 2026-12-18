<!-- Copyright (c) 2026, AgriTheory and contributors
For license information, please see license.txt-->

# Disabled Default Warehouses on Enabled Items

<div class="byline">
  Francisco Roldán 2026-12-17
</div>

This report collects enabled Items that have a Warehouse marked as disabled set as the default Warehouse for a given Company in the Item Defaults table.

An Item may have a different default Warehouse for each Company. If a Warehouse is no longer in use, the report lets the user see which Items still have it set as the default, even if the Company has never purchased or sold the Item.

The report may be configured as an Auto Email Report to periodically send its results to the right ERPNext users in the organization.

![Screenshot of the Disabled Default Warehouses on Enabled Items report. Several Items have the disabled Refrigerator Warehouse set as the default for Ambrosia Pie Company.](./assets/disabled_default_warehouses_on_enabled_items.png)

## Where to find it

Open **Disabled Default Warehouses on Enabled Items** from the Awesome Bar or under **Inventory Tools** reports after `bench migrate` installs the report fixture.

## Filters

| Filter | Purpose |
|--------|---------|
| **Company** | Defaults to the user's default Company. Clear the filter to include all Companies the user has access to. |
| **Item Group** | Limits results to Items in the selected Item Group. |
| **Warehouse** | Limits results to Items with the selected default Warehouse. |

## Report output

Results are ordered by the Item, then the Company and row number in the Item Defaults table. There is one line for each row that has a disabled default Warehouse.

### Line columns

| Column | Meaning |
|--------|---------|
| **Item** | The name of the Item (link). |
| **Item Name** | The Item Name as set on the Item master. |
| **Item Group** | The Item's Item Group (link). |
| **Company** | The Company set on the row in the Item Defaults table (link). |
| **Disabled Default Warehouse** | The default Warehouse marked as disabled for that Company (link). |
| **Source** | "Item Defaults → Default Warehouse" identifies the field to review in the Item Defaults table. |
| **Row Number** | The row number in the Item Defaults table on the Item master. |

## Fixing findings

Typical cleanup paths:

1. **Re-enable the Warehouse** - if the Warehouse is still in use, navigate to the Warehouse master and uncheck the "Disabled" box.
2. **Correct the Item defaults** - if the Warehouse is no longer in use, navigate to the Item master and change or clear the default Warehouse on the row for the Company indicated on the report.

There are no repair actions on the report itself.
