---
name: hancom-hwpx-safe-editing
description: Plan and verify safe Korean Hancom HWPX creation or editing, especially when a user requires an existing form's tables, images, fonts, layout, and page count to remain intact. Use for HWPX templates, Korean lesson plans, government-style forms, HWPX quality checks, or Hancom openability tests. Do not use to directly create or edit binary .hwp files.
---

# Hancom HWPX Safe Editing

Use this skill as a vendor-neutral workflow. This repository contains original guidance and a Windows Hancom open test; it deliberately does not bundle third-party templates or document-processing code.

## Decide the route

- For a new document, create an HWPX with a tool or SDK already available in the working environment. Validate the result before delivery.
- For a complex reference HWPX, use a preservation-capable HWPX tool already installed in the environment. Patch only intended text or form fields; do not regenerate the document from scratch.
- For a binary `.hwp`, ask for an HWPX copy unless the user expressly requests a conversion and accepts conversion risk.

## Required workflow for a supplied HWPX

1. Make a new output file; never overwrite the reference.
2. Inspect editable paragraphs and form fields, then map only the target text or cells.
3. Keep new text within the existing layout and page budget. Shorten prose instead of adding rows, columns, or pages.
4. Preserve all non-target ZIP entries, images, styles, tables, section settings, mixed-content controls, and XML namespaces.
5. Remove stale line-layout caches after text replacement so Hancom recalculates layout.
6. Validate package/XML structure, compare the result with the reference, check semantic requirements and stale-source terms, and open the final file in Hancom.

## Delivery gates

- Reject any new table, cell-density, truncation, package-structure, or page-drift warning.
- Accept a layout warning only when the reference has the same warning and the affected layout is unchanged.
- Use `scripts/hancom_open_test.ps1` on Windows before calling a complex HWPX safe.
- Verify source and copied delivery file hashes match.

## Safety rules

- Never apply generic ZIP recompression or rewrite every XML entry with a generic XML writer.
- Never delete `hp:fwSpace`, `hp:lineBreak`, or other mixed-content children inside `hp:t`.
- Never change `hp:tbl`, `hp:tr`, `hp:tc`, cell spans, widths, margins, `charPrIDRef`, `paraPrIDRef`, or `borderFillIDRef` without explicit user approval.
- Do not copy third-party templates, scripts, or assets into a deliverable or public repository without a verified compatible license.

## Attribution

Read `references/attribution.md` before publishing or adding an external dependency.
