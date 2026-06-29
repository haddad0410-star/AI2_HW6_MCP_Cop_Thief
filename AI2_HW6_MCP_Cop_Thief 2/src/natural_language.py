from __future__ import annotations

import random

from src.constants import AgentRole
from src.models import Observation, Position

_COP_TEMPLATES = [
    "I am narrowing the search toward the {direction} corridor and may block an escape route.",
    "Scanning the {direction} quadrant — the suspect cannot hide forever.",
    "I have identified a potential hiding zone near row {row} and will intercept.",
    "Closing in from the {direction} side; barriers are being considered to cut off retreat.",
    "My radar suggests the thief is somewhere to the {direction}. Adjusting pursuit angle.",
    "I am deploying a barrier to seal the {direction} escape path.",
    "No sign of the target yet. Expanding search radius toward {direction}.",
    "I believe the thief has moved {direction}. Pivoting my approach accordingly.",
]

_THIEF_TEMPLATES = [
    "I think the cop is somewhere to the {direction}, so I will avoid that corridor.",
    "Staying mobile and unpredictable — the central path looks risky right now.",
    "I am slipping toward the {direction} edge to exploit any open lanes.",
    "The cop appears to be approaching from {direction}; executing a diversionary route.",
    "I will feint {direction} and then cut back — unpredictability is my best ally.",
    "Detecting pressure from {direction}; maintaining distance and scanning for exits.",
    "The {direction} flank looks open. Moving to maximise my escape options.",
    "I may head toward row {row} to throw off the pursuit.",
]

_DIRECTIONS = ["north", "south", "east", "west", "north-east", "north-west", "south-east", "south-west"]


def _relative_direction(own: Position, other: Position | None, rng: random.Random | None = None) -> str:
    r = rng or random.Random(hash(own.as_tuple()))
    if other is None:
        return r.choice(_DIRECTIONS)
    dr = other.row - own.row
    dc = other.col - own.col
    parts = []
    if dr < 0:
        parts.append("north")
    elif dr > 0:
        parts.append("south")
    if dc < 0:
        parts.append("west")
    elif dc > 0:
        parts.append("east")
    return "-".join(parts) if parts else r.choice(_DIRECTIONS)


def generate_cop_message(obs: Observation, rng: random.Random | None = None) -> str:
    r = rng or random.Random(42)
    direction = _relative_direction(obs.own_position, obs.opponent_position, r)
    row = obs.own_position.row
    template = r.choice(_COP_TEMPLATES)
    return template.format(direction=direction, row=row)


def generate_thief_message(obs: Observation, rng: random.Random | None = None) -> str:
    r = rng or random.Random(43)
    direction = _relative_direction(obs.own_position, obs.opponent_position, r)
    row = r.randint(0, obs.grid_rows - 1)
    template = r.choice(_THIEF_TEMPLATES)
    return template.format(direction=direction, row=row)


def parse_direction_words(text: str) -> list[str]:
    found = []
    for d in ["north", "south", "east", "west"]:
        if d in text.lower():
            found.append(d)
    return found


def extract_intent_keywords(text: str) -> list[str]:
    keywords = ["barrier", "block", "intercept", "avoid", "escape", "pursue", "closing", "retreat"]
    return [k for k in keywords if k in text.lower()]


def detect_deception_hint(text: str) -> bool:
    deception_words = ["feint", "diversionary", "throw off", "unpredictable", "mislead"]
    return any(w in text.lower() for w in deception_words)


def summarize_opponent_message(text: str) -> str:
    directions = parse_direction_words(text)
    intents = extract_intent_keywords(text)
    parts = []
    if directions:
        parts.append(f"mentions direction: {', '.join(directions)}")
    if intents:
        parts.append(f"intent keywords: {', '.join(intents)}")
    if detect_deception_hint(text):
        parts.append("possible deception detected")
    return "; ".join(parts) if parts else "no strong signal"


def convert_message_to_strategy_hint(text: str, role: AgentRole) -> dict[str, object]:
    directions = parse_direction_words(text)
    deceptive = detect_deception_hint(text)
    intents = extract_intent_keywords(text)
    return {
        "directions_mentioned": directions,
        "intents": intents,
        "deception_likely": deceptive,
        "trust_level": "low" if deceptive else "medium",
    }
