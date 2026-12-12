"""Every call these tests make to the live server says it is a test run.

DexTrading's MCP usage counter names apps by their User-Agent, so the package's own
test runs show as "langchain-dextrading-tests" and the "langchain-dextrading" row
counts only real use of the package.
"""

import langchain_dextrading._client as _client

_client.USER_AGENT = _client.USER_AGENT.replace(
    "langchain-dextrading/", "langchain-dextrading-tests/", 1
)
