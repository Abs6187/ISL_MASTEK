"""Index the bundled mixed-case image names once per process."""
from pathlib import Path

_IMAGES = {
    file.stem.upper(): str(file)
    for file in (Path(__file__).resolve().parents[1] / "assets" / "images").iterdir()
    if file.suffix.lower() in {".jpg", ".jpeg", ".png", ".gif"}
}


def sign_image(letter):
    return _IMAGES.get(letter.upper())
