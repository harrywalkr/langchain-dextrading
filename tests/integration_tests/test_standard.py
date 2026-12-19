"""LangChain standard integration tests against the live DexTrading MCP server."""

from __future__ import annotations

from typing import Any

from langchain_tests.integration_tests import ToolsIntegrationTests

from langchain_dextrading import (
    DexTradingBuildCopySquad,
    DexTradingCompareTraders,
    DexTradingFindTradersToCopy,
    DexTradingNarrativesNow,
    DexTradingNarrativeTradersToCopy,
    DexTradingSmartMoneyBuyingNow,
    DexTradingTraderReportCard,
)
from tests.integration_tests.conftest import ranked_solana_wallets


class TestFindTradersToCopyIntegration(ToolsIntegrationTests):
    @property
    def tool_constructor(self) -> Any:
        return DexTradingFindTradersToCopy

    @property
    def tool_constructor_params(self) -> dict:
        return {}

    @property
    def tool_invoke_params_example(self) -> dict:
        return {"chain": "solana", "period": "7d", "limit": 2}


class TestTraderReportCardIntegration(ToolsIntegrationTests):
    @property
    def tool_constructor(self) -> Any:
        return DexTradingTraderReportCard

    @property
    def tool_constructor_params(self) -> dict:
        return {}

    @property
    def tool_invoke_params_example(self) -> dict:
        return {"wallet": ranked_solana_wallets()[0], "chain": "solana"}


class TestCompareTradersIntegration(ToolsIntegrationTests):
    @property
    def tool_constructor(self) -> Any:
        return DexTradingCompareTraders

    @property
    def tool_constructor_params(self) -> dict:
        return {}

    @property
    def tool_invoke_params_example(self) -> dict:
        return {"wallets": list(ranked_solana_wallets()[:2]), "chain": "solana"}


class TestBuildCopySquadIntegration(ToolsIntegrationTests):
    @property
    def tool_constructor(self) -> Any:
        return DexTradingBuildCopySquad

    @property
    def tool_constructor_params(self) -> dict:
        return {}

    @property
    def tool_invoke_params_example(self) -> dict:
        return {"chain": "solana", "size": 3}


class TestSmartMoneyBuyingNowIntegration(ToolsIntegrationTests):
    @property
    def tool_constructor(self) -> Any:
        return DexTradingSmartMoneyBuyingNow

    @property
    def tool_constructor_params(self) -> dict:
        return {}

    @property
    def tool_invoke_params_example(self) -> dict:
        return {"chain": "solana", "period": "24h", "limit": 3}


class TestNarrativesNowIntegration(ToolsIntegrationTests):
    @property
    def tool_constructor(self) -> Any:
        return DexTradingNarrativesNow

    @property
    def tool_constructor_params(self) -> dict:
        return {}

    @property
    def tool_invoke_params_example(self) -> dict:
        return {"chain": "solana", "limit": 2}


class TestNarrativeTradersToCopyIntegration(ToolsIntegrationTests):
    @property
    def tool_constructor(self) -> Any:
        return DexTradingNarrativeTradersToCopy

    @property
    def tool_constructor_params(self) -> dict:
        return {}

    @property
    def tool_invoke_params_example(self) -> dict:
        return {"chain": "solana", "size": 3}
