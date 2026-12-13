"""Provision the local voice pack explicitly. The reader never runs this."""

import argparse
import hashlib
import tarfile
import tempfile
import urllib.request
from pathlib import Path

from . import MODEL, SHA256, installed, kokoro

BASE = "https://github.com/k2-fsa/sherpa-onnx/releases/download/tts-models/"
SIZE = 63_815_222


def download(archive: Path, name: str, size: int):
    with urllib.request.urlopen(f"{BASE}{name}.tar.bz2", timeout=60) as response, archive.open("xb") as out:
        if not response.url.startswith("https://"):
            raise RuntimeError("Insecure model URL.")
        while block := response.read(1024 * 1024):
            if out.tell() + len(block) > size:
                raise RuntimeError("Unexpected model size.")
            out.write(block)


def unpack(archive: Path, target: Path, model=MODEL, size=SIZE, sha256=SHA256):
    with archive.open("rb") as file:
        if archive.stat().st_size != size or hashlib.file_digest(file, "sha256").hexdigest() != sha256:
            raise RuntimeError("Unexpected voice pack. Check the upstream release.")
    with tarfile.open(archive, "r|bz2") as data:
        for item in data:
            if not (item.isfile() or item.isdir()) or item.name.split("/")[0] != model.name:
                raise RuntimeError("Unexpected archive entry.")
            data.extract(item, target, filter="data")
    (target / model.name / ".installed").write_text(sha256, encoding="ascii")


def install(optional=False):
    model, size, sha = (kokoro.MODEL, kokoro.SIZE, kokoro.SHA256) if optional else (MODEL, SIZE, SHA256)
    model.parent.mkdir(parents=True, exist_ok=True)
    if model.exists():
        if installed(optional):
            print(f"{model.name} already installed.")
            return
        raise RuntimeError(f"Move the incomplete pack at {model} aside and rerun setup.")
    with tempfile.TemporaryDirectory(dir=model.parent) as stage:
        archive = Path(stage) / "voices.tar.bz2"
        print(f"Downloading {model.name} ({size / 1e6:.0f} MB)...", flush=True)
        download(archive, model.name, size)
        print("Verifying and unpacking...", flush=True)
        unpack(archive, Path(stage), model, size, sha)
        (Path(stage) / model.name).rename(model)
    print("Voice pack is ready.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--kokoro", action="store_true", help="also download six Kokoro voices")
    args = parser.parse_args()
    install()
    if args.kokoro:
        install(optional=True)
