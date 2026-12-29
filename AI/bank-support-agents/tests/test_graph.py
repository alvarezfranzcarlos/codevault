import pytest
from langgraph.types import Command

from bank_support.demo import CUSTOMER_ID, DemoModel
from bank_support.graph import MAX_MODEL_TURNS, PolicyAnswer, Route, build_graph
from bank_support.models import ModelTurn, ModelUnavailable

CONFIG = {"configurable": {"thread_id": "test"}}


class ScriptedModel:
    """Plays back a fixed route, policy answer and list of turns."""

    def __init__(self, destination="operations", policy=None, turns=()):
        self.destination, self.policy = destination, policy
        self.turns = iter(turns)
        self.requests = []

    def parse(self, *, system, prompt, schema):
        return Route(destination=self.destination) if schema is Route else self.policy

    def converse(self, *, system, messages, tools):
        self.requests.append(messages)
        return next(self.turns)


def call(name, arguments, id="call-1"):
    return {"type": "tool_use", "id": id, "name": name, "input": arguments}


def say(text):
    return ModelTurn([{"type": "text", "text": text}])


def ask(graph, question="question"):
    return graph.invoke({"customer_id": CUSTOMER_ID, "question": question}, CONFIG)


def test_policy_answer_carries_its_source(bank, retriever):
    state = ask(build_graph(DemoModel(), retriever, bank), "What does a card replacement cost?")
    assert "8 USD" in state["answer"]
    assert state["citations"] == ["cards/card-replacement"]


@pytest.mark.parametrize("citations", [[], ["cards/invented"]])
def test_answer_without_a_retrieved_source_is_handed_off(bank, retriever, citations):
    policy = PolicyAnswer(answerable=True, answer="It is free.", citations=citations)
    graph = build_graph(ScriptedModel("policy", policy), retriever, bank)
    state = ask(graph, "What does a card replacement cost?")
    assert "free" not in state["answer"]
    assert state["handoff_reason"] == "The answer cited no retrieved policy"


def test_question_without_a_policy_is_handed_off(bank, retriever):
    state = ask(build_graph(ScriptedModel("policy"), retriever, bank), "Who won the football?")
    assert state["handoff_reason"] == "No policy covers the question"


def test_reading_needs_no_approval(bank, retriever):
    state = ask(build_graph(DemoModel(), retriever, bank), "Show my transactions")
    assert "__interrupt__" not in state
    assert "Corner Bakery" in state["answer"]


def test_card_is_blocked_only_after_approval(bank, retriever):
    graph = build_graph(DemoModel(), retriever, bank)
    state = ask(graph, "Block the card ending 9034, it was stolen")
    assert state["__interrupt__"][0].value == {
        "customer_id": CUSTOMER_ID,
        "requests": [
            {"tool": "block_card", "arguments": {"card_id": "card-2", "reason": "stolen"}}
        ],
    }
    assert bank.card(CUSTOMER_ID, "card-2").status == "active"

    state = graph.invoke(Command(resume=True), CONFIG)
    assert bank.card(CUSTOMER_ID, "card-2").status == "blocked"
    assert bank.card(CUSTOMER_ID, "card-1").status == "active"
    assert state["audit"][-1]["outcome"] == "done"


@pytest.mark.parametrize("decision", [False, "yes", {"approved": True}])
def test_anything_but_true_declines(bank, retriever, decision):
    graph = build_graph(DemoModel(), retriever, bank)
    ask(graph, "Block my card, I lost it")
    state = graph.invoke(Command(resume=decision), CONFIG)
    assert bank.card(CUSTOMER_ID, "card-1").status == "active"
    assert state["audit"][-1]["outcome"] == "declined"


def test_approval_does_not_carry_over_to_the_next_call(bank, retriever):
    turns = [
        ModelTurn([call("block_card", {"card_id": "card-1", "reason": "lost"}, "a")]),
        ModelTurn([call("block_card", {"card_id": "card-2", "reason": "lost"}, "b")]),
        say("Done"),
    ]
    graph = build_graph(ScriptedModel(turns=turns), retriever, bank)
    ask(graph)
    state = graph.invoke(Command(resume=True), CONFIG)
    assert "__interrupt__" in state
    graph.invoke(Command(resume=False), CONFIG)
    assert bank.card(CUSTOMER_ID, "card-1").status == "blocked"
    assert bank.card(CUSTOMER_ID, "card-2").status == "active"


def test_model_cannot_reach_another_customers_card(bank, retriever):
    turns = [ModelTurn([call("list_transactions", {"card_id": "card-3"})]), say("No such card")]
    state = ask(build_graph(ScriptedModel(turns=turns), retriever, bank))
    assert state["audit"][0]["outcome"] == "failed"


def test_all_results_of_a_turn_go_back_in_one_message(bank, retriever):
    turns = [
        ModelTurn([call("list_cards", {}, "a"), call("nonexistent", {}, "b")]),
        say("Here you are"),
    ]
    model = ScriptedModel(turns=turns)
    ask(build_graph(model, retriever, bank))
    results = model.requests[1][-1]["content"]
    assert [(r["tool_use_id"], r["is_error"]) for r in results] == [("a", False), ("b", True)]


def test_endless_tool_calls_are_stopped(bank, retriever):
    turns = [ModelTurn([call("list_cards", {})]) for _ in range(MAX_MODEL_TURNS + 1)]
    state = ask(build_graph(ScriptedModel(turns=turns), retriever, bank))
    assert state["handoff_reason"] == "The request took too many steps"


def test_unavailable_model_is_handed_off(bank, retriever):
    class Down:
        def parse(self, **_):
            raise ModelUnavailable("The model service is unavailable")

    state = ask(build_graph(Down(), retriever, bank))
    assert state["handoff_reason"] == "The model service is unavailable"
