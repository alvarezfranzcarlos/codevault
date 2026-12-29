# Bank support agents

Customer support agents for a fictional bank. They answer policy questions from a knowledge base,
look up a customer's cards and transactions, and block a card only after a person approves it.

This is a reference project. The bank, its policies and its customers are invented.

*En español: agentes de atención al cliente para un banco ficticio, con respuestas basadas en
documentos (RAG), llamadas a herramientas y aprobación humana antes de cada acción sensible.*

## How it works

```mermaid
flowchart LR
    Q[Question] --> R[Router]
    R -->|policy| P[Policy agent<br/>retrieval + citations]
    R -->|operations| O[Operations agent]
    R -->|human| H[Hand-off to a person]
    O -->|read-only tool| T[Run tools]
    O -->|sensitive tool| A[Human approval]
    A --> T
    T --> O
    P --> E[Answer]
    O --> E
    P -->|no valid source| H
    O -->|too many steps or model unavailable| H
```

[LangGraph](https://github.com/langchain-ai/langgraph) runs the flow, and Claude is the model. The
main rules are enforced in code, not left to the prompt:

| Risk | What the code does |
|---|---|
| The model invents a policy | An answer must cite a retrieved passage; otherwise it goes to a person. |
| The model acts without permission | `block_card` pauses the graph. Only an explicit `True` runs it, and each approval covers only the calls that were shown. |
| The model reaches another customer's data | The customer comes from the session. It is not a tool argument. |
| The model loops or the service fails | Turns are capped, and an unusable reply goes to a person. |
| Nobody knows what happened | Every tool call is recorded in `audit` with its arguments and outcome. |

## Run it

Requires Python 3.11 or later.

```bash
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -e ".[dev]"

bank-support "What does a card replacement cost?"
bank-support "Block the card ending 9034, it was stolen"
```

These commands use an offline demo model that matches keywords, so they need no API key. To use
Claude, add `--claude`:

```bash
ant auth login   # or set ANTHROPIC_API_KEY, ant CLI: https://platform.claude.com/docs/en/cli-sdks-libraries/cli/quickstart
bank-support --claude "Which of my cards is still active?"
```

The default model is `claude-opus-5-6`; set `BANK_SUPPORT_MODEL` to use another one.

## Tests

```bash
pytest
```

The tests run offline. They cover retrieval, the approval step, access between customers, the
hand-offs, and the requests sent to the Claude API. They do not measure the quality of the model's
answers; that needs an evaluation set run against the real model.

## Limits

- Retrieval is BM25, which matches words and not meaning. That suits a small knowledge base. A
  vector store can replace it by implementing `Retriever.search`.
- The citation check proves that the source exists, not that the answer is faithful to it.
- The bank and the graph's checkpoints live in memory. A real deployment needs a persistent
  checkpointer, authentication for the customer and the approver, and a durable audit log.
