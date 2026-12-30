"""Protect the boundary between the project executable and upstream files."""

import unittest
from xml.etree import ElementTree

from tools.build import EXE, METADATA, ROOT, VERSION


class ReleaseTests(unittest.TestCase):
    def test_signpath_targets_only_project_executable(self):
        root = ElementTree.parse(ROOT / "signpath/artifact-configuration.xml").getroot()
        ns = "{http://signpath.io/artifact-configuration/v1}"
        param = root.find(f"{ns}parameters/{ns}parameter")
        self.assertEqual(param.attrib, {"name": "version", "required": "true"})
        archive = root.find(ns + "zip-file")
        self.assertEqual(len(archive), 1)
        item = archive[0]
        self.assertEqual(item.tag, ns + "pe-file")
        self.assertEqual(item.get("path"), EXE)
        self.assertEqual(item.get("original-filename"), METADATA["OriginalFilename"])
        self.assertEqual(item.get("company-name"), METADATA["CompanyName"])
        self.assertEqual(item.get("product-name"), METADATA["ProductName"])
        for key in ("product-version", "file-version"):
            self.assertEqual(item.get(key), "${version}")
        self.assertEqual([child.tag for child in item], [ns + "authenticode-sign"])
        self.assertEqual(len(list(root.iter(ns + "authenticode-sign"))), 1)

    def test_version_and_policy_links(self):
        self.assertRegex(VERSION, r"^\d+\.\d+\.\d+\.0$")
        self.assertEqual(METADATA["FileVersion"], METADATA["ProductVersion"])
        for name in ["README.md", "docs/RELEASE_NOTES.md"]:
            doc = (ROOT / name).read_text(encoding="utf-8")
            self.assertIn("[Code signing policy](", doc)

    def test_only_own_artwork_is_included(self):
        self.assertEqual(
            {p.name for p in (ROOT / "navlun_overlay" / "assets").iterdir()},
            {"navlun-ai.png", "navlun-ai.ico"},
        )
