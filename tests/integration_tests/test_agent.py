"""An agent picks a DexTrading tool and gets the live answer back.

A scripted chat model stands in for a real one, so no model API key is needed:
turn 1 asks for the tool, turn 2 answers from the tool's message.
"""

from __future__ import annotations

import json
from typing import Any

import pytest
from langchain_core.language_models.fake_chat_models import GenericFakeChatModel
from langchain_core.messages import AIMessage, ToolMessage

from langchain_dextrading import DexTradingToolkit

langchain_agents = pytest.importorskip("langchain.agents")
if not hasattr(langchain_agents, "create_agent"):
    pytest.skip("needs langchain>=1.0 (create_agent)", allow_module_level=True)


class ScriptedToolModel(GenericFakeChatModel):
    def bind_tools(self, tools: Any, **kwargs: Any) -> "ScriptedToolModel":
        return self


def test_agent_uses_the_tool() -> None:
    model = ScriptedToolModel(
        messages=iter(
            [
                AIMessage(
                    content="",
                    tool_calls=[
                        {
                            "name": "dextrading_find_traders_to_copy",
                            "args": {"chain": "solana", "period": "7d", "limit": 2},
                            "id": "call_1",
                        }
                    ],
                ),
                AIMessage(content="Here are two Solana traders worth a look."),
            ]
        )
    )
    agent = langchain_agents.create_agent(model, tools=DexTradingToolkit().get_tools())
    result = agent.invoke(
        {"messages": [{"role": "user", "content": "Who should I copy on Solana?"}]}
    )
    tool_messages = [m for m in result["messages"] if isinstance(m, ToolMessage)]
    assert len(tool_messages) == 1
    assert "traders" in json.loads(tool_messages[0].content)
    assert result["messages"][-1].content == "Here are two Solana traders worth a look."
