"""A simulated agent loop with a Stopline budget.

The agent plans 8 tool calls, but the limit is 5. The demo shows the
budget stopping the agent before the task is finished.

Run from the repo root:  PYTHONPATH=src python3 examples/demo.py
"""

from pathlib import Path

from stopline import Budget, BudgetExceeded

PLANNED_STEPS = [
    "search_repo",
    "read_file",
    "read_file",
    "run_tests",
    "edit_file",
    "run_tests",
    "write_report",
    "send_summary",
]

LOG_DIR = Path(__file__).parent / "logs"


def run_agent(budget: Budget) -> int:
    completed = 0
    for step in PLANNED_STEPS:
        budget.record_tokens(input_tokens=800, output_tokens=200)
        budget.record_tool_call(step)
        completed += 1
        print(f"  step {completed}: {step}")
    budget.finish()
    return completed


def main() -> None:
    budget = Budget(max_tool_calls=5, max_tokens=10_000, log_dir=str(LOG_DIR))
    print(f"Task: {len(PLANNED_STEPS)} steps, limit: {budget.max_tool_calls} tool calls")
    try:
        done = run_agent(budget)
        print(f"Finished all {done} steps.")
    except BudgetExceeded as exc:
        print(f"Stopped: {exc}")
        print(f"Tool calls: {budget.tool_calls}/{budget.max_tool_calls}, "
              f"tokens: {budget.tokens}/{budget.max_tokens}")
    print(f"Log: {budget.log_path}")


if __name__ == "__main__":
    main()
