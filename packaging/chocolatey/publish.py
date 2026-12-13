#!/usr/bin/env python3
"""Render the project-owned NuGet v3 package feed for Chocolatey 2.x."""
import argparse
import io
import json
import re
import sys
import urllib.error
import urllib.request
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parent
REPO = "supermarsx/lg-ultragear-dimming-fix"
GITHUB = f"https://github.com/{REPO}"
BASE = "https://supermarsx.github.io/lg-ultragear-dimming-fix/package-feed/chocolatey/"
ID = "lg-ultragear-dimming-fix"
ASSET = f"{ID}.msi"
TITLE = "LG UltraGear Dimming Fix"
DESCRIPTION = "Native Windows ICC profile utility for LG UltraGear monitors."
PUBLISHER = "supermarsx"
LAST_PRE_MSI_RELEASE = (26, 8)
PACKAGE_REVISIONS = {"26.9": 1}
PRODUCT_CODE = re.compile(r"\{[0-9A-F]{8}(?:-[0-9A-F]{4}){3}-[0-9A-F]{12}\}")
TYPES = """<?xml version="1.0" encoding="utf-8"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
  <Default Extension="nuspec" ContentType="application/octet-stream"/>
  <Default Extension="ps1" ContentType="application/octet-stream"/>
</Types>"""
REL = f"""<?xml version="1.0" encoding="utf-8"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="R1" Type="http://schemas.microsoft.com/packaging/2010/07/manifest" Target="/{ID}.nuspec"/>
</Relationships>"""


def get_release():
    request = urllib.request.Request(
        f"https://api.github.com/repos/{REPO}/releases/latest",
        headers={"Accept": "application/vnd.github+json", "User-Agent": f"{ID}-package-feed"},
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.load(response)


def published_package():
    request = urllib.request.Request(
        BASE + "package.json",
        headers={"Accept": "application/json", "User-Agent": f"{ID}-package-feed", "Cache-Control": "no-cache"},
    )
    try:
        with urllib.request.urlopen(request, timeout=15) as response:
            value = json.load(response)
    except urllib.error.HTTPError as error:
        if error.code == 404:
            return None
        raise
    if not isinstance(value, dict) or value.get("id") != ID:
        raise ValueError("Existing public package identity is invalid")
    return value


def require_monotonic(existing, package):
    if existing is None:
        return
    if package is None:
        raise ValueError("Pre-MSI release would replace an existing feed")
    l = tuple(map(int, existing["version"].split(".")))
    r = tuple(map(int, package["version"].split(".")))
    if l > r:
        raise ValueError("Existing feed is newer than the stable release")
    if l == r and existing["sha256"] != package["sha256"]:
        raise ValueError("A published package version changed its installer digest")


def catalog(release):
    tag = release.get("tag_name", "")
    match = re.fullmatch(r"(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)", tag)
    published = release.get("published_at")
    if release.get("draft") is not False or release.get("prerelease") is not False or not published or not match:
        raise ValueError(f"Not a published stable release: {tag!r}")
    major, revision = map(int, match.groups())
    if major > 255 or revision > 65535:
        raise ValueError("Windows Installer version components out of range")
    candidates = [a for a in release.get("assets", []) if a.get("name") == ASSET]
    if not candidates and (major, revision) <= LAST_PRE_MSI_RELEASE:
        return None
    if len(candidates) != 1:
        raise ValueError("Expected exactly one original-name stable MSI; will not publish a downgraded or empty feed")
    asset = candidates[0]
    digest = re.fullmatch(r"sha256:([a-f0-9]{64})", asset.get("digest") or "")
    url = f"{GITHUB}/releases/download/{tag}/{ASSET}"
    if (not digest or asset.get("browser_download_url") != url or asset.get("state") != "uploaded"
            or not isinstance(asset.get("size"), int) or asset["size"] <= 0):
        raise ValueError("Missing or unverifiable stable MSI")
    msi_version = f"{major}.0.{revision}"
    revision_number = PACKAGE_REVISIONS.get(tag, 0)
    version = f"{msi_version}.{revision_number}" if revision_number else msi_version
    return {"id": ID, "version": version, "tag": tag, "published": published,
            "architecture": "x64", "scope": "machine", "url": url, "sha256": digest[1]}


def bind_verified_msi(package, verified_catalog):
    """Use only the exact MSI inspected and hash-checked in this Pages build."""
    packages = verified_catalog["packages"]
    if len(packages) != 1:
        raise ValueError("Expected exactly one validated MSI in the WinGet catalog")
    candidate = packages[0]
    version = ".".join(package["version"].split(".")[:3])
    installers = candidate["installers"]
    if candidate["moniker"] != ID or candidate["version"] != version or len(installers) != 1:
        raise ValueError("Validated MSI version or identity differs from Chocolatey release")
    installer = installers[0]
    code = installer["productCode"]
    if (installer["url"] != package["url"] or installer["sha256"].lower() != package["sha256"]
            or installer["architecture"] != "x64" or installer["scope"] != "machine"
            or installer["type"] != "msi" or not PRODUCT_CODE.fullmatch(code)):
        raise ValueError("Validated MSI does not match the Chocolatey release")
    return package | {"product_code": code}


def json_bytes(value):
    return (json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode()


def nuspec(version):
    spec = ET.Element("package", xmlns="http://schemas.microsoft.com/packaging/2015/06/nuspec.xsd")
    meta = ET.SubElement(spec, "metadata")
    for key, value in {
        "id": ID, "version": version, "title": TITLE, "authors": PUBLISHER,
        "projectUrl": GITHUB, "licenseUrl": f"{GITHUB}/blob/main/license.md",
        "requireLicenseAcceptance": "false", "description": DESCRIPTION,
    }.items():
        ET.SubElement(meta, key).text = value
    ET.SubElement(ET.SubElement(spec, "files"), "file", src=r"tools\**", target="tools")
    ET.indent(spec, space="  ")
    return ET.tostring(spec, encoding="utf-8", xml_declaration=True) + b"\n"


def pack(spec, install, uninstall):
    output = io.BytesIO()
    with zipfile.ZipFile(output, "w") as archive:
        for path, data in {
            "[Content_Types].xml": TYPES, "_rels/.rels": REL, f"{ID}.nuspec": spec,
            "tools/chocolateyInstall.ps1": install, "tools/chocolateyUninstall.ps1": uninstall,
        }.items():
            info = zipfile.ZipInfo(path, date_time=(2020, 1, 1, 0, 0, 0))
            archive.writestr(info, data, compress_type=zipfile.ZIP_STORED)
    return output.getvalue()


def outputs(package):
    ver = package["version"]
    rel_reg = f"registration/{ID}/index.json"
    rel_leaf = f"registration/{ID}/{ver}.json"
    rel_details = f"catalog/{ID}/{ver}.json"
    rel_pkg = f"flat/{ID}/{ver}/{ID}.{ver}.nupkg"
    reg, leaf, details, pkg = (BASE + path for path in (rel_reg, rel_leaf, rel_details, rel_pkg))
    item = {
        "@id": details, "@type": ["PackageDetails", "catalog:Permalink"], "id": ID, "version": ver,
        "title": TITLE, "description": DESCRIPTION, "summary": DESCRIPTION, "authors": PUBLISHER,
        "tags": [], "projectUrl": GITHUB, "licenseUrl": f"{GITHUB}/blob/main/license.md",
        "listed": True, "published": package["published"], "packageContent": pkg,
        "requireLicenseAcceptance": False, "dependencyGroups": [],
    }
    entry = {
        "@id": leaf, "@type": "Package", "catalogEntry": item, "listed": True,
        "packageContent": pkg, "published": package["published"], "registration": reg,
    }
    urls = {
        "PackageBaseAddress/3.0.0": BASE + "flat/",
        "RegistrationsBaseUrl/3.4.0": BASE + "registration/",
        "SearchQueryService/3.0.0-beta": BASE + "search.json",
    }
    feed = {
        "index.json": {"version": "3.0.0", "resources": [
            {"@id": addr, "@type": kind} for kind, addr in urls.items()
        ]},
        "search.json": {"totalHits": 1, "data": [
            {**item, "@id": reg, "@type": "Package", "registration": reg, "totalDownloads": 0,
             "authors": [PUBLISHER], "owners": [PUBLISHER],
             "versions": [{"version": ver, "downloads": 0, "@id": leaf}]}
        ]},
        f"flat/{ID}/index.json": {"versions": [ver]},
        rel_reg: {"@id": reg, "count": 1, "items": [
            {"@id": reg + "#page", "@type": "catalog:CatalogPage", "count": 1,
             "lower": ver, "upper": ver, "items": [entry]}
        ]},
        rel_leaf: {**entry, "catalogEntry": details},
        rel_details: item,
        "package.json": package,
    }
    spec = nuspec(ver)
    install = ROOT.joinpath("chocolateyInstall.ps1.in").read_text(encoding="utf-8") \
        .replace("{{URL}}", package["url"]).replace("{{SHA256}}", package["sha256"])
    code = package["product_code"]
    if not PRODUCT_CODE.fullmatch(code):
        raise ValueError("Invalid MSI ProductCode")
    uninstall = ROOT.joinpath("chocolateyUninstall.ps1").read_text(encoding="utf-8") \
        .replace("{{PRODUCT_CODE}}", code)
    result = {path: json_bytes(data) for path, data in feed.items()}
    result[f"flat/{ID}/{ver}/{ID}.nuspec"] = spec
    result[rel_pkg] = pack(spec, install, uninstall)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--fixture", type=Path, help="Local copy of GitHub release JSON")
    parser.add_argument("--verified-msi-catalog", type=Path, help="Local output from the WinGet MSI verification step")
    args = parser.parse_args()
    try:
        release = json.loads(args.fixture.read_text(encoding="utf-8")) if args.fixture else get_release()
        package = catalog(release)
        existing = args.out / "package.json"
        if existing.is_file():
            require_monotonic(json.loads(existing.read_text(encoding="utf-8")), package)
        if not args.fixture:
            require_monotonic(published_package(), package)
        if package is None:
            print("No Chocolatey feed yet: the latest stable release predates the MSI.")
            return
        if args.verified_msi_catalog is None:
            raise ValueError("MSI product identity must be verified before producing Chocolatey packages")
        package = bind_verified_msi(package, json.loads(args.verified_msi_catalog.read_text(encoding="utf-8")))
        generated = outputs(package)
        for path, data in generated.items():
            dest = args.out / path
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(data)
        print(f"Generated {ID} {package['version']} from stable release {package['tag']}")
    except (ValueError, KeyError, TypeError, OSError) as exc:
        sys.exit(f"Feed not generated: {exc}")


if __name__ == "__main__":
    main()
