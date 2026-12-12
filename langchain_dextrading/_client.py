"""A small client for the DexTrading MCP server (JSON-RPC over HTTP, no API key)."""

from __future__ import annotations

import asyncio
import itertools
import json
import time
from typing import Any, Optional

import httpx
from langchain_core.tools import ToolException

from langchain_dextrading._version import __version__

DEFAULT_MCP_URL = "https://dextrading.com/api/mcp"
"""The public, read-only DexTrading MCP server."""

PROTOCOL_VERSION = "2025-06-18"
USER_AGENT = f"langchain-dextrading/{__version__} (+https://dextrading.com/mcp)"

# Answers worth one more try after a short wait (busy or restarting).
_RETRY_STATUS = {429, 502, 503, 504}
_MAX_RETRY_WAIT = 10.0

_ids = itertools.count(1)


class DexTradingClient:
    """Calls tools on the DexTrading MCP server.

    The server is stateless, so each tool call is one HTTP POST of a JSON-RPC
    ``tools/call`` request. No account or API key is needed.

    Args:
        base_url: The MCP endpoint. Defaults to ``https://dextrading.com/api/mcp``.
        timeout: Seconds to wait for an answer.
        user_agent: Optional User-Agent to send instead of
            ``langchain-dextrading/<version>``, for example to tell an app's own
            test runs apart from real use.
        transport: Optional ``httpx`` transport (used by tests).
        async_transport: Optional ``httpx`` async transport (used by tests).
    """

    def __init__(
        self,
        base_url: str = DEFAULT_MCP_URL,
        timeout: float = 30.0,
        *,
        user_agent: Optional[str] = None,
        transport: Optional[httpx.BaseTransport] = None,
        async_transport: Optional[httpx.AsyncBaseTransport] = None,
    ) -> None:
        self.base_url = base_url
        self.timeout = timeout
        self.user_agent = user_agent
        self._transport = transport
        self._async_transport = async_transport

    # -- request / answer -------------------------------------------------

    @staticmethod
    def _payload(name: str, arguments: dict[str, Any]) -> dict[str, Any]:
        return {
            "jsonrpc": "2.0",
            "id": next(_ids),
            "method": "tools/call",
            "params": {"name": name, "arguments": arguments},
        }

    def _headers(self) -> dict[str, str]:
        return {
            "Content-Type": "application/json",
            "Accept": "application/json, text/event-stream",
            "MCP-Protocol-Version": PROTOCOL_VERSION,
            "User-Agent": self.user_agent or USER_AGENT,
        }

    @staticmethod
    def _retry_wait(response: httpx.Response) -> Optional[float]:
        if response.status_code not in _RETRY_STATUS:
            return None
        try:
            wait = float(response.headers.get("Retry-After", "2"))
        except ValueError:
            wait = 2.0
        return wait if 0 <= wait <= _MAX_RETRY_WAIT else None

    @staticmethod
    def _message(response: httpx.Response, request_id: int) -> dict[str, Any]:
        """Return the JSON-RPC message from a JSON or an event-stream answer."""
        content_type = response.headers.get("content-type", "")
        if content_type.startswith("text/event-stream"):
            found: Optional[dict[str, Any]] = None
            for line in response.text.splitlines():
                if not line.startswith("data:"):
                    continue
                try:
                    data = json.loads(line[5:].strip())
                except ValueError:
                    continue
                if isinstance(data, dict) and data.get("id") == request_id:
                    found = data
            if found is None:
                raise ToolException("The DexTrading MCP server sent no answer.")
            return found
        try:
            data = response.json()
        except ValueError as exc:
            raise ToolException(
                "The DexTrading MCP server sent an answer that is not JSON."
            ) from exc
        if not isinstance(data, dict):
            raise ToolException("The DexTrading MCP server sent an unexpected answer.")
        return data

    @classmethod
    def _result_text(cls, response: httpx.Response, request_id: int) -> str:
        if response.status_code != 200:
            detail = ""
            try:
                body = response.json()
                if isinstance(body, dict) and isinstance(body.get("error"), dict):
                    detail = f": {body['error'].get('message', '')}".rstrip(": ")
            except ValueError:
                pass
            raise ToolException(
                f"The DexTrading MCP server answered HTTP {response.status_code}{detail}."
            )
        message = cls._message(response, request_id)
        if "error" in message:
            error = message["error"] or {}
            raise ToolException(
                f"DexTrading MCP error: {error.get('message', 'unknown error')}"
            )
        result = message.get("result") or {}
        texts = [
            part.get("text", "")
            for part in result.get("content", [])
            if isinstance(part, dict) and part.get("type") == "text"
        ]
        text = "\n".join(t for t in texts if t)
        if result.get("isError"):
            raise ToolException(text or "The DexTrading tool reported an error.")
        if not text:
            raise ToolException("The DexTrading tool returned no text.")
        return text

    # -- calls ------------------------------------------------------------

    def call_tool(self, name: str, arguments: dict[str, Any]) -> str:
        """Call one MCP tool and return its text answer (JSON)."""
        payload = self._payload(name, arguments)
        with httpx.Client(
            timeout=self.timeout, transport=self._transport, follow_redirects=False
        ) as client:
            response = self._post(client, payload)
            wait = self._retry_wait(response)
            if wait is not None:
                time.sleep(wait)
                response = self._post(client, payload)
        return self._result_text(response, payload["id"])

    async def acall_tool(self, name: str, arguments: dict[str, Any]) -> str:
        """Async version of :meth:`call_tool`."""
        payload = self._payload(name, arguments)
        async with httpx.AsyncClient(
            timeout=self.timeout, transport=self._async_transport, follow_redirects=False
        ) as client:
            response = await self._apost(client, payload)
            wait = self._retry_wait(response)
            if wait is not None:
                await asyncio.sleep(wait)
                response = await self._apost(client, payload)
        return self._result_text(response, payload["id"])

    def _post(self, client: httpx.Client, payload: dict[str, Any]) -> httpx.Response:
        try:
            return client.post(self.base_url, json=payload, headers=self._headers())
        except httpx.HTTPError as exc:
            raise ToolException(
                f"Could not reach the DexTrading MCP server: {exc.__class__.__name__}."
            ) from exc

    async def _apost(
        self, client: httpx.AsyncClient, payload: dict[str, Any]
    ) -> httpx.Response:
        try:
            return await client.post(self.base_url, json=payload, headers=self._headers())
        except httpx.HTTPError as exc:
            raise ToolException(
                f"Could not reach the DexTrading MCP server: {exc.__class__.__name__}."
            ) from exc
