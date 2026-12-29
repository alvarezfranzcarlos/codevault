from pathlib import Path

import pytest

from bank_support.demo import demo_bank
from bank_support.retrieval import BM25Retriever, load_passages


@pytest.fixture
def bank():
    return demo_bank()


@pytest.fixture(scope="session")
def retriever():
    return BM25Retriever(load_passages(Path(__file__).parents[1] / "knowledge"))
