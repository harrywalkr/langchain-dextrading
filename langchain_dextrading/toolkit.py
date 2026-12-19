"""All DexTrading tools in one toolkit."""

from __future__ import annotations

from typing import List, Optional

from langchain_core.tools import BaseTool, BaseToolkit
from pydantic import ConfigDict, Field

from langchain_dextrading._client import DEFAULT_MCP_URL, DexTradingClient
from langchain_dextrading.tools import ALL_TOOLS


class DexTradingToolkit(BaseToolkit):
    """The seven read-only DexTrading tools: find traders to copy, a wallet's report
    card, compare wallets, build a copy squad, what smart money is buying now, the meme
    coin narratives leading a chain and the proven wallets to copy in a narrative.

    Setup:
        .. code-block:: bash

            pip install -U langchain-dextrading

    Usage:
        .. code-block:: python

            from langchain_dextrading import DexTradingToolkit

            tools = DexTradingToolkit().get_tools()
    """

    model_config = ConfigDict(arbitrary_types_allowed=True)

    base_url: str = DEFAULT_MCP_URL
    """The DexTrading MCP endpoint."""

    timeout: float = 30.0
    """Seconds to wait for an answer."""

    client: Optional[DexTradingClient] = Field(default=None, exclude=True)
    """Optional client shared by the tools (for tests or a custom transport)."""

    def get_tools(self) -> List[BaseTool]:
        """Return the seven DexTrading tools."""
        return [
            tool(base_url=self.base_url, timeout=self.timeout, client=self.client)
            for tool in ALL_TOOLS
        ]
