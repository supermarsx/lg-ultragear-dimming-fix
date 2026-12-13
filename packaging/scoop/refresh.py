"""Advance the project Scoop manifest to the verified standalone x64 release."""

import hashlib
import json
from pathlib import Path
import re
import struct
import sys
from urllib.request import urlopen


REPO = "https://github.com/supermarsx/lg-ultragear-dimming-fix"
EXE = "lg-ultragear-dimming-fix.exe"
MANIFEST = Path(__file__).resolve().parents[2] / "bucket" / f"{EXE[:-4]}.json"
MAX_SIZE = 64 * 1024 * 1024


def version_key(version):
    if not re.fullmatch(r"[0-9]{1,6}(\.[0-9]{1,6}){1,2}", version):
        raise ValueError(f"Unexpected release version: {version!r}")
    parts = tuple(map(int, version.split(".")))
    return parts + (0,) * (3 - len(parts))


def fetch(url, size):
    with urlopen(url, timeout=60) as response:
        payload = response.read(size + 1)
    if len(payload) != size:
        raise ValueError("Release asset size does not match GitHub metadata")
    return payload


def refresh(release, manifest, *, download=fetch):
    tag = release["tag_name"]
    if release["draft"] or release["prerelease"]:
        raise ValueError("Expected a published stable release")
    order = version_key(tag)
    current = version_key(manifest["version"])
    if order < current:
        return False

    candidates = [a for a in release["assets"] if a["name"] == EXE]
    url = f"{REPO}/releases/download/{tag}/{EXE}"
    if len(candidates) != 1 or candidates[0]["browser_download_url"] != url:
        raise ValueError("Expected exactly one standalone EXE at the canonical release URL")
    entry = candidates[0]
    sha = entry.get("digest")
    size = entry.get("size")
    if not isinstance(sha, str) or not re.fullmatch(r"sha256:[a-f0-9]{64}", sha):
        raise ValueError("GitHub release asset has no valid SHA-256 digest")
    if type(size) is not int or not 64 <= size <= MAX_SIZE:
        raise ValueError("Unexpected release asset size")
    sha = sha.split(":", 1)[1]
    arch = manifest["architecture"]["64bit"]
    if order == current:
        if manifest["version"] != tag or (arch["url"], arch["hash"]) != (url, sha):
            raise ValueError("Existing version asset changed; review before refreshing")
        return False

    payload = download(url, size)
    if len(payload) != size or hashlib.sha256(payload).hexdigest() != sha:
        raise ValueError("Standalone EXE does not match GitHub release metadata")
    pe = struct.unpack_from("<I", payload, 0x3C)[0]
    if payload[:2] != b"MZ" or pe < 64 or payload[pe:pe + 6] != b"PE\0\0\x64\x86":
        raise ValueError("Standalone EXE is not a Windows x64 PE binary")
    manifest["version"] = tag
    arch.update(url=url, hash=sha)
    return True


def main():
    release = json.load(sys.stdin)
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    if refresh(release, manifest):
        MANIFEST.write_text(json.dumps(manifest, indent=4) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
