"""Read text from a GBA screenshot.

Uses the pkmngba_en training file with Tesseract's legacy engine. The file
belongs in resources/tesseract.
"""

import time

import pytesseract
from PIL import Image, ImageOps

from pkbt.config import TESSDATA_DIR, TESSERACT
from pkbt.session.instances import InstanceSlot, slot_dir

pytesseract.pytesseract.tesseract_cmd = TESSERACT
LANG = "pkmngba_en"
# Tesseract reads this font reliably once the crop is about this tall.
MIN_HEIGHT = 200


def capture_screenshot_and_read_text(slot: InstanceSlot, box: tuple[int, int, int, int], timeout=2.0, *, white_glyphs=False) -> str:
    """Capture a screenshot, read the text inside the given rectangle, and return it.

    white_glyphs is for white menu letters on a colored plate, such as the bag
    pocket name. The usual prep keeps that plate and the read comes back as junk.
    """
    filename = f"{slot.idx}.png"
    path = slot_dir(slot.idx) / filename
    try:
        path.unlink()
    except OSError:
        pass
    slot.orch.client.save_screenshot_to_file(filename)
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            return read_text(path, box, white_glyphs=white_glyphs)
        except (OSError, ValueError):
            time.sleep(0.05)
    raise TimeoutError(f"Screenshot {path.name} was not saved")

def read_text(source, box: tuple[int, int, int, int], *, white_glyphs=False) -> str:
    """Return the text inside box. source is an image or a path to one."""
    traineddata = TESSDATA_DIR / f"{LANG}.traineddata"
    if not traineddata.is_file():
        raise FileNotFoundError(
            f"Missing {traineddata}. The GBA English training file is pkmngba_en.traineddata."
        )
    opened_here = not isinstance(source, Image.Image)
    image = _open(source)
    try:
        prepared = _prepare_white_glyphs(image, box) if white_glyphs else _prepare(image, box)
    finally:
        if opened_here:
            image.close()
    config = f"--tessdata-dir {TESSDATA_DIR} --oem 0 --psm 6"
    return pytesseract.image_to_string(prepared, lang=LANG, config=config).strip()


def _open(source) -> Image.Image:
    if isinstance(source, Image.Image):
        return source
    return Image.open(source)


def _prepare(image: Image.Image, box: tuple[int, int, int, int]) -> Image.Image:
    image = image.convert("L").crop(box)
    image = ImageOps.autocontrast(image)
    scale = max(1.0, MIN_HEIGHT / image.height)
    if scale > 1:
        image = image.resize(
            (int(image.width * scale), int(image.height * scale)),
            Image.Resampling.BILINEAR,
        )
    return image


def _prepare_white_glyphs(image: Image.Image, box: tuple[int, int, int, int]) -> Image.Image:
    """Black-on-white image of the near-white letters in box.

    A colored plate and a gray drop shadow survive autocontrast, and bilinear
    upscale smears these glyphs. Keeping the white pixels and scaling by 8
    with nearest neighbor leaves the letter shapes. Scales of 18 through 20
    read the S in ITEMS as 5.
    """
    rgb = image.convert("RGB").crop(box)
    bands = rgb.split()
    red = _channel_levels(bands[0])
    green = _channel_levels(bands[1])
    blue = _channel_levels(bands[2])
    mask = Image.new("L", rgb.size)
    mask.putdata([
        255 if r > 240 and g > 240 and b > 240 else 0
        for r, g, b in zip(red, green, blue)
    ])
    access = mask.load()
    width, height = mask.size
    occupied = []
    if access is not None:
        occupied = [
            y for y in range(height)
            if any(access[x, y] for x in range(width))
        ]
    if occupied:
        mask = mask.crop((0, occupied[0], width, occupied[-1] + 1))
    mask = ImageOps.invert(mask)
    scale = 8
    return mask.resize((mask.width * scale, mask.height * scale), Image.Resampling.NEAREST)


def _channel_levels(band: Image.Image) -> list[int]:
    """Numeric samples for one band.

    getdata() is typed as a float or a color tuple, since it also serves
    multi-band images. An L image is numbers. Anything else is treated as black.
    """
    levels: list[int] = []
    for value in band.getdata():
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            levels.append(0)
            continue
        levels.append(int(value))
    return levels
