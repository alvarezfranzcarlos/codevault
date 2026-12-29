"""The two ways the graph talks to a language model, and their Claude implementation."""

import os
from dataclasses import dataclass
from typing import Any, Protocol, TypeVar

import anthropic
from pydantic import BaseModel, ValidationError

Schema = TypeVar("Schema", bound=BaseModel)

DEFAULT_MODEL = "claude-opus-5-6"


class ModelUnavailable(Exception):
    """The model gave no usable answer, so a person should take over."""


@dataclass(frozen=True)
class ModelTurn:
    content: list[dict[str, Any]]

    @property
    def tool_calls(self) -> list[dict[str, Any]]:
        return [block for block in self.content if block["type"] == "tool_use"]

    @property
    def text(self) -> str:
        return "\n".join(b["text"] for b in self.content if b["type"] == "text").strip()


class LanguageModel(Protocol):
    def parse(self, *, system: str, prompt: str, schema: type[Schema]) -> Schema: ...

    def converse(
        self, *, system: str, messages: list[dict[str, Any]], tools: list[dict[str, Any]]
    ) -> ModelTurn: ...


class ClaudeModel:
    def __init__(self, client: anthropic.Anthropic | None = None, model: str | None = None) -> None:
        self._client = client or anthropic.Anthropic()
        self._options: dict[str, Any] = {
            "model": model or os.environ.get("BANK_SUPPORT_MODEL", DEFAULT_MODEL),
            "max_tokens": 16000,
            "output_config": {"effort": "medium"},
        }

    def parse(self, *, system: str, prompt: str, schema: type[Schema]) -> Schema:
        try:
            response = self._send(
                self._client.messages.parse,
                system=system,
                messages=[{"role": "user", "content": prompt}],
                output_format=schema,
            )
        except ValidationError as error:
            raise ModelUnavailable("The model returned malformed output") from error
        if response.stop_reason != "end_turn" or response.parsed_output is None:
            raise ModelUnavailable(f"The model stopped with {response.stop_reason}")
        return response.parsed_output

    def converse(
        self, *, system: str, messages: list[dict[str, Any]], tools: list[dict[str, Any]]
    ) -> ModelTurn:
        response = self._send(
            self._client.messages.create, system=system, messages=messages, tools=tools
        )
        if response.stop_reason not in ("end_turn", "tool_use"):
            raise ModelUnavailable(f"The model stopped with {response.stop_reason}")
        # Every block is kept, thinking included: the API needs them back unchanged.
        return ModelTurn([block.to_dict() for block in response.content])

    def _send(self, method: Any, **request: Any) -> Any:
        # Configuration errors (bad key, bad request) are left to surface.
        try:
            return method(**self._options, **request)
        except (
            anthropic.RateLimitError,
            anthropic.InternalServerError,
            anthropic.APIConnectionError,
        ) as error:
            raise ModelUnavailable("The model service is unavailable") from error
