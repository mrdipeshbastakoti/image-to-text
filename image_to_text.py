"""Read a printed English text and save each processing stage."""
import argparse
import os
import sys
import shutil
import subprocess
from pathlib import Path

import cv2
import numpy as np


def read_image(source, destination):
    engine = shutil.which("tesseract")
    if not engine and os.name == "nt":
        folders = [Path(sys.prefix), Path.home() / "miniconda3" / "envs" / "ocr-tools"]
        for folder in folders:
            candidate = folder / "Library" / "bin" / "tesseract.exe"
            if candidate.is_file():
                engine = str(candidate)
                break
    if not engine:
        raise SystemExit("Install Tesseract in the active environment or select the environment containing it.")
    data = Path(__file__).resolve().parent / "tessdata"
    image = cv2.imdecode(np.fromfile(source, dtype=np.uint8), cv2.IMREAD_COLOR)
    if image is None:
        raise ValueError(f"Could not read {source}")
    destination.mkdir(parents=True, exist_ok=True)
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    binary = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                                   cv2.THRESH_BINARY, 41, 12)
    for name, stage in [("original", image), ("grayscale", gray), ("binary", binary)]:
        path = destination / f"{name}.png"
        cv2.imencode(".png", stage)[1].tofile(path)
        if name != "grayscale":
            result = subprocess.run([engine, "--tessdata-dir", str(data), str(path), "stdout", "-l", "eng",
                                     "--psm", "6"], capture_output=True, check=True,
                                    encoding="utf-8")
            (destination / f"{name}.txt").write_text(result.stdout, encoding="utf-8")
    return (destination / "binary.txt").read_text(encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("image", type=Path)
    parser.add_argument("--out", type=Path, default=Path("outputs"))
    args = parser.parse_args()
    print(read_image(args.image, args.out / args.image.stem))
