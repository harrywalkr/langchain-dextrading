# langchain-dextrading

LangChain tools for [DexTrading](https://dextrading.com): find on-chain traders worth copying, read a wallet's
report card, compare wallets, build a copy squad and see the coins proven wallets are buying now.

- **Read-only.** The tools only read rankings and wallet results. Nothing is bought or sold.
- **No API key.** The tools call DexTrading's public MCP server, `https://dextrading.com/api/mcp`.
- **Chains:** traders to copy and copy squads on Solana, BNB Chain, Base and Robinhood Chain; report cards and
  smart-money buys also on Ethereum, Arbitrum and Optimism.

## Installation

```bash
pip install -U langchain-dextrading
```

## Tools

| Tool class | Tool name | What it answers |
|---|---|---|
| `DexTradingFindTradersToCopy` | `dextrading_find_traders_to_copy` | The best traders to copy on a chain, each with a report card |
| `DexTradingTraderReportCard` | `dextrading_trader_report_card` | Is this wallet worth copying? Rank, profit, win rate, red flags, verdict |
| `DexTradingCompareTraders` | `dextrading_compare_traders` | 2 to 5 wallets side by side and the coins they bought in common |
| `DexTradingBuildCopySquad` | `dextrading_build_copy_squad` | A group of traders copied as one, buying when several agree |
| `DexTradingSmartMoneyBuyingNow` | `dextrading_smart_money_buying_now` | The coins proven wallets are buying now |

`DexTradingToolkit().get_tools()` returns all five. Each tool returns the server's answer as a JSON string.

## Use a tool directly

```python
import json

from langchain_dextrading import DexTradingFindTradersToCopy, DexTradingTraderReportCard

traders = json.loads(
    DexTradingFindTradersToCopy().invoke({"chain": "solana", "period": "7d", "limit": 3})
)
for trader in traders["traders"]:
    print(trader["wallet"], trader["verdict"], trader["profitTakenUsd"])

card = DexTradingTraderReportCard().invoke({"wallet": traders["traders"][0]["wallet"]})
print(card)
```

## Use the tools in an agent

```python
from langchain.agents import create_agent

from langchain_dextrading import DexTradingToolkit

agent = create_agent(
    model="anthropic:claude-sonnet-5-5",  # any chat model that supports tool calling
    tools=DexTradingToolkit().get_tools(),
)

result = agent.invoke(
    {"messages": [{"role": "user", "content": "Which Solana swing traders are worth copying this month?"}]}
)
print(result["messages"][-1].content)
```

## Options

```python
from langchain_dextrading import DexTradingClient, DexTradingToolkit

toolkit = DexTradingToolkit(timeout=60)  # seconds to wait for an answer

# Name your app in the User-Agent (default: langchain-dextrading/<version>)
toolkit = DexTradingToolkit(client=DexTradingClient(user_agent="my-research-agent/1.0"))
```

A wrong input (for example an address that is not a wallet) comes back to the model as the tool's answer, so the
agent can fix its call. Set `handle_tool_error=False` on a tool to raise `ToolException` instead.

## Good to know

- Amounts are US dollars. All figures are past results, not financial advice.
- Answers include links to DexTrading's wallet pages and to its copy form, filled in. Nothing trades until a person
  confirms there.
- The same tools work in Claude, ChatGPT and other MCP clients: see [dextrading.com/mcp](https://dextrading.com/mcp).

## Development

```bash
pip install -e . langchain-tests pytest pytest-asyncio pytest-socket "langchain>=1.0"
pytest --disable-socket --allow-unix-socket tests/unit_tests   # no network
pytest tests/integration_tests                                  # calls the live server
```

The tests send the User-Agent `langchain-dextrading-tests/<version>` (see `tests/conftest.py`). On GitHub, every push
runs the unit tests; the live tests run before each release and on demand.

## License

MIT
