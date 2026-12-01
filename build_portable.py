"""Empaqueta HidroClima Studio para Windows Portable (.zip), macOS (.app / .zip) o Linux (.tar.gz)."""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tarfile
from pathlib import Path

from hidroclima import __version__

ROOT = Path(__file__).resolve().parent


def build_bundle() -> Path:
    cmd_base = [sys.executable, "-m", "PyInstaller"]
    icon = ROOT / "hidroclima" / "static" / "hidroclima_studio.ico"

    cmd = cmd_base + [
        "--noconfirm",
        "--clean",
        "--onedir",
        "--windowed",
        "--name",
        "HidroClimaStudio",
        f"--add-data={ROOT / 'hidroclima' / 'static'}{os.pathsep}hidroclima/static",
        f"--add-data={ROOT / 'data' / 'catalog.db'}{os.pathsep}data",
        f"--add-data={ROOT / 'data' / 'sample_projects'}{os.pathsep}data/sample_projects",
        "--hidden-import=uvicorn.logging",
        "--hidden-import=uvicorn.loops",
        "--hidden-import=uvicorn.loops.auto",
        "--hidden-import=uvicorn.protocols",
        "--hidden-import=uvicorn.protocols.http",
        "--hidden-import=uvicorn.protocols.http.auto",
        "--hidden-import=uvicorn.lifespan",
        "--hidden-import=uvicorn.lifespan.on",
        "--hidden-import=webview",
        "--hidden-import=scipy.sparse",
        "--hidden-import=scipy.stats",
    ]
    if sys.platform == "win32" and icon.exists():
        cmd.append(f"--icon={icon}")
    elif sys.platform == "darwin":
        cmd.append("--osx-bundle-identifier=io.github.pperillav.hidroclimastudio")
    cmd.append(str(ROOT / "run_hidroclima.py"))

    print("Ejecutando PyInstaller:", " ".join(cmd))
    subprocess.run(cmd, cwd=ROOT, check=True)

    out_dir = ROOT / "dist" / "HidroClimaStudio"
    for doc_name in ("README.md", "LICENSE", "CHANGELOG.md"):
        src_doc = ROOT / doc_name
        if src_doc.exists() and out_dir.exists():
            shutil.copy2(src_doc, out_dir / doc_name)
    docs_dir = ROOT / "docs"
    if docs_dir.exists() and out_dir.exists():
        shutil.copytree(docs_dir, out_dir / "docs", dirs_exist_ok=True)

    if sys.platform == "darwin":
        mac_app = ROOT / "dist" / "HidroClimaStudio.app"
        zip_path = ROOT / "dist" / f"HidroClimaStudio-{__version__}-macOS.zip"
        if mac_app.exists():
            subprocess.run(["ditto", "-c", "-k", "--keepParent", str(mac_app), str(zip_path)], check=True)
            print(f"\nPaquete macOS ZIP: {zip_path}")
            return mac_app
    elif sys.platform.startswith("linux"):
        tgz_path = ROOT / "dist" / f"HidroClimaStudio-{__version__}-Linux-x64.tar.gz"
        with tarfile.open(tgz_path, "w:gz") as tf:
            tf.add(out_dir, arcname="HidroClimaStudio")
        print(f"\nPaquete Linux TAR.GZ: {tgz_path}")
        return out_dir

    out_exe = out_dir / "HidroClimaStudio.exe"
    if not out_exe.exists():
        raise FileNotFoundError(f"No se generó el ejecutable esperado: {out_exe}")
    zip_base = ROOT / "dist" / f"HidroClimaStudio-{__version__}-Windows-Portable"
    zip_path = shutil.make_archive(str(zip_base), "zip", str(out_dir))
    print(f"\nEjecutable generado: {out_exe}")
    print(f"Paquete portable ZIP: {zip_path}")
    return out_exe


if __name__ == "__main__":
    build_bundle()
