import io
import json
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

from publish import ASSET, BASE, GITHUB, ID, catalog, outputs, require_monotonic


def release(tag="26.9"):
    return {
        "tag_name": tag, "draft": False, "prerelease": False, "published_at": "2026-12-13T01:00:00Z",
        "assets": [{
            "name": ASSET, "digest": "sha256:" + "a" * 64, "size": 20, "state": "uploaded",
            "browser_download_url": f"{GITHUB}/releases/download/{tag}/{ASSET}",
        }],
    }


class ChocolateyFeedTests(unittest.TestCase):
    def test_pre_msi_release_does_not_generate(self):
        old = release("26.8") | {"assets": []}
        self.assertIsNone(catalog(old))
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            fixture = d / "old.json"
            fixture.write_text(json.dumps(old))
            subprocess.run([sys.executable, str(Path(__file__).with_name("publish.py")),
                            "--fixture", str(fixture), "--out", str(d / "feed")], check=True)
            self.assertFalse((d / "feed").exists())

    def test_future_missing_or_invalid_msi_fails_closed(self):
        for change in ({"draft": True}, {"prerelease": True}, {"tag_name": "26.9-beta"}, {"assets": []},
                       {"assets": release()["assets"] * 2}, {"published_at": None}):
            with self.subTest(change=change), self.assertRaises(ValueError):
                catalog(release() | change)
        for key, value in (("browser_download_url", "https://example.com/app.msi"), ("digest", ""),
                           ("state", "open"), ("size", 0)):
            r = release()
            r["assets"][0][key] = value
            with self.subTest(key=key), self.assertRaises(ValueError):
                catalog(r)

    def test_monotonic_and_same_release_immutability(self):
        old = catalog(release("26.9"))
        new = catalog(release("26.10"))
        require_monotonic(old, new)
        require_monotonic(new, new)
        for prior, next_package in ((new, old), (new, None), (new, new | {"sha256": "b" * 64})):
            with self.assertRaises(ValueError):
                require_monotonic(prior, next_package)

    def test_deterministic_exact_msi_and_no_state_mutation(self):
        metadata = catalog(release())
        data = outputs(metadata)
        self.assertEqual(data, outputs(metadata))
        with zipfile.ZipFile(io.BytesIO(data[f"flat/{ID}/26.0.9/{ID}.26.0.9.nupkg"])) as z:
            self.assertIsNone(z.testzip())
            self.assertEqual(len(z.namelist()), 5)
            self.assertIn(b"manifest", z.read("_rels/.rels"))
            spec = ET.fromstring(z.read(f"{ID}.nuspec"))
            self.assertEqual(spec.findtext(".//{*}version"), "26.0.9")
            self.assertEqual(spec.findtext(".//{*}id"), ID)
            install = z.read("tools/chocolateyInstall.ps1")
            uninstall = z.read("tools/chocolateyUninstall.ps1")
            self.assertIn(metadata["url"].encode(), install)
            self.assertIn(b"a" * 64, install)
            self.assertIn(b"AMD64", install)
            self.assertNotIn(b"{{", install)
            self.assertIn(b"/x $productCode /qn /norestart", uninstall)
            self.assertNotIn(b"Get-UninstallRegistryKey", uninstall)
            self.assertNotIn(b"Stop-Service", install + uninstall)
            self.assertNotIn(b"ProgramData", install + uninstall)

    def test_index_routes_resolve_and_note_machine_scope(self):
        feed = outputs(catalog(release()))
        self.assertEqual(json.loads(feed["package.json"])["scope"], "machine")
        index = json.loads(feed["index.json"])
        for resource in index["resources"]:
            self.assertTrue(resource["@id"].startswith(BASE))
        pkg = json.loads(feed[f"registration/{ID}/26.0.9.json"])["packageContent"]
        self.assertIn(pkg.removeprefix(BASE), feed)
        flat = json.loads(feed[f"flat/{ID}/index.json"])
        self.assertEqual(flat["versions"], ["26.0.9"])


if __name__ == "__main__":
    unittest.main()
