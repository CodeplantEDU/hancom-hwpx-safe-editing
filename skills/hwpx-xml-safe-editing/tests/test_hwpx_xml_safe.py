import json
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path


SCRIPT_DIR = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPT_DIR))

import hwpx_xml_safe  # noqa: E402


SECTION = b'''<?xml version="1.0" encoding="UTF-8"?>
<hs:sec xmlns:hs="http://www.hancom.co.kr/hwpml/2011/section"
        xmlns:hp="http://www.hancom.co.kr/hwpml/2011/paragraph">
  <hp:p id="1"><hp:run><hp:t>old school</hp:t></hp:run></hp:p>
</hs:sec>'''


def make_hwpx(path: Path) -> None:
    with zipfile.ZipFile(path, "w") as archive:
        archive.writestr(
            "mimetype", hwpx_xml_safe.HWPX_MIMETYPE, compress_type=zipfile.ZIP_STORED
        )
        archive.writestr("Contents/content.hpf", "<package/>")
        archive.writestr("Contents/header.xml", "<header/>")
        archive.writestr("Contents/section0.xml", SECTION)
        archive.writestr("Preview/PrvText.txt", "old school")


class HwpxXmlSafeTests(unittest.TestCase):
    def test_validate_extract_replace_and_compare(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "source.hwpx"
            result = root / "result.hwpx"
            make_hwpx(source)

            self.assertTrue(hwpx_xml_safe.validate_package(source)["valid"])
            self.assertEqual(hwpx_xml_safe.extract_text(source), "old school")

            report = hwpx_xml_safe.replace_text(
                source,
                result,
                {"old school": "new school"},
                allow_missing=False,
                expect_once=True,
            )
            self.assertEqual(report["replacement_counts"], {"old school": 1})
            self.assertEqual(hwpx_xml_safe.extract_text(result), "new school")

            comparison = hwpx_xml_safe.compare_packages(source, result)
            self.assertTrue(comparison["safe_text_only_change"])
            self.assertEqual(comparison["payload_changes"], ["Contents/section0.xml"])

            with zipfile.ZipFile(result, "r") as archive:
                self.assertEqual(archive.read("Preview/PrvText.txt"), b"old school")

    def test_rejects_same_output_and_missing_text(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "source.hwpx"
            make_hwpx(source)
            with self.assertRaises(hwpx_xml_safe.HwpxError):
                hwpx_xml_safe.replace_text(
                    source,
                    source,
                    {"old": "new"},
                    allow_missing=False,
                    expect_once=False,
                )

            result = Path(directory) / "result.hwpx"
            with self.assertRaises(hwpx_xml_safe.HwpxError):
                hwpx_xml_safe.replace_text(
                    source,
                    result,
                    {"missing": "new"},
                    allow_missing=False,
                    expect_once=False,
                )

    def test_replacements_do_not_cascade(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "source.hwpx"
            result = Path(directory) / "result.hwpx"
            make_hwpx(source)
            hwpx_xml_safe.replace_text(
                source,
                result,
                {"old school": "new school", "new school": "final school"},
                allow_missing=True,
                expect_once=False,
            )
            self.assertEqual(hwpx_xml_safe.extract_text(result), "new school")

    def test_rejects_unsafe_member_names(self):
        self.assertFalse(hwpx_xml_safe._safe_member_name("../evil.xml"))
        self.assertFalse(hwpx_xml_safe._safe_member_name("C:/evil.xml"))
        self.assertTrue(hwpx_xml_safe._safe_member_name("Contents/section0.xml"))

    def test_cli_replacement_json_is_utf8(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            path = root / "replacements.json"
            path.write_text(json.dumps({"학교": "기관"}, ensure_ascii=False), encoding="utf-8")
            self.assertEqual(hwpx_xml_safe._load_replacements(path), {"학교": "기관"})


if __name__ == "__main__":
    unittest.main()
