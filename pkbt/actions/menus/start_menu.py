"""Open the start menu, move its cursor, and save."""

from pkbt.actions.input import press_wait_until
from pkbt.input.key_type import KeyType
from pkbt.image.image_processing import assert_hex_at_position
from pkbt.screen.menus.start_menu import START_MENU_CURSOR_HEX, assert_start_menu_is_open, start_menu_item_cursor, start_menu_item_index, start_menu_selected_item
from pkbt.screen.overworld import assert_not_on_already_saved_file_dialogue, assert_on_already_saved_file_dialogue, assert_on_would_you_like_to_save_the_game_dialogue, assert_save_prompt_cursor_is_on_yes
from pkbt.session.instances import InstanceSlot

def open_start_menu(slot: InstanceSlot):
    """Open the start menu.

    Setup conditions:
    - Overworld view
    - Menu is closed
    - No dialogue window is open
    """
    press_wait_until(slot, KeyType.START, 0.5, lambda: assert_start_menu_is_open(slot))

def move_start_menu_cursor_to_item(slot: InstanceSlot, item: str):
    """Move the start menu cursor to item.

    Setup conditions:
    - The start menu is open
    """
    slot.abort_if_frozen()
    target_index = start_menu_item_index(item)
    selected = start_menu_selected_item(slot)
    if selected is None:
        raise Exception(f"[{slot.idx}] Start menu cursor was not found")
    _, current_index = selected
    if current_index == target_index:
        return
    key = KeyType.DOWN if target_index > current_index else KeyType.UP
    step = 1 if target_index > current_index else -1
    index = current_index
    while index != target_index:
        index += step
        cursor = start_menu_item_cursor(index)
        press_wait_until(
            slot,
            key,
            0.6,
            lambda cursor=cursor: assert_hex_at_position(slot, cursor, START_MENU_CURSOR_HEX),
        )

def save_game(slot: InstanceSlot):
    """Save the game.

    Setup conditions:
    - On overworld view
    - Menu is closed
    - No dialogue window is open
    """
    slot.abort_if_frozen()
    open_start_menu(slot)
    move_start_menu_cursor_to_item(slot, "SAVE")
    press_wait_until(slot, KeyType.A, 0.7, lambda: assert_on_would_you_like_to_save_the_game_dialogue(slot))
    assert_save_prompt_cursor_is_on_yes(slot)
    press_wait_until(slot, KeyType.A, 0.7, lambda: assert_on_already_saved_file_dialogue(slot))
    assert_save_prompt_cursor_is_on_yes(slot)
    press_wait_until(slot, KeyType.A, 3, lambda: assert_not_on_already_saved_file_dialogue(slot))
