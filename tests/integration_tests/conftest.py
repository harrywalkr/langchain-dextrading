"""Live wallets for the integration tests, taken from the current ranking."""

from __future__ import annotations

import json
from functools import lru_cache

from langchain_dextrading import DexTradingFindTradersToCopy


@lru_cache(maxsize=1)
def ranked_solana_wallets() -> tuple[str, ...]:
    """Two or more wallets from today's Solana ranking (report cards cover ranked
    wallets, so the tests never depend on a wallet that may drop out)."""
    for period in ("7d", "30d", "24h"):
        out = DexTradingFindTradersToCopy().invoke(
            {"chain": "solana", "period": period, "limit": 5}
        )
        try:
            wallets = tuple(t["wallet"] for t in json.loads(out)["traders"])
        except (ValueError, KeyError, TypeError):
            continue
        if len(wallets) >= 2:
            return wallets
    raise RuntimeError("No ranked Solana wallets in the live answer.")
