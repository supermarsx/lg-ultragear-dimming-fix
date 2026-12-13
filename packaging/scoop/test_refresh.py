from copy import deepcopy
import hashlib
import json
import struct
import unittest

from refresh import EXE, MANIFEST, REPO, refresh


class RefreshTest(unittest.TestCase):
    def setUp(self):
        self.manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        self.manifest["version"] = "26.99"
        self.payload = bytearray(256)
        self.payload[:2] = b"MZ"
        struct.pack_into("<I", self.payload, 0x3C, 64)
        self.payload[64:70] = b"PE\0\0\x64\x86"
        self.asset = {
            "name": EXE,
            "browser_download_url": f"{REPO}/releases/download/26.100/{EXE}",
            "digest": "sha256:" + hashlib.sha256(self.payload).hexdigest(),
            "size": len(self.payload),
        }
        self.release = {
            "tag_name": "26.100",
            "draft": False,
            "prerelease": False,
            "assets": [self.asset],
        }

    def apply(self):
        return refresh(self.release, self.manifest, download=lambda *_: self.payload)

    def test_numeric_upgrade_then_idempotence(self):
        self.assertTrue(self.apply())
        self.assertEqual(self.manifest["version"], "26.100")
        self.assertEqual(
            self.manifest["architecture"]["64bit"]["hash"], self.asset["digest"][7:]
        )
        self.assertFalse(self.apply())

    def test_never_downgrades(self):
        self.release["tag_name"] = "26.8"
        self.assertFalse(self.apply())

    def test_preview_ignored(self):
        self.release["prerelease"] = True
        with self.assertRaises(ValueError):
            self.apply()

    def test_duplicate_asset_rejected(self):
        self.release["assets"].append(deepcopy(self.asset))
        with self.assertRaises(ValueError):
            self.apply()

    def test_noncanonical_url_rejected(self):
        self.asset["browser_download_url"] = "https://example.com/app.exe"
        with self.assertRaises(ValueError):
            self.apply()

    def test_hash_mismatch_does_not_change_manifest(self):
        self.payload[-1] = 4
        previous = deepcopy(self.manifest)
        with self.assertRaises(ValueError):
            self.apply()
        self.assertEqual(self.manifest, previous)

    def test_arm64_payload_rejected(self):
        struct.pack_into("<H", self.payload, 68, 0xAA64)
        self.asset["digest"] = "sha256:" + hashlib.sha256(self.payload).hexdigest()
        with self.assertRaises(ValueError):
            self.apply()

    def test_existing_version_is_not_silently_rehashed(self):
        self.apply()
        self.asset["digest"] = "sha256:" + "0" * 64
        with self.assertRaises(ValueError):
            self.apply()


if __name__ == "__main__":
    unittest.main()
