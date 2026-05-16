"""Bounded ~$0.05 probe: can claude_agent_sdk run a NON-Claude model?

Decides whether SdkAgentAnalyzer can satisfy generator-family != SUT-family
(SUT = claude). Prints what system/init reports as the model for a
non-Claude request. max_turns=1, hard budget cap.
"""

import asyncio
import os
import sys
import tempfile

from claude_agent_sdk import ClaudeAgentOptions, ResultMessage, SystemMessage, query


async def main() -> int:
    env = {k: v for k, v in os.environ.items() if k != "CLAUDECODE"}
    with tempfile.TemporaryDirectory() as cwd:
        opts = ClaudeAgentOptions(
            model="gpt-5",  # deliberately non-Claude
            cwd=cwd, max_turns=1, max_budget_usd=0.08,
            permission_mode="bypassPermissions", env=env,
        )
        init_model = None
        cost = None
        try:
            async for m in query(prompt="Reply with the single word OK.", options=opts):
                if isinstance(m, SystemMessage) and m.subtype == "init":
                    init_model = dict(m.data).get("model")
                if isinstance(m, ResultMessage):
                    cost = m.total_cost_usd
        except Exception as exc:  # noqa: BLE001
            print(f"PROBE_EXC {type(exc).__name__}: {str(exc)[:200]}")
            return 2
        print(f"REQUESTED gpt-5 | INIT_MODEL {init_model} | COST {cost}")
        fam = "non-claude" if init_model and "claude" not in str(init_model).lower() \
            else "claude"
        print(f"EFFECTIVE_FAMILY {fam}")
        return 0


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
