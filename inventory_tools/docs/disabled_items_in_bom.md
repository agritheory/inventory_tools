<!-- Copyright (c) 2026, AgriTheory and contributors
For license information, please see license.txt-->

# Disabled Items in BOMs

<div class="byline">
  Heather Kusmierz 2026-12-05
</div>

This report collects submitted, active BOMs for a given Company that have a raw material item that is marked as disabled. An optional filter lets the user only focus on default BOMs.

While ERPNext includes guards to prevent a new BOM including a disabled item in the raw materials table, there are no warnings if a raw material item is later deemed obsolete and marked disabled. The report surfaces when this occurs, giving the user the opportunity to address the issue as appropriate.

The report may be configured as an Auto Email Report to periodically send its results to the right ERPNext users in the organization, who can then decide the best option to remedy the BOMs.

![Screenshot of the Disabled Item in BOM report for the default company with the filter set to "All Active BOMs". There results show columns for the BOM, Is Default BOM (Yes/No values), Production Item, Disabled BOM Item (the Item Code), Item Description, Item Group, and Stock UOM for the disabled item.](./assets/disabled_items_in_bom_report.png)

## Where to find it

Open **Disabled Item in BOM** from the Awesome Bar or under **Inventory Tools** reports after `bench migrate` installs the report fixture.

## Filters

| Filter | Purpose |
|--------|---------|
| **Company** | Required. Limits results to one company. |
| **Default Only or All BOMs** | Defaults to "All Active BOMs" or may be set to "Default BOMs Only". In either case, it only collects submitted BOMs (no drafts or cancelled ones). |

## Report output

Results are ordered by the BOM name, then the disabled item's name.

### Line columns

| Column | Meaning |
|--------|---------|
| **BOM** | The name of the BOM with the disabled item (link). |
| **Is Default BOM** | Yes or No - whether the BOM is marked as the default. |
| **Production Item** | The Item the BOM is producing (link). |
| **Disabled BOM Item** | Item name of the raw material that's marked as disabled (link). |
| **Item Description** | The disabled item's description. |
| **Item Group** | The disabled item's Item Group (link). |
| **Stock UOM** | The disabled item's stock UOM as set on the Item master (link). |

## Fixing findings

Typical cleanup paths:

1. **Re-enable the Item** - if the disabled item is still required in production cases, navigate to the Item master and un-check the "Disabled" box.
2. **Correct the BOM** - if the disabled item is obsolete or no longer available, then cancel/amend the BOM to correct its raw materials table.

There are no repair actions on the report itself.
