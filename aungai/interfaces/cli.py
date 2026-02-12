from __future__ import annotations

import argparse

from ..agent import AgentOrchestrator
from .formatters import print_cli


def run_cli(orchestrator: AgentOrchestrator) -> None:
    parser = argparse.ArgumentParser(prog="aungai", description="AungAI OS Agent CLI")
    sub = parser.add_subparsers(dest="command", required=True)

    t = sub.add_parser("task", help='Submit task, e.g. aungai task "check CPU and RAM"')
    t.add_argument("instruction", type=str)
    t.add_argument("--user", type=str, default="local-user")

    a = sub.add_parser("approve", help="Approve a pending task")
    a.add_argument("task_id", nargs="?", type=str)
    a.add_argument("--user", type=str, default="local-user")

    c = sub.add_parser("cancel", help="Cancel a pending task")
    c.add_argument("task_id", nargs="?", type=str)
    c.add_argument("--user", type=str, default="local-user")

    m = sub.add_parser("model", help="Set model override for a user")
    m.add_argument("name", choices=["openai", "ollama", "claude"])
    m.add_argument("--user", type=str, default="local-user")

    s = sub.add_parser("status", help="Agent health and queue summary")
    s.add_argument("--user", type=str, default="local-user")

    l = sub.add_parser("logs", help="Show recent logs")
    l.add_argument("--limit", type=int, default=20)

    args = parser.parse_args()

    if args.command == "task":
        print_cli(orchestrator.submit_task(user_id=args.user, instruction=args.instruction, source="cli"), view="task")
        return
    if args.command == "approve":
        print_cli(orchestrator.approve_task(task_id=args.task_id, user_id=args.user), view="approve")
        return
    if args.command == "cancel":
        print_cli(orchestrator.cancel_task(task_id=args.task_id, user_id=args.user), view="cancel")
        return
    if args.command == "model":
        print_cli(orchestrator.set_model(user_id=args.user, model_name=args.name))
        return
    if args.command == "status":
        print_cli(orchestrator.status(), view="status")
        return
    if args.command == "logs":
        print_cli(orchestrator.get_logs(limit=args.limit), view="logs")
        return
