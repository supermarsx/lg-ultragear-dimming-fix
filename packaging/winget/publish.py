"""Generate this project's WinGet REST catalog and local manifest from a stable release."""
import argparse
import hashlib
import json
import re
import subprocess
import tempfile
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen

REPO = "supermarsx/lg-ultragear-dimming-fix"
HOME = f"https://github.com/{REPO}"
API = f"https://api.github.com/repos/{REPO}/releases/latest"
NAME = "LG UltraGear Dimming Fix"
PUBLISHER = "supermarsx"
PACKAGE = "supermarsx.LGUltraGearDimmingFix"
MONIKER = "lg-ultragear-dimming-fix"
ASSET = MONIKER + ".msi"
LICENSE = HOME + "/blob/main/license.md"
DESCRIPTION = "Windows ICC profile utility for LG UltraGear display dimming."
UPGRADE_CODE = "{05CBC89B-AFFA-41E2-85FC-BBDF6BD66C39}"
GUID = re.compile(r"\{[0-9A-F]{8}-(?:[0-9A-F]{4}-){3}[0-9A-F]{12}\}")


def read(url, limit, accept):
    headers = {"Accept": accept, "User-Agent": PACKAGE + "-release-feed"}
    with urlopen(Request(url, headers=headers), timeout=30) as response:
        body = response.read(limit + 1)
    if len(body) > limit:
        raise ValueError(f"Oversized response from {url}")
    return body


def latest_release():
    try:
        return json.loads(read(API, 1_000_000, "application/vnd.github+json"))
    except HTTPError as exc:
        if exc.code == 404:
            return None
        raise


def inspect_msi(body):
    with tempfile.TemporaryDirectory() as directory:
        path = Path(directory) / ASSET
        path.write_bytes(body)
        table = subprocess.check_output(
            ["msiinfo", "export", str(path), "Property"], text=True, timeout=30
        )
        summary = subprocess.check_output(
            ["msiinfo", "suminfo", str(path)], text=True, timeout=30
        )
    fields = dict(line.split("\t", 1) for line in table.splitlines()[3:] if "\t" in line)
    if not re.search(r"^Template:\s*x64;", summary, re.MULTILINE | re.IGNORECASE):
        raise ValueError("Expected an x64 MSI")
    if fields.get("ALLUSERS") != "1":
        raise ValueError("Expected a machine-wide MSI")
    return fields


def package(release, fetch=read, inspect=inspect_msi):
    if release is None:
        return None
    if release["draft"] is not False or release["prerelease"] is not False:
        return None
    tag = release["tag_name"]
    match = re.fullmatch(r"v?(0|[1-9][0-9]{0,2})\.(0|[1-9][0-9]{0,4})", tag)
    if not match:
        raise ValueError(f"Unexpected stable-release tag: {tag}")
    major, build = match.groups()
    if int(major) > 255 or int(build) > 65535:
        raise ValueError(f"Release cannot be represented as an MSI version: {tag}")
    version = f"{major}.0.{build}"
    assets = [asset for asset in release["assets"] if asset["name"] == ASSET]
    if not assets:
        return None
    if len(assets) != 1:
        raise ValueError("Expected exactly one MSI")
    asset = assets[0]
    url = f"{HOME}/releases/download/{tag}/{ASSET}"
    digest = asset.get("digest") or ""
    if (asset.get("state") != "uploaded" or asset.get("browser_download_url") != url
            or not re.fullmatch("sha256:[0-9a-f]{64}", digest)):
        raise ValueError("MSI URL, digest or upload state is invalid")
    body = fetch(url, 64 * 1024 * 1024, "application/octet-stream")
    if not body or len(body) != asset.get("size") or hashlib.sha256(body).hexdigest() != digest[7:]:
        raise ValueError("Downloaded MSI does not match GitHub's SHA-256 digest and size")
    metadata = inspect(body)
    code = metadata.get("ProductCode", "").upper()
    if (not GUID.fullmatch(code) or metadata.get("UpgradeCode", "").upper() != UPGRADE_CODE
            or metadata.get("ProductVersion") != version or metadata.get("ProductName") != NAME
            or metadata.get("Manufacturer") != PUBLISHER):
        raise ValueError("MSI product identity or version differs from the release")
    return {
        "id": PACKAGE, "version": version, "name": NAME, "publisher": PUBLISHER,
        "moniker": MONIKER, "description": DESCRIPTION, "license": "MIT",
        "homepage": HOME, "licenseUrl": LICENSE,
        "installers": [{
            "architecture": "x64", "type": "msi", "scope": "machine",
            "url": url, "sha256": digest[7:].upper(),
            "productCode": code, "upgradeCode": UPGRADE_CODE,
        }],
    }


def manifest(pkg):
    i = pkg["installers"][0]
    # JSON string quoting is valid YAML double-quoted scalar syntax.
    q = json.dumps
    return f"""# yaml-language-server: $schema=https://aka.ms/winget-manifest.singleton.1.6.0.schema.json
PackageIdentifier: {pkg['id']}
PackageVersion: {q(pkg['version'])}
PackageLocale: en-US
Publisher: {q(pkg['publisher'])}
PublisherUrl: {q(pkg['homepage'])}
PackageName: {q(pkg['name'])}
PackageUrl: {q(pkg['homepage'])}
License: {pkg['license']}
LicenseUrl: {q(pkg['licenseUrl'])}
ShortDescription: {q(pkg['description'])}
Moniker: {pkg['moniker']}
InstallerType: msi
Scope: machine
UpgradeBehavior: install
InstallModes:
  - interactive
  - silent
  - silentWithProgress
Installers:
  - Architecture: x64
    InstallerUrl: {q(i['url'])}
    InstallerSha256: {i['sha256']}
    ProductCode: {q(i['productCode'])}
    AppsAndFeaturesEntries:
      - DisplayName: {q(pkg['name'])}
        Publisher: {q(pkg['publisher'])}
        DisplayVersion: {q(pkg['version'])}
        ProductCode: {q(i['productCode'])}
        UpgradeCode: {q(i['upgradeCode'])}
        InstallerType: msi
ManifestType: singleton
ManifestVersion: 1.6.0
"""


def publish(pkg, out):
    out.mkdir(parents=True, exist_ok=True)
    file = out / f"{PACKAGE}.yaml"
    if pkg:
        file.write_text(manifest(pkg), encoding="utf-8")
    else:
        file.unlink(missing_ok=True)
    (out / "catalog.json").write_text(
        json.dumps({"packages": [pkg] if pkg else []}, indent=2) + "\n", encoding="utf-8"
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=Path("site/package-feed/winget"))
    parser.add_argument("--check", action="store_true", help="validate live release metadata without writing files")
    args = parser.parse_args()
    pkg = package(latest_release())
    if not args.check:
        publish(pkg, args.out)
    print(f"Verified {PACKAGE} {pkg['version']}" if pkg else "Latest stable release has no MSI; WinGet catalog is empty")


if __name__ == "__main__":
    main()
