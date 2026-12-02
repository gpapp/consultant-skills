"""Render a built deck to PNGs and a contact sheet with LibreOffice + Poppler."""
from __future__ import annotations

import shutil
import subprocess
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw


def _soffice() -> str:
    found = shutil.which("soffice") or shutil.which("soffice.exe")
    if found:
        return found
    for candidate in (
        r"C:\Program Files\LibreOffice\program\soffice.exe",
        r"C:\Program Files (x86)\LibreOffice\program\soffice.exe",
    ):
        if Path(candidate).exists():
            return candidate
    raise RuntimeError("LibreOffice (soffice.exe) was not found")


def _pdftoppm() -> str:
    found = shutil.which("pdftoppm") or shutil.which("pdftoppm.exe")
    if found:
        return found
    raise RuntimeError("Poppler (pdftoppm.exe) was not found on PATH")


def render(pptx: Path, outdir: Path, dpi: int = 150) -> Path:
    outdir.mkdir(parents=True, exist_ok=True)
    for old in outdir.glob("slide-*.png"):
        old.unlink()
    with tempfile.TemporaryDirectory(prefix="pptx-render-") as tmp:
        profile = Path(tmp) / "profile"
        profile.mkdir()
        subprocess.run(
            [
                _soffice(),
                f"-env:UserInstallation={profile.as_uri()}",
                "--headless",
                "--convert-to",
                "pdf",
                "--outdir",
                tmp,
                str(pptx),
            ],
            check=True,
            capture_output=True,
            text=True,
        )
        pdf = Path(tmp) / (pptx.stem + ".pdf")
        if not pdf.exists():
            raise RuntimeError(f"LibreOffice did not produce {pdf}")
        subprocess.run(
            [_pdftoppm(), "-png", "-r", str(dpi), str(pdf), str(outdir / "slide")],
            check=True,
            capture_output=True,
            text=True,
        )
    images = sorted(outdir.glob("slide-*.png"))
    if not images:
        raise RuntimeError("no slide images were produced")
    _contact_sheet(images, outdir / "contact-sheet.png")
    return outdir / "contact-sheet.png"


def _contact_sheet(images: list[Path], target: Path) -> None:
    cols = 4
    thumb_w, thumb_h = 480, 270
    label_h = 24
    pad = 10
    rows = (len(images) + cols - 1) // cols
    width = cols * thumb_w + (cols + 1) * pad
    height = rows * (thumb_h + label_h) + (rows + 1) * pad
    sheet = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(sheet)
    for i, image_path in enumerate(images):
        with Image.open(image_path) as image:
            image = image.convert("RGB")
            image.thumbnail((thumb_w, thumb_h), Image.LANCZOS)
            x = pad + (i % cols) * (thumb_w + pad)
            y = pad + (i // cols) * (thumb_h + label_h + pad)
            sheet.paste(image, (x, y))
            draw.text((x + 2, y + thumb_h + 4), f"Slide {i + 1:02d}", fill="black")
    sheet.save(target, "PNG")
