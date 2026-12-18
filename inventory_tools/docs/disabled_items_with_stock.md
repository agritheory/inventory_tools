<!-- Copyright (c) 2026, AgriTheory and contributors
For license information, please see license.txt-->

# Disabled Items with Stock

<div class="byline">
  Francisco Roldán 2026-12-17
</div>

This report collects Items marked as disabled that still have an actual, reserved, ordered, or planned quantity in a Warehouse for a given Company.

While an Item may no longer be kept in stock, there may still be a Purchase Order for the Item that has yet to be received. In this case, the report includes the Item even if the actual quantity in the Warehouse is zero.

The report may be configured as an Auto Email Report to periodically send its results to the right ERPNext users in the organization.

![Screenshot of the Disabled Items with Stock report. Flour appears twice since there is stock in both the Credible Contract Baking and Storeroom Warehouses.](./assets/disabled_items_with_stock.png)

## Where to find it

Open **Disabled Items with Stock** from the Awesome Bar or under **Inventory Tools** reports after `bench migrate` installs the report fixture.

## Filters

| Filter | Purpose |
|--------|---------|
| **Company** | Defaults to the user's default Company. Clear the filter to include all Companies the user has access to. |
| **Item Group** | Limits results to Items in the selected Item Group. |
| **Warehouse** | Limits results to the selected Warehouse. |

## Report output

Results are ordered by the Item, then the Warehouse. There is one line for each Item and Warehouse combination where at least one of the four quantities is greater than or less than zero.

### Line columns

| Column | Meaning |
|--------|---------|
| **Disabled Item** | The name of the Item marked as disabled (link). |
| **Item Name** | The Item Name as set on the Item master. |
| **Item Group** | The Item's Item Group (link). |
| **Warehouse** | The Warehouse where the Item has a balance (link). |
| **Company** | The Company the Warehouse belongs to (link). |
| **Source** | "Bin → Item Code" identifies the Item Code field on the Bin. |
| **Actual Qty** | The quantity of the Item on hand in the Warehouse. |
| **Reserved Qty** | The quantity of the Item reserved against Sales Orders. |
| **Ordered Qty** | The quantity of the Item on order from suppliers. |
| **Planned Qty** | The quantity of the Item planned for production. |
| **Stock UOM** | The Item's stock UOM as set on the Item master (link). |

## Fixing findings

Typical cleanup paths:

1. **Re-enable the Item** - if the Item is still being purchased, manufactured, or sold, navigate to the Item master and uncheck the "Disabled" box.
2. **Review the remaining quantities** - if the Item is obsolete, account for any stock still on hand and review the outstanding Sales Orders, Purchase Orders, and Work Orders for the Item.

There are no repair actions on the report itself.
