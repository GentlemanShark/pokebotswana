"""Move the encounter command cursor and the fight cursor."""

from pkbt.actions.input import press_wait_until
from pkbt.input.key_type import KeyType
from pkbt.screen.encounter import ENCOUNTER_MENU_OPTIONS, assert_encounter_menu_option_is_selected, assert_fight_menu_cursor_is_at, encounter_menu_option_grid, encounter_menu_option_index, encounter_menu_selected_option, fight_menu_move_index, fight_menu_selected_index, fight_menu_slot_grid
from pkbt.session.instances import InstanceSlot

def move_encounter_menu_cursor_to(slot: InstanceSlot, option: str):
    """Move the encounter command cursor onto option.

    Setup conditions:
    - The encounter command menu is open

    Options are FIGHT, BAG, POKEMON, and RUN in a 2x2 grid.
    Left, right, up, and down move between them. The menu does not wrap.
    """
    slot.abort_if_frozen()
    target_index = encounter_menu_option_index(option)
    current = encounter_menu_selected_option(slot)
    if current is None:
        raise Exception(f"[{slot.idx}] Encounter menu cursor was not found")
    current_index = encounter_menu_option_index(current)
    if current_index == target_index:
        return
    col, row = encounter_menu_option_grid(current_index)
    target_col, target_row = encounter_menu_option_grid(target_index)
    by_grid = {encounter_menu_option_grid(i): name for i, name in enumerate(ENCOUNTER_MENU_OPTIONS)}
    while col != target_col:
        step = 1 if target_col > col else -1
        col += step
        key = KeyType.RIGHT if step > 0 else KeyType.LEFT
        name = by_grid[(col, row)]
        press_wait_until(
            slot,
            key,
            0.8,
            lambda name=name: assert_encounter_menu_option_is_selected(slot, name),
        )
    while row != target_row:
        step = 1 if target_row > row else -1
        row += step
        key = KeyType.DOWN if step > 0 else KeyType.UP
        name = by_grid[(col, row)]
        press_wait_until(
            slot,
            key,
            0.8,
            lambda name=name: assert_encounter_menu_option_is_selected(slot, name),
        )

def move_fight_cursor_to(slot: InstanceSlot, move: str):
    """Move the fight menu cursor onto the slot named move.

    Setup conditions:
    - The fight move menu is open

    The four moves are in a 2x2 grid. Left, right, up, and down move between
    them. The menu does not wrap. The move name is matched against the labels
    on screen, including close OCR reads.
    """
    slot.abort_if_frozen()
    target_index = fight_menu_move_index(slot, move)
    current_index = fight_menu_selected_index(slot)
    if current_index is None:
        raise Exception(f"[{slot.idx}] Fight menu cursor was not found")
    if current_index == target_index:
        return
    col, row = fight_menu_slot_grid(current_index)
    target_col, target_row = fight_menu_slot_grid(target_index)
    by_grid = {fight_menu_slot_grid(i): i for i in range(4)}
    while col != target_col:
        step = 1 if target_col > col else -1
        col += step
        key = KeyType.RIGHT if step > 0 else KeyType.LEFT
        index = by_grid[(col, row)]
        press_wait_until(
            slot,
            key,
            0.3,
            lambda index=index: assert_fight_menu_cursor_is_at(slot, index),
        )
    while row != target_row:
        step = 1 if target_row > row else -1
        row += step
        key = KeyType.DOWN if step > 0 else KeyType.UP
        index = by_grid[(col, row)]
        press_wait_until(
            slot,
            key,
            0.3,
            lambda index=index: assert_fight_menu_cursor_is_at(slot, index),
        )
