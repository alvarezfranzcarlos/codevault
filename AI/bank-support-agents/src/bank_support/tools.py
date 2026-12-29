"""Bank operations that the operations agent can call.

The customer comes from the authenticated session, never from the model, so the model cannot
reach another customer's data by changing an argument.
"""

import json
from collections.abc import Callable
from dataclasses import asdict, dataclass, field
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict


class ToolError(Exception):
    """A failure that the model may read and explain to the customer."""


@dataclass
class Card:
    id: str
    last4: str
    status: str = "active"


@dataclass(frozen=True)
class Transaction:
    date: str
    merchant: str
    amount_usd: str
    card_id: str


@dataclass
class Bank:
    """In-memory stand-in for the core banking system."""

    cards: dict[str, list[Card]] = field(default_factory=dict)
    transactions: dict[str, list[Transaction]] = field(default_factory=dict)

    def card(self, customer_id: str, card_id: str) -> Card:
        for card in self.cards.get(customer_id, []):
            if card.id == card_id:
                return card
        raise ToolError(f"The customer has no card {card_id}")


class _Arguments(BaseModel):
    model_config = ConfigDict(extra="forbid")


class ListCards(_Arguments):
    pass


class ListTransactions(_Arguments):
    card_id: str


class BlockCard(_Arguments):
    card_id: str
    reason: Literal["lost", "stolen", "fraud"]


def _list_cards(bank: Bank, customer_id: str, _: ListCards) -> Any:
    return [asdict(card) for card in bank.cards.get(customer_id, [])]


def _list_transactions(bank: Bank, customer_id: str, args: ListTransactions) -> Any:
    card = bank.card(customer_id, args.card_id)
    history = bank.transactions.get(customer_id, [])
    return [asdict(item) for item in history if item.card_id == card.id]


def _block_card(bank: Bank, customer_id: str, args: BlockCard) -> Any:
    card = bank.card(customer_id, args.card_id)
    card.status = "blocked"
    return {"card_id": card.id, "status": card.status, "reason": args.reason}


@dataclass(frozen=True)
class Tool:
    name: str
    description: str
    arguments: type[_Arguments]
    run: Callable[[Bank, str, Any], Any]
    needs_approval: bool = False

    def definition(self) -> dict[str, Any]:
        schema = self.arguments.model_json_schema()
        schema.setdefault("required", [])
        return {
            "name": self.name,
            "description": self.description,
            "input_schema": schema,
            "strict": True,
        }


TOOLS = {
    tool.name: tool
    for tool in (
        Tool("list_cards", "List the customer's cards and their status.", ListCards, _list_cards),
        Tool(
            "list_transactions",
            "List the recent transactions of one of the customer's cards.",
            ListTransactions,
            _list_transactions,
        ),
        Tool(
            "block_card",
            "Permanently block one of the customer's cards. A person at the bank must approve "
            "every call before it runs.",
            BlockCard,
            _block_card,
            needs_approval=True,
        ),
    )
}


def execute(bank: Bank, customer_id: str, name: str, arguments: dict[str, Any]) -> str:
    tool = TOOLS.get(name)
    if tool is None:
        raise ToolError(f"Unknown tool {name}")
    try:
        parsed = tool.arguments.model_validate(arguments)
    except ValueError as error:
        raise ToolError(f"Invalid arguments for {name}: {error}") from error
    return json.dumps(tool.run(bank, customer_id, parsed))
