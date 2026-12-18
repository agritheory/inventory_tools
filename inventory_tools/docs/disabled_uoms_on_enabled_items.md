<!-- Copyright (c) 2026, AgriTheory and contributors
For license information, please see license.txt-->

# Disabled UOMs on Enabled Items

<div class="byline">
  Francisco Roldán 2026-12-17
</div>

This report collects enabled Items that have a disabled unit of measure (UOM) set as the stock, sales, or purchase UOM, or in the UOM conversion table on the Item master.

For example, a supplier may no longer sell an Item by the case. While the purchase UOM may have been changed on the Item master, the conversion factor for a case may still be in the UOM conversion table. The report surfaces when this occurs if the Case UOM is later disabled.

The report may be configured as an Auto Email Report to periodically send its results to the right ERPNext users in the organization.

![Screenshot of the Disabled UOMs on Enabled Items report. The Item Ambrosia Pie has a disabled UOM set as both the sales and stock UOM and two disabled UOMs in its conversion table.](./assets/disabled_uoms_on_enabled_items.png)

## Where to find it

Open **Disabled UOMs on Enabled Items** from the Awesome Bar or under **Inventory Tools** reports after `bench migrate` installs the report fixture.

## Filters

| Filter | Purpose |
|--------|---------|
| **Item Group** | Limits results to Items in the selected Item Group. |

## Report output

Results are ordered by the Item, then the source field and row number. Each field or row that uses a disabled UOM appears on a separate line. These settings apply to the Item across all Companies.

### Line columns

| Column | Meaning |
|--------|---------|
| **Item** | The name of the Item (link). |
| **Item Name** | The Item Name as set on the Item master. |
| **Item Group** | The Item's Item Group (link). |
| **Disabled UOM** | The unit of measure that is marked as disabled (link). |
| **Source** | "Item → Stock UOM", "Item → Sales UOM", or "Item → Purchase UOM" for a field on the Item master, or "UOM Conversion Detail → UOM" for a row in the conversion table. |
| **Row Number** | The row number in the UOM conversion table. This is blank for the stock, sales, and purchase UOMs. |

## Fixing findings

Typical cleanup paths:

1. **Re-enable the UOM** - if the UOM is still used to stock, sell, or purchase the Item, navigate to the UOM master and check the "Enabled" box.
2. **Correct the Item** - if the UOM is no longer used, review the field or conversion row indicated on the report. Check the conversion factor for the replacement UOM before using it on a transaction.

There are no repair actions on the report itself.
