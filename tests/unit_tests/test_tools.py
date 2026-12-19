"""Our own unit tests: request shape, answers, errors, retries (fake server)."""

from __future__ import annotations

import json
import re
from typing import Any, Callable

import httpx
import pytest
from langchain_core.messages import ToolMessage
from langchain_core.tools import ToolException
from pydantic import ValidationError

from langchain_dextrading import (
    DEFAULT_MCP_URL,
    DexTradingBuildCopySquad,
    DexTradingClient,
    DexTradingCompareTraders,
    DexTradingFindTradersToCopy,
    DexTradingNarrativesNow,
    DexTradingNarrativeTradersToCopy,
    DexTradingSmartMoneyBuyingNow,
    DexTradingToolkit,
    DexTradingTraderReportCard,
    __version__,
)

ANSWER = {"chain": "Solana", "traders": [{"wallet": "abc", "verdict": "good pick"}]}


def rpc_ok(request: httpx.Request, text: str | None = None) -> httpx.Response:
    body = json.loads(request.content)
    return httpx.Response(
        200,
        json={
            "jsonrpc": "2.0",
            "id": body["id"],
            "result": {"content": [{"type": "text", "text": text or json.dumps(ANSWER)}]},
        },
    )


class Recorder:
    """A fake MCP server that records each request."""

    def __init__(self, answer: Callable[[httpx.Request], httpx.Response] = rpc_ok):
        self.requests: list[httpx.Request] = []
        self.answer = answer

    def __call__(self, request: httpx.Request) -> httpx.Response:
        self.requests.append(request)
        return self.answer(request)

    @property
    def bodies(self) -> list[dict[str, Any]]:
        return [json.loads(r.content) for r in self.requests]


def assert_sent(tool: Any, sent: dict[str, Any], given: dict[str, Any]) -> None:
    """The given arguments are sent as given. Depending on the langchain-core
    version, the schema's defaults may be sent too, but never a None."""
    fields = tool.args_schema.model_fields
    for key, value in given.items():
        if value is None:
            assert key not in sent
        else:
            assert sent[key] == value
    for key, value in sent.items():
        assert value is not None
        if key not in given:
            assert value == fields[key].default, key


def client_for(recorder: Recorder) -> DexTradingClient:
    return DexTradingClient(
        transport=httpx.MockTransport(recorder),
        async_transport=httpx.MockTransport(recorder),
    )


def test_request_shape_and_answer() -> None:
    rec = Recorder()
    tool = DexTradingFindTradersToCopy(client=client_for(rec))
    out = tool.invoke({"chain": "bsc", "limit": 3})
    assert json.loads(out) == ANSWER
    (req,) = rec.requests
    assert str(req.url) == DEFAULT_MCP_URL
    assert req.method == "POST"
    # The tests label themselves (tests/conftest.py); real use sends langchain-dextrading/<version>.
    assert req.headers["user-agent"] == (
        f"langchain-dextrading-tests/{__version__} (+https://dextrading.com/mcp)"
    )
    assert "application/json" in req.headers["accept"]
    body = rec.bodies[0]
    assert body["jsonrpc"] == "2.0"
    assert body["method"] == "tools/call"
    assert body["params"]["name"] == "find_traders_to_copy"
    assert_sent(tool, body["params"]["arguments"], {"chain": "bsc", "limit": 3})


def test_none_arguments_are_dropped() -> None:
    rec = Recorder()
    tool = DexTradingBuildCopySquad(client=client_for(rec))
    given = {"chain": "solana", "agree": None, "include": None, "size": 3}
    tool.invoke(given)
    assert_sent(tool, rec.bodies[0]["params"]["arguments"], given)


@pytest.mark.parametrize(
    ("tool_cls", "mcp_name", "args"),
    [
        (DexTradingFindTradersToCopy, "find_traders_to_copy", {"period": "30d"}),
        (DexTradingTraderReportCard, "trader_report_card", {"wallet": "W1"}),
        (DexTradingCompareTraders, "compare_traders", {"wallets": ["W1", "W2"]}),
        (DexTradingBuildCopySquad, "build_copy_squad", {"size": 2}),
        (DexTradingSmartMoneyBuyingNow, "smart_money_buying_now", {"chain": "eth"}),
        (DexTradingNarrativesNow, "narratives_now", {"chain": "base", "limit": 3}),
        (
            DexTradingNarrativeTradersToCopy,
            "narrative_traders_to_copy",
            {"narrative": "AI", "size": 3},
        ),
    ],
)
def test_each_tool_calls_its_mcp_tool(tool_cls: Any, mcp_name: str, args: dict) -> None:
    rec = Recorder()
    tool = tool_cls(client=client_for(rec))
    tool.invoke(args)
    assert rec.bodies[0]["params"]["name"] == mcp_name
    assert_sent(tool, rec.bodies[0]["params"]["arguments"], args)


async def test_async_call() -> None:
    rec = Recorder()
    tool = DexTradingSmartMoneyBuyingNow(client=client_for(rec))
    out = await tool.ainvoke({"chain": "base", "limit": 2})
    assert json.loads(out) == ANSWER
    assert_sent(tool, rec.bodies[0]["params"]["arguments"], {"chain": "base", "limit": 2})


def test_tool_call_gives_tool_message() -> None:
    rec = Recorder()
    tool = DexTradingTraderReportCard(client=client_for(rec))
    msg = tool.invoke(
        {"type": "tool_call", "id": "call_1", "name": tool.name, "args": {"wallet": "W1"}}
    )
    assert isinstance(msg, ToolMessage)
    assert msg.tool_call_id == "call_1"
    assert json.loads(msg.content) == ANSWER


def is_error_answer(request: httpx.Request) -> httpx.Response:
    body = json.loads(request.content)
    return httpx.Response(
        200,
        json={
            "jsonrpc": "2.0",
            "id": body["id"],
            "result": {
                "content": [{"type": "text", "text": '"x" is not a Solana or EVM wallet address.'}],
                "isError": True,
            },
        },
    )


def test_tool_error_goes_back_to_the_model() -> None:
    tool = DexTradingTraderReportCard(client=client_for(Recorder(is_error_answer)))
    assert tool.invoke({"wallet": "x"}) == '"x" is not a Solana or EVM wallet address.'


def test_tool_error_raises_when_not_handled() -> None:
    tool = DexTradingTraderReportCard(
        client=client_for(Recorder(is_error_answer)), handle_tool_error=False
    )
    with pytest.raises(ToolException, match="not a Solana or EVM wallet"):
        tool.invoke({"wallet": "x"})


def test_json_rpc_error() -> None:
    def answer(request: httpx.Request) -> httpx.Response:
        body = json.loads(request.content)
        return httpx.Response(
            200,
            json={"jsonrpc": "2.0", "id": body["id"], "error": {"code": -32602, "message": "Unknown tool: nope"}},
        )

    client = client_for(Recorder(answer))
    with pytest.raises(ToolException, match="Unknown tool: nope"):
        client.call_tool("nope", {})


def test_http_error() -> None:
    client = client_for(Recorder(lambda r: httpx.Response(500, text="oops")))
    with pytest.raises(ToolException, match="HTTP 500"):
        client.call_tool("find_traders_to_copy", {})


def test_busy_answer_is_retried_once() -> None:
    calls = {"n": 0}

    def answer(request: httpx.Request) -> httpx.Response:
        calls["n"] += 1
        if calls["n"] == 1:
            return httpx.Response(429, headers={"Retry-After": "0"}, json={"error": "busy"})
        return rpc_ok(request)

    client = client_for(Recorder(answer))
    assert json.loads(client.call_tool("find_traders_to_copy", {})) == ANSWER
    assert calls["n"] == 2


def test_long_retry_after_is_not_waited() -> None:
    rec = Recorder(lambda r: httpx.Response(429, headers={"Retry-After": "300"}))
    with pytest.raises(ToolException, match="HTTP 429"):
        client_for(rec).call_tool("find_traders_to_copy", {})
    assert len(rec.requests) == 1


async def test_async_busy_answer_is_retried_once() -> None:
    calls = {"n": 0}

    def answer(request: httpx.Request) -> httpx.Response:
        calls["n"] += 1
        if calls["n"] == 1:
            return httpx.Response(503, headers={"Retry-After": "0"})
        return rpc_ok(request)

    client = client_for(Recorder(answer))
    assert json.loads(await client.acall_tool("find_traders_to_copy", {})) == ANSWER
    assert calls["n"] == 2


def test_event_stream_answer() -> None:
    def answer(request: httpx.Request) -> httpx.Response:
        body = json.loads(request.content)
        message = {
            "jsonrpc": "2.0",
            "id": body["id"],
            "result": {"content": [{"type": "text", "text": "streamed"}]},
        }
        text = f"event: message\ndata: {json.dumps(message)}\n\n"
        return httpx.Response(200, headers={"content-type": "text/event-stream"}, text=text)

    assert client_for(Recorder(answer)).call_tool("x", {}) == "streamed"


def test_unreachable_server() -> None:
    def answer(request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError("no route", request=request)

    with pytest.raises(ToolException, match="Could not reach"):
        client_for(Recorder(answer)).call_tool("x", {})


def test_bad_arguments_are_refused_before_any_call() -> None:
    rec = Recorder()
    tool = DexTradingFindTradersToCopy(client=client_for(rec))
    with pytest.raises(ValidationError):
        tool.invoke({"limit": 50})
    with pytest.raises(ValidationError):
        tool.invoke({"chain": "dogechain"})
    with pytest.raises(ValidationError):
        DexTradingCompareTraders(client=client_for(rec)).invoke({"wallets": ["only-one"]})
    assert rec.requests == []


def test_toolkit() -> None:
    rec = Recorder()
    tools = DexTradingToolkit(client=client_for(rec), timeout=5).get_tools()
    names = [t.name for t in tools]
    assert names == [
        "dextrading_find_traders_to_copy",
        "dextrading_trader_report_card",
        "dextrading_compare_traders",
        "dextrading_build_copy_squad",
        "dextrading_smart_money_buying_now",
        "dextrading_narratives_now",
        "dextrading_narrative_traders_to_copy",
    ]
    for tool in tools:
        # Names every chat model provider accepts.
        assert re.fullmatch(r"[a-zA-Z0-9_-]{1,64}", tool.name)
        assert 50 < len(tool.description) < 1024
        assert tool.timeout == 5
    tools[0].invoke({})
    assert len(rec.requests) == 1


def test_custom_user_agent() -> None:
    rec = Recorder()
    client = DexTradingClient(user_agent="my-app/2.0", transport=httpx.MockTransport(rec))
    DexTradingFindTradersToCopy(client=client).invoke({})
    assert rec.requests[0].headers["user-agent"] == "my-app/2.0"


def test_custom_base_url() -> None:
    rec = Recorder()
    client = DexTradingClient(
        base_url="https://example.test/mcp", transport=httpx.MockTransport(rec)
    )
    DexTradingFindTradersToCopy(client=client).invoke({})
    assert str(rec.requests[0].url) == "https://example.test/mcp"


def test_narrative_inputs_are_checked_before_any_call() -> None:
    rec = Recorder()
    with pytest.raises(ValidationError):
        DexTradingNarrativesNow(client=client_for(rec)).invoke({"chain": "arbitrum"})
    with pytest.raises(ValidationError):
        DexTradingNarrativesNow(client=client_for(rec)).invoke({"limit": 9})
    with pytest.raises(ValidationError):
        DexTradingNarrativeTradersToCopy(client=client_for(rec)).invoke({"chain": "eth"})
    with pytest.raises(ValidationError):
        DexTradingNarrativeTradersToCopy(client=client_for(rec)).invoke({"size": 6})
    with pytest.raises(ValidationError):
        DexTradingNarrativeTradersToCopy(client=client_for(rec)).invoke({"narrative": "x" * 61})
    assert rec.requests == []
