#!/usr/bin/env python3
"""Build and validate the ITR Saathi public submission ZIP."""
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZIP_DEFLATED
import json
import shutil
import struct
import zlib

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "plugin"
OUT = ROOT / "dist" / "ITR-Saathi-public-v1.1.0.zip"
CATEGORIES = {"Business & Operations","Communication","Creativity","Data & Analytics","Developer Tools","Education & Research","Entertainment","Finance","Healthcare","Other","Productivity","Scientific Research","Security","Travel"}
URLS = ("websiteURL","supportURL","privacyPolicyURL","termsOfServiceURL")

def chunk(tag, data):
    return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xffffffff)

def icon(path):
    size = 512
    pixels = bytearray()
    for y in range(size):
        pixels.append(0)
        for x in range(size):
            rounded = 24 <= x < 488 and 24 <= y < 488
            book = 124 <= y <= 345 and ((92 <= x <= 248 and abs(y - (190 + (x-92)*0.13)) < 9) or (264 <= x <= 420 and abs(y - (190 + (420-x)*0.13)) < 9) or (x in range(246,266) and 176 <= y <= 396))
            check = (abs(y-(300+(x-190)*0.75)) < 10 and 180 < x < 245) or (abs(y-(350-(x-240)*0.8)) < 10 and 240 < x < 365)
            color = (128,229,218,255) if book else (255,255,255,255) if check else (17,43,67,255) if rounded else (0,0,0,0)
            pixels.extend(color)
    data = b"\\x89PNG\\r\\n\\x1a\\n" + chunk(b"IHDR", struct.pack(">IIBBBBB",size,size,8,6,0,0,0)) + chunk(b"IDAT",zlib.compress(bytes(pixels),9)) + chunk(b"IEND",b"")
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_bytes(data)

def validate(z):
    names = z.namelist()
    assert len(names) == len(set(names)), "Duplicate paths"
    assert "plugin.json" in names and ".codex-plugin/plugin.json" in names
    assert not any(n == ".app.json" or n.endswith("/.app.json") for n in names)
    assert all(not n.startswith("/") and "\\\\" not in n and ".." not in Path(n).parts for n in names)
    main = json.loads(z.read("plugin.json"))
    compat = json.loads(z.read(".codex-plugin/plugin.json"))
    ext = main["extensions"]["com.openai"]
    listing = ext["interface"]
    assert main["version"] == compat["version"] == "1.1.0"
    assert main["author"]["name"] == listing["developerName"] == compat["author"]["name"] == "Riyansh Jaiswal"
    assert main.get("apps") is None and ext.get("apps") is None and compat.get("apps") is None
    assert listing["category"] == compat["interface"]["category"] == "Finance" and listing["category"] in CATEGORIES
    assert len(listing["displayName"]) <= 30 and len(listing["shortDescription"]) <= 30
    assert len(listing["longDescription"]) <= 4000 and len(listing["developerName"]) <= 80
    assert len(listing["defaultPrompt"]) <= 3 and all(0 < len(p) <= 128 and "\\n" not in p for p in listing["defaultPrompt"])
    assert len(set(" ".join(p.split()) for p in listing["defaultPrompt"])) == len(listing["defaultPrompt"])
    for field in URLS:
        assert listing[field].startswith("https://") and listing[field] == compat["interface"][field] and len(listing[field]) <= 1024
    assert ext["publication"]["countries"] == ["IN"] and ext["publication"]["release_notes"]
    assert 1 <= len(ext["review"]["prompts"]) <= 20
    assert "skills/itr-guide/SKILL.md" in names and "skills/itr-guide/references/tax-saver.md" in names
    for field in ("logo","composerIcon"):
        name = listing[field].removeprefix("./")
        assert name in names and z.read(name).startswith(b"\\x89PNG\\r\\n\\x1a\\n")
        data = z.read(name)
        width,height = struct.unpack(">II",data[16:24])
        assert width >= 256 and height == width and len(data) <= 5*1024*1024
    print("PASS: ZIP inventory, metadata, countries, URLs, skills, and PNG icons")
    print("NOTE: Live URL access, developer verification, portal scans and attestations require separate checks")

def main():
    OUT.parent.mkdir(exist_ok=True)
    with TemporaryDirectory() as tmp:
        stage = Path(tmp)
        shutil.copytree(SOURCE, stage, dirs_exist_ok=True)
        icon(stage / "assets" / "logo.png")
        with ZipFile(OUT,"w",ZIP_DEFLATED) as z:
            for path in sorted(stage.rglob("*")):
                if path.is_file():
                    z.write(path,path.relative_to(stage).as_posix())
    with ZipFile(OUT) as z:
        validate(z)
        print("ZIP:", OUT, "bytes:", OUT.stat().st_size)
if __name__ == "__main__":
    main()
