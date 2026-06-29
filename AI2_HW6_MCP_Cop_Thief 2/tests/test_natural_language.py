"""Tests for natural language message generation and parsing."""
import re

from src.constants import AgentRole
from src.models import Observation, Position
from src.natural_language import (
    convert_message_to_strategy_hint,
    detect_deception_hint,
    extract_intent_keywords,
    generate_cop_message,
    generate_thief_message,
    parse_direction_words,
    summarize_opponent_message,
)


def make_obs(role=AgentRole.COP, opp_pos=None):
    return Observation(
        role=role,
        own_position=Position(2, 2),
        visible_cells=[Position(2, 2)],
        visible_barriers=[],
        opponent_visible=opp_pos is not None,
        opponent_position=opp_pos,
        opponent_direction_hint="north",
        last_messages=[],
        move_number=5,
        remaining_barriers=3,
        grid_rows=5,
        grid_cols=5,
    )


def test_cop_message_is_text():
    msg = generate_cop_message(make_obs())
    assert isinstance(msg, str)
    assert len(msg) > 10


def test_thief_message_is_text():
    msg = generate_thief_message(make_obs(role=AgentRole.THIEF))
    assert isinstance(msg, str)
    assert len(msg) > 10


def test_cop_message_not_only_coordinates():
    msg = generate_cop_message(make_obs())
    coord_only = re.fullmatch(r"\d+,\s*\d+", msg.strip())
    assert coord_only is None


def test_thief_message_not_only_coordinates():
    msg = generate_thief_message(make_obs(role=AgentRole.THIEF))
    coord_only = re.fullmatch(r"\d+,\s*\d+", msg.strip())
    assert coord_only is None


def test_parse_directions():
    text = "I am moving north toward the west corridor"
    dirs = parse_direction_words(text)
    assert "north" in dirs
    assert "west" in dirs


def test_parse_no_directions():
    text = "Stay mobile and unpredictable"
    dirs = parse_direction_words(text)
    assert dirs == []


def test_extract_intent_keywords_barrier():
    text = "I am placing a barrier to block the escape route"
    keywords = extract_intent_keywords(text)
    assert "barrier" in keywords
    assert "block" in keywords


def test_detect_deception():
    text = "I will feint left to throw off the cop"
    assert detect_deception_hint(text)


def test_detect_no_deception():
    text = "I am moving north"
    assert not detect_deception_hint(text)


def test_summarize_message():
    text = "I am going north and may feint west"
    summary = summarize_opponent_message(text)
    assert "north" in summary or "direction" in summary or "deception" in summary


def test_strategy_hint_structure():
    hint = convert_message_to_strategy_hint("moving north with barrier", AgentRole.COP)
    assert "directions_mentioned" in hint
    assert "intents" in hint
    assert "deception_likely" in hint
    assert "trust_level" in hint


def test_with_visible_opponent():
    obs = make_obs(opp_pos=Position(1, 1))
    msg = generate_cop_message(obs)
    assert isinstance(msg, str)
    assert len(msg) > 0
