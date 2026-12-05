"""Stopline: a budget line for one AI agent run.

Counts tool calls and tokens, raises BudgetExceeded past the limit, and
writes every event as one JSON line. Standard library only.
"""

from __future__ import annotations

import json
import time
import uuid
from pathlib import Path

__all__ = ["Budget", "BudgetExceeded"]
__version__ = "0.1.0"


class BudgetExceeded(Exception):
    """Raised when the next tool call or token spend would go over the limit."""


class Budget:
    def __init__(self, max_tool_calls: int, max_tokens: int, log_dir: str):
        if max_tool_calls < 0 or max_tokens < 0:
            raise ValueError("limits cannot be negative")
        self.max_tool_calls = max_tool_calls
        self.max_tokens = max_tokens
        self.tool_calls = 0
        self.tokens = 0
        self.run_id = uuid.uuid4().hex[:12]
        self.log_path = Path(log_dir) / f"{self.run_id}.jsonl"
        self.log_path.parent.mkdir(parents=True, exist_ok=True)

    def _log(self, event: str, **extra) -> None:
        entry = {
            "ts": time.time(),
            "run_id": self.run_id,
            "event": event,
            "tool_calls": self.tool_calls,
            "tokens": self.tokens,
            **extra,
        }
        with self.log_path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(entry, ensure_ascii=False) + "\n")

    def record_tool_call(self, name: str) -> None:
        """Count one tool call. A call past the limit raises BudgetExceeded and is not counted."""
        if self.tool_calls + 1 > self.max_tool_calls:
            self._log("exceeded", kind="tool_calls", tool=name)
            raise BudgetExceeded(
                f"tool call limit ({self.max_tool_calls}) exceeded by: {name}"
            )
        self.tool_calls += 1
        self._log("tool_call", tool=name)

    def record_tokens(self, input_tokens: int, output_tokens: int) -> None:
        """Add tokens. Spend past the limit raises BudgetExceeded and is not added."""
        if input_tokens < 0 or output_tokens < 0:
            raise ValueError("token counts cannot be negative")
        total = input_tokens + output_tokens
        if self.tokens + total > self.max_tokens:
            self._log("exceeded", kind="tokens", attempted=total)
            raise BudgetExceeded(
                f"token limit ({self.max_tokens}) exceeded: {self.tokens} + {total}"
            )
        self.tokens += total
        self._log("tokens", input_tokens=input_tokens, output_tokens=output_tokens)

    def finish(self) -> None:
        """Log the end of a run that finished before reaching the limit."""
        self._log("finished")
