<p align="center">
  <img src="assets/banner.svg" alt="Stopline: a budget line your AI agent cannot cross" width="100%">
</p>

# Stopline

**A budget line your AI agent cannot cross.**

Stopline counts the tool calls and tokens of one agent run. When the next step would go over the limit, it raises `BudgetExceeded` before that step runs. Every event is written to a JSON Lines log.

- **Hard stop.** The call over the limit is refused, not logged as success.
- **Plain log.** One JSON object per line: time, run id, event, running totals.
- **No dependencies.** Python 3.11+ standard library only.

## Quick start

```bash
pip install .
```

```python
from stopline import Budget, BudgetExceeded

budget = Budget(max_tool_calls=20, max_tokens=200_000, log_dir="logs")

try:
    for step in plan:
        budget.record_tokens(input_tokens=step.in_tokens, output_tokens=step.out_tokens)
        budget.record_tool_call(step.tool_name)
        run(step)
    budget.finish()
except BudgetExceeded as exc:
    print(f"Stopped: {exc}")
```

`plan`, `step` and `run` stand in for your own agent code.

## How to use it

Stopline is a Python library, not a plugin. It does not hook into OpenBot, Claude Code or any other agent host. Your agent code has to call it:

1. Create one `Budget` at the start of a run.
2. Call `record_tokens` with the usage your model returned, and `record_tool_call` before each tool call.
3. Catch `BudgetExceeded` and stop the run.

Copy `src/stopline/` into your project, or install the package with `pip install .` from a clone.

## Demo

```bash
PYTHONPATH=src python3 examples/demo.py
```

```text
Task: 8 steps, limit: 5 tool calls
  step 1: search_repo
  step 2: read_file
  step 3: read_file
  step 4: run_tests
  step 5: edit_file
Stopped: tool call limit (5) exceeded by: run_tests
Tool calls: 5/5, tokens: 6000/10000
```

## Log format

Each line in `log_dir/<run_id>.jsonl` is one event:

```json
{"ts": 1796475381.88, "run_id": "aa4f76a332d7", "event": "exceeded", "tool_calls": 5, "tokens": 6000, "kind": "tool_calls", "tool": "run_tests"}
```

| `event` | Meaning |
|---|---|
| `tool_call` | A tool call was counted. |
| `tokens` | Tokens were added. |
| `exceeded` | A limit was hit. The last line of a stopped run. |
| `finished` | The run ended before the limit. |

## Tests

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

Four tests cover: a run below the limit, a tool call stopped at exactly max + 1, a token overspend that is not added, and a log that is valid JSON Lines and ends with `exceeded`.

## Limits and things to know

- **You report the numbers.** Stopline does not read usage from your SDK. Pass it the counts your model returns.
- **Token counts come before the tool call.** In the demo, the tokens for the 6th step are counted, then its call is refused. Budget for that step.
- **Tokens, not money.** Stopline does not know prices.
- **One run, one thread.** There is no locking. Use one `Budget` per run and do not share it across threads.
- **No interruption mid-call.** Checks happen when you record an event. A call already in flight is not cancelled.

## Scope

In: counting, the hard stop, the JSONL log.
Out (for now): SDK integrations, prices, dashboards, network features.

## License

MIT. See [LICENSE](LICENSE).
