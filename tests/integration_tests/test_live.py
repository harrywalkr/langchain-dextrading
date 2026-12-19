"""Live answers: every tool returns JSON with the parts the docs promise."""

from __future__ import annotations

import json

from langchain_dextrading import (
    DexTradingBuildCopySquad,
    DexTradingCompareTraders,
    DexTradingFindTradersToCopy,
    DexTradingNarrativesNow,
    DexTradingNarrativeTradersToCopy,
    DexTradingSmartMoneyBuyingNow,
    DexTradingToolkit,
    DexTradingTraderReportCard,
)
from tests.integration_tests.conftest import ranked_solana_wallets


def test_find_traders_to_copy_on_each_copy_chain() -> None:
    tool = DexTradingFindTradersToCopy()
    for chain in ("solana", "bsc", "base", "robinhood"):
        data = json.loads(tool.invoke({"chain": chain, "period": "30d", "limit": 2}))
        assert "traders" in data, chain
        for trader in data["traders"]:
            assert trader["wallet"]
            assert trader["links"]["walletPage"].startswith("https://dextrading.com/")


def test_report_card_and_compare() -> None:
    w1, w2 = ranked_solana_wallets()[:2]
    card = DexTradingTraderReportCard().invoke({"wallet": w1})
    assert w1 in card
    both = DexTradingCompareTraders().invoke({"wallets": [w1, w2], "chain": "solana"})
    assert w1 in both and w2 in both


def test_copy_squad() -> None:
    out = DexTradingBuildCopySquad().invoke({"chain": "solana", "size": 3})
    json.loads(out)
    assert "dextrading.com/copy-trade" in out


def test_smart_money_on_an_evm_chain() -> None:
    out = DexTradingSmartMoneyBuyingNow().invoke({"chain": "base", "limit": 3})
    json.loads(out)


def test_bad_wallet_message_reaches_the_model() -> None:
    out = DexTradingTraderReportCard().invoke({"wallet": "notawallet"})
    assert "not a Solana or EVM wallet address" in out


def test_narratives_now() -> None:
    out = DexTradingNarrativesNow().invoke({"chain": "solana", "limit": 3})
    json.loads(out)
    assert "dextrading.com" in out


def test_narrative_traders_to_copy() -> None:
    out = DexTradingNarrativeTradersToCopy().invoke({"chain": "solana", "size": 3})
    json.loads(out)
    assert "dextrading.com" in out


async def test_toolkit_async() -> None:
    tools = {t.name: t for t in DexTradingToolkit().get_tools()}
    assert len(tools) == 7
    out = await tools["dextrading_smart_money_buying_now"].ainvoke({"chain": "solana", "limit": 2})
    json.loads(out)
