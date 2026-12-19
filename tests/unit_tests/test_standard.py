"""LangChain standard unit tests for every DexTrading tool (no network)."""

from __future__ import annotations

from typing import Any

from langchain_tests.unit_tests import ToolsUnitTests

from langchain_dextrading import (
    DexTradingBuildCopySquad,
    DexTradingCompareTraders,
    DexTradingFindTradersToCopy,
    DexTradingNarrativesNow,
    DexTradingNarrativeTradersToCopy,
    DexTradingSmartMoneyBuyingNow,
    DexTradingTraderReportCard,
)

SOL_WALLET = "CekgnQ8uXndjwpM2RpSitgr46USTieTNJ3Zs6VkEm3qN"
SOL_WALLET_2 = "Fvg7nexyiy9PtXrEfdrfHX55gzUxnXZC8UbhgtT9sB6e"


class TestFindTradersToCopyUnit(ToolsUnitTests):
    @property
    def tool_constructor(self) -> Any:
        return DexTradingFindTradersToCopy

    @property
    def tool_constructor_params(self) -> dict:
        return {}

    @property
    def tool_invoke_params_example(self) -> dict:
        return {"chain": "solana", "period": "7d", "style": "any", "limit": 3}


class TestTraderReportCardUnit(ToolsUnitTests):
    @property
    def tool_constructor(self) -> Any:
        return DexTradingTraderReportCard

    @property
    def tool_constructor_params(self) -> dict:
        return {}

    @property
    def tool_invoke_params_example(self) -> dict:
        return {"wallet": SOL_WALLET, "chain": "solana"}


class TestCompareTradersUnit(ToolsUnitTests):
    @property
    def tool_constructor(self) -> Any:
        return DexTradingCompareTraders

    @property
    def tool_constructor_params(self) -> dict:
        return {}

    @property
    def tool_invoke_params_example(self) -> dict:
        return {"wallets": [SOL_WALLET, SOL_WALLET_2], "chain": "solana"}


class TestBuildCopySquadUnit(ToolsUnitTests):
    @property
    def tool_constructor(self) -> Any:
        return DexTradingBuildCopySquad

    @property
    def tool_constructor_params(self) -> dict:
        return {}

    @property
    def tool_invoke_params_example(self) -> dict:
        return {
            "chain": "solana",
            "size": 4,
            "style": "any",
            "agree": 2,
            "include": [SOL_WALLET],
            "name": "Test squad",
        }


class TestSmartMoneyBuyingNowUnit(ToolsUnitTests):
    @property
    def tool_constructor(self) -> Any:
        return DexTradingSmartMoneyBuyingNow

    @property
    def tool_constructor_params(self) -> dict:
        return {}

    @property
    def tool_invoke_params_example(self) -> dict:
        return {"chain": "base", "period": "24h", "limit": 5}


class TestNarrativesNowUnit(ToolsUnitTests):
    @property
    def tool_constructor(self) -> Any:
        return DexTradingNarrativesNow

    @property
    def tool_constructor_params(self) -> dict:
        return {}

    @property
    def tool_invoke_params_example(self) -> dict:
        return {"chain": "solana", "limit": 5}


class TestNarrativeTradersToCopyUnit(ToolsUnitTests):
    @property
    def tool_constructor(self) -> Any:
        return DexTradingNarrativeTradersToCopy

    @property
    def tool_constructor_params(self) -> dict:
        return {}

    @property
    def tool_invoke_params_example(self) -> dict:
        return {"chain": "solana", "narrative": "AI", "size": 4}
