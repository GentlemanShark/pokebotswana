"""The GBA buttons, in the order the mGBA socket server expects."""

from enum import Enum

class KeyType(Enum):
    A = 1
    B = 2
    SELECT = 3
    START = 4
    RIGHT = 5
    LEFT = 6
    UP = 7
    DOWN = 8
    R = 9
    L = 10

# Ensure order of keys matches that specified in server code
KEY_TYPES = [
    KeyType.A,
    KeyType.B,
    KeyType.SELECT,
    KeyType.START,
    KeyType.RIGHT,
    KeyType.LEFT,
    KeyType.UP,
    KeyType.DOWN,
    KeyType.R,
    KeyType.L
]