import argparse
import json
from pathlib import Path
from uuid import uuid4

from langgraph.types import Command

from .demo import CUSTOMER_ID, DemoModel, demo_bank
from .graph import build_graph
from .models import ClaudeModel
from .retrieval import BM25Retriever, load_passages


def main() -> None:
    parser = argparse.ArgumentParser(description="Ask the support agents of a fictional bank.")
    parser.add_argument("question")
    parser.add_argument("--knowledge", type=Path, default=Path("knowledge"))
    parser.add_argument(
        "--claude", action="store_true", help="use Claude instead of the offline demo model"
    )
    args = parser.parse_args()

    model = ClaudeModel() if args.claude else DemoModel()
    graph = build_graph(model, BM25Retriever(load_passages(args.knowledge)), demo_bank())
    config = {"configurable": {"thread_id": str(uuid4())}}

    state = graph.invoke({"customer_id": CUSTOMER_ID, "question": args.question}, config)
    while "__interrupt__" in state:
        print("A person at the bank must approve:")
        print(json.dumps(state["__interrupt__"][0].value, indent=2))
        approved = input("Approve? [y/N] ").strip().lower() == "y"
        state = graph.invoke(Command(resume=approved), config)

    print(state["answer"])
    if state.get("citations"):
        print("Sources:", ", ".join(state["citations"]))
    if state.get("handoff_reason"):
        print("Hand-off reason:", state["handoff_reason"])


if __name__ == "__main__":
    main()
