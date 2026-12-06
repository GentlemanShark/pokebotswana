"""Catch a shiny Skarmory in Sevault Canyon."""

from pkbt.actions.encounter import catch_pokemon, progress_from_new_encounter_to_action_prompt
from pkbt.actions.encounter import false_swipe_until_wild_pokemon_low_hp, run_away_from_encounter
from pkbt.actions.movement import zigzag_until_wild_encounter_message
from pkbt.actions.startup import start_game_and_proceed_to_overworld
from pkbt.actions.menus.start_menu import save_game
from pkbt.screen.encounter import wild_pokemon_name
from pkbt.screen.species import wild_is_shiny_of_species
from pkbt.config import MGBA_SDL, POKEMON_RED_ROM
from pkbt.audio import play_success
from pkbt.encounter_report import EncounterReport
from pkbt.session.instances import InstanceGroup, InstanceSlot
from pkbt.input.key_type import KeyType

# Tweak as needed
NUM_INSTANCES = 30

# Used to report wild encounter totals
report = EncounterReport(every=50)

def attempt(slot: InstanceSlot):
    """Main function for each bot instance per iteration"""

    # Logic per iteration
    
    start_game_and_proceed_to_overworld(slot)
    while True:
        zigzag_until_wild_encounter_message(slot, 0.5, KeyType.RIGHT)
        progress_from_new_encounter_to_action_prompt(slot)
        wild_pkmn_name = wild_pokemon_name(slot)
        report.seen(wild_pkmn_name)
        if wild_pkmn_name == "SKARMORY" and wild_is_shiny_of_species(slot, wild_pkmn_name):
            print(f"[{slot.idx}] Shiny {wild_pkmn_name} found after {report.total} encounters")
            false_swipe_until_wild_pokemon_low_hp(slot)
            catch_pokemon(slot)
            save_game(slot)
            play_success(blocking=True)
            group.kill()
            return
        else:
            run_away_from_encounter(slot)

# Putting it all together and running it
group = InstanceGroup(NUM_INSTANCES, POKEMON_RED_ROM, exe=MGBA_SDL)
group.start(fast_forward=True, minimize=False)
group.run(attempt)
