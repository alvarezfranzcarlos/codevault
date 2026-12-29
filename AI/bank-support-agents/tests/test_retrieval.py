import pytest

from bank_support.retrieval import BM25Retriever

QUESTIONS = [
    ("My wallet was stolen, what happens to the card?", "cards/lost-or-stolen-card"),
    ("How much does a replacement card cost?", "cards/card-replacement"),
    ("What is the daily purchase limit?", "cards/purchase-limits"),
    ("When does a transfer to a local bank arrive?", "transfers/local-transfer-times"),
    (
        "What is the fee for sending money abroad internationally?",
        "transfers/international-transfers",
    ),
    ("Can I cancel a transfer?", "transfers/cancelling-a-transfer"),
    ("There is a charge I do not recognise", "disputes/unrecognised-charges"),
    ("Do I get a credit while the dispute is open?", "disputes/provisional-credit"),
]


@pytest.mark.parametrize(("question", "expected"), QUESTIONS)
def test_expected_passage_is_retrieved(retriever, question, expected):
    assert expected in [passage.id for passage in retriever.search(question)]


def test_unrelated_question_finds_nothing(retriever):
    assert retriever.search("Who won the football match?") == []


def test_empty_knowledge_base_is_rejected():
    with pytest.raises(ValueError):
        BM25Retriever([])
