"""Verify and stage the CRM 9.1 zh-CN managed build by grone."""
import argparse
import hashlib
import json
from pathlib import Path
import xml.etree.ElementTree as ET
from zipfile import ZipFile

src = Path(__file__).resolve().parents[1]
vendor = src / "vendor/xslt_polyfill"
cfg = json.loads((src / "solution/solution.config.json").read_text("utf-8"))
version = cfg["version"]
stem = f"XSLT_Patch_{version.replace('.', '_')}_crm91"
package = src / "dist" / f"{stem}_managed.zip"
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--output", type=Path, default=src / "dist/zh-CN")
release = parser.parse_args().output


def check(ok, message):
    if not ok:
        raise ValueError(message)


glue = json.loads((vendor / "UPSTREAM.json").read_text("utf-8"))["wasmGlue"]
check(hashlib.sha256((vendor / glue["path"]).read_bytes()).hexdigest() == glue["sha256"],
      "Vendor WebAssembly glue differs from its manifest")
data = package.read_bytes()
with ZipFile(package) as z:
    check(z.testzip() is None, "ZIP CRC error")
    names = {"solution.xml", "[Content_Types].xml", "customizations.xml"}
    names.update("WebResources/" + r["name"] for r in cfg["webResources"])
    check(len(z.namelist()) == len(names) == 5 and set(z.namelist()) == names, "Unexpected ZIP contents")
    ET.fromstring(z.read("[Content_Types].xml"))
    solution = ET.fromstring(z.read("solution.xml"))
    custom = ET.fromstring(z.read("customizations.xml"))
    check(solution.get("generatedBy") == "OnPremise" and solution.get("SolutionPackageVersion") == "9.1"
          and solution.get("languagecode") == "2052", "Wrong SKU, version or language")
    manifest = solution.find("SolutionManifest")
    check(manifest.findtext("Managed") == "1" and manifest.findtext("Version") == version
          and manifest.findtext("UniqueName") == "XSLT_Patch", "Wrong managed manifest")
    publisher = manifest.find("Publisher")
    check(publisher.findtext("UniqueName") == "Benizz0" and
          publisher.find("LocalizedNames/LocalizedName").get("description") == "grone",
          "Wrong publisher identity or display name")
    check(custom.findtext("Languages/Language") == "2052" and custom.get("OrganizationVersion") == "9.1.0.0",
          "Unexpected customization target")
    labels = custom.findall("RibbonDiffXml/LocLabels/LocLabel")
    check(len(labels) == 2 and all(label.find("Titles/Title[@languagecode='2052']") is not None
                                   for label in labels), "Missing zh-CN ribbon labels")
    rule = custom.find(".//CustomRule[@FunctionName='bnz.XsltPatch.Ribbon.enable']")
    check(rule is not None and rule.get("Library") == "$webresource:bnz_/xsltpatch/loader.js", "Ribbon not linked")
    for resource in cfg["webResources"]:
        name = resource["name"]
        wr = custom.find(f"WebResources/WebResource[Name='{name}']")
        check(wr is not None and wr.findtext("FileName") == "/WebResources/" + name
              and wr.findtext("WebResourceId") == "{" + resource["id"] + "}", name)
        check(z.read("WebResources/" + name) == (src / "build/webresources" / name).read_bytes(),
              "ZIP differs from browser test build: " + name)
        check(b"zh-CN adaptation by grone" in z.read("WebResources/" + name),
              "Missing localized author in " + name)

release.mkdir(parents=True, exist_ok=True)
target = release / f"{stem}_zhCN_managed.zip"
target.write_bytes(data)
digest = hashlib.sha256(data).hexdigest()
target.with_suffix(".zip.sha256").write_text(f"{digest}  {target.name}\n", encoding="ascii")
notices = "\n\n".join(f"{label}\n\n{path.read_text('utf-8')}" for label, path in [
    ("XSLT-Patch-Dynamics-365", src / "LICENSE"),
    ("xslt_polyfill", vendor / "LICENSE"),
    ("Bundled library notices", vendor / "COPYRIGHT"),
])
(release / "NOTICES.txt").write_text("CRM 9.1 zh-CN adaptation by grone\n\n" + notices, encoding="utf-8")
(release / "README.zh-CN.md").write_bytes((src / "README.zh-CN.md").read_bytes())
print(f"PASS: {target} ({len(data)} bytes)\nSHA256: {digest}")
