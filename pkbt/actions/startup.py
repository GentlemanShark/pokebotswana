"""Reset the game and reach the overworld."""

import random
import time

from pkbt.input.key_event import KeyEvent
from pkbt.input.key_event_type import KeyEventType
from pkbt.input.key_type import KeyType
from pkbt.screen.title import assert_on_continue_screen
from pkbt.session.instances import InstanceSlot

def reset_game(slot: InstanceSlot):
    """Reset the game in the given slot.
    """
    slot.orch.client.reset_game()

def reset_game_and_proceed_to_continue_screen(slot: InstanceSlot):
    """Reset the game in the given slot and proceed to the continue screen.
    """
    slot.abort_if_frozen()
    # The seed is the time from reset until the A press leaves PRESS START.
    # That press can hit 1024 seeds, one per frame for about 17s of game
    # time. The spread below is that long at roughly 10x fast-forward.
    # PRESS START restarts the intro after about 45s of game time.
    reset_game(slot)
    time.sleep(random.uniform(0.7, 2.5))
    # Progress through enough of the startup sequence to reach the recap
    for _ in range(3):
        slot.orch.client.execute_event(KeyEvent(KeyEventType.PUSH, KeyType.A))
        time.sleep(0.7)
    time.sleep(1)
    assert_on_continue_screen(slot)

def start_game_and_proceed_to_overworld(slot: InstanceSlot):
    """Start the game and proceed to the overworld.
    - Resets the game
    - Proceeds to the continue screen
    - Presses A to start the game
    - Presses B twice to proceed to the overworld, skipping the recap
    """
    slot.abort_if_frozen()
    reset_game_and_proceed_to_continue_screen(slot)
    slot.orch.client.execute_event(KeyEvent(KeyEventType.PUSH, KeyType.A))
    time.sleep(0.7)
    for _ in range(2):
        slot.orch.client.execute_event(KeyEvent(KeyEventType.PUSH, KeyType.B))
        time.sleep(0.7)
