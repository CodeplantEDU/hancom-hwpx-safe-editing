#!/usr/bin/env python3
"""Conservative HWPX inspection and text replacement using only stdlib.

Copyright (c) 2026 The hancom-hwpx-safe-editing contributors.
Licensed under the MIT License in the repository root.

This is an independent implementation based on public ZIP, XML, and HWPX
format facts. It contains no code, templates, or assets from third-party HWPX
projects.
"""

from __future__ import annotations

import argparse
import copy
import json
import os
import re
import sys
import tempfile
import zipfile
from collections import Counter
from pathlib import Path, PurePosixPath
from typing import Iterable
from xml.etree import ElementTree as ET


HWPX_MIMETYPE = b"application/hwp+zip"
SECTION_RE = re.compile(r"^Contents/section\d+\.xml$")
XML_SUFFIXES = (".xml", ".hpf")
MAX_MEMBER_BYTES = 100_000_000
MAX_TOTAL_BYTES = 250_000_000
MAX_COMPRESSION_RATIO = 1_000
KNOWN_NAMESPACES = {
    "hc": "http://www.hancom.co.kr/hwpml/2011/core",
    "hh": "http://www.hancom.co.kr/hwpml/2011/head",
    "hp": "http://www.hancom.co.kr/hwpml/2011/paragraph",
    "hs": "http://www.hancom.co.kr/hwpml/2011/section",
}

for _prefix, _uri in KNOWN_NAMESPACES.items():
    ET.register_namespace(_prefix, _uri)


class HwpxError(RuntimeError):
    """Raised when a package is unsafe or invalid for this tool."""


def _local_name(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]


def _safe_member_name(name: str) -> bool:
    normalized = name.replace("\\", "/")
    path = PurePosixPath(normalized)
    has_drive_prefix = bool(re.match(r"^[A-Za-z]:", normalized))
    return (
        "\x00" not in normalized
        and not has_drive_prefix
        and not path.is_absolute()
        and ".." not in path.parts
        and bool(path.parts)
    )


def _section_names(infos: Iterable[zipfile.ZipInfo]) -> list[str]:
    return [info.filename for info in infos if SECTION_RE.fullmatch(info.filename)]


def _parse_xml(data: bytes, member: str) -> ET.Element:
    try:
        return ET.fromstring(data)
    except ET.ParseError as exc:
        raise HwpxError(f"Malformed XML in {member}: {exc}") from exc


def validate_package(path: Path) -> dict:
    errors: list[str] = []
    warnings: list[str] = []
    if not path.is_file():
        raise HwpxError(f"Input file does not exist: {path}")

    try:
        with zipfile.ZipFile(path, "r") as archive:
            infos = archive.infolist()
            names = [info.filename for info in infos]
            if not infos:
                errors.append("ZIP package is empty")
            else:
                first = infos[0]
                if first.filename != "mimetype":
                    errors.append("mimetype must be the first ZIP member")
                elif first.compress_type != zipfile.ZIP_STORED:
                    errors.append("mimetype must use ZIP_STORED")

            duplicates = sorted(name for name, count in Counter(names).items() if count > 1)
            if duplicates:
                errors.append(f"Duplicate ZIP members: {duplicates}")

            unsafe = sorted(name for name in names if not _safe_member_name(name))
            if unsafe:
                errors.append(f"Unsafe ZIP member names: {unsafe}")

            encrypted = sorted(info.filename for info in infos if info.flag_bits & 0x1)
            if encrypted:
                errors.append(f"Encrypted ZIP members are unsupported: {encrypted}")

            oversized = sorted(
                info.filename for info in infos if info.file_size > MAX_MEMBER_BYTES
            )
            if oversized:
                errors.append(f"Oversized ZIP members: {oversized}")
            if sum(info.file_size for info in infos) > MAX_TOTAL_BYTES:
                errors.append("Uncompressed package size exceeds the safety limit")
            extreme_ratio = sorted(
                info.filename
                for info in infos
                if info.compress_size > 0
                and info.file_size / info.compress_size > MAX_COMPRESSION_RATIO
            )
            if extreme_ratio:
                errors.append(f"Suspicious compression ratios: {extreme_ratio}")

            required = {"mimetype", "Contents/content.hpf", "Contents/header.xml"}
            missing = sorted(required.difference(names))
            if missing:
                errors.append(f"Missing required members: {missing}")

            sections = _section_names(infos)
            if not sections:
                errors.append("No Contents/sectionN.xml member found")

            if "mimetype" in names:
                actual = archive.read("mimetype")
                if actual != HWPX_MIMETYPE:
                    errors.append(
                        f"Unexpected mimetype content: {actual!r}; expected {HWPX_MIMETYPE!r}"
                    )

            for info in infos:
                if info.filename.lower().endswith(XML_SUFFIXES):
                    try:
                        _parse_xml(archive.read(info), info.filename)
                    except HwpxError as exc:
                        errors.append(str(exc))



    except zipfile.BadZipFile as exc:
        raise HwpxError(f"Not a valid ZIP/HWPX package: {path}") from exc

    return {
        "path": str(path.resolve()),
        "valid": not errors,
        "errors": errors,
        "warnings": warnings,
    }


def _require_valid(path: Path) -> dict:
    report = validate_package(path)
    if not report["valid"]:
        raise HwpxError("; ".join(report["errors"]))
    return report


def _iter_text_segments(element: ET.Element):
    if element.text is not None:
        yield element, "text"
    for child in element:
        if child.tail is not None:
            yield child, "tail"


def _text_nodes(root: ET.Element) -> list[ET.Element]:
    return [element for element in root.iter() if _local_name(element.tag) == "t"]


def inspect_package(path: Path) -> dict:
    validation = _require_valid(path)
    sections: list[dict] = []
    with zipfile.ZipFile(path, "r") as archive:
        infos = archive.infolist()
        for name in _section_names(infos):
            root = _parse_xml(archive.read(name), name)
            sections.append(
                {
                    "name": name,
                    "paragraphs": sum(1 for e in root.iter() if _local_name(e.tag) == "p"),
                    "tables": sum(1 for e in root.iter() if _local_name(e.tag) == "tbl"),
                    "text_nodes": len(_text_nodes(root)),
                }
            )
        return {
            **validation,
            "member_count": len(infos),
            "members": [
                {
                    "name": info.filename,
                    "size": info.file_size,
                    "compressed_size": info.compress_size,
                    "compression": info.compress_type,
                }
                for info in infos
            ],
            "sections": sections,
        }


def extract_text(path: Path) -> str:
    _require_valid(path)
    blocks: list[str] = []
    with zipfile.ZipFile(path, "r") as archive:
        for name in _section_names(archive.infolist()):
            root = _parse_xml(archive.read(name), name)
            for element in _text_nodes(root):
                value = "".join(element.itertext())
                if value:
                    blocks.append(value)
    return "\n".join(blocks)


def _load_replacements(path: Path) -> dict[str, str]:
    try:
        value = json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, json.JSONDecodeError) as exc:
        raise HwpxError(f"Cannot read replacement JSON: {exc}") from exc
    if not isinstance(value, dict) or not value:
        raise HwpxError("Replacement JSON must be a non-empty object")
    replacements: dict[str, str] = {}
    for source, target in value.items():
        if not isinstance(source, str) or not isinstance(target, str):
            raise HwpxError("Replacement keys and values must be strings")
        if not source:
            raise HwpxError("Replacement keys must not be empty")
        replacements[source] = target
    return replacements


def _replace_in_root(
    root: ET.Element,
    replacements: dict[str, str],
    pattern: re.Pattern[str],
    counts: Counter[str],
) -> None:
    def substitute(match: re.Match[str]) -> str:
        source = match.group(0)
        counts[source] += 1
        return replacements[source]

    for text_element in _text_nodes(root):
        for holder, attribute in _iter_text_segments(text_element):
            value = getattr(holder, attribute)
            if value is not None:
                setattr(holder, attribute, pattern.sub(substitute, value))


def _xml_structure(root: ET.Element):
    return (
        root.tag,
        tuple(sorted(root.attrib.items())),
        tuple(_xml_structure(child) for child in root),
    )


def _clone_zip_info(info: zipfile.ZipInfo) -> zipfile.ZipInfo:
    cloned = copy.copy(info)
    cloned.CRC = 0
    cloned.compress_size = 0
    cloned.file_size = 0
    return cloned


def _write_rebuilt_package(
    source: Path, output: Path, changed: dict[str, bytes]
) -> None:
    output.parent.mkdir(parents=True, exist_ok=True)
    descriptor, temporary_name = tempfile.mkstemp(
        prefix=f".{output.name}.", suffix=".tmp", dir=output.parent
    )
    os.close(descriptor)
    temporary = Path(temporary_name)
    try:
        with zipfile.ZipFile(source, "r") as original, zipfile.ZipFile(
            temporary, "w"
        ) as rebuilt:
            for index, info in enumerate(original.infolist()):
                data = changed.get(info.filename, original.read(info))
                cloned = _clone_zip_info(info)
                if index == 0 and info.filename == "mimetype":
                    cloned.compress_type = zipfile.ZIP_STORED
                rebuilt.writestr(cloned, data)
        os.replace(temporary, output)
    except Exception:
        temporary.unlink(missing_ok=True)
        raise


def replace_text(
    source: Path,
    output: Path,
    replacements: dict[str, str],
    allow_missing: bool,
    expect_once: bool,
) -> dict:
    _require_valid(source)
    if source.resolve() == output.resolve():
        raise HwpxError("Input and output paths must differ")
    if output.exists():
        raise HwpxError(f"Output already exists: {output}")

    changed: dict[str, bytes] = {}
    before_structures: dict[str, object] = {}
    counts: Counter[str] = Counter()
    alternatives = sorted(replacements, key=len, reverse=True)
    pattern = re.compile("|".join(re.escape(value) for value in alternatives))
    with zipfile.ZipFile(source, "r") as archive:
        for name in _section_names(archive.infolist()):
            original_data = archive.read(name)
            root = _parse_xml(original_data, name)
            before_structures[name] = _xml_structure(root)
            count_before = counts.total()
            _replace_in_root(root, replacements, pattern, counts)
            if counts.total() > count_before:
                changed[name] = ET.tostring(
                    root, encoding="utf-8", xml_declaration=True
                )

    missing = sorted(source_text for source_text in replacements if counts[source_text] == 0)
    repeated = sorted(source_text for source_text in replacements if counts[source_text] != 1)
    if missing and not allow_missing:
        raise HwpxError(f"Source text not found in a single text segment: {missing}")
    if expect_once and repeated:
        raise HwpxError(f"Expected each source exactly once, found: {dict(counts)}")
    if not changed:
        raise HwpxError("No section XML changed")

    _write_rebuilt_package(source, output, changed)
    try:
        _require_valid(output)
        with zipfile.ZipFile(output, "r") as archive:
            for name, before in before_structures.items():
                after = _xml_structure(_parse_xml(archive.read(name), name))
                if before != after:
                    raise HwpxError(f"XML element structure changed in {name}")
    except Exception:
        output.unlink(missing_ok=True)
        raise

    return {
        "input": str(source.resolve()),
        "output": str(output.resolve()),
        "changed_members": sorted(changed),
        "replacement_counts": dict(counts),
        "missing_allowed": missing,
    }


def compare_packages(before: Path, after: Path) -> dict:
    _require_valid(before)
    _require_valid(after)
    with zipfile.ZipFile(before, "r") as left, zipfile.ZipFile(after, "r") as right:
        left_names = [info.filename for info in left.infolist()]
        right_names = [info.filename for info in right.infolist()]
        structure_changes: list[str] = []
        payload_changes: list[str] = []
        for name in sorted(set(left_names).intersection(right_names)):
            left_data = left.read(name)
            right_data = right.read(name)
            if left_data != right_data:
                payload_changes.append(name)
            if name.lower().endswith(XML_SUFFIXES):
                if _xml_structure(_parse_xml(left_data, name)) != _xml_structure(
                    _parse_xml(right_data, name)
                ):
                    structure_changes.append(name)
        report = {
            "member_order_equal": left_names == right_names,
            "xml_structure_equal": not structure_changes,
            "structure_changes": structure_changes,
            "payload_changes": payload_changes,
        }
        report["safe_text_only_change"] = (
            report["member_order_equal"]
            and report["xml_structure_equal"]
            and all(SECTION_RE.fullmatch(name) for name in payload_changes)
        )
        return report


def _print_json(value: object) -> None:
    print(json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True))


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Inspect, extract, validate, compare, and conservatively edit HWPX files."
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    for command in ("validate", "inspect", "extract"):
        sub = subparsers.add_parser(command)
        sub.add_argument("--input", type=Path, required=True)
        if command == "extract":
            sub.add_argument("--output", type=Path)

    replace = subparsers.add_parser("replace")
    replace.add_argument("--input", type=Path, required=True)
    replace.add_argument("--output", type=Path, required=True)
    replace.add_argument("--replacements", type=Path, required=True)
    replace.add_argument("--allow-missing", action="store_true")
    replace.add_argument("--expect-once", action="store_true")

    compare = subparsers.add_parser("compare")
    compare.add_argument("--before", type=Path, required=True)
    compare.add_argument("--after", type=Path, required=True)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        if args.command == "validate":
            report = validate_package(args.input)
            _print_json(report)
            return 0 if report["valid"] else 1
        if args.command == "inspect":
            _print_json(inspect_package(args.input))
            return 0
        if args.command == "extract":
            value = extract_text(args.input)
            if args.output:
                args.output.write_text(value + ("\n" if value else ""), encoding="utf-8")
            else:
                print(value)
            return 0
        if args.command == "replace":
            _print_json(
                replace_text(
                    args.input,
                    args.output,
                    _load_replacements(args.replacements),
                    args.allow_missing,
                    args.expect_once,
                )
            )
            return 0
        if args.command == "compare":
            report = compare_packages(args.before, args.after)
            _print_json(report)
            return 0 if report["safe_text_only_change"] else 1
    except (HwpxError, OSError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
