"""LangChain tools for DexTrading (https://dextrading.com/mcp).

Read-only tools over the public DexTrading MCP server: the best on-chain traders to
copy, a wallet's report card, wallet comparisons, copy squads and the coins proven
wallets are buying now. No API key is needed.
"""

from langchain_dextrading._client import DEFAULT_MCP_URL, DexTradingClient
from langchain_dextrading._version import __version__
from langchain_dextrading.toolkit import DexTradingToolkit
from langchain_dextrading.tools import (
    BuildCopySquadInput,
    CompareTradersInput,
    DexTradingBuildCopySquad,
    DexTradingCompareTraders,
    DexTradingFindTradersToCopy,
    DexTradingSmartMoneyBuyingNow,
    DexTradingTraderReportCard,
    FindTradersToCopyInput,
    SmartMoneyBuyingNowInput,
    TraderReportCardInput,
)

__all__ = [
    "DEFAULT_MCP_URL",
    "BuildCopySquadInput",
    "CompareTradersInput",
    "DexTradingBuildCopySquad",
    "DexTradingClient",
    "DexTradingCompareTraders",
    "DexTradingFindTradersToCopy",
    "DexTradingSmartMoneyBuyingNow",
    "DexTradingToolkit",
    "DexTradingTraderReportCard",
    "FindTradersToCopyInput",
    "SmartMoneyBuyingNowInput",
    "TraderReportCardInput",
    "__version__",
]
