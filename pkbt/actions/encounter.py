"""Fight, catch, and run from a wild encounter."""

import time

from pkbt.actions.input import press_wait_until, retry
from pkbt.actions.menus.bag_menu import move_bag_menu_cursor_to_item, move_bag_menu_to_section
from pkbt.actions.menus.encounter_menu import move_encounter_menu_cursor_to, move_fight_cursor_to
from pkbt.screen.encounter import (
    assert_in_fight_menu,
    assert_encounter_is_prompting_player,
    assert_poke_ball_succeeded,
    assert_on_encounter_catch_nickname_prompt,
    assert_not_on_encounter_catch_nickname_prompt,
    assert_on_successfully_ran_away_dialogue,
    assert_not_on_successfully_ran_away_dialogue,
    assert_wild_pokemon_low_hp,
    assert_wild_pokemon_sleeping,
    wild_pokemon_status,
)
from pkbt.screen.menus.bag_menu import assert_bag_menu_is_open, assert_battle_poke_balls_options_menu_is_open, assert_battle_poke_balls_options_menu_is_not_open
from pkbt.input.key_type import KeyType
from pkbt.session.instances import InstanceSlot

def false_swipe_until_wild_pokemon_low_hp(slot: InstanceSlot):
    """Use False Swipe until the wild pokemon is in the low HP zone.
    Setup conditions:
    - In encounter screen at action-prompting menu
    """
    slot.abort_if_frozen()
    def _false_swipe():
        use_move(slot, "FALSE SWIPE")
        assert_wild_pokemon_low_hp(slot)
    retry(slot, _false_swipe, max_tries=10)

def spore_until_wild_pokemon_sleeping(slot: InstanceSlot):
    """Use Spore until the wild pokemon is sleeping.
    Setup conditions:
    - In encounter screen at action-prompting menu
    """
    slot.abort_if_frozen()
    def _spore():
        use_move(slot, "SPORE")
        assert_wild_pokemon_sleeping(slot)
    retry(slot, _spore, max_tries=10)

def use_move(slot: InstanceSlot, move: str):
    """Use the given move on the wild pokemon.
    Setup conditions:
    - In encounter screen at action-prompting menu
    - The move is in the move list
    """
    slot.abort_if_frozen()
    move_encounter_menu_cursor_to(slot, "FIGHT")
    press_wait_until(slot, KeyType.A, 0.7, lambda: assert_in_fight_menu(slot))
    move_fight_cursor_to(slot, move)
    press_wait_until(slot, KeyType.A, 4, lambda: assert_encounter_is_prompting_player(slot))

def run_away_from_encounter(slot: InstanceSlot):
    """Run away from the encounter.
    Setup conditions:
    - In encounter screen at action-prompting menu
    """
    slot.abort_if_frozen()
    move_encounter_menu_cursor_to(slot, "RUN")
    press_wait_until(slot, KeyType.A, 0.7, lambda: assert_on_successfully_ran_away_dialogue(slot))
    press_wait_until(slot, KeyType.B, 1, lambda: assert_not_on_successfully_ran_away_dialogue(slot))
    

def catch_pokemon(slot: InstanceSlot):
    """Catch pokemon from encounter screen.
    Setup conditions:
    - In encounter screen at action-prompting menu
    """
    slot.abort_if_frozen()
    def _throw_ultra_ball():
        if wild_pokemon_status(slot) != "SLP":
            spore_until_wild_pokemon_sleeping(slot)
        move_encounter_menu_cursor_to(slot, "BAG")
        press_wait_until(slot, KeyType.A, 1, lambda: assert_bag_menu_is_open(slot))
        move_bag_menu_to_section(slot, "POKE BALLS")
        move_bag_menu_cursor_to_item(slot, "ULTRA BALL")
        press_wait_until(slot, KeyType.A, 0.5, lambda: assert_battle_poke_balls_options_menu_is_open(slot))
        press_wait_until(slot, KeyType.A, 0.5, lambda: assert_battle_poke_balls_options_menu_is_not_open(slot))
        time.sleep(5)
        assert_poke_ball_succeeded(slot)
    retry(slot, _throw_ultra_ball, max_tries=None)
    press_wait_until(slot, KeyType.A, 0.5, lambda: assert_on_encounter_catch_nickname_prompt(slot))
    press_wait_until(slot, KeyType.B, 0.5, lambda: assert_not_on_encounter_catch_nickname_prompt(slot))

def progress_from_new_encounter_to_action_prompt(slot: InstanceSlot):
    """Progress from new encounter to action-prompting menu.
    Setup conditions:
    - In encounter screen at \"Wild X appeared!\"
    """
    slot.abort_if_frozen()
    press_wait_until(slot, KeyType.B, 1.2, lambda: assert_encounter_is_prompting_player(slot))