<!-- Copyright (c) 2026, AgriTheory and contributors
For license information, please see license.txt-->

# Disabled Warehouses in BOMs

<div class="byline">
  Francisco Roldán 2026-12-17
</div>

This report collects submitted, active BOMs for a given Company that have a source Warehouse marked as disabled in the raw materials table.

If a raw material is moved to a different Warehouse, the original Warehouse may still be set on the BOM. The report surfaces when this occurs, giving the user the opportunity to correct the BOM before creating a Work Order.

The report may be configured as an Auto Email Report to periodically send its results to the right ERPNext users in the organization.

![Screenshot of the Disabled Warehouses in BOMs report. The BOM for Ambrosia Pie Filling has two raw materials, Sugar and Butter, whose source Warehouses are marked as disabled.](./assets/disabled_warehouses_in_boms.png)

## Where to find it

Open **Disabled Warehouses in BOMs** from the Awesome Bar or under **Inventory Tools** reports after `bench migrate` installs the report fixture.

## Filters

| Filter | Purpose |
|--------|---------|
| **Company** | Defaults to the user's default Company. Clear the filter to include all Companies the user has access to. |
| **Item Group** | Limits results to raw materials in the selected Item Group. |
| **Warehouse** | Limits results to raw materials with the selected source Warehouse. |
| **Include inactive BOMs** | Unchecked by default. Check this box to also include inactive BOMs. |
| **Include draft/cancelled** | Unchecked by default. Check this box to also include draft and cancelled BOMs. To include inactive drafts and cancelled BOMs, check both boxes. |

## Report output

Results are ordered by the BOM name, then the row number in the raw materials table. If two raw materials have the same disabled source Warehouse, each appears on a separate line.

### Line columns

| Column | Meaning |
|--------|---------|
| **BOM** | The name of the BOM (link). |
| **Is Default BOM** | Checked if the BOM is marked as the default. |
| **Company** | The Company the BOM belongs to (link). |
| **Production Item** | The Item the BOM is producing (link). |
| **Affected Item** | The raw material that has the disabled source Warehouse (link). |
| **Item Group** | The raw material's Item Group (link). |
| **Disabled Warehouse** | The source Warehouse marked as disabled (link). |
| **Source** | "BOM Item → Source Warehouse" identifies the field to review in the raw materials table. |
| **Row Number** | The row number of the raw material on the BOM. |

## Fixing findings

Typical cleanup paths:

1. **Re-enable the Warehouse** - if the Warehouse is still used to supply raw materials, navigate to the Warehouse master and uncheck the "Disabled" box.
2. **Correct the BOM** - if the raw material is now taken from a different Warehouse, amend the submitted BOM to correct the source Warehouse on the indicated row.

There are no repair actions on the report itself.
