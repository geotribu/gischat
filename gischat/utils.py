import base64
from io import BytesIO
from pathlib import Path

import toml
from PIL import Image

QCHAT_CHEATCODES = [
    "iamarobot",
    "its10oclock",
    "boblebricoleur",
    "qgisprolicense",
    "givemesomecheese",
    "lookattheflickofqgis",
    "spaceandtime",
    "eagleoftheroad",
    "wizz",
    "vAIsectomy",
    "jeanclaude",
    "galette-saucisse",
    "3crocodiles",
]

# image modes that can be written as PNG, other modes (e.g. CMYK) must be converted.
PNG_COMPATIBLE_IMAGE_MODES = ("1", "L", "LA", "I;16", "P", "RGB", "RGBA")


def get_uv_version() -> str:
    v = "unknown"
    pyproject_toml_file = Path(__file__).parent.parent / "pyproject.toml"

    if pyproject_toml_file.exists() and pyproject_toml_file.is_file():
        data = toml.load(pyproject_toml_file)

        if "project" in data and "version" in data["project"]:
            v = data["project"]["version"]

    return v


def resize_image(image_data: str, max_size: int) -> str:
    """
    Shrinks a base64 encoded image to fit in a max_size square.

    :param image_data: base64 encoded image.
    :param max_size: max width and height of the resized image, in pixels.
    :return: base64 encoded PNG image.
    :raises ValueError: if the image can not be decoded or is too large.
    """
    try:
        image = Image.open(BytesIO(base64.b64decode(image_data, validate=True)))

        # image data is lazily decoded: errors may also be raised from here on.
        image.thumbnail((max_size, max_size), Image.Resampling.LANCZOS)
        if image.mode not in PNG_COMPATIBLE_IMAGE_MODES:
            image = image.convert("RGBA" if image.has_transparency_data else "RGB")

        output = BytesIO()
        image.save(output, format="PNG")
    except Exception as e:
        raise ValueError(f"Invalid or oversized image data: {e}") from e

    return base64.b64encode(output.getvalue()).decode("utf-8")
