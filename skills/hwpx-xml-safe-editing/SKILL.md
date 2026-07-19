---
name: hwpx-xml-safe-editing
description: Inspect, extract, validate, and make conservative text-only replacements in Korean HWPX documents with a bundled standard-library Python tool. Use when an HWPX must be analyzed or edited without Hancom Office, especially for exact text replacement while preserving package members and XML structure. Do not use for binary .hwp files or for layout changes such as adding tables, images, paragraphs, or pages.
---

# HWPX XML Safe Editing

Use scripts/hwpx_xml_safe.py for narrow, auditable HWPX operations without Hancom Office. Keep edits text-only and always write to a new file.

## Choose the workflow

- Use inspect to inventory package members, sections, paragraphs, tables, and text nodes.
- Use extract to read text from every Contents/sectionN.xml file.
- Use replace only for exact phrases that already occur inside HWPX text nodes.
- Use validate before and after every edit.
- Use compare to confirm that entry order and XML element structure did not change.
- Use the hancom-hwpx-safe-editing skill instead when native Hancom save/open validation is available or when the document has complex layout risk.

## Inspect and extract

    python scripts/hwpx_xml_safe.py inspect --input source.hwpx
    python scripts/hwpx_xml_safe.py extract --input source.hwpx --output source.txt

Review extracted text before preparing replacements. Do not guess source phrases.

## Replace exact text

1. Preserve the source file.
2. Create a UTF-8 JSON object with exact source and replacement strings.
3. Run replacement with a new output path.
4. Validate and compare the result.

Example replacements.json:

    {
      "기존 기관명": "새 기관명",
      "2025. 1. 1.": "2026. 1. 1."
    }

Commands:

    python scripts/hwpx_xml_safe.py replace --input source.hwpx --output result.hwpx --replacements replacements.json --expect-once
    python scripts/hwpx_xml_safe.py validate --input result.hwpx
    python scripts/hwpx_xml_safe.py compare --before source.hwpx --after result.hwpx

The replace command changes only text segments inside Contents/sectionN.xml. It does not add or delete XML elements. If a phrase is split across multiple runs, stop and use native Hancom automation instead of collapsing runs.

## Completion checks

- Confirm the output path differs from the input path.
- Require validation to report zero errors.
- Require comparison to report identical member order and identical XML structure.
- Extract the result and confirm every requested phrase.
- When Hancom Office is available, open the result there and visually check pages, tables, images, and fonts.

Read references/format-and-safety.md when package validation fails or when deciding whether an edit is safe for XML mode.

## Safety and copyright

- Never edit or create binary .hwp files with this skill.
- Never publish user documents, institutional forms, or embedded assets.
- Do not copy code or templates from unlicensed HWPX projects.
- The bundled tool is an independent implementation using Python's standard library and public HWPX/OWPML format facts.
- Treat structural comparison as a safeguard, not a guarantee of pixel-identical rendering.
