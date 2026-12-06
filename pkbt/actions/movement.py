"""Walk back and forth until a wild encounter starts."""

import time

from pkbt.actions.input import retry
from pkbt.input.key_event import KeyEvent
from pkbt.input.key_event_type import KeyEventType
from pkbt.input.key_type import KeyType
from pkbt.screen.encounter import assert_encounter_dialogue_entered_wild_encounter
from pkbt.session.instances import InstanceSlot

def zigzag_until_wild_encounter_message(slot: InstanceSlot, hold_time_per_direciton: float, starting_direction: KeyType):
    """Walk back and forth until "Wild X appeared!" is showing. Returns the species.
    Setup conditions:
    - Encounter producing grass or water is on zigzag path
    """
    def zigzag():
        slot.abort_if_frozen()
        for _ in range(3):
            time.sleep(0.03)
            if starting_direction == KeyType.RIGHT:
                slot.orch.client.execute_event(KeyEvent(KeyEventType.HOLD, KeyType.RIGHT))
                time.sleep(hold_time_per_direciton)
                slot.orch.client.execute_event(KeyEvent(KeyEventType.RELEASE, KeyType.RIGHT))
                time.sleep(0.03)
                slot.orch.client.execute_event(KeyEvent(KeyEventType.HOLD, KeyType.LEFT))
                time.sleep(hold_time_per_direciton)
                slot.orch.client.execute_event(KeyEvent(KeyEventType.RELEASE, KeyType.LEFT))
                time.sleep(0.03)
            elif starting_direction == KeyType.LEFT:
                slot.orch.client.execute_event(KeyEvent(KeyEventType.HOLD, KeyType.LEFT))
                time.sleep(hold_time_per_direciton)
                slot.orch.client.execute_event(KeyEvent(KeyEventType.RELEASE, KeyType.LEFT))
                time.sleep(0.03)
                slot.orch.client.execute_event(KeyEvent(KeyEventType.HOLD, KeyType.RIGHT))
                time.sleep(hold_time_per_direciton)
                slot.orch.client.execute_event(KeyEvent(KeyEventType.RELEASE, KeyType.RIGHT))
                time.sleep(0.03)
            elif starting_direction == KeyType.UP:
                slot.orch.client.execute_event(KeyEvent(KeyEventType.HOLD, KeyType.UP))
                time.sleep(hold_time_per_direciton)
                slot.orch.client.execute_event(KeyEvent(KeyEventType.RELEASE, KeyType.UP))
                time.sleep(0.03)
                slot.orch.client.execute_event(KeyEvent(KeyEventType.HOLD, KeyType.DOWN))
                time.sleep(hold_time_per_direciton)
                slot.orch.client.execute_event(KeyEvent(KeyEventType.RELEASE, KeyType.DOWN))
                time.sleep(0.03)
            elif starting_direction == KeyType.DOWN:
                slot.orch.client.execute_event(KeyEvent(KeyEventType.HOLD, KeyType.DOWN))
                time.sleep(hold_time_per_direciton)
                slot.orch.client.execute_event(KeyEvent(KeyEventType.RELEASE, KeyType.DOWN))
                time.sleep(0.03)
                slot.orch.client.execute_event(KeyEvent(KeyEventType.HOLD, KeyType.UP))
                time.sleep(hold_time_per_direciton)
                slot.orch.client.execute_event(KeyEvent(KeyEventType.RELEASE, KeyType.UP))
                time.sleep(0.03)
        assert_encounter_dialogue_entered_wild_encounter(slot)
    retry(slot, zigzag, 0.1)
