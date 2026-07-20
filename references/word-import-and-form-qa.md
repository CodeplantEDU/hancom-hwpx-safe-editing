# Word-origin form import and quality check

## Purpose

Use the native import-word command when a user-owned Microsoft Word file or template must also be available as a Hancom HWPX form. The command is an import-and-save workflow, not a binary conversion library: Microsoft Word opens the source read-only and writes a temporary RTF interchange file; Hancom imports that temporary file and saves a new HWPX file. The source remains unchanged.

## Supported source files

- DOCX and DOCM documents
- DOTX and DOTM templates

Do not alter the Word source. Save the HWPX beside it or in a user-approved output folder with a distinct name. Macro code is not transferred to HWPX; identify any macro-controlled fields or buttons before delivery.

## Required verification

1. Run validate to check the HWPX package and XML.
2. Run open-test to confirm that Hancom opens the generated HWPX.
3. Compare the Word source and HWPX in their native applications: page count, margins, header/footer, table borders and merged cells, images, text boxes, controls, and blank form areas.
4. For a form that needs exact page fit, export a review PDF from Hancom and inspect every page. Do not call a layout preserved solely because the ZIP/XML validation passes.

## Limits and remediation

Word and HWPX have different layout and field models. Complex SmartArt, unsupported embedded objects, ActiveX content, tracked-change history, external links, and macro-driven actions may be simplified or unavailable after import. Keep a short issue list, retain the original Word file, and recreate only the affected form elements in HWPX before the final Hancom verification.
