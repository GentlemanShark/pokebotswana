"""Move through the bag and its item menus."""

import time

from pkbt.actions.input import press_wait_until
from pkbt.actions.menus.start_menu import move_start_menu_cursor_to_item, open_start_menu
from pkbt.input.key_event import KeyEvent
from pkbt.input.key_event_type import KeyEventType
from pkbt.input.key_type import KeyType
from pkbt.screen.menus.bag_menu import BAG_MENU_SECTIONS, BATTLE_POKE_BALL_OPTIONS, ITEM_OPTIONS, KEY_ITEM_OPTIONS, POKE_BALL_OPTIONS, assert_bag_menu_is_open, assert_bag_menu_section_text_has, assert_bag_menu_selection_advanced, assert_battle_poke_ball_option_is_selected, assert_item_option_is_selected, assert_key_item_option_is_selected, assert_poke_ball_option_is_selected, bag_menu_section_index, bag_menu_selected_item_index, battle_poke_ball_option_index, battle_poke_balls_options_selected_index, item_option_index, item_options_selected_index, key_item_option_index, key_items_options_selected_index, poke_ball_option_index, poke_balls_options_selected_index, read_bag_menu_item_name, read_bag_menu_section
from pkbt.session.instances import InstanceSlot

# Presses available to reach the top bag row, or CANCEL at the bottom.
# Increase if bag menu list is longer than 20 items (required).
BAG_MENU_CURSOR_MOVE_LIMIT = 20

def move_bag_menu_to_section(slot: InstanceSlot, section: str):
    """Move the bag menu to section.

    Setup conditions:
    - The bag menu is open

    Sections are ITEMS, KEY ITEMS, and POKE BALLS, from left to right.
    Left and right move between them. The menu does not wrap, so left on
    ITEMS and right on POKE BALLS are not pressed.
    """
    slot.abort_if_frozen()
    target_index = bag_menu_section_index(section)
    current = read_bag_menu_section(slot)
    try:
        current_index = bag_menu_section_index(current)
    except ValueError:
        raise Exception(f"[{slot.idx}] Bag menu section was not found") from None
    if current_index == target_index:
        return
    key = KeyType.RIGHT if target_index > current_index else KeyType.LEFT
    step = 1 if target_index > current_index else -1
    index = current_index
    while index != target_index:
        index += step
        name = BAG_MENU_SECTIONS[index]
        press_wait_until(
            slot,
            key,
            0.5,
            lambda name=name: assert_bag_menu_section_text_has(slot, name),
        )

def open_bag_menu_from_overworld(slot: InstanceSlot):
    """Open the bag menu from the overworld.

    Setup conditions:
    - Overworld view
    - Menu is closed
    - No dialogue window is open
    """
    slot.abort_if_frozen()
    open_start_menu(slot)
    move_start_menu_cursor_to_item(slot, "BAG")
    press_wait_until(slot, KeyType.A, 0.5, lambda: assert_bag_menu_is_open(slot))

def move_bag_menu_cursor_to_item(slot: InstanceSlot, item: str):
    """Move the bag cursor onto the item named item.

    Setup conditions:
    - The bag menu is open

    The cursor is sent to the top row first. The selected name is checked, then
    DOWN is pressed, until the name matches. A long list keeps the cursor in
    place and changes the name. The item named CANCEL is the end of the list,
    so reaching it without a match means the item is not in the bag.
    BAG_MENU_CURSOR_MOVE_LIMIT presses in either direction is enough to cross
    the list. More than that means the cursor is stuck.
    """
    slot.abort_if_frozen()
    wanted = " ".join(item.split()).upper()
    if bag_menu_selected_item_index(slot) != 0:
        for _ in range(BAG_MENU_CURSOR_MOVE_LIMIT):
            slot.orch.client.execute_event(KeyEvent(KeyEventType.PUSH, KeyType.UP))
            time.sleep(0.05)
        if bag_menu_selected_item_index(slot) != 0:
            raise Exception(f"[{slot.idx}] Bag menu cursor was not at the top after {BAG_MENU_CURSOR_MOVE_LIMIT} UP presses")
    downs = 0
    while True:
        index = bag_menu_selected_item_index(slot)
        if index is None:
            raise Exception(f"[{slot.idx}] Bag menu cursor was not found")
        name = read_bag_menu_item_name(slot, index)
        if name == wanted:
            return
        if name == "CANCEL":
            raise Exception(f'[{slot.idx}] Bag menu item "{wanted}" was not found')
        if downs >= BAG_MENU_CURSOR_MOVE_LIMIT:
            raise Exception(f"[{slot.idx}] Bag menu CANCEL was not found after {BAG_MENU_CURSOR_MOVE_LIMIT} DOWN presses")
        press_wait_until(
            slot,
            KeyType.DOWN,
            0.3,
            lambda index=index, name=name: assert_bag_menu_selection_advanced(slot, index, name),
        )
        downs += 1

def move_item_options_cursor_to(slot: InstanceSlot, option: str):
    """Move the item options cursor onto option.

    Setup conditions:
    - The item options menu is open

    Options are USE, GIVE, TOSS, and CANCEL, from top to bottom.
    Up and down move between them. The menu does not wrap, so up on USE
    and down on CANCEL are not pressed.
    """
    slot.abort_if_frozen()
    target_index = item_option_index(option)
    current_index = item_options_selected_index(slot)
    if current_index is None:
        raise Exception(f"[{slot.idx}] Item option cursor was not found")
    if current_index == target_index:
        return
    key = KeyType.DOWN if target_index > current_index else KeyType.UP
    step = 1 if target_index > current_index else -1
    index = current_index
    while index != target_index:
        index += step
        name = ITEM_OPTIONS[index]
        press_wait_until(
            slot,
            key,
            0.3,
            lambda name=name: assert_item_option_is_selected(slot, name),
        )

def move_key_items_options_cursor_to(slot: InstanceSlot, option: str):
    """Move the key item options cursor onto option.

    Setup conditions:
    - The key item options menu is open

    Options are USE, REGISTER, and CANCEL, from top to bottom.
    Up and down move between them. The menu does not wrap, so up on USE
    and down on CANCEL are not pressed.
    """
    slot.abort_if_frozen()
    target_index = key_item_option_index(option)
    current_index = key_items_options_selected_index(slot)
    if current_index is None:
        raise Exception(f"[{slot.idx}] Key item option cursor was not found")
    if current_index == target_index:
        return
    key = KeyType.DOWN if target_index > current_index else KeyType.UP
    step = 1 if target_index > current_index else -1
    index = current_index
    while index != target_index:
        index += step
        name = KEY_ITEM_OPTIONS[index]
        press_wait_until(
            slot,
            key,
            0.3,
            lambda name=name: assert_key_item_option_is_selected(slot, name),
        )

def move_poke_balls_options_cursor_to(slot: InstanceSlot, option: str):
    """Move the Poké Ball options cursor onto option.

    Setup conditions:
    - The Poké Ball options menu is open

    Options are GIVE, TOSS, and CANCEL, from top to bottom.
    Up and down move between them. The menu does not wrap, so up on GIVE
    and down on CANCEL are not pressed.
    """
    slot.abort_if_frozen()
    target_index = poke_ball_option_index(option)
    current_index = poke_balls_options_selected_index(slot)
    if current_index is None:
        raise Exception(f"[{slot.idx}] Poké Ball option cursor was not found")
    if current_index == target_index:
        return
    key = KeyType.DOWN if target_index > current_index else KeyType.UP
    step = 1 if target_index > current_index else -1
    index = current_index
    while index != target_index:
        index += step
        name = POKE_BALL_OPTIONS[index]
        press_wait_until(
            slot,
            key,
            0.3,
            lambda name=name: assert_poke_ball_option_is_selected(slot, name),
        )

def move_encounter_poke_balls_options_cursor_to(slot: InstanceSlot, option: str):
    """Move the encounter Poké Ball options cursor onto option.

    Setup conditions:
    - The encounter Poké Ball options menu is open

    Options are USE and CANCEL, from top to bottom.
    Up and down move between them. The menu does not wrap, so up on USE
    and down on CANCEL are not pressed.
    """
    slot.abort_if_frozen()
    target_index = battle_poke_ball_option_index(option)
    current_index = battle_poke_balls_options_selected_index(slot)
    if current_index is None:
        raise Exception(f"[{slot.idx}] Encounter Poké Ball option cursor was not found")
    if current_index == target_index:
        return
    key = KeyType.DOWN if target_index > current_index else KeyType.UP
    step = 1 if target_index > current_index else -1
    index = current_index
    while index != target_index:
        index += step
        name = BATTLE_POKE_BALL_OPTIONS[index]
        press_wait_until(
            slot,
            key,
            0.3,
            lambda name=name: assert_battle_poke_ball_option_is_selected(slot, name),
        )
