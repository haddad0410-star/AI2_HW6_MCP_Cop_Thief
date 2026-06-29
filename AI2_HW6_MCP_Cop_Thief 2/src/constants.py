from enum import Enum


class AgentRole(str, Enum):
    COP = "cop"
    THIEF = "thief"


class ActionType(str, Enum):
    MOVE_UP = "up"
    MOVE_DOWN = "down"
    MOVE_LEFT = "left"
    MOVE_RIGHT = "right"
    STAY = "stay"
    PLACE_BARRIER = "barrier"


DIRECTIONS = {
    ActionType.MOVE_UP: (-1, 0),
    ActionType.MOVE_DOWN: (1, 0),
    ActionType.MOVE_LEFT: (0, -1),
    ActionType.MOVE_RIGHT: (0, 1),
    ActionType.STAY: (0, 0),
}

CONFIG_PATH = "config/config.json"
