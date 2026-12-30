"""Build and validate the unsigned Windows x64 portable distribution."""

import hashlib
import platform
import shutil
import subprocess
import sys
from importlib.metadata import distribution
from pathlib import Path
from tempfile import TemporaryDirectory
from xml.etree import ElementTree
from zipfile import ZIP_DEFLATED, ZipFile

import pefile

from navlun_overlay import PRODUCT, __version__

ROOT = Path(__file__).resolve().parents[1]
STEM = "NavlunAIOverlay"
EXE = STEM + ".exe"
VERSION = __version__ + ".0"
ASSETS = ROOT / "navlun_overlay" / "assets"
METADATA = {
    "CompanyName": "Navlun AI Overlay contributors",
    "FileDescription": PRODUCT,
    "FileVersion": VERSION,
    "InternalName": STEM,
    "OriginalFilename": EXE,
    "ProductName": PRODUCT,
    "ProductVersion": VERSION,
}


def version_resource():
    numbers = tuple(map(int, VERSION.split(".")))
    fields = ",\n".join(f"StringStruct({k!r}, {v!r})" for k, v in METADATA.items())
    return f"""VSVersionInfo(
        ffi=FixedFileInfo(filevers={numbers}, prodvers={numbers}, mask=0x3f,
            flags=0, OS=0x40004, fileType=1, subtype=0, date=(0,0)),
        kids=[StringFileInfo([StringTable('040904B0', [{fields}])]),
            VarFileInfo([VarStruct('Translation', [1033, 1200])])]
    )"""


def verify_exe(path):
    with pefile.PE(str(path)) as pe:
        if pe.FILE_HEADER.Machine != pefile.MACHINE_TYPE["IMAGE_FILE_MACHINE_AMD64"]:
            raise ValueError("Expected x64")
        for block in pe.FileInfo:
            for item in block:
                if item.Key == b"StringFileInfo":
                    fields = item.StringTable[0].entries
                    for key, expected in METADATA.items():
                        if fields.get(key.encode()) != expected.encode():
                            raise ValueError(f"Incorrect {key}")
                    break
            else:
                continue
            break
        else:
            raise ValueError("Missing file version information")
        manifest = next(r for r in pe.DIRECTORY_ENTRY_RESOURCE.entries if r.id == 24)
        data = manifest.directory.entries[0].directory.entries[0].data.struct
        xml = ElementTree.fromstring(pe.get_data(data.OffsetToData, data.Size))
        levels = xml.findall(".//{*}requestedExecutionLevel")
        if (
            len(levels) != 1
            or levels[0].get("level") != "asInvoker"
            or levels[0].get("uiAccess", "false") != "false"
        ):
            raise ValueError("Only standard user execution is supported")


def notices(folder):
    for file in (
        "LICENSE",
        "README.md",
        "PRIVACY.md",
        "CODE_SIGNING.md",
        "THIRD_PARTY.md",
        "SECURITY.md",
        "CHANGELOG.md",
        "CONTRIBUTING.md",
        "requirements.txt",
        "requirements-build.txt",
        "docs/RELEASE.md",
        "docs/RELEASE_NOTES.md",
        "docs/preview.png",
        "signpath/artifact-configuration.xml",
    ):
        (folder / file).parent.mkdir(exist_ok=True)
        shutil.copyfile(ROOT / file, folder / file)
    licenses = folder / "licenses"
    licenses.mkdir()
    shutil.copyfile(Path(sys.base_prefix) / "LICENSE.txt", licenses / "Python.txt")
    for name, filename in (("Pillow", "LICENSE"), ("PyInstaller", "COPYING.txt")):
        dist = distribution(name)
        source = next(
            f for f in dist.files if str(f).endswith(".dist-info/licenses/" + filename)
        )
        shutil.copyfile(source.locate(), licenses / f"{name}-{dist.version}.txt")


def package(folder):
    delivery = ROOT / "delivery"
    delivery.mkdir(exist_ok=True)
    zip_path = delivery / f"{STEM}-{__version__}-windows-x64-unsigned.zip"
    with ZipFile(zip_path, "w", compression=ZIP_DEFLATED) as archive:
        for path in sorted(folder.rglob("*")):
            if path.is_file():
                archive.write(path, path.relative_to(folder))
    digest = hashlib.sha256(zip_path.read_bytes()).hexdigest()
    zip_path.with_suffix(".zip.sha256").write_text(
        f"{digest}  {zip_path.name}\n", encoding="ascii", newline="\n"
    )
    print(f"{zip_path.name}  {digest}")


def main():
    if (
        sys.platform != "win32"
        or platform.machine().upper() != "AMD64"
        or sys.version_info[:2] != (3, 12)
    ):
        raise SystemExit("Use 64-bit CPython 3.12 on Windows x64.")
    build = ROOT / "build"
    build.mkdir(exist_ok=True)
    # Never package a pre-existing local dist directory.
    with TemporaryDirectory(dir=build) as tmp:
        work = Path(tmp)
        resource = work / "version.txt"
        resource.write_text(version_resource(), encoding="utf-8")
        subprocess.run(
            [
                sys.executable,
                "-m",
                "PyInstaller",
                "--onedir",
                "--windowed",
                "--noupx",
                # The overlay has no network functionality.
                "--exclude-module",
                "_ssl",
                "--exclude-module",
                "_hashlib",
                "--log-level",
                "WARN",
                "--name",
                STEM,
                "--icon",
                str(ASSETS / "navlun-ai.ico"),
                "--specpath",
                str(work),
                "--workpath",
                str(work / "work"),
                "--distpath",
                str(work / "output"),
                "--version-file",
                str(resource),
                "--add-data",
                f"{ASSETS / 'navlun-ai.png'}:navlun_overlay/assets",
                "--add-data",
                f"{ASSETS / 'navlun-ai.ico'}:navlun_overlay/assets",
                str(ROOT / "launcher.py"),
            ],
            cwd=ROOT,
            check=True,
        )
        folder = work / "output" / STEM
        verify_exe(folder / EXE)
        notices(folder)
        package(folder)


if __name__ == "__main__":
    main()
