"""Start menu row order. POKEDEX is 0 and EXIT is 6."""

from pkbt.assert_log import duplicate_failed_screenshot
from pkbt.console import for_console
from pkbt.session.instances import InstanceSlot, slot_dir
from pkbt.image.image_processing import pixel_hex
from pkbt.image.tesseract import capture_screenshot_and_read_text

START_MENU_ITEMS = ("POKEDEX", "POKEMON", "BAG", "PLAYER", "SAVE", "OPTION", "EXIT")
# The EXIT label on a 240x160 frame.
START_MENU_EXIT_TEXT_BOX = (183, 100, 208, 110)
START_MENU_CURSOR_HEX = "#636363"
_START_MENU_CURSORS = (
    (177, 18),
    (177, 33),
    (177, 48),
    (177, 63),
    (177, 78),
    (177, 93),
    (177, 108),
)

def start_menu_item_index(item: str) -> int:
    """Index of a start menu row. POKEDEX is 0 and EXIT is 6."""
    wanted = item.strip().upper()
    try:
        return START_MENU_ITEMS.index(wanted)
    except ValueError:
        raise ValueError(f"Unknown start menu item {item}") from None

def _read_start_menu_exit(slot: InstanceSlot, timeout=2.0) -> str:
    """Return the text in the start menu's EXIT label."""
    return capture_screenshot_and_read_text(slot, START_MENU_EXIT_TEXT_BOX, timeout)

def start_menu_is_open(slot: InstanceSlot, timeout=2.0) -> bool:
    """True when the start menu's EXIT label reads EXIT.

    A fresh screenshot is read from START_MENU_EXIT_TEXT_BOX. Spaces are
    removed before the match.
    """
    raw = _read_start_menu_exit(slot, timeout)
    return "EXIT" in "".join(raw.split()).upper()

def assert_start_menu_is_open(slot: InstanceSlot, timeout=2.0) -> None:
    """Raise if the start menu's EXIT label is not showing.
    """
    raw = _read_start_menu_exit(slot, timeout)
    if "EXIT" not in "".join(raw.split()).upper():
        duplicate_failed_screenshot(slot.idx, assert_start_menu_is_open.__name__)
        raise Exception(f'Failed {assert_start_menu_is_open.__name__}. EXIT text is "{for_console(raw)}" instead of "EXIT"')

def start_menu_selected_item(slot: InstanceSlot, timeout=2.0) -> tuple[str, int] | None:
    """Return the selected start menu row and its index, or None.

    POKEDEX is 0 and EXIT is 6. The EXIT label is read first to valildate the start menu is open. The cursor
    pixels are then read from that same screenshot.
    """
    if not start_menu_is_open(slot, timeout):
        return None
    path = slot_dir(slot.idx) / f"{slot.idx}.png"
    for index, (x, y) in enumerate(_START_MENU_CURSORS):
        if pixel_hex(path, x, y) == START_MENU_CURSOR_HEX:
            return START_MENU_ITEMS[index], index
    return None

def start_menu_item_cursor(index: int) -> tuple[int, int]:
    """Cursor pixel for a start menu row. POKEDEX is 0 and EXIT is 6."""
    return _START_MENU_CURSORS[index]
