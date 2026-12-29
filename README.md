# CodeVault

Projects and code samples by **Franz Alvarez**, software architect working on AI agents, banking
systems and blockchain.

## Start here

**[Bank support agents](AI/bank-support-agents)** (Python, LangGraph, Claude): a router and two
specialist agents for a fictional bank, with answers that must cite their source, tool calling, and
human approval before any sensitive action. It runs offline and has automated tests.

**[Digital promissory note](Web3Projects/SmartContracts/PagareDigital.sol)** (Solidity): a contract
that registers promissory notes with their due date and document hash. Payment is simulated.

## Contents

| Folder | What it has |
|---|---|
| [AI](AI) | Agents with retrieval, tools and human approval |
| [Web3Projects](Web3Projects) | Solidity contracts and notes on Bitcoin transactions |
| [Web2Projects](Web2Projects) | API clients, an order state machine, D3 charts and small games |
| [Algorithms](Algorithms) | Arrays, lists, strings, sorting, recursion and streams in Java, Python and JavaScript |
| [WebDevelopment](WebDevelopment) | JavaScript basics, a calculator and a to-do list |

## Get the code

```bash
git clone --recurse-submodules https://github.com/alvarezfranzcarlos/codevault.git
```

The Stamping.io samples in `Web2Projects/apis` read their token from the `STAMPING_API_TOKEN`
environment variable.
