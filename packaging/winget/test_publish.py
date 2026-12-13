import copy
import hashlib
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import publish

BODY = b"fixture-msi"
CODE = "{AAE50C48-178A-427D-B63A-9E68C046BFDF}"
PROPERTIES = {
    "ProductCode": CODE, "UpgradeCode": publish.UPGRADE_CODE,
    "ProductVersion": "26.0.9", "ProductName": publish.NAME,
    "Manufacturer": publish.PUBLISHER, "ALLUSERS": "1",
}
ASSET = {
    "name": publish.ASSET, "state": "uploaded", "size": len(BODY),
    "browser_download_url": f"{publish.HOME}/releases/download/26.9/{publish.ASSET}",
    "digest": "sha256:" + hashlib.sha256(BODY).hexdigest(),
}
RELEASE = {"tag_name": "26.9", "draft": False, "prerelease": False, "assets": [ASSET]}


class CatalogTests(unittest.TestCase):
    def generate(self, release=RELEASE, body=BODY, fields=PROPERTIES):
        return publish.package(release, lambda *_: body, lambda _: fields)

    def test_msi_identity_and_current_arp_version(self):
        pkg = self.generate()
        result = publish.manifest(pkg)
        self.assertIn('PackageVersion: "26.0.9"', result)
        self.assertIn('DisplayVersion: "26.0.9"', result)
        self.assertIn("Architecture: x64", result)
        self.assertIn("Scope: machine", result)
        self.assertIn(CODE, result)
        self.assertIn(publish.UPGRADE_CODE, result)
        self.assertIn(ASSET["digest"][7:].upper(), result)

    def test_empty_stable_release_never_reuses_previous_manifest(self):
        with tempfile.TemporaryDirectory() as directory:
            out = Path(directory)
            publish.publish(self.generate(), out)
            for release in (None, {**RELEASE, "assets": [], "tag_name": "26.8"},
                            {**RELEASE, "prerelease": True}, {**RELEASE, "draft": True}):
                self.assertIsNone(self.generate(release))
                publish.publish(None, out)
                self.assertFalse((out / f"{publish.PACKAGE}.yaml").exists())
                self.assertIn('"packages": []', (out / "catalog.json").read_text())

    def test_invalid_or_unrelated_download_fails_closed(self):
        wrong = [
            ("state", "new"), ("digest", None), ("size", 1),
            ("browser_download_url", "https://github.com/another/project/releases/download/26.9/" + publish.ASSET),
        ]
        for key, value in wrong:
            with self.subTest(key=key):
                release = copy.deepcopy(RELEASE)
                release["assets"][0][key] = value
                with self.assertRaises(ValueError):
                    self.generate(release)
        with self.assertRaisesRegex(ValueError, "SHA-256"):
            self.generate(body=b"fixture-MSI")

    def test_product_metadata_must_match(self):
        for key in ("ProductVersion", "ProductCode", "UpgradeCode", "Manufacturer", "ProductName"):
            with self.subTest(key=key), self.assertRaises(ValueError):
                self.generate(fields={**PROPERTIES, key: "unexpected"})

    def test_msitools_scope_and_architecture_gate(self):
        columns = "Property\tValue\nr1\tr2\nProperty\tProperty\n"
        rows = "".join(f"{key}\t{value}\n" for key, value in PROPERTIES.items())
        with patch.object(publish.subprocess, "check_output", side_effect=[columns + rows, "Template: x64;1033\n"]):
            self.assertEqual(publish.inspect_msi(BODY), PROPERTIES)
        with patch.object(publish.subprocess, "check_output", side_effect=[columns + rows, "Template: Intel;1033\n"]):
            with self.assertRaisesRegex(ValueError, "x64"):
                publish.inspect_msi(BODY)
        with patch.object(publish.subprocess, "check_output",
                          side_effect=[columns + rows.replace("ALLUSERS\t1", "ALLUSERS\t2"), "Template: x64;1033\n"]):
            with self.assertRaisesRegex(ValueError, "machine-wide"):
                publish.inspect_msi(BODY)


if __name__ == "__main__":
    unittest.main()
