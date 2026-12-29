"""Fictional bank data, and a rule-based stand-in for the model.

DemoModel lets the graph run without an API key. It matches keywords; it is not a language model.
"""

import json
import re
from typing import Any

from .graph import PolicyAnswer, Route
from .models import ModelTurn, Schema
from .tools import Bank, Card, Transaction

CUSTOMER_ID = "customer-1"


def demo_bank() -> Bank:
    return Bank(
        cards={
            CUSTOMER_ID: [Card("card-1", "4821"), Card("card-2", "9034")],
            "customer-2": [Card("card-3", "1177")],
        },
        transactions={
            CUSTOMER_ID: [
                Transaction("2026-01-12", "Corner Bakery", "6.50", "card-1"),
                Transaction("2026-01-13", "City Pharmacy", "18.20", "card-1"),
            ]
        },
    )


class DemoModel:
    def parse(self, *, system: str, prompt: str, schema: type[Schema]) -> Schema:
        if schema is Route:
            return schema(destination=self._destination(prompt.lower()))
        if schema is PolicyAnswer:
            passage = re.search(r'<passage id="(.+?)">\n.+?: (.+?)\n</passage>', prompt, re.S)
            return schema(answerable=True, answer=passage[2], citations=[passage[1]])
        raise NotImplementedError(schema.__name__)

    @staticmethod
    def _destination(question: str) -> str:
        if re.search(r"\b(person|human|complaint|lawyer)\b", question):
            return "human"
        if re.search(r"\b(block|my (last |recent )?(cards?|transactions|purchases))\b", question):
            return "operations"
        return "policy"

    def converse(
        self, *, system: str, messages: list[dict[str, Any]], tools: list[dict[str, Any]]
    ) -> ModelTurn:
        question = messages[0]["content"].lower()
        if len(messages) == 1:
            return self._call("list_cards", {})
        result = messages[-1]["content"][0]
        if result["is_error"]:
            return self._say(f"I could not do that: {result['content']}.")
        data = json.loads(result["content"])
        if len(messages) > 3:
            return self._say(
                f"Your card {data['card_id']} is now {data['status']}."
                if "block" in question
                else "\n".join(f"{t['date']}  {t['merchant']}  {t['amount_usd']} USD" for t in data)
            )
        card = next((c for c in data if c["last4"] in question), data[0])
        if "block" in question:
            reason = "stolen" if "stolen" in question else "lost"
            return self._call("block_card", {"card_id": card["id"], "reason": reason})
        if re.search(r"transactions|purchases", question):
            return self._call("list_transactions", {"card_id": card["id"]})
        return self._say("\n".join(f"Card ending {c['last4']}: {c['status']}" for c in data))

    @staticmethod
    def _call(name: str, arguments: dict[str, Any]) -> ModelTurn:
        return ModelTurn(
            [{"type": "tool_use", "id": f"call-{name}", "name": name, "input": arguments}]
        )

    @staticmethod
    def _say(text: str) -> ModelTurn:
        return ModelTurn([{"type": "text", "text": text}])
