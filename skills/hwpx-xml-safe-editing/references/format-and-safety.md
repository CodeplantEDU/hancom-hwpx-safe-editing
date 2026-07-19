# HWPX format and safety notes

## Scope

HWPX is an XML-based package format built on OWPML (KS X 6101). This skill uses only general package and XML facts needed for safe inspection and conservative text replacement. It does not reproduce the text, diagrams, examples, or templates of the HWPX specification.

Official background:

- Hancom HWP/OWPML format page: https://www.hancom.com/support/downloadCenter/hwpOwpml
- Hancom HWPX format overview: https://tech.hancom.com/hwpxformat/

Read and comply with the copyright and use terms displayed on the official format page before redistributing specification documents or their contents.

## Package checks

A conservative validator should require:

- a valid ZIP container with no duplicate or path-traversal member names;
- mimetype as the first member, stored without compression;
- mimetype content equal to application/hwp+zip;
- Contents/content.hpf and Contents/header.xml;
- at least one Contents/sectionN.xml file;
- well-formed XML for XML and HPF members.

## Safe replacement boundary

XML mode is suitable only when every source phrase appears in an existing text segment. Do not merge runs, delete child controls, create new paragraphs, resize tables, or alter style references. When a phrase is split across runs or layout changes are needed, use native Hancom automation and visual verification.

## Validation boundary

ZIP and XML validity does not prove visual fidelity. A result can be structurally valid and still render differently. Use Hancom Office for final open and page-layout verification whenever the document is important or visually complex.
