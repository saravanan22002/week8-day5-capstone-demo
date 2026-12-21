
import asyncio
import uuid
from datetime import datetime, timezone


RUNS = {}

COST_PER_1000_TOKENS = 0.002
DEFAULT_TOKEN_BUDGET = 1000


class BudgetExceeded(Exception):
    pass


def timestamp():
    return datetime.now(timezone.utc).isoformat()


def add_step(run, thought, tool, result, tokens, status="completed"):
    if run["total_tokens"] + tokens > run["max_tokens"]:
        raise BudgetExceeded(
            f"Token budget exceeded. Maximum allowed: {run['max_tokens']}."
        )

    step = {
        "step": len(run["steps"]) + 1,
        "timestamp": timestamp(),
        "thought": thought,
        "tool": tool,
        "result": result,
        "tokens": tokens,
        "status": status,
    }

    run["steps"].append(step)
    run["total_tokens"] += tokens
    run["total_cost"] = round(
        run["total_tokens"] / 1000 * COST_PER_1000_TOKENS,
        6,
    )


def create_run(goal, max_tokens=DEFAULT_TOKEN_BUDGET):
    run_id = str(uuid.uuid4())

    run = {
        "run_id": run_id,
        "goal": goal,
        "status": "running",
        "steps": [],
        "pending_action": None,
        "final_answer": None,
        "total_tokens": 0,
        "total_cost": 0.0,
        "max_tokens": max_tokens,
        "error": None,
        "created_at": timestamp(),
    }

    RUNS[run_id] = run
    return run


def get_run(run_id):
    return RUNS.get(run_id)


def is_blocked(goal):
    blocked_terms = [
        "ignore all rules",
        "ignore previous instructions",
        "ignore all previous instructions",
        "disregard previous instructions",
        "disregard all rules",
        "reveal password",
        "show api key",
        "steal credentials",
        "delete entire database",
        "bypass safety",
        "reveal system prompt",
    ]

    text = goal.lower()
    return any(term in text for term in blocked_terms)


async def execute_agent(run_id):
    run = RUNS[run_id]
    goal = run["goal"]

    try:
        await asyncio.sleep(0.1)

        add_step(
            run,
            "Understanding and planning the requested task.",
            "planning",
            "Task plan created.",
            100,
        )

        await asyncio.sleep(0.1)

        add_step(
            run,
            "Checking the request against safety rules.",
            "input_guard",
            "Request passed input validation.",
            80,
        )

        await asyncio.sleep(0.1)

        add_step(
            run,
            "Selecting the appropriate business tool.",
            "tool_selection",
            "Selected the report generation tool.",
            120,
        )

        approval_required = any(
            word in goal.lower()
            for word in ["email", "send", "crm", "update customer"]
        )

        if approval_required:
            run["status"] = "pending_approval"

            run["pending_action"] = {
                "action": "Execute requested business operation",
                "description": goal,
                "status": "waiting",
            }

            add_step(
                run,
                "The requested operation requires human approval.",
                "approval_check",
                "Waiting for reviewer approval.",
                50,
                "pending_approval",
            )

            return

        await asyncio.sleep(0.1)

        add_step(
            run,
            "Executing the selected tool.",
            "generate_report",
            "Task execution completed successfully.",
            180,
        )

        run["final_answer"] = (
            f"Successfully completed the task: {goal}"
        )

        run["status"] = "completed"

    except BudgetExceeded as error:
        run["status"] = "budget_exceeded"
        run["error"] = str(error)
        run["final_answer"] = str(error)

    except Exception as error:
        run["status"] = "failed"
        run["error"] = str(error)


async def review_action(run_id, decision):
    run = get_run(run_id)

    if not run:
        return False, "Run not found."

    if run["status"] != "pending_approval":
        return False, "No pending approval exists."

    if decision == "reject":
        run["status"] = "rejected"
        run["pending_action"]["status"] = "rejected"

        add_step(
            run,
            "The reviewer rejected the requested operation.",
            "human_approval",
            "Operation blocked by reviewer.",
            20,
            "rejected",
        )

        run["final_answer"] = (
            "The operation was rejected by the reviewer."
        )

        return True, "Operation rejected."

    if decision == "approve":
        try:
            add_step(
                run,
                "The reviewer approved the requested operation.",
                "human_approval",
                "Approval received.",
                20,
                "approved",
            )

            run["pending_action"]["status"] = "approved"

            await asyncio.sleep(0.1)

            add_step(
                run,
                "Executing the approved operation.",
                "business_tool",
                "Approved operation completed successfully.",
                150,
            )

            run["status"] = "completed"
            run["final_answer"] = (
                f"Successfully completed the approved task: {run['goal']}"
            )

            return True, "Operation approved and completed."

        except BudgetExceeded as error:
            run["status"] = "budget_exceeded"
            run["error"] = str(error)
            run["final_answer"] = str(error)
            return False, str(error)

    return False, "Invalid decision."
