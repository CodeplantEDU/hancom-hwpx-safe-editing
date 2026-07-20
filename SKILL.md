---
name: hancom-hwpx-safe-editing
description: Create, import, edit, read, and validate Korean Hancom HWPX documents through the bundled self-authored Python tool and locally installed Hancom Office. Use when users ask Codex to make a Korean document, convert a Word document or template into an editable HWPX form, create an HWPX lesson plan, proposal, report, or notice, fill or revise an HWPX form, extract HWPX text, or confirm that an HWPX opens in Hancom. Use only for Windows environments with Hancom Office installed; do not directly create or edit binary .hwp files.
---

# Hancom HWPX Safe Editing

Use the bundled `scripts/hwpx_native.py`. It is self-authored, uses only Python's standard library, and calls the locally installed Hancom Office through Windows automation. Do not add third-party templates or copied document-processing code without a verified compatible license.

## Prerequisites

- Windows
- Hancom Office with the `HWPFrame.HwpObject` automation interface
- Python 3.10 or later

## New HWPX document

1. Write the body in a UTF-8 text file for multi-paragraph content.
2. Run:

```powershell
python scripts/hwpx_native.py create --output result.hwpx --title "제목" --body-file body.txt
python scripts/hwpx_native.py open-test --input result.hwpx
```

Use this route whenever the user says “한글로 만들어” or “HWPX로 만들어” and provides no reference form. Deliver the `.hwpx` result, not a binary `.hwp`.

## Word document or template to HWPX form

Use this route when the user supplies a Word document or template and wants the same form to be usable in Hancom. The tool opens the source read-only in Microsoft Word, passes a temporary RTF interchange copy to Hancom, and saves a separate native HWPX copy; it never overwrites the source.

Supported inputs are DOCX, DOCM, DOTX, and DOTM. For macro-enabled inputs, macros are not carried into HWPX: review the resulting form and replace any macro-driven behavior with an explicit HWPX-compatible workflow.

~~~powershell
python scripts/hwpx_native.py import-word --input source-form.docx --output source-form.hwpx
python scripts/hwpx_native.py validate --input source-form.hwpx
python scripts/hwpx_native.py open-test --input source-form.hwpx
~~~

After importing, visually compare page count, headers/footers, tables, images, text boxes, checkboxes, and fields against the Word source. Keep the original Word file as the reference and use the replace command on the imported HWPX only for exact-text form filling. If a layout-heavy source changes during import, recreate only the affected element in HWPX and verify the completed file in Hancom.

## Existing HWPX form

1. Never overwrite the source. Choose a new output path.
2. Create a UTF-8 JSON object whose keys are exact source phrases and whose values are replacement phrases.
3. Run:

```powershell
python scripts/hwpx_native.py replace --input source.hwpx --output result.hwpx --replacements replacements.json
python scripts/hwpx_native.py validate --input result.hwpx
python scripts/hwpx_native.py open-test --input result.hwpx
```

The replacement is performed by Hancom Office, so the application saves the new HWPX natively. Use exact, unique source phrases. Review a complex table or layout visually after replacement; do not make large structural changes through global text replacement.

## Read and verify

```powershell
python scripts/hwpx_native.py extract --input document.hwpx
python scripts/hwpx_native.py validate --input document.hwpx
python scripts/hwpx_native.py open-test --input document.hwpx
```

Do not call a document safe until `validate` and `open-test` pass. Use `scripts/hancom_open_test.ps1` only when a direct PowerShell check is more convenient.

## Safety rules

- Preserve the input file and write every edit to a new `.hwpx` path.
- Stop if Hancom Office or its automation object is unavailable.
- Do not claim binary `.hwp` output; use HWPX as the default interchange format.
- Do not publish user documents, third-party templates, or unverified third-party code.
- Read `references/attribution.md` before adding a new dependency or asset to this repository.
