"""Whether a button is pressed, held, or released."""

from enum import Enum

class KeyEventType(Enum):
    PUSH = 1
    HOLD = 2
    RELEASE = 3