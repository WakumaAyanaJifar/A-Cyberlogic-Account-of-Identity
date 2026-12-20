"""Restore the archived synthetic CSVs without changing any existing results."""
from pathlib import Path
import hashlib
import lzma
import json

ROOT = Path(__file__).resolve().parent / "replication"

def restore():
    manifest = json.loads((ROOT / "archived-results.json").read_text(encoding="utf-8"))
    for name, expected in manifest.items():
        destination = ROOT / name
        # Each archive is the original CSV compressed without any formatting changes.
        packed = ROOT / (name + ".xz")
        content = lzma.decompress(packed.read_bytes())
        if hashlib.sha256(content).hexdigest() != expected:
            raise ValueError(f"Checksum mismatch for {packed.name}")
        if destination.exists():
            if hashlib.sha256(destination.read_bytes()).hexdigest() != expected:
                raise FileExistsError(f"{destination.name} contains different results. Preserve or move it before restoring the archived snapshot.")
            print(f"Verified {destination.name}")
        else:
            with destination.open("xb") as out:
                out.write(content)
            print(f"Restored and verified {destination.name}")

if __name__ == "__main__":
    restore()
