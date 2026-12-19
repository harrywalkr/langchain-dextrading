# langchain-dextrading

LangChain tools for [DexTrading](https://dextrading.com): find on-chain traders worth copying, read a wallet's
report card, compare wallets, build a copy squad, see the coins proven wallets are buying now, the meme coin
narratives leading a chain, and the proven wallets to copy in a narrative.

- **Read-only.** The tools only read rankings, wallet results and narratives. Nothing is bought or sold.
- **No API key.** The tools call DexTrading's public MCP server, `https://dextrading.com/api/mcp`.
- **Chains:** traders to copy and copy squads on Solana, BNB Chain, Base and Robinhood Chain; report cards and
  smart-money buys also on Ethereum, Arbitrum and Optimism; narratives on Solana, BNB Chain, Base, Ethereum and
  Robinhood Chain.
- **Dated answers.** Every answer says when its numbers were read (`asOf`, UTC).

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
| `DexTradingNarrativesNow` | `dextrading_narratives_now` | The meme coin narratives leading a chain now: top coins, why each trends, proven-wallet buys, copycat coins, new narratives of the last 24 hours |
| `DexTradingNarrativeTradersToCopy` | `dextrading_narrative_traders_to_copy` | The proven wallets buying one narrative's coins, each with a copy link, and a copy group of them |

`DexTradingToolkit().get_tools()` returns all seven. Each tool returns the server's answer as a JSON string.

## What the answers say about copy trading

- Traders are ranked from DexTrading's own analysis of the wallets it tracks. Wallets that launched their own coins,
  impossible numbers and inactive wallets are left out; wallets that buy in the same seconds count as one trader.
- A **copy group** (copy squad) copies several proven traders as one and buys a coin only when several of them agree.
- Answers carry links to DexTrading's wallet, coin and narrative pages and to its copy form, filled in. **Nothing trades
  until a person confirms there and funds a copy wallet.** Each copied meme coin trade costs 2%; building a copy group is free.
- Amounts are US dollars. All figures are past results. General information, not personal investment advice:
  the same for every user, made without knowing anyone's finances, goals or risk. DexTrading is not paid to promote any
  coin or trader and holds no positions in what it covers.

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

## Narratives: what leads a chain, and who to copy in one

```python
import json

from langchain_dextrading import DexTradingNarrativesNow, DexTradingNarrativeTradersToCopy

now = json.loads(DexTradingNarrativesNow().invoke({"chain": "solana", "limit": 3}))
print(now["answer"])  # one dated sentence
for narrative in now["narratives"]:
    print(narrative["narrative"], narrative["volume24hUsd"], [c["coin"] for c in narrative["topCoins"]])

who = json.loads(
    DexTradingNarrativeTradersToCopy().invoke({"chain": "solana", "narrative": now["narratives"][0]["narrative"]})
)
for wallet in who["walletsToCopy"]:
    print(wallet["wallet"])
print(who["copyAsGroup"])  # the group and the link to its filled-in copy form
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
    {"messages": [{"role": "user", "content": "Which meme coin narrative leads Solana today, and who should I copy in it?"}]}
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

- The same tools work in Claude, ChatGPT and other MCP clients: see [dextrading.com/mcp](https://dextrading.com/mcp).
- The narratives come from the same answers as DexTrading's [/narratives](https://dextrading.com/narratives) pages.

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
