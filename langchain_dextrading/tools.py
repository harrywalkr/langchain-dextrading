"""LangChain tools for the DexTrading MCP server.

Every tool is read-only and needs no API key. Each one calls the matching tool
on ``https://dextrading.com/api/mcp`` and returns its answer as a JSON string.
Figures are past results, in US dollars.
"""

from __future__ import annotations

from typing import Any, Callable, ClassVar, List, Literal, Optional, Union

from langchain_core.callbacks import (
    AsyncCallbackManagerForToolRun,
    CallbackManagerForToolRun,
)
from langchain_core.tools import BaseTool, ToolException
from pydantic import BaseModel, Field

from langchain_dextrading._client import DEFAULT_MCP_URL, DexTradingClient

CopyChain = Literal["solana", "bsc", "base", "robinhood"]
"""Chains where DexTrading ranks traders and runs copy trading."""

AnyChain = Literal["solana", "eth", "bsc", "base", "arbitrum", "optimism", "robinhood"]
"""Chains DexTrading analyzes wallets on."""

Style = Literal["any", "scalper", "dayTrader", "swing", "holder"]

_WALLET = "A Solana or EVM (0x...) wallet address."


# -- input schemas ---------------------------------------------------------


class FindTradersToCopyInput(BaseModel):
    """Input for DexTradingFindTradersToCopy."""

    chain: CopyChain = Field(
        default="solana",
        description="Chain: solana, bsc (BNB Chain), base or robinhood (Robinhood Chain).",
    )
    period: Literal["24h", "7d", "30d"] = Field(
        default="7d", description="Ranking period: 24h, 7d or 30d."
    )
    style: Style = Field(
        default="any",
        description=(
            "Trading style: scalper (seconds to minutes), dayTrader (minutes to hours), "
            "swing (hours to days), holder (days or more), or any."
        ),
    )
    limit: int = Field(default=5, ge=1, le=10, description="How many traders (1-10).")


class TraderReportCardInput(BaseModel):
    """Input for DexTradingTraderReportCard."""

    wallet: str = Field(description=_WALLET)
    chain: Optional[AnyChain] = Field(
        default=None,
        description=(
            "Chain of the wallet. Optional: Solana addresses are looked up on Solana, "
            "0x addresses on BNB Chain, Base and Robinhood Chain."
        ),
    )


class CompareTradersInput(BaseModel):
    """Input for DexTradingCompareTraders."""

    wallets: List[str] = Field(
        min_length=2, max_length=5, description="2 to 5 wallet addresses of one chain."
    )
    chain: Optional[AnyChain] = Field(
        default=None, description="Chain of the wallets. Optional, as in the report card."
    )


class BuildCopySquadInput(BaseModel):
    """Input for DexTradingBuildCopySquad."""

    chain: CopyChain = Field(
        default="solana",
        description="Chain: solana, bsc (BNB Chain), base or robinhood (Robinhood Chain).",
    )
    size: int = Field(default=4, ge=2, le=8, description="Number of wallets (2-8).")
    style: Style = Field(
        default="any", description="Only ranked traders of this style, or any."
    )
    agree: Optional[int] = Field(
        default=None,
        ge=2,
        le=8,
        description=(
            "How many members must buy a coin before the squad buys it. "
            "Optional: suggested from how often they agree."
        ),
    )
    include: Optional[List[str]] = Field(
        default=None,
        max_length=5,
        description="Wallet addresses that must be in the squad (optional).",
    )
    name: Optional[str] = Field(
        default=None, max_length=40, description="Squad name (optional)."
    )


class SmartMoneyBuyingNowInput(BaseModel):
    """Input for DexTradingSmartMoneyBuyingNow."""

    chain: AnyChain = Field(
        default="solana",
        description=(
            "Chain: solana, eth (Ethereum), bsc (BNB Chain), base, arbitrum, optimism "
            "or robinhood (Robinhood Chain)."
        ),
    )
    period: Literal["24h", "7d"] = Field(
        default="24h", description="Buys of the last 24h or 7d."
    )
    limit: int = Field(default=8, ge=1, le=15, description="How many coins (1-15).")


# -- tools -----------------------------------------------------------------


class _DexTradingTool(BaseTool):
    """Shared behaviour: call one tool on the DexTrading MCP server."""

    mcp_tool: ClassVar[str] = ""

    base_url: str = DEFAULT_MCP_URL
    """The DexTrading MCP endpoint."""

    timeout: float = 30.0
    """Seconds to wait for an answer."""

    client: Optional[DexTradingClient] = Field(default=None, exclude=True)
    """Optional client (for tests or a custom transport)."""

    handle_tool_error: Union[bool, str, Callable[[ToolException], str], None] = True
    """Return the server's message (for example "not a wallet address") to the
    model instead of raising, so an agent can correct its call."""

    def _get_client(self) -> DexTradingClient:
        return self.client or DexTradingClient(self.base_url, self.timeout)

    @staticmethod
    def _arguments(kwargs: dict[str, Any]) -> dict[str, Any]:
        return {k: v for k, v in kwargs.items() if v is not None}

    def _run(
        self,
        run_manager: Optional[CallbackManagerForToolRun] = None,
        **kwargs: Any,
    ) -> str:
        return self._get_client().call_tool(self.mcp_tool, self._arguments(kwargs))

    async def _arun(
        self,
        run_manager: Optional[AsyncCallbackManagerForToolRun] = None,
        **kwargs: Any,
    ) -> str:
        return await self._get_client().acall_tool(
            self.mcp_tool, self._arguments(kwargs)
        )


class DexTradingFindTradersToCopy(_DexTradingTool):
    """The best on-chain traders to copy on a chain, from DexTrading's rankings.

    Setup:
        .. code-block:: bash

            pip install -U langchain-dextrading

    Invocation:
        .. code-block:: python

            from langchain_dextrading import DexTradingFindTradersToCopy

            tool = DexTradingFindTradersToCopy()
            tool.invoke({"chain": "solana", "period": "7d", "limit": 3})
    """

    mcp_tool: ClassVar[str] = "find_traders_to_copy"
    name: str = "dextrading_find_traders_to_copy"
    description: str = (
        "Find the best on-chain traders to copy on a chain (Solana, BNB Chain, Base, "
        "Robinhood Chain) from DexTrading's ranking of the wallets it analyzes. Wallets "
        "that launched their own coins, impossible numbers, inactive wallets and wallets "
        "with many coins gone to zero are left out; profit that holds up with unsold "
        "coins counted ranks highest. Each trader has a report card (profit taken, "
        "all-in profit, win rate, hold time, best coin, red flags, verdict) and links. "
        "Returns JSON."
    )
    args_schema: type[BaseModel] = FindTradersToCopyInput


class DexTradingTraderReportCard(_DexTradingTool):
    """A report card for one wallet: is it worth copying?

    Invocation:
        .. code-block:: python

            from langchain_dextrading import DexTradingTraderReportCard

            tool = DexTradingTraderReportCard()
            tool.invoke({"wallet": "<a Solana or 0x address>"})
    """

    mcp_tool: ClassVar[str] = "trader_report_card"
    name: str = "dextrading_trader_report_card"
    description: str = (
        "Report card for one wallet: is it worth copying? Gives its rank among "
        "DexTrading's top traders (24h, 7d, 30d), profit taken and all-in profit with "
        "unsold coins, win rate, hold time, best coin and its share of the profit, coins "
        "gone to zero, coins it is buying now, red flags (launches its own coins, one "
        "lucky coin, unsold bags, fake numbers, too fast to copy) and a verdict: good "
        "pick, copy with care or avoid. Returns JSON."
    )
    args_schema: type[BaseModel] = TraderReportCardInput


class DexTradingCompareTraders(_DexTradingTool):
    """Compare 2 to 5 wallets side by side.

    Invocation:
        .. code-block:: python

            from langchain_dextrading import DexTradingCompareTraders

            tool = DexTradingCompareTraders()
            tool.invoke({"wallets": ["<address 1>", "<address 2>"]})
    """

    mcp_tool: ClassVar[str] = "compare_traders"
    name: str = "dextrading_compare_traders"
    description: str = (
        "Compare 2 to 5 wallets of one chain side by side: verdict, profit taken, "
        "all-in profit, win rate, hold time, style, coins gone to zero, red flags, "
        "which one is best at what, and the coins they bought in common. Says whether "
        "they would make a good copy squad. Returns JSON."
    )
    args_schema: type[BaseModel] = CompareTradersInput


class DexTradingBuildCopySquad(_DexTradingTool):
    """Build a copy squad: proven traders copied as one group.

    Invocation:
        .. code-block:: python

            from langchain_dextrading import DexTradingBuildCopySquad

            tool = DexTradingBuildCopySquad()
            tool.invoke({"chain": "solana", "size": 4})
    """

    mcp_tool: ClassVar[str] = "build_copy_squad"
    name: str = "dextrading_build_copy_squad"
    description: str = (
        "Build a copy squad: a group of proven traders who buy the same coins, copied "
        "as one, so a coin is bought only when several of them agree (for example 2 of "
        "4 within an hour) and sold as they sell. Picks wallets from DexTrading's "
        "rankings and the proven wallets buying now, leaving out launchers and fake "
        "numbers. Returns the members and why each is in, the suggested rule, the coins "
        "they agreed on lately and a link to the filled-in group copy form. Returns JSON."
    )
    args_schema: type[BaseModel] = BuildCopySquadInput


class DexTradingSmartMoneyBuyingNow(_DexTradingTool):
    """The coins proven wallets are buying now on a chain.

    Invocation:
        .. code-block:: python

            from langchain_dextrading import DexTradingSmartMoneyBuyingNow

            tool = DexTradingSmartMoneyBuyingNow()
            tool.invoke({"chain": "base", "period": "24h", "limit": 5})
    """

    mcp_tool: ClassVar[str] = "smart_money_buying_now"
    name: str = "dextrading_smart_money_buying_now"
    description: str = (
        "The coins proven wallets (wallets with a profitable track record on "
        "DexTrading) are buying now on a chain: how many proven wallets bought, dollars "
        "in and out, how much they still hold, the price change since their entry, the "
        "signal (strong, building, early, taking profit) and the top buyers with their "
        "30-day profit. Returns JSON."
    )
    args_schema: type[BaseModel] = SmartMoneyBuyingNowInput


ALL_TOOLS: tuple[type[_DexTradingTool], ...] = (
    DexTradingFindTradersToCopy,
    DexTradingTraderReportCard,
    DexTradingCompareTraders,
    DexTradingBuildCopySquad,
    DexTradingSmartMoneyBuyingNow,
)
