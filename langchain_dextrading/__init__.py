"""LangChain tools for DexTrading (https://dextrading.com/mcp).

Read-only tools over the public DexTrading MCP server: the best on-chain traders to
copy, a wallet's report card, wallet comparisons, copy squads, the coins proven
wallets are buying now, the meme coin narratives leading a chain and the proven
wallets to copy in a narrative. No API key is needed.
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
    DexTradingNarrativesNow,
    DexTradingNarrativeTradersToCopy,
    DexTradingSmartMoneyBuyingNow,
    DexTradingTraderReportCard,
    FindTradersToCopyInput,
    NarrativesNowInput,
    NarrativeTradersToCopyInput,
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
    "DexTradingNarrativeTradersToCopy",
    "DexTradingNarrativesNow",
    "DexTradingSmartMoneyBuyingNow",
    "DexTradingToolkit",
    "DexTradingTraderReportCard",
    "FindTradersToCopyInput",
    "NarrativeTradersToCopyInput",
    "NarrativesNowInput",
    "SmartMoneyBuyingNowInput",
    "TraderReportCardInput",
    "__version__",
]
