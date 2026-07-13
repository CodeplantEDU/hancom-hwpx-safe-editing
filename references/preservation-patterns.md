# Preservation patterns

Apply these ideas together.

- Preserve the original HWPX package and patch only changed XML content. This avoids losing embedded images, nonstandard attributes, ZIP flags, styles, and table geometry.
- For a complex template, use a clone/form-fill workflow rather than regenerating the document from Markdown or a fresh section XML.
- Detect short labelled cells, checkboxes, and brackets as form fields; use short values and retain the existing run style.
- After replacing text, remove stale line-layout caches, normalize namespaces, validate ZIP/XML structure, inspect layout warnings, and compare package structure against the reference.
- Require semantic checks too: required new terms must exist and stale source-domain terms must not remain.
- On Windows, open the final HWPX through Hancom automation. A structural ZIP check alone cannot prove it opens in Hancom.

Sources studied: Canine89/hwpxskill, jkf87/hwpx-skill, and chrisryugj/kordoc.
