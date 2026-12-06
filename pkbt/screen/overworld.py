"""The overworld message window and the save prompt."""

import time

from pkbt.assert_log import duplicate_failed_screenshot
from pkbt.console import for_console
from pkbt.image.image_processing import get_pixel_hex
from pkbt.image.tesseract import capture_screenshot_and_read_text, read_text
from pkbt.session.instances import InstanceSlot, slot_dir

# Overworld message window. The white fill is 224x36, from (8, 118) through
# (231, 153). This crop stays inside the rounded frame.
OVERWORLD_DIALOGUE_BOX = (10, 121, 230, 151)
# Left edge of the arrow on YES in the save yes/no box.
SAVE_YES_CURSOR = (169, 80)
SAVE_YES_CURSOR_HEX = "#636363"


def read_overworld_dialogue(slot: InstanceSlot, timeout=2.0) -> str:
    """Save this slot's screenshot and read the overworld message window.

    The file is .session/<slot>/<slot>.png. Any PNG already there is removed first, and
    this waits until a readable image replaces it.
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
            return read_text(path, OVERWORLD_DIALOGUE_BOX)
        except (OSError, ValueError):
            time.sleep(0.05)
    raise TimeoutError(f"Screenshot {path.name} was not saved")

def assert_equals_dialogue_text(slot: InstanceSlot, text: str, timeout=2.0) -> None:
    """Raise if the dialogue text is not equal to the given text.
    """
    dialogue_text = read_overworld_dialogue(slot, timeout)
    if dialogue_text != text:
        duplicate_failed_screenshot(slot.idx, assert_equals_dialogue_text.__name__)
        raise Exception(f'Failed {assert_equals_dialogue_text.__name__}. Dialogue text is "{for_console(dialogue_text)}" instead of expected "{for_console(text)}"')

def assert_contains_dialogue_text(slot: InstanceSlot, text: str, timeout=2.0) -> None:
    """Raise if the dialogue text does not contain the given text.
    """
    dialogue_text = read_overworld_dialogue(slot, timeout)
    if text not in dialogue_text:
        duplicate_failed_screenshot(slot.idx, assert_contains_dialogue_text.__name__)
        raise Exception(f'Failed {assert_contains_dialogue_text.__name__}. Dialogue text is "{for_console(dialogue_text)}" instead of expected "{for_console(text)}"')

def is_on_would_you_like_to_save_the_game_dialogue(slot: InstanceSlot, timeout=2.0) -> bool:
    """True when the overworld dialogue is "Would you like to save the game?".

    Tesseract sometimes reads save/game as sove/eome.
    """
    compact, _raw = _read_compact_overworld_dialogue(slot, timeout)
    return _is_would_you_like_to_save(compact)

def assert_on_would_you_like_to_save_the_game_dialogue(slot: InstanceSlot, timeout=2.0) -> None:
    """Raise unless the overworld dialogue is "Would you like to save the game?".

    Tesseract sometimes reads save/game as sove/eome.
    """
    compact, raw = _read_compact_overworld_dialogue(slot, timeout)
    if _is_would_you_like_to_save(compact):
        return
    duplicate_failed_screenshot(slot.idx, assert_on_would_you_like_to_save_the_game_dialogue.__name__)
    raise Exception(
        f'Failed {assert_on_would_you_like_to_save_the_game_dialogue.__name__}. Dialogue text is '
        f'"{for_console(raw)}" instead of containing "Would you like to save the game?"'
    )

def is_on_already_saved_file_dialogue(slot: InstanceSlot, timeout=2.0) -> bool:
    """True when the overworld dialogue shows "There is already a saved file.".

    Tesseract sometimes reads already/saved as olreody/soved.
    """
    compact, _raw = _read_compact_overworld_dialogue(slot, timeout)
    return _is_already_saved_file(compact)

def assert_on_already_saved_file_dialogue(slot: InstanceSlot, timeout=2.0) -> None:
    """Raise unless the overworld dialogue shows "There is already a saved file.".

    Tesseract sometimes reads already/saved as olreody/soved.
    """
    compact, raw = _read_compact_overworld_dialogue(slot, timeout)
    if _is_already_saved_file(compact):
        return
    duplicate_failed_screenshot(slot.idx, assert_on_already_saved_file_dialogue.__name__)
    raise Exception(
        f'Failed {assert_on_already_saved_file_dialogue.__name__}. Dialogue text is '
        f'"{for_console(raw)}" instead of containing "There is already a saved file."'
    )

def assert_not_on_already_saved_file_dialogue(slot: InstanceSlot, timeout=2.0) -> None:
    """Raise if "There is already a saved file." is still showing."""
    if not is_on_already_saved_file_dialogue(slot, timeout):
        return
    duplicate_failed_screenshot(slot.idx, assert_not_on_already_saved_file_dialogue.__name__)
    raise Exception(
        f'Failed {assert_not_on_already_saved_file_dialogue.__name__}. '
        f'The "There is already a saved file." dialogue is showing'
    )

def assert_save_prompt_cursor_is_on_yes(slot: InstanceSlot, timeout=2.0) -> None:
    """Raise unless the save yes/no cursor is on YES.

    Pixel SAVE_YES_CURSOR is the left edge of that arrow, and it is
    SAVE_YES_CURSOR_HEX while YES is selected.
    """
    color = get_pixel_hex(slot, SAVE_YES_CURSOR, timeout)
    if color == SAVE_YES_CURSOR_HEX:
        return
    duplicate_failed_screenshot(slot.idx, assert_save_prompt_cursor_is_on_yes.__name__)
    raise Exception(
        f'Failed {assert_save_prompt_cursor_is_on_yes.__name__}. Pixel color at '
        f'{SAVE_YES_CURSOR} is {color} instead of {SAVE_YES_CURSOR_HEX}'
    )

def _read_compact_overworld_dialogue(slot: InstanceSlot, timeout=2.0) -> tuple[str, str]:
    raw = capture_screenshot_and_read_text(slot, OVERWORLD_DIALOGUE_BOX, timeout)
    return "".join(raw.split()).upper(), raw

def _is_would_you_like_to_save(compact: str) -> bool:
    return "WOULDYOU" in compact and ("SAVETHE" in compact or "SOVETHE" in compact)

def _is_already_saved_file(compact: str) -> bool:
    return (
        "THEREIS" in compact
        and "FILE" in compact
        and ("ALREADY" in compact or "OLREODY" in compact)
    )
