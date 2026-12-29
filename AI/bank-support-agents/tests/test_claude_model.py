"""Checks the requests sent to the Claude API and how replies are read, without the network."""

import json

import anthropic
import httpx2
import pytest

from bank_support.graph import Route
from bank_support.models import ClaudeModel, ModelUnavailable
from bank_support.tools import TOOLS


def claude(status=200, content=(), stop_reason="end_turn"):
    sent = []

    def handler(request):
        sent.append(json.loads(request.content))
        if status != 200:
            error = {"type": "api_error", "message": "error"}
            return httpx2.Response(status, json={"type": "error", "error": error})
        body = {
            "id": "msg_1",
            "type": "message",
            "role": "assistant",
            "model": "claude-opus-5-6",
            "content": list(content),
            "stop_reason": stop_reason,
            "stop_sequence": None,
            "usage": {"input_tokens": 1, "output_tokens": 1},
        }
        return httpx2.Response(200, json=body)

    client = anthropic.Anthropic(
        api_key="test",
        max_retries=0,
        http_client=anthropic.DefaultHttpxClient(transport=httpx2.MockTransport(handler)),
    )
    return ClaudeModel(client), sent


def converse(model):
    tools = [tool.definition() for tool in TOOLS.values()]
    return model.converse(
        system="system", messages=[{"role": "user", "content": "Hi"}], tools=tools
    )


def test_parse_returns_the_schema():
    model, sent = claude(content=[{"type": "text", "text": '{"destination": "policy"}'}])
    route = model.parse(system="system", prompt="Hi", schema=Route)
    assert route == Route(destination="policy")
    assert sent[0]["output_config"]["format"]["type"] == "json_schema"
    assert sent[0]["output_config"]["effort"] == "medium"


def test_converse_sends_strict_tools_and_keeps_every_block():
    content = [
        {"type": "thinking", "thinking": "", "signature": "abc"},
        {"type": "tool_use", "id": "a", "name": "list_cards", "input": {}},
    ]
    model, sent = claude(content=content, stop_reason="tool_use")
    turn = converse(model)
    assert turn.content == content
    assert [call["name"] for call in turn.tool_calls] == ["list_cards"]
    for tool in sent[0]["tools"]:
        assert tool["strict"] is True
        assert tool["input_schema"]["additionalProperties"] is False


@pytest.mark.parametrize("stop_reason", ["refusal", "max_tokens", "schema_enforcement_failed"])
def test_unusable_stop_never_yields_tool_calls(stop_reason):
    content = [{"type": "tool_use", "id": "a", "name": "list_cards", "input": {}}]
    model, _ = claude(content=content, stop_reason=stop_reason)
    with pytest.raises(ModelUnavailable):
        converse(model)


def test_malformed_output_is_unavailable():
    model, _ = claude(content=[{"type": "text", "text": '{"destination": '}])
    with pytest.raises(ModelUnavailable):
        model.parse(system="system", prompt="Hi", schema=Route)


@pytest.mark.parametrize("status", [429, 500, 529])
def test_outage_is_unavailable(status):
    model, _ = claude(status=status)
    with pytest.raises(ModelUnavailable):
        converse(model)


def test_bad_credentials_surface():
    model, _ = claude(status=401)
    with pytest.raises(anthropic.AuthenticationError):
        converse(model)
