<!-- Copyright (c) 2026, AgriTheory and contributors
For license information, please see license.txt-->

# Disabled UOMs in BOMs

<div class="byline">
  Francisco Roldán 2026-12-17
</div>

This report collects submitted, active BOMs for a given Company that have a disabled unit of measure (UOM) set on the production Item or in the raw materials table.

A UOM that is no longer used to purchase a raw material may still be used to measure the quantity required to produce an Item. The report lets the user see which BOMs are affected when the UOM is disabled.

The report may be configured as an Auto Email Report to periodically send its results to the right ERPNext users in the organization.

![Screenshot of the Disabled UOMs in BOMs report. The BOM for Ambrosia Pie Filling uses Cup for the production Item and Pound for several raw materials. Both UOMs are disabled.](./assets/disabled_uoms_in_boms.png)

## Where to find it

Open **Disabled UOMs in BOMs** from the Awesome Bar or under **Inventory Tools** reports after `bench migrate` installs the report fixture.

## Filters

| Filter | Purpose |
|--------|---------|
| **Company** | Defaults to the user's default Company. Clear the filter to include all Companies the user has access to. |
| **Item Group** | Limits results to production Items or raw materials in the selected Item Group. |
| **Include inactive BOMs** | Unchecked by default. Check this box to also include inactive BOMs. |
| **Include draft/cancelled** | Unchecked by default. Check this box to also include draft and cancelled BOMs. To include inactive drafts and cancelled BOMs, check both boxes. |

## Report output

Results are ordered by the BOM name, then the row number in the raw materials table. If the production Item and a raw material both use the same disabled UOM, the report includes a line for each.

### Line columns

| Column | Meaning |
|--------|---------|
| **BOM** | The name of the BOM (link). |
| **Is Default BOM** | Checked if the BOM is marked as the default. |
| **Company** | The Company the BOM belongs to (link). |
| **Production Item** | The Item the BOM is producing (link). |
| **Affected Item** | The production Item or raw material that uses the disabled UOM (link). |
| **Item Group** | The affected Item's Item Group (link). |
| **Disabled UOM** | The unit of measure that is marked as disabled (link). |
| **Source** | The UOM field on the BOM (`BOM.uom`) or in its raw materials table (`BOM Item.uom`). |
| **Row Number** | The row number of the raw material on the BOM. This is blank for the production Item. |

## Fixing findings

Typical cleanup paths:

1. **Re-enable the UOM** - if the UOM is still required in production, navigate to the UOM master and check the "Enabled" box.
2. **Correct the BOM** - if the UOM is obsolete, amend the submitted BOM to correct the UOM and the corresponding quantity for the production Item or raw material.

There are no repair actions on the report itself.
