"""Bag menu section order. ITEMS is 0 and POKE BALLS is 2."""

from pkbt.assert_log import duplicate_failed_screenshot
from pkbt.console import for_console
from pkbt.session.instances import InstanceSlot, slot_dir
from pkbt.image.image_processing import pixel_hex
from pkbt.image.tesseract import capture_screenshot_and_read_text, read_text

BAG_MENU_SECTIONS = ("ITEMS", "KEY ITEMS", "POKE BALLS")
# The section header on a 240x160 frame, such as ITEMS or POKE BALLS.
BAG_MENU_SECTION_TEXT_BOX = (13, 11, 74, 21)
# "selected." on the description line while USE / GIVE / TOSS is open.
ITEM_OPTIONS_SELECTED_TEXT_BOX = (16, 136, 100, 148)
BAG_MENU_ITEM_CURSOR_HEX = "#636363"
# Cursor pixel, then the item-name box (left, top, right, bottom). Row 0 is the top.
_BAG_MENU_ITEM_ROWS = (
    ((90, 20), (97, 13, 199, 21)),
    ((90, 36), (97, 29, 199, 37)),
    ((90, 52), (97, 45, 199, 53)),
    ((90, 68), (97, 61, 199, 69)),
    ((90, 84), (97, 77, 199, 85)),
    ((90, 100), (97, 93, 199, 101)),
)

def bag_menu_item_cursor(index: int) -> tuple[int, int]:
    """Cursor pixel for a bag item row. Row 0 is the top of the list."""
    if index < 0 or index >= len(_BAG_MENU_ITEM_ROWS):
        raise ValueError(f"Unknown bag menu item row {index}") from None
    return _BAG_MENU_ITEM_ROWS[index][0]

def bag_menu_section_index(section: str) -> int:
    """Index of a bag menu section. ITEMS is 0 and POKE BALLS is 2.

    KEY ITEMS is checked before ITEMS. BALLS matches the POKE BALLS section.
    """
    wanted = " ".join(section.split()).upper()
    if "KEY ITEMS" in wanted:
        return BAG_MENU_SECTIONS.index("KEY ITEMS")
    if "BALLS" in wanted:
        return BAG_MENU_SECTIONS.index("POKE BALLS")
    if "ITEMS" in wanted and "KEY" not in wanted:
        return BAG_MENU_SECTIONS.index("ITEMS")
    raise ValueError(f"Unknown bag menu section {section}") from None

def bag_menu_section_text_has(section: str, text: str) -> bool:
    """True when the bag header contains text.

    ITEMS, KEY ITEMS, and POKE BALLS are separate sections, so ITEMS does not
    match KEY ITEMS. BALLS matches POKE BALLS. Any other text is a substring.
    """
    header = " ".join(section.split()).upper()
    wanted = " ".join(text.split()).upper()
    if not wanted:
        return False
    try:
        wanted_index = bag_menu_section_index(wanted)
    except ValueError:
        return wanted in header
    try:
        return bag_menu_section_index(header) == wanted_index
    except ValueError:
        return False

def read_bag_menu_section(slot: InstanceSlot, timeout=2.0) -> str:
    """Return the bag menu section header, such as ITEMS or POKE BALLS.
    - Assumes the bag menu is open.

    A fresh screenshot is read from BAG_MENU_SECTION_TEXT_BOX.
    """
    raw = capture_screenshot_and_read_text(slot, BAG_MENU_SECTION_TEXT_BOX, timeout, white_glyphs=True)
    return " ".join(raw.split()).upper()

def assert_bag_menu_is_open(slot: InstanceSlot, timeout=2.0) -> None:
    """Raise if the bag section header is not ITEMS, KEY ITEMS, or BALLS.

    BALLS matches a header that contains that word, such as POKE BALLS.
    """
    section = read_bag_menu_section(slot, timeout)
    if not any(name in section for name in ("ITEMS", "KEY ITEMS", "BALLS")):
        duplicate_failed_screenshot(slot.idx, assert_bag_menu_is_open.__name__)
        raise Exception(f'Failed {assert_bag_menu_is_open.__name__}. Bag menu section is "{for_console(section)}" instead of "ITEMS", "KEY ITEMS", or "BALLS"')

def assert_bag_menu_section_text_has(slot: InstanceSlot, text: str, timeout=2.0) -> None:
    """Raise unless the bag menu is open and its section header contains text.

    ITEMS does not match KEY ITEMS. BALLS matches POKE BALLS.
    """
    assert_bag_menu_is_open(slot, timeout)
    section = read_bag_menu_section(slot, timeout)
    wanted = " ".join(text.split()).upper()
    if not bag_menu_section_text_has(section, wanted):
        duplicate_failed_screenshot(slot.idx, assert_bag_menu_section_text_has.__name__)
        raise Exception(f'Failed {assert_bag_menu_section_text_has.__name__}. Bag menu section is "{for_console(section)}" instead of expected "{for_console(wanted)}"')

def item_options_menu_is_open(slot: InstanceSlot, timeout=2.0) -> bool:
    """True when the item options menu is open.

    The description line then reads "selected." A fresh screenshot is read
    from ITEM_OPTIONS_SELECTED_TEXT_BOX.
    """
    raw = capture_screenshot_and_read_text(slot, ITEM_OPTIONS_SELECTED_TEXT_BOX, timeout)
    return "SELECTED" in "".join(raw.split()).upper()

def assert_item_options_menu_is_open(slot: InstanceSlot, timeout=2.0) -> None:
    """Raise if the item options menu is not open.
    """
    raw = capture_screenshot_and_read_text(slot, ITEM_OPTIONS_SELECTED_TEXT_BOX, timeout)
    if "SELECTED" not in "".join(raw.split()).upper():
        duplicate_failed_screenshot(slot.idx, assert_item_options_menu_is_open.__name__)
        raise Exception(f'Failed {assert_item_options_menu_is_open.__name__}. Description text is "{for_console(raw)}" instead of containing "selected."')

def bag_menu_selected_item_index(slot: InstanceSlot, timeout=2.0) -> int | None:
    """Return the bag item row the cursor is on, or None.

    Row 0 is the top of the list. The section header is read first to confirm
    the bag menu is open. The cursor pixels are then read from that same screenshot.
    """
    section = read_bag_menu_section(slot, timeout)
    try:
        bag_menu_section_index(section)
    except ValueError:
        return None
    path = slot_dir(slot.idx) / f"{slot.idx}.png"
    for index, ((x, y), _box) in enumerate(_BAG_MENU_ITEM_ROWS):
        if pixel_hex(path, x, y) == BAG_MENU_ITEM_CURSOR_HEX:
            return index
    return None

def read_bag_menu_item_name(slot: InstanceSlot, index: int, timeout=2.0) -> str:
    """Return the item name on a bag menu row. Row 0 is the top of the list.

    A fresh screenshot is read from that row's name box. An empty row reads as "".
    """
    if index < 0 or index >= len(_BAG_MENU_ITEM_ROWS):
        raise ValueError(f"Unknown bag menu item row {index}") from None
    _cursor, box = _BAG_MENU_ITEM_ROWS[index]
    raw = capture_screenshot_and_read_text(slot, box, timeout)
    return " ".join(raw.split()).upper()

def read_bag_menu_selected_item_name(slot: InstanceSlot, timeout=2.0) -> str | None:
    """Return the item name on the cursor row, or None when the cursor is not found.

    The cursor row is found first. The name is then read from that same screenshot.
    """
    index = bag_menu_selected_item_index(slot, timeout)
    if index is None:
        return None
    _cursor, box = _BAG_MENU_ITEM_ROWS[index]
    path = slot_dir(slot.idx) / f"{slot.idx}.png"
    raw = read_text(path, box)
    return " ".join(raw.split()).upper()

def assert_bag_menu_selection_advanced(slot: InstanceSlot, previous_index: int, previous_name: str, timeout=2.0) -> None:
    """Raise unless DOWN moved the cursor down a row or changed the item name.

    A long list keeps the cursor on the same row and changes the name instead.
    """
    index = bag_menu_selected_item_index(slot, timeout)
    name = None
    if index is not None:
        _cursor, box = _BAG_MENU_ITEM_ROWS[index]
        path = slot_dir(slot.idx) / f"{slot.idx}.png"
        name = " ".join(read_text(path, box).split()).upper()
    moved = index == previous_index + 1
    scrolled = index == previous_index and name != previous_name
    if moved or scrolled:
        return
    duplicate_failed_screenshot(slot.idx, assert_bag_menu_selection_advanced.__name__)
    raise Exception(f'Failed {assert_bag_menu_selection_advanced.__name__}. Selection stayed on row {index} "{for_console(name)}"')

# USE is 0 and CANCEL is 3. Up and down move between them. The list does not wrap.
ITEM_OPTIONS = ("USE", "GIVE", "TOSS", "CANCEL")
# Cursor pixel, then the option label box.
# The arrow's dark pixel is two rows above the measured point, and the label
# box starts two pixels left of the measured edge so GIVE is not read as BIVE.
_ITEM_OPTION_ROWS = (
    ((178, 99), (182, 93, 232, 101)),
    ((178, 115), (182, 109, 232, 117)),
    ((178, 131), (182, 125, 232, 133)),
    ((178, 147), (182, 141, 232, 149)),
)

def item_option_index(option: str) -> int:
    """Index of an item option. USE is 0 and CANCEL is 3."""
    wanted = " ".join(option.split()).upper()
    try:
        return ITEM_OPTIONS.index(wanted)
    except ValueError:
        raise ValueError(f"Unknown item option {option}") from None

def item_option_cursor(index: int) -> tuple[int, int]:
    """Cursor pixel for an item option row. USE is 0 and CANCEL is 3."""
    if index < 0 or index >= len(_ITEM_OPTION_ROWS):
        raise ValueError(f"Unknown item option row {index}") from None
    return _ITEM_OPTION_ROWS[index][0]

def assert_item_option_is_selected(slot: InstanceSlot, option: str, timeout=2.0) -> None:
    """Raise unless the item options menu is open and option is selected.

    USE, GIVE, TOSS, and CANCEL are the rows from top to bottom. The description
    line is read first. The cursor pixel for option is then read from that same screenshot.
    """
    wanted = " ".join(option.split()).upper()
    index = item_option_index(wanted)
    raw = capture_screenshot_and_read_text(slot, ITEM_OPTIONS_SELECTED_TEXT_BOX, timeout)
    if "SELECTED" not in "".join(raw.split()).upper():
        duplicate_failed_screenshot(slot.idx, assert_item_option_is_selected.__name__)
        raise Exception(f'Failed {assert_item_option_is_selected.__name__}. Description text is "{for_console(raw)}" instead of containing "selected."')
    path = slot_dir(slot.idx) / f"{slot.idx}.png"
    x, y = item_option_cursor(index)
    if pixel_hex(path, x, y) == BAG_MENU_ITEM_CURSOR_HEX:
        return
    selected = None
    for row, ((cx, cy), box) in enumerate(_ITEM_OPTION_ROWS):
        if pixel_hex(path, cx, cy) == BAG_MENU_ITEM_CURSOR_HEX:
            selected = " ".join(read_text(path, box).split()).upper() or ITEM_OPTIONS[row]
            break
    duplicate_failed_screenshot(slot.idx, assert_item_option_is_selected.__name__)
    raise Exception(f'Failed {assert_item_option_is_selected.__name__}. Selected option is "{for_console(selected)}" instead of expected "{for_console(wanted)}"')

def item_options_selected_index(slot: InstanceSlot, timeout=2.0) -> int | None:
    """Return the selected item option row, or None.

    USE is 0 and CANCEL is 3. The description line is read first to confirm
    the options menu is open. The cursor pixels are then read from that same screenshot.
    """
    if not item_options_menu_is_open(slot, timeout):
        return None
    path = slot_dir(slot.idx) / f"{slot.idx}.png"
    for index, ((x, y), _box) in enumerate(_ITEM_OPTION_ROWS):
        if pixel_hex(path, x, y) == BAG_MENU_ITEM_CURSOR_HEX:
            return index
    return None

def read_item_option_text(slot: InstanceSlot, index: int, timeout=2.0) -> str:
    """Return the label on an item option row. USE is 0 and CANCEL is 3.

    A fresh screenshot is read from that row's text box.
    """
    if index < 0 or index >= len(_ITEM_OPTION_ROWS):
        raise ValueError(f"Unknown item option row {index}") from None
    _cursor, box = _ITEM_OPTION_ROWS[index]
    raw = capture_screenshot_and_read_text(slot, box, timeout)
    return " ".join(raw.split()).upper()

def read_selected_item_option_text(slot: InstanceSlot, timeout=2.0) -> str | None:
    """Return the label of the selected item option, or None when the cursor is not found.

    The options menu is confirmed open first. The label is then read from that same screenshot.
    """
    index = item_options_selected_index(slot, timeout)
    if index is None:
        return None
    _cursor, box = _ITEM_OPTION_ROWS[index]
    path = slot_dir(slot.idx) / f"{slot.idx}.png"
    raw = read_text(path, box)
    return " ".join(raw.split()).upper()

def key_items_options_menu_is_open(slot: InstanceSlot, timeout=2.0) -> bool:
    """True when the key item options menu is open.

    The bag section is KEY ITEMS, and the description line reads "selected."
    The section header is read first. The description is then read from that same screenshot.
    """
    section = read_bag_menu_section(slot, timeout)
    if not bag_menu_section_text_has(section, "KEY ITEMS"):
        return False
    path = slot_dir(slot.idx) / f"{slot.idx}.png"
    raw = read_text(path, ITEM_OPTIONS_SELECTED_TEXT_BOX)
    return "SELECTED" in "".join(raw.split()).upper()

def assert_key_items_options_menu_is_open(slot: InstanceSlot, timeout=2.0) -> None:
    """Raise if the key item options menu is not open.

    The bag section must be KEY ITEMS, and the description line must contain "selected."
    """
    section = read_bag_menu_section(slot, timeout)
    path = slot_dir(slot.idx) / f"{slot.idx}.png"
    raw = read_text(path, ITEM_OPTIONS_SELECTED_TEXT_BOX)
    if bag_menu_section_text_has(section, "KEY ITEMS") and "SELECTED" in "".join(raw.split()).upper():
        return
    duplicate_failed_screenshot(slot.idx, assert_key_items_options_menu_is_open.__name__)
    raise Exception(f'Failed {assert_key_items_options_menu_is_open.__name__}. Bag menu section is "{for_console(section)}" and description text is "{for_console(raw)}"')

# USE is 0 and CANCEL is 2. Up and down move between them. The list does not wrap.
KEY_ITEM_OPTIONS = ("USE", "REGISTER", "CANCEL")
# Cursor pixel, then the option label box. The arrow body is two rows below its tip.
_KEY_ITEM_OPTION_ROWS = (
    ((178, 110), (182, 109, 232, 117)),
    ((178, 126), (182, 125, 232, 133)),
    ((178, 142), (182, 141, 232, 149)),
)

def key_item_option_index(option: str) -> int:
    """Index of a key item option. USE is 0 and CANCEL is 2."""
    wanted = " ".join(option.split()).upper()
    try:
        return KEY_ITEM_OPTIONS.index(wanted)
    except ValueError:
        raise ValueError(f"Unknown key item option {option}") from None

def key_item_option_cursor(index: int) -> tuple[int, int]:
    """Cursor pixel for a key item option row. USE is 0 and CANCEL is 2."""
    if index < 0 or index >= len(_KEY_ITEM_OPTION_ROWS):
        raise ValueError(f"Unknown key item option row {index}") from None
    return _KEY_ITEM_OPTION_ROWS[index][0]

def assert_key_item_option_is_selected(slot: InstanceSlot, option: str, timeout=2.0) -> None:
    """Raise unless the key item options menu is open and option is selected.

    USE, REGISTER, and CANCEL are the rows from top to bottom. The section
    header and description line are read first. The cursor pixel for option
    is then read from that same screenshot.
    """
    wanted = " ".join(option.split()).upper()
    index = key_item_option_index(wanted)
    section = read_bag_menu_section(slot, timeout)
    path = slot_dir(slot.idx) / f"{slot.idx}.png"
    raw = read_text(path, ITEM_OPTIONS_SELECTED_TEXT_BOX)
    if not bag_menu_section_text_has(section, "KEY ITEMS") or "SELECTED" not in "".join(raw.split()).upper():
        duplicate_failed_screenshot(slot.idx, assert_key_item_option_is_selected.__name__)
        raise Exception(f'Failed {assert_key_item_option_is_selected.__name__}. Bag menu section is "{for_console(section)}" and description text is "{for_console(raw)}"')
    x, y = key_item_option_cursor(index)
    if pixel_hex(path, x, y) == BAG_MENU_ITEM_CURSOR_HEX:
        return
    selected = None
    for row, ((cx, cy), box) in enumerate(_KEY_ITEM_OPTION_ROWS):
        if pixel_hex(path, cx, cy) == BAG_MENU_ITEM_CURSOR_HEX:
            selected = " ".join(read_text(path, box).split()).upper() or KEY_ITEM_OPTIONS[row]
            break
    duplicate_failed_screenshot(slot.idx, assert_key_item_option_is_selected.__name__)
    raise Exception(f'Failed {assert_key_item_option_is_selected.__name__}. Selected option is "{for_console(selected)}" instead of expected "{for_console(wanted)}"')

def key_items_options_selected_index(slot: InstanceSlot, timeout=2.0) -> int | None:
    """Return the selected key item option row, or None.

    USE is 0 and CANCEL is 2. The key item options menu is confirmed open first.
    The cursor pixels are then read from that same screenshot.
    """
    if not key_items_options_menu_is_open(slot, timeout):
        return None
    path = slot_dir(slot.idx) / f"{slot.idx}.png"
    for index, ((x, y), _box) in enumerate(_KEY_ITEM_OPTION_ROWS):
        if pixel_hex(path, x, y) == BAG_MENU_ITEM_CURSOR_HEX:
            return index
    return None

def read_key_item_option_text(slot: InstanceSlot, index: int, timeout=2.0) -> str:
    """Return the label on a key item option row. USE is 0 and CANCEL is 2.

    A fresh screenshot is read from that row's text box.
    """
    if index < 0 or index >= len(_KEY_ITEM_OPTION_ROWS):
        raise ValueError(f"Unknown key item option row {index}") from None
    _cursor, box = _KEY_ITEM_OPTION_ROWS[index]
    raw = capture_screenshot_and_read_text(slot, box, timeout)
    return " ".join(raw.split()).upper()

def read_selected_key_item_option_text(slot: InstanceSlot, timeout=2.0) -> str | None:
    """Return the label of the selected key item option, or None when the cursor is not found.

    The key item options menu is confirmed open first. The label is then read from that same screenshot.
    """
    index = key_items_options_selected_index(slot, timeout)
    if index is None:
        return None
    _cursor, box = _KEY_ITEM_OPTION_ROWS[index]
    path = slot_dir(slot.idx) / f"{slot.idx}.png"
    raw = read_text(path, box)
    return " ".join(raw.split()).upper()

def poke_balls_options_menu_is_open(slot: InstanceSlot, timeout=2.0) -> bool:
    """True when the overworld Poké Ball options menu is open.

    The bag section is POKE BALLS, the description line reads "selected.", and
    the top option is GIVE. The section header is read first. The description
    and top option are then read from that same screenshot.
    """
    section = read_bag_menu_section(slot, timeout)
    if not bag_menu_section_text_has(section, "POKE BALLS"):
        return False
    path = slot_dir(slot.idx) / f"{slot.idx}.png"
    raw = read_text(path, ITEM_OPTIONS_SELECTED_TEXT_BOX)
    if "SELECTED" not in "".join(raw.split()).upper():
        return False
    label = " ".join(read_text(path, _POKE_BALL_OPTION_ROWS[0][1]).split()).upper()
    return "GIVE" in label

def assert_poke_balls_options_menu_is_open(slot: InstanceSlot, timeout=2.0) -> None:
    """Raise if the overworld Poké Ball options menu is not open.

    The bag section must be POKE BALLS, the description line must contain
    "selected.", and the top option must be GIVE.
    """
    section = read_bag_menu_section(slot, timeout)
    path = slot_dir(slot.idx) / f"{slot.idx}.png"
    raw = read_text(path, ITEM_OPTIONS_SELECTED_TEXT_BOX)
    label = " ".join(read_text(path, _POKE_BALL_OPTION_ROWS[0][1]).split()).upper()
    if (
        bag_menu_section_text_has(section, "POKE BALLS")
        and "SELECTED" in "".join(raw.split()).upper()
        and "GIVE" in label
    ):
        return
    duplicate_failed_screenshot(slot.idx, assert_poke_balls_options_menu_is_open.__name__)
    raise Exception(f'Failed {assert_poke_balls_options_menu_is_open.__name__}. Bag menu section is "{for_console(section)}", description text is "{for_console(raw)}", and top option is "{for_console(label)}"')

# GIVE is 0 and CANCEL is 2. Up and down move between them. The list does not wrap.
POKE_BALL_OPTIONS = ("GIVE", "TOSS", "CANCEL")
# Cursor pixel, then the option label box. The arrow body is two rows below its tip.
_POKE_BALL_OPTION_ROWS = (
    ((178, 110), (182, 109, 232, 117)),
    ((178, 126), (182, 125, 232, 133)),
    ((178, 142), (182, 141, 232, 149)),
)

def poke_ball_option_index(option: str) -> int:
    """Index of a Poké Ball option. GIVE is 0 and CANCEL is 2."""
    wanted = " ".join(option.split()).upper()
    try:
        return POKE_BALL_OPTIONS.index(wanted)
    except ValueError:
        raise ValueError(f"Unknown Poké Ball option {option}") from None

def poke_ball_option_cursor(index: int) -> tuple[int, int]:
    """Cursor pixel for a Poké Ball option row. GIVE is 0 and CANCEL is 2."""
    if index < 0 or index >= len(_POKE_BALL_OPTION_ROWS):
        raise ValueError(f"Unknown Poké Ball option row {index}") from None
    return _POKE_BALL_OPTION_ROWS[index][0]

def assert_poke_ball_option_is_selected(slot: InstanceSlot, option: str, timeout=2.0) -> None:
    """Raise unless the overworld Poké Ball options menu is open and option is selected.

    GIVE, TOSS, and CANCEL are the rows from top to bottom. The section
    header, description line, and top option are read first. The cursor pixel
    for option is then read from that same screenshot.
    """
    wanted = " ".join(option.split()).upper()
    index = poke_ball_option_index(wanted)
    section = read_bag_menu_section(slot, timeout)
    path = slot_dir(slot.idx) / f"{slot.idx}.png"
    raw = read_text(path, ITEM_OPTIONS_SELECTED_TEXT_BOX)
    label = " ".join(read_text(path, _POKE_BALL_OPTION_ROWS[0][1]).split()).upper()
    if (
        not bag_menu_section_text_has(section, "POKE BALLS")
        or "SELECTED" not in "".join(raw.split()).upper()
        or "GIVE" not in label
    ):
        duplicate_failed_screenshot(slot.idx, assert_poke_ball_option_is_selected.__name__)
        raise Exception(f'Failed {assert_poke_ball_option_is_selected.__name__}. Bag menu section is "{for_console(section)}", description text is "{for_console(raw)}", and top option is "{for_console(label)}"')
    x, y = poke_ball_option_cursor(index)
    if pixel_hex(path, x, y) == BAG_MENU_ITEM_CURSOR_HEX:
        return
    selected = None
    for row, ((cx, cy), box) in enumerate(_POKE_BALL_OPTION_ROWS):
        if pixel_hex(path, cx, cy) == BAG_MENU_ITEM_CURSOR_HEX:
            selected = " ".join(read_text(path, box).split()).upper() or POKE_BALL_OPTIONS[row]
            break
    duplicate_failed_screenshot(slot.idx, assert_poke_ball_option_is_selected.__name__)
    raise Exception(f'Failed {assert_poke_ball_option_is_selected.__name__}. Selected option is "{for_console(selected)}" instead of expected "{for_console(wanted)}"')

def poke_balls_options_selected_index(slot: InstanceSlot, timeout=2.0) -> int | None:
    """Return the selected Poké Ball option row, or None.

    GIVE is 0 and CANCEL is 2. The Poké Ball options menu is confirmed open first.
    The cursor pixels are then read from that same screenshot.
    """
    if not poke_balls_options_menu_is_open(slot, timeout):
        return None
    path = slot_dir(slot.idx) / f"{slot.idx}.png"
    for index, ((x, y), _box) in enumerate(_POKE_BALL_OPTION_ROWS):
        if pixel_hex(path, x, y) == BAG_MENU_ITEM_CURSOR_HEX:
            return index
    return None

def read_poke_ball_option_text(slot: InstanceSlot, index: int, timeout=2.0) -> str:
    """Return the label on a Poké Ball option row. GIVE is 0 and CANCEL is 2.

    A fresh screenshot is read from that row's text box.
    """
    if index < 0 or index >= len(_POKE_BALL_OPTION_ROWS):
        raise ValueError(f"Unknown Poké Ball option row {index}") from None
    _cursor, box = _POKE_BALL_OPTION_ROWS[index]
    raw = capture_screenshot_and_read_text(slot, box, timeout)
    return " ".join(raw.split()).upper()

def read_selected_poke_ball_option_text(slot: InstanceSlot, timeout=2.0) -> str | None:
    """Return the label of the selected Poké Ball option, or None when the cursor is not found.

    The Poké Ball options menu is confirmed open first. The label is then read from that same screenshot.
    """
    index = poke_balls_options_selected_index(slot, timeout)
    if index is None:
        return None
    _cursor, box = _POKE_BALL_OPTION_ROWS[index]
    path = slot_dir(slot.idx) / f"{slot.idx}.png"
    raw = read_text(path, box)
    return " ".join(raw.split()).upper()

# USE is 0 and CANCEL is 1. Up and down move between them. The list does not wrap.
BATTLE_POKE_BALL_OPTIONS = ("USE", "CANCEL")
# Cursor pixel, then the option label box. USE sits where overworld TOSS does.
_BATTLE_POKE_BALL_OPTION_ROWS = (
    ((178, 126), (182, 125, 232, 133)),
    ((178, 142), (182, 141, 232, 149)),
)

def battle_poke_balls_options_menu_is_open(slot: InstanceSlot, timeout=2.0) -> bool:
    """True when the battle Poké Ball options menu is open.

    The bag section is POKE BALLS, the description line reads "selected.", and
    the top option is USE. The section header is read first. The description
    and top option are then read from that same screenshot.
    """
    section = read_bag_menu_section(slot, timeout)
    if not bag_menu_section_text_has(section, "POKE BALLS"):
        return False
    path = slot_dir(slot.idx) / f"{slot.idx}.png"
    raw = read_text(path, ITEM_OPTIONS_SELECTED_TEXT_BOX)
    if "SELECTED" not in "".join(raw.split()).upper():
        return False
    label = " ".join(read_text(path, _BATTLE_POKE_BALL_OPTION_ROWS[0][1]).split()).upper()
    return "USE" in label

def assert_battle_poke_balls_options_menu_is_open(slot: InstanceSlot, timeout=2.0) -> None:
    """Raise if the battle Poké Ball options menu is not open.

    The bag section must be POKE BALLS, the description line must contain
    "selected.", and the top option must be USE.
    """
    section = read_bag_menu_section(slot, timeout)
    path = slot_dir(slot.idx) / f"{slot.idx}.png"
    raw = read_text(path, ITEM_OPTIONS_SELECTED_TEXT_BOX)
    label = " ".join(read_text(path, _BATTLE_POKE_BALL_OPTION_ROWS[0][1]).split()).upper()
    if (
        bag_menu_section_text_has(section, "POKE BALLS")
        and "SELECTED" in "".join(raw.split()).upper()
        and "USE" in label
    ):
        return
    duplicate_failed_screenshot(slot.idx, assert_battle_poke_balls_options_menu_is_open.__name__)
    raise Exception(f'Failed {assert_battle_poke_balls_options_menu_is_open.__name__}. Bag menu section is "{for_console(section)}", description text is "{for_console(raw)}", and top option is "{for_console(label)}"')

def assert_battle_poke_balls_options_menu_is_not_open(slot: InstanceSlot, timeout=2.0) -> None:
    """Raise if the battle Poké Ball options menu is open.

    The menu is open when the bag section is POKE BALLS, the description line
    contains "selected.", and the top option is USE.
    """
    if not battle_poke_balls_options_menu_is_open(slot, timeout):
        return
    duplicate_failed_screenshot(slot.idx, assert_battle_poke_balls_options_menu_is_not_open.__name__)
    raise Exception(f'Failed {assert_battle_poke_balls_options_menu_is_not_open.__name__}. The battle Poké Ball options menu is open')

def battle_poke_ball_option_index(option: str) -> int:
    """Index of a battle Poké Ball option. USE is 0 and CANCEL is 1."""
    wanted = " ".join(option.split()).upper()
    try:
        return BATTLE_POKE_BALL_OPTIONS.index(wanted)
    except ValueError:
        raise ValueError(f"Unknown battle Poké Ball option {option}") from None

def battle_poke_ball_option_cursor(index: int) -> tuple[int, int]:
    """Cursor pixel for a battle Poké Ball option row. USE is 0 and CANCEL is 1."""
    if index < 0 or index >= len(_BATTLE_POKE_BALL_OPTION_ROWS):
        raise ValueError(f"Unknown battle Poké Ball option row {index}") from None
    return _BATTLE_POKE_BALL_OPTION_ROWS[index][0]

def assert_battle_poke_ball_option_is_selected(slot: InstanceSlot, option: str, timeout=2.0) -> None:
    """Raise unless the battle Poké Ball options menu is open and option is selected.

    USE and CANCEL are the rows from top to bottom. The section header,
    description line, and top option are read first. The cursor pixel for
    option is then read from that same screenshot.
    """
    wanted = " ".join(option.split()).upper()
    index = battle_poke_ball_option_index(wanted)
    section = read_bag_menu_section(slot, timeout)
    path = slot_dir(slot.idx) / f"{slot.idx}.png"
    raw = read_text(path, ITEM_OPTIONS_SELECTED_TEXT_BOX)
    label = " ".join(read_text(path, _BATTLE_POKE_BALL_OPTION_ROWS[0][1]).split()).upper()
    if (
        not bag_menu_section_text_has(section, "POKE BALLS")
        or "SELECTED" not in "".join(raw.split()).upper()
        or "USE" not in label
    ):
        duplicate_failed_screenshot(slot.idx, assert_battle_poke_ball_option_is_selected.__name__)
        raise Exception(f'Failed {assert_battle_poke_ball_option_is_selected.__name__}. Bag menu section is "{for_console(section)}", description text is "{for_console(raw)}", and top option is "{for_console(label)}"')
    x, y = battle_poke_ball_option_cursor(index)
    if pixel_hex(path, x, y) == BAG_MENU_ITEM_CURSOR_HEX:
        return
    selected = None
    for row, ((cx, cy), box) in enumerate(_BATTLE_POKE_BALL_OPTION_ROWS):
        if pixel_hex(path, cx, cy) == BAG_MENU_ITEM_CURSOR_HEX:
            selected = " ".join(read_text(path, box).split()).upper() or BATTLE_POKE_BALL_OPTIONS[row]
            break
    duplicate_failed_screenshot(slot.idx, assert_battle_poke_ball_option_is_selected.__name__)
    raise Exception(f'Failed {assert_battle_poke_ball_option_is_selected.__name__}. Selected option is "{for_console(selected)}" instead of expected "{for_console(wanted)}"')

def battle_poke_balls_options_selected_index(slot: InstanceSlot, timeout=2.0) -> int | None:
    """Return the selected battle Poké Ball option row, or None.

    USE is 0 and CANCEL is 1. The battle Poké Ball options menu is confirmed
    open first. The cursor pixels are then read from that same screenshot.
    """
    if not battle_poke_balls_options_menu_is_open(slot, timeout):
        return None
    path = slot_dir(slot.idx) / f"{slot.idx}.png"
    for index, ((x, y), _box) in enumerate(_BATTLE_POKE_BALL_OPTION_ROWS):
        if pixel_hex(path, x, y) == BAG_MENU_ITEM_CURSOR_HEX:
            return index
    return None

def read_battle_poke_ball_option_text(slot: InstanceSlot, index: int, timeout=2.0) -> str:
    """Return the label on a battle Poké Ball option row. USE is 0 and CANCEL is 1.

    A fresh screenshot is read from that row's text box.
    """
    if index < 0 or index >= len(_BATTLE_POKE_BALL_OPTION_ROWS):
        raise ValueError(f"Unknown battle Poké Ball option row {index}") from None
    _cursor, box = _BATTLE_POKE_BALL_OPTION_ROWS[index]
    raw = capture_screenshot_and_read_text(slot, box, timeout)
    return " ".join(raw.split()).upper()

def read_selected_battle_poke_ball_option_text(slot: InstanceSlot, timeout=2.0) -> str | None:
    """Return the label of the selected battle Poké Ball option, or None when the cursor is not found.

    The battle Poké Ball options menu is confirmed open first. The label is then
    read from that same screenshot.
    """
    index = battle_poke_balls_options_selected_index(slot, timeout)
    if index is None:
        return None
    _cursor, box = _BATTLE_POKE_BALL_OPTION_ROWS[index]
    path = slot_dir(slot.idx) / f"{slot.idx}.png"
    raw = read_text(path, box)
    return " ".join(raw.split()).upper()