"""Tests for MCP transport, client, and servers."""
import pytest

import src.config_loader as cfg
from src.mcp_client import MCPClient
from src.mcp_servers.cop_server import build_cop_server, reset_cop_state, set_cop_observation
from src.mcp_servers.thief_server import (
    build_thief_server,
    reset_thief_state,
    set_thief_observation,
)
from src.mcp_transport import LocalMCPTransport


@pytest.fixture(autouse=True)
def reset():
    cfg.reset_cache()
    reset_cop_state()
    reset_thief_state()
    yield
    cfg.reset_cache()
    reset_cop_state()
    reset_thief_state()


def test_transport_register_and_call():
    transport = LocalMCPTransport("test-server")
    transport.register_tool("echo", "Echo back", lambda msg="hello": msg)
    result = transport.call_tool("echo", msg="world")
    assert result == "world"


def test_transport_unknown_tool_raises():
    transport = LocalMCPTransport("test-server")
    with pytest.raises(ValueError, match="Tool 'missing' not found"):
        transport.call_tool("missing")


def test_transport_list_tools():
    transport = LocalMCPTransport("test-server")
    transport.register_tool("t1", "desc1", lambda: None)
    transport.register_tool("t2", "desc2", lambda: None)
    tools = transport.list_tools()
    names = [t["name"] for t in tools]
    assert "t1" in names
    assert "t2" in names


def test_mcp_client_wraps_transport():
    transport = LocalMCPTransport("wrap-server")
    transport.register_tool("ping", "Ping", lambda: "pong")
    client = MCPClient(transport)
    assert client.server_name == "wrap-server"
    assert client.call("ping") == "pong"


def test_cop_server_has_all_tools():
    transport = build_cop_server()
    names = [t["name"] for t in transport.list_tools()]
    for expected in ["get_cop_observation", "receive_thief_message", "send_cop_message",
                     "propose_cop_action", "place_barrier", "get_game_rules"]:
        assert expected in names


def test_thief_server_has_all_tools():
    transport = build_thief_server()
    names = [t["name"] for t in transport.list_tools()]
    for expected in ["get_thief_observation", "receive_cop_message", "send_thief_message",
                     "propose_thief_action", "get_game_rules"]:
        assert expected in names


def test_cop_server_receive_message():
    transport = build_cop_server()
    result = transport.call_tool("receive_thief_message", text="I am heading north")
    assert result["status"] == "received"
    assert "north" in result["text"]


def test_cop_server_send_message():
    transport = build_cop_server()
    result = transport.call_tool("send_cop_message", text="Closing in from south")
    assert result["status"] == "sent"


def test_cop_server_propose_action():
    transport = build_cop_server()
    result = transport.call_tool("propose_cop_action", action="up", reason="chasing")
    assert result["action"] == "up"


def test_cop_server_place_barrier():
    transport = build_cop_server()
    result = transport.call_tool("place_barrier", row=1, col=1)
    assert result["success"] is True
    assert result["total"] == 1


def test_cop_server_barrier_limit():
    transport = build_cop_server()
    for i in range(5):
        transport.call_tool("place_barrier", row=i, col=0)
    result = transport.call_tool("place_barrier", row=0, col=4)
    assert result["success"] is False


def test_cop_server_game_rules():
    transport = build_cop_server()
    rules = transport.call_tool("get_game_rules")
    assert "grid_size" in rules
    assert "max_moves" in rules
    assert "scoring" in rules


def test_thief_server_receive_message():
    transport = build_thief_server()
    result = transport.call_tool("receive_cop_message", text="Cop approaching from west")
    assert result["status"] == "received"


def test_thief_server_send_message():
    transport = build_thief_server()
    result = transport.call_tool("send_thief_message", text="Evading to east")
    assert result["status"] == "sent"


def test_thief_server_propose_action():
    transport = build_thief_server()
    result = transport.call_tool("propose_thief_action", action="right", reason="fleeing")
    assert result["action"] == "right"


def test_thief_server_game_rules():
    transport = build_thief_server()
    rules = transport.call_tool("get_game_rules")
    assert "grid_size" in rules


def test_cop_observation_set_and_get():
    set_cop_observation({"own_position": {"row": 2, "col": 2}})
    transport = build_cop_server()
    obs = transport.call_tool("get_cop_observation")
    assert obs["own_position"]["row"] == 2


def test_thief_observation_set_and_get():
    set_thief_observation({"own_position": {"row": 4, "col": 4}})
    transport = build_thief_server()
    obs = transport.call_tool("get_thief_observation")
    assert obs["own_position"]["row"] == 4


def test_transport_repr():
    transport = LocalMCPTransport("repr-test")
    assert "repr-test" in repr(transport)
